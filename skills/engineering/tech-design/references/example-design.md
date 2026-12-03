# 技术设计示例：订单导出功能

> Issue: #123 | 功能: 订单导出优化 | 日期: 2024-01-20

## 1. 概述

**背景**：当前导出仅支持 50 条，需支持 10000 条 + 自定义字段 + 异步导出

**目标**：小数据量(<1000)即时导出，大数据量异步导出 + 邮件通知

## 2. 架构设计

```mermaid
flowchart TB
    subgraph 客户端
        Web[Web]
    end
    subgraph 应用层
        OEC[OrderExportController]
        OES[OrderExportService]
        OEBO[OrderExportTaskBO]
    end
    subgraph 数据层
        OED[OrderExportTaskDao]
        DB[(MySQL)]
    end
    subgraph 异步
        MQ[RabbitMQ]
        Worker[导出Worker]
        OSS[阿里云OSS]
        Email[邮件]
    end

    Web --> OEC --> OES
    OES --> OEBO
    OES --> OED --> DB
    OES --> MQ --> Worker
    Worker --> DB
    Worker --> OSS
    Worker --> Email
```

## 3. 数据库设计

```sql
CREATE TABLE t_order_export_task (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    task_no VARCHAR(64) NOT NULL COMMENT '任务编号',
    user_uuid VARCHAR(64) NOT NULL COMMENT '用户UUID',
    export_type TINYINT NOT NULL DEFAULT 1 COMMENT '导出类型: 1-当前页 2-全部 3-自定义',
    export_config JSON NOT NULL COMMENT '导出配置',
    total_count INT NOT NULL DEFAULT 0 COMMENT '导出数量',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '状态: 0-待处理 1-处理中 2-完成 3-失败',
    file_url VARCHAR(512) COMMENT '文件URL',
    file_size BIGINT COMMENT '文件大小',
    error_msg VARCHAR(512) COMMENT '错误信息',
    started_at DATETIME COMMENT '开始时间',
    completed_at DATETIME COMMENT '完成时间',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY uk_task_no (task_no),
    KEY idx_user_uuid (user_uuid),
    KEY idx_status (status),
    KEY idx_user_status (user_uuid, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单导出任务表';
```

## 4. 接口设计

| 接口 | 方法 | 功能 |
|------|------|------|
| `/api/v1/orders/export` | POST | 创建导出任务 |
| `/api/v1/orders/export-tasks` | GET | 查询任务列表 |
| `/api/v1/orders/export/{taskId}` | GET | 查询任务详情 |
| `/api/v1/orders/export/{taskId}/download` | GET | 下载文件 |

## 5. 核心流程

### 同步导出（<1000条）

```mermaid
sequenceDiagram
    U->>C: POST /orders/export
    C->>S: createExportTask()
    S->>D: 统计数量
    D-->>S: <1000 → 同步
    S->>D: 分页查询
    S->>Excel: 生成文件
    S-->>C: 返回文件流
    C-->>U: 下载文件
```

### 异步导出（≥1000条）

```mermaid
sequenceDiagram
    U->>C: POST /orders/export
    C->>S: createExportTask()
    S->>D: 统计数量
    D-->>S: ≥1000 → 异步
    S->>D: 创建任务(status=0)
    S->>MQ: 发送消息
    S-->>U: 返回任务ID

    MQ->>W: 消费消息
    W->>DB: 更新status=1
    loop 每批500条
        W->>DB: 查询数据
        W->>W: 写入Excel
    end
    W->>OSS: 上传文件
    W->>DB: 更新status=2
    W->>Email: 发送通知
```

### 状态流转

```mermaid
stateDiagram-v2
    [*] --> 待处理 : 创建
    待处理 --> 处理中 : 开始
    处理中 --> 已完成 : 成功
    处理中 --> 失败 : 异常
    失败 --> 待处理 : 重试(≤3次)
    已完成 --> [*]
```

## 6. 风险评估

| 风险 | 等级 | 应对 |
|------|------|------|
| 大数据量内存溢出 | 高 | 分页查询+EasyExcel流式写入+限制10000条 |
| 并发导出DB压力 | 中 | 用户级限流3任务+MQ控制消费速度 |
| 敏感数据泄露 | 高 | 链接过期+签名+字段脱敏+审计日志 |

## 7. 实施计划

| 阶段 | 任务 | 工期 |
|------|------|------|
| 1 | 数据库设计&建表 | 0.5天 |
| 2 | 核心接口开发 | 3天 |
| 3 | 异步任务消费者 | 2天 |
| 4 | 前端页面 | 4天 |
| 5 | 联调+测试 | 3天 |
