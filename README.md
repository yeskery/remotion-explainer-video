English | [简体中文](README.zh-CN.md)

# Remotion Explainer Video · 2.0

Use [SKILL.md](SKILL.md) to create and revise explainers, algorithm animations, data stories and product motion graphics in Remotion. The invocation name is `remotion-explainer-video`.

- **Direct production.** When the user delegates creative choices, choose a concept and proceed through animation, sound and verification.
- **Review first.** When the user requests a script or an approval point, show the relevant material and stop at that stage.
- **Revisions.** Respect the requested scope and approved content. Give a new version its own composition ID and output path.

## Styles

| Style | Name | Aesthetic Grammar | Best For |
| :---: | :--- | :--- | :--- |
| **A** | **Risograph Editorial Print** (`复古孔版印刷`) | Cotton paper `#F4EFE6`, `1.5px` folio frame, serif headings, ultramarine + vermilion ink | Math proofs, geometry, classical physics |
| **B** | **Sunny Geometric Illustration** (`暖阳绘本风`) | Warm apricot gradient, soft rounded cards, teal + coral + marigold | General science, youth education, friendly explainers |
| **C** | **Artisan Chalkboard** (`复古墨绿黑板`) | Oak classroom border, pine-green chalkboard `#1E3A34`, chalk tray & dashed callouts | Classroom lectures, step-by-step derivations |
| **D** | **Swiss Minimalist** (`瑞士画廊留白`) | Light stone `#F5F5F7`, generous negative space, `1.5px` hairlines, International Orange | Design/architecture stories, clean data briefings |
| **E** | **Bauhaus Magazine Pop** (`包豪斯拼贴风`) | Oat dot-matrix `#FAF7F2`, thick `#18181B` borders, hard offset shadows, cobalt + red + yellow | Social short videos, algorithm & tech breakdowns |

[Preview gallery](resources/style-preview-template.html) · [Art direction](references/themes.md) · [Shot design](references/direction.md)

## Installation

Clone the repository into one of your agent’s skill directories. Choose one command for your setup.

```bash
# Codex
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.codex/skills/remotion-explainer-video

# Antigravity / Gemini
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.gemini/config/skills/remotion-explainer-video

# Agents that discover skills in ~/.agents/skills
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.agents/skills/remotion-explainer-video
```

Keep the entire directory together. The skill loads its references, scripts and resources by relative path.

## Tools

Use a Node.js version compatible with the Remotion project. The audio generator uses built-in Node modules. The voice and MP4 tools use Python 3.9+ and the project's FFmpeg and ffprobe, with system binaries as a fallback. Online narration requires `edge-tts`.

- [Narration](scripts/generate-voice.py) supports local clip reuse, a frame budget and a reserved tail. The timeline also drives [captions](resources/SubtitleBar.tsx).
- [Stereo audio](scripts/generate-audio.mjs) includes calm, tech, groove and tension presets, BPM control, optional ambience and foley.
- [MP4 checks](scripts/finish-video.py) measure track timing, frames, decoding, loudness and optional voice alignment. Extract before/at/after stills around shot changes for visual inspection.

Install online narration support with `python -m pip install -U edge-tts`. Use `--reuse-audio` with existing MP3 clips for offline timing. See the [production guide](references/production.md) for commands. Each command-line tool also supports `--help` in English.
