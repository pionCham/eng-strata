---
name: strata-grill-spec
description: 设计 L2/L3 需求方案并输出可执行的 Spec 蓝图。在动手开发前结合 CodeGraph、知识库与领域 Skill 精准澄清需求边界与库表/接口契约，并同步提议术语表与 ADR 增量更新。仅适用于 L2 常规功能迭代与 L3 复杂跨模块/库表改造；不适用于 L1 局部 Bug 修复、排障定位、纯代码问答与单文件微改动。
metadata:
  version: "1.4.0"
  skill_type: "procedural"
  tags: ["开发流程", "需求拷问", "Spec", "ADR", "知识库"]
---

# 需求前置拷问与 Spec 生成

在修改业务代码前，将模糊需求打磨为无歧义的单份施工蓝图，并沉淀代码无法推导的业务术语与架构决策。

## 触发条件

- 启动 **L2 常规需求**（单模块或 1–3 个关联模块的功能迭代、局部接口调整，走**精简模式**）
- 启动 **L3 复杂需求**（跨多微服务/模块、复杂库表变更、数据迁移、外部系统联动，走**完整模式**）
- 需求方案存在边界模糊、隐性业务约束未对齐或需要团队评审确认
- **不适用**：L1 局部 Bug 修复、排障定位、纯代码问答与单文件微改动（无边界变化时直接定位修改并真实验证，不走本流程）

## 核心原则

1. **先查库再提问**：提问前必须先查 `knowledge/INDEX.md`、对应 `baseline/` / `adr/`、领域 Skill 与 CodeGraph（或源码）实时真相，绝不问代码和文档里已有答案的问题。
2. **先定边界再写代码**：严格遵守 `design-before-implement`，Spec Frontmatter 未由用户确认为 `status: approved` 前，禁止修改业务代码。
3. **单份蓝图、按级裁剪**：吸收 `issue-analysis` / `iteration-analysis` / `tech-design` 的分析维度统一收敛进**单份 Spec**（不分散落多套重复设计文档）；L2 裁剪至约 60 行以内，避免小需求过度写文档。
4. **草稿本地打磨、定稿直接入库**：未定稿 `status: draft` 一律放 `knowledge/specs/drafts/`（已被 `.gitignore` 忽略）；用户确认定稿后标为 `status: approved` 并直接落入 `knowledge/specs/YYYY-MM-DD-<topic>.md`（无需上线后再改状态或二次归档，方便多人分模块与前后端直接拉取复用）。

## 输入输出

| 项 | 说明 |
| --- | --- |
| **输入** | 需求描述、PRD 或 Issue 编号；目标模块与分支信息（可选） |
| **输出** | 1. 单份需求 Spec：草稿 `knowledge/specs/drafts/YYYY-MM-DD-<kebab-topic>.md`，确认定稿后直接落盘 `knowledge/specs/YYYY-MM-DD-<kebab-topic>.md`<br>2. 设计定稿知识提案（可选）：`glossary.md` / `adr/` 的 1–3 条最小 Diff 建议 |

## 工作流程

### 步骤 1：分级与开发范围判定（L1/L2/L3 + `scope`）

1. 若判定为 **L1 轻改动**，直接提示跳过本流程进入定位修改。
2. 明确告知本次采用 **L2 精简模式**（1–2 轮快速收敛、裁剪版 Spec ≤ 60 行）还是 **L3 完整模式**（完整 5 大章节）。
3. **对齐修改范围 `scope`**：默认继承根 `AGENTS.md`（或 `CLAUDE.md`）中由 `sync_ide.py --scope` 配置的本机默认范围（`backend` / `frontend` / `fullstack`）；若用户在本次对话明确声明改单端或全栈，以单次指令覆盖为准。
   - `scope: backend` 时：聚焦后端业务与对外 API 契约（可只读核对前端调用，但不做前端 UI 交互稿拷问、不加载前端规范 Skill），`Non-Goals` 自动写明“不包含前端改造”；
   - `scope: frontend` 时：聚焦前端页面交互、路由权限与已有后端接口对接，`Non-Goals` 写明“不包含后端改造”；
   - `scope: fullstack` 时：前后端联动设计并对齐契约。
4. 开工阶段无需提前为知识库仓库建分支。

### 步骤 2：前置调研（读路由地图 + 查 CodeGraph + 跨边界核查）

1. 先读 `knowledge/INDEX.md` 定位业务域，按需加载 `baseline/`、生效 `adr/`、`glossary.md` 与配套领域/前端 Skill，绝不全仓盲读。
2. 优先用 CodeGraph（缺失时用 `rg` / `grep`）核实真实源码入口、调用链与数据模型。
3. **跨边界与配对读写闭环核查**：凡改动改变传给外部引擎、脚本（如 `*.sh` / `*.py`）、文件、MQ 或缓存的输入形态（如单句变多句、新增前缀/参数/分隔符），必须越过静态图谱盲区实读对应脚本/模板及**配对消费与结果解析入口**（如写入对应读取、执行对应解析），严禁凭经验假设下游输出格式不变。
4. 按需内化专项技能的分析检查项（结论统一合入本次单份 Spec，不另出独立文件）：
   - 来自 Issue / 需求单 → 按 `issue-analysis` 提取背景与 AC；
   - 存量改造 → 按 `iteration-analysis` 核对四维兼容性与回滚；
   - 涉及库表/复杂接口/时序 → 按 `tech-design` 与 `design-before-implement` 逐项准备库表与接口契约。

### 步骤 3：聚焦拷问（质量优先、控制问题疲劳）

1. 只针对代码与知识库中**无法推导的业务权衡、异常边界、存量兼容与 Non-Goals** 提问，每轮聚焦 **2–4 个核心问题**并给出推荐选项与代价说明。
2. **质量优先、不做强制收口**：**L2 常规需求目标 1–2 轮收敛（建议累计 ≤ 10 个核心问题）**，L3 不设硬性轮数上限；若仍有影响正确性、数据一致性或接口契约的关键细节未确定，继续追问直至全部对齐（涉及 DDL 库表变更时按 `design-before-implement` 逐项对齐新建必要性、字段用途、索引与回滚）。仅当用户主动指示“剩余次要细节按推荐默认假设直接出 Spec”时才提前收口出稿。

### 步骤 4：生成按级裁剪的 Spec 与知识提案

1. 基于 `templates/spec.md` 生成 `knowledge/specs/drafts/YYYY-MM-DD-<topic>.md`（`status: draft`）：
   - **L2 精简模式（`level: L2`，建议 ≤ 60 行）**：仅保留 **① 目标与边界（含必填 Non-Goals）**、**② 核心改动与异常/库表接口边界**、**③ 可验证验收清单**；省略长篇备选对比与复杂灰度迁移章节。
   - **L3 完整模式（`level: L3`）**：完整填写全部 5 大章节（目标与边界、方案选型与权衡、核心数据不变量、影响面/契约/异常处理、上线顺序/回滚/验收清单）。
2. **设计定稿知识提取**：若问答确立了新术语、跨需求长期约束或推翻了旧 ADR，附带 **1–3 条最小 Diff 提案**（推翻旧 ADR 须标 `status: superseded` 与 `superseded_by`）；无则静默省略。
3. 用户确认后将 Spec 更新为 `status: approved`，运行 `python3 scripts/prepare_branch.py --detect` 经用户确认分支名后切好特性分支，将 Spec 直接移入 `knowledge/specs/YYYY-MM-DD-<topic>.md`（连同确认的术语/ADR 最小 Diff 一并落盘）并执行 `python3 scripts/validate_knowledge.py`；随后提示可进入 `strata-implement` 编码实施（多人或前后端协同时，协作者拉取最新知识库后直接用 `/strata-implement` 认领各自负责的模块即可，**后续无需再对 Spec 做二次归档或改状态**）。

## 关联技能

- `issue-analysis` / `iteration-analysis` / `tech-design` — 按需内化复用的分析与设计维度（统一收敛至单份 Spec）
- `strata-implement` — Spec 确认后的下游实施技能（支持整份实施或按模块认领）
- `strata-retro` — 需求收尾静态知识复盘技能
