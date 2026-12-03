# 订单履约域架构与边界审查清单（示例）

审查订单状态变更、关单入口、支付回调或库存释放改动时逐项核对：

## 应报告的高危问题

- [ ] **非原子状态更新**：先 `SELECT` 再无条件 `UPDATE status`，存在并发关单/支付竞态覆盖；
- [ ] **事务内同步远端 RPC**：在 `@Transactional` 方法中直接调用库存、支付或通知 RPC；
- [ ] **终态复活**：支付回调或补偿任务将 `CLOSED` / `COMPLETED` 订单改回活跃态，而非走退款补偿；
- [ ] **遗漏 Outbox 事件**：更新订单为 `CLOSED` 却未同事务写入 `ORDER_CLOSED` Outbox 记录，导致库存永久泄漏；
- [ ] **消费端非幂等**：库存释放消费端未按 `order_no` / `reservation_no` 做幂等去重，重复投递时多次回加库存；
- [ ] **只 Mock 生产侧不测消费侧**：修改了 Outbox 事件字段却未为配对消费端补齐反序列化与边界单测。

## 定向搜索建议

```bash
grep -rnE "setStatus\(|status\s*=" backend/order-service/src/
grep -rnE "ORDER_CLOSED|Outbox" backend/order-service/src/ backend/inventory-service/src/
```
