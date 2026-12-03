---
type: spec
level: L3
scope: backend
domain: order-fulfillment
submodules:
  - backend/order-service
  - backend/inventory-service
status: approved
date: 2026-01-20
issue: "#101"
branch: "feat/order-timeout-cancel"
related_adr:
  - "../adr/2026-01-15-order-cancel-idempotency.md"
supersedes: ""
tags:
  - 超时关单
  - 幂等
  - Outbox
  - 示例蓝图
---

# 订单超时未支付自动关闭（示例 Spec）

> 本文件为示例 L3 需求蓝图，展示定稿后直接以 `status: approved` 落盘 `knowledge/specs/` 的标准形态。

## 1. 目标与边界

- **要解决的问题**：当前未支付订单长期占用库存预占额度，缺少统一的超时自动关闭机制，且需避免与用户临近超时瞬间的支付回调冲突。
- **交付范围（做什么）**：
  - 在 `backend/order-service` 新增超时扫描调度任务，分批扫描创建超过 30 分钟且仍处于 `CREATED` 状态的订单，统一委托 `OrderCancelService.cancel` 关闭；
  - 遵循既有 ADR，同事务写 `ORDER_CLOSED` Outbox 事件并在 `backend/inventory-service` 幂等释放预占库存；
  - 支付回调遇到已超时 `CLOSED` 订单时记录告警并触发自动退款补偿事件，绝不复活订单。
- **明确排除（不做什么 / Non-Goals）**：
  - 不包含前端页面文案与倒计时 UI 改造（`scope: backend`）；
  - 不修改正常支付成功后的发货履约主链路；
  - 不引入分布式事务框架（延续既有 Outbox 最终一致方案）。

## 2. 方案选型与权衡

- **选定方案**：基于联合索引 `idx_status_expire_time (status, expire_time)` 按游标分页批量扫描超时订单，逐笔调用 `OrderCancelService.cancel(orderNo, "TIMEOUT")`；单笔失败仅记错误日志不阻断同批次其余订单。
- **放弃的备选方案及原因**：
  - **单条延迟 MQ 消息全量依赖**：海量待支付订单在促销高峰期易造成延迟队列积压且难以按条件暂停重放；采用 DB 定时扫描兜底更可控。

## 3. 核心数据不变量与业务约束

1. 订单一旦进入 `CLOSED` 终态，支付回调到达时严禁改回 `PAID`，必须走退款补偿分支。
2. 每次扫描批大小上限受配置控制（默认 200 条），禁止全表无 `LIMIT` 扫描。
3. 严禁在关单事务内直接同步调用库存释放 RPC（遵守既有 ADR）。

## 4. 影响面、契约与异常处理

| 业务模块 | 改造点 | 改造后影响 / 存量兼容策略 |
| --- | --- | --- |
| `backend/order-service` | 新增超时扫描作业 + 支付回调遇 `CLOSED` 转退款补偿 | 存量 `expire_time` 为空的历史脏数据按 `create_time + 30m` 兜底判断 |
| `backend/inventory-service` | 复核 `ORDER_CLOSED` 消费者对重复投递与已释放预占单的幂等处理 | 幂等忽略重复事件，不影响正常下单预占 |

- **库表变更**：`t_order` 新增非唯一联合索引 `idx_status_expire_time (status, expire_time)`（在线 DDL，无字段破坏）。
- **接口与契约**：无新增对外 HTTP 接口；MQ 事件 `ORDER_CLOSED` 新增 `cancelReason` 可选字段（向后兼容旧消费者）。
- **事务与并发边界**：批量任务按单笔独立短事务执行，配合条件 CAS 防并发与用户主动关单冲突。

## 5. 上线顺序、回滚与验收清单

- **上线顺序 / 回滚边界**：先建索引 → 部署 `inventory-service` 幂等消费 → 部署 `order-service` 并默认关闭超时扫描开关 → 灰度开启；回滚直接关闭配置开关即可，已关闭订单不回滚。
- **可验证的验收清单**：
  - [ ] 正常主路径：超过 30 分钟的 `CREATED` 订单被自动置为 `CLOSED`，Outbox 事件投递后预占库存成功释放；
  - [ ] 并发边界：超时关单与用户手动取消并发执行时，仅写入一条 Outbox 事件且库存不重复释放；
  - [ ] 乱序回调：订单 `CLOSED` 后收到延迟支付回调，订单维持 `CLOSED` 并生成退款补偿记录；
  - [ ] 非关联回归：未超时订单与已 `PAID` 订单不受扫描任务影响。
