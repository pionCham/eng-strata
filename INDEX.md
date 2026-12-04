# 📑 全仓索引（INDEX）

> Agent KB Kit — AI 工程知识库与分级研发技能底座全量资源速查表。
>
> 🧭 快捷导航：[📘 项目总览](README.md) · [🗺️ 知识库路由地图](knowledge/INDEX.md) · [🤝 贡献与维护指南](CONTRIBUTING.md) · [⚙️ 项目配置](kb-config.yaml)

---

## 🗺️ 端到端融合地图（L1 / L2 / L3 分级闭环）

```text
L1 微改动（单文件修复/文案） ──▶ 查 CodeGraph（或源码）直接修改 + verification-before-completion 验证
L2 常规需求（1-3模块迭代）   ──▶ knowledge/INDEX.md 检索 → 精简版 kb-grill-spec（≤60行）→ kb-implement → kb-retro
L3 复杂/跨模块/改表需求      ──▶ knowledge/INDEX.md 检索 → 完整版 kb-grill-spec → [人工确认 Spec] → kb-implement → kb-retro
                                                               │                                 │              │
                                                         按需复用专项技能：                按需复用工程技能：   达门槛孵化：
                                                         - issue-analysis                  - git-branch-mgmt   - skill-creator
                                                         - iteration-analysis              - java-mybatis-crud - validate_skill.py
                                                         - tech-design                     - 自定义前端/技术栈 Skill
                                                         - knowledge/ & 领域 Skill
```

---

## 📏 一、Rules（全局原子底线，按 `inline / one-line / off` 分级注入）

| 名称 | 文件 | 严重程度 | 注入模式 | 场景标签 | 说明 |
|------|------|---------|---------|---------|------|
| chinese-primary | `rules/chinese-primary.md` | 强制 | `inline` | 文档, 中文, 语言, 沟通 | 所有交互和文档输出必须使用简体中文（英文团队可按需调整） |
| skill-preference | `rules/skill-preference.md` | 强制 | `one-line` | 技能, 优先级, 技能匹配 | 执行任务前优先匹配并使用相关 Skill |
| skill-declaration | `rules/skill-declaration.md` | 强制 | `one-line` | 技能, 声明, 可追溯 | 使用 Skill 时必须声明技能名称 |
| no-direct-master-commit | `rules/no-direct-master-commit.md` | 强制 | `inline` | Git, 分支门禁, 分支保护, 安全 | 禁止在 main/master/develop/游离态直接改码；主干改历史须二次确认 |
| no-hardcoded-secrets | `rules/no-hardcoded-secrets.md` | 强制 | `one-line` | 安全, 密钥管理, 代码质量 | 禁止硬编码密钥、密码、Token |
| no-placeholder-code | `rules/no-placeholder-code.md` | 强制 | `one-line` | 代码质量, 完整性 | 禁止提交 TODO/FIXME 占位符代码 |
| error-handling-first | `rules/error-handling-first.md` | 建议 | `off` | 代码质量, 错误处理 | 函数开头优先处理错误，早期返回（默认留档参考） |
| minimal-edit | `rules/minimal-edit.md` | 强制 | `inline` | 安全, 最小变更, 重构, 代码审查 | 禁止未经确认重构无关代码（保障正确性所需的上下游补齐除外） |
| input-validation | `rules/input-validation.md` | 强制 | `one-line` | 安全, 输入校验, API | 必须校验所有外部输入 |
| design-before-implement | `rules/design-before-implement.md` | 强制 | `inline` | 开发前, 设计, 方案确认, 库表变更 | 开发前先设计并与用户确认方案；库表变更须逐项对齐 |
| project-directory-layout | `rules/project-directory-layout.md` | 强制 | `inline` | 项目结构, 目录, 文档, 知识库 | 工作区、模块与 `knowledge/` 唯一文档落点与新增顶层目录审批 |
| verification-before-completion | `rules/verification-before-completion.md` | 强制 | `inline` | 代码质量, 测试验证, 防幻觉 | 宣称完成前必须提供真实编译/测试输出（含防 Maven 跳过单测约定） |
| knowledge-sync-on-change | `rules/knowledge-sync-on-change.md` | 强制 | `inline` | 知识库, ADR, 文档, 流程门禁 | 设计定稿与开发收尾核对知识库增量更新与旧 ADR 废弃 |

---

## 🎯 二、Skills（按 4 类清晰分层）

### 1. 通用研发闭环（`skills/workflow/`）

| 名称 | 目录 | 场景标签 | 说明 |
|------|------|---------|------|
| kb-grill-spec | `skills/workflow/kb-grill-spec/` | 开发流程, 需求澄清, Spec, ADR, 知识库 | 阶段一：查 `knowledge/INDEX.md` 与源码 → 聚焦澄清 → 输出按级裁剪 Spec 与知识提案 |
| kb-implement | `skills/workflow/kb-implement/` | 开发流程, 编码实施, 验证门禁, Review | 阶段二：校验 Spec 与写入白名单 → 切片实施 → 双维自检/对抗审校 + 真实验证 → 自动衔接复盘 |
| kb-retro | `skills/workflow/kb-retro/` | 复盘, 知识库维护, ADR, 技能孵化 | 阶段三：4 信号静态知识对账（无信号静默结束）→ 最小 Diff 维护 → 达门槛孵化领域 Skill |

### 2. 通用工程与技术栈技能（`skills/engineering/`）

| 名称 | 目录 | 场景标签 | 说明 |
|------|------|---------|------|
| skill-creator | `skills/engineering/skill-creator/` | 元技能, 工具, 知识管理 | 创建与校验 Skill 和 Rule（内置零依赖递归校验脚本） |
| issue-analysis | `skills/engineering/issue-analysis/` | 需求, 分析, Issue | 解析需求 Issue 提取背景、用户故事、AC 与影响面评估 |
| iteration-analysis | `skills/engineering/iteration-analysis/` | 需求, 分析, 迭代, 兼容性 | 存量功能迭代改造的四维兼容性评估与回滚策略分析 |
| tech-design | `skills/engineering/tech-design/` | 设计, 后端, API, 数据库, 架构 | 生成分层架构、MySQL 库表、OpenAPI 与 Mermaid 时序设计 |
| git-branch-management | `skills/engineering/git-branch-management/` | Git, 版本管理, GitFlow, 子模块 | 单仓与多子模块特性分支管理与 PR/MR 协作规范 |
| java-mybatis-crud-generator | `skills/engineering/java-mybatis-crud-generator/` | Java, Spring Boot, MyBatis-Plus, 代码生成 | 生成 Java 分层 CRUD 代码（VO/BO/Entity/Dao/Mapper/Service/Controller）；其他技术栈可按需替换/扩展 |

### 3. 前端与多栈扩展插槽（`skills/frontend/`）

> 🔌 预留扩展目录：按项目自行放入前端（Vue / React / TypeScript 等）或移动端规范与脚手架 Skill，见 [skills/frontend/README.md](skills/frontend/README.md)。

### 4. 可插拔业务域 Skills（`skills/domains/`）

> 💡 有知识库不一定需要领域 Skill；仅当业务域存在高频、易错的标准化操作流程或审查清单时孵化。

| 名称 | 目录 | 场景标签 | 说明 |
|------|------|---------|------|
| order-fulfillment-lifecycle | `skills/domains/order-fulfillment-lifecycle/` | 领域, 示例, 订单履约, 幂等, Outbox | **示例领域 Skill**：订单状态流转、CAS 关单幂等与 Outbox 边界审查手册（事实基线见 `knowledge/baseline/order-fulfillment.md`） |

---

## 📋 三、Config、Templates & Scripts（配置、模板与自动化脚本）

| 名称 | 文件 | 用途 |
|------|------|------|
| 项目级配置 | `kb-config.yaml` | 声明项目名、仓库模式、前后端路径前缀、分支规范与规则注入阈值 |
| Spec 蓝图模板 | `templates/spec.md` | L2 精简 / L3 完整需求施工蓝图模具（含 Frontmatter 与质量自检） |
| ADR 决策模板 | `templates/adr.md` | 业务/架构判例档案模具（含备选权衡、关键约束与 `superseded` 规范） |
| 模块基线模板 | `templates/baseline.md` | 业务域唯一静态事实源模具（含 Frontmatter 与 200 行瘦身约束） |
| 领域 Skill 模板 | `templates/domain-skill.md` | 孵化纯操作型领域 Skill 的标准骨架（与 Baseline 零重复） |
| 交互式初始化向导 | `scripts/init.py` | 零依赖一键初始化 `kb-config.yaml`、可选清理演示域/Java 技能、配 `.git/info/exclude`、同步 IDE 并校验 |
| 延迟建分支脚本 | `scripts/prepare_branch.py` | 写入前探测活跃业务分支名，经用户确认或调整后安全切分支（防游离态/主干直写） |
| 多 IDE 适配脚本 | `scripts/sync_ide.py` | 一键同步 Skills 配置/软链并将 `rules/` 分级编译写入 `AGENTS.md` / `CLAUDE.md` |
| 知识库质检脚本 | `scripts/validate_knowledge.py` | 零依赖校验 Frontmatter、状态、`scope` 一致性、`knowledge/INDEX.md` 完整性、废弃残留与断链 |

---

## 📚 四、Knowledge（知识库入口）

| 类型 | 路径 | 定位与检索说明 |
|------|------|---------------|
| 总路由地图 | [knowledge/INDEX.md](knowledge/INDEX.md) | **所有需求与接手模块第一跳**：按业务域/模块定位 Baseline、生效 ADR 与配套 Skill |
| [静] 术语字典 | [knowledge/glossary.md](knowledge/glossary.md) | 跨模块核心专有名词与工程概念（始终最新） |
| [静] 模块基线 | `knowledge/baseline/` | 按业务域维护的唯一静态事实源（示例：`order-fulfillment.md`） |
| [静] 架构决策 | `knowledge/adr/` | 按 `YYYY-MM-DD-<topic>.md` 命名的生效判例与约束（过期标 `status: superseded`） |
| [动] 需求蓝图 | `knowledge/specs/` | 定稿需求 Spec 快照（未定稿放 `drafts/`，定稿直接入 `specs/`，无需二次归档） |
