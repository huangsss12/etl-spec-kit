# ETL Spec-Kit

可安装的通用 ETL/ELT 规范驱动开发技能套件。安装后直接在 agent 对话中调用宪章、需求、澄清、方案、任务、实现和验收技能，不绑定数据引擎、实现语言或调度器。

借鉴 GitHub Spec-Kit 的阶段工作流，独立实现 ETL 数据契约、增量/重跑、质量与运行规范。不是 GitHub 官方 Spec-Kit 插件；不需要先安装 Spec-Kit，也不依赖其他 ETL skill。

## 安装

需要 Python 3.10+。推荐用 uv 安装 CLI：

```sh
uv tool install --from git+https://github.com/huangsss12/etl-spec-kit.git etl-spec-kit
etl-spec-kit --version
```

也可以用 pip：

```sh
python -m pip install git+https://github.com/huangsss12/etl-spec-kit.git
```

尚未发布到 PyPI，因此请使用上面的 GitHub 地址，不能仅运行 `pip install etl-spec-kit`。

Windows 用户若用 pip 安装后终端找不到 `etl-spec-kit`，可将下面命令中的入口改为 `python -m etl_spec_kit`，例如 `python -m etl_spec_kit init --here --agent codex`，无需修改 PATH。

## 在项目中启用

在项目目录运行：

```sh
etl-spec-kit init --here --agent codex
etl-spec-kit doctor
```

也可以创建新项目：

```sh
etl-spec-kit init my-data-project --agent codex
```

Codex 技能安装到项目 `.agents/skills/`；新一轮对话中可用 `$etlkit-*` 显式选择，或在 `/skills` 中选择。Claude Code 使用：

```sh
etl-spec-kit init --here --agent claude
etl-spec-kit doctor --agent claude
```

它将技能安装到 `.claude/skills/`，在 Claude Code 中使用 `/etlkit-*`。其他支持 Agent Skills 的 agent 可使用 `--agent generic` 或 `skills install --dest <技能目录>`；其自动发现和调用入口以该 agent 为准。

## 在 agent 对话中调用

下面是 **Codex 对话消息**，不是终端命令：

```text
$etlkit-constitution 建立字段来源、数据质量、重跑、监控和变更原则。
$etlkit-specify 每天 8 点前统计昨日各门店支付金额、退款金额与净销售额，支持历史重跑。
$etlkit-clarify
$etlkit-plan 用现有项目的引擎和调度器，明确源字段映射、去重、装载与质量规则。
$etlkit-tasks
$etlkit-implement
$etlkit-converge
```

也可以用 `$etlkit` 由入口技能识别当前阶段，或用自然语言请求 agent 按 ETL Spec-Kit 工作。技能默认允许自动发现，实际是否被选择由 agent 决定。

| 技能 | 主要输出 |
| --- | --- |
| `etlkit` | 识别当前需求与阶段并引导继续 |
| `etlkit-constitution` | `.etlkit/constitution.md` 项目原则 |
| `etlkit-specify` | `spec.md` 指标、粒度、规则 ID、验收样例 |
| `etlkit-clarify` | `clarifications.md` 问题、决策与证据 |
| `etlkit-plan` | `plan.md`、`contract.json`、`quality.md`、`runbook.md` |
| `etlkit-tasks` | `tasks.md` 任务、依赖与验证方法 |
| `etlkit-implement` | 实际代码、DDL/模型、配置、测试与运行结果 |
| `etlkit-converge` | `validation.md` 逐条验收并修复缺口 |

## 项目结构

```text
my-data-project/
  .agents/skills/etlkit-*/     # Codex；Claude 为 .claude/skills/
  .etlkit/
    project.json             # 当前需求与安装信息
    constitution.md
    templates/
  specs/001-daily-sales/
    spec.md
    clarifications.md
    plan.md
    contract.json
    quality.md
    tasks.md
    runbook.md
    implementation/          # 实施阶段按所选技术生成
    tests/                   # 固定样例与可执行验证
    validation.md
```

创建需求骨架和检查：

```sh
etl-spec-kit feature daily-sales --title "门店每日净销售额"
etl-spec-kit validate specs/001-daily-sales
etl-spec-kit validate specs/001-daily-sales --ready
```

普通检查允许草案中的 `TODO_CONFIRM` 并显示警告；`--ready` 对未决项、缺少实现/测试返回非零退出码。两者检查结构与逻辑契约，业务结果、引擎语法、集成性能与部署仍需实际测试证据。

## 全局安装与升级

只安装技能，不初始化项目：

```sh
etl-spec-kit skills install --agent codex --global
etl-spec-kit doctor --agent codex --global
etl-spec-kit skills list
```

Codex 全局默认使用 `~/.agents/skills/`；设置 `CODEX_HOME` 时使用 `$CODEX_HOME/skills/`。也可明确指定现有技能目录，例如 `etl-spec-kit skills install --dest ~/.codex/skills`。Claude 全局目录为 `~/.claude/skills/`。

升级先更新 CLI，再在各项目重新运行 init（或重新安装全局技能）：

```sh
uv tool upgrade etl-spec-kit
etl-spec-kit init --here --agent codex
```

安装器校验本套件拥有的技能文件；遇到同名的其他技能或本地修改会停止，不覆盖。重复 init 保留项目宪章、需求和模板的本地编辑；新增模板才会补充。模板升级需自行合并，不静默覆盖已有业务规范。

## 开发与验证

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python scripts/validate_etl.py examples/store-daily-net-sales
```

`examples/store-daily-net-sales` 与根目录 `templates/` 保留早期文档示例；四文件只是那个 SQL 示例的格式，不限制新技能流程的文件数量或技术选择。示例仍有假设，不能直接投产。

CLI 使用 Python 标准库，在本地生成文件和安装技能，不连接数据库、不提交调度、不调用 agent API、不要求模型 API Key。执行引擎代码、读取源系统和发布任务由实际 agent 按当前授权处理。

更多说明见 [安装与调用](docs/installation.md)、[阶段工作流](docs/workflow.md)、[适配器契约](docs/adapter-contract.md)。
