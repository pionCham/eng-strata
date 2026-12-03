# 🤝 贡献与维护指南

> 本文档说明如何将本通用内核适配到你的业务项目、接入新业务域知识库、维护既有文档（Glossary / Baseline / ADR / Spec），以及如何孵化、创建、校验与废弃 Skill 或 Rule。
>
> 🧭 快捷导航：[📘 项目总览](README.md) · [📑 全仓索引](INDEX.md) · [🗺️ 知识库路由地图](knowledge/INDEX.md) · [⚙️ 项目配置](kb-config.yaml)

---

## 🧩 一、接入新业务域（通用可插拔拓展）

任何业务模块（如 `order-fulfillment`、`user`、`billing`、`notification`、`frontend` 等）接入知识库均遵循同一套最小动作，无需改动内核脚本：

1. **建基线**：复制 `templates/baseline.md` 创建 `knowledge/baseline/<domain>.md`，填全 YAML Frontmatter（`domain`、`submodules`、`status: active`、`updated`、`tags`），仅写职责边界、核心能力全貌、关键不变量与外部依赖（不抄源码签名）；
2. **登路由**：在 [knowledge/INDEX.md](knowledge/INDEX.md) 的业务域路由表登记一行；
3. **跑质检**：执行 `python3 scripts/validate_knowledge.py --strict` 确认 0 错误。

> 💡 **核心原则**：**有知识库不一定需要建领域 Skill**。普通业务域维护好 `baseline/` 并随需求沉淀 `adr/` 已足够；仅当存在高频、易错的标准化操作流程或审查清单时，才按第三节门槛孵化领域 Skill。

---

## 🔄 二、知识库维护机制（AI 自动起草，人工审批）

知识库维护内嵌在研发闭环的 3 个触发时机中，由 `kb-grill-spec` 与 `kb-retro` 自动触发：

| 触发时机 | 触发位置 | 动作 |
|------|---------|------|
| **设计定稿时** | `kb-grill-spec` 输出 Spec 时 | 扫描问答中的新术语、跨需求关键约束与被推翻旧 ADR，附带 1–3 条最小 Diff 随 Spec 一次确认 |
| **开发收尾时** | `kb-implement` 验证后自动衔接 `kb-retro` | 扫描代码 Diff、人工纠偏与验证中暴露的隐性问题；未命中 4 类静态知识信号静默跳过，命中则输出 1–3 条最小 Diff 等待确认 |
| **定期 / 发版前巡检** | 发版前或双周运行 `kb-retro` 巡检模式 | 对比近期 Specs、Baseline 与 ADR，清理过期或冲突规则 |

### 四类触发信号与“三不写”准入约束

- **命中任一信号才更新**：① 人工明确纠偏；② 隐性工程/环境陷阱；③ 新增或推翻跨需求契约/约束；④ 专有名词歧义。
- **三不写原则**：① 不抄写可用 CodeGraph / 源码直接查到的类名、方法签名与全表字段；② 不把一次性需求明细塞进静态知识库（留在 `specs/` 快照）；③ 不写泛泛而谈的空洞描述。
- **冲突必标废弃**：新 ADR 推翻旧 ADR 时，必须同步将旧文件 Frontmatter 改为 `status: superseded` 与 `superseded_by: <新文件名>`，并从 `knowledge/INDEX.md` 生效表中移除。
- **按需延迟建分支规范**：业务开工前**无需**提前为知识库仓建分支；确认需落盘知识库或技能改动时，先运行 `python3 scripts/prepare_branch.py --detect` 探测活跃业务分支名，经用户确认（或自行调整）后运行 `python3 scripts/prepare_branch.py --branch <分支名>` 基于主干切出特性分支；推送后随业务 PR/MR 一并合入，严禁在 `main`、`master`、`develop` 或 `detached HEAD` 直接提交。

---

## 🌱 三、领域 Skill 漏斗孵化机制（防 Skill 爆炸）

- **通用流程 Skill 锁定**：`skills/workflow/` 仅保留 3 个主干阶段（`kb-grill-spec`、`kb-implement`、`kb-retro`），L2 走精简裁剪节奏（≤60 行）、L3 走完整节奏，只迭代优化不裂变（历史废弃技能统一移入 `skills/_archive/` 隔离归档）。
- **领域 Skill 孵化门槛**：平时零散决策先沉淀进 `knowledge/adr/` 与 `knowledge/baseline/`。同一业务域同时满足以下条件时，由 `kb-retro` 弹出孵化提案：
  1. 累积 **≥ 3 条相关 ADR** 或近期发生 **≥ 3 次跨需求边界/流程问题**；
  2. 存在可复用的标准化操作步骤或审查清单，且仅对该业务域生效、不宜放进全局 `rules/`。
- **与 Baseline 零重复分工**：孵化出的领域 Skill 放 `skills/domains/<domain-purpose>/SKILL.md`，**只写操作步骤、扩展清单、审查边界和定向搜索命令**；模块现状全貌直接链接至 `knowledge/baseline/<domain>.md`，严禁两处重复抄写。

---

## 🛠️ 四、新增 Skill / Rule 与自动校验

### 1. 判断归属（Rule vs ADR vs Baseline vs Skill）

```text
发现可沉淀的知识
    ├─ 全项目无条件通用底线（一句话必须/禁止）？ ──→ rules/{rule-name}.md
    ├─ 特定业务域/专题带备选权衡的长期决策与约束？ ──→ knowledge/adr/YYYY-MM-DD-{topic}.md
    ├─ 某业务域当前全貌/职责/不变量？             ──→ knowledge/baseline/{domain}.md
    └─ 标准化操作流程 / 脚手架 / 代码审查手册？     ──→ skills/{category}/{skill-name}/SKILL.md
```

### 2. Skills 四分类落点与多栈扩展

| 分类目录 | 适用范围 |
|---------|---------|
| `skills/workflow/` | 全项目端到端研发主干流程（锁定，一般不新增） |
| `skills/engineering/` | 跨业务域通用的工程与技术栈能力（默认含 Java/MyBatis CRUD，其他技术栈可按需新增或替换） |
| `skills/frontend/` | 前端架构规范、组件/路由约束与权限配置插槽 |
| `skills/domains/` | 特定业务域的操作与审查手册（按第三节门槛孵化） |

**命名与文件规范**：目录与文件名统一 `kebab-case`；主指令文件统一使用大写 **`SKILL.md`**（兼容 Linux 大小写敏感环境及各 AI 工具自动发现）；单个 `SKILL.md` 控制在 `< 5KB`，详细参考拆入 `references/`。新增后同步更新根 [INDEX.md](INDEX.md)（领域 Skill 同时更新 [knowledge/INDEX.md](knowledge/INDEX.md)）。

### 3. 提交前一键自动校验与多 IDE 适配

修改或新增任意知识库文档、Skill 或 Rule 后，**必须**运行以下校验确保 0 错误（全部零第三方依赖，若已安装 `PyYAML` 则优先使用）：

```bash
# 校验知识库（Frontmatter / 状态 / scope / knowledge/INDEX.md 完整性 / 废弃残留 / 断链）
python3 scripts/validate_knowledge.py --strict

# 递归校验全部 Skills（或单个 Skill 目录）
python3 skills/engineering/skill-creator/scripts/validate_skill.py --all skills/
python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/<category>/<skill-name>

# 校验全部 Rules（或单个 Rule）
python3 skills/engineering/skill-creator/scripts/validate_rule.py --all rules/
```

新增/重命名/归档 Skill 或修改 `rules/*.md` 后，重新运行一次 `sync_ide.py` 刷新工作区技能软链与 `AGENTS.md` / `CLAUDE.md` 常驻规则块（未传 `--scope` 时自动沿用上次设定的默认范围）：

```bash
python3 scripts/sync_ide.py --ide <antigravity|dsh|codebuddy|codex|qoder|claude|cursor> [--target <工作区路径>] [--scope backend|frontend|fullstack]
```

---

## 📦 五、版本演进与废弃规范

- **版本管理**：小修（错别字/示例）不变版本；功能增强升 MINOR；不兼容变更升 MAJOR 并写迁移说明。
- **废弃标记**：废弃 Skill 在顶部注明日期、原因与替代路径后移入 `skills/_archive/`（扫描器自动跳过），并在 `INDEX.md` 归档说明；废弃/替代 ADR 更新 Frontmatter `status: superseded` 与 `superseded_by`，并从 `knowledge/INDEX.md` 生效列表移出（由 `validate_knowledge.py` 强制校验无残留）。
