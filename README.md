# 钢琴扒谱 Skills

用于 MuseScore 钢琴音频转录、分段校对和全曲校对的三个技能。

| 技能 | 用途 |
| --- | --- |
| [piano-transcribe-draft](piano-transcribe-draft/SKILL.md) | 从钢琴音频制作完整、可读且可演奏的乐谱初稿 |
| [piano-section-review](piano-section-review/SKILL.md) | 对照音频校对已有乐谱的指定段落 |
| [piano-song-review](piano-song-review/SKILL.md) | 划分歌曲结构，依次校对各段并完成全曲复核 |

每个技能目录包含 `SKILL.md`、`references/` 和 `agents/`，使用时应保留完整目录。全曲校对依赖分段校对技能。

## 内容范围

本仓库保存技能指令及参考文档，不包含鼓谱技能、歌曲音频、乐谱成品、模型权重、Python 虚拟环境或外部工具源码。

这些技能指导助手使用实际工具完成任务，本身不是独立运行的转录程序。

## 环境依赖

文档保留了原使用环境中的 Windows 绝对路径，例如 `D:/扒谱实验/可复用工具` 和 `C:/Users/99585/.codex/skills`。在其他电脑使用前，需要按实际安装位置调整这些路径。

相关流程依赖 MuseScore、MuseScore MCP、Python 音频分析工具、FFmpeg，以及按任务选用的钢琴转录模型。文档引用的 `section_review.py` 等外部脚本未包含在本仓库中；仅下载这三个技能不能复现完整的本机工具环境。

具体依赖和能力限制见各技能的参考文档。音频分析、模型候选和实际播放核听应分别记录，不能将候选结果视为逐音定稿。
