# 📚 Agent KB Kit — AI 工程知识库与分级研发技能底座

> 一套经过复杂企业存量多仓实战检验的 **AI 工程知识库与研发闭环通用内核**——沉淀跨模块业务术语（Glossary）、模块现状基线（Baseline）、架构决策（ADR）与定稿需求蓝图（Spec），配套分级注入规则、三段式研发工作流与零依赖多 IDE 适配/质检脚本，**Clone 即用、改一份 `kb-config.yaml` 即可适配你的项目**。
>
> `📚 静/动分离知识库` · `📏 13 Rules（分级注入）` · `🎯 10 内置 Skills（4 分类可扩展）` · `🔌 7 大 AI IDE/Agent 一键适配` · `🛠️ 零依赖自动质检`

---

## ✨ 为什么需要这套底座？

单纯靠聊天提示词（Vibe Coding）或堆砌零散 Markdown 很快会撞上四个工程墙：
1. **大模型“金鱼记忆”**：每次新会话都要重新解释系统边界，AI 甚至会随手重构破坏历史架构约束；
2. **文档越堆越烂**：设计文档散落各处、与代码脱节、没人维护，最后反而误导 AI；
3. **规则与 Skill 爆炸**：把 20 条长篇规则全塞进 `AGENTS.md` 撑爆上下文，或动不动新建重复 Skill 导致触发打架；
4. **多 AI 工具割裂**：团队里有人用 Antigravity / Codex，有人用 Claude Code / Cursor / DeepSeek Harness (`dsh`) / Qoder / CodeBuddy，配置各写各的。

**本底座的核心解法**：
- **四层职责零重复**：`rules/`（全局底线）· `knowledge/`（现状基线与判例事实）· `skills/`（可执行 SOP）· `templates/`（标准模具）；
- **三段式研发闭环**：`kb-grill-spec`（L2 精简 ≤60 行 / L3 完整澄清 + 跨边界配对核查）→ `kb-implement`（按 `scope` 与模块白名单认领实施 + 双维自检/对抗审校 + 真实验证）→ `kb-retro`（4 信号零打扰复盘 + 领域 Skill 漏斗孵化）；
- **规则分级注入**：`metadata.inject: inline | one-line | off` 自动编译为紧凑的 `AGENTS.md` / `CLAUDE.md` 受控区块，兼顾强制约束与 Token 预算；
- **面向 Java 生态开箱即用，全技术栈可插拔**：默认内置 Java / Spring Boot / MyBatis 工程技能与订单履约示例域（`order-fulfillment`），通过 `kb-config.yaml` 与 `skills/` 分类目录可平滑扩展至 Go、Python、TypeScript 及任意前端栈。

---

## 📦 前置依赖（Prerequisites）

> 💡 **免外部流程框架依赖**：本仓库已将 Spec 驱动澄清、静态知识沉淀、双维审查、完成前真实验证与复盘进化核心方法论融合为轻量内置闭环（`kb-grill-spec`、`kb-implement`、`kb-retro`），**无需额外安装其他流程型 Skill 框架**，避免流程重叠与触发冲突。

### 必需环境

| 依赖 | 最低要求 | 用途 |
| :--- | :--- | :--- |
| **Git** | 2.20+ | 仓库拉取、特性分支管理与延迟切分支 |
| **Python 3** | 3.8+ | 运行 `sync_ide.py`、`validate_knowledge.py`、`prepare_branch.py` 与校验脚本（**零第三方依赖**；若已安装 `PyYAML` 则优先使用） |
| **AI 编程工具** | 任选其一 | Antigravity / Codex / DeepSeek Harness (`dsh`) / CodeBuddy / Qoder / Claude Code / Cursor |

### 推荐增强（按需配置，缺失时自动降级）

| 工具 | 适用场景 | 缺失时的降级方式 |
| :--- | :--- | :--- |
| **CodeGraph**（CLI / MCP，强烈推荐） | 跨多微服务/大仓精准调用链追踪、影响面分析与源码导航（需本地安装并初始化索引） | 自动退化为 `rg` / `grep` 源码检索 |
| **ripgrep (`rg`)** | 快速检索 MyBatis XML、接口路径、错误码与知识库 Frontmatter | 自动退化为系统自带 `grep` |
| **Maven / JDK / Node.js 等构建工具** | 执行编译与定向单测验证（Java 多模块须注意显式覆盖跳过单测配置） | 仅做静态检查并按规则标注未验证项 |

---

## 🚀 快速上手（Quick Start）

只需 **4 步**，3 分钟即可在你的项目中跑起整套知识库与 AI 研发闭环：

### Step 1：拉取仓库并运行一键初始化向导（推荐，30 秒搞定）

支持 **多子模块父仓** 与 **单仓 / Monorepo** 两种常见结构：

```text
# 模式 A：多仓/父仓平级挂载（默认 multi-repo）      # 模式 B：单仓直接内置（single-repo）
your-workspace/          # 👈 IDE 打开此根目录       your-project/            # 👈 IDE 打开此根目录
├── backend/             # 后端服务模块               ├── src/
├── frontend/            # 前端模块                   ├── agent-kb/        # 👈 克隆或子目录放在此处
├── agent-kb/            # 👈 克隆本仓库到此处         ├── AGENTS.md        # 初始化向导自动生成
├── AGENTS.md            # 初始化向导自动生成          └── .agents/         # 初始化向导自动生成
└── .agents/             # 初始化向导自动生成
```

克隆本仓库到工作区根目录后，直接运行**零依赖交互式初始化向导**（一次问答自动完成 `kb-config.yaml` 生成、可选清理示例域、可选追加 `.git/info/exclude`、多 IDE 同步与知识库质检；追加 `--dry-run` 可先预览）：

```bash
python3 agent-kb/scripts/init.py
```

> 若更习惯手工配置或需要单独切换 AI 工具与默认开发范围，可直接编辑 [kb-config.yaml](kb-config.yaml) 并使用下方 Step 2 命令。

### Step 2：手工同步或随时切换 AI 工具与默认开发范围（`--scope`）

在你的工作区根目录下执行（脚本默认读取 `kb-config.yaml`，按相对路径生成技能软链/配置，并将 `rules/*.md` 13 条规则按 `inline / one-line / off` 分级编译，连同本机默认开发范围写入 `AGENTS.md` / `CLAUDE.md`）：

```bash
# 1. Antigravity & Codex（--scope 可选 backend | frontend | fullstack，不传则交互选择）
python3 agent-kb/scripts/sync_ide.py --ide antigravity --scope backend
python3 agent-kb/scripts/sync_ide.py --ide antigravity --scope fullstack

# 2. DeepSeek Harness (dsh) / Qoder / Claude Code / Cursor / CodeBuddy（追加 --dry-run 可先预览）
python3 agent-kb/scripts/sync_ide.py --ide dsh --scope backend
python3 agent-kb/scripts/sync_ide.py --ide qoder --scope backend
python3 agent-kb/scripts/sync_ide.py --ide claude --scope backend
python3 agent-kb/scripts/sync_ide.py --ide cursor --scope frontend
python3 agent-kb/scripts/sync_ide.py --ide codebuddy --scope fullstack

# 3. 后续随时切换本机默认开发范围（无需重跑软链；单次对话也可口头临时覆盖）
python3 agent-kb/scripts/sync_ide.py --scope fullstack

# （可选）单仓直接在本仓根目录体验时，显式传入 --target .
python3 scripts/sync_ide.py --ide antigravity --target . --scope fullstack
```

- **30 秒验收**：用 AI IDE 打开工作区根目录，确认根目录已生成含 `<!-- AGENT_KB_RULES_START -->` 区块的 `AGENTS.md`（Claude Code 为 `CLAUDE.md`），且对话中输入 `/kb` 可正常唤出 `kb-grill-spec`、`kb-implement`、`kb-retro`。

### Step 3：按场景发起对话（示例指令）

| 适用场景 | 推荐对话指令 | 触发机制 |
| :--- | :--- | :--- |
| 🔧 **L1 轻改动**（单文件 Bug 修复 / 排障 / 文案） | `帮我定位并修复 xxx，完成后运行定向单测` | 跳过重流程，经 CodeGraph（或 `rg`/`grep`）修改并执行真实验证门禁 |
| ⚡ **L2 常规需求**（1–3 模块常规功能迭代） | `/kb-grill-spec 梳理需求（L2 精简模式）：<粘贴需求或 Issue>` | 先查 `knowledge/INDEX.md` → 1–2 轮收敛精简 Spec（≤60 行）→ 原地确认后进入 `kb-implement` 并自动衔接 `kb-retro` |
| 🧭 **L3 复杂需求（设计阶段）** | `/kb-grill-spec 梳理需求：<粘贴需求或 PRD>` | 三层检索 + 跨边界配对核查 → 聚焦澄清 → 输出完整 5 节 Spec 与知识提案 |
| 🛠️ **L2 / L3 编码实施阶段** | `/kb-implement 按 knowledge/specs/<文件名>.md 实施`（多人协作可追加 `仅完成 backend/order-service`） | 门禁与模块认领白名单校验 → 切片实现 → 双维自检/对抗审校 + 真实验证 → 收尾衔接 `kb-retro` |
| 📖 **接手陌生业务模块** | `先读 knowledge/INDEX.md，帮我梳理 order-fulfillment 当前的职责边界和关键约束` | 按三层检索精准加载 Baseline 与生效 ADR，快速建立完整认知 |

### Step 4：提交知识库或技能改动前一键自检

在知识库仓库根目录下执行（内置了可运行的 `order-fulfillment` 示例域，克隆后可直接运行体验 0 错误通过）：

```bash
python3 scripts/validate_knowledge.py --strict                                     # 校验知识库格式、索引完整性、废弃残留与断链
python3 skills/engineering/skill-creator/scripts/validate_skill.py --all skills/   # 递归校验全部 Skills
python3 skills/engineering/skill-creator/scripts/validate_rule.py --all rules/     # 校验全部 Rules
```

---

## 🏗️ 仓库架构与四层定位

仓库按 **“底线 / 事实 / 动作 / 模具”** 严格切分，采用 **通用底座 + 可插拔业务域** 设计——**同一份信息只存一处，彻底消除重复维护**：

```mermaid
flowchart TD
    subgraph CORE["通用底座层"]
        direction LR
        R["rules/<br/>全局底线 · 分级注入"]
        W["skills/ 通用层<br/>workflow · engineering · frontend"]
        T["kb-config · templates · scripts<br/>配置 · 模具 · 质检 · 多IDE同步"]
        R -.->|"约束"| W
        W -.->|"校验"| T
    end

    subgraph KB["知识库层 knowledge"]
        direction TB
        KI["knowledge/INDEX.md<br/>总路由地图（检索第一跳）"]
        KI --> G["glossary.md<br/>术语字典"]
        KI --> B["baseline/<br/>业务域现状基线"]
        KI --> A["adr/<br/>架构与业务判例"]
        KI --> S["specs/<br/>定稿需求蓝图"]
    end

    subgraph EXT["业务拓展与代码真相"]
        direction LR
        D["skills/domains/<br/>可插拔领域操作手册"]
        CG["CodeGraph / 实时源码<br/>类名 · 签名 · 调用链真相"]
        D -->|"实时核对"| CG
    end

    W -->|"先查路由与背景"| KI
    B -.->|"现状事实源"| D
    A -.->|"关键约束源"| D

    classDef core fill:#eff6ff,stroke:#3b82f6,color:#1e3a8a,stroke-width:1.5px
    classDef kb fill:#ecfdf5,stroke:#10b981,color:#064e3b,stroke-width:1.5px
    classDef index fill:#d1fae5,stroke:#059669,color:#064e3b,stroke-width:2px
    classDef ext fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:1.5px
    classDef code fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-width:1.5px

    class R,W,T core
    class G,B,A,S kb
    class KI index
    class D ext
    class CG code
```

### 四块内容边界速查

| 目录 | 一句话定位 | 解决什么问题 | 谁读 / 怎么消费 | 绝不放什么 |
| :--- | :--- | :--- | :--- | :--- |
| **`rules/`** | 📏 **全局底线（交通法规）** | 全项目无条件遵守的“必须/禁止” | 由 `sync_ide.py` 按 `inline / one-line / off` 分级注入常驻规则块 | 具体业务规则、多步骤流程 |
| **`knowledge/`** | 📚 **事实与决策库（百科+判例）** | **“系统现在是什么 + 为什么这么定”** | 人直接当 Wiki 读；AI 按 `knowledge/INDEX.md` 按需精准检索 | 操作步骤、可用 CodeGraph 查到的源码类名/字段表 |
| **`skills/`** | 🎯 **可执行 SOP（作业指导书）** | **“具体怎么做一件事”**（输入、步骤、检查清单） | AI 命中场景按需加载执行；分 `workflow / engineering / frontend / domains` 4 类 | 重复抄写 `baseline/` 里的系统现状全貌 |
| **`templates/`** | 📋 **标准模具（空白表单）** | 统一多人+AI 产出格式与质量自检门槛 | 仅在生成文档时由对应 Skill 加载（日常开发无需手动维护） | 真实业务内容 |

---

## 🔄 全生命周期流转与三层检索

```mermaid
flowchart TD
    START(["新需求进入"]) --> TIER{"任务分级"}

    TIER -->|"L1 轻改动<br/>单文件修复或文案"| L1["查 CodeGraph 直接改<br/>→ 真实验证结束"]
    TIER -->|"L2 常规需求（1-3模块）<br/>L3 复杂需求（跨模块或库表）"| S1["① 三层检索上下文<br/>INDEX.md → Frontmatter → CodeGraph"]

    S1 --> S2["② 设计拷问 kb-grill-spec<br/>L2 精简裁剪（约60行内） / L3 完整澄清 + 知识提案"]
    S2 --> GATE{"人工评审确认 Spec"}
    GATE -->|"需补充修改"| S2
    GATE -->|"status: approved<br/>直接落入 specs 目录"| S3["③ 切片实施 kb-implement<br/>支持整单或按模块认领 + 双维自检与真实验证"]

    S3 --> SIG{"④ 收尾复盘 kb-retro<br/>命中 4 类静态知识信号？"}
    SIG -->|"未命中"| SILENT(["静默结束 · 零打扰"])
    SIG -->|"命中信号"| DIFF["输出 1-3 条最小 Diff<br/>更新 Baseline / ADR / Glossary"]

    DIFF --> APPROVE{"人工确认 Diff"}
    APPROVE -->|"确认通过"| DONE(["prepare_branch 切分支 + 校验通过<br/>→ 随特性分支 PR/MR 合入"])
    DIFF -.->|"同域 ADR 或高频问题满 3 条<br/>且有固定操作步骤"| INCUBATE["联动 skill-creator<br/>孵化领域 Skill"]

    classDef startend fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-width:1.5px
    classDef gate fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:1.5px
    classDef step fill:#eff6ff,stroke:#3b82f6,color:#1e3a8a,stroke-width:1.5px
    classDef kb fill:#ecfdf5,stroke:#10b981,color:#064e3b,stroke-width:1.5px
    classDef fast fill:#f8fafc,stroke:#94a3b8,color:#334155,stroke-width:1.5px

    class START,SILENT,DONE startend
    class TIER,GATE,SIG,APPROVE gate
    class S1,S2,S3 step
    class DIFF,INCUBATE kb
    class L1 fast
```

### 🔍 三层渐进检索（人机通用，防 Token 爆炸）
1. **目录路由层**：先读 [knowledge/INDEX.md](knowledge/INDEX.md) 定位目标业务域对应的 1–3 篇文档；
2. **元数据过滤层**：利用标准 YAML Frontmatter（`domain`、`submodules`、`status`、`tags`）精准筛选生效文档，跳过历史废弃条目；
3. **代码实证层**：推荐通过 CodeGraph（未安装时退化为 `rg` / `grep`）核实实时类名、签名与表结构，不盲信任何静态文档。

---

## 🗂️ 仓库完整目录结构

```text
agent-kb-kit/                            # 可独立平级挂载、作为 Submodule 接入或内置单仓
├── README.md                            # 本文件（快速上手、架构图与多 IDE 接入）
├── INDEX.md                             # 全仓 Rules / Skills / Templates / Knowledge 详细索引
├── CONTRIBUTING.md                      # 维护与贡献指南（定制适配、新业务域接入与 Skill 孵化）
├── kb-config.yaml                       # ⚙️ 项目级声明配置（项目名 / 仓库模式 / 路径前缀 / 分支规范）
├── LICENSE                              # MIT License
├── .gitignore                           # 忽略未定稿 Spec 草稿（knowledge/specs/drafts/*）及临时文件
├── scripts/                             # 🛠️ 零依赖工程脚本
│   ├── init.py                          # 交互式一键初始化向导（生成配置 / 可选清示例 / 配忽略 / 同步 IDE / 质检）
│   ├── prepare_branch.py                # 写入前延迟建分支脚本（探测活跃业务分支，经用户确认后安全切分支）
│   ├── sync_ide.py                      # 多 IDE 一键适配脚本（Antigravity / Codex / dsh / CodeBuddy / Qoder / Claude / Cursor）
│   └── validate_knowledge.py            # 知识库质量自动校验脚本（Frontmatter / 状态 / 索引完整性 / 废弃残留 / 断链）
├── rules/                               # 📏 全局原子规则（13 条，支持 inline / one-line / off 分级注入）
├── skills/                              # 🎯 技能库（按 4 大类分组，支持任意技术栈与业务域扩展）
│   ├── workflow/                        # 通用研发闭环（kb-grill-spec / kb-implement / kb-retro）
│   ├── engineering/                     # 通用工程能力（skill-creator / issue & iteration & tech-design / git / java-mybatis-crud）
│   ├── frontend/                        # 前端规范插槽（按项目自行插拔 Vue / React / TypeScript 等规范）
│   └── domains/                         # 可插拔业务域（内置示例：order-fulfillment-lifecycle，落地时替换）
├── templates/                           # 📋 统一模具（含 Frontmatter 规范、L2/L3 裁剪规则与自检清单）
│   ├── spec.md
│   ├── adr.md
│   ├── baseline.md
│   └── domain-skill.md
└── knowledge/                           # 📚 知识库本体（内置 order-fulfillment 演示域，落地时替换）
    ├── INDEX.md                         # 总路由地图（人机检索第一跳）
    ├── glossary.md                      # [静] 全局专有名词字典
    ├── baseline/                        # [静] 按业务域组织的唯一现状事实源
    ├── adr/                             # [静] 按日期命名的业务/架构决策与约束
    └── specs/                           # [动] 定稿需求蓝图（drafts/ 为未定稿草稿区）
```

---

## 🔌 各 AI 工具适配一览（`scripts/sync_ide.py`）

| AI 工具 | 配置与技能落点 | 同步结果（Skills + 13 条全局 Rules 分级注入） |
| :--- | :---: | :--- |
| **Antigravity + Codex** | `.agents/` + `AGENTS.md` | 一次生成 `.agents/skills.json` + `.agents/skills/<skill>` 相对软链（双端 `/` 与 `$` 命令全量可用），并将 `rules/*.md` 分级汇总进 `AGENTS.md` |
| **DeepSeek Harness (`dsh`)** | `.dsh/skills/` + `AGENTS.md` | 展平相对软链至 `.dsh/skills/` 并汇总规则至 `AGENTS.md`（亦支持直接复用 `.agents/skills/`） |
| **CodeBuddy** | `.codebuddy/settings.json` + `AGENTS.md` | 写入相对路径 `rulesDirs` / `skillsDirs`，并同步 `AGENTS.md` |
| **Qoder / Cursor** | `.qoder/skills/` / `.cursor/skills/` + `AGENTS.md` | 展平相对软链至对应技能目录，并汇总规则至 `AGENTS.md` |
| **Claude Code** | `.claude/skills/` + `CLAUDE.md` | 展平相对软链至 `.claude/skills/`，并汇总规则至 `CLAUDE.md` |

---

## 🔧 按自己项目自定义（3 步去示例、换真业务）

本仓库默认面向 **Java / Spring Boot** 团队开箱即用，同时预留了完整的多技术栈扩展口：
1. **改配置**：按项目实际修改 [kb-config.yaml](kb-config.yaml) 中的目录前缀、主干分支与特性分支命名规范；
2. **删示例、建真域**：删除示例文件 `knowledge/baseline/order-fulfillment.md`、`knowledge/adr/2026-01-15-order-cancel-idempotency.md`、`knowledge/specs/2026-01-20-order-timeout-auto-cancel.md` 与 `skills/domains/order-fulfillment-lifecycle/`，按 `templates/baseline.md` 建立你的第一个业务域基线并在 `knowledge/INDEX.md` 登记；
3. **按栈增删 Rules / Skills**：
   - 非 Java 团队可替换 `skills/engineering/java-mybatis-crud-generator/` 为 Go / Python / TypeScript 脚手架技能，并调整 `rules/verification-before-completion.md` 中的构建测试命令；
   - 前端团队可在 `skills/frontend/` 中放入专属组件、路由与编码规范 Skill；
   - 通过调整各规则 Frontmatter 中的 `metadata.inject: inline | one-line | off` 精确控制常驻规则 Token 占用。

---

## ❓ 常见疑问（FAQ）

<details>
<summary><strong>1. 修复局部缺陷或微调文案，也需要走 <code>kb-grill-spec</code> 编写 Spec 吗？</strong></summary>

不需要。L1 轻改动可直接定位源码修改并完成真实验证；仅 L2 常规功能迭代（≤60 行精简 Spec）与 L3 复杂跨模块/库表改造进入 Spec 与复盘闭环。
</details>

<details>
<summary><strong>2. 如何避免日常开发遗漏为知识库仓建分支或误在主干/游离态提交？</strong></summary>

平时开工无需提前建分支；仅当设计定稿或开发收尾确认需落盘 Spec / ADR / Baseline / Skill 时，由 AI 自动执行 `python3 scripts/prepare_branch.py --detect` 从活跃业务子模块探测推荐分支名，提示你确认（或自行调整）后再自动切出同名特性分支，推送后即可随业务 PR/MR 一并合并。
</details>

<details>
<summary><strong>3. 本地 Python 环境未安装 <code>PyYAML</code>，脚本能否正常运行？</strong></summary>

可以。`scripts/sync_ide.py`、`scripts/validate_knowledge.py`、`scripts/prepare_branch.py`、`validate_skill.py` 与 `validate_rule.py` 均内置零第三方依赖解析器；若环境已安装 `PyYAML` 则优先使用。
</details>

---

## 🧭 延伸导航

- 📑 全仓索引与场景速查：[INDEX.md](./INDEX.md)
- 🗺️ 知识库总路由地图：[knowledge/INDEX.md](./knowledge/INDEX.md)
- 🤝 贡献维护与领域 Skill 孵化指南：[CONTRIBUTING.md](./CONTRIBUTING.md)
- 📄 开源协议：[MIT License](./LICENSE)
