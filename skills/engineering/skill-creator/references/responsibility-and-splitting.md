# 单一职责与复杂功能拆分

## 必须拆分的信号

| 信号 | 说明 | 拆分方案 |
|------|------|---------|
| 多技术栈 | 涉及 2+ 种技术 | 按技术拆分（端到端流程型 Skill 除外） |
| 多场景 | 适用于 3+ 种场景 | 按场景拆分 |
| 多步骤 | 需要 5+ 个主要步骤 | 按核心步骤拆分 |
| 可选项过多 | 用户需选择 4+ 个选项 | 按选项分类拆分 |
| 内部分支逻辑 | 需要先选"模式"或"类型" | 每个分支独立 Skill |
| 文档过长 | references/ 超过 7 个文件 | 考虑拆分 |

## 功能单一性自检

```
□ 是否会被用于超过 3 种不同场景？→ 是则范围太广
□ 用户是否需要先选择"模式"才能使用？→ 是则应拆分
□ 内部是否有明显的"分支逻辑"？→ 是则每个分支独立
□ 不同用户是否只需要部分功能？→ 是则需要拆分
```

## 拆分决策树

```
是否需要拆分？
│
├─ 涉及多种编程语言？→ 按语言拆分
│  ├─ python-data-processing
│  └─ java-api-development
│
├─ 涉及多个框架？→ 按框架拆分
│  ├─ vue3-component-dev
│  └─ react-component-dev
│
├─ 涉及多层架构？→ 按层拆分
│  ├─ api-controller-dev
│  ├─ service-layer-dev
│  └─ data-access-layer-dev
│
└─ 涉及不同阶段？→ 按阶段拆分
   ├─ database-schema-design
   ├─ api-development
   └─ integration-testing
```

## 拆分示例

```yaml
# ❌ 范围太广
name: web-development
description: 全栈 Web 开发，包含前端、后端、数据库和部署

# ✅ 拆分为原子 Skills
name: vue3-component-dev
description: 使用 Vue 3 Composition API 开发可复用组件

name: spring-boot-rest-api
description: 使用 Spring Boot 开发 RESTful API

name: mysql-schema-design
description: MySQL 数据库表结构设计
```

## 拆分后关联

在 skill.md 中声明关联关系：

```markdown
## 相关技能

- `spring-boot-project-setup`: 项目初始化和配置
- `spring-boot-controller-dev`: API 接口开发（本 Skill）
- `spring-boot-service-dev`: 业务逻辑层开发

## 典型流程

1. spring-boot-project-setup → 2. spring-boot-controller-dev → 3. spring-boot-service-dev
```

## 避免功能重叠

```markdown
## 边界声明

本 Skill 专注于 [具体领域]，不处理：
- ❌ 其他框架（请使用对应框架的 Skill）
- ❌ 通用工具函数（请使用 utilities-skill）
- ❌ 部署配置（请使用 deployment-skill）
```
