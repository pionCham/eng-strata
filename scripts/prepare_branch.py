#!/usr/bin/env python3
"""
知识库按需延迟建分支前置脚本（零第三方依赖）

解决场景：
  日常需求开工时，开发者无需提前为知识库仓库建空分支；
  当设计定稿或开发收尾确认需要落盘 Spec / ADR / Baseline / Skill 时，
  先执行本脚本探测父仓下有改动的业务子模块分支名（兼容单仓与多仓），
  经用户确认（或自行调整）后，再基于主干（或远端同名分支）安全切出特性分支，
  杜绝在 detached HEAD / main / master / develop 直接写入提交。

用法示例:
  # 1. 探测当前状态与推荐分支名（只读，供用户确认或调整）
  python3 scripts/prepare_branch.py --detect

  # 2. 预览将执行的切分支命令（不改动仓库）
  python3 scripts/prepare_branch.py --branch feat/order-cancel --dry-run

  # 3. 确认分支名后实际切分支
  python3 scripts/prepare_branch.py --branch feat/order-cancel
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

DEFAULT_PROTECTED = {"master", "main", "develop", "HEAD"}
DEFAULT_MAIN_BRANCH = "main"
DEFAULT_BRANCH_PATTERN = "feat/<id-or-topic>"
GITMODULES_PATH_RE = re.compile(r"^\s*path\s*=\s*(.+?)\s*$")


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_git_config(root: Path) -> Tuple[str, str, Set[str]]:
    cfg_file = root / "kb-config.yaml"
    main_branch = DEFAULT_MAIN_BRANCH
    pattern = DEFAULT_BRANCH_PATTERN
    protected = set(DEFAULT_PROTECTED)
    if not cfg_file.is_file():
        return main_branch, pattern, protected

    in_git = False
    in_protected = False
    for raw in cfg_file.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if not raw.startswith((" ", "\t")):
            in_git = s.startswith("git:")
            in_protected = False
            continue
        if not in_git:
            continue
        if s.startswith("main_branch:"):
            val = s.split(":", 1)[1].split("#", 1)[0].strip().strip('"').strip("'")
            if val:
                main_branch = val
            in_protected = False
        elif s.startswith("feature_branch_pattern:"):
            val = s.split(":", 1)[1].split("#", 1)[0].strip().strip('"').strip("'")
            if val:
                pattern = val
            in_protected = False
        elif s.startswith("protected_branches:"):
            in_protected = True
        elif in_protected and s.startswith("- "):
            val = s[2:].split("#", 1)[0].strip().strip('"').strip("'")
            if val:
                protected.add(val)
        elif ":" in s:
            in_protected = False
    return main_branch, pattern, protected


def run_git(cwd: Path, args: List[str], check: bool = False) -> Tuple[int, str, str]:
    proc = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or f"git {' '.join(args)} failed")
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def get_current_branch_status(cwd: Path) -> Tuple[Optional[str], Optional[str]]:
    """返回 (当前分支名或 None, 错误信息或 None)。仅在确认处于 detached HEAD 时两者皆为 None。"""
    rc, out, err = run_git(cwd, ["symbolic-ref", "--short", "-q", "HEAD"])
    if rc == 0 and out:
        return out, None
    if err:
        return None, err
    return None, None


def get_current_branch(cwd: Path) -> Optional[str]:
    branch, _ = get_current_branch_status(cwd)
    return branch


def get_head_short_sha(cwd: Path) -> str:
    rc, out, _ = run_git(cwd, ["rev-parse", "--short", "HEAD"])
    return out if rc == 0 else "unknown"


def is_dirty(cwd: Path) -> bool:
    rc, out, _ = run_git(cwd, ["status", "--porcelain"])
    return rc == 0 and bool(out)


def commits_ahead_of_main(cwd: Path, main_branch: str) -> int:
    bases = [f"origin/{main_branch}", main_branch, "origin/main", "main", "origin/master", "master"]
    seen: Set[str] = set()
    for base in bases:
        if base in seen:
            continue
        seen.add(base)
        rc, _, _ = run_git(cwd, ["rev-parse", "--verify", "--quiet", base])
        if rc == 0:
            rc2, out, _ = run_git(cwd, ["rev-list", "--count", f"{base}..HEAD"])
            if rc2 == 0 and out.isdigit():
                return int(out)
            return 0
    return 0


def discover_sibling_repos(parent_dir: Path, self_repo: Path) -> List[Tuple[str, Path]]:
    """发现父仓下的其他业务子模块（优先解析 .gitmodules，否则扫描同级 Git 仓库）。"""
    self_resolved = self_repo.resolve()
    parent_resolved = parent_dir.resolve()
    repos: List[Tuple[str, Path]] = []
    seen = {self_resolved}

    gitmodules = parent_resolved / ".gitmodules"
    if gitmodules.is_file():
        for line in gitmodules.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = GITMODULES_PATH_RE.match(line)
            if not m:
                continue
            rel_path = m.group(1).strip()
            candidate = (parent_resolved / rel_path).resolve()
            if candidate in seen or not candidate.is_dir():
                continue
            if (candidate / ".git").exists():
                seen.add(candidate)
                repos.append((rel_path, candidate))
        return repos

    if parent_resolved.is_dir():
        for entry in sorted(parent_resolved.iterdir()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            resolved = entry.resolve()
            if resolved in seen:
                continue
            if (resolved / ".git").exists():
                seen.add(resolved)
                repos.append((entry.name, resolved))
    return repos


def detect_candidates(
    self_repo: Path,
    parent_dir: Path,
    main_branch: str,
    branch_pattern: str,
    protected: Set[str],
) -> Dict[str, Any]:
    current_branch, git_error = get_current_branch_status(self_repo)
    head_sha = get_head_short_sha(self_repo)
    self_dirty = False if git_error else is_dirty(self_repo)
    needs_switch = git_error is not None or current_branch is None or current_branch in protected

    branch_groups: Dict[str, Dict[str, Any]] = {}
    scanned_count = 0

    for rel_path, sub_path in discover_sibling_repos(parent_dir, self_repo):
        scanned_count += 1
        br = get_current_branch(sub_path)
        if not br or br in protected:
            continue
        dirty = is_dirty(sub_path)
        ahead = commits_ahead_of_main(sub_path, main_branch)
        active = dirty or ahead > 0
        group = branch_groups.setdefault(
            br,
            {
                "branch": br,
                "active_modules": [],
                "clean_modules": [],
                "dirty_count": 0,
                "ahead_commits": 0,
            },
        )
        if active:
            reason_parts = []
            if dirty:
                reason_parts.append("未提交改动")
                group["dirty_count"] += 1
            if ahead > 0:
                reason_parts.append(f"领先主干 {ahead} 提交")
                group["ahead_commits"] += ahead
            group["active_modules"].append(f"{rel_path}（{'、'.join(reason_parts)}）")
        else:
            group["clean_modules"].append(rel_path)

    candidates = sorted(
        branch_groups.values(),
        key=lambda g: (
            len(g["active_modules"]) > 0,
            g["dirty_count"],
            len(g["active_modules"]),
            g["ahead_commits"],
            len(g["clean_modules"]),
            g["branch"],
        ),
        reverse=True,
    )

    recommended = None
    if not needs_switch:
        recommended = current_branch
    elif candidates:
        recommended = candidates[0]["branch"]

    return {
        "repo": str(self_repo.resolve()),
        "repo_name": self_repo.resolve().name,
        "parent": str(parent_dir.resolve()),
        "current_branch": current_branch,
        "detached_head": current_branch is None and git_error is None,
        "git_error": git_error,
        "head_sha": head_sha,
        "self_dirty": self_dirty,
        "needs_switch": needs_switch,
        "scanned_submodules": scanned_count,
        "candidates": candidates,
        "recommended_branch": recommended,
        "branch_pattern": branch_pattern,
    }


def print_detect_report(info: Dict[str, Any]) -> None:
    print("=" * 60)
    print(f"🌿 {info['repo_name']} 分支状态与业务分支探测")
    print("=" * 60)
    if info.get("git_error"):
        print(f"  当前状态: ⚠️ 无法读取仓库 Git 状态（{info['git_error']}）")
    elif info["detached_head"]:
        print(f"  当前状态: detached HEAD ({info['head_sha']})  [需先切分支再落盘]")
    elif info["needs_switch"]:
        print(f"  当前分支: {info['current_branch']}（受保护分支）  [需先切分支再落盘]")
    else:
        print(f"  当前分支: {info['current_branch']}（特性分支，可直接落盘）")

    if info["self_dirty"]:
        print("  工作区  : ⚠️ 存在未提交改动")

    print(f"  扫描范围: {info['parent']}（已检查 {info['scanned_submodules']} 个同级/业务子模块）")

    candidates = info["candidates"]
    if candidates:
        print("\n🔍 探测到的业务子模块特性分支（按活跃度排序）：")
        for idx, item in enumerate(candidates, 1):
            tag = " [推荐]" if idx == 1 else ""
            print(f"  {idx}. {item['branch']}{tag}")
            if item["active_modules"]:
                print(f"     活跃改动模块: {', '.join(item['active_modules'])}")
            if item["clean_modules"]:
                print(f"     同分支无改动: {', '.join(item['clean_modules'])}")
    else:
        print(f"\nℹ️  未在同级子模块探测到非主干特性分支，请由用户指定分支名（如 {info['branch_pattern']}）。")

    if info["needs_switch"]:
        rec = info["recommended_branch"] or "<请向用户确认分支名>"
        print("\n👉 下一步（请先提示用户确认或调整分支名，再执行）：")
        print(f"   python3 scripts/prepare_branch.py --branch {rec}")
    else:
        print(f"\n✅ 当前已在特性分支 {info['current_branch']}；如需切换至其他分支，可由用户确认后执行：")
        print("   python3 scripts/prepare_branch.py --branch <目标分支名>")


def validate_target_branch(self_repo: Path, branch: str, protected: Set[str]) -> Optional[str]:
    if not branch or branch in protected:
        return f"禁止切到受保护分支或空分支名: '{branch}'"
    rc, _, err = run_git(self_repo, ["check-ref-format", "--branch", branch])
    if rc != 0:
        return f"分支名格式不合法: '{branch}' ({err})"
    return None


def ref_exists(cwd: Path, ref: str) -> bool:
    rc, _, _ = run_git(cwd, ["show-ref", "--verify", "--quiet", ref])
    return rc == 0


def same_commit(cwd: Path, ref_a: str, ref_b: str) -> bool:
    rc1, sha1, _ = run_git(cwd, ["rev-parse", "--verify", "--quiet", ref_a])
    rc2, sha2, _ = run_git(cwd, ["rev-parse", "--verify", "--quiet", ref_b])
    return rc1 == 0 and rc2 == 0 and sha1 == sha2


def resolve_base_ref(cwd: Path, preferred_base: Optional[str], main_branch: str) -> Optional[str]:
    candidates: List[str] = []
    for ref in (preferred_base, f"origin/{main_branch}", main_branch, "origin/main", "main", "origin/master", "master"):
        if ref and ref not in candidates:
            candidates.append(ref)
    for ref in candidates:
        rc, _, _ = run_git(cwd, ["rev-parse", "--verify", "--quiet", ref])
        if rc == 0:
            return ref
    return None


def prepare_branch(
    self_repo: Path,
    branch: str,
    base_ref: Optional[str],
    main_branch: str,
    protected: Set[str],
    no_fetch: bool,
    dry_run: bool,
) -> int:
    err = validate_target_branch(self_repo, branch, protected)
    if err:
        print(f"❌ {err}")
        return 1

    repo_name = self_repo.resolve().name
    current = get_current_branch(self_repo)
    if current == branch:
        print(f"✅ {repo_name} 当前已在目标分支 '{branch}'，无需切换，可直接写入。")
        return 0

    dirty = is_dirty(self_repo)

    if not no_fetch:
        if dry_run:
            print("[DRY-RUN] git fetch origin")
        else:
            rc, _, fetch_err = run_git(self_repo, ["fetch", "origin"])
            if rc != 0:
                print(f"⚠️  git fetch origin 失败（将继续尝试使用本地已有引用）: {fetch_err}")

    local_exists = ref_exists(self_repo, f"refs/heads/{branch}")
    remote_exists = ref_exists(self_repo, f"refs/remotes/origin/{branch}")

    if local_exists:
        target_ref = branch
        cmd = ["checkout", branch]
        action_desc = f"切换至本地已有分支 '{branch}'"
    elif remote_exists:
        target_ref = f"origin/{branch}"
        cmd = ["checkout", "-b", branch, "--track", f"origin/{branch}"]
        action_desc = f"检出远端已有分支 'origin/{branch}'"
    else:
        resolved_base = resolve_base_ref(self_repo, base_ref, main_branch)
        if not resolved_base:
            print(f"❌ 找不到可用基准分支（尝试了 {base_ref or f'origin/{main_branch}'} / main / master）")
            return 1
        target_ref = resolved_base
        if dirty and same_commit(self_repo, "HEAD", resolved_base):
            cmd = ["checkout", "-b", branch]
        else:
            cmd = ["checkout", "-b", branch, resolved_base]
        action_desc = f"基于 '{resolved_base}' 新建特性分支 '{branch}'"

    if dirty and not same_commit(self_repo, "HEAD", target_ref):
        print(
            f"❌ {repo_name} 工作区存在未提交改动，且当前 HEAD 与目标基准 '{target_ref}' 不在同一提交。\n"
            f"   为避免改动冲突或覆盖，请先暂存/提交或清理当前改动后重试。"
        )
        return 1

    if dry_run:
        print(f"[DRY-RUN] {action_desc}")
        print(f"[DRY-RUN] git -C {self_repo} {' '.join(cmd)}")
        return 0

    rc, out, cmd_err = run_git(self_repo, cmd)
    if rc != 0:
        print(f"❌ 切分支失败: {cmd_err or out}")
        return 1

    sha = get_head_short_sha(self_repo)
    print(f"✅ {action_desc} 成功（HEAD: {sha}）。")
    if dirty:
        print("ℹ️  当前工作区未提交改动已安全保留在新分支上。")
    print("💡 落盘后请运行校验脚本，经用户确认再 commit / push，并通过 PR/MR 合并。")
    return 0


def resolve_default_parent(target_repo: Path) -> Path:
    candidate = target_repo.parent
    if (candidate / ".gitmodules").is_file():
        return candidate
    cwd = Path.cwd().resolve()
    for anc in (cwd, *cwd.parents):
        if anc != target_repo and (anc / ".gitmodules").is_file():
            return anc
    return candidate


def main() -> None:
    root = repo_root()
    main_branch, branch_pattern, protected = load_git_config(root)

    parser = argparse.ArgumentParser(
        description="知识库按需延迟建分支前置脚本（探测业务子模块分支名，经用户确认后安全切分支）"
    )
    parser.add_argument(
        "--detect",
        action="store_true",
        help="仅探测当前仓库状态与同级业务子模块分支，输出推荐分支名（不修改仓库）",
    )
    parser.add_argument(
        "--branch",
        help=f"经用户确认（或自行调整）后的目标特性分支名（如 {branch_pattern}）",
    )
    parser.add_argument(
        "--repo",
        default=str(root),
        help="目标知识库根目录路径（默认脚本所在仓库）",
    )
    parser.add_argument(
        "--parent",
        default=None,
        help="父项目目录路径（用于扫描同级业务子模块分支，默认取上级目录或自动探测父仓）",
    )
    parser.add_argument(
        "--base",
        default=None,
        help=f"新建分支时的基准引用（默认读取 kb-config.yaml 的 origin/{main_branch} 并自动回退 main/master）",
    )
    parser.add_argument(
        "--no-fetch",
        action="store_true",
        help="跳过 git fetch origin（离线环境或仅本地测试时使用）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅预览将执行的 git 切分支操作，不实际修改仓库",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="配合 --detect 输出 JSON 格式结果",
    )

    args = parser.parse_args()
    target_repo = Path(args.repo).resolve()
    parent_dir = Path(args.parent).resolve() if args.parent else resolve_default_parent(target_repo)

    if not args.detect and not args.branch:
        args.detect = True

    if args.detect:
        info = detect_candidates(target_repo, parent_dir, main_branch, branch_pattern, protected)
        if args.as_json:
            print(json.dumps(info, ensure_ascii=False, indent=2))
        else:
            print_detect_report(info)
        sys.exit(0)

    rc = prepare_branch(
        self_repo=target_repo,
        branch=args.branch.strip(),
        base_ref=args.base.strip() if args.base else None,
        main_branch=main_branch,
        protected=protected,
        no_fetch=args.no_fetch,
        dry_run=args.dry_run,
    )
    sys.exit(rc)


if __name__ == "__main__":
    main()
