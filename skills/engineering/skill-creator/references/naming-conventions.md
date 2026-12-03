# 命名和描述的清晰性要求

## 命名规范

**格式**：`{technology}-{specific-purpose}`

```yaml
# ✅ 好的命名
vue3-composition-api       # 技术+具体用途
react-form-validation      # 技术+场景
mysql-index-optimization   # 技术+操作
spring-boot-rest-api       # 技术+技术点
mybatis-plus-crud          # 技术+功能

# ❌ 差的命名
vue-guide                  # 太泛
frontend-dev               # 太泛
web-development            # 太泛
code-helper                # 无意义
my-skill                   # 无描述性
```

**命名检查表**：

```
□ 是否包含技术栈名称？
□ 是否包含具体用途/场景？
□ 是否使用了连字符分隔？
□ 是否全部小写？
□ 看到名字是否能猜到用途？
```

## 描述规范

**结构模板**：

```yaml
description: "[动作] [具体对象]，使用 [技术栈]，用于 [场景]。[核心约束/特点]。"
```

**示例**：

```yaml
# ✅ 好的描述
description: "开发 Vue 3 可复用组件，使用 Composition API 和 TypeScript，用于构建前端 UI 组件库。聚焦单一职责和最佳实践。"

description: "开发 RESTful API，使用 Spring Boot 和 MyBatis-Plus，用于构建后端业务接口。包含参数校验、异常处理和 API 文档。"

description: "优化 MySQL 慢查询，使用 EXPLAIN 和索引策略，用于处理数据库性能问题。"

# ❌ 差的描述
description: "一个 Web 开发的技能"           # 太泛
description: "帮助编写代码"                   # 无意义
description: "使用各种工具进行全栈开发"        # 范围不清
```

**描述要素**：

```
1. 动作：开发/生成/优化/重构/校验/使用...（参考型 Skill 常用"使用"）
2. 具体对象：组件/API/查询/测试/配置...
3. 技术栈：使用 Vue 3/使用 Spring Boot/使用 MyBatis-Plus...
4. 场景：用于构建 UI/用于后端服务/用于性能优化...
5. 约束：聚焦单一职责/包含参数校验/排除部署配置...
```

## 关键词优化

**帮助 AI 准确触发**：

```yaml
# 包含技术关键词
description: "使用 Vue 3 和 Composition API 开发组件..."
# 关键词: Vue 3, Composition API

# 包含场景关键词
description: "使用 Spring Boot 开发微服务后端 API..."
# 关键词: Spring Boot, 微服务, API

# 包含操作关键词
description: "将遗留 JavaScript 代码重构为 TypeScript..."
# 关键词: 重构, JavaScript, TypeScript
```
