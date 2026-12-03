---
name: etlkit-implement
description: 按已明确的 ETL 规范和任务生成或修改真实 SQL、代码、模型、调度配置与测试。用于 ETL 实施阶段，保留指定引擎与调度工具。
---

# ETL Implement

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

读取规范、契约、方案、质量计划与任务后实施。按项目选定的引擎/版本编写 implementation/ 下的代码、DDL/模型和配置，在 tests/ 中加入能证明 AC 的固定样例与可执行测试。

可直接采用项目已有路径并在 tasks.md 记录，避免另造重复实现。若 CLI --ready 采用默认 implementation/ 与 tests/，可在这些目录记录实际入口，不复制代码。

遵守已确认的时间、类型、去重、过滤与写入语义。为窗口消失的键、空结果、更正与删除设计可验证的处理。依赖缺失或环境不可访问时完成可做部分，并在 validation.md 记录未执行检查的准确原因。

运行适用的本地测试。每个 done 任务对应文件和测试证据；不把静态检查通过写成生产执行或部署成功。
