---
name: remotion-explainer-video
description: >-
  Creates animated science/math explainers, data visualizations, and product motion-graphics
  videos using Remotion with a mandatory outline & narration-script confirmation gate before
  production, 5 curated non-AI-slop visual styles (A: Risograph Editorial Print, B: Sunny Geometric
  Illustration, C: Artisan Chalkboard, D: Swiss Minimalist Gallery, E: Bauhaus Magazine Pop),
  cross-platform free neural voiceover (edge-tts) + synced subtitles, procedural stereo audio
  synthesis, and still-frame visual QA. Activate whenever the user wants to make a science/math
  explainer video (科普视频), algorithm/concept animation, or Remotion motion video in a selectable
  visual style.
---

# Remotion Explainer Video (`remotion-explainer-video`)

Build 1080p animated explainer and motion-graphics videos in Remotion with an **outline & script approval gate before building**, 5 distinct editorial/illustration art directions (avoiding generic dark-neon "AI slop"), cross-platform free neural voiceover + synced subtitles, synthesized BGM + SFX, and mandatory still-frame visual inspection before full export.

---

## Workflow

### Step 1: Brief, Style & Audio Mode Selection
1. If the user has not chosen a visual style yet, present the 5 curated styles (using `ask_question` or a concise menu) so they can pick one (or combine elements):
   - **Style A · 复古孔版印刷 / 科学绘本风** (`Risograph Editorial Print`) — cotton paper `#F4EFE6`, serif headlines, `1px` folio frame, ultramarine + vermilion ink.
   - **Style B · 暖阳绘本 / 明快插画风** (`Sunny Geometric Illustration`) — warm peach-apricot gradient, soft rounded cards, teal + coral + marigold.
   - **Style C · 复古墨绿黑板 / 奶油粉笔课堂风** (`Artisan Chalkboard`) — oak-wood classroom border, pine-green chalkboard `#1E3A34`, chalk-yellow & mint dashed callouts.
   - **Style D · 瑞士画廊 / 极简留白风** (`Swiss Minimalist`) — light stone `#F5F5F7`, generous negative space, hairline dividers, charcoal ink + International Orange.
   - **Style E · Vox / 包豪斯杂志拼贴风** (`Bauhaus Magazine Pop`) — oat dot-matrix `#FAF7F2`, thick `#18181B` borders, hard offset shadows, cobalt + tomato + yellow blocks.
2. If the user wants to preview the styles interactively before rendering MP4, copy [style-preview-template.html](./resources/style-preview-template.html) into their workspace (or adapt its SVG scenes to their topic) so they can open it in a browser.
3. Confirm the **topic**, **aspect ratio** (`1920×1080` default `16:9`, or `1080×1920` for `9:16`), **target duration** (e.g. `15s`–`45s` at `30fps`), and **audio mode**:
   - **Voiceover + Subtitles (Recommended for explainers)**: free cross-platform `edge-tts` neural voice (`zh-CN-XiaoxiaoNeural` warm natural female at `+8%` by default, or `zh-CN-YunxiNeural` crisp male) + synced style-matched `<SubtitleBar>` + ducked BGM & SFX.
   - **BGM + SFX Only**: procedural stereo BGM + animation SFX with on-screen labels only.

### Step 2: Video Outline & Narration Script — Mandatory Confirmation Gate (HARD STOP)
**Never scaffold Remotion files, write React scenes, synthesize audio, or render frames/MP4 until the user confirms the video outline and script.** This avoids wasting compute and rendering time on unaligned pacing or copy.

1. Draft and present a clean, scannable **视频大纲与分幕口播脚本** in plain text/markdown:
   - **基础设定**：主题、选定风格（A–E）、画幅与帧率、预计总时长（需给口播留足呼吸余量；在 Step 4 配音定稿前，**切勿在标题/副标题里写死诸如「30 秒看懂」之类的时间数字**）、音频模式与配音音色/语速（或纯 BGM 模式）。
   - **分幕大纲与口播脚本表（3–4 幕，按 15 帧转场衔接）**：
     - **Act 1 · Hook / 直觉引入**：具体视觉隐喻或痛点对比（如顺序查找翻车、滚动的圆、实时交互光标），先立直觉再出公式。
     - **Act 2 · Core Mechanism / 核心机制**：精确数学/算法数据驱动的逐步演示（禁止静态列表幻灯片），并用简洁边界条件说明收尾（如“找到目标或范围为空停止”）。
     - **Act 3 · Convergence / 高潮与量级验证**：动态图表、收敛过程、锁定数值或复杂度/大数据量级对比（如从 16 到 10 亿的差距），让观众同时看懂“怎么算”和“为什么快”。
     - **Act 4 · Recap / 总结收束**：精炼核心徽章 + 3 张带极简几何图解的总结卡片，淡入收尾到 `theme.fadeColor`。
     - 每幕列出：**预计时间段**、**核心画面与动效设计**、**口播旁白与屏幕字幕文案**——坚持 **「一句口播对应一个视觉节拍（8–16 字为宜）」**，绝不把两步推导硬塞进同一句长口播里，确保语速从容且字幕单行可读。
   - **音频与氛围规划**：BGM 情绪（`calm` 或 `tech`）以及各关键动画节点的音效触发点。
2. **STOP and ask the user to confirm or revise** (e.g., 确认开拍 / 调整某幕台词或节奏 / 更改风格与时长).
3. *Exception*: Only skip pausing here if the user explicitly asks to skip script review and render immediately.

### Step 3: Project Setup & Theme Assets
1. Reuse an existing Remotion workspace if present, or scaffold a new one with:
   - `remotion`, `@remotion/cli`, `@remotion/transitions`, `react`, `react-dom`, and devDependencies `typescript`, `@types/react`.
2. Copy [theme-tokens.ts](./resources/theme-tokens.ts) into the project's `src/` (and copy [SubtitleBar.tsx](./resources/SubtitleBar.tsx) alongside it when subtitles are enabled). Read [themes.md](./references/themes.md) to implement the selected style's exact backdrop layer (folio border for `A`, sunlit halos for `B`, oak wood frame + chalk tray for `C`, gallery hairlines for `D`, dot matrix + hard offset shadows for `E`).
3. Keep `themeId` configurable via `defaultProps` in `src/Root.tsx` so switching or rendering multiple styles is instant.

### Step 4: Audio Generation (Voiceover First, Then BGM + SFX)
1. **If Voiceover is enabled — synthesize voiceover FIRST** so exact spoken durations drive scene length cleanly:
   - Save the user-approved cues as a JSON file (e.g. `scripts/vo-cues.json`) containing `[{ "id": "vo-01", "preferred_frame": 8, "tts": "...", "subtitle": "..." }, ...]`.
     - Put spoken Chinese numbers in `tts` (e.g. `"六十三"`, `"一比十三"`) when helpful for natural pronunciation, and keep crisp numerals/units in `subtitle` (`"63"`, `"16 个数找 63"`).
   - Run [generate-voice.py](./scripts/generate-voice.py) (works identically on Windows, macOS, and Linux via free `edge-tts` + Remotion's bundled `ffprobe` or system `ffprobe`):
     ```powershell
     python "<skill-dir>/scripts/generate-voice.py" `
       --script scripts/vo-cues.json `
       --out-audio public/audio-vo `
       --public-prefix audio-vo `
       --out-manifest src/<topic>/voiceManifest.ts `
       --project-root . `
       --voice zh-CN-XiaoxiaoNeural `
       --rate "+8%"
     ```
     *(On macOS/Linux use `python3` and standard `/` paths.)*
   - Inspect `VOICE_TOTAL_END_FRAME` in the generated `voiceManifest.ts` and adjust `durationInFrames` (leaving `>= 60–90` frames for the outro tail) and act durations so **every narration line finishes naturally without clipping or speeding up audio**.
2. **Generate procedural stereo BGM + SFX** into `<project>/public/audio/` using [generate-audio.mjs](./scripts/generate-audio.mjs), matching `--duration` to `Math.ceil(totalFrames / 30)`:
   ```powershell
   node "<skill-dir>/scripts/generate-audio.mjs" --out "<project>/public/audio" --duration 42 --mood calm
   ```
   - Use `--mood calm` (96 BPM `Dmaj7–Bm7–Gmaj7–A6`) for science/math explainers, or `--mood tech` (120 BPM `Am9–Fmaj7–Cmaj9–G6`) for UI/algorithm/product demos.
3. **Audio Mix Ratios**:
   - **With Voiceover**: Voiceover `<Audio volume={1.0} />`, duck BGM to `volume={0.14}`–`0.18`, SFX `0.25`–`0.40`.
   - **Without Voiceover**: BGM `volume={0.42}`–`0.44`, SFX `0.35`–`0.55`.

### Step 5: Build Data-Driven Scenes & Synced Subtitles
1. Implement the approved 3–4 narrative acts using `<TransitionSeries>` and 15-frame `<TransitionSeries.Transition>` transitions, driven by exact math/algorithm state and Remotion `spring()` / `interpolate()`.
2. **Editorial Layout & Visual Craft Checklist**:
   - **Consistent Editorial Framing**: Add a crisp top masthead bar (left topic badge + right current chapter title) and a thin bottom chapter progress bar (positioned cleanly above the subtitle safe zone) so all acts feel like one cohesive editorial piece.
   - **Bold Visual Anchors on Act 1 & Act 4**: Never leave Act 1 as plain centered text—pair the headline with a style-authentic hero geometric graphic or live visual preview. On Act 4 Recap, render 3 substantial takeaway cards with crisp inline geometric/SVG mini-illustrations rather than tiny text-only pills.
   - **Generous Scale Over Cramped Grids**: Prefer larger, bold elements (e.g. `9–12` generous array tiles when illustrating step-by-step mechanics) so numbers, pointers, and labels remain effortless to read even on mobile screens.
   - **Clean Transitions Without Text Ghosting**: Avoid naive overlapping `0→1` / `1→0` opacity crossfades between two text-dense scenes. Prefer directional `slide()` / `wipe()` transitions or staggered fade-out-then-in (outgoing scene fades out in the first `35%`, incoming text fades in after `55%`) to eliminate mid-transition text ghosting.
3. **Subtitle Safe-Zone Rule**: When `<SubtitleBar>` is enabled, reserve `90–100px` bottom clearance in every act's layout (`paddingBottom` or raised chart baselines, keeping bottom progress lines above the subtitle pill) so captions never cover cards, axes, or chalk trays.
4. Mount audio cues & subtitles in the main composition:
   ```tsx
   {VOICE_CUES.map((cue) => (
     <Sequence key={cue.id} from={cue.startFrame} durationInFrames={cue.durationFrames}>
       <Audio src={staticFile(cue.file)} volume={1.0} />
     </Sequence>
   ))}
   <SubtitleBar cues={VOICE_CUES} themeId={themeId} />
   ```
5. Align `<Sequence from={frame}><Audio src={staticFile('audio/lock.wav')} ... /></Sequence>` (`step.wav`, `click.wav`, `whoosh.wav`) to exact animation beats.

### Step 6: Type-Check & Still-Frame Visual QA
1. Run `npm.cmd run typecheck` on Windows (or `npm run typecheck` on macOS/Linux). Must exit `0`.
2. Render at least **1 representative still frame per act** (`npx.cmd remotion still src/index.ts <CompositionId> out/preview-<n>.png --frame=<f>`). When subtitles are enabled, choose frames inside active `VOICE_CUES` windows so subtitles are visible in the stills.
3. Visually inspect **every** preview PNG with `read_file` to verify:
   - Chinese characters render cleanly without missing glyphs or ugly serif fallback.
   - Zero overlapping labels, clipped borders, or graph text spilling outside containers.
   - Subtitles sit cleanly inside the safe zone with high contrast against the chosen style.
   - **Copy vs. duration consistency & transition cleanliness**: No stale hardcoded time claims (e.g. `"30 秒"` left over if voiceover extended runtime to `42s`), and no mid-transition text ghosting.
4. Fix any defect, re-run `typecheck`, and re-inspect affected frames before full render.

### Step 7: Render Final MP4 & Verify
1. Render with `npx.cmd remotion render src/index.ts <CompositionId> out/<output>.mp4` (or `npx remotion render ...` on macOS/Linux).
2. Verify the output file exists and has a non-zero size (`Get-Item out/<output>.mp4` or `ls -lh out/<output>.mp4`).
3. Present clickable `file:///` links to the `.mp4` and editable source files, plus the Remotion Studio preview command (`npm.cmd run dev` / `npm run dev`).

---

## Critical Engineering Rules & Pitfalls
- **Mandatory Outline/Script Confirmation**: Always present the storyboard outline + narration script first and wait for approval before building scenes, running TTS, or rendering MP4—unless the user explicitly waives confirmation.
- **Cross-Platform Commands**: On Windows PowerShell use `npm.cmd` and `npx.cmd` (`npm.ps1` is often blocked by ExecutionPolicy) and never chain with `&&` in PowerShell 5.1 (use `; if ($LASTEXITCODE -eq 0) { ... }`). On macOS/Linux use standard `npm`, `npx`, and `python3`.
- **Free Cross-Platform `edge-tts` Best Practices**:
  - `edge-tts` is completely free (no API key or billing) and works on Windows, macOS, and Linux, though it is an unofficial Edge Read-Aloud client (great for personal/learning/explainer videos; use official Azure AI Speech or paid APIs for high-concurrency commercial SLA).
  - If `edge-tts` fails with HTTP `403` / `WSServerHandshakeError`, upgrade it: `python -m pip install -U edge-tts`.
  - Keep `rate` natural (`+0%` to `+10%`, default `+8%` on `zh-CN-XiaoxiaoNeural`). Never compress long speech into a fixed short duration using ffmpeg `atempo` (which creates unnatural fast/robotic audio)—extend scene frames instead.
- **Remotion Bundled `ffmpeg` Limits**: Do not rely on optional filters such as `silenceremove` or `areverse` in Remotion's bundled `ffmpeg` binary; keep TTS trimming natural via `VOICE_CUES` gap scheduling.
- **Offline Chinese Fonts**: Never fetch remote Google Fonts. Use local font stacks (`'Segoe UI', 'Microsoft YaHei', 'PingFang SC', sans-serif`, `Georgia, 'STSong', 'SimSun', 'Songti SC', serif`, and `'Cascadia Code', 'Consolas', monospace`).
- **Remotion Motion Rules**: Never use CSS `transition` or `@keyframes`. Drive all motion via `useCurrentFrame()`, `interpolate(..., { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })`, `spring()`, and `Easing`.
- **React Inline `border` Shorthand Trap**: Never combine `border: theme.cardBorder` with `borderTop: undefined` or `borderBottom: undefined` in the same style object (it can strip top/bottom borders). Use mutually exclusive spread objects instead: `...(isSwiss ? { borderTop: '...', borderBottom: '...' } : { border: theme.cardBorder })`.
- **Render Performance**: Avoid full-screen `1920×1080` SVG `feTurbulence` filters across hundreds of frames; use lightweight CSS `radial-gradient` / `linear-gradient` patterns for paper grain, dot grids, and chalk smudges.
