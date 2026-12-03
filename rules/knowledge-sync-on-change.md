---
name: knowledge-sync-on-change
description: 需求设计定稿与开发收尾时，必须核对知识库术语、基线与架构决策的增量更新及旧结论废弃，禁止在主干或游离态直接提交知识库变更
metadata:
  version: "1.1.0"
  severity: "mandatory"
  tags: ["知识库", "ADR", "文档", "Git", "流程门禁"]
---

# 知识库随需求同步维护

## 规则内容

必须在 L2/L3 需求（常规功能迭代及跨模块/库表复杂需求）设计定稿与开发收尾两个时机核对 `knowledge/` 知识库变更，仅在用户确认 Diff 后写入对应的特性分支，严禁在 `main`、`master`、`develop` 或 `detached HEAD` 游离态直接提交。

## 补充说明

### 执行格式

- **准入约束**：只沉淀代码推不出来的业务术语（`glossary.md`）、模块最新全貌（`baseline/`）和长期架构决策（`adr/`）；不抄写可通过 CodeGraph 或源码直接检索的类名、方法签名与表字段清单。
- **冲突与废弃**：新决策推翻既有 ADR 或基线结论时，同步将旧 ADR Frontmatter 更新为 `status: superseded` 与 `superseded_by: <新文件>`，并在 `knowledge/INDEX.md` 移除失效入口。
- **命名与校验**：`adr/` 与 `specs/` 统一按 `YYYY-MM-DD-<kebab-topic>.md` 命名且带标准 YAML Frontmatter；落盘后须通过 `python3 scripts/validate_knowledge.py`。
- **延迟建分支防呆**：业务开工前无需提前为知识库仓建分支；确认需落盘写入或提交前，先执行 `python3 scripts/prepare_branch.py --detect` 探测当前有改动的业务分支名，**提示用户确认（允许自行调整）**后再执行 `python3 scripts/prepare_branch.py --branch <分支名>` 切分支，严禁在 `detached HEAD`、`main`、`master` 或 `develop` 直接写入提交。

### 例外情况

- L1 轻改动（单文件 BugFix、文案微调、无边界或规则变化）无需触发知识库更新。
- 复盘未命中纠偏、隐性工程陷阱、契约变更或术语歧义信号时，静默跳过，不强行产出文档。

### 边界澄清

- 未定稿 `status: draft` 草稿一律放 `knowledge/specs/drafts/`（已被 `.gitignore` 忽略）；确认定稿为 `status: approved` 后直接移入 `knowledge/specs/`（随特性分支入库，方便多人分模块或前后端拉取复用），**上线后不再做二次归档或状态流转**（仅方案取消/推翻时标 `deprecated`）。
