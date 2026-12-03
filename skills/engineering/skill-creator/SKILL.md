---
name: skill-creator
description: 创建与校验 Skill 和 Rule。用于判断知识应沉淀为 Skill 还是 Rule、创建和校验结构、拆分复杂需求为原子技能/规则、优化命名与描述。遵循单一职责和简洁清晰原则。
metadata:
  version: "3.1.0"
  skill_type: "procedural"
  tags: ["技能创建", "规则创建", "质量校验", "单一职责", "原子拆分"]
  paths:
    skills_root: "skills/"
    rules_root: "rules/"
    index_file: "INDEX.md"
---

# Skill & Rule 创建与校验

## 触发条件

- 创建新的 Skill 或 Rule
- 评审现有 Skill/Rule 的质量和聚焦度
- 将复杂需求拆分为多个原子 Skill 或 Rule
- 优化 Skill/Rule 的命名、描述和结构
- 判断某个知识应沉淀为 Skill 还是 Rule

## 输入

- **知识描述**（必需）：要沉淀的知识内容、踩坑经验或可复用模式
- **类型判断**（可选）：明确指定创建 Skill 或 Rule，未指定则由决策树自动判断
- **现有 Skill/Rule 列表**（可选）：用于检查重叠和确定命名

---

## 核心原则

### 原则1：先判断类型

**知识沉淀前先判断是 Rule 还是 Skill**

```
发现可沉淀的知识
    │
    ├─ 是一条约束？"必须/禁止/只允许/不允许"
    │   │
    │   ├─ 一句话说清？──→ Rule
    │   │   示例："master 分支禁止直接提交"
    │   │
    │   └─ 需要3句话以上才能说明白？──→ Skill（伪装成规则的 Skill）
    │       示例："编码规范"包含大量步骤指引，应归为 Skill
    │
    └─ 是一套流程？"如何做/步骤/方法/指引"
        │
        └─ Skill
            示例："如何接入新的 AI 后端模型"
```

**快速判断口诀**：全仓通用约束 → Rule；专题决策与权衡 → `knowledge/adr/`；业务域现状全貌 → `knowledge/baseline/`；标准化操作指引 → Skill。

### 原则1.5：区分 Skill 子类型

**Skill 分为两种子类型，必需章节不同：**

| 类型 | 特征 | 必需章节 | 示例 |
|------|------|---------|------|
| **流程型** | 有触发条件、核心原则、步骤流程 | 触发条件、核心原则、输入、工作流程 | issue-analysis, order-fulfillment-lifecycle |
| **参考型** | 纯知识/命令速查，按需查用 | 概述（What/When）、内容索引 | cli-cheatsheet（示例） |

**判断方法**：
- Skill 需要 AI 按步骤执行 → 流程型
- Skill 只是供 AI 按需查阅的参考手册 → 参考型

详细指南：`references/rule-format-guide.md`、`references/skill-structure-guide.md`

### 原则2：单一职责

**每个 Skill/Rule 只解决一个具体问题**

- Skill：Skill 应聚焦一个核心场景，涉及多种技术栈时需评估是否可拆分
- Rule：每条 Rule 只表达一个约束（原子性），规则之间不应存在触发依赖（Rule A 被满足不应成为 Rule B 的前提），但允许逻辑关联

```
❌ 错误：full-stack-dev（范围太广）
   涵盖前端、后端、数据库、部署...

✅ 正确：
   - vue-component-dev（Vue组件开发）
   - spring-boot-api-dev（Spring Boot API开发）
   - mysql-schema-design（MySQL表结构设计）
```

### 原则3：简洁清晰

**避免过度消耗上下文**

- **聚焦核心**：只包含必要的触发条件、输入参数和工作流程
- **删除冗余**：移除重复示例、过度解释和无关细节
- **控制大小**：Skill 的 `SKILL.md` 建议不超过 5KB，token 消耗控制在 2000 以内；Rule 天然轻量，通常不超过 500 字

```
❌ 过度复杂（10KB+，5000+ tokens）
   - 10+个示例场景、冗余背景说明、过多参考文档

✅ 简洁清晰（3-5KB，1000-2000 tokens）
   - 核心触发条件、关键输入输出、2-3个代表性示例
```

详细范围定义参见：`references/scope-definition.md`

---

## 工作流程

### 步骤 1：判断是 Rule 还是 Skill

基于核心原则1的决策树判断知识类型。

**Rule 的特征**：一句话约束、用"必须/禁止/只允许"开头、全局生效
**Skill 的特征**：过程式指引、需要步骤和流程、有触发条件

详细指南：`references/rule-format-guide.md`

- 如果是 Rule → 跳到步骤 R1
- 如果是 Skill → 继续步骤 2

---

### Skill 创建流程

### 步骤 2：定义 Skill 范围

确定 Skill 的技术边界、场景边界和产出边界。

**检查清单**：
- 是否只涉及一种技术栈？
- 产出物是否是同一类型？
- 是否需要切换不同领域知识？

详细指南：`references/scope-definition.md`

### 步骤 3：设计输入输出

定义明确的输入参数和输出产物。

**必需定义**：
- 必需输入（框架、类型、功能列表）
- 可选输入（样式、状态管理等）
- 输出产物清单

详细指南：`references/input-output-patterns.md`

### 步骤 4：保持功能单一

检查是否需要拆分为多个原子 Skills。

**拆分信号**：
- 涉及多种技术栈
- 适用于 3+ 种场景
- 内部有明显分支逻辑

详细指南：`references/responsibility-and-splitting.md`

### 步骤 5：确定命名和描述

使用清晰的命名和描述规范。

**命名格式**：`{technology}-{specific-purpose}`

```yaml
# ✅ 好的命名
vue3-composition-api-guide
react-form-validation
mysql-index-optimization

# ❌ 差的命名
vue-guide
frontend-dev
web-development
```

详细指南：`references/naming-conventions.md`

### 步骤 6：编写 `SKILL.md`

按照标准结构编写文档，保持简洁（统一使用大写文件名 `SKILL.md`，兼容 Linux 大小写敏感与各 AI 工具自动发现）。先确定 Skill 子类型（流程型/参考型），再套用对应模板。

**流程型 Skill 标准结构**：
- Frontmatter（name, description, metadata 含 skill_type: "procedural"）
- 触发条件
- 核心原则
- 输入（可与输出合并为"输入输出"）
- 工作流程
- 详细参考（按需加载）

**参考型 Skill 标准结构**：
- Frontmatter（name, description, metadata 含 skill_type: "reference"）
- 概述（What：涵盖内容、When：何时查用）
- 内容索引（章节目录或分类命令表）

详细指南：`references/skill-structure-guide.md`

### 步骤 7：检查修改影响范围

在修改现有 Skill 时，检查是否影响其他文件。

**检查项**：
- 其他 Skills 是否引用了本 Skill？
- 是否修改了 name/description（需要更新所有引用）？

```bash
grep -rn "<skill-name>" skills/ INDEX.md knowledge/INDEX.md
```

完整指南：`references/impact-assessment.md`

### 步骤 8：运行自动校验

必须运行校验脚本检查质量。

```bash
python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/<category>/<skill-name>
```

---

### Rule 创建流程

### 步骤 R1：编写 Rule

按照标准结构编写规则文件。

**标准结构**：
- Frontmatter（name, description, metadata 含 severity）
- 规则内容（用约束词开头）
- 补充说明（按需选用：执行格式、例外情况、边界澄清）

```markdown
---
name: {rule-name}
description: {一句话约束内容}
metadata:
  version: "1.0.0"
  severity: "mandatory"       # mandatory（强制）| recommended（建议）
  tags: ["{tag1}", "{tag2}"]
---

# {规则标题}

## 规则内容

{核心约束，必须用约束词开头：必须/禁止/只允许/不允许}

## 补充说明（按需选用以下子模式）

### 执行格式
{规则要求的具体格式或模板}

### 例外情况
{什么条件下可以不遵守此规则}

### 边界澄清
{规则的适用边界，防止误判}
```

详细指南：`references/rule-format-guide.md`

### 步骤 R2：运行自动校验

```bash
python3 skills/engineering/skill-creator/scripts/validate_rule.py rules/<rule-name>.md
```

---

## 快速检查清单

### 创建前

```
□ 是否可以用一句话判断是 Rule 还是 Skill？
  - 约束型（必须/禁止）→ Rule
  - 指引型（如何做/步骤）→ Skill
□ Skill 是流程型还是参考型？
  - 需要 AI 按步骤执行 → 流程型
  - 供 AI 按需查阅 → 参考型
□ 是否只解决一个具体问题？
□ 是否与现有 Skill/Rule 有重叠？
```

### Skill 编写时

**流程型**：
```
□ Frontmatter 是否完整？（name, description, skill_type）
□ 核心原则是否清晰？（如何思考，而不只是做什么）
□ 触发条件是否具体？
□ 输入参数是否明确？（可与输出合并）
□ 工作流程是否可执行？
```

**参考型**：
```
□ Frontmatter 是否完整？（name, description, skill_type）
□ 概述是否清晰？（What + When）
□ 内容是否按使用场景组织？
```

### Rule 编写时

```
□ Frontmatter 是否完整？（name, description, metadata 含 severity）
□ 规则内容是否用约束词开头？（必须/禁止/只允许/不允许）
□ 是否只有一条核心约束？（原子性）
□ 补充说明是否按需使用了标准子模式？
```

### 完成后

```
□ Skill 总大小是否合理？（< 5KB）
□ Rule 是否一句话能说清核心约束？
□ 是否运行了校验脚本？
```

---

## 自动校验

**在修改或新增 Skill/Rule 后，必须运行校验脚本：**

```bash
# 验证单个 Skill
python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/<category>/<skill-name>

# 验证单个 Rule
python3 skills/engineering/skill-creator/scripts/validate_rule.py rules/<rule-name>.md

# 批量检查所有 Skills / Rules / 知识库
python3 skills/engineering/skill-creator/scripts/validate_skill.py --all skills/
python3 skills/engineering/skill-creator/scripts/validate_rule.py --all rules/
python3 scripts/validate_knowledge.py
```

**注意事项**：
- ❌ 错误信息必须修复
- ⚠️ 警告信息建议处理
- ✅ 建议在 Git pre-commit hook 中集成校验脚本

---

## 常见错误

| 错误类型 | 错误示例 | 纠正方案 |
|---------|---------|---------|
| 类型误判 | 把约束写成了 Skill | 约束型→Rule，指引型→Skill |
| 子类型误用 | 参考型 Skill 硬套流程模板 | 参考型用概述+内容索引，不写触发条件/工作流程 |
| 范围过广 | `web-development` | 拆分为原子 Skills |
| 描述模糊 | "A skill for coding" | 明确技术+场景+产出 |
| 功能混杂 | 既写 API 又写前端 | 拆分为两个独立 Skills |
| 文档过长 | `SKILL.md` 10KB+ | 移到 references/ 目录 |
| 命名不清 | `my-skill` | 使用技术-用途格式 |
| Rule 非原子 | 一条规则包含多个约束 | 拆分为多条独立 Rule |
| Rule 有触发依赖 | Rule A 满足后触发 Rule B | 每条 Rule 必须独立可执行 |

完整示例和规范参见：`references/` 目录

---

## 参考资料

- `references/rule-format-guide.md` - Rule 格式规范与编写指南
- `references/scope-definition.md` - 范围定义指南
- `references/input-output-patterns.md` - 输入输出规范
- `references/responsibility-and-splitting.md` - 单一职责与复杂功能拆分
- `references/naming-conventions.md` - 命名和描述规范
- `references/skill-structure-guide.md` - 目录结构和文件组织
- `references/impact-assessment.md` - 修改影响评估指南

---

**约束型→Rule，指引型→Skill（流程型/参考型）；聚焦、精确、单一职责、简洁清晰是高质量 Skill/Rule 的核心！**
