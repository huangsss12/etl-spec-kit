---
name: etlkit-tasks
description: 把评审后的 ETL 方案拆成可执行、可追溯的任务与依赖。用于从数据规范和技术方案进入开发实施之前。
---

# ETL Tasks

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

读取 spec.md、plan.md、contract.json、quality.md 与 runbook.md。输出 tasks.md，用稳定任务 ID 记录依赖、规则/验收 ID、交付路径、执行动作和验证方法。

任务覆盖契约、目标对象、转换、装载、质量测试、调度、监控和回滚；按依赖排序，允许独立任务并行执行但不要自动创建其他 agent。

未解决的业务口径标记为阻断相关任务；不阻断无依赖的开发。任务状态只随实际证据改变，不因为生成任务文本就标记完成。
