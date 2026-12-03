# 各层代码模板

## Controller 模板

```java
@RestController
@RequestMapping("/xxx")
@Slf4j
public class XxxController extends BaseControl {

    @Autowired
    private IXxxService xxxService;

    @PostMapping("/save")
    public Result<Boolean> save(@Valid @RequestBody XxxRequestVO requestVO) {
        xxxService.save(requestVO);
        return Results.success(true);
    }

    @GetMapping("/{id}")
    public Result<XxxResponseVO> getById(@PathVariable Long id) {
        return Results.success(xxxService.getById(id));
    }

    @PostMapping("/list")
    public Result<List<XxxResponseVO>> list(@RequestBody XxxRequestVO requestVO) {
        return Results.success(xxxService.listByCondition(requestVO));
    }

    @PostMapping("/page")
    public Result<Page<XxxResponseVO>> page(@RequestBody XxxRequestVO requestVO) {
        return Results.success(xxxService.pageByCondition(requestVO));
    }

    @PostMapping("/delete/{id}")
    public Result<Boolean> delete(@PathVariable Long id) {
        return Results.success(xxxService.deleteById(id));
    }
}
```

## Request VO 模板

```java
@Data
@Schema(description = "功能描述请求")
public class XxxRequestVO implements Serializable {

    private static final long serialVersionUID = 1L;

    @NotBlank(message = "用户ID不能为空")
    @Size(max = 64)
    @Schema(description = "用户唯一标识", required = true)
    private String userUuid;

    @Schema(description = "其他字段")
    private String fieldName;
}
```

## Response VO 模板

```java
@Data
@Schema(description = "功能描述响应")
public class XxxResponseVO implements Serializable {

    private static final long serialVersionUID = 1L;

    @Schema(description = "主键ID")
    private Long id;

    @Schema(description = "字段描述")
    private String fieldName;

    @Schema(description = "创建时间")
    private LocalDateTime createTime;
}
```

## BO 模板

```java
@Data
public class XxxBO {

    // ===== 业务数据字段 =====
    private Long id;
    private String userUuid;
    private String status;
    private BigDecimal amount;

    // ===== 业务方法 =====

    /**
     * 计算类：计算总金额
     */
    public BigDecimal calculateTotalAmount() {
        // 纯业务计算逻辑
    }

    /**
     * 验证类：验证数据完整性
     */
    public boolean validateData() {
        // 纯业务验证逻辑
    }

    /**
     * 判断类：是否可取消
     */
    public boolean canCancel() {
        return "NEW".equals(this.status) || "PAID".equals(this.status);
    }

    /**
     * 执行类：执行取消操作
     */
    public void cancel(String reason) {
        if (!canCancel()) {
            throw new BusinessException("当前状态不可取消");
        }
        this.status = "CANCELLED";
    }
}
```

## Entity 模板

```java
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@TableName("t_xxx")
@Schema(description = "表描述")
public class XxxEntity {

    @TableId(value = "id", type = IdType.AUTO)
    @Schema(description = "主键ID")
    private Long id;

    @TableField(value = "user_uuid")
    @Schema(description = "用户UUID")
    private String userUuid;

    @TableField(value = "status")
    @Schema(description = "状态")
    private String status;

    // 审计字段
    @TableField(value = "create_by", fill = FieldFill.INSERT)
    private String createBy;

    @TableField(value = "create_time", fill = FieldFill.INSERT)
    private LocalDateTime createTime;

    @TableField(value = "update_by", fill = FieldFill.UPDATE)
    private String updateBy;

    @TableField(value = "update_time", fill = FieldFill.UPDATE)
    private LocalDateTime updateTime;

    @TableLogic
    @TableField(value = "del_flag")
    private String delFlag;

    // 字段名常量
    public static final String ID = "id";
    public static final String USER_UUID = "user_uuid";
    public static final String STATUS = "status";
    public static final String CREATE_TIME = "create_time";
    public static final String DEL_FLAG = "del_flag";
}
```

## Dao 接口模板

```java
@Mapper
public interface IXxxDao extends BaseMapper<XxxEntity> {

    /**
     * 根据用户UUID查询列表
     */
    List<XxxEntity> listByUserUuid(@Param("userUuid") String userUuid);
}
```

## Service 接口模板

```java
public interface IXxxService {

    XxxResponseVO getById(Long id);

    List<XxxResponseVO> listByCondition(XxxRequestVO requestVO);

    Page<XxxResponseVO> pageByCondition(XxxRequestVO requestVO);

    Boolean save(XxxRequestVO requestVO);

    Boolean updateById(XxxRequestVO requestVO);

    Boolean deleteById(Long id);
}
```

## Service 实现模板

```java
@Service
@Slf4j
public class XxxServiceImpl implements IXxxService {

    @Autowired
    private IXxxDao xxxDao;

    @Override
    public XxxResponseVO getById(Long id) {
        XxxEntity entity = xxxDao.selectById(id);
        if (entity == null || "1".equals(entity.getDelFlag())) {
            throw new DataNotFoundException("数据不存在：" + id);
        }
        XxxBO bo = BeanHelper.copyProperties(entity, XxxBO.class);
        return BeanHelper.copyProperties(bo, XxxResponseVO.class);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Boolean save(XxxRequestVO requestVO) {
        // 1. VO → BO
        XxxBO bo = BeanHelper.copyProperties(requestVO, XxxBO.class);

        // 2. 业务处理
        bo.validateBeforeSave();

        // 3. BO → Entity
        XxxEntity entity = BeanHelper.copyProperties(bo, XxxEntity.class);

        // 4. 填充审计字段
        fillCreateAuditFields(entity);

        // 5. 持久化
        return xxxDao.insert(entity) > 0;
    }

    @Override
    public List<XxxResponseVO> listByCondition(XxxRequestVO requestVO) {
        List<XxxEntity> entities = xxxDao.selectList(
            Wrappers.<XxxEntity>lambdaQuery()
                .eq(XxxEntity::getDelFlag, "0")
                .orderByDesc(XxxEntity::getCreateTime)
        );
        return entities.stream()
            .map(e -> {
                XxxBO bo = BeanHelper.copyProperties(e, XxxBO.class);
                return BeanHelper.copyProperties(bo, XxxResponseVO.class);
            })
            .collect(Collectors.toList());
    }

    private void fillCreateAuditFields(XxxEntity entity) {
        entity.setCreateBy("system");
        entity.setCreateTime(LocalDateTime.now());
        entity.setUpdateBy("system");
        entity.setUpdateTime(LocalDateTime.now());
        entity.setDelFlag("0");
    }
}
```

## 命名约定

| 类型 | 规范 | 示例 |
|------|------|------|
| 类名 | 大驼峰 | `UserAdoptionRateBO` |
| 方法名 | 小驼峰 | `calculateAdoptionRate()` |
| 数据库字段 | 下划线 | `user_uuid`, `create_time` |
| 常量 | 全大写下划线 | `MAX_RETRY_COUNT` |
| URL 路径 | 小写连字符 | `/user-adoption-rate` |
