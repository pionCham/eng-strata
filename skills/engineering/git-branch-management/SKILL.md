---
name: git-branch-management
description: 管理 Git 分支与单仓/多子模块协作流程。用于基于主干创建特性分支、合入集成测试分支及通过平台 PR/MR 合入主干。
metadata:
  version: "2.2.0"
  skill_type: "procedural"
  tags: ["Git", "分支管理", "GitFlow", "子模块", "PR"]
---

# Git 分支与多模块协作管理

## 触发条件

- 在单仓或业务子模块准备开发 L2/L3 新功能或缺陷修复，需创建特性分支
- 将特性分支合入集成测试分支（如 `develop`）提交测试验证
- 推送分支并通过代码平台 Pull Request / Merge Request（PR/MR）合入主干
- 生产环境紧急 `hotfix/*` 修复

## 核心原则

1. **按需建分支，严格隔离父仓指针**：分支命名遵循项目 `kb-config.yaml`（如 `feat/<id-or-topic>`）；多子模块项目仅在本次实际有代码变更的子模块基于主干（`origin/main` 或 `origin/master`）创建同名分支，遵循 `project-directory-layout`，日常开发**禁止改动父仓主干（`main` / `master`）的 submodule 指针**，仅在提测合入 `develop` 且经用户明确确认时，允许在父仓 `develop` 分支**仅提交本次受影响子模块的 submodule commit ID**（提交信息 `update`），严禁顺带提交无关子模块。
2. **严禁本地直推主干**：严格遵守 `no-direct-master-commit`，严禁在 `main` / `master` 直接修改或本地合并后直推；合入主干一律通过代码平台 PR/MR 完成。
3. **特性分支单向合流**：合入 `develop` 提测后立即切回特性分支继续跟进反馈，防止后续提交误落 `develop`。
4. **知识库延迟切分支**：知识库仓开工前无需提前建空分支；待设计定稿或收尾复盘确认需落盘知识库改动时，通过 `python3 scripts/prepare_branch.py` 探测并切出同名特性分支。

## 输入输出

| 项 | 说明 |
| --- | --- |
| **输入** | 特性分支名（如 `feat/order-cancel` 或项目约定前缀）、受影响的仓库/子模块路径列表 |
| **输出** | 对齐的远端特性分支、提测合流记录及待审 PR/MR |

## 分支类型定义

| 分支类型 | 命名规则（示例） | 基于分支 | 合流方式与用途 |
|----------|----------|----------|----------------|
| **main / master** | `main`（或 `master`） | - | 主干稳定分支（受保护，仅允许通过平台 PR/MR 合并） |
| **develop** | `develop` | 主干 | 公共集成测试分支（可选，按团队发布流程决定） |
| **feat/\*** | `feat/{topic}`（可按项目自定义前缀） | `origin/main` | **标准需求开发分支**；推送远端创建 PR/MR |
| **fix/\*** | `fix/{topic}` | `origin/main` | 常规缺陷修复分支 |
| **hotfix/\*** | `hotfix/{id}` | `origin/main` | 生产紧急修复分支，经 PR/MR 合入主干并同步 `develop` |

## 工作流程

### 步骤 1：核对受影响模块并创建特性分支

仅对本次有代码改动的仓库或子模块创建同名分支（示例以 `origin/main` 为主干，`master` 项目按需替换）：

```bash
cd backend/order-service
git fetch origin
git checkout -b feat/order-timeout-cancel origin/main
git push -u origin feat/order-timeout-cancel
```

- 多子模块批量建分支脚本：`scripts/create-feature-branch.sh feat/order-timeout-cancel backend/order-service,frontend`
- 子模块协作细则见 `references/submodule-workflow.md`

### 步骤 2：日常提交与推送 PR/MR

```bash
git status                                     # 确认无 .docs/ 等临时文件误入
git commit -m "feat(order): <简述改动>"
git push origin feat/order-timeout-cancel      # 推送后在代码平台创建/更新 PR/MR
```

### 步骤 3：合入 `develop` 提测与父仓 `develop` 指针更新（按需递进）

1. **受影响仓库/子模块重建最新 `develop` 并合并推送**（须先确保特性分支已 commit 且工作区干净；若本地旧 `develop` 含未推送至 `origin/develop` 的独占提交，先告警确认再删）：

```bash
cd backend/order-service
git fetch origin
git branch -D develop                   # 确认无未推送本地独占提交后删除旧 develop
git checkout -b develop origin/develop
git merge --no-ff feat/order-timeout-cancel   # 若有冲突立即停止阻断，保留现场交用户手工解决
git push origin develop
```

2. **（可选，多子模块项目且用户确认推父仓时执行）更新父仓 `develop` 子模块指针**——**务必趁受影响子模块仍停在 `develop` 分支最新推送提交时执行，切勿先切回特性分支**：

```bash
cd /path/to/parent-repo
git status -sb                          # 确认父仓位于 develop 分支
git pull --ff-only origin develop       # 拉取远端最新，非快进或冲突立即阻断
git add backend/order-service           # 仅添加本次受影响的子模块
git commit -m "update" -- backend/order-service   # 路径限定提交，绝不顺带提交暂存区其他无关子模块
git push origin develop                 # 远端拒绝推送时立即阻断，严禁 --force
```

3. **切回特性分支继续开发**（无论仅执行第 1 步还是含第 2 步，收尾必做）：

```bash
git -C backend/order-service checkout feat/order-timeout-cancel
```

### 步骤 4：通过平台 PR/MR 合入主干发布

1. 确认受影响业务模块（及如有知识库改动的知识库仓）同名特性分支均已推送并通过真实验证。
2. 在代码平台审查并合并 PR/MR 至主干（**严禁本地直接直推主干**）；发版 Tag 与父仓 submodule 引用同步由发布流程统一执行。

## 工作流检查清单

- [ ] 仅在有实际改动的模块创建了特性分支；若更新父仓 `develop` 指针，仅提交了本次受影响子模块且未触碰父仓主干
- [ ] 分支基于最新远端主干切出，提交信息清晰规范
- [ ] 远端分支已推送并已创建对应 PR/MR；提测合并后已切回特性分支
- [ ] 全程未在本地直接向 `main` / `master` 提交或推送代码，遇冲突已阻断交由人工处理

## 参考资料

- `references/submodule-workflow.md` - 多子模块建分支与提测/发版协作说明
- `references/branch-commands.md` - 常用分支操作命令速查
- `references/version-management.md` - 版本号与发版标签约定
