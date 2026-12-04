#!/usr/bin/env python3
"""
Cross-platform neural voiceover synthesizer for Remotion explainer videos.

Uses Microsoft Edge's free Read-Aloud neural TTS via `edge-tts` and probes exact
durations with Remotion's bundled `ffprobe` (or system `ffprobe`), generating
sequential non-overlapping audio clips + a typed Remotion `voiceManifest.ts`.
"""

import argparse
import asyncio
import glob
import json
import math
import os
import shutil
import subprocess
import sys


def find_ffprobe(project_root: str) -> str:
    """Locate Remotion's bundled ffprobe (Windows/macOS/Linux) or fall back to PATH."""
    patterns = [
        os.path.join(project_root, "node_modules", "@remotion", "compositor-*", "ffprobe.exe"),
        os.path.join(project_root, "node_modules", "@remotion", "compositor-*", "ffprobe"),
    ]
    for pattern in patterns:
        for match in glob.glob(pattern):
            if os.path.isfile(match):
                return match

    system_ffprobe = shutil.which("ffprobe")
    if system_ffprobe:
        return system_ffprobe

    raise RuntimeError(
        "Could not locate `ffprobe` in Remotion's node_modules/@remotion/compositor-* "
        "or on system PATH. Run `npm install` in your Remotion project or install ffmpeg/ffprobe."
    )


def probe_duration_sec(ffprobe_bin: str, audio_path: str) -> float:
    """Return the exact audio duration in seconds via ffprobe."""
    out = subprocess.check_output(
        [
            ffprobe_bin,
            "-v",
            "quiet",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            audio_path,
        ],
        text=True,
    ).strip()
    return float(out)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthesize cross-platform edge-tts voiceovers and generate a Remotion voiceManifest.ts"
    )
    parser.add_argument(
        "--script",
        required=True,
        help="Path to JSON array of cues: [{id, preferred_frame, tts, subtitle}, ...]",
    )
    parser.add_argument(
        "--out-audio",
        required=True,
        help="Directory to write <id>.mp3 files (stale vo-*.mp3 / vo-*.wav files are cleared)",
    )
    parser.add_argument(
        "--out-manifest",
        required=True,
        help="Destination path for the generated TypeScript voice manifest",
    )
    parser.add_argument(
        "--public-prefix",
        required=True,
        help="Relative directory prefix under Remotion public/ for staticFile(...), e.g. audio-vo",
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="Remotion project root used to search node_modules/@remotion/compositor-* (default: .)",
    )
    parser.add_argument(
        "--voice",
        default="zh-CN-XiaoxiaoNeural",
        help="Edge neural voice name (default: zh-CN-XiaoxiaoNeural)",
    )
    parser.add_argument(
        "--rate",
        default="+8%",
        help="Edge TTS speaking rate string (default: +8%%)",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Remotion composition framerate (default: 30)",
    )
    parser.add_argument(
        "--gap-frames",
        type=int,
        default=8,
        help="Minimum breathing gap frames between consecutive cues (default: 8)",
    )
    return parser.parse_args()


async def synth_all(args: argparse.Namespace) -> None:
    try:
        import edge_tts
    except ImportError:
        print(
            "Error: `edge-tts` is not installed in this Python environment.\n"
            "Install or upgrade it with:\n"
            "  python -m pip install -U edge-tts",
            file=sys.stderr,
        )
        sys.exit(1)

    with open(args.script, "r", encoding="utf-8") as f:
        script_items = json.load(f)

    if not isinstance(script_items, list) or not script_items:
        raise ValueError("--script JSON must be a non-empty array of cue objects.")

    os.makedirs(args.out_audio, exist_ok=True)
    for stale in glob.glob(os.path.join(args.out_audio, "vo-*.mp3")) + glob.glob(
        os.path.join(args.out_audio, "vo-*.wav")
    ):
        os.remove(stale)

    manifest_dir = os.path.dirname(os.path.abspath(args.out_manifest))
    if manifest_dir:
        os.makedirs(manifest_dir, exist_ok=True)

    ffprobe_bin = find_ffprobe(os.path.abspath(args.project_root))
    public_prefix = args.public_prefix.replace("\\", "/").strip("/")

    cues = []
    prev_end_frame = 0

    for idx, item in enumerate(script_items):
        cue_id = str(item["id"])
        tts_text = str(item["tts"])
        subtitle_text = str(item.get("subtitle") or tts_text)
        preferred_frame = int(item.get("preferred_frame", 0))

        filename = f"{cue_id}.mp3"
        out_path = os.path.join(args.out_audio, filename)

        try:
            communicate = edge_tts.Communicate(tts_text, voice=args.voice, rate=args.rate)
            await communicate.save(out_path)
        except Exception as exc:
            msg = str(exc)
            if "403" in msg or "WSServerHandshakeError" in type(exc).__name__ or "WSServerHandshakeError" in msg:
                print(
                    "Edge TTS endpoint returned HTTP 403 / handshake error.\n"
                    "Try upgrading edge-tts to the latest version:\n"
                    "  python -m pip install -U edge-tts",
                    file=sys.stderr,
                )
            raise

        dur_sec = probe_duration_sec(ffprobe_bin, out_path)
        dur_frames = math.ceil(dur_sec * args.fps)
        min_start = 0 if idx == 0 else prev_end_frame + args.gap_frames
        start_frame = max(preferred_frame, min_start)
        end_frame = start_frame + dur_frames
        prev_end_frame = end_frame

        rel_file = f"{public_prefix}/{filename}" if public_prefix else filename
        cues.append(
            {
                "id": cue_id,
                "file": rel_file,
                "subtitle": subtitle_text,
                "startFrame": start_frame,
                "durationFrames": dur_frames,
            }
        )
        print(
            f"{cue_id}: {dur_sec:.2f}s ({dur_frames}f) | frames {start_frame}..{end_frame} | {subtitle_text}"
        )

    lines = [
        "export type VoiceCue = {",
        "  id: string;",
        "  file: string;",
        "  subtitle: string;",
        "  startFrame: number;",
        "  durationFrames: number;",
        "};",
        "",
        f"export const VOICE_CUES: VoiceCue[] = {json.dumps(cues, ensure_ascii=False, indent=2)};",
        "",
        f"export const VOICE_TOTAL_END_FRAME = {prev_end_frame};",
        "",
    ]
    with open(args.out_manifest, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    min_sec = math.ceil(prev_end_frame / args.fps)
    print(
        f"Wrote {args.out_manifest} | final end frame: {prev_end_frame} "
        f"(~{prev_end_frame / args.fps:.2f}s, recommend >= {min_sec}s / {prev_end_frame + 60}f with outro tail)"
    )


def main() -> None:
    args = parse_args()
    asyncio.run(synth_all(args))


if __name__ == "__main__":
    main()
