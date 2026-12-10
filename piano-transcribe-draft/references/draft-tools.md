# 初稿工具与成谱接口

本机工具根目录为 `D:/扒谱实验/可复用工具`。以下依据本机文件与入口源码，运行时核对当前环境；安装目录存在不代表模型推理已通过。

## 环境与模型

转录环境：`D:/扒谱实验/可复用工具/.piano-transcription-venv/Scripts/python.exe`。依赖基础解释器 `D:/Anaconda3/envs/engram`，不是跨电脑便携包。PowerShell 与批处理激活入口已按自身位置定位；直接调用 Python，避免搬移后可能含旧路径的 `transkun.exe`、`pip.exe`。包管理使用 `python -m pip`。

本地有 TransKun 2.0.1 及 `pretrained/2.0.pt`、`2.0.conf`。入口如下，歌曲路径需替换：

```powershell
$draftPy = 'D:/扒谱实验/可复用工具/.piano-transcription-venv/Scripts/python.exe'
& $draftPy -m transkun.transcribe 'D:/音乐/曲目/钢琴.wav' 'D:/音乐/曲目/候选.mid' --device cpu
```

执行前确认 torch 和模型可实际导入、权重可读、音频可解码。TransKun 的 pydub 读取代码按 16 位幅值归一化，优先提供确认过的 16-bit PCM WAV，同时保留原音频。本机 FFmpeg 为 `D:/Audio_Jam/Audio Jam/lib/win32/ffmpeg.exe`；路径存在不等于 pydub 能自动找到，必要时仅在本次进程环境中配置。

另有 piano_transcription_inference 0.0.6，提供 `PianoTranscription`、`load_audio`、`sample_rate`。构造器默认 CUDA，缺少权重会尝试下载，使用时明确设备和权重路径。本次未运行模型推理，不承诺其当前依赖组合已通过端到端验证。

优先复用已有候选结果；多模型分歧用于定位可疑位置，不以多数票定音。候选音符还需节拍映射、时值量化、分手和记谱整理；当前工具文件夹没有已验证的一键音频到可演奏定稿程序。

## 成谱与 MCP

MuseScore 本机程序：`C:/Program Files/MuseScore 4/bin/MuseScore4.exe`。MCP 服务为工具根目录下 `mcp-musescore/mcp-musescore-main/server.py`，运行环境为 `.musescore-mcp-venv/Scripts/python.exe`。服务目录的 `mcp_config.json` 已修正为本机路径；不要无故更改当前活动连接。

构造写入前读取实际文档：`D:/扒谱实验/可复用工具/mcp-musescore/mcp-musescore-main/skills/mcp-musescore/references/tools.md`。MCP 不会听音频或自动决定正确音符。

- 先确认目标窗口和工作谱，再读当前版本；写入带 `expected_version`，冲突后先读变化，保留用户编辑。
- 无目标谱时可先生成 MusicXML，再用可用方式打开并保存。当前 MCP 的 `open_score` 仅在窗口没有已打开谱时工作；不要为此擅自关闭用户谱面。
- `replace_section` 用于多谱表整小节，各部分须填满范围，默认清除所选谱表其他声部。`write_voice` 用于一个声部。物理小节从 1 开始，谱表和声部从 0 开始，时值与 offset 以全音符为 1。
- 读回并检查自动拆分、延音、连音组和声部时值。未支持的弱起、倚音等功能使用可表达它们的 MusicXML 或原生谱文件，不猜测接口参数。
- 四小节一行可用 `set_measures_per_system(count=4)`，不放进原子编辑批次；保存后检查实际分行与密集页可读性，末行允许较短。
- 和弦仅作标签时检查每个 Harmony 的播放状态。当前 `add_chord_symbol` 没有播放开关参数；用经过验证的独立文件编辑方式关闭符号播放。新增后重查，不将谱表里的和弦音静音。
- 保存后检查实际 MSCZ 与导出页面。模型输出、记谱合法性、保存成功和音频准确性分别报告。

## 初稿保存时弹出写盘错误

遇到“写入文件时出错。您是否要重试？”时，请用户点「中止」并保持原谱打开。核对当前窗口的双谱表和末段，通过 MCP 将当前谱导出为 MusicXML（使用 MCP 时调用 `export_score(format="musicxml", path=...)`，指定新的绝对路径）。优先保住窗口中已经完成的分手和排版，无需重跑音频转录。

0 字节文件按导出失败处理。确认 MusicXML 能解析且包含预期双谱表、小节和末段后，用 MuseScore 命令行转换为新的 `.mscz`，再从磁盘读回成品，核对弱起、左右手声部、延音线、踏板、和弦播放设置及分行。仅存有有效 MusicXML 时，记录其路径和原生谱待保存的状态；两种格式均写入失败时，保留原窗口并检查目录、剩余空间与写入权限。

## 给段落校对留下配置

通用入口 `section_review.py` 可以创建后续所需配置，不直接连接 MCP：

```powershell
$draftPy = 'D:/扒谱实验/可复用工具/.piano-transcription-venv/Scripts/python.exe'
$reviewTool = 'D:/扒谱实验/可复用工具/校对可参考使用脚本/section_review.py'
& $draftPy $reviewTool 'D:/音乐/曲目/校对.json' init --score 'D:/音乐/曲目/初稿.mscz' --audio 'D:/音乐/曲目/钢琴.mp3' --name 前奏 --start 1 --end 8
```

替换示例路径和小节号。歌曲路径相对配置文件解析；段落起止用印刷编号，包含两端。补充实际确认的 `offset_seconds`、`bpm` 或 `anchors`，按乐句增加 `sections`。不可继承《闪光回忆》的 142 BPM、1.25 秒偏移或历史小节映射。

后续 `piano-section-review` 使用该配置分析所选段落。`plan` 只把已选改法转为 MCP 参数，不会从候选中自动选出正确音符。
