---
name: no-hardcoded-secrets
description: 禁止在代码中硬编码密钥、密码、Token 等敏感信息
metadata:
  version: "1.0.0"
  severity: "mandatory"
  inject: "one-line"
  tags: ["安全", "密钥管理", "代码质量", "后端", "前端"]
---

# 禁止硬编码敏感信息

## 规则内容

禁止在代码中硬编码密钥、密码、Token、API Key 等敏感信息。

## 补充说明

### 执行格式

敏感信息必须通过环境变量或密钥管理服务注入：

```
# ❌ 禁止
const apiKey = "sk-abc123def456"
password = "mySecretPass"

# ✅ 正确
const apiKey = process.env.API_KEY
password = os.environ.get("DB_PASSWORD")
```

### 边界澄清

以下场景不属于硬编码敏感信息：
- 示例代码中的占位值（如 `your-api-key-here`）
- 公开的配置项（如数据库名、服务端口）
- 测试专用的固定 mock 值
