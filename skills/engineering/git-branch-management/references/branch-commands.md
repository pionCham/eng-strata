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

## 2. 合入 `develop` 提测（可选）

```bash
cd backend/order-service
git fetch origin
git checkout develop && git pull origin develop
git merge --no-ff feat/order-timeout-cancel
git push origin develop
git checkout feat/order-timeout-cancel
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
