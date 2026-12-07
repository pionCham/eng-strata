---
type: adr                                 # 固定值: adr（必填）
domain: <domain-key>                      # 必填: 归属业务域（与 knowledge/INDEX.md 一致）
submodules:                               # 必填: 受影响的业务模块列表
  - backend/order-service
status: active                            # 必填: active（生效中）| superseded（已被替代）| deprecated（已废弃）
date: YYYY-MM-DD                          # 必填: 决策确立日期（须与文件名日期一致）
superseded_by: ""                         # 条件必填: 当 status=superseded 时，填替代本决议的新 ADR 文件名
related_spec: ""                          # 选填: 关联归档 Spec 相对路径（如 ../specs/YYYY-MM-DD-xxx.md）
tags:                                     # 必填: 至少 2 个精准检索标签
  - <标签1>
  - <标签2>
---

<!--
【模板使用说明 - 生成正式文档后可删去本注释块】
- 用途与作用：记录特定业务域/技术专题的“为什么这样定 + 什么绝对不能动”（判例档案），防止后续人与 AI 误破历史约束。
- 与 Rules 的边界：全仓无条件通用底线放 `rules/`；带业务背景与方案权衡的专题决策放 `knowledge/adr/`。
- 何时 & 如何生成：确立跨需求关键约束或推翻既有决策时，由 `strata-grill-spec`（设计定稿时）或 `strata-retro`（开发收尾时）按 `knowledge/adr/YYYY-MM-DD-<kebab-topic>.md` 生成，并同步登记进 `knowledge/INDEX.md`。
- 禁止写什么：禁止只写结论不写“为什么放弃备选方案”；禁止把一次性需求明细塞进 ADR；推翻旧决议时严禁漏标旧文件 `status: superseded`。
-->

# <决策标题>

## 背景

<用 2–4 句话交代触发该决策的真实业务或技术约束，只写“看源码推不出来的背景”>

## 决策结论

1. <清晰、可执行的已确立决策 1>
2. <清晰、可执行的已确立决策 2>

## 关键约束

- **必须**：<违反会导致数据错乱、边界泄漏或线上故障的硬要求>
- **禁止**：<明确禁止的绕路写法或高危操作>

## 放弃的备选方案

- **<备选方案 A>**：<为什么看似更简单却放弃——给出具体代价或风险>
- **<备选方案 B>**：<放弃原因>

## 影响与替代说明

- **对现网/既有模块的影响**：<受影响的调用方、兼容要求或配套基线更新>
- **替代关系**：<若推翻旧 ADR，写明“替代 `YYYY-MM-DD-old.md`”，并同步更新旧文件 Frontmatter 的 `status: superseded` 与 `superseded_by`>

---

## 质量自检清单（提交前核对，通过后可删除本节）

- [ ] 文件名符合 `YYYY-MM-DD-<kebab-topic>.md`，Frontmatter 通过 `python3 scripts/validate_knowledge.py`
- [ ] 写清了“为什么不选备选方案”和“违反约束的具体后果”
- [ ] 已同步登记到 `knowledge/INDEX.md`（若推翻旧 ADR，已更新旧文件状态并从生效列表移出）
- [ ] 未与现有 `rules/` 或其他生效 ADR 矛盾
