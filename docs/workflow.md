# 通用 ETL 技能工作流

项目先立宪；每个需求依次完成规范、澄清、方案、任务、实施与验收。用户明确点名某个阶段时，从该阶段必要上下文继续。

| 阶段 | 技能 | 工件与出口 |
| --- | --- | --- |
| 项目原则 | etlkit-constitution | `.etlkit/constitution.md`：证据、质量、运行和变更约定 |
| 需求 | etlkit-specify | `spec.md`：粒度、公式、时间/时区、规则 R 与验收 AC |
| 澄清 | etlkit-clarify | `clarifications.md`：影响结果的问题、决策与来源；同步规范 |
| 方案 | etlkit-plan | `plan.md`、`contract.json`、`quality.md`、`runbook.md` |
| 任务 | etlkit-tasks | `tasks.md`：依赖、规则/验收引用、路径与验证方法 |
| 实施 | etlkit-implement | 所选技术的真实实现、测试/样例、执行结果 |
| 收敛 | etlkit-converge | `validation.md`：逐项对照实际证据，修复差距并更新状态 |

除了项目宪章，默认工件都在 `specs/NNN-slug/`。CLI feature 命令可以创建模板，也可以由技能直接按项目约定创建。模板中的 TODO_CONFIRM 是未解决事项，不是已确认规则。

## 语义检查

- 数据契约：逻辑字段、粒度、枚举、空值、精度、时区、来源与血缘。
- 关联：明确预期基数，避免多对多膨胀，必要时先去重和预聚合。
- 增量：区分事件时间/处理时间，说明窗口、watermark 或 checkpoint。
- 装载：追加、覆盖、merge/upsert、事务和失败恢复；本次结果消失的旧键不能仅靠 upsert 清理。
- 质量：固定输入/预期输出、重复、迟到更正、删除、空结果、历史回补与重跑两次。
- 运行：SLA、资源、重试、并发、依赖、监控、回补与回滚。

按批、流或 CDC 的实际模式设计；不强迫每个任务执行相同的聚合/关联步骤。不绑定某个引擎、不禁止必要的类型转换，也不限制正式文件数量。

## 证据和门禁

每条业务规则用 R-xxx，验收用 AC-xxx，质量检查用 DQ-xxx，任务用 T-xxx。ID 连接规范、代码、测试和验收记录，不用任务勾选代替证据。

`etl-spec-kit validate <feature>` 可接受草案并显示未决警告；加 `--ready` 会将未决内容和缺少实现/测试视为错误。结构检查不能证明引擎语法、业务结果、性能或部署正确。验收记录必须区分 passed、failed、blocked 和 not-run。

口径变化先修改规范和决策，再更新受影响方案、实现和验证。部署授权与数据平台验证按当前项目实际环境处理。
