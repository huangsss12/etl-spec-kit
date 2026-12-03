-- 待映射、不可运行；假设表 SQL，不可直接投产；仅供设计评审/草稿编辑。
-- 上述注释是使用禁令，不是引擎级执行锁。
WITH source_rows AS (
    SELECT
        <explicit_columns>
    FROM <source_table>
    WHERE <partition_column> >= '${start_date}'
      AND <partition_column> < '${end_date}'
), deduplicated AS (
    SELECT
        <explicit_columns>
    FROM source_rows
    WHERE <row_number_column> = 1
)
INSERT INTO <target_table> (<target_columns>)
SELECT
    <target_columns>
FROM deduplicated;
