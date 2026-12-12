#!/usr/bin/env python3
"""
Cross-platform neural voiceover synthesizer for Remotion explainer videos.

Uses Microsoft Edge's free Read-Aloud neural TTS via `edge-tts` and probes exact
durations with Remotion's bundled `ffprobe` (or system `ffprobe`), generating
sequential non-overlapping audio clips + a typed Remotion `voiceManifest.ts`.
"""

import argparse
import asyncio
from contextlib import ExitStack
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

from media_tools import binary, staging_dir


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
        help="Version-specific directory for <id>.mp3 clips",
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
    parser.add_argument("--reuse-audio", action="store_true",
                        help="Re-time existing clips with the same IDs, text and voice, without contacting Edge")
    parser.add_argument("--total-frames", type=int, help="Reject narration beyond this composition budget")
    parser.add_argument("--tail-frames", type=int, default=0, help="Frames reserved after the last clip")
    args = parser.parse_args()
    if args.fps <= 0 or min(args.gap_frames, args.tail_frames) < 0:
        parser.error("FPS must be positive and gaps cannot be negative")
    if args.tail_frames and args.total_frames is None:
        parser.error("--tail-frames requires --total-frames")
    if args.total_frames is not None and args.total_frames <= args.tail_frames:
        parser.error("Provide more frames than the reserved tail")
    return args


async def prepare_cues(args: argparse.Namespace, folder: Path) -> list:
    if not args.reuse_audio:
        try:
            import edge_tts
        except ImportError:
            sys.exit("Install edge-tts: python -m pip install -U edge-tts")

    with open(args.script, "r", encoding="utf-8") as f:
        script_items = json.load(f)

    if not isinstance(script_items, list) or not script_items:
        raise ValueError("--script JSON must be a non-empty array of cue objects.")

    ids = [str(item["id"]) for item in script_items]
    if len(set(key.casefold() for key in ids)) != len(ids):
        raise ValueError("Voice cue IDs must be unique")
    if any(not key.strip() or "/" in key or "\\" in key or ":" in key for key in ids):
        raise ValueError("Use a plain file name without path separators as the cue ID")
    ffprobe_bin = binary(args.project_root, "ffprobe")
    public_prefix = args.public_prefix.replace("\\", "/").strip("/")

    cues = []
    prev_end_frame = 0

    for idx, item in enumerate(script_items):
        cue_id = str(item["id"])
        tts_text = str(item["tts"])
        subtitle_text = str(item.get("subtitle") or tts_text)
        preferred_frame = int(item.get("preferred_frame", 0))

        filename = f"{cue_id}.mp3"
        out_path = str(folder / filename)

        try:
            if not args.reuse_audio:
                communicate = edge_tts.Communicate(tts_text, voice=args.voice, rate=args.rate)
                await communicate.save(out_path)
            elif not os.path.isfile(out_path):
                raise FileNotFoundError(f"Missing voice clip: {out_path}")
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
        if not math.isfinite(dur_sec) or dur_sec <= 0:
            raise ValueError(f"Invalid duration for {filename}")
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

    if args.total_frames is not None:
        excess = prev_end_frame + args.tail_frames - args.total_frames
        if excess > 0:
            raise ValueError(f"Voice timeline exceeds budget by {excess} frame(s) "
                             f"({excess / args.fps:.2f}s). Adjust gaps or script before rendering.")
    return cues


async def synth_all(args: argparse.Namespace) -> None:
    folder = Path(args.out_audio)
    manifest = Path(args.out_manifest)
    folder.mkdir(parents=True, exist_ok=True)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    # Keep the last good takes and manifest during network retries and budget checks.
    with staging_dir(folder) as staged:
        cues = await prepare_cues(args, folder if args.reuse_audio else staged)
        prev_end_frame = cues[-1]["startFrame"] + cues[-1]["durationFrames"]
        with staging_dir(manifest.parent) as temp:
            pending = temp / manifest.name
            write_manifest(pending, cues, prev_end_frame)
            # Publish the manifest last. A failed replace restores the previous set.
            with ExitStack() as rollback:
                for take in staged.glob("*.mp3"):
                    dest = folder / take.name
                    if dest.exists():
                        backup = take.with_suffix(".bak")
                        shutil.copy2(dest, backup)
                        rollback.callback(backup.replace, dest)
                    else:
                        rollback.callback(dest.unlink, missing_ok=True)
                    take.replace(dest)
                pending.replace(manifest)
                rollback.pop_all()
    print(f"Wrote {manifest} | final end frame: {prev_end_frame} ({prev_end_frame / args.fps:.2f}s)")


def write_manifest(path: Path, cues: list, prev_end_frame: int) -> None:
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
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def main() -> None:
    args = parse_args()
    try:
        asyncio.run(synth_all(args))
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
