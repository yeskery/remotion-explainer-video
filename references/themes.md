# Visual Style Specifications (Styles A–E)

Each style uses a coherent design-history grammar rather than generic rounded-card dark neon. Always match `theme.fadeColor` on the final outro fade overlay so the video resolves smoothly into its own canvas.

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
- **Editorial Layout Tip**: Pair a crisp top masthead (left topic tag + right current chapter label) and thin bottom chapter progress bar with bold Mondrian/Bauhaus primary-color hero geometric blocks (cobalt blue rectangles, tomato triangles, sunflower circles) on Act 1 and full-color takeaway cards featuring inline vector mini-diagrams on Act 4.
