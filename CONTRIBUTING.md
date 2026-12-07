# 开源贡献指南（Contributing）

欢迎向 **Agent KB Kit** 提交 PR 或 Issue，共同完善通用规则、工程技能、多 IDE 适配脚本与文档。

> 如果你是在自己的业务项目中落地定制、接入业务域或维护日常知识库，请阅读 [落地与定制指南 (GUIDE.md)](GUIDE.md)。
>
> 导航：[项目概览](README.md) · [落地指南](GUIDE.md) · [全仓索引](INDEX.md) · [知识库路由](knowledge/INDEX.md)

---

## 1. 分支与提交流程

- 严禁在 `main`、`master`、`develop` 或 `detached HEAD` 直接提交；所有改动请基于主干切出特性分支（如 `feat/<topic>`、`fix/<topic>`、`docs/<topic>`）并通过 PR 合入。
- 在知识库或本仓落盘改动前，可使用 [`scripts/prepare_branch.py`](scripts/prepare_branch.py) 安全切分支。
- 保持单次 PR 聚焦单一主题，不夹带无关重构或临时文件。

---

## 2. Skills 与 Rules 编写规范

### Skills 四分类落点

| 分类目录 | 适用范围 |
| :--- | :--- |
| [`skills/workflow/`](skills/workflow/) | 全项目端到端研发主干流程（已锁定为 3 阶段，仅迭代优化，一般不新增） |
| [`skills/engineering/`](skills/engineering/) | 跨业务域通用的工程与技术栈能力（欢迎贡献 Go / Python / TypeScript 等通用技能） |
| [`skills/frontend/`](skills/frontend/) | 前端架构规范、组件/路由约束与脚手架插槽 |
| [`skills/domains/`](skills/domains/) | 特定业务域操作与审查手册（仅在存在通用示范价值时纳入本仓） |

### 格式与索引要求

- **目录与命名**：统一使用 `kebab-case`；Skill 主指令文件统一使用大写 **`SKILL.md`**（兼容大小写敏感文件系统及各 AI 工具自动发现）。
- **篇幅控制**：单个 `SKILL.md` 控制在 `< 5KB`，详细参考材料拆入同级 `references/` 目录；Skill 中只写操作步骤与审查边界，不重复抄写 `knowledge/baseline/` 现状。
- **Rule 规范**：平铺于 [`rules/`](rules/)，保持单条规则原子化，在 Frontmatter 中显式声明 `metadata.inject: inline | one-line | off`。
- **同步索引**：新增、重命名或归档 Skill / Rule 后，必须同步更新根 [`INDEX.md`](INDEX.md)（若涉及示例业务域，同时更新 [`knowledge/INDEX.md`](knowledge/INDEX.md)）。
- **脚本零依赖**：[`scripts/`](scripts/) 下的所有脚本必须保持纯 Python 3.8+ 标准库可运行（可将 `PyYAML` 作为可选加速项，不可作为强依赖）。

---

## 3. 提交前必跑校验（0 错误通过）

修改或新增任意知识库文档、Skill、Rule 或脚本后，提交 PR 前必须运行以下校验并确保全部 0 错误通过：

```bash
# 1. 校验知识库（Frontmatter / 状态 / scope / knowledge/INDEX.md 完整性 / 废弃残留 / 断链）
python3 scripts/validate_knowledge.py --strict

# 2. 递归校验全部 Skills（或指定单个 Skill 目录）
python3 skills/engineering/skill-creator/scripts/validate_skill.py --all skills/
python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/<category>/<skill-name>

# 3. 校验全部 Rules（或指定单个 Rule）
python3 skills/engineering/skill-creator/scripts/validate_rule.py --all rules/
```

若改动涉及 `rules/`、`skills/` 或 `scripts/sync_ide.py`，建议额外执行一次 `--dry-run` 验证多 IDE 编译与软链逻辑：

```bash
python3 scripts/sync_ide.py --ide antigravity --target . --scope fullstack --dry-run
```

---

## 4. 版本演进与废弃规范

- **版本变更**：错别字或示例微调不升版本；功能增强升 `MINOR`；不兼容变更升 `MAJOR` 并附迁移说明。
- **Skill 废弃**：在原 `SKILL.md` 顶部注明废弃日期、原因与替代路径后移入 `skills/_archive/`（扫描器自动跳过），并在 [`INDEX.md`](INDEX.md) 同步说明。
- **ADR 替代**：新 ADR 推翻旧 ADR 时，将旧文件 Frontmatter 更新为 `status: superseded` 与 `superseded_by: <新文件名>`，并从 [`knowledge/INDEX.md`](knowledge/INDEX.md) 生效列表移出（由 `validate_knowledge.py` 强制检查无残留）。
