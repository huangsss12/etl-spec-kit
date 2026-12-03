# 逻辑数据契约
contract.json 使用对象：schema_version 为 1；mode 为 batch/stream/cdc；sources 为非空数组；target 为对象。每个数据集有 name、grain 字符串数组和 fields 数组，字段至少有 name/type，建议声明 nullable、source、规则 ID、单位和枚举。

类型是项目选定的逻辑类型，平台实际类型映射在 plan.md；同名字段不得重复，grain 引用已声明字段。不要求关系型主键或 SQL。

方案可以有 SQL DDL、文件 schema、Python、Spark、dbt 模型和测试等任意必要交付物；不限制文件数量或禁止类型转换。验证可运行性需目标环境证据。