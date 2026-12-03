---
name: no-placeholder-code
description: 禁止提交包含 TODO/FIXME/HACK 占位符或未实现逻辑的代码
metadata:
  version: "1.0.0"
  severity: "mandatory"
  inject: "one-line"
  tags: ["代码质量", "完整性", "后端", "前端"]
---

# 禁止提交占位符代码

## 规则内容

禁止提交包含 TODO、FIXME、HACK 等占位符或未实现逻辑的代码。

## 补充说明

### 执行格式

遇到需要占位的场景，必须实现完整逻辑而非留空：

```
# ❌ 禁止
// TODO: 实现错误处理
// FIXME: 这里可能有并发问题

# ✅ 正确：直接实现
try {
  // 完整的错误处理逻辑
} catch (Exception e) {
  log.error("处理失败", e);
  throw new BusinessException("操作失败: " + e.getMessage());
}
```

### 例外情况

用户明确要求仅搭建骨架或创建接口定义时，允许包含未实现的方法体，但必须使用 `throw new UnsupportedOperationException()` 而非注释占位。
