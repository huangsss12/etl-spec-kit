-- 待映射、不可运行；假设 ETL SQL，不可直接投产；仅供设计评审/草稿编辑。
-- 上述注释是使用禁令，不是引擎级执行锁。
-- 参数：${start_date}、${end_date}，由目标调度器或运行时绑定。
WITH payment_candidates AS (
    SELECT
        payment_id,
        order_id,
        store_id,
        payment_status,
        payment_success_time,
        paid_amount,
        source_updated_at,
        ingest_time,
        ROW_NUMBER() OVER (
            PARTITION BY payment_id
            ORDER BY source_updated_at DESC, ingest_time DESC
        ) AS payment_rn
    FROM raw.payment_order
    WHERE payment_success_time >= '${start_date}'
      AND payment_success_time < '${end_date}'
      AND payment_status = 'SUCCESS'
), payment_deduplicated AS (
    SELECT
        payment_id,
        order_id,
        store_id,
        payment_success_time,
        paid_amount
    FROM payment_candidates
    WHERE payment_rn = 1
), payment_daily AS (
    SELECT
        DATE(payment_success_time) AS biz_date,
        store_id,
        COUNT(DISTINCT order_id) AS paid_order_count,
        SUM(paid_amount) AS paid_amount
    FROM payment_deduplicated
    GROUP BY DATE(payment_success_time), store_id
), refund_candidates AS (
    SELECT
        refund_id,
        order_id,
        store_id,
        refund_status,
        refund_success_time,
        refund_amount,
        source_updated_at,
        ingest_time,
        ROW_NUMBER() OVER (
            PARTITION BY refund_id
            ORDER BY source_updated_at DESC, ingest_time DESC
        ) AS refund_rn
    FROM raw.refund_order
    WHERE refund_success_time >= '${start_date}'
      AND refund_success_time < '${end_date}'
      AND refund_status = 'SUCCESS'
), refund_deduplicated AS (
    SELECT
        refund_id,
        order_id,
        store_id,
        refund_success_time,
        refund_amount
    FROM refund_candidates
    WHERE refund_rn = 1
), refund_daily AS (
    SELECT
        DATE(refund_success_time) AS biz_date,
        store_id,
        SUM(refund_amount) AS refund_amount
    FROM refund_deduplicated
    GROUP BY DATE(refund_success_time), store_id
), daily_keys AS (
    SELECT biz_date, store_id
    FROM payment_daily
    UNION
    SELECT biz_date, store_id
    FROM refund_daily
), daily_metrics AS (
    SELECT
        k.biz_date,
        k.store_id,
        COALESCE(p.paid_order_count, 0) AS paid_order_count,
        COALESCE(p.paid_amount, 0.00) AS paid_amount,
        COALESCE(r.refund_amount, 0.00) AS refund_amount
    FROM daily_keys k
    LEFT JOIN payment_daily p
        ON k.biz_date = p.biz_date
       AND k.store_id = p.store_id
    LEFT JOIN refund_daily r
        ON k.biz_date = r.biz_date
       AND k.store_id = r.store_id
)
INSERT INTO mart.store_daily_net_sales (
    biz_date,
    store_id,
    paid_order_count,
    paid_amount,
    refund_amount,
    net_sales_amount,
    updated_at
)
SELECT
    biz_date,
    store_id,
    paid_order_count,
    paid_amount,
    refund_amount,
    paid_amount - refund_amount AS net_sales_amount,
    CURRENT_TIMESTAMP AS updated_at
FROM daily_metrics;

-- 运行说明：真实数据集、字段类型、状态枚举、目标写入语义、适配器和调度参数确认后，
-- 才能在开发环境进行测试。当前文件不包含测试 SQL。
