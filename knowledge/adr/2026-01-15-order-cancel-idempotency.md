---
type: adr
domain: order-fulfillment
submodules:
  - backend/order-service
  - backend/inventory-service
status: active
date: 2026-01-15
superseded_by: ""
related_spec: "../specs/2026-01-20-order-timeout-auto-cancel.md"
tags:
  - 订单关单
  - 幂等性
  - Outbox
  - 事务边界
---

# 订单取消幂等与本地消息表隔离策略（示例 ADR）

## 背景

订单取消存在多个并发入口（用户主动取消、30 分钟超时自动关单、风控拦截），且取消后必须释放 `inventory-service` 中的预占库存。早期实现尝试在 `@Transactional` 关单事务内直接同步调用库存释放 RPC，导致下游抖动时拖垮订单数据库连接池，且并发关单时出现重复释放库存与状态覆盖问题。

## 决策结论

采用 **“数据库条件 CAS 原子跃迁 + 本地消息表（Outbox）同事务落盘 + 异步幂等释放库存”**：

1. 所有关单入口统一收口至 `OrderCancelService.cancel(orderNo, reason)`，执行 `UPDATE t_order SET status = 'CLOSED' WHERE order_no = ? AND status = 'CREATED'`。
2. 仅当影响行数 `affected == 1` 时，在同一本地事务中插入 `t_outbox_event(event_type='ORDER_CLOSED', biz_key=orderNo)`；若 `affected == 0`，查询当前状态——已为 `CLOSED` 则幂等返回成功，若已 `PAID` 则拒绝关单并提示走售后退款。
3. 后台投递任务异步将 Outbox 事件发往 MQ，`inventory-service` 消费端按 `order_no` 幂等释放预占库存。

## 关键约束

- **必须**：所有改变订单终态的写操作都通过带前置状态条件的原子 `UPDATE`（或乐观锁版本号）实现，禁止“先 `SELECT` 再无条件 `UPDATE`”。
- **禁止**：在订单本地 `@Transactional` 事务内同步调用库存、支付网关或通知服务的远端 RPC。
- **必须**：库存释放消费端具备幂等性，重复收到同一 `order_no` 的 `ORDER_CLOSED` 事件不得重复回加库存。

## 放弃的备选方案

- **Seata / 2PC 分布式事务**：引入强协调器与全局锁，在高并发关单与超时批处理场景下吞吐量下降显著、故障恢复复杂度高。
- **在订单事务内同步调用库存 RPC**：下游超时会长期占用 DB 连接，且 RPC 成功但本地事务回滚时无法自动撤销远端副作用。

## 影响与替代说明

- **对既有模块的影响**：库存释放由强实时变为秒级最终一致，前端下单页需按实际可售库存提示，消费端须校验预占单状态。
- **配套操作手册**：[order-fulfillment-lifecycle](../../skills/domains/order-fulfillment-lifecycle/SKILL.md) 已将上述边界沉淀为审查清单。
