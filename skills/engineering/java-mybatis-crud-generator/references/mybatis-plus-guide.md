# MyBatis-Plus 开发指南

## Lambda 查询

### 条件方法

| 方法 | 用途 | 示例 |
|------|------|------|
| `eq()` | 等于 | `.eq(Entity::getUserUuid, userUuid)` |
| `ne()` | 不等于 | `.ne(Entity::getStatus, "DELETED")` |
| `gt()/ge()` | 大于/大于等于 | `.gt(Entity::getCreateTime, startTime)` |
| `lt()/le()` | 小于/小于等于 | `.lt(Entity::getAmount, maxAmount)` |
| `between()` | 范围 | `.between(Entity::getCreateTime, start, end)` |
| `in()` | IN 查询 | `.in(Entity::getUserUuid, uuidList)` |
| `like()` | 模糊查询 | `.like(Entity::getUserName, "张")` |
| `isNull()/isNotNull()` | 空判断 | `.isNull(Entity::getParentId)` |

### 常用查询示例

```java
// 条件查询
List<XxxEntity> list = dao.selectList(
    Wrappers.<XxxEntity>lambdaQuery()
        .eq(XxxEntity::getUserUuid, userUuid)
        .eq(XxxEntity::getDelFlag, "0")
        .orderByDesc(XxxEntity::getCreateTime)
);

// 范围查询
List<XxxEntity> list = dao.selectList(
    Wrappers.<XxxEntity>lambdaQuery()
        .eq(XxxEntity::getUserUuid, userUuid)
        .between(XxxEntity::getCreateTime, startTime, endTime)
        .eq(XxxEntity::getDelFlag, "0")
);

// 分页查询
Page<XxxEntity> page = new Page<>(pageNo, pageSize);
Page<XxxEntity> result = dao.selectPage(page,
    Wrappers.<XxxEntity>lambdaQuery()
        .eq(XxxEntity::getDelFlag, "0")
        .orderByDesc(XxxEntity::getCreateTime)
);

// 逻辑组合
Wrappers.<XxxEntity>lambdaQuery()
    .and(w -> w.eq(XxxEntity::getUserUuid, uuid).eq(XxxEntity::getIsAdopt, "1"))
    .or(w -> w.isNull(XxxEntity::getUpdateTime).eq(XxxEntity::getDelFlag, "0"));
```

### CRUD 操作

```java
// 插入
dao.insert(entity);

// 根据ID查询
XxxEntity entity = dao.selectById(id);

// 查询数量
Long count = dao.selectCount(wrapper);

// 根据ID更新
dao.updateById(entity);

// 条件更新
dao.update(entity, Wrappers.<XxxEntity>lambdaUpdate()
    .eq(XxxEntity::getUserUuid, userUuid));

// 逻辑删除（需 @TableLogic）
dao.deleteById(id);
```

## Mapper XML 规范

### 文件结构

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "http://mybatis.org/dtd/mybatis-3-mapper.dtd">

<mapper namespace="com.example.order.mapper.OrderMapper">

    <sql id="Base_Column_List">
        id, user_id, order_no, status,
        create_by, create_time, update_by, update_time, del_flag
    </sql>

    <select id="selectByUserId" resultType="com.example.order.entity.OrderEntity">
        SELECT <include refid="Base_Column_List" />
        FROM t_order
        WHERE user_id = #{userId} AND del_flag = '0'
        ORDER BY create_time DESC
    </select>
</mapper>
```

### 动态 SQL

```xml
<!-- 条件查询 -->
<select id="selectByCondition" resultType="com.example.order.entity.OrderEntity">
    SELECT <include refid="Base_Column_List" />
    FROM t_order
    <where>
        del_flag = '0'
        <if test="userId != null and userId != ''">
            AND user_id = #{userId}
        </if>
        <if test="startTime != null">
            AND create_time >= #{startTime}
        </if>
        <if test="endTime != null">
            AND create_time &lt;= #{endTime}
        </if>
    </where>
    ORDER BY create_time DESC
</select>

<!-- 批量插入 -->
<insert id="batchInsert" parameterType="java.util.List">
    INSERT INTO t_order (user_id, order_no, status)
    VALUES
    <foreach collection="list" item="item" separator=",">
        (#{item.userId}, #{item.orderNo}, #{item.status})
    </foreach>
</insert>

<!-- 动态更新 -->
<update id="updateByCondition">
    UPDATE t_order
    <set>
        <if test="status != null">status = #{status},</if>
        update_by = #{updateBy},
        update_time = #{updateTime}
    </set>
    WHERE id = #{id} AND del_flag = '0'
</update>
```

### 复杂查询

```xml
<!-- 关联查询 -->
<resultMap id="DetailResultMap" type="com.example.order.entity.OrderEntity">
    <id column="id" property="id" />
    <result column="order_no" property="orderNo" />
    <association property="product" javaType="com.example.order.entity.ProductEntity">
        <id column="product_id" property="id" />
        <result column="product_name" property="productName" />
    </association>
    <collection property="items" ofType="com.example.order.entity.OrderItemEntity">
        <id column="item_id" property="id" />
        <result column="quantity" property="quantity" />
    </collection>
</resultMap>

<!-- 分组统计 -->
<select id="statisticByUser" resultType="com.example.order.entity.OrderEntity">
    SELECT user_id,
        COUNT(DISTINCT order_no) as total_orders,
        SUM(CASE WHEN status = 'PAID' THEN 1 ELSE 0 END) as paid_count
    FROM t_order
    WHERE create_time BETWEEN #{startTime} AND #{endTime}
      AND del_flag = '0'
    GROUP BY user_id
    ORDER BY paid_count DESC
</select>
```

## 最佳实践

1. **使用 Lambda 语法**（类型安全）：`lambdaQuery().eq(Entity::getField, value)` 而非 `query().eq("field", value)`
2. **使用 SQL 片段**：`<sql id="Base_Column_List">` 复用列定义
3. **使用 #{} 占位符**：避免 SQL 注入，禁止使用 `${}`
4. **逻辑删除**：使用 `@TableLogic` 注解，查询自动过滤
5. **审计字段自动填充**：`@TableField(fill = FieldFill.INSERT/UPDATE)`
