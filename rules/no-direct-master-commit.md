---
name: no-direct-master-commit
description: 禁止在 main、master、develop 或游离态分支直接改码；动工前须核查并切回特性分支，对主干执行改历史操作前须二次确认
metadata:
  version: "1.3.0"
  severity: "mandatory"
  inject: "inline"
  tags: ["Git", "分支门禁", "分支保护", "安全", "团队协作"]
---

# 禁止直接在主干或集成分支改码

## 规则内容

禁止直接在 `main` / `master` 主干分支上修改代码，所有代码变更必须通过特性分支 + Pull Request / Merge Request 合入。

- **改码前强制分支门禁**：在任何仓库或业务模块修改代码前（含 L1 轻改动、提测后二轮修 Bug），必须先执行 `git status -sb` 核查目标仓库当前所在分支；若处于 `main`、`master`、`develop` 或 `detached HEAD`（游离态），**严禁直接修改代码**，必须先提示用户并切回对应特性分支（命名遵循项目 `kb-config.yaml`，如 `feat/*`）后再动手。
- **主干操作二次确认**：在 `main` / `master` 分支执行 `commit` / `push` / `merge` 或任何修改分支历史的操作前，必须按如下格式向用户二次确认（除非用户明确要求跳过）：
  `⚠️ 二次确认 | 当前分支: <main/master> | 即将执行: <git命令> | 是否继续？`

## 补充说明

### 例外情况

- 将已完成的特性分支合入 `develop` 提测时的正常 `git merge` 及冲突解决操作不受此限，但合并推送后应立即切回特性分支，避免后续修改误落 `develop`。
