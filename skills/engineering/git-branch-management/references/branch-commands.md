# 分支操作命令速查

## 1. 创建并推送特性分支

```bash
# 单个仓库或子模块（若主干为 master，请将 origin/main 替换为 origin/master）
git -C backend/order-service fetch origin
git -C backend/order-service checkout -b feat/order-timeout-cancel origin/main
git -C backend/order-service push -u origin feat/order-timeout-cancel

# 多业务子模块批量创建（不改动父仓指针）
bash scripts/create-feature-branch.sh feat/order-timeout-cancel backend/order-service,frontend
```

## 2. 重建最新 `develop` 合并提测并同步父仓 `develop` 指针（可选）

```bash
# 2.1 受影响业务模块：删旧本地 develop → 拉取最新 → 合并 → 推送（遇冲突立即停止阻断）
cd backend/order-service
git fetch origin
git branch -D develop
git checkout -b develop origin/develop
git merge --no-ff feat/order-timeout-cancel
git push origin develop

# 2.2 （可选，多子模块项目）趁子模块停在 develop，在父仓 develop 仅提交本次受影响模块的 submodule commit ID
cd /path/to/parent-repo
git pull --ff-only origin develop
git add backend/order-service
git commit -m "update" -- backend/order-service
git push origin develop

# 2.3 收尾切回特性分支继续开发
git -C backend/order-service checkout feat/order-timeout-cancel
```

## 3. 个人本地临时试验分支（可选）

```bash
git checkout feat/order-timeout-cancel
git checkout -b local/exp
# 验证通过后合回特性分支
git checkout feat/order-timeout-cancel && git merge local/exp && git branch -d local/exp
```

## 4. 分支查看与合并后清理

```bash
# 查看本地及远端分支
git branch -a

# PR/MR 合入主干后，清理本地已合并特性分支
git fetch origin --prune
git branch -d feat/order-timeout-cancel
```
