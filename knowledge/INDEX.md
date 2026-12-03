# 知识库总路由地图（Knowledge Index）

> **三层渐进检索机制**：
> 1. **先查本表（路由层）**：按业务域或涉及模块定位对应的 `Baseline`（现状全貌）、生效 `ADR`（决策与边界）与配套领域 `Skill`（操作手册）；
> 2. **再查 Frontmatter（精确过滤）**：所有 `baseline` / `adr` / `specs` 顶部均带标准 YAML Frontmatter（`domain`、`submodules`、`status`、`tags`），支持按模块与生效状态快速过滤；
> 3. **最后核对源码（真相层）**：类路径、方法签名与表字段一律优先通过 CodeGraph（未安装时用 `rg` / `grep`）或源码实时核实，不以文档替代源码。

- 全局术语字典：[glossary.md](glossary.md)（首次接触项目或遇到专有名词歧义时先查）

---

## 一、全项目业务域路由表（可插拔拓展）

> **接入新业务域只需 3 步**：① 复制 `templates/baseline.md` 新增 `knowledge/baseline/<domain>.md`；② 在下表登记一行；③ 运行 `python3 scripts/validate_knowledge.py` 校验通过。**有知识库不一定需要建领域 Skill**，只有存在高频易错标准化操作步骤时才按门槛孵化。

| 业务域（`domain`） | 覆盖模块（`submodules`） | 现状基线（唯一事实源） | 生效 ADR（决策判例） | 配套操作 Skill（按需存在） | 状态 |
| --- | --- | --- | --- | --- | --- |
| `order-fulfillment`（示例域） | `backend/order-service`、`backend/inventory-service` | [order-fulfillment.md](baseline/order-fulfillment.md) | [关单幂等与本地消息表隔离](adr/2026-01-15-order-cancel-idempotency.md) | [order-fulfillment-lifecycle](../skills/domains/order-fulfillment-lifecycle/SKILL.md) | 示例就绪（可替换） |
| `user` / `billing` / `notification` 等 | `backend/<service>` | *按需接入（首笔 L2/L3 需求时热启动）* | *按需沉淀* | *暂无（仅需知识库即可）* | 预留拓展插槽 |
| `frontend` | `frontend` | *按需补齐（前端架构与状态基线）* | *按需沉淀* | *按项目插拔至 `skills/frontend/`* | 预留拓展插槽 |

---

## 二、生效 ADR 速查（仅列 `status: active`）

| 日期 | 业务域 | 决策文件 | 一句话核心约束 |
| --- | --- | --- | --- |
| 2026-01-15 | `order-fulfillment` | [2026-01-15-order-cancel-idempotency.md](adr/2026-01-15-order-cancel-idempotency.md) | 条件 CAS 原子关单 + 本地消息表异步释放库存，严禁在本地事务内同步调远端 RPC |

---

## 三、近期定稿 Spec 快照（无需手工登记，按需查阅）

> 自精简两态流转起，定稿 Spec 直接以 `status: approved` 落入 `knowledge/specs/YYYY-MM-DD-<topic>.md`，日常按文件名或 `grep` 检索即可，此处仅列示范样例：

- [2026-01-20-order-timeout-auto-cancel.md](specs/2026-01-20-order-timeout-auto-cancel.md)（`order-fulfillment` · L3 · `scope: backend` · 示例蓝图）

---

## 四、给 AI 与开发的快速检索命令

```bash
# 按模块检索相关基线与生效 ADR
grep -rn "backend/order-service" knowledge/baseline/ knowledge/adr/

# 仅列出全部生效中的 ADR（自动过滤已废弃/已被替代的旧决议）
grep -rl "^status: active" knowledge/adr/

# 按标签检索术语与历史 Spec
grep -rn "idempotency" knowledge/
```
