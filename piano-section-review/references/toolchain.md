# 本机工具与实际限制

以下依据 2026-11-19 对本地源码和文件的检查。路径或依赖可能变化，执行时按当前状态确认。工具根目录记为 `T = D:/扒谱实验/可复用工具`。

## 工具地图

| 资源（相对 T） | 用途 | 执行影响与适用范围 |
|---|---|---|
| `校对可参考使用脚本/section_review.py` | 通用分段校对 CLI | `init` 创建配置；`analyze` 分析；`plan` 导出已选改法；`compare` 比较谱面。不直接连接 MCP，不自动选音。 |
| `校对可参考使用脚本/使用说明.md` | 配置和命令示例 | 包含路径配置与迁移说明；命令示例从脚本目录运行。 |
| `校对可参考使用脚本/闪光回忆.分段.json` | 尾奏 16 项修改样例 | 历史音频偏移和 BPM 仅适用于该录音；音频和成谱路径已修正到工具目录外的曲目目录。 |
| `校对可参考使用脚本/score_common.py` | 专用脚本公共函数 | 从歌曲配置读取路径，仍使用有限时值类型；`fmt` 未按每个 voice 重置位置，不能当通用多声部解析器。 |
| `校对可参考使用脚本/end_audio.py` | 第 155–166 小节的频谱分析例子 | 142 BPM、弱起、偏移 1.25 秒及小节映射均写死；顶层执行分析。 |
| `校对可参考使用脚本/end_edit.py` | 专用离线改谱案例 | 顶层创建输出目录、写 MSCZ 和 MCP 指令；不是通用编辑库。 |
| `校对可参考使用脚本/end_apply.py` | 历史 MCP 批处理案例 | 顶层连接 8766 并尝试写谱；硬编码版本 213500 与 167 小节，不直接复用执行。 |
| `校对可参考使用脚本/end_verify.py` | 专用保存与排版核对 | 依赖离线输出、167 小节、末行 3 小节和 v11；不是全曲通用验谱器。 |
| `.musescore-mcp-venv` | MCP 服务运行环境 | 包含 mcp、websockets；通过 Python 启动服务，不依赖搬移后旧的 exe 启动器路径。 |
| `mcp-musescore/mcp-musescore-main/server.py` | MuseScore MCP 服务 | 需要对应 MuseScore 窗口运行 QML 插件。已配置连接优先，不随意另启服务。 |

检查时两个虚拟环境的 `Scripts/python.exe` 均能启动并定位上述模块；`D:/Anaconda3/python.exe` 能导入 NumPy、SciPy、PyYAML。未运行整曲推理或 live MCP 修改，因此不把这些检查称为端到端通过。

路径修复后，从工具目录外使用转录虚拟环境运行 `end_audio.py --start 158 --end 158` 成功，读取 283.48 秒录音并定位到约 266.81 秒；两个批处理激活入口也成功导入各自所需模块。该检查验证路径和分析入口，不验证所有校订音符。

## 路径修复与迁移

`score_common.py` 明确区分脚本目录、工具根目录和歌曲文件。尾奏专用脚本共用 `闪光回忆.分段.json` 的 `audio`、`score`、`published_score`，均相对配置文件解析，不依赖当前工作目录。样例音频与 v11 路径已修正为 `../../闪光回忆/...`；样例快照仍在脚本旁。可用 `MUSESCORE_REVIEW_CONFIG` 指定另一份完整配置，但该变量不把专用改法转换成通用改谱器。

`MUSESCORE_PROOF_OUTPUT` 指定专用脚本输出位置，默认在脚本旁。通用 `section_review.py` 仍由命令行显式指定歌曲 JSON，不使用该尾奏配置环境变量。新歌曲创建自己的配置，不修改样例的历史音符改法。

MCP 源码目录内的 `mcp_config.json` 已替换原作者 Mac 路径，指向当前工具目录的 Python 与 server.py；未修改客户端的活动连接配置。再次搬移工具目录时更新该示例及个人 skill 中的工具根目录。

两个虚拟环境的 PowerShell 激活脚本会自动定位当前位置，批处理激活脚本也已改为按自身位置定位；Git Bash 激活脚本已修正为当前绝对路径。二进制入口不作字节替换，使用 `Scripts/python.exe -m pip` 或 `-m transkun.transcribe` 避免旧路径启动器。`pyvenv.cfg` 中 `command` 是创建历史，`home` 仍需指向真实基础解释器；这两个环境依赖 `D:/Anaconda3/envs/engram`，不视为跨电脑便携包。

## 通用分段校对入口

在歌曲自己的工作目录创建配置。以下路径是使用示意，替换为真实歌曲文件；输出目录需已存在。

```powershell
$reviewPy = 'D:/扒谱实验/可复用工具/.piano-transcription-venv/Scripts/python.exe'
$reviewTool = 'D:/扒谱实验/可复用工具/校对可参考使用脚本/section_review.py'
$reviewCfg = 'D:/音乐/曲目/校对.json'
& $reviewPy $reviewTool $reviewCfg init --score 'D:/音乐/曲目/校前.mscz' --audio 'D:/音乐/曲目/钢琴.mp3' --name 主歌 --start 17 --end 24
& $reviewPy $reviewTool $reviewCfg list
& $reviewPy $reviewTool $reviewCfg analyze 主歌 --out 'D:/音乐/曲目/主歌分析.txt'
& $reviewPy $reviewTool $reviewCfg plan 主歌 --out 'D:/音乐/曲目/主歌修改.json'
& $reviewPy $reviewTool $reviewCfg compare 主歌 'D:/音乐/曲目/校后.mscz' --bars-per-system 4
```

`init` 不覆盖已有配置。`analyze` 和 `plan` 的 `--out` 会覆盖指定输出文件。读取 MSCZ/MSCX 时会启动本机 MuseScore，导出到临时 MusicXML；这不是纯内存解析，也不能读取当前窗口未保存的修改。MusicXML/MXL 可直接读取。

配置要点：

- `audio`、`score`、`musescore`、`ffmpeg` 相对配置目录解析，也可写绝对路径。
- `sections` 的 `start`、`end` 是印刷小节编号，包含两端；脚本将其映射到 MCP 物理小节。缺号或重复编号会报错，不擅自改为“小节号加一”。
- `part` 是 MusicXML 分部 ID，默认第一分部。脚本按书写顺序计时，不展开反复；不同演奏遍次用独立段落与锚点描述。
- `offset_seconds` 为录音起点偏移；`bpm` 仅作缺少初始速度标记时的回退，省略为 120。已有 MusicXML 播放速度优先。
- `anchors` 可放歌曲或段落层；段落层覆盖歌曲层。元素如 `{"bar":17,"offset":"0","seconds":38.42}`；两锚点之间线性校准，区间外沿用谱面速度加端点偏移，不外推最后一段的速度斜率。
- `grid` 默认为 `1/16`，单位为全音符；三连音分析可设 `1/12`。不能因此将写入的三连音当普通时值。
- `changes` 是人工选定结果，不是程序自动识别结果。例：`{"bar":17,"offset":"1/4","staff":0,"voice":0,"events":[[["C4","E4"],"1/8"],["r","1/8"]]}`。和弦标记用 `"chord":"C"`，空字符串表示删除。
- `plan` 返回 `sequence` 和 `atomic:true`，没有当前 `expected_version`。提交前读取实时谱面并附上版本；显式核对谱表、声部和修改跨度。

`compare` 只比较所选分部的音高文字、位置、时值、延音与和弦事件及小节长度，并可按导出的换行标记检查行长。它不核验所有力度、踏板、谱号、字体、和弦播放状态，也不验证音频准确性；段外事件变化或行长不符时退出码为 2。返回 0 不代表改法已按计划写入，需要另做目标事件检查。
