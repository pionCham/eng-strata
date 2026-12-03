# CRUD 代码生成工作流程

## 步骤 1：分析源类

读取用户指定的源类（VO/BO/Entity），提取：
- 类名、包路径
- 所有字段（名称、类型、注解）
- 已有的 Swagger 注解（@Schema）和校验注解

## 步骤 2：确定目录结构

| 文件 | 生成路径 |
|------|---------|
| VO | `domain/vo/request/` 和 `domain/vo/response/` |
| BO | `domain/bo/` |
| Entity | `entity/` |
| Dao | `dao/` |
| Mapper | `mapper/` + `resources/mapper/` |
| Service | `service/` + `service/impl/` |
| Controller | `controller/` |

## 步骤 3：生成 Request VO

- `@Data` + `implements Serializable`
- 每字段添加 `@Schema` 注解
- 必填字段添加 `@NotBlank`/`@NotNull` + `@Schema(required = true)`

## 步骤 4：生成 Response VO

- `@Data` + `implements Serializable`
- 含 `@Schema` 注解 + 审计字段（createTime 等）

## 步骤 5：生成 BO

- `@Data`
- 业务数据字段 + 业务方法占位符
- 方法命名：`calculateXxx()` / `validateXxx()` / `canXxx()` / `doXxx()`

## 步骤 6：生成 Entity

- `@Data` `@Builder` `@NoArgsConstructor` `@AllArgsConstructor`
- `@TableName("t_xxx")` 指定表名
- `@TableId(type = IdType.AUTO)` 主键
- `@TableField` 映射列名，审计字段 `fill = FieldFill.INSERT/UPDATE`
- `@TableLogic` 逻辑删除
- 类末尾添加字段常量

## 步骤 7：生成 Dao 接口

```java
@Mapper
public interface IXxxDao extends BaseMapper<XxxEntity> {
    // 按需添加常用查询方法
}
```

## 步骤 8：生成 Mapper 接口

```java
@Mapper
public interface XxxMapper extends BaseMapper<XxxEntity> {
}
```

## 步骤 9：生成 Mapper XML

基础模板，namespace 指向 Mapper 接口全路径，含 `<sql id="Base_Column_List">`。

## 步骤 10：生成 Service 接口

- 输入参数：Request VO
- 返回类型：Response VO / 基本类型
- 禁止使用 BO/Entity 作为接口参数

## 步骤 11：生成 Service 实现

核心流程：`VO → BO → Entity → BO → VO`

- 使用 `BeanHelper.copyProperties` 转换
- 调用 BO 业务方法
- 使用 `@Transactional(rollbackFor = Exception.class)` 管理事务

## 步骤 12：生成 Controller

- 继承 `BaseControl`
- 注入 `IXxxService`
- 参数用 `@Valid @RequestBody`，返回 `Result<T>`
- URL 小写连字符
