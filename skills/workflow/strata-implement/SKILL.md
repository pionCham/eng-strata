---
name: strata-implement
description: 实现已确认的 Spec 蓝图并完成多视角分级审校与真实验证。按垂直切片拆分任务、联动分支与工程生成技能推进开发，强制执行真实编译测试验证并在收尾自动触发知识复盘。适用于 L2/L3 需求（常规功能迭代及跨模块/库表复杂需求）的实施阶段。
metadata:
  version: "1.5.0"
  skill_type: "procedural"
  tags: ["开发流程", "编码实施", "验证门禁", "Review", "端到端"]
---

# 按 Spec 实施与真实验证

以已确认的 Spec 为唯一施工依据，按可控切片完成编码、多视角分级审校、真实验证，并在收尾自动衔接知识库对账。

## 触发条件

- 已存在状态为 `status: approved`（已确认）的需求 Spec，准备进入编码与验证阶段
- 用户要求按指定 Spec 或设计文档落地实现

## 核心原则

1. **无确认 Spec 不动工**：未检测到 `status: approved`（已确认）状态的 Spec（或用户未提供等效已确认方案）时，拒绝直接修改业务代码，先引导走 `strata-grill-spec`。
2. **务实工程节奏**：直接在当前检出的对应模块特性分支上开发，**不强制创建 `git worktree`**，也不强求教条式先写失败测试（允许核心实现与定向测试灵活排序，但交付前必须补齐关键路径测试）。
3. **严守真实验证门禁**：严格遵守 `verification-before-completion`，必须核对测试输出存在真实用例统计且严禁出现 `Tests are skipped.`，不得将仅完成编译或跳过测试的构建成功当作通过。
4. **最小范围改动**：严格遵守 `minimal-edit`、`no-placeholder-code` 与 `project-directory-layout`，不擅自重构无关代码，不擅自加表或加字段。

## 输入输出

| 项 | 说明 |
| --- | --- |
| **输入** | 已确认定稿的 Spec 文档路径（`knowledge/specs/...` 或本地 `drafts/...`）；可选：本次认领的指定模块（如 `仅完成 backend/order-service`） |
| **输出** | 1. 符合 Spec 与领域约束的代码及定向测试变更<br>2. 真实编译/测试输出证据与多视角分级审校结论（`P1` 清零）<br>3. 变更清单（如涉及库表/配置）、收尾复盘结果与可选的 Git 提测推送结果 |

## 工作流程

### 步骤 1：门禁检查、模块认领白名单与分支对齐

1. 读取目标 Spec，核对 Frontmatter 为 `status: approved`（已确认定稿）、`scope`（`backend` / `frontend` / `fullstack`）与 `submodules` 全集清晰。
2. **计算本次写入白名单（支持多人分模块/前后端并行认领）**：
   - **Spec `submodules`** 为该需求允许改动的模块全集；
   - **本次实际写入白名单** = `用户本次指定模块（如有） ∩ 本机默认 scope（除非本次对话覆盖） ∩ Spec submodules`。例如多人或前后端共用同一份 `fullstack` Spec 时，后端同学可指定“仅完成 `backend/order-service`”，前端同学（本机 `scope: frontend`）直接执行 `/strata-implement` 即可自动认领前端目录，彼此互不越界；
   - 严禁修改本次写入白名单以外的任何模块代码；如实施中发现需超出 Spec `submodules` 全集，须先暂停并请用户确认更新 Spec。
3. 遵循 `git-branch-management` 与 `no-direct-master-commit`，动工前（含提测后二轮修复）先用 `git status -sb` 核对写入白名单内仓库/模块分支；若处于 `main`、`master`、`develop` 或 `detached HEAD`，须先提示并切回特性分支再改代码。
4. 仅按本次写入白名单加载配套领域/前端 Skill 与生效 ADR（仅当前端路径在本次写入白名单内时才加载前端规范 Skill）。

### 步骤 2：任务拆解与分步实施

1. 将 Spec 拆解为 **2–6 个边界清晰、可独立验证的垂直切片任务**（按依赖顺序：数据/模型 → 领域/核心服务 → 接口/前端 → 定向测试），先向用户简要列出执行顺序。
2. 逐个切片实施，按需联动既有工程技能（如 Java 后端标准 MyBatis CRUD 生成可调用 `java-mybatis-crud-generator`，以及项目自定义的前端/领域 Skill）。
3. 实施过程中如发现 Spec 存在遗漏、或需临时新增表/字段/改变对外契约，**立即暂停编码**，先向用户说明差异并更新 Spec 确认后再继续。

### 步骤 3：多视角分级审校与真实验证

1. **维度一（Spec 合规与认领边界审查）**：逐条核对本次认领模块对应的目标边界、数据不变量、关键约束、异常处理与验收清单，并检查 `git status` 确认**未越界修改本次写入白名单以外的任何模块**。
2. **维度二（多视角分级审校与按需并发冷视角 Subagent）**：核对常驻底线规则（`no-hardcoded-secrets`、`no-placeholder-code`、`input-validation`、`minimal-edit`）及对应领域 Skill 的 `review-checklist.md`，并按 [`references/review-rubric.md`](references/review-rubric.md) 根据 `git diff` 路由命中的通用审查视角（① 数据一致性与并发、② 契约解析与配对兼容、③ 安全与权限、④ 性能与防过度设计；未命中直接跳过）：
   - **L3 复杂需求或命中高风险逻辑**（跨模块/库表事务、权限鉴权、解析/正则/过滤裁剪、外部脚本或配对消费协议变更）：在支持内置 subagent 的宿主（Antigravity / Codex / Claude Code / `dsh` 等）中，**按命中的视角 `1:1` 在后台并发拉起只读冷视角子 Agent（`1–4` 个，不带主会话推理过程，无实质风险直接返回 `NO_FINDINGS`）**；不支持后台 subagent 的宿主自动降级为主 Agent 逐视角核查。
   - **L2 常规低风险改动**：由主 Agent 按命中的视角完成单轮结构化自检。
   - **`P1–P3` 阻断门禁**：汇总去重后按 `P1`（阻断缺陷）/ `P2`（建议处理）/ `P3`（默认静默，严禁借此重构无关代码）裁决；**存在任何未解决 `P1` 必须先修复并重跑验证，清零前严禁进入步骤 5 复盘与步骤 6 推送**。
3. **真实验证（含配对消费测试）**：运行受影响模块的编译与定向单元测试，按 `verification-before-completion` 记录真实命令、用例条数或阻塞原因（严禁 `Tests are skipped.`）；若改动改变了外部执行产物/协议结构，禁止仅靠 Mock 生产侧宣称完成，须为配对消费/解析方法补齐基于真实输出形态的边界单测。

### 步骤 4：变更清单与上线注意检查（按需）

- 若 `git diff` 涉及 DDL、初始化 SQL、索引重建或生产配置变更，在交付说明中明确列出幂等变更脚本、执行顺序、验证方式与回滚边界（如团队配有专属上线物料 Skill，在此按需联动）。

### 步骤 5：收尾自动衔接复盘（必做）

- 在向用户提交最终交付汇报前，**自动读取并执行 `strata-retro` 的单需求轻量对账**：对照对话中的人工纠偏、隐性工程陷阱、长期契约变更与术语歧义，严格用 `strata-retro` 的 **3 问准入漏斗**（反事实防回归 + 跨需求复利 + 真实弃选代价）筛选——不得以“已写入 `knowledge/specs/`”为由跳过核查（`specs/` 不参与 `INDEX.md` 长期检索），也不将一次性排期/命名纠偏塞入知识库；过关则按“就地合并优先”附上 1–3 条最小 Diff 提案供用户确认，未过关则静默跳过。

### 步骤 6：可选交付与提测推送（按用户选择递进执行）

验证与复盘汇报完成后，**默认不自动执行 `git commit` / `git push`**；列出本次有改动的仓库/模块及对应特性分支，向用户提供 4 选 1 递进选项（细则见 `git-branch-management`，单仓项目仅展示选项 0–2）：

- **选项 0**：暂不提交推送，保留本地改动自行处理；
- **选项 1（仅推送特性分支）**：确认提交信息后，在受影响仓库/模块 `commit` 并 `push origin <特性分支>`；
- **选项 2（合入 `develop` 提测，适用于含集成测试分支的团队）**：执行选项 1 → 校验工作区干净，拉取远端最新并重建本地 `develop`（若旧本地 `develop` 含未推送独占提交先告警确认，否则删旧本地 `develop` 并基于 `origin/develop` 检出）→ `git merge --no-ff <特性分支>` → `push origin develop` → 切回 `<特性分支>`；
- **选项 3（多子模块提测全链路：含父仓 `develop` 子模块指针）**：执行选项 1 → 执行选项 2（**先停在子模块 `develop` 分支，暂不切回**）→ 在父仓确认位于 `develop` 并 `git pull --ff-only origin develop` → **仅针对本次受影响子模块执行 `git add <submodules>` 与路径限定提交 `git commit -m "update" -- <submodules>`**（严禁顺带提交父仓暂存区中其他无关子模块）→ `git push origin develop` → 最后将全部受影响子模块切回 `<特性分支>` 继续开发。
- **冲突与异常硬阻断**：任意模块合并冲突、父仓非快进拉取失败或远端拒绝推送时，**立即停止执行并保留现场**，清晰汇报已完成步骤与冲突所在模块交由用户手工处理，严禁自动强解冲突或 `--force`。

## 关联技能

- `strata-grill-spec` — 上游设计与 Spec 生成技能
- `git-branch-management` / `java-mybatis-crud-generator` — 实施阶段按需联动的通用工程技能（可按项目技术栈扩展）
- `strata-retro` — 收尾自动衔接的知识复盘技能
