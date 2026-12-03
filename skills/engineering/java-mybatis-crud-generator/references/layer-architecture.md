# 分层架构与核心概念

## 分层架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Controller 层                             │
│  Request VO → @Valid校验 → 调用Service → Response VO        │
└──────────────────────┬──────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                     Service 层                               │
│  VO → BO（BeanHelper.copyProperties）                      │
│         ↓                                                   │
│  调用BO业务方法（calculate/validate/can/do）                │
│         ↓                                                   │
│  BO → Entity（BeanHelper.copyProperties）                  │
└──────────────────────┬──────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                      Dao 层                                  │
│  MyBatis-Plus Lambda查询 → Entity → 数据库                  │
│  Mapper XML → SQL → Entity → 数据库                         │
└─────────────────────────────────────────────────────────────┘
```

## 各层职责与禁止事项

| 层 | 交互对象 | 职责 | 禁止 |
|----|---------|------|------|
| **Controller** | VO | 接收请求、参数校验、调用Service、返回Result | 使用 BO/Entity |
| **VO** | - | 视图对象，与前端交互，含校验注解+Swagger注解 | Service层使用 |
| **BO** | - | 封装业务数据+业务方法 | 调用 Dao/外部服务 |
| **Entity** | - | 数据库表映射，纯数据载体 | 编写业务逻辑 |
| **Dao/Mapper** | Entity | 数据访问，CRUD操作 | 返回 BO/VO |
| **Service** | VO↔BO↔Entity | 流程编排、事务管理、调用BO | 直接用VO/Entity做业务 |

## BO vs Service 职责划分（核心原则）

**判断标准**：逻辑只涉及当前实体数据 → BO；需要协调多实体或调用外部服务 → Service

| 维度 | BO（纯业务逻辑） | Service（流程编排） |
|------|-----------------|-------------------|
| 依赖 | 只依赖自身数据 | 依赖多实体/外部服务 |
| 复用 | 高复用性 | 特定业务流程 |
| 事务 | 无需事务 | 需要事务管理 |
| 示例 | 计算金额、验证状态、判断可取消 | 创建订单流程、调用库存服务 |

**BO 方法命名**：`calculateXxx()` / `validateXxx()` / `canXxx()` / `doXxx()` / `isXxx()`

```java
// ✅ BO：纯业务逻辑
public class OrderBO {
    public BigDecimal calculateTotalAmount() { /* 只依赖自身数据 */ }
    public boolean canCancel() { return "NEW".equals(status); }
    public void cancel(String reason) { /* 状态流转 */ }
}

// ✅ Service：流程编排
@Service
public class OrderService {
    @Transactional
    public Boolean createOrder(OrderRequestVO request) {
        userService.validateUser(request.getUserId());      // 外部服务
        inventoryService.checkStock(request.getItems());    // 外部服务
        OrderBO order = convertToBO(request);
        order.calculateTotalAmount();                       // BO方法
        orderDao.insert(convertToEntity(order));            // 持久化
        return true;
    }
}
```

## 数据流转规范

**转换方式**：`BeanHelper.copyProperties(source, TargetClass.class)`

```
保存流程：Request VO → BO → Entity → DB
查询流程：DB → Entity → BO → Response VO
列表转换：entities.stream().map(e -> convert(e)).collect(toList())
```

## 生成的文件清单

| 文件 | 命名 | 路径 |
|------|------|------|
| Controller | `XxxController` | `controller/` |
| Request VO | `XxxRequestVO` | `domain/vo/request/` |
| Response VO | `XxxResponseVO` | `domain/vo/response/` |
| BO | `XxxBO` | `domain/bo/` |
| Entity | `XxxEntity` | `entity/` |
| Dao 接口 | `IXxxDao` | `dao/` |
| Mapper 接口 | `XxxMapper` | `mapper/` |
| Mapper XML | `XxxMapper.xml` | `resources/mapper/` |
| Service 接口 | `IXxxService` | `service/` |
| Service 实现 | `XxxServiceImpl` | `service/impl/` |

## 框架依赖与注解

| 层 | 常用注解 |
|----|---------|
| Controller | `@RestController`, `@RequestMapping`, `@Slf4j`, `@Valid`, `@RequestBody` |
| VO | `@Data`, `@Schema`, `@NotBlank`, `@NotNull`, `@Size` |
| BO | `@Data`, 自定义业务方法 |
| Entity | `@Data`, `@TableName`, `@TableId`, `@TableField`, `@TableLogic`, `@Schema` |
| Service | `@Service`, `@Slf4j`, `@Transactional` |
| Dao/Mapper | `@Mapper`, `@Param` |
