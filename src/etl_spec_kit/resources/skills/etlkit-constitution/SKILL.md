---
name: etlkit-constitution
description: 创建或修订 ETL 项目宪章，确定数据契约、质量、可重跑与交付原则。在开始规范驱动数据开发或调整项目原则时使用。
---

# ETL Constitution

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

读取已有 .etlkit/constitution.md、仓库规则和团队约定。将源证据、命名、时区、精度、质量阈值、重跑和运行责任写成可核验的原则。

输出 .etlkit/constitution.md。已有根目录 constitution.md 时先复用其有效规则并注明来源，不另造冲突原则。保留用户选择的运行平台与实现语言；未指定时记录待定，不擅自选择云厂商。

修订已有宪章时列明哪些现有规范、实现或测试需要同步，不重写无关的项目规则。
