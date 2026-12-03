---
name: order-fulfillment-lifecycle
description: 开发或审查订单履约域（order-fulfillment）中的状态流转、取消幂等与库存异步释放代码（示例领域 Skill）。适用于新增状态跃迁、扩展关单入口与架构边界审查；不适用于无关业务域改动。
metadata:
  version: "1.0.0"
  skill_type: "procedural"
  tags: ["领域", "示例", "订单履约", "幂等", "Outbox"]
---

# 订单履约域开发与审查手册（示例领域 Skill）

> 本 Skill 为演示领域 Skill 写法（**只写操作步骤与审查边界，与 Baseline 零重复**）；落地到你自己的项目时可参考替换。

动工前先阅读唯一事实源与生效决策，再以实时源码为准：
- **现状基线**：[order-fulfillment.md](../../../knowledge/baseline/order-fulfillment.md)
- **生效 ADR**：[关单幂等与本地消息表隔离](../../../knowledge/adr/2026-01-15-order-cancel-idempotency.md)

## 触发条件

- 在 `order-service` 中新增订单状态流转、新增关单入口或修改支付回调处理
- 修改 `ORDER_CLOSED` Outbox 事件结构或 `inventory-service` 预占库存释放消费端
- 审查订单履约相关 PR 的事务边界、并发幂等与乱序回调处理
- **不适用**：与订单状态机及库存预占释放无关的只读报表查询

## 核心原则

1. **条件 CAS 独占跃迁**：所有状态变更必须使用带前置状态条件的原子 `UPDATE`，严禁“先查再无条件改”。
2. **事务内禁调远端 RPC**：订单数据库 `@Transactional` 内只操作本库订单表与 Outbox 表，严禁同步调用库存或支付网关接口。
3. **消费端配对核查**：凡调整 Outbox 事件载荷或状态枚举，必须同步核查 `inventory-service` 等配对消费端源码并补齐边界单测。

## 输入输出

| 项 | 说明 |
| --- | --- |
| **输入** | 需求 Spec、受影响订单状态流转入口与调用链 |
| **输出** | 符合幂等与 Outbox 边界的最小代码改动，或仅审查模式下的边界问题清单 |

## 工作流程

### 步骤 1：读取基线与审查清单

1. 先读 [order-fulfillment.md](../../../knowledge/baseline/order-fulfillment.md) 与关联 ADR，再用 CodeGraph / 源码核实当前类与表结构。
2. 审查或重构前加载 [references/review-checklist.md](references/review-checklist.md)。

### 步骤 2：声明边界归属与最小实施

1. 改码前明确说明状态跃迁前置条件、是否涉及 Outbox 事件以及受影响的消费端。
2. 复用统一关单入口 `OrderCancelService.cancel`，不得旁路直接写库改订单状态。

### 步骤 3：自检与真实验证

1. 对照 `references/review-checklist.md` 逐项检查事务边界、幂等键与终态不可逆约束。
2. 遵循 `verification-before-completion` 执行定向编译与并发/乱序单测（Java 项目严禁 `Tests are skipped.`）。

## 参考资料

- `references/review-checklist.md` - 订单履约域高频边界违规与审查检查清单
