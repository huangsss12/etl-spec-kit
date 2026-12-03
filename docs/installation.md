# 安装与调用

## 两层安装

1. `uv tool install --from git+https://github.com/huangsss12/etl-spec-kit.git etl-spec-kit` 安装命令行工具，包含所有技能资源。
2. 在项目目录 `etl-spec-kit init --here --agent codex`，将 8 个技能复制到 agent 能发现的目录，并生成 `.etlkit/`。

只装 CLI 不会在所有项目自动启用技能。需要跨项目可见时使用 `etl-spec-kit skills install --agent codex --global`。

pip 用户安装的 Scripts 目录可能未在 PATH 中，所有命令均可用 `python -m etl_spec_kit ...` 等价执行。

## Agent 路径和调用

| Agent | 项目技能目录 | 用户技能目录 | 显式调用 |
| --- | --- | --- | --- |
| Codex | `.agents/skills/` | `~/.agents/skills/`；CODEX_HOME 设置时 `$CODEX_HOME/skills/` | `$etlkit-specify`、`/skills` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | `/etlkit-specify` |
| Generic | `.agents/skills/` 或 `--dest` | 由 agent 配置 | 由 agent 定义 |

项目和全局不要同时安装不同版本的同名技能；若都存在，先检查 agent 的覆盖优先级。安装后在新一轮对话或新会话中检查技能列表。当前对话的技能目录是开始时加载的，安装器不能自行刷新它。

这些是 agent 技能，终端中输入 `$etlkit-plan` 不会运行流程。CLI 也不会替你调用模型；它负责安装、初始化、创建模板和结构检查。

## 命令

```sh
etl-spec-kit --version
etl-spec-kit init --here --agent codex
etl-spec-kit init demo --agent claude
etl-spec-kit feature daily-sales --project demo --title "日销售"
etl-spec-kit skills list
etl-spec-kit skills install --agent codex --global
etl-spec-kit skills install --dest /path/to/skills
etl-spec-kit doctor --dest /path/to/skills
etl-spec-kit validate demo/specs/001-daily-sales
etl-spec-kit validate demo/specs/001-daily-sales --ready
```

`doctor` 校验安装文件完整性，不证明运行中的 agent 已载入技能。`validate` 检查工件、JSON 契约的字段/粒度一致性和未决标记，不能替代 ETL 行为测试。

## 更新与移除

更新 CLI 后重新执行对应安装命令。安装器只更新自身管理且内容未被修改的技能，遇到冲突会在写入前停止。项目 `.etlkit/templates/` 和宪章只补缺，不覆盖已有决定。

要移除技能，先确认 agent 不再使用，然后删除技能目录中本套件的 `etlkit`、`etlkit-*` 目录。业务工件在 `.etlkit/` 与 `specs/`，移除技能不要求删除这些文件。工具可用 `uv tool uninstall etl-spec-kit` 或 `python -m pip uninstall etl-spec-kit` 移除。

## 来源

- Codex Agent Skills：https://developers.openai.com/codex/skills/
- GitHub Spec-Kit：https://github.com/github/spec-kit
- Claude Code Skills：https://code.claude.com/docs/en/skills

本项目独立实现，不使用 GitHub Spec-Kit 的 speckit 名称或覆盖其技能。
