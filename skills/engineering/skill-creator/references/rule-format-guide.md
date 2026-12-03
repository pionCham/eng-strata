# Rule 格式规范与编写指南

## Rule vs Skill 判断

| 维度 | Rule | Skill（流程型） | Skill（参考型） |
|------|------|-----------------|-----------------|
| 本质 | 约束（不可违反） | 指引（如何做） | 知识/命令速查 |
| 核心词 | 必须/禁止/只允许/不允许 | 如何/步骤/流程/方法 | 什么/命令/配置 |
| 大小 | 通常 < 500 字 | 建议 < 5KB | 建议 < 5KB |
| 依赖 | 规则间独立，不应存在依赖 | 可引用其他 Skill | 可引用其他 Skill |
| 作用范围 | 全局生效 | 有触发条件 | 按需查用 |

**伪装成规则的 Skill**：如果一个"规则"需要3句话以上才能说明白，它实际上是 Skill。例如"编码规范"包含大量步骤指引，应归为 Skill。

## 标准格式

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

## Frontmatter 字段说明

| 字段 | 必选 | 说明 |
|------|------|------|
| name | 是 | 规则标识，全小写连字符格式，如 `no-direct-master-commit` |
| description | 是 | 一句话约束内容，10-200 字符 |
| metadata.version | 是 | 语义化版本号 |
| metadata.severity | 是 | `mandatory`（强制，违反即错误）或 `recommended`（建议，可按场景变通） |
| metadata.tags | 是 | 场景标签列表，便于检索和索引 |

## 补充说明的三个子模式

### 执行格式

当规则要求按照特定格式操作时使用。

示例：
```markdown
### 执行格式
确认格式：
⚠️ **二次确认** | 当前分支: master | 即将执行: `<git命令>` | 是否继续？
```

### 例外情况

当存在合理场景可以不遵守规则时使用。例外应尽可能窄。

示例：
```markdown
### 例外情况
仅在用户明确要求跳过时才可跳过确认。
```

### 边界澄清

当规则的适用范围容易产生歧义时使用，防止误判。

示例：
```markdown
### 边界澄清
仅在专有名词、技术术语、代码标识符等场景下使用英文，其余均使用中文。
```

## 编写约束

1. **原子性**：每条 Rule 只表达一个约束。如果一个 Rule 包含"必须A且必须B"，应拆分为两条 Rule
2. **独立性**：规则之间不应存在触发依赖，每条 Rule 必须独立可执行；但允许逻辑关联（多条 Rule 共同约束同一场景）
3. **无歧义**：约束词开头（必须/禁止/只允许/不允许），避免模糊表述如"应该""尽量""建议"
4. **轻量优先**：一句话能说清的 Rule 不需要任何补充说明

## 严重程度与常驻注入分层

| severity | 含义 | AI 行为 |
|----------|------|---------|
| mandatory | 强制规则，违反即错误 | 必须阻止违反行为，不可跳过 |
| recommended | 建议规则，推荐但可变通 | 提醒用户，用户确认后可跳过 |

可选 `metadata.inject` 字段控制 `sync_ide.py` 同步进常驻 `AGENTS.md` 的方式（严格控制常驻信噪比）：

| inject | 含义 | 准入标准 |
|--------|------|----------|
| `inline`（默认） | 独立成节内联正文（自动剥离教学型代码块）或摘要+外链 | **仅限项目特有、删掉后强模型仍会踩坑的硬红线**（如分支门禁、Maven 跳单测陷阱、目录落点） |
| `one-line` | 汇总至「通用编码与协作底线」清单，每条占 1 行 | 通用强制编码/协作底线（如入参校验、禁硬编码密钥、禁占位符） |
| `off` | 不注入常驻 `AGENTS.md`，仅保留在 `rules/` 供按需查阅 | `recommended` 建议型通用编码习惯 |

## 命名规范

- 全小写，连字符分隔：`no-direct-master-commit`
- 格式：`{动作}-{对象}-{限定}` 或 `{对象}-{限定}`
- 避免无意义词汇：`rule-`、`check-`、`ensure-` 前缀是冗余的

```yaml
# ✅ 好的命名
no-direct-master-commit
skill-preference
chinese-primary

# ❌ 差的命名
rule-no-master-commit    # 冗余的 rule- 前缀
check-skill-preference   # 冗余的 check- 前缀
git-rule                 # 太笼统
```

## 文件组织

所有 Rule 文件平铺在 `rules/` 目录下，通过 `tags` 字段标注场景标签，`INDEX.md` 维护索引。

```
rules/
├── chinese-primary.md
├── error-handling-first.md
├── input-validation.md
├── minimal-edit.md
├── no-direct-master-commit.md
├── no-hardcoded-secrets.md
├── no-placeholder-code.md
├── skill-declaration.md
└── skill-preference.md
```

文件名即 Rule 的 name，场景标签在 frontmatter 的 `tags` 字段中声明。

## 与 Skill 的协作

- Rule 可以约束 Skill 的行为（如"优先使用项目技能"这条 Rule 会影响 Skill 的选择逻辑）
- Skill 不应重复 Rule 的内容，而是引用 Rule
- 当 Skill 的某个步骤涉及约束时，在注意事项中引用对应 Rule

```markdown
## 注意事项
- 遵守 `rules/no-direct-master-commit` 规则
```
