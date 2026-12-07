# 全仓资源索引（INDEX）

EngStrata 全量 Rules、Skills、Templates、Scripts 与 Knowledge 入口速查表。

> 导航：[项目概览](README.md) · [落地指南](GUIDE.md) · [知识库路由](knowledge/INDEX.md) · [开源贡献指南](CONTRIBUTING.md) · [项目配置](strata.yaml)

---

## 一、Rules（全局原子底线）

按 `metadata.inject` 分级注入至 `AGENTS.md` / `CLAUDE.md`（当前默认：`inline 7 / one-line 5 / off 1`）。

| 名称 | 文件 | 严重程度 | 注入模式 | 场景标签 | 说明 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| chinese-primary | [chinese-primary.md](rules/chinese-primary.md) | 强制 | `inline` | 文档, 中文 | 所有交互与文档输出使用简体中文（英文团队可按需调整） |
| skill-preference | [skill-preference.md](rules/skill-preference.md) | 强制 | `one-line` | 技能匹配 | 执行任务前优先匹配并使用相关 Skill |
| skill-declaration | [skill-declaration.md](rules/skill-declaration.md) | 强制 | `one-line` | 技能声明 | 使用 Skill 时必须显式声明技能名称 |
| no-direct-master-commit | [no-direct-master-commit.md](rules/no-direct-master-commit.md) | 强制 | `inline` | Git, 分支保护 | 禁止在 main/master/develop/游离态直接改码；主干改历史须二次确认 |
| no-hardcoded-secrets | [no-hardcoded-secrets.md](rules/no-hardcoded-secrets.md) | 强制 | `one-line` | 安全, 密钥 | 禁止硬编码密钥、密码、Token |
| no-placeholder-code | [no-placeholder-code.md](rules/no-placeholder-code.md) | 强制 | `one-line` | 代码质量 | 禁止提交 TODO/FIXME 占位符代码 |
| error-handling-first | [error-handling-first.md](rules/error-handling-first.md) | 建议 | `off` | 错误处理 | 函数开头优先处理错误，早期返回（默认留档参考） |
| minimal-edit | [minimal-edit.md](rules/minimal-edit.md) | 强制 | `inline` | 最小变更, 重构 | 禁止未经确认重构无关代码（保障正确性所需的上下游补齐除外） |
| input-validation | [input-validation.md](rules/input-validation.md) | 强制 | `one-line` | 安全, 输入校验 | 必须校验所有外部输入 |
| design-before-implement | [design-before-implement.md](rules/design-before-implement.md) | 强制 | `inline` | 设计, 库表变更 | 开发前先设计并与用户确认方案；库表变更须逐项对齐 |
| project-directory-layout | [project-directory-layout.md](rules/project-directory-layout.md) | 强制 | `inline` | 目录, 知识库 | 工作区、模块与 `knowledge/` 唯一文档落点及新增顶层目录审批 |
| verification-before-completion | [verification-before-completion.md](rules/verification-before-completion.md) | 强制 | `inline` | 验证门禁, 防幻觉 | 宣称完成前必须提供真实编译/测试输出（含防 Maven 跳过单测约定） |
| knowledge-sync-on-change | [knowledge-sync-on-change.md](rules/knowledge-sync-on-change.md) | 强制 | `inline` | 知识库, ADR | 设计定稿与开发收尾核对知识库增量更新与旧 ADR 废弃 |

---

## 二、Skills（按 4 类分层）

### 1. 通用研发闭环（`skills/workflow/`）

| 名称 | 目录 | 场景标签 | 说明 |
| :--- | :--- | :--- | :--- |
| strata-grill-spec | [strata-grill-spec](skills/workflow/strata-grill-spec/SKILL.md) | 需求澄清, Spec, ADR | 阶段一：查 `knowledge/INDEX.md` 与源码 → 聚焦澄清 → 输出按级裁剪 Spec 与知识提案 |
| strata-implement | [strata-implement](skills/workflow/strata-implement/SKILL.md) | 编码实施, Review, 验证 | 阶段二：校验 Spec 与写入白名单 → 切片实施 → 多视角分级审校（P1–P3）与真实验证 → 衔接复盘 |
| strata-retro | [strata-retro](skills/workflow/strata-retro/SKILL.md) | 复盘, 知识维护, 孵化 | 阶段三：4 信号静态知识对账（无信号静默结束）→ 最小 Diff 维护 → 达门槛孵化领域 Skill |

### 2. 通用工程与技术栈技能（`skills/engineering/`）

| 名称 | 目录 | 场景标签 | 说明 |
| :--- | :--- | :--- | :--- |
| skill-creator | [skill-creator](skills/engineering/skill-creator/SKILL.md) | 元技能, 校验工具 | 创建与校验 Skill 和 Rule（内置零依赖递归校验脚本） |
| issue-analysis | [issue-analysis](skills/engineering/issue-analysis/SKILL.md) | 需求分析, Issue | 解析需求 Issue 提取背景、用户故事、AC 与影响面评估 |
| iteration-analysis | [iteration-analysis](skills/engineering/iteration-analysis/SKILL.md) | 迭代改造, 兼容性 | 存量功能迭代的四维兼容性评估与回滚策略分析 |
| tech-design | [tech-design](skills/engineering/tech-design/SKILL.md) | 技术设计, API, 库表 | 生成分层架构、MySQL 库表、OpenAPI 与时序设计 |
| git-branch-management | [git-branch-management](skills/engineering/git-branch-management/SKILL.md) | Git, 子模块 | 单仓与多子模块特性分支管理与 PR/MR 协作规范 |
| java-mybatis-crud-generator | [java-mybatis-crud-generator](skills/engineering/java-mybatis-crud-generator/SKILL.md) | Java, MyBatis-Plus | 生成 Java 分层 CRUD 代码（其他技术栈可按需替换/扩展） |

### 3. 前端与多栈扩展插槽（`skills/frontend/`）

预留扩展目录：按项目自行放入 Vue / React / TypeScript 或移动端规范与脚手架 Skill，详见 [skills/frontend/README.md](skills/frontend/README.md)。

### 4. 可插拔业务域 Skills（`skills/domains/`）

仅当业务域存在高频、易错的标准化操作流程或审查清单时按门槛孵化（详见 [GUIDE.md](GUIDE.md)）。

| 名称 | 目录 | 场景标签 | 说明 |
| :--- | :--- | :--- | :--- |
| order-fulfillment-lifecycle | [order-fulfillment-lifecycle](skills/domains/order-fulfillment-lifecycle/SKILL.md) | 示例域, 订单履约, 幂等 | **示例领域 Skill**：订单状态流转、CAS 关单幂等与 Outbox 边界审查手册（基线见 [order-fulfillment.md](knowledge/baseline/order-fulfillment.md)） |

---

## 三、Config、Templates & Scripts

| 名称 | 文件 | 用途 |
| :--- | :--- | :--- |
| 项目级配置 | [strata.yaml](strata.yaml) | 声明项目名、仓库模式、前后端路径前缀、分支规范与规则注入阈值 |
| Spec 蓝图模板 | [templates/spec.md](templates/spec.md) | L2 精简 / L3 完整需求施工蓝图模具（含 Frontmatter 与质量自检） |
| ADR 决策模板 | [templates/adr.md](templates/adr.md) | 业务/架构判例档案模具（含备选权衡、关键约束与 `superseded` 规范） |
| 模块基线模板 | [templates/baseline.md](templates/baseline.md) | 业务域唯一静态事实源模具（含 Frontmatter 与 200 行瘦身约束） |
| 领域 Skill 模板 | [templates/domain-skill.md](templates/domain-skill.md) | 孵化纯操作型领域 Skill 的标准骨架（与 Baseline 零重复） |
| 交互式初始化向导 | [scripts/init.py](scripts/init.py) | 零依赖一键初始化配置、可选清理示例域/Java 技能、配忽略、同步 IDE 并质检 |
| 延迟建分支脚本 | [scripts/prepare_branch.py](scripts/prepare_branch.py) | 写入前探测活跃业务分支名，经用户确认后安全切分支 |
| 多 IDE 适配脚本 | [scripts/sync_ide.py](scripts/sync_ide.py) | 一键同步 Skills 配置/软链并将 `rules/` 分级编译写入 `AGENTS.md` / `CLAUDE.md` |
| 知识库质检脚本 | [scripts/validate_knowledge.py](scripts/validate_knowledge.py) | 校验 Frontmatter、状态、`scope` 一致性、`knowledge/INDEX.md` 完整性、废弃残留与断链 |

---

## 四、Knowledge（知识库入口）

| 类型 | 路径 | 定位与检索说明 |
| :--- | :--- | :--- |
| 总路由地图 | [knowledge/INDEX.md](knowledge/INDEX.md) | **所有需求与接手模块第一跳**：按业务域定位 Baseline、生效 ADR 与配套 Skill |
| [静] 术语字典 | [knowledge/glossary.md](knowledge/glossary.md) | 跨模块核心专有名词与工程概念（始终最新） |
| [静] 模块基线 | [knowledge/baseline/](knowledge/baseline/) | 按业务域维护的唯一静态事实源（示例：`order-fulfillment.md`） |
| [静] 架构决策 | [knowledge/adr/](knowledge/adr/) | 按 `YYYY-MM-DD-<topic>.md` 命名的生效判例与约束（过期标 `status: superseded`） |
| [动] 需求蓝图 | [knowledge/specs/](knowledge/specs/) | 定稿需求 Spec 快照（未定稿放 `drafts/`，定稿直接入 `specs/`） |
