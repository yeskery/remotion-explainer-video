[English](./README.md) | 简体中文

# Remotion 科普与动画视频 Skill (`remotion-explainer-video`)

一个用于 AI Coding Agent 的技能包（Skill），专门用于在 [Remotion](https://www.remotion.dev/) 中制作 **1080p 科学/数学科普、算法原理演示与动效图形视频**。内置「先确认大纲与口播脚本再开拍」机制、5 套去 AI 味的精选视觉风格、免费跨平台神经网络配音、自适应字幕、零依赖程序化立体声音频合成以及分幕静帧视觉质检流程。

---

## 核心特性

- **强制「大纲与口播脚本确认关卡」**：在新建工程、写 React 动画组件、合成语音或渲染 MP4 之前，先输出分幕大纲、核心视觉隐喻、逐幕口播与字幕文案及音频规划，待用户确认或微调后再执行，避免浪费算力与渲染时间。
- **5 套非 AI 味精选视觉风格**（内置交互式 HTML 画廊模板 [`resources/style-preview-template.html`](./resources/style-preview-template.html)，可在浏览器先预览对比）：

  | 编号 | 风格名称 | 视觉语言特点 | 适用题材 |
  | :---: | :--- | :--- | :--- |
  | **A** | **复古孔版印刷 / 科学绘本风** | 棉纸底 `#F4EFE6`、`1.5px` 版画外框、衬线主标题、群青 + 朱红套印 | 数学证明、几何推导、科学史科普 |
  | **B** | **暖阳绘本 / 明快插画风** | 杏子暖阳渐变、圆润白卡、青绿 + 珊瑚橙 + 琥珀金 | 大众科普、通识教育、友好型产品介绍 |
  | **C** | **复古墨绿黑板 / 奶油粉笔风** | 橡木课堂边框、墨绿黑板 `#1E3A34`、粉笔槽与虚线高亮框 | 课堂讲授、公式分步推导、编程教学 |
  | **D** | **瑞士画廊 / 极简留白风** | 画廊浅灰 `#F5F5F7`、大面积留白、`1.5px` 极细分割线、国际橙焦点 | 设计/建筑解读、极简数据简报 |
  | **E** | **Vox / 包豪斯杂志拼贴风** | 燕麦点阵纸 `#FAF7F2`、`3.5px` 粗黑描边、硬偏移阴影、钴蓝 + 番茄红 + 明黄块 | 短视频算法拆解、硬核科技/社科解释 |

- **免费跨平台神经网络配音 + 风格自适应字幕**：
  - [`scripts/generate-voice.py`](./scripts/generate-voice.py) 支持 **Windows / macOS / Linux**，直接调用微软 Edge 免费神经网络朗读接口（默认 `zh-CN-XiaoxiaoNeural` 暖调自然女声 `+8%` 语速，可选 `zh-CN-YunxiNeural` 男声），自动调用 Remotion 自带或系统 `ffprobe` 测量精确时长，输出不重叠的音频片段与 `voiceManifest.ts`。
  - [`resources/SubtitleBar.tsx`](./resources/SubtitleBar.tsx) 会随 `themeId`（`A`–`E`）自动切换对应的字幕样式，并使用 Remotion 纯帧插值动效。
- **零依赖立体声 BGM + 音效合成**：[`scripts/generate-audio.mjs`](./scripts/generate-audio.mjs) 纯 Node.js 生成立体声背景音乐（`calm` 96 BPM / `tech` 120 BPM）与同步动作音效（`step.wav`、`click.wav`、`lock.wav`、`whoosh.wav`）。
- **静帧视觉质检（Still-Frame QA）**：全量渲染 MP4 前，每一幕至少渲染 1 帧含字幕的静态图进行排版、字体和遮挡检查。

---

## 目录结构

```text
remotion-explainer-video/
├── SKILL.md                             # Skill 核心执行手册与工作流规范
├── references/
│   └── themes.md                        # 5 套视觉风格（A–E）详细设计规范
├── resources/
│   ├── theme-tokens.ts                  # TypeScript 主题色板、字体与阴影 Token
│   ├── SubtitleBar.tsx                  # 适配 A–E 五种风格的 Remotion 字幕组件
│   └── style-preview-template.html      # 可在浏览器交互对比 5 种风格的 HTML 模板
├── scripts/
│   ├── generate-voice.py                # 跨平台 edge-tts 配音 + voiceManifest.ts 生成脚本
│   └── generate-audio.mjs               # 零依赖立体声 BGM + SFX WAV 生成脚本
├── README.md
└── README.zh-CN.md
```

---

## 安装方式

将本仓库克隆到你的 Agent 全局或项目 Skill 目录即可启用：

```bash
# Antigravity / Gemini 全局 skills 目录
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.gemini/config/skills/remotion-explainer-video

# 或通用 ~/.agents/skills 目录
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.agents/skills/remotion-explainer-video
```

### 环境依赖

- **Node.js `>= 18`**（运行 Remotion 与 `scripts/generate-audio.mjs`）
- **Python `>= 3.9`** + `edge-tts`（启用口播配音时需要）：
  ```bash
  python -m pip install -U edge-tts
  ```

---

## 独立脚本用法

### 1. 生成免费神经网络配音与字幕时间表（`edge-tts`）

准备 JSON 台词文件（格式：`[{ "id": "vo-01", "preferred_frame": 8, "tts": "...", "subtitle": "..." }]`），然后执行：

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

### 2. 生成程序化立体声 BGM 与音效

```bash
node scripts/generate-audio.mjs --out ./public/audio --duration 30 --mood calm
```

- `--mood calm`：柔和电钢 + 铺底合成器 + 铃音（96 BPM `Dmaj7–Bm7–Gmaj7–A6`），适合数理科普。
- `--mood tech`：清脆交互拨弦 + 低音律动 + 琶音（120 BPM `Am9–Fmaj7–Cmaj9–G6`），适合算法与 UI 演示。
