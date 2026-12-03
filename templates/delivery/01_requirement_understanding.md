# 需求理解：<主题>

## 模式与状态

- 模式：`plan`
- 状态：可评审草案
- 生产可用性：不可直接投产
- 实现适配器：`TODO_CONFIRM`
- 运行时：`TODO_CONFIRM`
- 调度器：`TODO_CONFIRM`

## 需求摘要

<业务目标、时效和使用场景>

## 输入完整性

| 输入 | 状态 | 说明 |
| --- | --- | --- |
| 业务目标 | 已确认/待确认 | `TODO_CONFIRM` |
| 源数据契约 | 已确认/缺失 | `TODO_CONFIRM` |
| 样例数据 | 已确认/缺失 | `TODO_CONFIRM` |
| 状态枚举 | 已确认/缺失 | `TODO_CONFIRM` |
| 调度参数 | 已确认/缺失 | `TODO_CONFIRM` |

## 源数据与目标数据

| 类型 | 名称 | 用途 | 可信度 |
| --- | --- | --- | --- |
| 源数据集 | `TODO_CONFIRM` | `TODO_CONFIRM` | 假设 |
| 目标数据集/对象 | `TODO_CONFIRM` | `TODO_CONFIRM` | 假设 |

## 粒度、映射和口径

- 一行代表：`TODO_CONFIRM`
- 业务主键或唯一性：`TODO_CONFIRM`
- 指标公式：`TODO_CONFIRM`
- 时间归属：`TODO_CONFIRM`

## 增量、重跑与质量

- 增量窗口：`[${start_date}, ${end_date})`
- 迟到数据：`TODO_CONFIRM`
- 重跑策略：`TODO_CONFIRM`
- 写入语义：追加/覆盖/合并/upsert：`TODO_CONFIRM`
- 质量检查：唯一性、非空、时间边界、JOIN 膨胀、指标对账、范围裁剪

## 风险与待确认项

- `TODO_CONFIRM`
- 当前文件只供设计评审，不能直接投产。
