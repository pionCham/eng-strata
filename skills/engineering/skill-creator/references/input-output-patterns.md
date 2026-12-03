# Skill 输入输出参数规范

> **适用范围**：本规范主要针对流程型 Skill。参考型 Skill 不需要"输入"章节。

## 灵活组织方式

"输入"章节是流程型 Skill 的必需章节，但组织方式可以灵活：

| 方式 | 适用场景 | 示例 |
|------|---------|------|
| 独立"输入"+"输出" | 输入输出较复杂 | api-chat-service |
| 合并"输入输出" | 输入输出较简单 | simple-feature-development（表格形式） |
| 仅"输入" | 无明确产出物 | 部分 Skill 只需要描述输入 |

当输入参数已隐含在触发条件中（如"Issue 编号"），"输入"章节仍建议保留以明确参数类型。

## 输入参数定义

### 必需信息

```markdown
## 必需输入

1. **framework** (string): 目标框架名称
   - Enum: ["vue3", "react18", "spring-boot3"]

2. **component_type** (string): 组件/模块类型
   - 前端 Enum: ["page", "modal", "form", "list"]
   - 后端 Enum: ["controller", "service", "repository", "dto"]

3. **features** (array): 必需功能列表
   - Items: string[]
   - 前端示例: ["pagination", "sorting", "filtering"]
   - 后端示例: ["validation", "pagination", "audit-log"]
```

### 可选信息

```markdown
## 可选输入

1. **styling** (string): 样式方案
   - Default: "css-modules"
   - Enum: ["css-modules", "styled-components", "tailwind"]

2. **state_management** (string): 状态管理
   - Default: "hooks"
   - Enum: ["hooks", "redux", "zustand", "pinia"]

3. **database** (string): 数据库类型（后端）
   - Default: "mysql"
   - Enum: ["mysql", "postgresql", "mongodb"]
```

## 输出产物定义

### 前端输出示例

```markdown
## 前端输出

1. `src/components/{ComponentName}.tsx` - 组件主文件
2. `src/components/{ComponentName}.test.tsx` - 测试文件
3. `src/types/{component}.ts` - 类型定义文件
4. `src/hooks/use{Feature}.ts` - 自定义 hooks（如需要）

输出规范：
- 所有组件必须使用 TypeScript
- Props 必须定义接口
- 必须导出默认组件
```

### 后端输出示例

```markdown
## 后端输出

1. `src/main/java/.../controller/{Name}Controller.java` - 控制器
2. `src/main/java/.../service/{Name}Service.java` - 服务接口
3. `src/main/java/.../service/impl/{Name}ServiceImpl.java` - 服务实现
4. `src/main/java/.../mapper/{Name}Mapper.java` - 数据访问层
5. `src/main/java/.../entity/{Name}.java` - 实体类
6. `src/main/java/.../dto/{Name}DTO.java` - 数据传输对象

输出规范：
- 遵循 RESTful API 设计规范
- 必须包含参数校验注解
- 必须包含 Swagger 文档注解
```

## 参数传递格式

```markdown
## 输入格式示例

用户应该这样描述需求：
"创建一个 [component_type]，使用 [framework]，
需要支持 [features]，[可选参数]"

前端示例：
"创建一个 page 组件，使用 vue3，
需要支持 pagination 和 sorting，样式使用 tailwind"

后端示例：
"创建一个 controller 模块，使用 spring-boot3，
需要支持 validation 和 pagination，数据库使用 mysql"
```
