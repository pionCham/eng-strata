---
name: java-mybatis-crud-generator
description: 生成完整的 Java CRUD 代码层（VO/BO/Entity/Dao/Mapper/Service/Controller），遵循分层架构
metadata:
  version: "2.1.0"
  skill_type: "procedural"
  tags: ["Java", "Spring Boot", "MyBatis-Plus", "代码生成", "后端"]
---

# Java CRUD 代码生成器

## 触发条件

- 根据现有 VO/DTO/PO 类生成完整 CRUD 代码层
- 为 Spring Boot 项目快速搭建数据访问层
- 创建符合分层架构的 Service/Dao/Mapper 代码
- 统一项目中的 CRUD 代码规范和结构

## 输入

- 数据库表结构（DDL）或现有 Entity 类
- 业务字段定义和校验规则
- 项目包路径配置

## 核心原则

- **分层明确**：Controller (VO) → Service (BO) → Dao (Entity)
- **禁止跨层**：Service 禁止使用 VO/Entity，Controller 禁止使用 BO/Entity
- **BO 核心**：Service 层必须使用 BO 进行业务处理
- **转换规范**：VO ↔ BO ↔ Entity 使用 `BeanHelper.copyProperties`
- **BO vs Service**：
  - BO：封装内聚的、可复用的、纯业务的领域逻辑（calculate/validate/can/do）
  - Service：负责跨实体协调、依赖外部服务、流程编排、事务管理

## 工作流程

12 步完整生成流程，详见 `references/workflow-guide.md`：

1. 分析源类 → 2. 确定目录结构 → 3. 生成 Request VO → 4. 生成 Response VO
→ 5. 生成 BO → 6. 生成 Entity → 7. 生成 Dao 接口 → 8. 生成 Mapper 接口
→ 9. 生成 Mapper XML → 10. 生成 Service 接口 → 11. 生成 Service 实现 → 12. 生成 Controller

## 参考文档

- `references/layer-architecture.md` - 分层架构、数据流转、BO vs Service 职责划分
- `references/code-templates.md` - 各层代码模板（Controller/VO/BO/Entity/Dao/Service）
- `references/mybatis-plus-guide.md` - MyBatis-Plus Lambda 查询、Mapper XML、动态 SQL
- `references/workflow-guide.md` - 12 步代码生成工作流程

## 注意事项

1. 统一响应封装与基类（示例 `BaseController`、`Result<T>`、`BeanHelper`）按目标项目实际公共类替换
2. BO 是 Service 层核心，禁止直接使用 VO/Entity 做业务处理
3. Entity 使用 `@TableField(fill = FieldFill.INSERT/UPDATE)` 自动填充审计字段
4. Entity 类末尾添加字段名常量，便于 Lambda 查询
5. 使用 `stream().map().collect(toList())` 处理列表转换
6. Controller 使用 `@Valid` 启用参数校验
