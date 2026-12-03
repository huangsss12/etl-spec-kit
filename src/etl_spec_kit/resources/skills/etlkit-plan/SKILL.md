---
name: etlkit-plan
description: 基于 ETL 需求规范设计数据契约、字段映射、增量与装载、质量和运行方案。用于选择 SQL/Python/Spark/dbt 等实现技术或设计数据流。
---

# ETL Plan

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

根据 spec.md、宪章和已确认的澄清设计 plan.md、contract.json、quality.md、runbook.md。读取 references/stage.md 的契约格式。

记录适配器、版本、依赖、源到目标字段映射、类型/精度/时区、粒度、去重顺序、JOIN 基数和预聚合。批处理、流处理与 CDC 按实际模式设计；不套用不相干的固定流程。

明确更正/删除、迟到、watermark/checkpoint、重试、事务、空结果与历史重跑。采用 upsert 时必须处理本次结果消失的旧键；仅声明主键不能证明幂等。去重与状态过滤顺序需符合源是快照还是事件的真实契约。

quality.md 将每条 AC 对应到可执行测试设计和失败行为，runbook.md 覆盖参数、调度、依赖、监控、回补和回滚。阻断项留有证据，不生成伪造配置。
