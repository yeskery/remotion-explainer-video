English | [简体中文](./README.zh-CN.md)

# Remotion Explainer Video Skill

An AI coding agent skill for creating **1080p animated science/math explainers, algorithm visualizations, and motion-graphics videos** in [Remotion](https://www.remotion.dev/), featuring curated non-AI-slop art directions, a mandatory outline & script confirmation gate, free cross-platform neural voiceovers, synced subtitles, and procedural stereo audio.

---

## Core Features

- **Mandatory Outline & Narration Script Confirmation Gate**: Drafts a concise 3–4 act storyboard, visual metaphor plan, and narration script table and pauses for user sign-off *before* scaffolding code, synthesizing audio, or rendering MP4s—saving compute and iteration time.
- **5 Curated Non-AI-Slop Visual Styles** (with an interactive HTML gallery preview in [`resources/style-preview-template.html`](./resources/style-preview-template.html)):

  | Style | Name | Aesthetic Grammar | Best For |
  | :---: | :--- | :--- | :--- |
  | **A** | **Risograph Editorial Print** (`复古孔版印刷`) | Cotton paper `#F4EFE6`, `1.5px` folio frame, serif headings, ultramarine + vermilion ink | Math proofs, geometry, classical physics |
  | **B** | **Sunny Geometric Illustration** (`暖阳绘本风`) | Warm apricot gradient, soft rounded cards, teal + coral + marigold | General science, youth education, friendly explainers |
  | **C** | **Artisan Chalkboard** (`复古墨绿黑板`) | Oak classroom border, pine-green chalkboard `#1E3A34`, chalk tray & dashed callouts | Classroom lectures, step-by-step derivations |
  | **D** | **Swiss Minimalist** (`瑞士画廊留白`) | Light stone `#F5F5F7`, generous negative space, `1.5px` hairlines, International Orange | Design/architecture stories, clean data briefings |
  | **E** | **Bauhaus Magazine Pop** (`包豪斯拼贴风`) | Oat dot-matrix `#FAF7F2`, thick `#18181B` borders, hard offset shadows, cobalt + red + yellow | Social short videos, algorithm & tech breakdowns |

- **Cross-Platform Free Neural Voiceover & Synced Subtitles**: [`scripts/generate-voice.py`](./scripts/generate-voice.py) runs on **Windows, macOS, and Linux** via free Microsoft Edge Read-Aloud neural voices (`edge-tts`, e.g. `zh-CN-XiaoxiaoNeural` / `zh-CN-YunxiNeural`) and probes exact clip durations using Remotion's bundled `ffprobe` (or system `ffprobe`) to generate non-overlapping `VOICE_CUES` + [`resources/SubtitleBar.tsx`](./resources/SubtitleBar.tsx) auto-styled for Styles A–E.
- **Zero-Dependency Procedural Stereo Audio**: [`scripts/generate-audio.mjs`](./scripts/generate-audio.mjs) synthesizes stereo BGM (`--mood calm` at 96 BPM or `--mood tech` at 120 BPM) plus animation sound effects (`step.wav`, `click.wav`, `lock.wav`, `whoosh.wav`) directly into `.wav` files.
- **Mandatory Still-Frame Visual QA**: Renders representative still frames from every act (with active subtitles when enabled) and inspects them visually before full MP4 export.

---

## Repository Structure

```text
remotion-explainer-video/
├── SKILL.md                             # Main agent runbook & workflow instructions
├── references/
│   └── themes.md                        # Exact visual tokens & layout grammar for Styles A–E
├── resources/
│   ├── theme-tokens.ts                  # Typed TypeScript color/typography/shadow tokens
│   ├── SubtitleBar.tsx                  # Style-adaptive Remotion subtitle component (A–E)
│   └── style-preview-template.html      # Standalone interactive browser preview of all 5 styles
├── scripts/
│   ├── generate-voice.py                # Cross-platform edge-tts synthesizer + voiceManifest.ts generator
│   └── generate-audio.mjs               # Zero-dependency procedural stereo BGM + SFX WAV generator
├── README.md
└── README.zh-CN.md
```

---

## Installation

Clone this skill directory into your coding agent's global or project skills folder:

```bash
# Antigravity / Gemini config skills directory
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.gemini/config/skills/remotion-explainer-video

# Or generic ~/.agents/skills directory
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.agents/skills/remotion-explainer-video
```

### Prerequisites

- **Node.js `>= 18`** (for Remotion and `scripts/generate-audio.mjs`)
- **Python `>= 3.9`** + `edge-tts` (only needed when neural voiceover is enabled):
  ```bash
  python -m pip install -U edge-tts
  ```

---

## Standalone CLI Usage

### 1. Synthesize Voiceover + Remotion Manifest (`edge-tts`)

Prepare a JSON cue list (`[{ "id": "vo-01", "preferred_frame": 8, "tts": "...", "subtitle": "..." }]`), then run:

```bash
python3 scripts/generate-voice.py \
  --script scripts/vo-cues.json \
  --out-audio public/audio-vo \
  --public-prefix audio-vo \
  --out-manifest src/voiceManifest.ts \
  --project-root . \
  --voice zh-CN-XiaoxiaoNeural \
  --rate "+8%"
```

### 2. Generate Procedural Stereo BGM + SFX

```bash
node scripts/generate-audio.mjs --out ./public/audio --duration 30 --mood calm
```

- `--mood calm`: warm electric piano + pad + bells (96 BPM `Dmaj7–Bm7–Gmaj7–A6`) for math/science explainers.
- `--mood tech`: crisp UI plucks + warm bass + sparkle arps (120 BPM `Am9–Fmaj7–Cmaj9–G6`) for algorithm/UI demos.
