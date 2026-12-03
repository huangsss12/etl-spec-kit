---
name: etlkit
description: 引导通用 ETL/ELT 规范驱动开发并选择当前阶段。当用户要求按 ETL Spec-Kit 开始或继续数据流开发时使用。
---

# ETL Kit

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

识别项目当前阶段并引导继续，不要把所有阶段一次性标成完成。

- 全新项目：引导 constitution → specify；规范缺口优先 clarify。
- 规范已明确：plan → tasks → implement → converge。
- 明确点名阶段：保留用户指定的阶段与范围，缺少材料时做该阶段可完成的部分。
- 已有实现：converge 对照规范补缺；口径改变时先修规范和受影响工件。

本套件含 `$etlkit-constitution`、`$etlkit-specify`、`$etlkit-clarify`、`$etlkit-plan`、`$etlkit-tasks`、`$etlkit-implement`、`$etlkit-converge`。在当前 agent 的技能目录中读取所选阶段的 SKILL.md；该目录由安装器一起安装。对未安装的阶段，直接使用 references/stage.md 中的流程约定，不声称调用了不存在的工具。

项目尚未初始化且 CLI 可用时，运行 `etl-spec-kit init --here --agent codex`，agent 为 Claude 时改为 claude；如果只有技能安装，则按下列路径直接创建项目文件即可。
