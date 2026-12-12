# Visual Style Specifications (Styles A–E)

Use these as art directions. Keep visual meaning stable across shots. If the ending fades to paper, match `theme.fadeColor`. A held result or a motivated cut can also close a scene.

## 构图、材质与动作

| 风格 | 主体与空间 | 适合的连续动作 |
|---|---|---|
| A 孔版印刷 | 主图占据跨页中心，文字贴近所指对象。用局部网点、少量套印偏移表现纸墨，细线与文字保持清晰。 | 先印轮廓，再分色补出关键区域。两幅图可沿共有的基线翻页。 |
| B 暖阳绘本 | 主体有清楚的剪影，用前景遮挡与远景明度区分空间。局部暖光给出方向。 | 沿弧线拾取、放下物体，接触时短促回弹。镜头跟随实物跨越前后景。 |
| C 黑板粉笔 | 保留推导所需的前一步。板书两侧分别安排已知量和变化量，粉尘只在书写、擦除处出现。 | 按笔顺揭示线段和符号。圈出变化量，擦掉失效部分，让下一步在原位置继续。 |
| D 瑞士画廊 | 用非对称栏宽、基线、留白组织文字与主图。国际橙只标记当前焦点。 | 对齐同一刻度平移或重排，用细线牵引视线，精确停住，避免弹跳干扰读数。 |
| E 包豪斯拼贴 | 大字和单个几何主体形成张力。用纸套切口、唱针轴心、局部印纹等可辨认细节建立物性。按题材另选主体。 | 让剪纸沿同一边缘抽出、翻转或重新排列。以圆形、斜切面或色块接续下个动作，硬阴影跟随实体。 |

以 1920×1080 为以下尺寸的参考。手机竖屏优先重排为上下关系，保持主体、关键对照与字幕的可读尺寸。先检查最大值、最长文本和最拥挤的一帧。原始形状较多时使用缩放镜头、分组或局部放大。

---

## Style A · 复古孔版印刷 / 科学绘本风 (`Risograph Editorial Print`)
- **Best for**: Math proofs, classical physics, historical science stories, geometry.
- **Background & Texture**: Warm cotton paper `#F4EFE6` with subtle dot paper grain (`radial-gradient(rgba(87, 83, 78, 0.08) 1px, transparent 1px)`, `18px 18px`).
- **Framing**: `1.5px solid #1A1A1A` outer folio border (`inset: 28px`) with crisp corner metadata (`PLATE · EDITION`, `d = 1.000`).
- **Typography**: Serif display headlines (`Georgia, 'STSong', 'SimSun', 'Songti SC', serif`), clean sans body, monospace tabular numbers.
- **Colors**: Ink `#1A1A1A`, muted `#57534E`, primary/lower `#1D4ED8` (Ultramarine), secondary/upper `#DC4C2E` (Vermilion), locked `#DBEAFE` / `#1E3A8A`.
- **Shapes**: Sharp `0px` corners, `1.5px solid #1A1A1A` hairline borders, **zero shadows**.

---

## Style B · 暖阳绘本 / 明快插画风 (`Sunny Geometric Illustration`)
- **Best for**: General-audience science, children/youth education, friendly product explainers.
- **Background & Texture**: Warm sunlit apricot gradient (`linear-gradient(135deg, #FFF9EE 0%, #FFEAD0 100%)`) + soft translucent decorative circles (`rgba(255, 183, 3, 0.16)`, `rgba(0, 166, 166, 0.08)`).
- **Typography**: Friendly sans-serif throughout + tabular monospace for live numbers.
- **Colors**: Ink `#1D2B4F`, muted `#5B6B82`, primary/lower `#00A6A6` (Teal), secondary/upper `#FF6B57` (Coral), gold `#FFB703`, locked `#CCFBF1` / `#115E59`.
- **Shapes**: Generous rounded cards (`borderRadius: 28`, `pillRadius: 999`), `3px solid #F8DCC0` warm borders, soft shadows (`0 14px 34px rgba(29, 43, 79, 0.07)`).

---

## Style C · 复古墨绿黑板 / 奶油粉笔课堂风 (`Artisan Chalkboard`)
- **Best for**: Classroom lectures, step-by-step derivations, coding/math tutorials.
- **Background & Texture**: Pine-green chalkboard `#1E3A34` with faint chalk-dust radial smudges (`rgba(247, 243, 232, 0.05)`).
- **Framing**: Realistic oak wood classroom border (`border: 20px solid #6B4423`, inner bevel `boxShadow: inset 0 0 0 8px #8B5E34`) + bottom chalk tray (`#5C3A1E`) with white & yellow chalk sticks.
- **Colors**: Cream chalk `#F7F3E8`, sage muted `#A8C6BC`, mint chalk `#7DD3C0`, butter yellow chalk `#F6D576`.
- **Shapes**: Dashed chalk boxes (`2px dashed rgba(247, 243, 232, 0.32)`), `borderRadius: 10`, **zero drop shadows**.

---

## Style D · 瑞士画廊 / 极简留白风 (`Swiss Minimalist / Dieter Rams`)
- **Best for**: Design/architecture explainers, high-end brand storytelling, clean data briefings.
- **Background & Texture**: Clean gallery light gray `#F5F5F7` with two subtle `1.5px solid #D2D2D7` top & bottom structural rules (`left: 86, right: 86, top/bottom: 44`).
- **Typography**: High-contrast scale hierarchy, generous whitespace.
- **Colors**: Jet ink `#111111`, muted `#6E6E73`, lower `#52525B`, focal International Orange `#FF4F00`, rule gray `#D2D2D7`.
- **Shapes**: Unboxed transparent sections separated by `1.5px solid #D2D2D7` horizontal hairlines (never wrap Swiss layouts in heavy rounded cards); sharp `0px` corners where tiles/pills are needed.

---

## Style E · Vox / 包豪斯杂志拼贴风 (`Bauhaus Magazine Pop`)
- **Best for**: Social short videos, fast-paced explainers, economics/history/tech breakdowns.
- **Background & Texture**: Warm oat paper `#FAF7F2` with crisp dot matrix (`radial-gradient(rgba(24, 24, 27, 0.13) 1.5px, transparent 1.5px)`, `28px 28px`).
- **Colors**: Carbon `#18181B`, muted `#3F3F46`, Cobalt Blue `#2563EB`, Tomato Red `#EF4444`, Sunflower Yellow `#FACC15`.
- **Shapes**: Sharp `0px` corners, thick `3.5px solid #18181B` borders, crisp hard offset shadows (`7px 7px 0px #18181B`), bold `#FACC15` highlight blocks.
- **杂志版式**　多章节时，可用左侧主题标签与右侧章节名组成统一报头，在字幕安全区上方放细进度条。开场让钴蓝矩形、番茄红三角或明黄圆形参与演示。结尾若使用总结卡，给每个结论配一幅能解释它的矢量小图。
