---
name: etlkit-clarify
description: 澄清 ETL 规范中会改变业务结果、数据契约或运行行为的歧义。用于需求缺口、冲突口径或需要确认增量与重跑规则的情形。
---

# ETL Clarify

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

读取 spec.md 与现有数据材料。优先找会改变粒度、指标、日期归属、去重、更正/删除或装载语义的问题。

将问题、影响、建议选项和状态记录在 clarifications.md。只向用户询问当前资料不能回答的关键问题，并继续不依赖答案的工作。

把用户答复和真实来源回写 spec.md；受影响时同步 contract.json、plan.md、quality.md 和任务。没有答复不能把建议选项当作已确认。只有决策真正解决的项才能关闭。
