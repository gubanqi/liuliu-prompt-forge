# Liuliu Prompt Forge · 溜溜提示词工坊

一个中文优先的 Codex Skill。用它设计提示词、定位失败原因、把提示词迁移到不同工具环境，或比较两版输出。可以独立使用，无需其他 Skill。

## 安装

在支持 Skill 的 Codex 环境中，用 PowerShell 和 Git 执行以下命令。已有同名目录时先检查本地版本，避免覆盖修改。

```powershell
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
git clone https://github.com/gubanqi/liuliu-prompt-forge.git (Join-Path $base 'skills/liuliu-prompt-forge')
```

安装后在新对话中输入以下示例。

```text
$liuliu-prompt-forge 帮我改进这段提示词，给一个能暴露错误的反例。
原文：从商品行提取编号和数量，转为 JSON。编号可能有前导零，数量可能留空。
```

检查生成的提示词能否区分编号 007 和数字 7，也要区分空白数量与真实的 0。

## 常用任务

| 需求 | 在技能名后输入 |
| --- | --- |
| 新建 | 写一段 Python 陪练提示词，每次只出一道题，等我独立作答。 |
| 优化 | 保留字段名和输出格式，消除歧义，并说明改动理由。 |
| 审查 | 找出可能导致编造实验结果的原句，只审查，暂不改写。 |
| 迁移 | 把联网检索提示词改成离线版，列出需要我提供的资料。 |
| 比较 | 对照我提供的两份输出，指出新增通过和退步的用例。 |

## 离线检查 JSON 输出

可选功能。需要 Python 3.9 或更高版本，仅使用标准库。在仓库根目录运行：

```powershell
python -X utf8 scripts/check_outputs.py examples/cases.json examples/before.json examples/after.json
```

示例使用手写数据，预期分别通过 2/4 和 4/4。脚本只检查已有输出，不会调用模型。示例数字不代表模型准确率。真实输出的准备方式见[评测指南](references/evaluation.md)。

## 配合上下文管理

需要在长对话间迁移项目进度时，可另行[安装 Liuliu Context Checkpoint](https://github.com/gubanqi/liuliu-context-checkpoint#安装)。在旧对话发送 `$liuliu-context-checkpoint 存档并迁移`。Checkpoint 负责管理记录和导出 Markdown，Forge 负责生成与审查续接提示词。
