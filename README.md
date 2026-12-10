# 钢琴扒谱 Skills

用于指导 Codex 根据钢琴音频制作 MuseScore 初稿，再逐段校对、完成全曲复核，并进行倚音专项整理。适用于可访问本机音频、乐谱及工具的 Codex 环境。

**许可证：PolyForm Noncommercial 1.0.0，限许可证允许的非商业用途。** 详见 [LICENSE](LICENSE)、[NOTICE](NOTICE) 和文末的许可说明。

**模型提示：开发、测试、使用时均使用 GPT6-Astra，思考强度设为 High。** 请在客户端选择相应模型和思考强度；skill 文本本身不会切换模型。

| 技能 | 用途 |
| --- | --- |
| [piano-transcribe-draft](piano-transcribe-draft/SKILL.md) | 从钢琴音频制作完整、可读且可演奏的乐谱初稿 |
| [piano-section-review](piano-section-review/SKILL.md) | 对照音频校对已有乐谱的指定段落 |
| [piano-song-review](piano-song-review/SKILL.md) | 划分歌曲结构，依次校对各段并完成全曲复核 |
| [piano-grace-review](piano-grace-review/SKILL.md) | 全曲校对后整理倚音与装饰音群，核验主干节奏、播放事件和排版 |

完整流程：**音频 → 初稿 → 划分段落 → 逐段校对 → 全曲复核 → 倚音专项整理 → 最终排版与播放验收 → 校订稿**。`piano-song-review` 会按顺序使用 `piano-section-review`，不用手动为每段重新发送指令。

先下载完整仓库，再安装 skill 和依赖。以下命令以 **Windows PowerShell、Python 3.11、CPU 推理**为基准，从仓库根目录执行：

```powershell
git clone https://github.com/rstonghua/piano_transcribe_skills.git
Set-Location piano_transcribe_skills
```

也可以下载 ZIP 后解压，并在解压目录打开 PowerShell。本文将该目录作为扒谱工作区。只使用 skill 安装器不会下载仓库根目录的工具和依赖清单，因此仍需保留这个完整 checkout。

## 1. 安装 skill

以下两种方式任选一种。建议一起安装四个 skill，保留每个目录内的 `SKILL.md`、`references/` 和 `agents/`。

### 方法 A：让 Codex 安装

把下面这段话发给 Codex（这是聊天指令，不是终端命令）：

```text
请使用 $skill-installer，从 GitHub 仓库 rstonghua/piano_transcribe_skills 的 main 分支安装以下四个 skill：
- piano-transcribe-draft
- piano-section-review
- piano-song-review
- piano-grace-review

仓库：https://github.com/rstonghua/piano_transcribe_skills
请保留各 skill 的完整目录，并告诉我实际安装位置。
如果已有同名 skill，先比较版本并说明差异，保留我已有的自定义修改。
```

安装器会选择其支持的安装目录；私有仓库需要当前环境已有访问权限。安装后在下一条消息中验证是否能找到四个 skill；如果没有显示，重启 Codex 再试。

### 方法 B：手动复制完整目录

1. 下载并解压仓库，或运行 `git clone https://github.com/rstonghua/piano_transcribe_skills.git`。
2. 将四个 `piano-*` 文件夹放到下面一个位置。选择用户级目录可在多个扒谱项目中使用；选择项目级目录只在对应项目中使用。
3. 保持四个目录并列，不要只复制 `SKILL.md`，也不要多套一层仓库文件夹。已有同名目录时先保留本地修改，再更新。

| 范围 | 安装位置 |
| --- | --- |
| 当前用户 | 用户主目录下的 `.agents/skills/`；Windows 可在资源管理器输入 `%USERPROFILE%\.agents\skills` |
| 当前项目 | 扒谱项目下的 `./.agents/skills/` |

安装后的结构应为：

```text
.agents/skills/
├── piano-transcribe-draft/
│   ├── SKILL.md
│   ├── references/
│   └── agents/
├── piano-section-review/
│   ├── SKILL.md
│   ├── references/
│   └── agents/
├── piano-song-review/
│   ├── SKILL.md
│   ├── references/
│   └── agents/
└── piano-grace-review/
    ├── SKILL.md
    ├── references/
    └── agents/
```

如果安装器已将技能装在 `.codex/skills` 等当前客户端支持的位置，沿用它报告的路径即可，不必再复制到另一个目录。同名技能不要重复安装。手动发现路径与刷新方式参考 [Codex 官方 skill 文档](https://learn.chatgpt.com/docs/build-skills#where-to-save-skills)。

### 验证安装

```text
请确认能找到 piano-transcribe-draft、piano-section-review、piano-song-review、piano-grace-review，
分别读取它们的 SKILL.md，检查 references 和跨 skill 引用能否访问。
只检查安装状态，暂不开始扒谱。
```

每个 skill 目录还附带 `LICENSE` 和 `NOTICE`，安装或分发时一并保留。

## 2. 安装和配置运行环境

仓库已包含通用[校对脚本](tools/校对可参考使用脚本/section_review.py)、[脚本教程](tools/校对可参考使用脚本/使用说明.md)、依赖清单、合成示例生成器和测试。模型、MuseScore 和 MCP 服务按以下步骤安装，不上传虚拟环境、模型权重或用户歌曲。

### 2.1 Python、MuseScore 和 FFmpeg

1. 安装 [Python 3.11](https://www.python.org/downloads/)（64 位，包含 Windows 的 `py` 启动器）及 [Git](https://git-scm.com/downloads)。本教程使用两个独立虚拟环境，不依赖 Anaconda。
2. 安装 [MuseScore Studio](https://musescore.org/en/download) **4.7 或更新版本**，启动一次完成初始化。本文使用的 MCP 分支要求 4.7+；音乐文件用 MuseScore Studio 打开。
3. 从 [FFmpeg 官方下载页](https://ffmpeg.org/download.html)选择 Windows 编译版，解压后将包含 `ffmpeg.exe`、`ffprobe.exe` 的 `bin` 目录加入用户 `PATH`。也将包含 `MuseScore4.exe` 的 MuseScore `bin` 目录加入用户 `PATH`。
4. 重新打开终端和 Codex，使它们读取更新后的环境变量。确认：

```powershell
py -3.11 --version
Get-Command ffmpeg, ffprobe, MuseScore4
ffmpeg -version
MuseScore4 --version | Out-String
```

使用 Windows“编辑账户的环境变量 → Path → 新建”填写你实际的程序目录，不要复制他人的盘符。也可在歌曲 JSON 中用 `musescore`、`ffmpeg` 指定相对 JSON 的程序路径；转录模型的音频解码仍需要能找到 FFmpeg。

### 2.2 校对环境与钢琴转录模型

先安装校对脚本依赖：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-review.txt
```

从音频制作初稿时，再安装 CPU 版 PyTorch 和 TransKun：

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.10.0 torchaudio==2.10.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements-model.txt --only-binary=ncls
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m transkun.transcribe --help
```

[TransKun](https://github.com/Yujia-Yan/Transkun) 的 `2.0.1` 安装包包含默认 `pretrained/2.0.pt` 和 `2.0.conf`；通常无需另找模型权重。本仓库固定主要依赖版本，包括提供旧版 `pkg_resources` 接口的 setuptools，避免新版安装工具与模型入口不兼容。

Windows 使用 `ncls==0.0.68` 的 Python 3.11 预编译包，并配合 NumPy 1.26.4；[该版本提供 Windows 64 位 wheel](https://pypi.org/project/ncls/0.0.68/)。`--only-binary=ncls` 避免意外进入 C++ 源码编译。请使用本教程指定的 Python 版本，不要将 ncls 或 NumPy 单独升级后继续假定该组合兼容。

CPU 可以完成流程，速度取决于音频长度和硬件。需要 NVIDIA GPU 时，按 [PyTorch 官方安装表](https://pytorch.org/get-started/previous-versions/)选择与驱动兼容的 **torch 2.10.0 / torchaudio 2.10.0** CUDA 构建，替代上面的 CPU 安装命令；确认 `torch.cuda.is_available()` 为 `True` 后才使用 `--device cuda`。不要只把命令改成 CUDA 就认为 GPU 已配置。

已有可用初稿、只需校对时，可先只安装 `requirements-review.txt`。命令直接指定虚拟环境的 Python，不必修改 PowerShell 执行策略或激活环境。

### 2.3 安装对应的 MuseScore MCP

本流程使用 [Kadoodly/mcp-musescore](https://github.com/Kadoodly/mcp-musescore)，需要其中的 `write_voice`、`replace_section`、`expected_version` 等接口。不要将其他同名 MCP 的服务或 QML 插件混在一起。

```powershell
git clone https://github.com/Kadoodly/mcp-musescore.git tools/mcp-musescore
py -3.11 -m venv .venv-mcp
.\.venv-mcp\Scripts\python.exe -m pip install -r tools/mcp-musescore/mcp-musescore-main/requirements.txt
.\.venv-mcp\Scripts\python.exe -m pip check
.\.venv-mcp\Scripts\python.exe scripts/check_mcp.py
```

`check_mcp.py` 只启动 MCP 服务、完成协议初始化并检查工具注册，不操作乐谱。依赖按该分支的 `requirements.txt` 安装，其中 `mcp[cli]<2` 对应其 `mcp.server.fastmcp` 导入方式。上游源码单独克隆在忽略目录中，按其自身许可证使用。

如果 Git 克隆因网络停滞，可以下载[同一仓库的源码 ZIP](https://github.com/Kadoodly/mcp-musescore/archive/refs/heads/main.zip)，把解压后的最外层文件夹放到 `tools/mcp-musescore`。确认存在 `tools/mcp-musescore/mcp-musescore-main/server.py`，再执行上述依赖安装。

然后安装 MuseScore 插件：

1. 在 MuseScore“编辑 → 偏好设置 → 文件夹”中查看实际的“插件”目录。
2. 将 `tools/mcp-musescore/mcp-musescore-main/musescore-mcp-websocket.qml` 复制到该目录。
3. 重启 MuseScore，在“插件 → 管理插件”中启用 `musescore-mcp-websocket`。
4. 打开目标钢琴谱，再从“插件”菜单运行它。**启用和运行是两步**；运行后才监听本机 `8765` 端口。升级 QML 后需要重新复制、重启并再次运行。

### 2.4 将 MCP 接到 Codex

**有 Codex CLI 时**，从仓库根目录运行以下命令；路径由当前 checkout 自动解析：

```powershell
$mcpPython = (Resolve-Path './.venv-mcp/Scripts/python.exe').Path
$mcpServer = (Resolve-Path './tools/mcp-musescore/mcp-musescore-main/server.py').Path
codex mcp add musescore --env PYTHONIOENCODING=utf-8 -- $mcpPython $mcpServer
codex mcp list
```

如果已经有名为 `musescore` 的连接，先检查并更新对应条目，保留其他 MCP 配置。

**没有 CLI 时**，执行下面的配置生成器，将输出合并到用户主目录 `.codex/config.toml` 中；已有 `[mcp_servers.musescore]` 时更新原条目，不重复添加：

```powershell
.\.venv-mcp\Scripts\python.exe scripts/print_mcp_config.py
```

生成器只打印配置，不修改用户设置；输出中的绝对路径按当前电脑生成，不包含作者的路径。MCP 由 Codex 启动，因此不要再单独运行一个 `server.py` 进程充当服务端。移动仓库或虚拟环境后重新生成配置。配置方式参考 [Codex MCP 命令文档](https://learn.chatgpt.com/docs/developer-commands#codex-mcp)。

重新打开 Codex，在 MuseScore 中打开一份测试谱并运行插件，然后发送：

```text
请连接 MuseScore MCP，只读取当前乐谱，不修改。
确认曲名、钢琴谱表、小节数和当前连接端点，并确认具备
get_score、write_voice、replace_section、add_text、export_score 等工具。
```

只有这一步读到正确的目标谱，才完成实际连接验证。本教程使用上游默认的本机 `8765` 端口，同一时刻只在目标窗口运行该插件。该上游版本不读取 `MUSESCORE_PORT` 环境变量；多窗口多端口属于额外配置，需要同时调整插件和服务端，不能仅加环境变量。

### 2.5 跑通最小示例

不必先准备真实歌曲。生成两小节的合成测试音频、MusicXML 和相对路径配置，然后实际分析：

```powershell
.\.venv\Scripts\python.exe scripts/create_demo.py
.\.venv\Scripts\python.exe './tools/校对可参考使用脚本/section_review.py' './songs/demo/review.json' list
.\.venv\Scripts\python.exe './tools/校对可参考使用脚本/section_review.py' './songs/demo/review.json' analyze demo --out './songs/demo/report.txt'
.\.venv\Scripts\python.exe './tools/校对可参考使用脚本/section_review.py' './songs/demo/review.json' plan demo --out './songs/demo/plan.json'
.\.venv\Scripts\python.exe './tools/校对可参考使用脚本/section_review.py' './songs/demo/review.json' compare demo './songs/demo/demo.musicxml'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

预期：报告包含两小节和录音时间；空修改清单生成空 `sequence`；同谱比较报告无段外变化；五项测试通过。测试中的音频分析需要 FFmpeg 在 `PATH`，若显示 `skipped` 就尚未覆盖该环节。重复运行示例生成器会重写 `songs/demo` 中的三个示例文件。

安装模型后，再验证实际推理和 MIDI 生成：

```powershell
.\.venv\Scripts\python.exe -m transkun.transcribe './songs/demo/demo.wav' './songs/demo/candidate.mid' --device cpu
.\.venv\Scripts\python.exe -c "import pretty_midi; m=pretty_midi.PrettyMIDI('songs/demo/candidate.mid'); print('MIDI notes:', sum(len(i.notes) for i in m.instruments))"
MuseScore4 -o './songs/demo/demo.mscz' './songs/demo/demo.musicxml' | Out-String
MuseScore4 -o './songs/demo/demo.pdf' './songs/demo/demo.mscz' | Out-String
```

合成音频只用于检查依赖、模型加载和文件生成，不用于评价真实钢琴扒谱准确率。打开导出的谱面和 PDF 检查，再按上一节验证 MCP 实际连接。

PowerShell 示例中的 `| Out-String` 让命令等待 MuseScore 导出进程结束，避免下一步在文件尚未写好时读取它。

### 2.6 对自己的歌曲运行

将钢琴／键盘音轨放入歌曲目录，尽量使用已经分离的音轨。以仓库根目录为工作区，安装后的主要布局为：

```text
扒谱工作区/
├── .venv/                         # 校对与转录环境，本地生成
├── .venv-mcp/                     # MCP 环境，本地生成
├── tools/
│   ├── 校对可参考使用脚本/
│   │   ├── section_review.py       # 仓库附带
│   │   └── 使用说明.md
│   └── mcp-musescore/
│       └── mcp-musescore-main/     # 从上游安装
│           ├── server.py
│           └── skills/mcp-musescore/references/
└── songs/
    └── 我的曲目/
        ├── 钢琴.mp3
        └── output/
```

路径规则：

- Markdown 文档链接相对当前文档；四个 skill 之间通过相邻目录引用。
- 命令示例中的 `./tools/`、`./songs/` 相对工作区根目录。执行前切换到该目录，不从安装 skill 的目录运行。
- 校对 JSON 中的文件路径相对该 JSON 所在目录。例如 JSON 和音频同目录时，`audio` 写为 `钢琴.mp3`。
- Python 使用已经准备好依赖的环境；MuseScore、FFmpeg 从系统命令或现有配置定位。实际工具目录不同，先告诉 Codex 对应位置。
- MCP 接口需要绝对路径时，由助手在运行时将相对路径解析为绝对路径；文档不写死某台电脑的盘符或用户名。

先创建输出目录，并把音频转换为模型使用的 16-bit PCM WAV：

```powershell
New-Item -ItemType Directory -Force './songs/我的曲目/output' | Out-Null
ffmpeg -i './songs/我的曲目/钢琴.mp3' -c:a pcm_s16le './songs/我的曲目/钢琴.wav'
.\.venv\Scripts\python.exe -m transkun.transcribe './songs/我的曲目/钢琴.wav' './songs/我的曲目/output/候选.mid' --device cpu
```

TransKun 输出候选 MIDI，仍需助手根据节拍、弱起、分手及记谱要求制作 MuseScore 初稿。可以让下节的完整指令接手，并说明已经有 `output/候选.mid`，避免重复推理；也可以直接把原音频交给助手执行完整流程。

首次使用可发送以下环境检查提示；让助手直接调用 `.venv` 和 `.venv-mcp` 的解释器，不使用未安装依赖的系统 Python：

```text
请为这四个钢琴 skill 检查当前工作区的运行环境。
音频：./songs/我的曲目/钢琴.mp3
外部工具目录：./tools
请检查 MuseScore、MCP 连接、Python、FFmpeg、钢琴转录模型及校对脚本是否可用，
区分“已经可用”和“仍需安装／提供”的部分，并检查 skill 中的工具路径是否匹配。
先报告缺项及配置办法，暂不开始整曲转录。
```

### 常见问题

| 现象 | 处理 |
| --- | --- |
| `ffmpeg` / `MuseScore4` 找不到 | 检查实际可执行文件目录和 `PATH`，重新打开终端与 Codex；脚本也支持歌曲 JSON 中的程序路径 |
| `pkg_resources` 找不到 | 在 `.venv` 中重新安装 `requirements-model.txt` 的固定 setuptools 版本 |
| ncls 要求 C++ 编译器／没有匹配安装包 | 确认使用 Windows 64 位 Python 3.11 和本仓库的固定 ncls、NumPy 版本；不要直接执行不受约束的 `pip install transkun` |
| `mcp.server.fastmcp` 找不到 | 使用 `.venv-mcp` 并安装对应分支的 requirements，不把服务迁到 mcp 2.x |
| MCP 初始化成功但连不上 MuseScore | 在正确谱窗口运行 QML 插件；检查端口，不只看插件管理器里的启用状态 |
| 导出文件为 0 字节／保存报错 | 按 skill 的写盘恢复流程保留窗口和有效版本，不把空文件作为交付 |
| 只安装 skill 后找不到脚本 | 下载完整仓库，并让 Codex 在该目录工作；skill 安装器不安装仓库根目录的工具 |

macOS/Linux 可按相同目录布局，将 `py -3.11` 换成 `python3.11`、`.venv/Scripts/python.exe` 换成 `.venv/bin/python`（MCP 环境同理）；应用命令以实际安装为准。本文主要验证 Windows，其他平台需要自行完成最小示例和连接检查。

## 3. 从音频直接做到全曲校订稿

将示例曲名和路径替换成自己的实际文件。下面的四小节分行、和弦标记等是可修改的要求；不知道拍号、BPM 或弱起时，不必猜填。

**把整段发给 Codex，明确授权初稿之后继续精校：**

```text
请根据我的钢琴音频，完成从初稿到全曲校订稿的完整扒谱。

音频：./songs/我的曲目/钢琴.mp3
输出目录：./songs/我的曲目/output
工具目录：./tools

请先使用 $piano-transcribe-draft 制作覆盖整首曲子的 MuseScore 初稿；
初稿保存并验证后，继续使用 $piano-song-review 划分段落，
按顺序使用 $piano-section-review 对照音频校对全部段落，完成全曲复核；
然后使用 $piano-grace-review 进行倚音专项整理，再完成最终排版与播放事件验收。
本次已授权以上完整流程，不要停在初稿、分段表、第一个段落或倚音候选清单。

要求：
1. 忠实保留原音区、旋律、低音和主要织体；先通过分手、谱号和节奏记谱改善可读性与可演奏性。
   不擅自删音或移八度；需要编配时说明具体位置和原因。
2. 根据音频确认拍号、速度、弱起及 swing／三连音等律动，不套用其他歌曲的参数。
3. 每行四小节，末行可以不足；添加有依据的和弦标记，标记仅显示、不额外播放。
4. 保留原音频、初稿和各段校对进度；逐段保存，检查前后衔接，保留已有修改。
5. 全曲复核后，将仍不确定的位置通过 MCP 在谱内标注
   “需要人工核验｜原始音频时间｜简短疑点”。
6. 倚音整理须区分装饰音、正式跑句与滚奏，保留落键音高、顺序及主干拍点，
   不把全部极短音符自动改成倚音；保留候选处置与改法记录。
7. 交付可编辑的 .mscz、用于查看的 PDF、分段及倚音校对记录和剩余疑点清单。
   检查实际保存文件、全曲覆盖、排版和疑点标记；分别说明信号分析与实际播放核听的结果。

如果缺少工具、音频或必须由我操作的连接步骤，请说明具体阻塞和下一步；
不要把未完成的校对或标注当作已经完成。
```

只说“帮我生成初稿”会落在 `piano-transcribe-draft` 的范围内。要做到校订稿，必须同时说清楚“继续校对全部段落，并完成全曲复核”；需要本文完整后处理时，再明确“继续倚音专项整理和最终验收”。`$skill-name` 是 Codex 的显式 skill 调用写法，见[官方说明](https://learn.chatgpt.com/docs/skills-and-plugins)。

“全曲校订稿”表示整曲经过上述流程，仍可能保留人工核验疑点，不代表自动转录能保证逐音完全准确。

## 4. 想分阶段操作时怎么说

### 只制作初稿

```text
请使用 $piano-transcribe-draft，根据 ./songs/我的曲目/钢琴.mp3 制作整首钢琴谱初稿，
保存到 ./songs/我的曲目/output。
忠实保留原音区，整理双手分配和节奏记谱，做到可读、可演奏。
每行四小节，末行可不足；和弦标记仅显示、不播放。
这次先完成初稿，记录音频对齐参数、候选 MIDI 和待精校段落，暂不进入全曲精校。
```

### 已有初稿，继续完成整曲精校

```text
请使用 $piano-song-review，对照 ./songs/我的曲目/钢琴.mp3，
校对已有谱 ./songs/我的曲目/output/初稿.mscz。
先划分音乐段落，再按顺序使用 $piano-section-review 校对所有段落，最后完成全曲复核。
保留原稿，校订结果另存到同一输出目录；沿用初稿的忠实度和排版要求。
将最终疑点通过 MCP 标在谱内，包含原始音频时间，交付 .mscz、PDF 和校对记录。
不要只给分段计划，也不要重新转录覆盖已有修改。
```

### 只修某一段

```text
请使用 $piano-section-review，对照 ./songs/我的曲目/钢琴.mp3，
校对 ./songs/我的曲目/output/当前校订稿.mscz 的印刷第 17—32 小节。
先核对弱起及物理小节编号，只修改这段，保留其他小节和我已有的编辑。
重点检查旋律、低音、重击与节奏，再整理分手和可演奏性。
完成后读回、保存，将仍不确定的位置按原始音频时间标在谱内。
```

### 首轮扒谱和校对后，再精修可读性与可弹性

第一次扒谱及校对完成后，可以追加这句提示，让模型继续复查当前结果：

```text
请你进行全段核对，尤其要保证人类可读性与可弹性
```

如果希望明确范围和保留已有修改，可直接使用下面的完整版本：

```text
请你进行全段核对，尤其要保证人类可读性与可弹性。
请基于刚完成的当前校订稿，使用 $piano-song-review 复核本次整首曲目的全部段落，
按需要使用 $piano-section-review 精修，不从最初的候选或初稿重新覆盖。
保留已有校对和我的手工修改，重点检查双手分配、谱号、节奏分组、碎休止、
连线、和弦跨度、连续跳跃、保持音和前后衔接，以及密集段落的排版。
优先通过分手和记谱改善演奏；忠实保留原音区，不擅自删音或移八度。
完成后保存新的校订版本，说明实际调整、已做的检查和仍需人工核验的位置。
```

这个提示适合首轮之后继续改善谱面；模型应说明实际检查结果，不能把可读性改善等同于逐音准确或真人试奏通过。

### 全曲校对后，专项精修倚音与装饰音群

上面的“全段核对”提示用于整体可读性与可弹性；下面这段用于全曲校对完成后的倚音专项。已有完整校订稿时可以直接使用，不必重新扒谱：

```text
请使用 $piano-grace-review，对全曲校对后的当前钢琴谱进行倚音专项整理。
音频：./songs/我的曲目/钢琴.mp3
当前校订谱：./songs/我的曲目/output/当前校订稿.mscz
输出目录：./songs/我的曲目/output

先读取已有校对进度、音频锚点和疑点记录，保留累计修改与原成品。
请扫描全曲的极短音符和装饰性快速音群，对照音频区分正式跑句、滚奏和倚音；
不要仅凭时值短就转换，也不要为了排版而转换。
保留原音区、每次落键的音高与先后顺序，确定依附主音，重整普通声部时值和主干拍点。
不擅自删音、移八度或用通用装饰符号替代具体音序。
先完成一个代表性候选的转换与验证，再继续其余候选，不停在候选清单。
沿用已经确认的纸张方向、每行小节数及和弦静音要求。
完成保存读回、播放事件检查与受影响页面的视觉验谱；保留未决疑点及原始音频时间。
交付新的 .mscz、PDF 和候选处置记录，分别说明实际核听、结构、播放事件及排版检查结果。
```

此阶段沿用第 2 节的环境，不需要额外转录模型，也不附带一键倚音转换脚本。当前教程对应的 MCP 倚音读取标记不能直接用于写入；能力不足时按 [MuseScore 倚音写入与验收](piano-grace-review/references/musescore-workflow.md) 在独立副本中处理，再由 MuseScore 读回。`section_review.py` 的普通比较不能替代倚音归属和播放时序验证。

如果专项中断，使用 `$piano-grace-review` 读取当前成品和候选状态，先验证“已写入待验收”的项目，再继续未处理候选，避免重复添加倚音。

### 中断后继续

```text
请使用 $piano-song-review，继续 ./songs/我的曲目/output 中未完成的全曲校对任务。
先读取校对计划、进度记录和当前累计校订谱，确认已经完成的范围。
已经写入但尚未验证的段落先核验，再从第一个未完成段落继续。
保留前面已完成的修改，沿用原要求，直到所有段落及全曲复核完成。
```

已有谱面、进度文件名与示例不同时，提供真实路径；恢复任务不应从最早的初稿重新覆盖累计结果。

## 5. 如何判断交付是否完成

- 整曲范围覆盖完整，每个校对段落有实际处理和保存记录。
- `.mscz` 能重新读取，PDF 已检查，排版及和弦播放符合要求。
- 跨段连线、谱号、重复段变奏和双手衔接经过全曲复核。
- 已要求倚音专项时，每组候选有处置状态；转换后的音高顺序、主音归属、普通声部时值、播放事件及受影响页面已核验。
- 最终疑点清单与谱内“需要人工核验”标记对应，并包含原始音频时间。
- 报告明确区分信号分析、实际核听、结构检查和视觉验谱；未完成项如实保留。

运行细节见[初稿工具](piano-transcribe-draft/references/draft-tools.md)、[校对工具](piano-section-review/references/toolchain.md)、[MCP 写入与交付](piano-section-review/references/mcp-delivery.md)、[计划与进度](piano-song-review/references/plan-and-progress.md)及[倚音实施与验收](piano-grace-review/references/musescore-workflow.md)。

## 6. 已验证的范围

2026-12-10，在 Windows、Python 3.11 的独立虚拟环境中验证了：

- 校对与模型依赖安装，两个环境的 `pip check` 均通过。
- TransKun 2.0.1 + PyTorch 2.10.0 CPU 运行合成示例，生成可解析的 MIDI，共 8 个音符。
- 五项脚本测试：歌曲目录搬移、弱起编号映射、段外改动识别、MXL 读取、真实 FFmpeg 音频解码分析。
- MuseScore 将示例导出为有效 MSCZ、PDF；校对脚本读回 MSCZ，与原 MusicXML 的比较无音乐事件变化。
- 从上游取得的 MCP 服务完成协议初始化，注册 70 个工具，包含本流程所需接口；生成的配置指向当前电脑的真实文件。

倚音 skill 本次完成技能结构、引用、路径和文档衔接检查；尚未在本仓库的合成示例上执行倚音转换、播放或视觉验收。上列模型及 MCP 测试不证明倚音专项已端到端验证。

上述验证不等于真实歌曲已逐音校准，也不包含新电脑上的插件界面操作、真人试奏或 GPU 验证。首次使用仍需按第 2.4 节读回目标谱，确认 MuseScore 与 Codex 的实际连接。

## 7. 许可证与非商业使用

本仓库维护者有权许可的原创脚本、skill、文档、示例和测试，采用 **[PolyForm Noncommercial License 1.0.0](LICENSE)**。许可证正文保持官方原文，项目声明见 [NOTICE](NOTICE)。

- 允许许可证规定的个人学习、研究、实验、私人娱乐及其他非商业用途；修改和分发须遵守正文条件。
- 通常情况下，为商业目的使用这套流程，例如提供收费扒谱服务、以销售乐谱为目的运行流程，或将其用于收费产品、服务，不在本许可证许可范围内。超出许可范围的用途需要另行取得相应授权。
- 标准条款的 **Noncommercial Organizations** 对教育、慈善、公共研究、公共安全或卫生、环保及政府机构另有许可，不因其资金来源而排除。不要将上述用途示例理解为删除或收窄这些例外。
- 分发全部或部分材料时，应按许可证保留许可条款或其官方链接，以及 `NOTICE` 中以 `Required Notice:` 开头的声明。四个 skill 目录各自附带 `LICENSE`、`NOTICE`，便于独立安装和分发。
- TransKun、PyTorch、MuseScore、MuseScore MCP 等第三方依赖继续遵循各自许可证，不因本仓库的许可证而改变。本许可证也不授予原曲、录音或第三方乐谱的版权许可。

本项目是限制商业用途的源码可见项目。以上中文说明便于理解，具体授权范围、例外、义务和责任以 [LICENSE](LICENSE) 的标准正文为准；[官方原文](https://polyformproject.org/licenses/noncommercial/1.0.0)可供对照。
