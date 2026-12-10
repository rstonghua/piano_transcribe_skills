# 钢琴扒谱 Skills

用于指导 Codex 根据钢琴音频制作 MuseScore 初稿，再逐段校对并完成全曲复核。适用于可访问本机音频、乐谱及工具的 Codex 环境。

| 技能 | 用途 |
| --- | --- |
| [piano-transcribe-draft](piano-transcribe-draft/SKILL.md) | 从钢琴音频制作完整、可读且可演奏的乐谱初稿 |
| [piano-section-review](piano-section-review/SKILL.md) | 对照音频校对已有乐谱的指定段落 |
| [piano-song-review](piano-song-review/SKILL.md) | 划分歌曲结构，依次校对各段并完成全曲复核 |

完整流程：**音频 → 初稿 → 划分段落 → 逐段校对 → 全曲复核 → 校订稿**。`piano-song-review` 会按顺序使用 `piano-section-review`，不用手动为每段重新发送指令。

## 1. 安装 skill

以下两种方式任选一种。建议一起安装三个 skill，保留每个目录内的 `SKILL.md`、`references/` 和 `agents/`。

### 方法 A：让 Codex 安装

把下面这段话发给 Codex（这是聊天指令，不是终端命令）：

```text
请使用 $skill-installer，从 GitHub 仓库 rstonghua/piano_transcribe_skills 的 main 分支安装以下三个 skill：
- piano-transcribe-draft
- piano-section-review
- piano-song-review

仓库：https://github.com/rstonghua/piano_transcribe_skills
请保留各 skill 的完整目录，并告诉我实际安装位置。
如果已有同名 skill，先比较版本并说明差异，保留我已有的自定义修改。
```

安装器会选择其支持的安装目录；私有仓库需要当前环境已有访问权限。安装后在下一条消息中验证是否能找到三个 skill；如果没有显示，重启 Codex 再试。

### 方法 B：手动复制完整目录

1. 下载并解压仓库，或运行 `git clone https://github.com/rstonghua/piano_transcribe_skills.git`。
2. 将三个 `piano-*` 文件夹放到下面一个位置。选择用户级目录可在多个扒谱项目中使用；选择项目级目录只在对应项目中使用。
3. 保持三个目录并列，不要只复制 `SKILL.md`，也不要多套一层仓库文件夹。已有同名目录时先保留本地修改，再更新。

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
└── piano-song-review/
    ├── SKILL.md
    ├── references/
    └── agents/
```

如果安装器已将技能装在 `.codex/skills` 等当前客户端支持的位置，沿用它报告的路径即可，不必再复制到另一个目录。同名技能不要重复安装。手动发现路径与刷新方式参考 [Codex 官方 skill 文档](https://learn.chatgpt.com/docs/build-skills#where-to-save-skills)。

### 验证安装

```text
请确认能找到 piano-transcribe-draft、piano-section-review、piano-song-review，
分别读取它们的 SKILL.md，检查 references 和跨 skill 引用能否访问。
只检查安装状态，暂不开始扒谱。
```

## 2. 准备音频和工具环境

**安装 skill 只安装工作流程，不会自动安装扒谱软件。** 本仓库不包含音频、成品谱、模型权重、Python 虚拟环境、MuseScore MCP 源码或 `section_review.py` 等外部脚本。

| 资源 | 用途与要求 |
| --- | --- |
| 钢琴／键盘音轨 | 提供真实文件；建议使用已分离音轨。混音需说明，是否分离另行确定 |
| MuseScore | 打开、保存可编辑谱，并导出 PDF 检查版式 |
| MuseScore MCP | 实时读取和修改目标谱、写入疑点标记；目标窗口需运行对应插件 |
| Python、FFmpeg | 音频解码、分析和格式转换 |
| 钢琴转录模型 | 从零生成候选音符，例如 TransKun；模型与权重需单独安装，已有候选可复用 |
| 校对脚本 | 参考流程使用外部 `section_review.py`；仓库未提供，缺失时要说明并评估可用替代工具 |

先在 Codex 中打开用于扒谱的工作目录。下文把这个目录称为“工作区”，示例布局如下；`tools/`、`songs/` 由你在工作区自行准备，不是仓库附带的资源：

```text
扒谱工作区/
├── tools/
│   ├── 校对可参考使用脚本/
│   │   └── section_review.py
│   └── mcp-musescore/
│       └── mcp-musescore-main/
│           ├── server.py
│           └── skills/mcp-musescore/references/
└── songs/
    └── 我的曲目/
        ├── 钢琴.mp3
        └── output/
```

路径规则：

- Markdown 文档链接相对当前文档；三个 skill 之间通过相邻目录引用。
- 命令示例中的 `./tools/`、`./songs/` 相对工作区根目录。执行前切换到该目录，不从安装 skill 的目录运行。
- 校对 JSON 中的文件路径相对该 JSON 所在目录。例如 JSON 和音频同目录时，`audio` 写为 `钢琴.mp3`。
- Python 使用已经准备好依赖的环境；MuseScore、FFmpeg 从系统命令或现有配置定位。实际工具目录不同，先告诉 Codex 对应位置。
- MCP 接口需要绝对路径时，由助手在运行时将相对路径解析为绝对路径；文档不写死某台电脑的盘符或用户名。

首次使用可发送：

```text
请为这三个钢琴 skill 检查当前工作区的运行环境。
音频：./songs/我的曲目/钢琴.mp3
外部工具目录：./tools
请检查 MuseScore、MCP 连接、Python、FFmpeg、钢琴转录模型及校对脚本是否可用，
区分“已经可用”和“仍需安装／提供”的部分，并检查 skill 中的工具路径是否匹配。
先报告缺项及配置办法，暂不开始整曲转录。
```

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
按顺序使用 $piano-section-review 对照音频校对全部段落，最后完成全曲复核。
本次已授权以上完整流程，不要停在初稿、分段表或第一个段落。

要求：
1. 忠实保留原音区、旋律、低音和主要织体；先通过分手、谱号和节奏记谱改善可读性与可演奏性。
   不擅自删音或移八度；需要编配时说明具体位置和原因。
2. 根据音频确认拍号、速度、弱起及 swing／三连音等律动，不套用其他歌曲的参数。
3. 每行四小节，末行可以不足；添加有依据的和弦标记，标记仅显示、不额外播放。
4. 保留原音频、初稿和各段校对进度；逐段保存，检查前后衔接，保留已有修改。
5. 全曲复核后，将仍不确定的位置通过 MCP 在谱内标注
   “需要人工核验｜原始音频时间｜简短疑点”。
6. 交付可编辑的 .mscz、用于查看的 PDF、分段校对记录和剩余疑点清单。
   检查实际保存文件、全曲覆盖、排版和疑点标记；分别说明信号分析与实际播放核听的结果。

如果缺少工具、音频或必须由我操作的连接步骤，请说明具体阻塞和下一步；
不要把未完成的校对或标注当作已经完成。
```

只说“帮我生成初稿”会落在 `piano-transcribe-draft` 的范围内。要做到校订稿，必须同时说清楚“继续校对全部段落，并完成全曲复核”。`$skill-name` 是 Codex 的显式 skill 调用写法，见[官方说明](https://learn.chatgpt.com/docs/skills-and-plugins)。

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
- 最终疑点清单与谱内“需要人工核验”标记对应，并包含原始音频时间。
- 报告明确区分信号分析、实际核听、结构检查和视觉验谱；未完成项如实保留。

运行细节见[初稿工具](piano-transcribe-draft/references/draft-tools.md)、[校对工具](piano-section-review/references/toolchain.md)、[MCP 写入与交付](piano-section-review/references/mcp-delivery.md)及[计划与进度](piano-song-review/references/plan-and-progress.md)。
