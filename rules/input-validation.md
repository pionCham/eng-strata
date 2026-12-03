---
name: input-validation
description: 必须对所有外部输入（API 参数、用户输入、配置值）进行校验后方可使用
metadata:
  version: "1.0.0"
  severity: "mandatory"
  inject: "one-line"
  tags: ["安全", "输入校验", "API", "后端", "防御性编程"]
---

# 外部输入校验

## 规则内容

必须对所有外部输入（API 参数、用户输入、配置值）进行校验后方可使用。

## 补充说明

### 执行格式

```
# ❌ 禁止：直接信任外部输入
public User getUser(String id) {
    return userDao.findById(id);  // id 可能为 null 或恶意值
}

# ✅ 正确：先校验再使用
public User getUser(String id) {
    if (id == null || id.isBlank()) {
        throw new IllegalArgumentException("用户ID不能为空");
    }
    if (id.length() > 64 || !id.matches("^[a-zA-Z0-9_-]+$")) {
        throw new IllegalArgumentException("用户ID格式不合法");
    }
    return userDao.findById(id);
}
```

### 边界澄清

以下输入源属于外部输入，必须校验：
- HTTP 请求参数（Query、Body、Header）
- 数据库读取结果（当数据来源不可信时）
- 第三方 API 响应
- 配置文件和环境变量
- 消息队列中的消息

以下输入源属于内部可信数据，校验可简化：
- 同一服务内的方法参数（已有类型系统保障）
- 常量和枚举值
