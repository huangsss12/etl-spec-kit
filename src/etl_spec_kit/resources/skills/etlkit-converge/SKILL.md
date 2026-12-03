---
name: etlkit-converge
description: 对照 ETL 需求、方案、任务和验收证据检查实现并修复缺口，收敛到可交付状态。用于 ETL 验收、实现完成检查或业务规则变更后的回归。
---

# ETL Converge

## 定位与约定

以用户明确给定的项目/feature 为准；否则从项目根向上找 .etlkit/project.json 的 active_feature，并核对 specs/ 下对应目录。多个候选无法区分时确认具体需求，不猜测。

默认产物位于 specs/NNN-slug/，读取 .etlkit/constitution.md 及相关已有材料。CLI 可用时 `etl-spec-kit feature <slug> --title <主题>` 会创建模板；不可用时按当前阶段直接创建所需文件。

保持引擎、语言、调度器和输入形式通用。事实与假设分开，未决项用 TODO_CONFIRM；仅补齐当前阶段相关内容。参考 [阶段细则](references/stage.md)。

## 执行

逐条对照 R、AC、DQ 和 T，检查规范到实现、测试、运行手册的追踪关系。不要只看任务勾选或工具输出 OK。

运行可以执行的测试，关注重复、关联膨胀、精度、时间边界、迟到、更正、删除、空窗口、历史重跑和失败恢复。发现已授权范围内的缺口就修复，并只重跑相关验证；不要为追求通过修改业务预期。

输出 validation.md：每项要求为 passed/failed/blocked/not-run，附实际命令和证据路径，说明未验证环境。更新 tasks.md 的真实状态。

有 CLI 时运行 etl-spec-kit validate <feature> --ready；这只校验结构、未决标记和产物存在，不能替代行为测试。缺失目标环境时可以标注本地完成、集成未验，不声称全流程完成。
