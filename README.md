# EngStrata

**AI 工程知识库与分级研发技能底座** —— 沉淀跨模块业务术语、现状基线、架构决策（ADR）与定稿 Spec，通过分级规则注入与三段式工作流，让 AI 编程工具在复杂存量项目中稳定产出。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776ab.svg)](scripts/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](scripts/)
[![AI IDEs](https://img.shields.io/badge/AI%20Tools-7%20Supported-orange.svg)](#支持的-ai-工具)

---

## 核心特性

- **四层职责零重复**：严格切分 `rules/`（全局底线）、`knowledge/`（现状与决策）、`skills/`（可执行 SOP）、`templates/`（文档模板），同一份信息只维护一处。
- **分级研发闭环**：L1 轻改动直接定位修复并验证；L2 / L3 走 `strata-grill-spec` → `strata-implement` → `strata-retro` 闭环，无长期知识信号时复盘静默跳过，无需叠装其他流程框架。
- **规则分级注入**：支持 `inline / one-line / off` 三级注入策略，自动编译为紧凑的 `AGENTS.md` / `CLAUDE.md` 受控区块，兼顾强制底线与上下文预算。
- **零依赖、多工具适配**：纯 Python 标准库实现一键初始化、多 IDE 同步与知识库质检，原生支持 7 款主流 AI 编程工具，支持按项目插拔自定义工程与前端技能。

---

## 🚀 快速开始

> **环境要求**：Git 2.20+、Python 3.8+（零第三方依赖，已装 `PyYAML` 时优先使用）。推荐配合 CodeGraph 与 `ripgrep` 使用，缺失时自动降级为 `grep`。

### 1. 克隆并运行一键初始化向导

在你的工作区根目录克隆本仓库并运行交互式向导（自动生成 `strata.yaml`、可选清理示例域、配置 `.git/info/exclude`、同步 IDE 配置并执行首次质检；追加 `--dry-run` 可预览）：

```bash
git clone https://github.com/PionCham/eng-strata.git eng-strata
python3 eng-strata/scripts/init.py
```

<details>
<summary>支持两种工作区目录形态（multi-repo / single-repo）</summary>

```text
# 模式 A：多仓/父仓平级挂载（默认 multi-repo）      # 模式 B：单仓直接内置（single-repo）
your-workspace/          # IDE 打开此根目录          your-project/            # IDE 打开此根目录
├── backend/             # 后端服务模块              ├── src/
├── frontend/            # 前端模块                  ├── eng-strata/      # 克隆或子目录放在此处
├── eng-strata/          # 克隆本仓库到此处          ├── AGENTS.md        # 初始化向导自动生成
├── AGENTS.md            # 初始化向导自动生成        └── .agents/         # 初始化向导自动生成
└── .agents/             # 初始化向导自动生成
```

</details>

### 2. 切换 AI 工具、开发范围或日常更新（按需）

日常可随时切换目标 IDE、本机默认开发范围（`backend | frontend | fullstack`），或一键拉取团队最新知识与技能更新：

```bash
# 同步指定 IDE（支持 antigravity | codex | dsh | claude | cursor | qoder | codebuddy）
python3 eng-strata/scripts/sync_ide.py --ide antigravity --scope backend

# 仅切换默认开发范围（不重跑软链；单次对话也可口头临时覆盖）
python3 eng-strata/scripts/sync_ide.py --scope fullstack

# 日常一键更新：自动 git pull --ff-only + 展示本次变更摘要 + 按需自动刷新本地配置
python3 eng-strata/scripts/sync_ide.py --update

# 单仓直接在本仓根目录体验时，显式传入 --target .
python3 scripts/sync_ide.py --ide antigravity --target . --scope fullstack
```

- **日常更新与重跑时机**：
  - 推荐直接运行 `python3 eng-strata/scripts/sync_ide.py --update`（加 `--dry-run` 可先预览远端差异而不拉取），脚本会自动判断本次拉取是否需要重建配置，并自动沿用本机已接入的 IDE 与 `--scope`；
  - 若自行执行 `git pull`：**仅更新 `knowledge/` 文档或修改已有 Skill 正文（`SKILL.md` / `references/`）时，通过软链实时生效，无需重跑同步**；仅当**新增/删除/重命名/废弃 Skill** 或 **增删改 `rules/*.md`** 后，需重跑一次 `sync_ide.py` 刷新软链或重新编译 `AGENTS.md` / `CLAUDE.md`。

<details>
<summary>同步完成后会生成什么？（30 秒验收）</summary>

以 `--ide antigravity --scope fullstack` 为例，会在工作区根目录生成：
- `.agents/skills.json` 与 `.agents/skills/<skill>` 相对路径软链（10 个内置 Skill）
- `AGENTS.md` 中的 `<!-- ENG_STRATA_RULES_START -->` 受控区块（13 条规则按 `inline 7 / one-line 5 / off 1` 编译写入）

在 IDE 对话中输入 `/strata` 即可唤出 `strata-grill-spec`、`strata-implement`、`strata-retro`。

</details>

### 3. 按场景发起对话

| 场景 | 推荐指令 | 预期行为 |
| :--- | :--- | :--- |
| **L1 轻改动**（单文件修复 / 文案） | `帮我定位并修复 xxx，完成后运行定向单测` | 跳过重流程，核对源码修改并执行真实验证门禁 |
| **L2 常规需求**（1–3 模块迭代） | `/strata-grill-spec 梳理需求（L2 精简模式）：<粘贴需求>` | 查 `knowledge/INDEX.md` → 1–2 轮收敛精简 Spec（≤60 行）→ 确认后进入实施与复盘 |
| **L3 复杂需求**（跨模块 / 改库表） | `/strata-grill-spec 梳理需求：<粘贴需求或 PRD>` | 三层检索 + 跨边界核查 → 聚焦澄清 → 输出完整 Spec 与知识提案 |
| **编码实施**（L2 / L3） | `/strata-implement 按 knowledge/specs/<文件名>.md 实施` | 校验 Spec 与模块白名单 → 切片实现 → 双维审校 + 真实验证 → 衔接复盘 |
| **接手陌生模块** | `先读 knowledge/INDEX.md，梳理 order-fulfillment 的职责边界和关键约束` | 按三层检索精准加载 Baseline 与生效 ADR，快速建立全局认知 |

> 💡 落地到你自己的项目时，如何去示例、接入新业务域与维护知识库，见 [落地与定制指南 (GUIDE.md)](GUIDE.md)。

---

## 核心设计

### 四层职责边界

| 目录 | 定位 | 谁来消费 | 绝不放什么 |
| :--- | :--- | :--- | :--- |
| [`rules/`](rules/) | 全局底线（无条件遵守的“必须/禁止”） | `sync_ide.py` 按 `inline / one-line / off` 分级注入常驻规则块 | 具体业务规则、多步骤流程 |
| [`knowledge/`](knowledge/) | 事实与决策库（系统现状 + 历史判例） | 人当 Wiki 读；AI 从 `knowledge/INDEX.md` 按需检索 | 操作步骤、可直接查源码的类名/全表字段 |
| [`skills/`](skills/) | 可执行 SOP（输入、步骤、检查清单） | AI 命中场景按需加载，分 `workflow / engineering / frontend / domains` 4 类 | 重复抄写 `baseline/` 中的系统现状全貌 |
| [`templates/`](templates/) | 文档模具（Frontmatter 规范与自检项） | 生成 Spec / ADR / Baseline / 领域 Skill 时由 Skill 加载 | 真实业务内容 |

### 分级闭环与三层检索

```text
L1 轻改动（单文件修复/文案） ──▶ 查 CodeGraph（或源码）直接改 ──▶ 真实验证结束
L2 常规需求（1–3 模块迭代）  ──▶ 三层检索 ──▶ strata-grill-spec（精简 ≤60 行）──▶ strata-implement ──▶ strata-retro
L3 复杂/跨模块/改库表需求    ──▶ 三层检索 ──▶ strata-grill-spec（完整 Spec） ──▶ 人工确认 ──▶ strata-implement ──▶ strata-retro
```

**三层渐进检索**（防上下文爆炸）：① 先查 [knowledge/INDEX.md](knowledge/INDEX.md) 锁定 1–3 篇相关文档 → ② 按 YAML Frontmatter（`domain`、`submodules`、`status`、`tags`）过滤生效条目 → ③ 用 CodeGraph（或 `rg` / `grep`）核实实时类名、签名与表结构，不盲信静态文档。

<details>
<summary>查看仓库完整目录结构</summary>

```text
eng-strata/
├── README.md                  # 项目概览与快速开始
├── GUIDE.md                   # 落地定制、业务域接入、日常维护与领域 Skill 孵化
├── INDEX.md                   # 全仓 Rules / Skills / Templates / Scripts 资源索引
├── CONTRIBUTING.md            # 开源贡献规范与提交前自动校验
├── strata.yaml                # 项目级配置（项目名 / 仓库模式 / 路径前缀 / 分支规范）
├── scripts/                   # 零依赖工程脚本（init / sync_ide / prepare_branch / validate_knowledge）
├── rules/                     # 13 条全局原子规则（支持 inline / one-line / off 分级注入）
├── skills/
│   ├── workflow/              # 研发闭环（strata-grill-spec / strata-implement / strata-retro）
│   ├── engineering/           # 通用工程能力（skill-creator / issue & iteration & tech-design / git / java-mybatis-crud）
│   ├── frontend/              # 前端规范插槽（按项目自行插拔 Vue / React / TS 等技能）
│   └── domains/               # 可插拔业务域操作手册（内置示例：order-fulfillment-lifecycle）
├── templates/                 # spec / adr / baseline / domain-skill 统一模具
└── knowledge/                 # 知识库本体（INDEX / glossary / baseline / adr / specs）
```

</details>

---

## 支持的 AI 工具

所有配置与技能软链均由 [`scripts/sync_ide.py`](scripts/sync_ide.py) 使用相对路径一键生成：

| AI 工具 | 生成落点 | 同步内容 |
| :--- | :--- | :--- |
| **Antigravity / Codex** | `.agents/` + `AGENTS.md` | `.agents/skills.json` + `.agents/skills/` 软链（`/` 与 `$` 全量可用）+ 分级规则块 |
| **DeepSeek Harness (`dsh`)** | `.dsh/skills/` + `AGENTS.md` | 展平相对软链（亦支持直接复用 `.agents/skills/`）+ 分级规则块 |
| **Claude Code** | `.claude/skills/` + `CLAUDE.md` | 展平相对软链 + 分级规则块写入 `CLAUDE.md` |
| **Cursor / Qoder** | `.cursor/skills/` / `.qoder/skills/` + `AGENTS.md` | 展平相对软链 + 分级规则块 |
| **CodeBuddy** | `.codebuddy/settings.json` + `AGENTS.md` | 写入相对路径 `rulesDirs` / `skillsDirs` + 分级规则块 |

---

## FAQ

<details>
<summary><strong>1. 修一个小 Bug 或改文案，也要写 Spec 吗？</strong></summary>

不需要。L1 轻改动直接定位源码修改并完成真实验证即可；仅 L2 常规迭代（≤60 行精简 Spec）与 L3 复杂跨模块/库表改造进入 Spec 与复盘闭环。
</details>

<details>
<summary><strong>2. 如何避免日常开发遗漏为知识库建分支，或误在主干直接提交？</strong></summary>

平时开工无需提前建分支。仅在设计定稿或开发收尾确认需落盘知识库改动时，由 AI 执行 `python3 scripts/prepare_branch.py --detect` 从活跃业务子模块探测推荐分支名，经你确认后再安全切出特性分支，随业务 PR/MR 一并合入。
</details>

<details>
<summary><strong>3. 本地没有安装 <code>PyYAML</code>，脚本能正常运行吗？</strong></summary>

可以。`scripts/` 及校验脚本均内置零第三方依赖解析器；若本机已安装 `PyYAML` 则自动优先使用。
</details>

---

## 🧭 文档导航

- [GUIDE.md](GUIDE.md) — 适配自己项目、接入新业务域、日常维护与领域 Skill 孵化
- [INDEX.md](INDEX.md) — 全仓 Rules、Skills、Templates 与 Scripts 资源索引
- [knowledge/INDEX.md](knowledge/INDEX.md) — 知识库总路由地图（内置 `order-fulfillment` 示例域）
- [CONTRIBUTING.md](CONTRIBUTING.md) — 开源贡献规范、Skill/Rule 编写约定与提交前校验
- [LICENSE](LICENSE) — MIT License
