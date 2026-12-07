# 多子模块（Git Submodule / Multi-Repo）分支工作流

## 核心纪律

1. **按需在子模块建分支**：只对本次有代码修改的子模块（如 `backend/order-service`、`frontend`）基于远端主干（`origin/main` 或 `origin/master`）切出同名特性分支；无改动的子模块保持不动。
2. **区分父仓 `develop` 提测指针与主干发版指针**：遵循 `project-directory-layout`，日常开发**禁止改动父仓主干（`main` / `master`）的 submodule 指针**；仅在提测合入子模块 `develop` 后且经用户明确选择时，才在父仓 `develop` 分支通过路径限定提交（`git commit -m "update" -- <仅本次受影响子模块>`）更新本次改动模块的 submodule commit ID（**先提交父仓指针，再将子模块切回特性分支**），严禁误带父仓暂存区中其他无关模块。
3. **知识库按需延迟建分支**：知识库仓仅在确认需落盘 Spec / ADR / Baseline / Skill 改动时，执行 `python3 scripts/prepare_branch.py --detect` 探测并切出同名特性分支，随业务 PR/MR 同步合并。
4. **严禁本地直推主干**：所有子模块合并主干均通过代码平台 PR/MR 完成。

## 检测与状态查看

```bash
# 查看各子模块当前检出提交
git submodule status

# 查看某个具体业务子模块的分支与状态
git -C backend/order-service status -sb
git -C backend/order-service branch -a
```

## 影响范围规划模板

```markdown
### 需求分支名：`feat/order-timeout-cancel`

| 子模块路径 | 涉及改动 | 分支动作 |
|------------|----------|----------|
| `backend/common-api` | 公共 DTO / 枚举 | 基于远端主干切 `feat/order-timeout-cancel` |
| `backend/order-service` | 核心业务实现 | 基于远端主干切 `feat/order-timeout-cancel` |
| `frontend` | 页面交互与路由 | 基于远端主干切 `feat/order-timeout-cancel` |
| `eng-strata` | Spec / ADR / Baseline（按需） | 落盘前由 `prepare_branch.py` 切 `feat/order-timeout-cancel` |
```

## 多子模块标准操作对照

| 阶段 | 操作方式 |
|------|----------|
| **1. 创建开发分支** | 在每个受影响子模块执行 `git fetch origin && git checkout -b feat/order-timeout-cancel origin/main && git push -u origin feat/order-timeout-cancel` |
| **2. 提交测试环境** | 若有 `develop` 分支，在受影响子模块 `git fetch origin`、确认旧本地 `develop` 无未推送独占提交后删旧重建 `git branch -D develop && git checkout -b develop origin/develop` → `git merge --no-ff feat/order-timeout-cancel`（冲突即阻断）→ `git push origin develop`；若用户选择同步父仓，**趁子模块停在 `develop`** 在父仓 `develop` 执行 `git pull --ff-only origin develop` + `git add <受影响子模块>` + `git commit -m "update" -- <受影响子模块>` + `git push origin develop`；最后全部子模块切回特性分支 |
| **3. 合并主干发布** | 推送最新特性分支提交，在代码平台审查并合并关联的全部子模块 PR/MR（有跨模块依赖时先合公共底层模块） |
