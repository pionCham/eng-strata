# 落地与定制指南（User Guide）

本文档面向已接入 **EngStrata** 的项目团队，说明如何去示例、适配自身技术栈、接入业务域、日常维护知识库以及按门槛孵化领域 Skill。

> 导航：[项目概览](README.md) · [全仓索引](INDEX.md) · [知识库路由](knowledge/INDEX.md) · [开源贡献指南](CONTRIBUTING.md) · [项目配置](strata.yaml)

---

## 1. 适配你的项目（去示例、换技术栈）

仓库内置了可运行的 `order-fulfillment` 演示域，方便克隆后快速体验。接入真实业务项目时有两种方式：

- **方式 A（推荐）**：运行 `python3 eng-strata/scripts/init.py`，按交互提示自动生成 [`strata.yaml`](strata.yaml)、清理示例域、可选移除 Java 技能、配置 `.git/info/exclude` 并同步 IDE。
- **方式 B（手工定制）**：
  1. **改配置**：按项目实际调整 [`strata.yaml`](strata.yaml) 中的项目名、仓库模式（`single-repo | monorepo | multi-repo`）、前后端目录前缀与分支规范。
  2. **删示例、建真域**：删除示例文件 `knowledge/baseline/order-fulfillment.md`、`knowledge/adr/2026-01-15-order-cancel-idempotency.md`、`knowledge/specs/2026-01-20-order-timeout-auto-cancel.md` 与 `skills/domains/order-fulfillment-lifecycle/`，按下方第 2 节建立你的首个业务域。
  3. **按技术栈调整 Rules / Skills**：
     - 按自身语言栈增删工程技能（如不需要可移除可选示例 [`java-mybatis-crud-generator`](skills/engineering/java-mybatis-crud-generator/)），并调整 [`rules/verification-before-completion.md`](rules/verification-before-completion.md) 中的构建测试命令。
     - 前端团队可在 [`skills/frontend/`](skills/frontend/) 中放入组件、路由与编码规范 Skill。
     - 通过调整各规则 Frontmatter 中的 `metadata.inject: inline | one-line | off` 精确控制常驻规则的上下文占用。

---

## 2. 接入新业务域

任何业务模块（如 `user`、`billing`、`notification`、`frontend`）接入知识库均只需 3 步，无需改动内核脚本：

1. **建基线**：复制 [`templates/baseline.md`](templates/baseline.md) 创建 `knowledge/baseline/<domain>.md`，填全 YAML Frontmatter（`domain`、`submodules`、`status: active`、`updated`、`tags`）；只写职责边界、核心能力全貌、关键不变量与外部依赖，不抄源码签名。
2. **登路由**：在 [`knowledge/INDEX.md`](knowledge/INDEX.md) 的业务域路由表登记一行。
3. **跑质检**：执行 `python3 scripts/validate_knowledge.py --strict` 确认 0 错误。

> 💡 **核心原则**：**有知识库不一定需要建领域 Skill**。大多数业务域维护好 `baseline/` 并随需求沉淀 `adr/` 已足够；仅当存在高频、易错的标准化操作流程或审查清单时，才按第 4 节门槛孵化领域 Skill。

---

## 3. 日常知识库维护机制

知识库采用 **AI 自动起草、人工审批落盘** 模式，内嵌在研发闭环的 3 个时机中：

| 触发时机 | 触发位置 | 动作 |
| :--- | :--- | :--- |
| **设计定稿时** | `strata-grill-spec` 输出 Spec 时 | 扫描问答中的新术语、跨需求关键约束与被推翻旧 ADR，附带 1–3 条最小 Diff 随 Spec 一次确认 |
| **开发收尾时** | `strata-implement` 验证后衔接 `strata-retro` | 扫描代码 Diff、人工纠偏与验证中暴露的隐性问题；未命中静态知识信号静默跳过，命中则输出 1–3 条最小 Diff |
| **定期 / 发版前巡检** | 发版前或双周运行 `strata-retro` 巡检 | 对比近期 Specs、Baseline 与 ADR，清理过期或冲突规则 |

### 准入门槛与防腐蚀约定

- **四类触发信号（命中才更新）**：① 人工明确纠偏；② 隐性工程/环境陷阱；③ 新增或推翻跨需求契约/约束；④ 专有名词歧义。
- **三不写原则**：① 不抄写可用 CodeGraph / 源码直接查到的类名、方法签名与全表字段；② 不把一次性需求明细塞进静态知识库（留在 `specs/`）；③ 不写泛泛而谈的空洞描述。
- **冲突必标废弃**：新 ADR 推翻旧 ADR 时，同步将旧文件 Frontmatter 改为 `status: superseded` 与 `superseded_by: <新文件名>`，并从 [`knowledge/INDEX.md`](knowledge/INDEX.md) 生效表移除。
- **延迟建分支落盘**：开工前无需提前为知识库建分支；确认需落盘改动时，先运行 `python3 scripts/prepare_branch.py --detect` 探测活跃业务分支名，经确认后执行 `python3 scripts/prepare_branch.py --branch <分支名>` 切出特性分支并随业务 PR/MR 合入，严禁在 `main`、`master`、`develop` 或 `detached HEAD` 直接提交。

---

## 4. 领域 Skill 漏斗孵化（防 Skill 爆炸）

- **通用流程锁定**：[`skills/workflow/`](skills/workflow/) 仅保留 3 个主干阶段（`strata-grill-spec`、`strata-implement`、`strata-retro`），只迭代优化、不裂变重复技能。
- **领域 Skill 孵化双门槛**：零散决策先沉淀到 `knowledge/adr/` 与 `knowledge/baseline/`。同一业务域同时满足以下条件时，由 `strata-retro` 发起孵化提案：
  1. 累积 **≥ 3 条相关 ADR**，或近期发生 **≥ 3 次跨需求边界/流程问题**；
  2. 存在可复用的标准化操作步骤或审查清单，且仅对该业务域生效、不宜放入全局 `rules/`。
- **与 Baseline 零重复**：孵化出的领域 Skill 放在 `skills/domains/<domain-purpose>/SKILL.md`，只写操作步骤、扩展清单、审查边界和定向搜索命令；模块现状全貌直接链接至 `knowledge/baseline/<domain>.md`。

---

## 5. 内容归属速查

```text
发现可沉淀的知识
├── 全项目无条件通用底线（一句话必须/禁止）？      ──▶ rules/{rule-name}.md
├── 特定业务域带备选权衡的长期决策与约束？         ──▶ knowledge/adr/YYYY-MM-DD-{topic}.md
├── 某业务域当前全貌 / 职责边界 / 关键不变量？     ──▶ knowledge/baseline/{domain}.md
└── 标准化操作流程 / 脚手架 / 代码审查手册？       ──▶ skills/{category}/{skill-name}/SKILL.md
```

---

## 6. 团队私有化定制、共享与上游同步

真实团队落地推荐采用 **“开源上游底座 + 团队私有共享仓”** 两层结构，兼顾业务定制与上游持续升级：

1. **建团队私有仓并保持通用层稳定**：
   - 将本仓库 Fork 或导入为团队内部私有仓库（如公司 GitLab 内的 `eng-strata` / `skills-manager`），运行 `scripts/init.py` 清理演示域并配置 `strata.yaml`；
   - **强烈建议保留通用层路径与核心工作流原名不动**（`scripts/`、`rules/`、`skills/workflow/strata-*`），将团队特有内容集中在 `knowledge/`、`skills/domains/`、`skills/frontend/` 与 `strata.yaml`，后续同步上游几乎零冲突。
2. **团队内共享与日常更新**：
   - 团队成员均面向私有仓协作：结合自身业务新增的领域 Skill、前端规范、ADR/Baseline 统一通过 PR/MR 合入私有仓共享；
   - 成员日常只需执行 **`python3 <仓库目录>/scripts/sync_ide.py --update`** 一键拉取最新提交：脚本会展示本次变更的 `rules/`、`skills/`、`knowledge/` 摘要，仅当涉及 `rules/` 变动或 Skill 目录增删/重命名/废弃时自动重跑已接入 IDE 的同步（保留上次 `--scope`），已有 Skill 正文与知识库更新则通过软链直接实时生效；
   - 如团队希望第一时间感知更新，可在私有仓合入主干/开发分支的 CI 中挂一条群通知 Webhook，播报变更清单并提示运行 `--update`。
3. **定期同步开源上游改进**：
   - 团队维护者在私有仓保留只读上游 `git remote add upstream <eng-strata-url>`，当开源仓优化了通用工作流、审校规范或适配脚本时，按需 `git fetch upstream` 并 `cherry-pick` / `merge` 通用层更新，推送到私有仓即可平滑分发给全员。

> 编写或修改自定义 Rule / Skill 后的格式规范与校验命令，见 [CONTRIBUTING.md](CONTRIBUTING.md)。
