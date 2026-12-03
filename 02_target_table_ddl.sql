-- 目标结构模板，适用于有 SQL DDL 的目标系统。
-- 如果目标是文件、API、消息或非关系型对象，请将本文件替换为 schema contract，
-- 并在 plan.md 中记录对应适配器。所有 TODO_CONFIRM 必须在真实映射和部署评审后处理。
CREATE TABLE IF NOT EXISTS <database>.<table_name> (
    <column_name> <data_type> NOT NULL COMMENT '<description>'
)
PRIMARY KEY (<business_key>);
