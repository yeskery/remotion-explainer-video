# 制作、命令与验收

以下示例从 Remotion 项目根目录执行。PowerShell 的 `$skill` 取本次加载的 SKILL.md 所在目录。示例合成 ID 为 `Explainer`，按实际入口替换路径、尺寸、帧率和时长。在 macOS、Linux 上对应使用 `npm`、`npx`、`python3`。

## 项目与时长

- 优先复用现有工程。新项目需要 React、React DOM、Remotion、`@remotion/cli`、TypeScript 和 React 类型。用到转场时加入 `@remotion/transitions`。所有 Remotion 包保持同一精确版本。注册合成，在 `defaultProps` 提供可调整的 `themeId`。复制 [主题参数](../resources/theme-tokens.ts)，需要字幕时把 [SubtitleBar](../resources/SubtitleBar.tsx) 放在同一目录。
- 在帧网格上排时长。40 秒 × 30 fps = 1,200 帧，有效帧 0–1199。用 TransitionSeries 时总帧数等于场景帧数和减去重叠帧数。镜头时长、过渡和尾声都占用同一预算。时间不能表示为整帧时，优先选择兼容帧率，明确用户锁定的冲突参数。
- 先留好提问停顿和收尾空间。中文口播初估每秒 4–4.5 字，最终以实测为准。定长片优先收紧空隙、减少重复说明。若逐字定稿依然放不下，说明超出量以及需要用户取舍的约束。不要截字、盲目加速或擅自延长。
- 配音和时间轴定稿后再写“30 秒看懂”之类的片长文案。导出时按实测片长核对标题、副标题和封面，换版时同步更新。
- 每个版本使用独立的输出目录。母片、交付文件和测试文件分别命名。旧版本的台词、音色、录音和字幕能复用时，先确认它们属于同一版。

## 配音、字幕与动作

将台词写成 UTF-8 JSON 数组。每段 ID 唯一，`preferred_frame` 是允许开始的最早绝对帧。为口播写清数字读法，字幕保留易扫读的数字与单位。

```json
[
  {"id":"vo-01","preferred_frame":8,"tts":"第一辆车踩下刹车。","subtitle":"第 1 辆车踩下刹车。"},
  {"id":"vo-02","preferred_frame":90,"tts":"后面的车，晚了半秒。","subtitle":"后车晚了 0.5 秒。"}
]
```

```powershell
python -X utf8 "$skill/scripts/generate-voice.py" --script scripts/cues.json --out-audio public/v2/voice --public-prefix v2/voice --out-manifest src/v2/voiceManifest.ts --project-root . --voice zh-CN-XiaoxiaoNeural --rate "+8%" --fps 30 --gap-frames 5 --total-frames 1200 --tail-frames 45
```

- 在线合成使用 Edge 朗读服务，只提交需要朗读的文案。可用 `python -m pip install -U edge-tts` 安装或修复握手错误。用户要求离线时用本地配音或已有录音。中文可选晓晓、`zh-CN-YunxiNeural` 等合适音色。其他语言匹配相应语音。服务故障时保留原有音频并说明实际缺口。
- 追加 `--reuse-audio` 会从指定目录按 ID 读取已有 MP3，跳过联网，重新测时并写时间表。它不比较文本或声线，改过词的片段需重录。指定 `--total-frames` 时，若末句结束帧加预留尾声越界，命令会报告超出帧数并退出。先在试录中测定可行时间，再锁定预算。
- 使用合成层的绝对帧号。每条 VOICE_CUES 用独立 Sequence，`from={cue.startFrame}` 与 `durationInFrames={cue.durationFrames}`，播放 `staticFile(cue.file)`。保留完整时长。SubtitleBar 放在合成层，按时间升序传入 cues。长句按实测停顿拆分字幕，保留原口播音轨和声音时间表。检查下一句首帧和字幕收尾。
- 从旁白或实际节拍导出动作起点，局部组件只做一次绝对帧到局部帧的转换。通过 `useCurrentFrame()`、`interpolate()`、`spring()` 和固定随机种子驱动动画。用帧号复现同一个状态，避免 CSS 时间动画。静态纹理复用小贴图，避免逐帧生成全屏噪声。
- 字体优先项目本地资源。中文检查 Noto Sans SC、微软雅黑或苹方的真实渲染。字幕区按最长两行实测，1080p 可先预留底部 120–180 像素。投影、移动中的物体和字幕一起看。React 的边框简写和方向属性按条件互斥设置。

## 声音设计

按情绪和动作选择音轨。可从一个轻微环境声进场，解释时降配乐，提问时短暂抽掉节奏，揭晓时恢复一个明确重拍。用户指定无配音或无音乐时遵守相应范围。

```powershell
node "$skill/scripts/generate-audio.mjs" --out public/v2/audio --duration 40 --mood groove --bpm 100 --ambience vinyl --foley
```

| 参数 | 产物和用途 |
|---|---|
| `--mood calm` / `tech` | 96 BPM 柔和铺底或 120 BPM 清脆琶音，适合推导或操作演示。 |
| `--mood groove` / `tension` | 100 BPM 摇摆律动或 84 BPM 低音脉冲，适合实物动作或悬念。可用 `--bpm 40…200` 调整节拍。 |
| `--ambience rain` / `vinyl` | 可选独立的 `ambience.wav`。仅为有对应环境的镜头混入，默认关闭。 |
| `--foley` | 在默认的 `step`、`click`、`lock`、`whoosh` 之外生成纸张摩擦 `paper.wav`、落点 `thump.wav`。 |

整曲文件为 `bgm.wav`。节拍位置按 `round(beatIndex * fps * 60 / bpm)` 单独计算，防止累积舍入漂移。让接触音对齐碰撞帧，移动音提前起。不要每次文字出现都配提示音。可从人声 1.0、配乐 0.14–0.18、动作音 0.25–0.40 起混，无旁白时适当抬高配乐。音量包络平滑进出，按实听复调。

## 样片和交付

1. 运行项目的 `npm.cmd run typecheck` 或 `npx.cmd tsc --noEmit`。为每个状态选有代表性的帧，覆盖首帧、最长字幕、最大数字、最拥挤位置，以及关键动作前后。用 `npx.cmd remotion still src/index.tsx Explainer out/check.png --frame=240` 抽帧，逐张查看。再预览最复杂的几秒，检查短暂闪烁、跳位和提前泄露答案。必要时显式传 `--browser-executable` 指向本机 Chrome。
2. 修正后重新检查，渲染母片。使用项目内的 FFmpeg 和 ffprobe，或将可用的完整工具加入 PATH。验收脚本使用 Python 3.9+ 标准库，优先查找项目的 `node_modules/@remotion/compositor-*`。

```powershell
npx.cmd remotion render src/index.tsx Explainer out/master-v2.mp4 --codec=h264 --crf=17 --jpeg-quality=96
python -B -X utf8 "$skill/scripts/finish-video.py" out/master-v2.mp4 --duration 40 --fps 30 --size 1920x1080 --cues src/v2/voiceManifest.ts --output out/final-v2.mp4 --normalize --review-dir out/checks --beats 240 615 1010
```

3. 省略 `--output` 只验收输入，去掉 `--normalize`。新文件要求路径未占用。按需改用 `--frames 1200`，帧率支持 `30000/1001` 等分数。音乐版省略 `--cues`，纯画面用 `--silent` 验证无音轨。其他工程根目录传 `--project-root`，其余路径按当前工作目录解析。
4. 审核 JSON 结果。脚本验证单路 H.264、默认单路 AAC、尺寸、实际解码帧数、帧率、起点、各流及容器时长和全片解码。时长容差 0.5 ms。仅在视频正确、音轨超长不超过 150 ms、超出部分各声道峰值低于约 −60 dBFS 时，才允许在新副本中去掉尾部。缺帧、短音轨、有声越界或复核失败都需回到工程处理。
5. `--normalize` 依据实测响度和峰值用恒定增益接近 −16 LUFS，给峰值预留余量。适合普通解说片，另有混音规范时按用户目标处理。默认提示 −19 至 −13 LUFS 之外的结果，超过 −1 dBTP、无法测得声音或解码失败会阻止发布。遇到精简版 FFmpeg 缺滤镜时，在 PATH 放置具备 loudnorm 的版本并加 `--system-tools` 优先使用。若尾部需裁切且切点不在 AAC 包边界，脚本会重编码音轨并复核。
6. `--cues` 接受生成的 voiceManifest.ts 或同结构的 JSON 数组，引用项目 public 下的原始配音。逐句比较混音和原声的能量变化，检查时间重叠、越界、剪到发音、低置信匹配和约两帧以上的偏移。搜索窗 ±250 ms、步长 10 ms。变速、重混或噪声可能影响估计。它无法读出烧录字幕，也无法判断镜头语义。
7. `--review-dir` 在新子目录输出首尾帧和每个 `--beats` 指定绝对帧前后约 0.2 秒的三连帧。按本片动作设置帧号。检查图像后，正常速度播放转折和最后一句，核对听到关键词时屏幕上的值、方向与字幕。遇到问题先修工程，重复验收。只报告已完成的检查。
