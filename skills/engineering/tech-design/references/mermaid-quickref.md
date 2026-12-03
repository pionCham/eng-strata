# Mermaid 语法速查

## 流程图（Flowchart）

```mermaid
flowchart TD
    Start([开始]) --> Input[输入参数]
    Input --> Validate{参数校验}
    Validate -->|有效| Process[处理业务]
    Validate -->|无效| Error[返回错误]
    Process --> End([结束])
    Error --> End
```

**节点形状**：`[矩形]` `(圆角)` `{菱形}` `((圆形))`

**子图**：
```mermaid
flowchart TB
    subgraph 应用层
        Controller --> Service
        Service --> BO
    end
    subgraph 数据层
        Dao --> DB[(MySQL)]
    end
    Service --> Dao
```

## 时序图（Sequence Diagram）

```mermaid
sequenceDiagram
    participant U as 用户
    participant C as Controller
    participant S as Service
    participant D as Dao
    participant DB as 数据库

    U->>C: 1. 提交请求
    C->>S: 2. 调用Service
    S->>D: 3. 数据持久化
    D->>DB: 4. 执行SQL
    DB-->>D: 5. 返回结果
    D-->>S: 6. 返回Entity
    S-->>C: 7. 返回BO
    C-->>U: 8. 返回响应

    alt 条件A
        S->>D: 分支A操作
    else 条件B
        S->>D: 分支B操作
    end

    loop 循环处理
        S->>DB: 批量操作
    end
```

**关键语法**：
- `->>` 实线箭头（同步），`-->>` 虚线箭头（返回/异步）
- `alt/else/end` 条件分支
- `loop/end` 循环
- `Note over A,B: 说明` 注释

## ER 图（Entity Relationship）

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    USER {
        bigint id PK
        varchar username
        varchar email
    }
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER {
        bigint id PK
        varchar order_no UK
        bigint user_id FK
        decimal amount
        tinyint status
    }
    ORDER_ITEM {
        bigint id PK
        bigint order_id FK
        int quantity
        decimal price
    }
```

**关系符号**：`||--o{` 一对多，`||--||` 一对一，`}o--o{` 多对多

## 状态图（State Diagram）

```mermaid
stateDiagram-v2
    [*] --> 待支付 : 创建订单
    待支付 --> 已支付 : 支付成功
    待支付 --> 已取消 : 取消
    已支付 --> 已发货 : 发货
    已发货 --> 已完成 : 确认收货
    已完成 --> [*]
    已取消 --> [*]
```

## 类图（Class Diagram）

```mermaid
classDiagram
    class OrderController {
        +IOrderService orderService
        +Result getOrder(Long id)
    }
    class IOrderService {
        <<interface>>
        +OrderBO getOrder(Long id)
    }
    class OrderBO {
        +String orderNo
        +BigDecimal amount
        +canCancel()
    }
    OrderController --> IOrderService
    IOrderService <|.. OrderServiceImpl
```

## 甘特图

```mermaid
gantt
    title 开发计划
    dateFormat YYYY-MM-DD
    section 设计
    技术设计 :a1, 2024-01-15, 2d
    section 开发
    后端开发 :b1, after a1, 5d
    前端开发 :b2, after a1, 4d
    section 测试
    功能测试 :c1, after b1, 3d
```
