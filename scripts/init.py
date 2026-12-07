#!/usr/bin/env python3
"""
EngStrata 交互式初始化向导（零第三方依赖）

将“克隆后的多步手工接入”压缩为一条命令（支持交互问答或 --non-interactive 参数驱动）：
  1. 生成/更新项目级配置 strata.yaml（项目名 / 仓库形态 / 路径前缀 / 分支规范 / 主技术栈）
  2. 可选清理内置的 order-fulfillment 演示域并重置干净的 knowledge/INDEX.md 与 glossary.md
  3. 可选移除 Java/MyBatis 专属技能（适用于非 Java 技术栈团队）
  4. 可选向目标业务仓 .git/info/exclude 幂等追加本机忽略项，避免污染业务仓 git status
  5. 自动调用 scripts/sync_ide.py 同步目标 AI 工具的 Skills 与分级 Rules（含 --scope）
  6. 自动运行 scripts/validate_knowledge.py --strict 验证知识库零错误就绪

用法示例:
  # 交互式引导（推荐）
  python3 eng-strata/scripts/init.py

  # 预览变更而不写入磁盘
  python3 eng-strata/scripts/init.py --dry-run

  # 非交互一键初始化（适合自动化或脚本调用）
  python3 eng-strata/scripts/init.py --non-interactive \
    --project-name mall-platform --repo-mode multi-repo --main-branch master \
    --branch-pattern "feat/<id>" --clean-demo --ide antigravity --scope backend --exclude
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

VALID_REPO_MODES = ("single-repo", "monorepo", "multi-repo")
VALID_IDES = ("antigravity", "codex", "dsh", "claude", "cursor", "qoder", "codebuddy", "none")
VALID_SCOPES = ("backend", "frontend", "fullstack")

IDE_EXCLUDE_PATHS: Dict[str, List[str]] = {
    "antigravity": ["AGENTS.md", ".agents/skills.json", ".agents/skills/", ".agents/rules/"],
    "codex": ["AGENTS.md", ".agents/skills/"],
    "dsh": ["AGENTS.md", ".dsh/skills/"],
    "claude": ["CLAUDE.md", ".claude/skills/"],
    "cursor": ["AGENTS.md", ".cursor/skills/"],
    "qoder": ["AGENTS.md", ".qoder/skills/"],
    "codebuddy": ["AGENTS.md", ".codebuddy/settings.json"],
    "none": [],
}

DEMO_FILES = [
    "knowledge/baseline/order-fulfillment.md",
    "knowledge/adr/2026-01-15-order-cancel-idempotency.md",
    "knowledge/specs/2026-01-20-order-timeout-auto-cancel.md",
]
DEMO_DIRS = [
    "skills/domains/order-fulfillment-lifecycle",
]
JAVA_SKILL_DIR = "skills/engineering/java-mybatis-crud-generator"

CLEAN_KNOWLEDGE_INDEX = """# 知识库总路由地图（Knowledge Index）

> **三层渐进检索机制**：
> 1. **先查本表（路由层）**：按业务域或涉及模块定位对应的 `Baseline`（现状全貌）、生效 `ADR`（决策与边界）与配套领域 `Skill`（操作手册）；
> 2. **再查 Frontmatter（精确过滤）**：所有 `baseline` / `adr` / `specs` 顶部均带标准 YAML Frontmatter（`domain`、`submodules`、`status`、`tags`），支持按模块与生效状态快速过滤；
> 3. **最后核对源码（真相层）**：类路径、方法签名与表字段一律优先通过 CodeGraph（未安装时用 `rg` / `grep`）或源码实时核实，不以文档替代源码。

- 全局术语字典：[glossary.md](glossary.md)（首次接触项目或遇到专有名词歧义时先查）

---

## 一、全项目业务域路由表（可插拔拓展）

> **接入新业务域只需 3 步**：① 复制 `templates/baseline.md` 新增 `knowledge/baseline/<domain>.md`；② 在下表登记一行；③ 运行 `python3 scripts/validate_knowledge.py --strict` 校验通过。**有知识库不一定需要建领域 Skill**，只有存在高频易错标准化操作步骤时才按门槛孵化。

| 业务域（`domain`） | 覆盖模块（`submodules`） | 现状基线（唯一事实源） | 生效 ADR（决策判例） | 配套操作 Skill（按需存在） | 状态 |
| --- | --- | --- | --- | --- | --- |
| `<your-domain>` | `<module-path>` | *待首笔 L2/L3 需求时按 `templates/baseline.md` 建立* | *按需沉淀* | *暂无（仅需知识库即可）* | 预留拓展插槽 |

---

## 二、生效 ADR 速查（仅列 `status: active`）

| 日期 | 业务域 | 决策文件 | 一句话核心约束 |
| --- | --- | --- | --- |
| *待沉淀* | - | *按 `templates/adr.md` 创建后在此登记* | - |

---

## 三、近期定稿 Spec 快照（无需手工登记，按需查阅）

> 定稿 Spec 直接以 `status: approved` 落入 `knowledge/specs/YYYY-MM-DD-<topic>.md`，日常按文件名或 `grep` 检索即可。

---

## 四、给 AI 与开发的快速检索命令

```bash
# 按模块检索相关基线与生效 ADR
grep -rn "<module-name>" knowledge/baseline/ knowledge/adr/

# 仅列出全部生效中的 ADR（自动过滤已废弃/已被替代的旧决议）
grep -rl "^status: active" knowledge/adr/

# 按标签检索术语与历史 Spec
grep -rn "<keyword>" knowledge/
```
"""

CLEAN_GLOSSARY = """# 项目领域术语表（Glossary）

> **维护约定**：本文档始终保持最新，按业务域分节追加。只收录**容易引发人机认知歧义的专有名词**，不收录通用技术名词，不抄写具体类名或全表字段（以 CodeGraph 和源码为准）。

## 1. 工程协作与知识库通用概念

- **任务分级（L1 / L2 / L3）**：`L1` 为单文件 BugFix、排障定位或文案微调（直接修改并真实验证）；`L2` 为 1–3 模块常规功能迭代（走精简版 `strata-grill-spec` ≤ 60 行 → `strata-implement` → `strata-retro`）；`L3` 为跨多模块、复杂库表变更或外部系统联动需求（完整执行 `strata-grill-spec` → `strata-implement` → `strata-retro` 闭环）。
- **开发范围（`scope`）**：支持 `backend` / `frontend` / `fullstack` 三档，通过 `sync_ide.py --scope` 配置为本机默认值，并与 Spec `submodules` 取交集形成 `strata-implement` 的写入白名单，防止多人/前后端并行协作越界改码。
- **Baseline（模块现状基线）**：`knowledge/baseline/` 下按业务域维护的唯一静态事实源，描述当前职责边界、核心能力全貌、关键不变量与外部依赖，供新人 3 分钟上手和 AI 检索背景。
- **ADR（Architecture Decision Record）**：`knowledge/adr/` 下按 `YYYY-MM-DD-<topic>.md` 命名的架构/业务判例档案，记录“背景 + 备选方案权衡 + 关键约束”；被新决策推翻时标 `status: superseded` 与 `superseded_by`。
- **Spec（需求施工蓝图）**：`knowledge/specs/` 下单次 L2/L3 需求的动态变更单；未定稿放 `drafts/`（`status: draft`，不入库），确认定稿直接以 `status: approved` 移入 `specs/`，上线后不再二次归档。

## 2. 业务域专有名词（按需拓展）

> 当各业务域在需求澄清或复盘中出现易歧义专有名词时，按业务域新增分节追加。
"""


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def detect_default_repo_mode(root: Path) -> str:
    parent = root.parent
    if (parent / ".gitmodules").is_file():
        return "multi-repo"
    if (parent / ".git").exists():
        return "monorepo"
    return "single-repo"


def detect_default_main_branch(target_dir: Path, root: Path) -> str:
    for probe in (target_dir, root):
        for candidate in ("main", "master"):
            proc = subprocess.run(
                ["git", "-C", str(probe), "rev-parse", "--verify", "--quiet", f"origin/{candidate}"],
                capture_output=True,
                text=True,
            )
            if proc.returncode == 0:
                return candidate
        for candidate in ("main", "master"):
            proc = subprocess.run(
                ["git", "-C", str(probe), "rev-parse", "--verify", "--quiet", candidate],
                capture_output=True,
                text=True,
            )
            if proc.returncode == 0:
                return candidate
    return "main"


def prompt_text(question: str, default: str) -> str:
    raw = input(f"{question} [默认: {default}]: ").strip()
    return raw if raw else default


def prompt_choice(question: str, options: List[str], default: str) -> str:
    display = "/".join(options)
    while True:
        raw = input(f"{question} ({display}) [默认: {default}]: ").strip().lower()
        if not raw:
            return default
        if raw in options:
            return raw
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print(f"  ⚠️  请输入有效选项：{display}")


def prompt_yes_no(question: str, default: bool) -> bool:
    hint = "Y/n" if default else "y/N"
    while True:
        raw = input(f"{question} [{hint}]: ").strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("  ⚠️  请输入 y 或 n")


def render_strata_config(
    project_name: str,
    repo_mode: str,
    primary_stack: str,
    backend_prefixes: List[str],
    frontend_prefixes: List[str],
    main_branch: str,
    branch_pattern: str,
) -> str:
    protected = [main_branch]
    for b in ("main", "master", "develop"):
        if b not in protected:
            protected.append(b)
    be_yaml = "\n".join(f'    - "{p}"' for p in backend_prefixes)
    fe_yaml = "\n".join(f'    - "{p}"' for p in frontend_prefixes)
    prot_yaml = "\n".join(f'    - "{p}"' for p in protected)
    return (
        "# EngStrata — 项目级声明配置\n"
        "# 由 scripts/init.py 生成；后续可直接编辑本文件并重跑 scripts/sync_ide.py。\n\n"
        "project:\n"
        f'  name: "{project_name}"\n'
        f'  repo_mode: "{repo_mode}"\n'
        f'  primary_stack: "{primary_stack}"\n\n'
        "paths:\n"
        "  backend_prefixes:\n"
        f"{be_yaml}\n"
        "  frontend_prefixes:\n"
        f"{fe_yaml}\n\n"
        "git:\n"
        f'  main_branch: "{main_branch}"\n'
        f'  feature_branch_pattern: "{branch_pattern}"\n'
        "  protected_branches:\n"
        f"{prot_yaml}\n\n"
        "rules:\n"
        '  block_marker_prefix: "ENG_STRATA"\n'
        "  inline_max_bytes: 2000\n"
    )


def clean_demo_assets(root: Path, dry_run: bool) -> None:
    for rel in DEMO_FILES:
        p = root / rel
        if p.exists():
            if dry_run:
                print(f"  [DRY-RUN] 删除示例文件: {rel}")
            else:
                p.unlink()
                print(f"  🧹 已删除示例文件: {rel}")
    for rel in DEMO_DIRS:
        p = root / rel
        if p.exists():
            if dry_run:
                print(f"  [DRY-RUN] 删除示例目录: {rel}")
            else:
                shutil.rmtree(p)
                print(f"  🧹 已删除示例目录: {rel}")

    if dry_run:
        print("  [DRY-RUN] 重置 knowledge/INDEX.md 与 knowledge/glossary.md 为空白起步版")
    else:
        (root / "knowledge" / "INDEX.md").write_text(CLEAN_KNOWLEDGE_INDEX, encoding="utf-8")
        (root / "knowledge" / "glossary.md").write_text(CLEAN_GLOSSARY, encoding="utf-8")
        print("  ✅ 已重置 knowledge/INDEX.md 与 knowledge/glossary.md")

    root_index = root / "INDEX.md"
    if root_index.is_file():
        content = root_index.read_text(encoding="utf-8")
        updated = re.sub(
            r"^\| order-fulfillment-lifecycle \|.*\n",
            "| *按需孵化* | `skills/domains/` | - | 业务域达门槛后按 `templates/domain-skill.md` 孵化 |\n",
            content,
            flags=re.MULTILINE,
        )
        updated = updated.replace("（示例：`order-fulfillment.md`）", "（按 `templates/baseline.md` 建立）")
        if updated != content:
            if dry_run:
                print("  [DRY-RUN] 更新 INDEX.md 移除 order-fulfillment-lifecycle 示例行")
            else:
                root_index.write_text(updated, encoding="utf-8")
                print("  ✅ 已更新根 INDEX.md（移除演示域行）")


def remove_java_skill(root: Path, dry_run: bool) -> None:
    java_dir = root / JAVA_SKILL_DIR
    if java_dir.exists():
        if dry_run:
            print(f"  [DRY-RUN] 移除 Java 技能目录: {JAVA_SKILL_DIR}")
        else:
            shutil.rmtree(java_dir)
            print(f"  🧹 已移除 Java 技能目录: {JAVA_SKILL_DIR}")
    root_index = root / "INDEX.md"
    if root_index.is_file():
        content = root_index.read_text(encoding="utf-8")
        updated = re.sub(r"^\| java-mybatis-crud-generator \|.*\n", "", content, flags=re.MULTILINE)
        if updated != content:
            if dry_run:
                print("  [DRY-RUN] 更新 INDEX.md 移除 java-mybatis-crud-generator 行")
            else:
                root_index.write_text(updated, encoding="utf-8")
                print("  ✅ 已更新根 INDEX.md（移除 Java 技能行）")


def append_git_exclude(root: Path, target_dir: Path, ide: str, dry_run: bool) -> None:
    proc = subprocess.run(
        ["git", "-C", str(target_dir), "rev-parse", "--git-path", "info/exclude"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        print(f"  ℹ️  目标目录非 Git 仓库，跳过 .git/info/exclude 配置: {target_dir}")
        return

    exclude_path = Path(proc.stdout.strip())
    if not exclude_path.is_absolute():
        exclude_path = (target_dir / exclude_path).resolve()

    entries: List[str] = []
    try:
        rel_kb = root.resolve().relative_to(target_dir.resolve()).as_posix()
        if rel_kb and rel_kb != ".":
            entries.append(rel_kb.rstrip("/") + "/")
    except ValueError:
        pass
    entries.extend(IDE_EXCLUDE_PATHS.get(ide, []))

    existing_lines = set()
    existing_text = ""
    if exclude_path.is_file():
        existing_text = exclude_path.read_text(encoding="utf-8", errors="ignore")
        existing_lines = {line.strip() for line in existing_text.splitlines()}

    to_add = [item for item in dict.fromkeys(entries) if item not in existing_lines]
    if not to_add:
        print(f"  ✅ {exclude_path} 已包含全部忽略项，无需重复追加")
        return

    if dry_run:
        print(f"  [DRY-RUN] 将向 {exclude_path} 追加忽略项: {', '.join(to_add)}")
        return

    exclude_path.parent.mkdir(parents=True, exist_ok=True)
    prefix = "" if (not existing_text or existing_text.endswith("\n")) else "\n"
    block = f"{prefix}\n# Local EngStrata & IDE files (added by init.py)\n" + "\n".join(to_add) + "\n"
    with exclude_path.open("a", encoding="utf-8") as fh:
        fh.write(block)
    print(f"  ✅ 已向 {exclude_path} 追加 {len(to_add)} 条本机忽略规则")


def run_step_script(cmd: List[str], label: str) -> int:
    print(f"\n▶️  {label}: {' '.join(cmd)}", flush=True)
    proc = subprocess.run(cmd)
    return proc.returncode


def main() -> None:
    root = repo_root()
    default_mode = detect_default_repo_mode(root)

    parser = argparse.ArgumentParser(description="EngStrata 交互式初始化向导（零第三方依赖）")
    parser.add_argument("--non-interactive", action="store_true", help="跳过交互问答，直接使用命令行参数与默认值")
    parser.add_argument("--project-name", default=None, help="项目名称")
    parser.add_argument("--repo-mode", choices=list(VALID_REPO_MODES), default=None, help="仓库形态")
    parser.add_argument("--target", default=None, help="目标工作区根目录（默认按 repo-mode 自动推断）")
    parser.add_argument("--backend-prefixes", default=None, help="后端路径前缀，逗号分隔（默认 backend/,services/）")
    parser.add_argument("--frontend-prefixes", default=None, help="前端路径前缀，逗号分隔（默认 front,frontend/,web/）")
    parser.add_argument("--main-branch", default=None, help="主干分支名（main 或 master）")
    parser.add_argument("--branch-pattern", default=None, help="特性分支命名示例（默认 feat/<id-or-topic>）")
    parser.add_argument("--no-java", action="store_true", help="移除内置 Java/MyBatis CRUD 技能（非 Java 团队适用）")
    parser.add_argument("--clean-demo", action="store_true", help="清理内置 order-fulfillment 演示域并重置空白索引")
    parser.add_argument("--ide", choices=list(VALID_IDES), default=None, help="要同步的 AI 工具（传 none 跳过同步）")
    parser.add_argument("--scope", choices=list(VALID_SCOPES), default=None, help="本机默认开发范围")
    parser.add_argument("--exclude", dest="do_exclude", action="store_true", default=None, help="自动追加忽略规则至业务仓 .git/info/exclude")
    parser.add_argument("--no-exclude", dest="do_exclude", action="store_false", help="不修改业务仓 .git/info/exclude")
    parser.add_argument("--dry-run", action="store_true", help="仅预览所有初始化动作，不修改任何文件")
    args = parser.parse_args()

    interactive = (not args.non_interactive) and sys.stdin.isatty()

    print("=" * 60)
    print("🚀 EngStrata 交互式初始化向导")
    print("=" * 60)

    repo_mode = args.repo_mode
    if not repo_mode:
        if interactive:
            repo_mode = prompt_choice(
                "1. 仓库形态 [1:single-repo 单仓 / 2:monorepo 单仓多模块 / 3:multi-repo 父仓多子模块]",
                list(VALID_REPO_MODES),
                default_mode,
            )
        else:
            repo_mode = default_mode

    if args.target:
        target_dir = Path(args.target).resolve()
    else:
        target_dir = root.resolve() if repo_mode == "single-repo" else root.parent.resolve()

    default_name = target_dir.name if target_dir.name else "my-project"
    project_name = args.project_name or (prompt_text("2. 项目名称", default_name) if interactive else default_name)

    default_main = detect_default_main_branch(target_dir, root)
    main_branch = args.main_branch or (prompt_text("3. 主干分支名 (main/master)", default_main) if interactive else default_main)

    branch_pattern = args.branch_pattern or (
        prompt_text("4. 特性分支命名规范示例", "feat/<id-or-topic>") if interactive else "feat/<id-or-topic>"
    )

    be_raw = args.backend_prefixes or (
        prompt_text("5. 后端目录前缀（逗号分隔）", "backend/,services/") if interactive else "backend/,services/"
    )
    fe_raw = args.frontend_prefixes or (
        prompt_text("6. 前端目录前缀（逗号分隔）", "front,frontend/,web/") if interactive else "front,frontend/,web/"
    )
    backend_prefixes = [x.strip() for x in be_raw.split(",") if x.strip()] or ["backend/"]
    frontend_prefixes = [x.strip() for x in fe_raw.split(",") if x.strip()] or ["frontend/"]

    keep_java = not args.no_java
    if not args.no_java and interactive and (root / JAVA_SKILL_DIR).exists():
        keep_java = prompt_yes_no("7. 是否保留 Java/MyBatis CRUD 工程技能？", default=True)
    primary_stack = "java" if keep_java else "generic"

    clean_demo = args.clean_demo
    if not args.clean_demo and interactive and any((root / f).exists() for f in DEMO_FILES):
        clean_demo = prompt_yes_no("8. 是否清理内置 order-fulfillment 演示域（清空以便立刻建自己的业务域）？", default=False)

    ide = args.ide or (
        prompt_choice("9. 选择要同步的 AI 编程工具（输入 none 可跳过）", list(VALID_IDES), "antigravity")
        if interactive
        else "antigravity"
    )

    scope = args.scope or (
        prompt_choice("10. 本机默认开发范围", list(VALID_SCOPES), "fullstack")
        if interactive and ide != "none"
        else "fullstack"
    )

    do_exclude = args.do_exclude
    if do_exclude is None:
        if target_dir.resolve() != root.resolve() and (target_dir / ".git").exists():
            do_exclude = prompt_yes_no("11. 是否追加忽略项至目标仓 .git/info/exclude（防污染 git status）？", default=True) if interactive else False
        else:
            do_exclude = False

    # Step 1: 写 strata.yaml
    print("\n📝 步骤 1/4：生成 strata.yaml")
    cfg_content = render_strata_config(
        project_name=project_name,
        repo_mode=repo_mode,
        primary_stack=primary_stack,
        backend_prefixes=backend_prefixes,
        frontend_prefixes=frontend_prefixes,
        main_branch=main_branch,
        branch_pattern=branch_pattern,
    )
    cfg_path = root / "strata.yaml"
    if args.dry_run:
        print(f"  [DRY-RUN] 将写入 {cfg_path}:\n" + "\n".join(f"    {line}" for line in cfg_content.splitlines()))
    else:
        cfg_path.write_text(cfg_content, encoding="utf-8")
        print(f"  ✅ 已写入 {cfg_path}")

    # Step 2: 按需清理演示域 / Java 技能 / 写 git exclude
    print("\n🧹 步骤 2/4：按选项裁剪示例与配置本机忽略")
    if clean_demo:
        clean_demo_assets(root, args.dry_run)
    else:
        print("  ℹ️  保留 order-fulfillment 示例域（随时可重新执行 --clean-demo 清理）")
    if not keep_java:
        remove_java_skill(root, args.dry_run)
    if do_exclude:
        append_git_exclude(root, target_dir, ide, args.dry_run)

    # Step 3: 同步 IDE Skills 与 Rules
    print("\n🔌 步骤 3/4：同步 AI 工具 Skills 与分级 Rules")
    if ide == "none":
        print("  ℹ️  已跳过 IDE 同步（后续可随时运行 python3 scripts/sync_ide.py --ide <工具>）")
    else:
        sync_cmd = [
            sys.executable,
            str(root / "scripts" / "sync_ide.py"),
            "--ide",
            ide,
            "--target",
            str(target_dir),
            "--scope",
            scope,
        ]
        if args.dry_run:
            sync_cmd.append("--dry-run")
        rc = run_step_script(sync_cmd, "运行 sync_ide.py")
        if rc != 0:
            print("❌ sync_ide.py 执行失败，请检查上述输出。")
            sys.exit(rc)

    # Step 4: 运行知识库严格校验
    print("\n🔍 步骤 4/4：运行知识库质量校验")
    if args.dry_run:
        print("  [DRY-RUN] 将运行 python3 scripts/validate_knowledge.py --strict")
    else:
        val_cmd = [sys.executable, str(root / "scripts" / "validate_knowledge.py"), "--strict"]
        rc = run_step_script(val_cmd, "运行 validate_knowledge.py --strict")
        if rc != 0:
            print("❌ 知识库校验未通过，请按提示排查。")
            sys.exit(rc)

    print("\n" + "=" * 60)
    if args.dry_run:
        print("👀 [DRY-RUN] 预览完成，未对文件系统做任何修改。")
    else:
        print("🎉 EngStrata 初始化完成！")
        print(f"   工作区目录 : {target_dir}")
        print(f"   默认范围   : scope={scope}（随时可用 sync_ide.py --scope 切换）")
        print("   下一步     : 用 AI IDE 打开工作区根目录，新开对话输入 /strata-grill-spec 即可开始体验。")
    print("=" * 60)


if __name__ == "__main__":
    main()
