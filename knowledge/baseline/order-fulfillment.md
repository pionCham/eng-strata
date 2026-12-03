---
type: baseline
domain: order-fulfillment
submodules:
  - backend/order-service
  - backend/inventory-service
status: active
updated: 2026-01-20
related_skills:
  - skills/domains/order-fulfillment-lifecycle/SKILL.md
tags:
  - 订单履约
  - 状态机
  - 幂等
  - 示例域
---

# 订单履约域（Order Fulfillment）现状基线（示例）

> 本文件为示例业务域的**唯一静态事实源**（落地到你自己的项目时可直接替换或删除）。准确类路径、方法签名与表字段请通过 CodeGraph 或源码实时核对；具体扩展步骤与审查清单见配套领域 Skill [order-fulfillment-lifecycle](../../skills/domains/order-fulfillment-lifecycle/SKILL.md)。

## 1. 模块定位与职责边界

- **负责**：主订单创建、状态机流转（`CREATED` → `PAID` → `FULFILLING` → `COMPLETED` / `CLOSED`）、用户主动与超时自动关单编排，以及通过本地消息表向库存、支付域发布状态变更事件。
- **不负责**：直接操作库存明细表或商品 SKU 价格存储；不在订单本地数据库事务中同步调用外部支付网关或库存扣减 RPC。

## 2. 当前核心能力全貌

| 能力 / 场景 | 归属入口定位 | 当前关键约束与特性 |
| --- | --- | --- |
| 下单与预占 | `OrderCreateService` | 按客户端幂等键去重；先申请库存预占单，再落主订单与明细 |
| 支付成功回调 | `OrderPaymentCallbackHandler` | 仅允许 `CREATED` 态原子转入 `PAID`；若订单已超时 `CLOSED`，转入人工/自动退款补偿，严禁复活订单 |
| 用户取消与超时关单 | `OrderCancelService` | 统一经单点 CAS 条件更新 `WHERE status = 'CREATED'`，同事务写 Outbox 事件异步释放预占库存 |

## 3. 核心数据不变量与状态约束

1. **终态不可逆**：`CLOSED` 与 `COMPLETED` 订单禁止被任何重试消息或接口回退为活跃状态。
2. **一单仅关一次**：用户手动取消、超时自动关单与风控关单并发触发时，仅允许一条请求完成状态跃迁与事件写入，其余并发请求幂等返回当前状态。
3. **无孤儿库存预占**：凡进入 `CLOSED` 态的订单，必须同事务生成一条 `ORDER_CLOSED` Outbox 记录，保证预占库存最终释放。

## 4. 跨模块与外部系统依赖

| 关联方 | 交互方式 | 关键边界与防坑 |
| --- | --- | --- |
| `backend/inventory-service` | 下单：同步预占 RPC；关单：Outbox → MQ 异步释放 | 库存释放消费端必须按 `reservation_no` 幂等，容忍 MQ 至少一次投递 |
| 外部支付网关 | 异步回调 + 定时对账 | 回调可能在关单后乱序到达，必须检查订单当前状态并走退款补偿 |

## 5. 生效 ADR 与配套操作 Skill

- **生效 ADR**：
  - [2026-01-15 订单取消幂等与本地消息表隔离策略](../adr/2026-01-15-order-cancel-idempotency.md) — 条件 CAS 关单 + Outbox 异步释放库存，事务内禁调远端 RPC
- **配套领域 Skill**：[order-fulfillment-lifecycle](../../skills/domains/order-fulfillment-lifecycle/SKILL.md)（示例：用于新增订单状态流转、扩展关单/回调逻辑及代码审查）
