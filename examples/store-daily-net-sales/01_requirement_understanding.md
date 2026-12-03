# 需求理解：门店每日净销售额

## 模式与状态

- 模式：`plan`
- 状态：可评审草案
- 生产可用性：不可直接投产
- 实现适配器：`TODO_CONFIRM`
- 运行时：`TODO_CONFIRM`
- 调度器：`TODO_CONFIRM`
- 说明：源数据、字段类型、资源和写入参数均为假设，需在真实环境映射后重新评审。

## 需求摘要

每天早上 8 点前，按门店统计前一日支付订单数、支付金额、退款金额和净销售额，并支持历史日期重跑。

## 输入完整性

| 输入 | 状态 | 说明 |
| --- | --- | --- |
| 业务目标 | 已确认 | 来自示例需求 |
| 真实源数据契约 | 缺失 | 以下源数据集和字段是设计假设 |
| 样例数据 | 缺失 | 仅有验收场景，无真实数据 |
| 状态枚举 | 缺失 | `SUCCESS`、`FAILED` 为待确认假设 |
| 运行时、调度参数 | 缺失 | 使用 `${start_date}`、`${end_date}` 占位 |

## 源数据与目标数据

| 类型 | 名称 | 用途 | 可信度 |
| --- | --- | --- | --- |
| 源数据集 | `raw.payment_order` | 支付成功明细 | 假设 |
| 源数据集 | `raw.refund_order` | 退款成功明细 | 假设 |
| 目标数据集 | `mart.store_daily_net_sales` | 门店日指标 | 假设 |

## 目标粒度

一行代表一个业务日期和一个门店：`biz_date + store_id`。目标数据集的唯一性和写入方式由目标系统适配器确定；示例假设使用同键更新语义支持同一日期重跑。

## 字段映射与指标

### 支付源数据集 `raw.payment_order`

| 字段 | 类型假设 | 用途 |
| --- | --- | --- |
| `payment_id` | VARCHAR(64) | 去重键 |
| `order_id` | VARCHAR(64) | 支付订单去重计数 |
| `store_id` | VARCHAR(64) | 门店维度 |
| `payment_status` | VARCHAR(32) | 仅统计 `SUCCESS` |
| `payment_success_time` | DATETIME | 支付日期和增量过滤 |
| `paid_amount` | DECIMAL(18,2) | 支付金额 |
| `source_updated_at` | DATETIME | 去重保留最新记录 |
| `ingest_time` | DATETIME | 同时刻记录的次级排序 |

### 退款源数据集 `raw.refund_order`

| 字段 | 类型假设 | 用途 |
| --- | --- | --- |
| `refund_id` | VARCHAR(64) | 去重键 |
| `order_id` | VARCHAR(64) | 业务关联字段，当前仅保留审计意义 |
| `store_id` | VARCHAR(64) | 门店维度 |
| `refund_status` | VARCHAR(32) | 仅统计 `SUCCESS` |
| `refund_success_time` | DATETIME | 退款日期和增量过滤 |
| `refund_amount` | DECIMAL(18,2) | 退款金额 |
| `source_updated_at` | DATETIME | 去重保留最新记录 |
| `ingest_time` | DATETIME | 同时刻记录的次级排序 |

### 目标指标

- `paid_order_count`：支付成功日内去重后的 `order_id` 数量。
- `paid_amount`：支付成功日内去重后的支付金额之和。
- `refund_amount`：退款成功日内去重后的退款金额之和。
- `net_sales_amount`：`paid_amount - refund_amount`。

支付按支付成功日归属，退款按退款成功日归属；跨日退款按退款日扣减。

## 增量、范围与重跑

- 增量窗口：`[${start_date}, ${end_date})`。
- 源数据按成功时间过滤；目标数据按 `biz_date` 写入。
- 同一业务日期重跑依赖目标系统适配器的幂等或同键更新语义。
- 迟到数据回补窗口和调度触发方式：`TODO_CONFIRM`。
- 目标系统的分区、排序、索引、容量和保留参数：`TODO_CONFIRM`。
- 实现适配器（SQL/Python/Spark/Flink/dbt 等）和运行时版本：`TODO_CONFIRM`。

## 风险与待确认项

1. 两个源数据集的真实名称、字段类型和范围字段待确认。
2. `payment_id`、`refund_id` 是否稳定唯一待确认。
3. 同一订单多次成功支付的金额和计数口径待确认。
4. `SUCCESS`、`FAILED` 的真实枚举值待确认。
5. 目标系统键、分区、排序和写入参数待确认。
6. 类型不兼容时，必须调整源数据准备层或目标结构；转换语法由适配器确认。

以上缺失信息会阻断生产上线，但不阻断当前设计评审。当前四文件只供设计评审，不能直接投产。

## 验收标准

- 12 月 1 日支付 100 元、12 月 2 日退款 30 元：12 月 1 日净销售额 100，12 月 2 日净销售额 -30。
- 同一 `payment_id` 重复到达：金额只计算一次。
- 同一业务日期重跑：目标唯一键结果一致。
- 退款状态为 `FAILED`：不计入退款金额。
- 目标结果不存在相同 `biz_date + store_id` 的重复行。
