# 数据库设计规范

## 命名规范

| 项目 | 规范 | 示例 |
|------|------|------|
| 表名 | `t_` + 模块名 + `_` + 实体名（单数） | `t_order_export_task` |
| 字段名 | 小写下划线 | `create_time` |
| 主键 | `id` | `id` |
| 外键 | `{referenced_table}_id` | `user_id` |
| 索引 | `idx_` / `uk_` 前缀 | `uk_order_no`, `idx_user_id` |
| 是否字段 | `is_{attribute}` | `is_deleted` |

## 字段类型规范

| 类型 | 场景 | 示例 |
|------|------|------|
| `BIGINT` | 主键、大计数 | `id`, `total_count` |
| `INT` | 普通整数、状态码 | `status`, `type` |
| `TINYINT` | 布尔、小范围状态 | `is_deleted`, `priority` |
| `VARCHAR(n)` | 变长字符串 | `order_no(64)`, `name(128)` |
| `DECIMAL(16,4)` | 金额（**禁止 FLOAT/DOUBLE**） | `amount`, `price` |
| `DATETIME` | 日期时间 | `create_time` |
| `JSON` | 扩展数据 | `config`, `extra_data` |

## 标准表结构

```sql
CREATE TABLE t_example (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    business_no VARCHAR(64) NOT NULL COMMENT '业务编号',
    name VARCHAR(128) NOT NULL COMMENT '名称',
    status TINYINT DEFAULT 0 COMMENT '状态: 0-待处理 1-处理中 2-完成',
    extra_data JSON COMMENT '扩展数据',
    tenant_id BIGINT COMMENT '租户ID',
    user_uuid VARCHAR(64) COMMENT '用户UUID',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    create_by VARCHAR(64) COMMENT '创建人',
    update_by VARCHAR(64) COMMENT '更新人',
    is_deleted TINYINT DEFAULT 0 COMMENT '是否删除: 0-否 1-是',
    delete_time DATETIME COMMENT '删除时间',
    UNIQUE KEY uk_business_no (business_no),
    KEY idx_user_uuid (user_uuid),
    KEY idx_status (status),
    KEY idx_create_time (create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='示例表';
```

## 必须字段

| 字段 | 类型 | 必须 | 说明 |
|------|------|------|------|
| `id` | BIGINT | 是 | 主键 |
| `create_time` | DATETIME | 是 | 创建时间 |
| `update_time` | DATETIME | 是 | 更新时间 |
| `is_deleted` | TINYINT | 建议 | 软删除标记 |

## 索引设计原则

1. 每表必有主键 `BIGINT AUTO_INCREMENT`
2. 业务唯一字段加唯一索引 `uk_`
3. WHERE / ORDER BY / JOIN 字段加索引
4. 复合索引遵循最左前缀原则
5. 单表索引不超过 5 个

```sql
-- 复合索引最左前缀
KEY idx_user_uuid_status (user_uuid, status)
-- 有效: WHERE user_uuid = ?
-- 有效: WHERE user_uuid = ? AND status = ?
-- 无效: WHERE status = ?  -- 缺少最左列
```

## 状态字段

```sql
-- 推荐：数值型状态
status TINYINT DEFAULT 0 COMMENT '状态: 0-待处理 1-处理中 2-完成 3-失败';
```

## ER 图关系符号

| 符号 | 关系 | 示例 |
|------|------|------|
| `\|\|--o{` | 一对多 | 用户 → 订单 |
| `\|\|--\|\|` | 一对一 | 用户 → 用户详情 |
| `}o--o{` | 多对多 | 用户 → 角色（中间表） |

## 最佳实践

- **软删除**：使用 `is_deleted` 字段，查询时过滤
- **大字段**：TEXT/BLOB 单独存储或使用 OSS
- **JSON 字段**：适合配置和扩展数据，避免在 JSON 字段上建索引
- **金额**：必须使用 `DECIMAL`，禁止 FLOAT/DOUBLE
