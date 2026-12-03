# 分层架构与设计原则

## 标准分层架构

```
┌─────────────────────────────────────────────────────────┐
│                     Controller 层                        │
│            RESTful API 入口，参数校验，返回 Result<T>      │
├─────────────────────────────────────────────────────────┤
│                      Service 层                          │
│         VO ↔ BO ↔ Entity 转换，流程编排，事务管理           │
├─────────────────────────────────────────────────────────┤
│                        BO 层                             │
│       业务对象，封装业务方法（calculate/validate/can/do）    │
├─────────────────────────────────────────────────────────┤
│                    Dao / Mapper 层                       │
│              数据访问，MyBatis-Plus Lambda 查询             │
├─────────────────────────────────────────────────────────┤
│                      Entity 层                           │
│            数据库表映射，JPA/MyBatis 注解                   │
└─────────────────────────────────────────────────────────┘
```

## 各层规范

### Controller 层

- 继承 `BaseControl`，使用 `@RestController`
- 返回 `Result<T>`，禁止使用 BO/Entity
- 参数校验使用 `@Valid`

```java
@RestController
@RequestMapping("/api/v1/orders")
public class OrderController extends BaseControl {
    @Autowired
    private IOrderService orderService;

    @GetMapping
    public Result<PageResult<OrderResponseVO>> list(@Valid OrderQueryRequestVO request) {
        return Results.success(orderService.list(request));
    }
}
```

### Service 层

- 接口：`IXxxService`，实现：`XxxServiceImpl`
- 对象转换流程：VO → BO → Entity → BO → VO
- 使用 `BeanHelper.copyProperties` 转换

```java
// VO → BO → Entity 持久化 → BO → VO 返回
OrderBO bo = BeanHelper.copyProperties(requestVO, OrderBO.class);
bo.calculateTotalAmount();
OrderEntity entity = BeanHelper.copyProperties(bo, OrderEntity.class);
orderDao.insert(entity);
```

### BO 层

- 使用 `@Data`，封装业务字段 + 业务方法
- 不依赖外部服务（纯业务逻辑）
- 方法命名：`calculateXxx()` / `validateXxx()` / `canXxx()` / `doXxx()`

```java
@Data
public class OrderBO {
    private String status;
    private BigDecimal amount;

    public boolean canCancel() {
        return "NEW".equals(status) || "PAID".equals(status);
    }

    public void cancel(String reason) {
        if (!canCancel()) throw new BusinessException("订单不可取消");
        this.status = "CANCELLED";
    }
}
```

### Dao / Mapper 层

- Dao 接口：`IXxxDao extends IService<Entity>`
- Dao 实现：`XxxDaoImpl extends ServiceImpl<Mapper, Entity>`
- 只返回 Entity，禁止返回 BO/VO

### Entity 层

- `@TableName` 指定表名，`@TableId` 标记主键，`@Schema` 注解文档
- 类末尾添加字段常量：`public static final String FIELD_XXX = "xxx";`

## 分层设计原则

| 原则 | 规范 |
|------|------|
| 禁止跨层调用 | Controller 不用 BO/Entity，Service 不用 VO/Entity 做业务 |
| 单向依赖 | 上层依赖下层，禁止循环依赖 |
| 依赖倒置 | Service 依赖 Dao 接口，Controller 依赖 Service 接口 |
| 高内聚低耦合 | BO 封装完整业务逻辑，层间通过接口交互 |

## 技术选型

| 层次 | 技术 | 版本 |
|------|------|------|
| 基础框架 | Spring Boot | 3.x |
| ORM | MyBatis-Plus | 3.5.x |
| 数据库 | MySQL | 8.0+ |
| 缓存 | Redis | 6.x+ |
| 消息队列 | RabbitMQ / Kafka | - |
| API 文档 | Swagger / Knife4j | 4.x |
