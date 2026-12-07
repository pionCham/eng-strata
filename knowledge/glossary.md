# 项目领域术语表（Glossary）

> **维护约定**：本文档始终保持最新，按业务域分节追加。只收录**容易引发人机认知歧义的专有名词**，不收录通用技术名词，不抄写具体类名或全表字段（以 CodeGraph 和源码为准）。

## 1. 工程协作与知识库通用概念

- **任务分级（L1 / L2 / L3）**：`L1` 为单文件 BugFix、排障定位或文案微调（直接修改并真实验证）；`L2` 为 1–3 模块常规功能迭代（走精简版 `strata-grill-spec` ≤ 60 行 → `strata-implement` → `strata-retro`）；`L3` 为跨多模块、复杂库表变更或外部系统联动需求（完整执行 `strata-grill-spec` → `strata-implement` → `strata-retro` 闭环）。
- **开发范围（`scope`）**：支持 `backend` / `frontend` / `fullstack` 三档，通过 `sync_ide.py --scope` 配置为本机默认值，并与 Spec `submodules` 取交集形成 `strata-implement` 的写入白名单，防止多人/前后端并行协作越界改码。
- **Baseline（模块现状基线）**：`knowledge/baseline/` 下按业务域维护的唯一静态事实源，描述当前职责边界、核心能力全貌、关键不变量与外部依赖，供新人 3 分钟上手和 AI 检索背景。
- **ADR（Architecture Decision Record）**：`knowledge/adr/` 下按 `YYYY-MM-DD-<topic>.md` 命名的架构/业务判例档案，记录“背景 + 备选方案权衡 + 关键约束”；被新决策推翻时标 `status: superseded` 与 `superseded_by`。
- **Spec（需求施工蓝图）**：`knowledge/specs/` 下单次 L2/L3 需求的动态变更单；未定稿放 `drafts/`（`status: draft`，不入库），确认定稿直接以 `status: approved` 移入 `specs/`，上线后不再二次归档。

## 2. 订单履约域（`order-fulfillment` · 演示示例，落地时可替换为你的真实业务域）

- **库存预占单（Inventory Reservation）**：下单时按 `order_no` 幂等锁定的临时库存凭证，与真实扣减解耦；超时未支付或用户关单时按预占单号异步释放。
- **状态机单向终态（Terminal State）**：`CLOSED`（已关闭）与 `COMPLETED`（已完成）为不可逆终态，任何异步回调或补偿任务都不得将终态订单回退至 `CREATED` / `PAID`。
- **本地事务消息表（Outbox）**：与订单主表同库同事务落盘的领域事件表，由异步投递器扫描发往消息队列，用于保证“状态变更成功”与“通知库存/支付下游”最终一致。

## 3. 其他业务域（按需拓展）

> 当新业务域（如 `user`、`billing`、`notification`、`frontend` 等）在需求中出现易歧义专有名词时，直接在此新增分节追加。
