[English](README.md) | 简体中文

# Remotion 科普与动画视频 · 2.0

用 Remotion 制作科普、算法、数据和产品动效。适合直接出片、先审稿和改版。入口为 [SKILL.md](SKILL.md)，技能名为 `remotion-explainer-video`。

- **全自动**　“做一支 30 秒的递归动画，你自由发挥，直接出片。” 技能从三种创意中选取合适的拍法，完成配音、动效和成片检查。
- **先审稿**　“为小学生讲日食，先把脚本给我看。” 技能提供可确认的分镜和台词，在要求的阶段暂停。
- **修订**　“保留旁白，重做核心演示。” 技能按指定范围复用项目与素材，换版时另存成片。

## 视觉风格

| 编号 | 风格名称 | 视觉语言特点 | 适用题材 |
| :---: | :--- | :--- | :--- |
| **A** | **复古孔版印刷 / 科学绘本风** | 棉纸底 `#F4EFE6`、`1.5px` 版画外框、衬线主标题、群青 + 朱红套印 | 数学证明、几何推导、科学史科普 |
| **B** | **暖阳绘本 / 明快插画风** | 杏子暖阳渐变、圆润白卡、青绿 + 珊瑚橙 + 琥珀金 | 大众科普、通识教育、友好型产品介绍 |
| **C** | **复古墨绿黑板 / 奶油粉笔风** | 橡木课堂边框、墨绿黑板 `#1E3A34`、粉笔槽与虚线高亮框 | 课堂讲授、公式分步推导、编程教学 |
| **D** | **瑞士画廊 / 极简留白风** | 画廊浅灰 `#F5F5F7`、大面积留白、`1.5px` 极细分割线、国际橙焦点 | 设计/建筑解读、极简数据简报 |
| **E** | **Vox / 包豪斯杂志拼贴风** | 燕麦点阵纸 `#FAF7F2`、`3.5px` 粗黑描边、硬偏移阴影、钴蓝 + 番茄红 + 明黄块 | 短视频算法拆解、硬核科技/社科解释 |

[风格预览](resources/style-preview-template.html) · [美术规范](references/themes.md) · [导演与镜头设计](references/direction.md)

## 安装

根据使用的工具选择一条命令，将仓库克隆到对应的技能目录。

```bash
# Codex
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.codex/skills/remotion-explainer-video

# Antigravity / Gemini
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.gemini/config/skills/remotion-explainer-video

# 支持 ~/.agents/skills 的工具
git clone https://github.com/yeskery/remotion-explainer-video.git ~/.agents/skills/remotion-explainer-video
```

手动安装时请保留整个目录。技能通过相对路径加载参考文档、脚本和资源。

## 环境与脚本

使用兼容项目的 Node.js 和 Remotion。配乐脚本使用 Node.js 内置模块，语音与成片检查使用 Python 3.9+。在线合成需要 `edge-tts`，测时和验收优先使用项目自带的 FFmpeg 与 ffprobe。

- [旁白时间表](scripts/generate-voice.py) 支持复用已有音频、总帧数限制、尾声预留，输出与字幕组件共用的时间表。
- [立体声配乐](scripts/generate-audio.mjs) 支持 calm、tech、groove、tension，自选速度、环境声与动作音效。
- [成片检查](scripts/finish-video.py) 校验音画时长、帧率、分辨率、解码、响度与旁白位置，可按指定动作抽取三连帧供目检。

在线配音可用 `python -m pip install -U edge-tts` 安装依赖。已有 MP3 时可加 `--reuse-audio` 离线测时。完整命令和适用条件见 [制作与验收手册](references/production.md)。
