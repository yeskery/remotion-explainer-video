"""Measure timing against real voice clips without executing project TypeScript."""
from array import array
import io
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import wave


def pcm(ffmpeg, media, *, start=None):
    """Return signed 16-bit samples. Preserve both channels for tail checks."""
    seek = ["-ss", f"{start:.9f}"] if start is not None else []
    channels = [] if seek else ["-ac", "1", "-ar", "8000"]
    data = subprocess.check_output([
        ffmpeg, "-v", "error", "-xerror", *seek, "-i", str(media), "-map", "0:a:0",
        *channels, "-c:a", "pcm_s16le", "-f", "wav", "pipe:1",
    ])
    with wave.open(io.BytesIO(data), "rb") as stream:
        samples = array("h", stream.readframes(stream.getnframes()))
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def envelope(samples):
    # One amplitude measurement per 10 ms at 8 kHz, robust to AAC and gain changes.
    return [sum(map(abs, samples[i:i + 80])) / 80 for i in range(0, len(samples) - 79, 80)]


def centred(signal):
    mean = sum(signal) / len(signal)
    return [sample - mean for sample in signal]


def alignment(mix, reference, expected):
    if len(reference) < 10:
        raise ValueError("Need at least 100 ms of speech to measure sync")
    ref = centred(reference)
    power = sum(x * x for x in ref)
    if not power:
        raise ValueError("Voice reference is silent")
    best = (-1.0, 0)
    for offset in range(-25, 26):
        start = expected + offset
        if start < 0 or start + len(ref) > len(mix):
            continue
        segment = centred(mix[start:start + len(ref)])
        norm = math.sqrt(power * sum(x * x for x in segment))
        if norm:
            score = sum(a * b for a, b in zip(ref, segment)) / norm
            if score > best[0]:
                best = (score, offset)
    return best


def check_voice(ffmpeg, media, manifest, project, fps, frames):
    content = manifest.read_text(encoding="utf-8-sig").strip()
    if content.startswith("["):
        cues = json.loads(content)
    else:
        match = re.search(r"export\s+const\s+VOICE_CUES(?:\s*:[^=]+)?\s*=\s*", content)
        if not match:
            raise ValueError("Pass the generated voiceManifest.ts or a JSON cue array")
        cues, _ = json.JSONDecoder().raw_decode(content[match.end():])
    if not isinstance(cues, list) or not cues:
        raise ValueError("Expected a non-empty cue array")

    public = (project / "public").resolve()
    mix = envelope(pcm(ffmpeg, media))
    last_end = 0
    offsets = []
    ids = set()
    for cue in cues:
        name = cue["id"]
        start, duration = cue["startFrame"], cue["durationFrames"]
        if not isinstance(start, int) or not isinstance(duration, int):
            raise ValueError(f"{name}: frame positions must be integers")
        if name in ids or start < last_end or duration < 1 or start + duration > frames:
            raise ValueError(f"{name}: duplicate, overlapping or out-of-range cue")
        ids.add(name)
        last_end = start + duration
        path = (public / cue["file"]).resolve()
        if public not in path.parents or not path.is_file():
            raise ValueError(f"{name}: missing local voice clip in public/")
        samples = pcm(ffmpeg, path)
        cut = round(duration / fps * 8000)
        if max(map(abs, samples[cut:]), default=0) > 104:  # -50 dBFS
            raise ValueError(f"{name}: cue ends over audible material, check the cut")
        ref = envelope(samples[:cut])
        expected = round(start / fps * 100)
        score, delay = alignment(mix, ref, expected)
        if score < 0.60:
            raise ValueError(f"{name}: weak voice match ({score:.2f}), listen and check the source mix")
        # Allow up to two video frames, with one 10 ms bin of measurement precision.
        if abs(delay) > max(1, math.ceil(200 / fps)):
            raise ValueError(f"{name}: voice is shifted by {delay * 10:+} ms against the timeline")
        offsets.append(abs(delay) * 10)
    return {"voice_cues": len(cues), "max_voice_offset_ms": max(offsets)}
