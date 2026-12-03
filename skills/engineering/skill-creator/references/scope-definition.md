# Skill 范围定义指南

> **注意**：流程型 Skill 和参考型 Skill 的范围判定标准不同。参考型 Skill 本身就是知识聚合体，范围可以比流程型更广，但仍需有清晰的内容边界。

## 范围判定三要素

### 1. 技术边界明确

```yaml
# ✅ 好的范围
name: vue3-composition-api
description: 使用 Vue 3 Composition API 和 TypeScript 开发可复用组件

# ❌ 差的范围
name: frontend-dev
description: 使用各种框架进行前端开发
```

### 2. 场景边界明确

```yaml
# ✅ 聚焦具体场景
name: react-form-validation
description: 使用 React Hook Form + Zod 构建带校验的表单

# ❌ 场景模糊
name: react-development
description: React 开发的所有内容
```

### 3. 产出边界明确

```yaml
# ✅ 明确产出
name: generate-jwt-auth
description: 生成 JWT 认证中间件和令牌工具

# ❌ 产出模糊
name: authentication-system
description: 构建完整的认证系统
```

## 范围检查清单

```
□ 是否可以用一句话清晰描述这个 Skill 的用途？
□ 是否只涉及一种技术栈或框架？
□ 产出物是否是同一类型的代码/配置？
□ 使用过程中是否需要切换不同领域的知识？
□ 描述中是否包含"各种"、"所有"、"完整"等泛化词汇？
```
