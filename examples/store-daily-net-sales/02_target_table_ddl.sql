-- 待映射、不可运行；假设目标结构，不可直接投产；仅供设计评审。
-- 目标系统、字段类型、键和写入语义必须先确认。
-- 如果目标不是关系型系统，请将此文件替换为等价 schema contract。
CREATE TABLE IF NOT EXISTS mart.store_daily_net_sales (
    biz_date DATE NOT NULL COMMENT '业务日期，按支付或退款成功日期归属',
    store_id VARCHAR(64) NOT NULL COMMENT '门店标识',
    paid_order_count BIGINT NOT NULL COMMENT '支付成功日内去重订单数',
    paid_amount DECIMAL(20, 2) NOT NULL COMMENT '支付金额',
    refund_amount DECIMAL(20, 2) NOT NULL COMMENT '退款金额',
    net_sales_amount DECIMAL(20, 2) NOT NULL COMMENT '支付金额减退款金额',
    updated_at DATETIME NOT NULL COMMENT '本次装载时间'
)
PRIMARY KEY (biz_date, store_id);

-- 写入说明：按 biz_date + store_id 同键更新的语义仅为示例，
-- 真实目标系统可能需要追加、覆盖、合并或 upsert 适配。
