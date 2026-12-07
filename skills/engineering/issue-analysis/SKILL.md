---
name: issue-analysis
description: 解析需求 Issue（GitHub / GitLab / Jira / PRD）并提取结构化需求边界、用户故事、验收标准与影响面评估。可作为 strata-grill-spec 的前置解析子能力或独立执行需求评估。
metadata:
  version: "1.3.0"
  skill_type: "procedural"
  category: "engineering/requirements"
  tags: ["需求分析", "Issue解析", "用户故事", "影响分析", "工时估算"]
---

# Issue 需求分析

## 触发条件

- 来自 Issue / PRD 的 L2/L3 需求进入 `strata-grill-spec` 前置调研阶段，需提取背景、范围与 AC
- 需求评审或排期前，需单独对 Issue 做标准化拆解、影响评估与工时估算

## 核心原则

1. **闭环内收敛至单份 Spec**：配合 `strata-grill-spec` 使用时，提取出的痛点背景、交付范围、Non-Goals、影响模块与可验证 AC **直接合入单份需求 Spec**（`knowledge/specs/drafts/`），不额外在 `.docs/issue/` 下重复生成独立分析文档。
2. **先核源码再标待确认**：结合 `knowledge/INDEX.md` 与 CodeGraph（或源码）核实受影响模块，Issue 中缺失或矛盾的信息显式标注 `[待确认]` 供拷问收敛。
3. **验收标准可验证**：正常、异常与存量兼容边界均须转化为可勾选验证的具体条件。

## 输入

**必需**：
- Issue / 需求单标题和描述
- Issue 类型：需求类（功能新增/体验改善）或 Bug 类

**可选**：
- 关联 Issue 链接
- 类似功能的历史工时数据
- 技术约束条件

## 工作流程

### 步骤 1：解析需求 Issue

按 Issue 模板提取结构化信息。

**需求类解析字段**：需求背景、需求描述、原型及 UI、测试物料清单、影响的功能点

**Bug 类解析字段**：概要描述、复现步骤、影响程度

详细解析规范：`references/issue-parser-guide.md`

### 步骤 2：需求拆解

将需求拆分为可独立交付的子任务：

| 序号 | 任务名称 | 任务类型 | 优先级 | 依赖项 |
|------|---------|---------|--------|--------|
| 1 | xxx | 前端/后端/数据库/测试 | P0/P1/P2 | 无/依赖#x |

**拆解原则**：
- 每个子任务 1-3 天可完成
- 明确任务类型和依赖关系
- P0=必须，P1=重要，P2=可选

### 步骤 3：生成用户故事

```markdown
### US-{序号}：{故事标题}

**作为** [角色]
**我想要** [功能]
**以便** [价值]

#### 验收标准

##### AC1: {场景描述}
- **Given** [前置条件]
- **When** [触发动作]
- **Then** [预期结果]
```

详细模板：`references/user-story-template.md`

### 步骤 4：影响分析

分析需求对现有系统的影响：

- 功能模块影响（新增/修改/删除）
- 接口影响（新增/修改/废弃）
- 数据库影响（新增表/字段、索引变更）
- 依赖服务影响（新增/变更）
- 前端页面影响（新增/修改）

详细方法论：`references/impact-analysis-guide.md`

### 步骤 5：风险评估与工时估算

**风险评估**：

| 风险描述 | 风险等级 | 缓解措施 |
|---------|---------|---------|
| {风险} | 高/中/低 | {措施} |

**工时估算**：

| 任务类型 | 任务数 | 总工时（人天） |
|---------|-------|--------------|
| 前端开发 | x | x |
| 后端开发 | x | x |
| **总计** | **x** | **x** |

估算原则：预留 20% 缓冲，明确关键路径和并行任务。

### 步骤 6：输出结果（优先收敛至统一 Spec）

1. **在 `strata-grill-spec` 研发闭环中（默认）**：将需求背景、范围与 Non-Goals、影响模块及可验证 AC 直接填充至 `knowledge/specs/drafts/YYYY-MM-DD-<topic>.md` 对应章节，不单独落盘第二份需求文档。
2. **独立排期/工时评估场景**：直接在对话中输出结构化评估摘要；仅当用户明确要求留存本地过程记录时，写入本地 `.docs/` 临时目录（不提交 git）。

## 注意事项

- Issue 信息不完整时标注 `[待补充]`
- 验收标准必须覆盖正常、异常、边界场景
- 不确定信息标注 `[待确认]`

## 参考资料

- `references/issue-parser-guide.md` - Issue 解析规范
- `references/user-story-template.md` - 用户故事和验收标准模板
- `references/impact-analysis-guide.md` - 影响分析方法论
- `references/example-analysis.md` - 完整需求分析示例

## 相关技能

- `iteration-analysis` - 现有功能迭代改造的需求分析
- `tech-design` - 需求分析后的技术设计
