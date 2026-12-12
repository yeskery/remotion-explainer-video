#!/usr/bin/env python3
"""Check a Remotion H.264 MP4 and optionally publish a verified, frame-locked copy."""
import argparse
from contextlib import nullcontext
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from media_tools import binary, staging_dir
from voice_sync import check_voice, pcm


def probe(ffprobe, media, args):
    fields = ("format=duration,format_name:stream=codec_type,codec_name,width,height,"
              "avg_frame_rate,nb_frames,nb_read_frames,start_time,duration,sample_rate,channels")
    result = subprocess.run([ffprobe, "-v", "error", "-count_frames", "-show_entries", fields,
                             "-of", "json", str(media)], capture_output=True, check=True)
    if result.stderr.strip():
        raise ValueError(result.stderr.decode(errors="replace"))
    data = json.loads(result.stdout)
    streams = data["streams"]
    if "mp4" not in data["format"]["format_name"].split(","):
        raise ValueError("Expected an MP4 source")
    video = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if len(video) != 1 or len(audio) != int(not args.silent) or len(streams) != len(video) + len(audio):
        raise ValueError("Expected one video and one audio stream (no audio with --silent). Check all tracks.")
    v = video[0]
    size = f"{v['width']}x{v['height']}"
    if size != args.size or v["codec_name"] != "h264":
        raise ValueError(f"Expected H.264 {args.size}, got {v['codec_name']} {size}")
    fps = Fraction(v["avg_frame_rate"])
    if fps != args.fps or int(v["nb_read_frames"]) != args.frames:
        raise ValueError(f"Frame count/rate mismatch: {v['nb_read_frames']} frames at {fps} fps")
    if any(abs(float(s["start_time"])) > .001 for s in streams):
        raise ValueError("Stream start offset exceeds 1 ms. Check the render timeline.")
    if abs(float(v["duration"]) - args.seconds) > .0005:
        raise ValueError("Video duration disagrees with the frame grid. Re-render the composition.")
    if audio and (audio[0]["codec_name"] != "aac" or int(audio[0]["nb_read_frames"]) < 1):
        raise ValueError("Expected decodable AAC audio")
    return {
        "frames": args.frames, "fps": str(fps), "size": size, "video_s": float(v["duration"]),
        "audio_s": float(audio[0]["duration"]) if audio else None,
        "audio_hz": int(audio[0]["sample_rate"]) if audio else None,
        "container_s": float(data["format"]["duration"]), "bytes": media.stat().st_size,
    }


def loudness(ffmpeg, media):
    result = subprocess.run([
        ffmpeg, "-hide_banner", "-nostats", "-xerror", "-i", str(media), "-map", "0:a:0",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=10:print_format=json", "-c:a", "pcm_s16le",
        "-f", "null", "-",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
    log = result.stderr.decode(errors="replace")
    values, _ = json.JSONDecoder().raw_decode(log[log.rfind("{"):])
    level, peak = float(values["input_i"]), float(values["input_tp"])
    if not math.isfinite(level) or not math.isfinite(peak):
        raise ValueError("No measurable audio. Check for silence or a missing mix.")
    return level, peak


def in_time(report, seconds):
    return all(duration is None or abs(duration - seconds) <= .0005
               for duration in (report["audio_s"], report["container_s"]))


def publish_copy(ffmpeg, source, temp, report, args):
    if not in_time(report, args.seconds):
        audio = report["audio_s"]
        if (audio is None or not 0 < audio - args.seconds <= .150 or
                abs(report["container_s"] - audio) > .001):
            raise ValueError(f"Only short trailing audio padding can be fixed automatically: {report}")
        tail = pcm(ffmpeg, source, start=args.seconds)
        if not tail or max(map(abs, tail)) > 32:
            raise ValueError("Could not verify silence after the cut. Retiming the mix is required.")

    # A partial AAC packet can otherwise extend the MP4 beyond the requested cut.
    transcode = (not in_time(report, args.seconds) and
                 round(report["audio_hz"] * args.seconds) % 1024 != 0)
    audio_options = ["-c:a", "copy"]
    if args.normalize or transcode:
        audio_options = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    if args.normalize:
        level, peak = loudness(ffmpeg, source)
        gain = min(-16.0 - level, -1.5 - peak)
        if abs(gain) > 12:
            raise ValueError("The mix needs more than 12 dB of correction. Rebalance it at source.")
        audio_options.extend(["-af", f"volume={gain:.3f}dB"])
    cmd = [ffmpeg, "-v", "error", "-xerror", "-n", "-i", str(source), "-t", f"{args.seconds:.9f}",
           "-map", "0:v:0", "-c:v", "copy"]
    if not args.silent:
        cmd.extend(["-map", "0:a:0", *audio_options])
    subprocess.run([*cmd, "-movflags", "+faststart", str(temp)], check=True)


def review_frames(ffmpeg, media, args):
    frames = {0, args.frames - 1}
    radius = max(1, round(args.fps / 5))
    for beat in args.beats:
        if not 0 <= beat < args.frames:
            raise ValueError(f"Review frame {beat} is outside the composition")
        frames.update((max(0, beat - radius), beat, min(args.frames - 1, beat + radius)))
    if not args.beats:
        frames.update(round((args.frames - 1) * i / 8) for i in range(1, 8))
    review = args.review_dir / ("review-" + uuid4().hex[:12])
    review.mkdir(parents=True)
    for frame in sorted(frames):
        dest = review / f"frame-{frame:06}.png"
        subprocess.run([ffmpeg, "-v", "error", "-n", "-ss", f"{float(frame / args.fps):.9f}",
                        "-i", str(media), "-frames:v", "1", "-vf", "scale=960:-2", str(dest)], check=True)
        if not dest.is_file() or not dest.stat().st_size:
            raise ValueError(f"Failed to extract frame {frame}")
    return str(review.resolve())


def finish(args):
    source = args.input.resolve(strict=True)
    root = args.project_root.resolve()
    ffmpeg = binary(root, "ffmpeg", system_first=args.system_tools)
    ffprobe = binary(root, "ffprobe", system_first=args.system_tools)
    report = probe(ffprobe, source, args)
    output = args.output
    if output:
        if output.suffix.lower() != ".mp4" or output.exists() or output.is_symlink():
            raise ValueError("Choose a new .mp4 output path. Existing files are protected.")
        output.parent.mkdir(parents=True, exist_ok=True)
    with (staging_dir(output.parent) if output else nullcontext()) as staging:
        media = source
        if output:
            media = staging / "checked.mp4"
            publish_copy(ffmpeg, source, media, report, args)
            report = probe(ffprobe, media, args)
        if not in_time(report, args.seconds):
            raise ValueError(f"Expected {args.seconds:.6f} s for every stream and container: {report}")
        subprocess.run([ffmpeg, "-v", "error", "-xerror", "-i", str(media), "-map", "0",
                        "-c:v", "rawvideo", "-c:a", "pcm_s16le", "-f", "null", "-"], check=True)
        if not args.silent:
            level, peak = loudness(ffmpeg, media)
            report.update(lufs=level, true_peak_dbtp=peak)
            if peak > -1.0:
                raise ValueError(f"True peak {peak} dBTP exceeds -1 dBTP. Lower the gain and recheck.")
            if level < -19 or level > -13:
                report["mix_review"] = "Outside the suggested narration range (-19 to -13 LUFS). Listen before delivery."
        if args.cues:
            report.update(check_voice(ffmpeg, media, args.cues, root, args.fps, args.frames))
        if args.review_dir:
            report["review_frames"] = review_frames(ffmpeg, media, args)
        if output:
            # Same volume, atomic publication. A racing writer cannot replace an existing file.
            if os.name == "nt":
                media.rename(output)
            else:
                os.link(media, output)
        report["file"] = str((output or source).resolve())
        print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--system-tools", action="store_true", help="Prefer FFmpeg and ffprobe on PATH")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--duration", type=Fraction, help="Exact seconds on the specified frame grid")
    target.add_argument("--frames", type=int, help="Composition durationInFrames")
    parser.add_argument("--fps", type=Fraction, default=Fraction(30))
    parser.add_argument("--size", default="1920x1080", help="Expected WIDTHxHEIGHT")
    parser.add_argument("--silent", action="store_true", help="Require video only")
    parser.add_argument("--output", type=Path, help="New MP4 path. Allow removal of verified silent AAC padding.")
    parser.add_argument("--normalize", action="store_true", help="With --output, aim for -16 LUFS with peak headroom")
    parser.add_argument("--cues", type=Path, help="Generated voiceManifest.ts or equivalent JSON array")
    parser.add_argument("--review-dir", type=Path, help="Extract images to a new subfolder for visual review")
    parser.add_argument("--beats", type=int, nargs="+", default=[], help="Zero-based action or cut frames")
    args = parser.parse_args()
    if args.fps <= 0:
        parser.error("FPS must be positive")
    if args.duration is not None:
        count = args.duration * args.fps
        if count.denominator != 1:
            parser.error("Duration is not a whole number of frames at this FPS. Choose a compatible FPS or --frames.")
        args.frames = int(count)
    if args.frames <= 0:
        parser.error("Frame count must be positive")
    args.seconds = float(args.frames / args.fps)
    if args.normalize and (not args.output or args.silent):
        parser.error("--normalize requires --output and an audio track")
    if args.cues and args.silent:
        parser.error("--cues requires an audio track")
    if args.beats and not args.review_dir:
        parser.error("--beats requires --review-dir")
    finish(args)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        if error.stderr:
            print(error.stderr.decode(errors="replace")[-1200:], file=sys.stderr)
        sys.exit(f"Media tool failed ({error.returncode}). Check the source and FFmpeg capabilities.")
    except (ValueError, KeyError, OSError, TypeError, ZeroDivisionError) as error:
        sys.exit(f"Check failed: {error}")
