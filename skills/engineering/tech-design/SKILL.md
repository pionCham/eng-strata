---
name: tech-design
description: 生成后端与前后端协同的技术方案设计，涵盖分层架构、MySQL 库表设计、RESTful API 与核心流程时序图。使用 Mermaid 与 OpenAPI 规范，默认面向 Java 17 + Spring Boot 3 技术栈并支持按需扩展。
metadata:
  version: "1.2.0"
  skill_type: "procedural"
  category: "engineering/design"
  tags: ["技术设计", "架构设计", "数据库设计", "API设计", "时序图"]
---

# 技术设计 Skill

## 触发条件

- 在 `strata-grill-spec` 设计阶段需要细化复杂库表变更、跨服务 API 契约或异步/多组件时序图
- 新功能从零设计技术架构，或在使用 `java-mybatis-crud-generator` 前对齐表结构与接口方案
- 用户单独要求输出某专题的技术设计方案

## 核心原则

1. **统一收敛至单份 Spec**：在标准 L2/L3 研发闭环（`strata-grill-spec`）中调用本技能时，架构、DDL 要点、接口契约与时序图**直接内聚写入单份需求 Spec**（`knowledge/specs/drafts/YYYY-MM-DD-<topic>.md`），**不再默认拆出 `.docs/issue/{id}/designs/` 多套独立文档**。
2. **先对齐表结构与契约再编码**：遵循 `design-before-implement`，新增表或变更字段必须逐项对齐新建必要性、字段用途、类型长度、默认值、索引与回滚策略；接口设计坚持后端承载业务逻辑、避免 N+1 查询。
3. **适度设计与栈一致**：默认遵循 Java 17 + Spring Boot 3 分层规范（其他技术栈可按项目约定适配），不为“以后可能用到”预留无主字段。

## 输入

**必需**：需求分析文档、功能描述、技术约束

**可选**：现有架构图、数据库 ER 图、接口规范、性能/安全要求

## 工作流程

### 步骤 1：理解需求分析

从需求分析文档提取：
- 核心功能点（用户故事）
- 业务流程（AC 的 Given-When-Then）
- 数据实体（影响分析中提取）
- 接口需求（前端页面需要的 API）
- 非功能性需求（性能、安全、可用性）

### 步骤 2：设计系统架构

基于分层架构规范，设计层次结构和组件划分。→ 详见 `references/architecture-and-layers.md`

**输出**：
1. 系统架构图（Mermaid flowchart）
2. 分层设计说明
3. 组件划分（新建/修改）
4. 技术选型

### 步骤 3：设计数据库

根据数据实体设计表结构。→ 详见 `references/db-design-guide.md`

**输出**：
1. ER 图（Mermaid erDiagram）
2. 表结构 DDL（标准模板 + 必须字段）
3. 数据字典（字段说明、枚举值、示例）

**命名规范**：表名 `t_模块_实体`，字段 `小写下划线`，索引 `idx_/uk_` 前缀

### 步骤 4：设计 RESTful API

→ 详见 `references/api-design-guide.md`

**关键原则**：
- 接口设计优先：先明确接口设计再编码
- 后端负责业务逻辑，前端只做简单格式转换和渲染
- 避免 N+1 查询，后端聚合关联数据
- 数据返回可直接使用（枚举→描述、时间格式化、权限标识）

**输出**：接口清单 + Swagger/OpenAPI 3.0 YAML

### 步骤 5：设计核心流程时序图

→ 详见 `references/mermaid-quickref.md`

**需要时序图的场景**：
- 多组件协作的复杂流程
- 异步处理流程（MQ、定时任务）
- 第三方服务集成
- 关键异常处理

**时序图要素**：参与者、同步/异步消息流、条件分支、循环

### 步骤 6：识别技术风险

| 维度 | 评估内容 |
|------|---------|
| 技术风险 | 新技术学习成本、性能瓶颈、兼容性 |
| 依赖风险 | 第三方服务稳定性、外部接口响应、DB 迁移复杂度 |
| 安全风险 | 数据泄露、权限漏洞、注入攻击 |

### 步骤 7：收敛输出至统一 Spec（或按需生成临时草稿）

1. **默认主路径（L2/L3 研发闭环）**：将架构选型、核心不变量、库表对齐表、关键接口契约与必要 Mermaid 时序图直接合入 `knowledge/specs/drafts/YYYY-MM-DD-<topic>.md`（遵循 `templates/spec.md`），保持**单需求单一设计事实源**。
2. **超长附件与纯独立调研例外**：仅当超长 OpenAPI YAML 或全量建表草稿不宜塞入主 Spec、或用户明确要求单独输出本地临时材料时，才作为临时附件放入本地 `.docs/` 下（不提交 git）。

## 输出

| 场景 | 产出物与落点 |
|------|--------------|
| **配合 `strata-grill-spec`（默认）** | 统一收敛进单份 `knowledge/specs/drafts/YYYY-MM-DD-<topic>.md` |
| **超长接口/库表草稿附件（可选）** | `.docs/<分支>/api.yaml` 等本地临时草稿（已被 `.gitignore` 忽略） |

## 注意事项

1. **前后端交互原则**（强制）：接口设计优先，后端负责业务逻辑，避免 N+1
2. **复用规范**：Java 项目与 `java-mybatis-crud-generator` 分层架构保持一致
3. **设计适度**：不过度设计，考虑实现和维护成本，预留扩展空间
4. **输出规范**：中文、Markdown、Mermaid 语法正确、OpenAPI 3.0 合规、不确定处标注 [待确认]

## 相关文档

- `references/architecture-and-layers.md` - 分层架构与设计原则
- `references/db-design-guide.md` - 数据库设计规范
- `references/api-design-guide.md` - API 设计规范 + 前后端交互原则
- `references/mermaid-quickref.md` - Mermaid 语法速查
- `references/example-design.md` - 完整设计示例
