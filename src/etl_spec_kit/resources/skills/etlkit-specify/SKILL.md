---
name: etlkit-specify
description: 将 ETL/ELT 业务需求变成有粒度、指标、时间归属、边界和验收样例的规范。用于新数据流需求或业务口径变更，暂不编造源字段或实现 SQL。
---

# ETL Specify

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

提取用户原始需求及可核验材料，分开登记事实、推断和问题。定位或新建 specs/NNN-slug/，输出 spec.md，并把未明确事项登记到 clarifications.md。

规范先回答做什么、为什么、如何验收：粒度、指标公式、来源、状态、时间归属/时区、SLA、上下游和边界。用 R-001 等规则 ID 与 AC-001 等验收 ID 关联输入和预期输出。

跨日退款、重复、更正、删除、空输入、迟到和重跑等情况按业务适用性列出。缺源结构也可形成草案，但不要把假设字段写成已存在的事实，不提前生成声称可运行的任务。
