# API 设计规范

## RESTful 设计原则

### URL 规范

| 规范 | 示例 | 说明 |
|------|------|------|
| 名词复数 | `/orders`, `/users` | 表示资源集合 |
| 小写连字符 | `/order-export-tasks` | 不用驼峰/下划线 |
| 版本控制 | `/api/v1/orders` | URL 中含版本 |
| 资源层级 | `/users/{id}/orders` | 表示从属关系 |

### HTTP 方法

| 方法 | 用途 | 示例 |
|------|------|------|
| `GET` | 查询 | `GET /orders` |
| `POST` | 创建 | `POST /orders` |
| `PUT` | 全量更新 | `PUT /orders/{id}` |
| `PATCH` | 部分更新 | `PATCH /orders/{id}/status` |
| `DELETE` | 删除 | `DELETE /orders/{id}` |

### 状态码

| 状态码 | 含义 | 场景 |
|--------|------|------|
| `200` | OK | 请求成功 |
| `201` | Created | 资源创建成功 |
| `204` | No Content | 删除成功 |
| `400` | Bad Request | 参数错误 |
| `401` | Unauthorized | 未认证 |
| `403` | Forbidden | 无权限 |
| `404` | Not Found | 资源不存在 |
| `500` | Server Error | 服务器错误 |

## Swagger/OpenAPI 3.0 结构

```yaml
openapi: 3.0.3
info:
  title: 服务名称 API
  version: 1.0.0

servers:
  - url: http://localhost:8080/api/v1
    description: 本地环境

paths:
  /orders:
    get:
      summary: 查询订单列表
      parameters:
        - name: pageNum
          in: query
          schema:
            type: integer
            default: 1
        - name: pageSize
          in: query
          schema:
            type: integer
            default: 10
            maximum: 100
        - name: status
          in: query
          schema:
            type: integer
            enum: [0, 1, 2, 3]
      responses:
        '200':
          description: 成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ResultPageOrderResponse'
    post:
      summary: 创建订单
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/OrderCreateRequest'
      responses:
        '201':
          description: 创建成功

components:
  schemas:
    Result:
      type: object
      properties:
        code:
          type: integer
        message:
          type: string
        data:
          type: object

    PageResult:
      type: object
      properties:
        list:
          type: array
          items: {}
        total:
          type: integer
        pageNum:
          type: integer
        pageSize:
          type: integer

    ErrorResponse:
      type: object
      properties:
        code:
          type: integer
        message:
          type: string
```

## 前后端交互原则

### 核心原则

**非必要不在前端进行复杂的业务逻辑处理**

| 后端必须实现 | 前端仅限场景 |
|-------------|-------------|
| 业务规则校验 | 简单格式转换（日期显示） |
| 数据格式转换（枚举→描述） | UI 交互逻辑（表单验证、弹窗） |
| 数据聚合与关联 | 数据展示渲染 |
| 业务逻辑判断 | |
| 数据过滤与排序 | |

### 后端数据返回要求

```json
// ✅ 正确：后端返回可直接使用的数据
{
  "orderStatus": "已完成",
  "createTime": "2024-01-15 10:30:00",
  "canCancel": true,
  "userDisplayName": "张三(管理员)"
}

// ❌ 错误：前端需要大量转换的原始数据
{
  "orderStatus": 3,
  "createTime": 1705288200000,
  "userRole": "admin"
}
```

### 避免 N+1 查询

```json
// ✅ 后端批量返回关联数据
{
  "orders": [...],
  "userMap": {
    "userId1": { "name": "张三", "role": "管理员" },
    "userId2": { "name": "李四" }
  }
}
```

### 接口设计审查清单

- [ ] 返回前端需要的所有数据（避免二次调用）
- [ ] 数据格式可直接使用（避免复杂转换）
- [ ] 业务判断在后端实现
- [ ] 关联数据已聚合（无 N+1 风险）
- [ ] 大数据量按需返回（懒加载）
- [ ] 权限判断由后端控制
