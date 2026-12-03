---
name: error-handling-first
description: 必须在函数开头优先处理错误和边界情况，使用早期返回避免深层嵌套
metadata:
  version: "1.0.0"
  severity: "recommended"
  inject: "off"
  tags: ["代码质量", "错误处理", "防御性编程", "后端", "前端"]
---

# 错误优先处理

## 规则内容

必须在函数开头优先处理错误和边界情况，使用早期返回（guard clause）避免深层嵌套。

## 补充说明

### 执行格式

```
# ❌ 避免：正常路径被嵌套
function process(user) {
  if (user != null) {
    if (user.isActive()) {
      if (user.hasPermission("write")) {
        // 正常逻辑被三层嵌套包裹
      } else {
        throw new Error("无权限");
      }
    } else {
      throw new Error("用户未激活");
    }
  } else {
    throw new Error("用户不存在");
  }
}

# ✅ 推荐：错误优先，早期返回
function process(user) {
  if (user == null) throw new Error("用户不存在");
  if (!user.isActive()) throw new Error("用户未激活");
  if (!user.hasPermission("write")) throw new Error("无权限");

  // 正常逻辑在顶层，清晰可读
}
```

### 边界澄清

此规则推荐但非强制。在性能敏感的热路径中，若早期返回引入额外开销，可按实际场景取舍。
