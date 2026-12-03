---
name: kb-retro
description: 优化知识库与技能体系的收尾复盘流程。基于需求对话纠偏、代码变更与验证暴露的隐性问题，按 4 类信号提议最小静态知识 Diff，无信号静默结束，达门槛时联动 skill-creator 孵化新领域 Skill。
metadata:
  version: "1.3.0"
  skill_type: "procedural"
  tags: ["复盘", "知识库维护", "ADR", "技能孵化", "持续改进"]
---

# 需求收尾复盘与知识库进化

将需求中踩过的坑、人工纠偏与架构裁决低成本沉淀为团队复利资产，并在达门槛时孵化新领域 Skill（Spec 定稿时已直接入 `knowledge/specs/`，本阶段不做 Spec 二次状态变更或归档搬移）。

## 触发条件

- **模式一（单需求收尾）**：由 `kb-implement` 结束前自动衔接，或用户主动发起复盘
- **模式二（领域 Skill 孵化）**：某业务域的 ADR 或高频边界问题达到孵化门槛
- **模式三（定期 / 发版前巡检）**：发版前或双周例行清理过期规则与知识漂移

## 核心原则

1. **信号驱动、零打扰**：未命中 4 类静态知识信号时直接静默结束，不强行产出文档，也不对已入库的 Spec 做二次改状态。
2. **三不写原则**：不抄写 CodeGraph / 源码可直接查到的类名与方法签名；不把一次性需求细节塞进静态知识库；不写泛泛空洞的描述。
3. **AI 起草、人工确认**：单次收尾最多提议 **1–3 条**静态知识最小 Diff（`[新增 / 修改 / 废弃]`），**未经用户明确同意不写入、不 `git push`**。
4. **冲突必清理**：新决议推翻旧 ADR 或基线时，同步将旧 ADR 的 Frontmatter 更新为 `status: superseded` 与 `superseded_by: <新文件名>`，从 `knowledge/INDEX.md` 生效表中移除并刷新 `baseline/`。

## 输入输出

| 项 | 说明 |
| --- | --- |
| **输入** | 本次 Spec、代码 `git diff`、对话纠偏与测试/环境问题记录（巡检模式为近期 Specs 与提交） |
| **输出** | 0–3 条知识库最小 Diff、领域 Skill 孵化提案（达门槛时）或巡检清理清单 |

## 工作流程

### 模式一：单需求收尾对账

1. **4 类静态知识信号扫描**：对照对话、Spec 与 `git diff`，判断是否命中任一信号：
   - **人工纠偏**：用户明确纠正了 AI 的业务理解、边界或实现；
   - **隐性工程陷阱**：遇到构建、测试、配置或框架层面的隐性问题；
   - **契约/约束变更**：新增跨需求长期约束，或推翻既有 ADR / Baseline；
   - **术语歧义**：出现易误解的业务专有名词。
2. **无信号静默结束**：均未命中时，直接回复“本次未命中知识更新信号，无需更新知识库”，不再触发知识库仓库改动。
3. **输出最小 Diff 提案**：命中时先检索既有文档防重复与冲突，再按归属输出 **1–3 条最小 Diff**：
   - 术语 → `knowledge/glossary.md`
   - 约束/权衡 → `knowledge/adr/YYYY-MM-DD-<topic>.md`（套用 `templates/adr.md`）
   - 模块全貌 → `knowledge/baseline/<domain>.md`（套用 `templates/baseline.md`）
   - 领域操作盲区 → 增量补充对应 `skills/domains/<skill-name>/references/`
   - 全仓通用底线 → 提议新增/修订 `rules/`（保持原子性）
4. **延迟切分支、落盘与自动校验**：用户确认 Diff 后，若知识库仓库处于 `detached HEAD`、`main`、`master` 或 `develop`，先运行 `python3 scripts/prepare_branch.py --detect` 探测活跃业务分支名，经用户确认或调整后执行 `python3 scripts/prepare_branch.py --branch <分支名>`；随后写入变更并同步维护 `knowledge/INDEX.md`。最后**必须**运行 `python3 scripts/validate_knowledge.py`（若改动 `rules/` 或 `skills/` 同步运行 `validate_rule.py` / `validate_skill.py` 并更新根 `INDEX.md`）。

### 模式二：领域 Skill 漏斗孵化

1. **门槛检测**：有知识库不一定建 Skill；仅当同一业务域同时满足 **① 累积 ≥ 3 条相关 ADR 或 ≥ 3 次跨需求边界/流程问题；② 存在高频易错的标准化操作或审查清单、不宜放全局 Rule** 时，弹出“领域 Skill 孵化提案”。
2. **联动生成与校验**：用户同意后，先按模式一步骤 4 执行 `prepare_branch.py` 切好特性分支，再调用 `skill-creator` 并参考 `templates/domain-skill.md`：只沉淀操作步骤、扩展清单与审查边界（背景现状直接链接 `knowledge/baseline/`，零重复），生成 `skills/domains/<domain-purpose>/SKILL.md`（< 5KB）及 `references/`，更新 `INDEX.md` 与 `knowledge/INDEX.md`，最后运行 `python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/domains/<domain-purpose>` 确保 0 错误并交用户终审。

### 模式三：定期 / 发版前知识巡检

1. 扫描近期 `knowledge/specs/` 需求快照与提交，对比 `knowledge/baseline/`、`knowledge/adr/`、`rules/` 及工作区 `AGENTS.md` / `CLAUDE.md`。
2. 识别过期/冲突 ADR、过时基线、冗余表述与未同步规则，输出精简清理 Diff 供确认。

## 关联技能

- `skill-creator` — 孵化新领域 Skill 或新增 Rule 时联动的创建与校验技能
- `kb-grill-spec` / `kb-implement` — 上游设计与实施技能
