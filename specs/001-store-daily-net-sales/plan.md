# 技术方案：门店每日净销售额

## 实现适配器

- 处理模式：批处理
- 实现适配器：`TODO_CONFIRM`（可选 SQL、Python、Spark、Flink、dbt 或现有任务框架）
- 运行时和调度器：`TODO_CONFIRM`
- 目标系统：`TODO_CONFIRM`

## 目标链路

```text
源支付数据 + 源退款数据
  -> 范围过滤
  -> 业务键去重
  -> 各自按门店和成功日期预聚合
  -> 日期/门店键集合
  -> 左连接支付与退款汇总
  -> 计算净销售额
  -> 目标数据集按适配器语义写入
```

## 假设源数据集

| 数据集 | 用途 | 关键字段 |
| --- | --- | --- |
| `raw.payment_order` | 支付成功记录 | `payment_id`, `order_id`, `store_id`, `payment_status`, `payment_success_time`, `paid_amount` |
| `raw.refund_order` | 退款成功记录 | `refund_id`, `order_id`, `store_id`, `refund_status`, `refund_success_time`, `refund_amount` |

以上均为示例假设，真实环境需要映射和类型核对。

## 目标结构

`mart.store_daily_net_sales`，唯一粒度为 `biz_date + store_id`。键、分区、排序、索引、物化和写入语义由目标系统适配器确定；示例采用同键更新语义以支持历史重跑。

## 关键设计

- 付款和退款先各自过滤、去重、预聚合，避免明细互相 JOIN 造成金额膨胀。
- 用 `keys` CTE 保留只有退款没有支付的门店日期，使净销售额可以为负。
- 使用 `[${start_date}, ${end_date})`，读取范围与写入范围一致。
- 目标装载方式由适配器决定，可以是追加、覆盖、合并或幂等 upsert；必须写清楚重跑行为。
- 类型转换由适配器实现；如果真实源数据类型不兼容，先修改映射或准备层，并在需求理解文件中登记。
