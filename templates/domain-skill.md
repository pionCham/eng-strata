---
name: <domain-specific-purpose>
description: 开发或审查 <目标模块/业务域> 中的 <核心职责> 代码。适用于 <具体场景1>、<具体场景2>；不适用于 <无关场景>。
metadata:
  version: "1.0.0"
  skill_type: "procedural"
  tags: ["领域", "<业务域标签>", "<核心任务>"]
---

<!--
【模板使用说明 - 生成正式 SKILL.md 后删去本注释块】
- 用途与作用：领域 Skill 是“可执行的操作与审查手册（How to do）”，仅当某业务域存在高频、易错的标准化操作流程或审查清单时才孵化（门槛：同域累积 >= 3 条 ADR 或 >= 3 次跨需求边界问题）。
- 与 Baseline 的边界：系统现状全貌、能力表与业务背景存在 `knowledge/baseline/<domain>.md`（唯一事实源）；本 Skill 只写“如何按标准步骤实施、扩展哪些扩展点、如何核查边界违规”，需要背景时直接链接阅读 Baseline 与 ADR，禁止两处重复抄写！
- 落盘位置：`skills/domains/<domain-specific-purpose>/SKILL.md`（大小 < 5KB；详细清单放 `references/`）。
- 校验命令：`python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/domains/<domain-specific-purpose>`
-->

# <领域操作手册名称>

以当前代码为事实来源。本 Skill 只负责指导**如何按规范开发、扩展与审查**，系统当前全貌与历史决策请直接查阅关联知识库：
- 现状基线：`knowledge/baseline/<domain>.md`
- 生效 ADR：`knowledge/adr/`（见 `knowledge/INDEX.md`）

## 触发条件

- <需要按固定扩展步骤操作的场景 1>
- <需要按架构边界审查或重构的场景 2>
- **不适用**：<明确排除的无关场景>

## 核心原则

1. <开发操作铁律 1（聚焦动作边界，不展开长篇背景）>
2. <扩展路由或事务铁律 2>
3. <外部副作用或验证铁律 3>

## 输入输出

| 项 | 说明 |
| --- | --- |
| **输入** | 需求 Spec、受影响入口与调用链 |
| **输出** | 边界归属判定、符合领域约束的最小改动，或仅审查模式下的问题清单 |

## 工作流程

### 步骤 1：读取事实基线与按需参考

1. 先读 `knowledge/baseline/<domain>.md` 及 `knowledge/INDEX.md` 中该域生效 ADR，再用 CodeGraph / 源码核实当前签名。
2. 按当前任务类型按需加载 `references/`：
   - 新增/扩展实现步骤 → `references/extension-guide.md`（或对应步骤手册）
   - 跨领域/外部系统接入 → `references/external-integration.md`
   - 维护与架构审查 → `references/review-checklist.md`

### 步骤 2：声明归属与最小实施

1. 动代码前先明确改动归属哪一层/哪一个扩展点。
2. 按固定扩展清单做最小且完整的修改；不得顺手重构无关代码。

### 步骤 3：自检与真实验证

1. 对照 `references/review-checklist.md` 与定向搜索命令核查边界违规。
2. 遵循 `verification-before-completion` 执行编译与定向测试；仅审查任务不修改代码。

## 参考资料

- `references/architecture.md` - 分层边界与扩展点路由（仅留结构与钩子契约，不重复抄写业务现状）
- `references/external-integration.md` - 外部接入契约与依赖方向检查命令
- `references/review-checklist.md` - 高频边界问题与自检清单

<!--
【质量自检清单 - 提交前核对，完成后删除本注释块】
- [ ] 通过 `validate_skill.py`（0 错误、0 警告）且 `SKILL.md` < 5KB
- [ ] `description` 以动作动词开头并明确“适用/不适用”边界
- [ ] 未重复抄写 `knowledge/baseline/` 里的业务现状全貌
- [ ] 已同步更新仓库根 `INDEX.md` 与 `knowledge/INDEX.md`
-->
