# 校对工具与路径约定

以下说明外部校对工具的接口与限制，相关脚本和环境不包含在本 skill 中。工具根目录示例记为 `T = ./tools`，相对用户扒谱工作区根目录，不相对本文件或 skill 安装目录；实际布局不同则按用户配置定位。接口与行为来自原流程使用的工具版本，执行时核对当前源码。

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

表中的 `end_*.py`、`score_common.py` 和曲目 JSON 是原工具目录里的历史案例，不是本 skill 附带文件，也不是运行通用段落流程的必需入口。不要为了迁移技能而执行这些曲目专用脚本。

Python 环境需能导入实际脚本所需依赖，例如 NumPy、SciPy、PyYAML；MCP 服务另需其声明的依赖。环境可启动、模块可导入不代表整曲推理或实时改谱已通过。

## 路径修复与迁移

区分三种基准：文档链接相对当前文档，命令参数相对工作区根目录，歌曲 JSON 内路径相对配置文件所在目录。新歌曲使用自己的 JSON，不沿用历史样例的音频、谱面、节拍和修改清单。

若已有历史专用脚本，`MUSESCORE_REVIEW_CONFIG`、`MUSESCORE_PROOF_OUTPUT` 只配置其输入或输出，不会使写死的曲目改法变为通用流程。通用 `section_review.py` 通过命令行显式指定歌曲 JSON。

MuseScore、FFmpeg 从系统 `PATH` 或用户配置定位。MCP 客户端中的 Python 与 `server.py` 按实际安装位置配置；接口要求绝对路径时在运行时解析，不在通用 skill 中写死个人路径。

迁移电脑时重新创建 Python 虚拟环境并安装依赖，不把已有环境目录当作便携包。下文 `python` 指已启用的校对环境；使用 `python -m pip` 管理依赖。

## 通用分段校对入口

从工作区根目录执行以下示例，在歌曲目录保存配置与报告。替换真实歌曲路径，歌曲和输出目录需已存在。

```powershell
$reviewTool = './tools/校对可参考使用脚本/section_review.py'
$reviewCfg = './songs/我的曲目/校对.json'
python $reviewTool $reviewCfg init --score './songs/我的曲目/output/校前.mscz' --audio './songs/我的曲目/钢琴.mp3' --name 主歌 --start 17 --end 24
python $reviewTool $reviewCfg list
python $reviewTool $reviewCfg analyze 主歌 --out './songs/我的曲目/output/主歌分析.txt'
python $reviewTool $reviewCfg plan 主歌 --out './songs/我的曲目/output/主歌修改.json'
python $reviewTool $reviewCfg compare 主歌 './songs/我的曲目/output/校后.mscz' --bars-per-system 4
```

`init` 不覆盖已有配置。`analyze` 和 `plan` 的 `--out` 会覆盖指定输出文件。读取 MSCZ/MSCX 时会启动本机 MuseScore，导出到临时 MusicXML；这不是纯内存解析，也不能读取当前窗口未保存的修改。MusicXML/MXL 可直接读取。

配置要点：

- `audio`、`score`、`musescore`、`ffmpeg` 相对配置目录解析；工具接口需要时可运行时转换成绝对路径。上例 `init` 写入 `audio: 钢琴.mp3` 和 `score: output/校前.mscz`。手动填写时不要再加工作区中的歌曲目录前缀。系统 `PATH` 已能定位应用时可省略 `musescore`、`ffmpeg` 配置；显式填写这两项时使用真实可执行文件相对配置目录的位置，而不是裸命令名。
- `sections` 的 `start`、`end` 是印刷小节编号，包含两端；脚本将其映射到 MCP 物理小节。缺号或重复编号会报错，不擅自改为“小节号加一”。
- `part` 是 MusicXML 分部 ID，默认第一分部。脚本按书写顺序计时，不展开反复；不同演奏遍次用独立段落与锚点描述。
- `offset_seconds` 为录音起点偏移；`bpm` 仅作缺少初始速度标记时的回退，省略为 120。已有 MusicXML 播放速度优先。
- `anchors` 可放歌曲或段落层；段落层覆盖歌曲层。元素如 `{"bar":17,"offset":"0","seconds":38.42}`；两锚点之间线性校准，区间外沿用谱面速度加端点偏移，不外推最后一段的速度斜率。
- `grid` 默认为 `1/16`，单位为全音符；三连音分析可设 `1/12`。不能因此将写入的三连音当普通时值。
- `changes` 是人工选定结果，不是程序自动识别结果。例：`{"bar":17,"offset":"1/4","staff":0,"voice":0,"events":[[["C4","E4"],"1/8"],["r","1/8"]]}`。和弦标记用 `"chord":"C"`，空字符串表示删除。
- `plan` 返回 `sequence` 和 `atomic:true`，没有当前 `expected_version`。提交前读取实时谱面并附上版本；显式核对谱表、声部和修改跨度。

`compare` 只比较所选分部的音高文字、位置、时值、延音与和弦事件及小节长度，并可按导出的换行标记检查行长。它不核验所有力度、踏板、谱号、字体、和弦播放状态，也不验证音频准确性；段外事件变化或行长不符时退出码为 2。返回 0 不代表改法已按计划写入，需要另做目标事件检查。
