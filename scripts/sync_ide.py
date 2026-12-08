#!/usr/bin/env python3
"""
多 IDE / Agent 工具一键接入脚本（零第三方依赖）

将知识库底座内按 4 类子目录（workflow / engineering / frontend / domains）
管理的 Skills 与 rules/ 原子规则，按 strata.yaml 配置同步适配到各主流 AI 编程工具：
  - antigravity : 生成/更新 .agents/skills.json + 同步 .agents/skills/ 相对软链（同时兼容 Codex 与 `/` 补全），
                  并将 rules/*.md 分级汇总写入 AGENTS.md（--global 时写 ~/.gemini/config/skills.json 与 ~/.gemini/GEMINI.md）
  - codebuddy   : 生成/更新 <target>/.codebuddy/settings.json 的 rulesDirs / skillsDirs + 汇总规则至 AGENTS.md
  - codex       : 展平技能软链到 <target>/.agents/skills/<skill-name> + 汇总规则至 <target>/AGENTS.md
  - qoder       : 展平技能软链到 <target>/.qoder/skills/<skill-name> + 汇总规则至 <target>/AGENTS.md
  - cursor      : 展平技能软链到 <target>/.cursor/skills/<skill-name> + 汇总规则至 <target>/AGENTS.md
  - claude      : 展平技能软链到 <target>/.claude/skills/<skill-name> + 汇总规则至 <target>/CLAUDE.md
  - dsh         : 展平技能软链到 <target>/.dsh/skills/<skill-name> + 汇总规则至 <target>/AGENTS.md（DeepSeek Harness）

用法示例:
  # 多仓/父仓模式（默认目标为本仓库上级目录 ..）
  python3 eng-strata/scripts/sync_ide.py --ide antigravity --scope backend
  python3 eng-strata/scripts/sync_ide.py --ide dsh --scope backend

  # 单仓模式（将 --target 指向当前业务仓库根目录）
  python3 scripts/sync_ide.py --ide antigravity --target . --scope fullstack

  # 随时单独切换本机默认开发范围
  python3 scripts/sync_ide.py --scope fullstack

  # 日常一键更新（拉取最新提交 + 展示变更摘要 + 仅在需要时自动重跑同步）
  python3 eng-strata/scripts/sync_ide.py --update
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

CATEGORY_DIRS = ["workflow", "engineering", "frontend", "domains"]
SKIP_SUBDIRS = {"references", "scripts", "assets", "examples", "evals", "agents"}
VALID_SCOPES = ("backend", "frontend", "fullstack")
VALID_RULE_INJECT_MODES = ("inline", "one-line", "off")

FLAT_SYMLINK_DIRS = {
    "codex": Path(".agents") / "skills",
    "qoder": Path(".qoder") / "skills",
    "claude": Path(".claude") / "skills",
    "cursor": Path(".cursor") / "skills",
    "dsh": Path(".dsh") / "skills",
}

DEFAULT_CONFIG: Dict[str, Any] = {
    "project": {
        "name": "EngStrata Starter",
        "repo_mode": "multi-repo",
        "primary_stack": "java",
    },
    "paths": {
        "backend_prefixes": ["backend/", "services/"],
        "frontend_prefixes": ["front", "frontend/", "web/"],
    },
    "git": {
        "main_branch": "main",
        "feature_branch_pattern": "feat/<id-or-topic>",
        "protected_branches": ["main", "master", "develop"],
    },
    "rules": {
        "block_marker_prefix": "ENG_STRATA",
        "inline_max_bytes": 2000,
    },
}


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _strip_inline_comment(val: str) -> str:
    in_quote: Optional[str] = None
    for idx, ch in enumerate(val):
        if ch in ('"', "'"):
            if in_quote == ch:
                in_quote = None
            elif in_quote is None:
                in_quote = ch
        elif ch == "#" and in_quote is None and (idx == 0 or val[idx - 1].isspace()):
            return val[:idx].strip()
    return val.strip()


def _parse_scalar(val: str) -> Any:
    v = _strip_inline_comment(val)
    if not v or v in ("null", "~"):
        return None
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]
    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
        return v[1:-1]
    if v.isdigit():
        return int(v)
    if v == "true":
        return True
    if v == "false":
        return False
    return v


def _parse_simple_yaml(text: str) -> Dict[str, Any]:
    """零依赖轻量 YAML 解析（支持两层嵌套 dict/list；若已安装 PyYAML 则优先使用）。"""
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(text)
        return data if isinstance(data, dict) else {}
    except ImportError:
        pass

    result: Dict[str, Any] = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in line:
            i += 1
            continue
        if line.startswith((" ", "\t")):
            i += 1
            continue
        k, raw_v = line.split(":", 1)
        k = k.strip()
        raw_v = _strip_inline_comment(raw_v)
        if raw_v:
            result[k] = _parse_scalar(raw_v)
            i += 1
            continue

        sec_dict: Dict[str, Any] = {}
        sec_list: List[Any] = []
        i += 1
        while i < len(lines):
            sub_line = lines[i]
            sub_stripped = sub_line.strip()
            if not sub_stripped or sub_stripped.startswith("#"):
                i += 1
                continue
            if not sub_line.startswith((" ", "\t")):
                break
            indent = len(sub_line) - len(sub_line.lstrip(" "))
            if sub_stripped.startswith("- "):
                sec_list.append(_parse_scalar(sub_stripped[2:]))
                i += 1
                continue
            if ":" in sub_stripped:
                sk, sv = sub_stripped.split(":", 1)
                sk = sk.strip()
                sv_clean = _strip_inline_comment(sv)
                if sv_clean:
                    sec_dict[sk] = _parse_scalar(sv_clean)
                    i += 1
                else:
                    nested_list: List[Any] = []
                    i += 1
                    while i < len(lines):
                        nl = lines[i]
                        ns = nl.strip()
                        if not ns or ns.startswith("#"):
                            i += 1
                            continue
                        n_indent = len(nl) - len(nl.lstrip(" "))
                        if n_indent <= indent:
                            break
                        if ns.startswith("- "):
                            nested_list.append(_parse_scalar(ns[2:]))
                        i += 1
                    sec_dict[sk] = nested_list
            else:
                i += 1
        result[k] = sec_list if sec_list and not sec_dict else sec_dict
    return result


def load_strata_config(root: Path) -> Dict[str, Any]:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    cfg_file = root / "strata.yaml"
    if not cfg_file.is_file():
        return cfg
    parsed = _parse_simple_yaml(cfg_file.read_text(encoding="utf-8"))
    for section, defaults in cfg.items():
        override = parsed.get(section)
        if isinstance(override, dict):
            for k, v in override.items():
                if v is not None:
                    defaults[k] = v
    return cfg


def _parse_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    """轻量解析 YAML Frontmatter 与正文（零第三方依赖）。"""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    fm_text, body = parts[1], parts[2]
    data: Dict[str, Any] = {}
    current_nested: Optional[Dict[str, Any]] = None
    for raw_line in fm_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw_line.startswith((" ", "\t")) and current_nested is not None and ":" in stripped:
            sk, sv = stripped.split(":", 1)
            current_nested[sk.strip()] = sv.strip().strip('"').strip("'")
            continue
        current_nested = None
        if ":" not in raw_line:
            continue
        k, v = raw_line.split(":", 1)
        k = k.strip()
        v = v.strip()
        if not v:
            nested: Dict[str, Any] = {}
            data[k] = nested
            current_nested = nested
        else:
            data[k] = v.strip('"').strip("'")
    return data, body


def discover_skills(skills_root: Path) -> Dict[str, Path]:
    """递归发现 skills/ 下全部生效技能目录（跳过 '.' 与 '_' 前缀目录，如 _archive）。"""
    found: Dict[str, Path] = {}
    duplicates: List[str] = []
    for root, dirs, files in os.walk(skills_root):
        dirs[:] = sorted(
            d
            for d in dirs
            if not d.startswith((".", "_")) and d not in SKIP_SUBDIRS
        )
        if "SKILL.md" in files or "skill.md" in files:
            skill_dir = Path(root)
            skill_file = skill_dir / ("SKILL.md" if "SKILL.md" in files else "skill.md")
            fm, _ = _parse_frontmatter(skill_file.read_text(encoding="utf-8"))
            meta = fm.get("metadata")
            if isinstance(meta, dict) and meta.get("status") == "deprecated":
                dirs[:] = []
                continue
            name = skill_dir.name
            if name in found:
                duplicates.append(f"{name}: {found[name]} vs {skill_dir}")
            else:
                found[name] = skill_dir
            dirs[:] = []
    if duplicates:
        print("❌ 发现重名 Skill，无法展平同步:")
        for dup in duplicates:
            print(f"   - {dup}")
        sys.exit(1)
    return dict(sorted(found.items()))


def category_skill_dirs(skills_root: Path) -> List[Path]:
    dirs = [skills_root / cat for cat in CATEGORY_DIRS if (skills_root / cat).is_dir()]
    return dirs if dirs else [skills_root]


def format_path_for_target(path: Path, target_dir: Path, force_abs: bool) -> str:
    if force_abs:
        return str(path.resolve())
    try:
        rel = path.resolve().relative_to(target_dir.resolve()).as_posix()
        return rel if rel else "."
    except ValueError:
        return str(path.resolve())


def _extract_rule_first_paragraph(body: str, fallback: str) -> str:
    rule_sec_match = re.search(r"##\s*规则内容\s*\n+([\s\S]+?)(?:\n##\s+|\Z)", body)
    if not rule_sec_match:
        return fallback
    section = re.sub(r"```[\s\S]*?```", "", rule_sec_match.group(1)).strip()
    paragraph_lines: List[str] = []
    for raw in section.splitlines():
        s = raw.strip()
        if not s:
            if paragraph_lines:
                break
            continue
        paragraph_lines.append(s)
    return " ".join(paragraph_lines) if paragraph_lines else fallback


def _get_rule_inject_mode(meta: Dict[str, Any]) -> str:
    inject = str((meta or {}).get("inject") or "inline").strip().lower()
    return inject if inject in VALID_RULE_INJECT_MODES else "inline"


def _compact_rule_entry(rule_file: Path, rule_ref_path: str, inline_max_bytes: int) -> Tuple[str, str]:
    text = rule_file.read_text(encoding="utf-8")
    fm, body = _parse_frontmatter(text)
    name = str(fm.get("name") or rule_file.stem)
    desc = str(fm.get("description") or "").strip()
    meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
    inject_mode = _get_rule_inject_mode(meta)
    severity = "强制" if (meta or {}).get("severity", "mandatory") == "mandatory" else "建议"

    title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else name

    if inject_mode == "off":
        return "off", ""

    if inject_mode == "one-line":
        summary = _extract_rule_first_paragraph(body, desc)
        return "one-line", f"  - **{title}**（`{name}`）：{summary}"

    cleaned = re.sub(r"^#\s+.+\n*", "", body.strip(), count=1).strip()
    cleaned_no_code = re.sub(r"\n?```[\s\S]*?```\n?", "\n", cleaned).strip()

    if len(cleaned.encode("utf-8")) <= inline_max_bytes:
        compact = re.sub(r"^##\s*规则内容\s*\n+", "", cleaned_no_code, flags=re.MULTILINE)
        compact = re.sub(r"^##\s*补充说明\s*\n+", "", compact, flags=re.MULTILINE)
        compact = re.sub(r"^###\s*(.+)$", r"- **\1**：", compact, flags=re.MULTILINE)
        compact = re.sub(r"\n{3,}", "\n\n", compact).strip()
        indented = "\n".join(f"  {line}" if line.strip() else "" for line in compact.splitlines())
        return "inline", f"### [{severity}] {title}（`{name}`）\n{indented}"

    rule_sec_match = re.search(r"##\s*规则内容\s*\n+([\s\S]+?)(?:\n##\s+|\Z)", body)
    core_text = rule_sec_match.group(1).strip() if rule_sec_match else desc
    summary_lines: List[str] = []
    char_budget = 650
    used = 0
    for line in core_text.splitlines():
        s = line.strip()
        if not s:
            continue
        if used + len(s) > char_budget and summary_lines:
            break
        summary_lines.append(f"  {line}")
        used += len(s)

    summary_block = "\n".join(summary_lines) if summary_lines else f"  {desc}"
    return (
        "inline",
        f"### [{severity}] {title}（`{name}`）\n"
        f"  - **核心摘要**：{desc}\n"
        f"{summary_block}\n"
        f"  - **完整细则（按需查阅）**：`{rule_ref_path}`",
    )


def _marker_tokens(cfg: Dict[str, Any]) -> Tuple[str, str, re.Pattern]:
    prefix = str(cfg["rules"].get("block_marker_prefix") or "ENG_STRATA").strip()
    start = f"<!-- {prefix}_RULES_START -->"
    end = f"<!-- {prefix}_RULES_END -->"
    scope_re = re.compile(
        rf"<!--\s*(?:{re.escape(prefix)}|AGENT_KB|SKILLS_MANAGER)_SCOPE:\s*(backend|frontend|fullstack)\s*-->"
    )
    return start, end, scope_re


def detect_existing_scope(dest_md: Path, scope_re: re.Pattern) -> Optional[str]:
    if not dest_md.is_file():
        return None
    m = scope_re.search(dest_md.read_text(encoding="utf-8", errors="ignore"))
    return m.group(1) if m else None


def resolve_scope(explicit_scope: Optional[str], dest_md: Path, scope_re: re.Pattern, dry_run: bool) -> str:
    if explicit_scope:
        return explicit_scope
    existing = detect_existing_scope(dest_md, scope_re)
    if existing:
        return existing
    if not dry_run and sys.stdin.isatty():
        print("\n🎯 请选择本机默认开发范围（仅影响本地规则文件，不提交 git；后续随时可用 --scope 切换）：")
        print("  1. backend   - 仅修改后端模块（默认不改前端代码）")
        print("  2. frontend  - 仅修改前端模块（默认不改后端代码）")
        print("  3. fullstack - 前后端均可修改")
        choice_map = {
            "1": "backend",
            "backend": "backend",
            "2": "frontend",
            "frontend": "frontend",
            "3": "fullstack",
            "fullstack": "fullstack",
            "": "fullstack",
        }
        try:
            raw = input("请输入选项 [1/2/3，默认 3]: ").strip().lower()
            if raw in choice_map:
                return choice_map[raw]
            print("⚠️  未识别输入，已默认采用 fullstack（可随时通过 --scope 切换）。")
        except (EOFError, KeyboardInterrupt):
            print("\nℹ️  已跳过交互输入，默认采用 fullstack。")
    return "fullstack"


def render_scope_section(scope: str, cfg: Dict[str, Any], script_ref: str) -> str:
    prefix = str(cfg["rules"].get("block_marker_prefix") or "ENG_STRATA").strip()
    be = " / ".join(f"`{p}`" for p in cfg["paths"].get("backend_prefixes", ["backend/"]))
    fe = " / ".join(f"`{p}`" for p in cfg["paths"].get("frontend_prefixes", ["front"]))
    switch_hint = f"如需切换本机默认开发范围，运行：`python3 {script_ref} --scope <backend|frontend|fullstack>`"

    if scope == "backend":
        return "\n".join(
            [
                f"<!-- {prefix}_SCOPE: backend -->",
                "### [默认开发范围] 仅后端（`scope: backend`）",
                f"  - 本机默认开发范围为 **仅修改后端模块（{be}）**，严禁修改前端代码（{fe}）；如某次对话用户明确要求“改前端”或“前后端一起改”，以该次对话指令为准临时覆盖。",
                "  - 走 `strata-grill-spec` / `strata-implement` 时，Spec Frontmatter 默认填 `scope: backend` 且 `submodules` 仅列受影响后端模块，`Non-Goals` 自动声明“不包含前端改造”，同时仍须写清对外 API 契约供前端联调（可只读核对前端调用，禁止写入），跳过前端规范 Skill 与 UI 交互稿门禁。",
                f"  - {switch_hint}",
            ]
        )
    if scope == "frontend":
        return "\n".join(
            [
                f"<!-- {prefix}_SCOPE: frontend -->",
                "### [默认开发范围] 仅前端（`scope: frontend`）",
                f"  - 本机默认开发范围为 **仅修改前端模块（{fe}）**，严禁修改后端代码（{be}）；如某次对话用户明确要求“改后端”或“前后端一起改”，以该次对话指令为准临时覆盖。",
                "  - 走 `strata-grill-spec` / `strata-implement` 时，Spec Frontmatter 默认填 `scope: frontend` 且 `submodules` 仅列受影响前端模块，`Non-Goals` 自动声明“不包含后端改造”，按需加载前端规范 Skill 并遵守复杂交互先出交互稿门禁。",
                f"  - {switch_hint}",
            ]
        )
    return "\n".join(
        [
            f"<!-- {prefix}_SCOPE: fullstack -->",
            "### [默认开发范围] 前后端全栈（`scope: fullstack`）",
            f"  - 本机默认开发范围为 **前后端均可修改（后端 {be} 与前端 {fe}）**；单次需求的修改边界以 Spec Frontmatter 中的 `scope` 与 `submodules` 写入白名单为准。",
            "  - 走 `strata-implement` 实施全栈需求时，按「后端模型与接口 → 前后端契约核对 → 前端页面与权限」顺序切片落地；单次任务若只改单端，在对话或 Spec 中声明 `scope: backend` / `scope: frontend` 即可收紧边界。",
            f"  - {switch_hint}",
        ]
    )


def build_rules_block(
    root: Path,
    rules_src: Path,
    target_dir: Path,
    force_abs: bool,
    scope: str,
    cfg: Dict[str, Any],
) -> Tuple[str, Dict[str, int]]:
    block_start, block_end, _ = _marker_tokens(cfg)
    inline_max_bytes = int(cfg["rules"].get("inline_max_bytes") or 2000)
    script_ref = format_path_for_target(Path(__file__), target_dir, force_abs=force_abs)
    rules_ref = format_path_for_target(rules_src, target_dir, force_abs=force_abs)

    rule_files = sorted(rules_src.glob("*.md"))
    inline_entries: List[str] = []
    one_line_entries: List[str] = []
    counts = {"inline": 0, "one-line": 0, "off": 0}
    for rf in rule_files:
        mode, rendered = _compact_rule_entry(
            rf,
            format_path_for_target(rf, target_dir, force_abs=force_abs),
            inline_max_bytes=inline_max_bytes,
        )
        counts[mode] += 1
        if mode == "inline" and rendered:
            inline_entries.append(rendered)
        elif mode == "one-line" and rendered:
            one_line_entries.append(rendered)

    sections: List[str] = [render_scope_section(scope, cfg, script_ref)]
    if one_line_entries:
        one_line_block = "\n".join(
            [
                "### [强制] 通用编码与协作底线",
                *one_line_entries,
                f"  - 完整示例与边界澄清见 `{rules_ref}/` 对应规则文件。",
            ]
        )
        sections.append(one_line_block)
    sections.extend(inline_entries)

    project_name = cfg["project"].get("name", root.name)
    lines = [
        block_start,
        f"## 全局研发底线规则（由 `{script_ref}` 自动同步，请勿手工直接改本区块）",
        "",
        f"> 项目：`{project_name}` · 规则源目录：`{rules_ref}/` · 当前默认开发范围：`{scope}`（新增或修订规则后重新运行 `sync_ide.py` 同步）。",
        "",
        "\n\n".join(sections),
        block_end,
    ]
    return "\n".join(lines), counts


def sync_compiled_rules_file(
    root: Path,
    rules_src: Path,
    dest_md: Path,
    target_dir: Path,
    force_abs: bool,
    dry_run: bool,
    cfg: Dict[str, Any],
    scope: Optional[str] = None,
) -> str:
    if not rules_src.is_dir():
        return scope or "fullstack"
    rule_files = sorted(rules_src.glob("*.md"))
    if not rule_files:
        print(f"⚠️  未读取到任何规则文件，已跳过规则汇总: {rules_src}")
        return scope or "fullstack"

    block_start, block_end, scope_re = _marker_tokens(cfg)
    resolved_scope = resolve_scope(scope, dest_md, scope_re, dry_run=dry_run)
    block, counts = build_rules_block(root, rules_src, target_dir, force_abs=force_abs, scope=resolved_scope, cfg=cfg)
    if dest_md.exists():
        original = dest_md.read_text(encoding="utf-8")
        pattern = re.compile(
            re.escape(block_start) + r"[\s\S]*?" + re.escape(block_end),
            re.MULTILINE,
        )
        if pattern.search(original):
            updated = pattern.sub(lambda _: block, original)
        else:
            updated = f"{original.rstrip()}\n\n{block}\n" if original.strip() else f"# {dest_md.stem}\n\n{block}\n"
    else:
        updated = f"# {dest_md.stem}\n\n{block}\n"

    summary_stat = (
        f"scope={resolved_scope}，共 {len(rule_files)} 条规则"
        f"（inline {counts['inline']} / one-line {counts['one-line']} / off {counts['off']}），"
        f"区块 {len(block.encode('utf-8'))} bytes"
    )
    if dry_run:
        print(f"[DRY-RUN] 将更新常驻规则块: {dest_md}（{summary_stat}）")
        return resolved_scope

    dest_md.parent.mkdir(parents=True, exist_ok=True)
    dest_md.write_text(updated, encoding="utf-8")
    print(f"✅ 已同步常驻规则至 {dest_md}（{summary_stat}）")
    return resolved_scope


def _is_within_dir(path: Path, parent: Path) -> bool:
    """判断 path 是否等于 parent 或位于其子树下（严格按路径段匹配，避免前缀/子串误判）。"""
    try:
        path.resolve(strict=False).relative_to(parent.resolve(strict=False))
        return True
    except ValueError:
        return False


def _resolve_config_path(raw_path: Any, target_dir: Path) -> Optional[Path]:
    """将 IDE 配置文件中的相对或绝对路径解析为规范 Path。"""
    if not isinstance(raw_path, str):
        return None
    s = raw_path.strip()
    if not s:
        return None
    p = Path(s).expanduser()
    if not p.is_absolute():
        p = target_dir / p
    return p.resolve(strict=False)


def _expected_symlink_target(src_dir: Path, dest_root: Path, target_dir: Path, force_abs: bool) -> str:
    src_resolved = src_dir.resolve()
    if force_abs:
        return str(src_resolved)
    try:
        src_resolved.relative_to(target_dir.resolve())
        return os.path.relpath(src_resolved, dest_root.resolve())
    except ValueError:
        return str(src_resolved)


def cleanup_legacy_rule_symlinks(root: Path, rules_src: Path, rules_dest: Path, dry_run: bool) -> None:
    if not rules_dest.is_dir():
        return
    removed = 0
    for entry in sorted(rules_dest.iterdir()):
        if entry.is_symlink():
            try:
                resolved = entry.resolve(strict=False)
                if _is_within_dir(resolved, rules_src):
                    if dry_run:
                        print(f"  [DRY-RUN] 清理旧版规则软链: {entry}")
                    else:
                        entry.unlink()
                    removed += 1
            except OSError:
                pass
    if removed and not dry_run:
        try:
            if not any(rules_dest.iterdir()):
                rules_dest.rmdir()
        except OSError:
            pass


def warn_shadowing_skills(skills_root: Path, target_dir: Path) -> None:
    ws_skills_dir = target_dir / ".agents" / "skills"
    if not ws_skills_dir.is_dir():
        return
    discovered = discover_skills(skills_root)
    conflicts: List[str] = []
    for name, expected_dir in discovered.items():
        candidate = ws_skills_dir / name
        if not candidate.exists() and not candidate.is_symlink():
            continue
        if candidate.is_symlink():
            try:
                if candidate.resolve() == expected_dir.resolve():
                    continue
            except OSError:
                pass
        conflicts.append(name)

    if conflicts:
        print(
            f"⚠️  检测到 {ws_skills_dir} 下存在 {len(conflicts)} 个非当前仓库指向的同名目录/软链，会遮蔽新版技能:\n"
            f"   {', '.join(conflicts)}\n"
            f"   建议备份后清理对应的 {ws_skills_dir}/<skill> 目录。"
        )


def sync_antigravity(
    root: Path,
    skills_root: Path,
    target_dir: Path,
    is_global: bool,
    dry_run: bool,
    cfg: Dict[str, Any],
    scope: Optional[str] = None,
) -> None:
    target_resolved = target_dir.resolve()
    skills_resolved = skills_root.resolve()
    inside_target = True
    try:
        skills_resolved.relative_to(target_resolved)
    except ValueError:
        inside_target = False

    if not is_global and not inside_target:
        print(
            f"⚠️  检测到知识库目录 ({root.resolve()}) 当前位于目标工作区外部 ({target_resolved})：\n"
            "   Antigravity 项目级 .agents/ 可能受工作区边界限制而不识别外部路径；\n"
            "   建议将本仓库放入目标工作区目录内，或改用 --global 写入全局配置。"
        )

    config_file = (
        Path.home() / ".gemini" / "config" / "skills.json"
        if is_global
        else target_dir / ".agents" / "skills.json"
    )
    desired_paths = [
        format_path_for_target(d, target_dir, force_abs=is_global)
        for d in category_skill_dirs(skills_root)
    ]

    existing = {}
    if config_file.exists():
        try:
            existing = json.loads(config_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"❌ 现有配置 JSON 格式错误，已中止避免覆盖: {config_file} ({exc})")
            sys.exit(1)

    existing_entries = existing.get("entries", [])
    cleaned_entries = []
    for item in existing_entries:
        if not isinstance(item, dict):
            continue
        item_path = item.get("path")
        resolved_item = _resolve_config_path(item_path, target_dir)
        if item_path in desired_paths or resolved_item is None or not _is_within_dir(resolved_item, skills_root):
            cleaned_entries.append(item)
    existing_paths = {item.get("path") for item in cleaned_entries}
    for p in desired_paths:
        if p not in existing_paths:
            cleaned_entries.append({"path": p})
    existing["entries"] = cleaned_entries

    payload = json.dumps(existing, ensure_ascii=False, indent=2) + "\n"
    if dry_run:
        print(f"[DRY-RUN] 将写入 Antigravity 配置: {config_file}")
        print(payload)
    else:
        config_file.parent.mkdir(parents=True, exist_ok=True)
        config_file.write_text(payload, encoding="utf-8")
        print(f"✅ 已更新 Antigravity 技能配置: {config_file}")

    if not is_global:
        if inside_target:
            sync_symlinks_into_dir(
                label="antigravity+codex",
                root=root,
                skills_root=skills_root,
                dest_root=target_dir / ".agents" / "skills",
                target_dir=target_dir,
                force_abs=False,
                dry_run=dry_run,
            )
        warn_shadowing_skills(skills_root, target_dir)

    rules_src = (root / "rules").resolve()
    legacy_rules_dir = (
        Path.home() / ".gemini" / "config" / "rules"
        if is_global
        else target_dir / ".agents" / "rules"
    )
    cleanup_legacy_rule_symlinks(root, rules_src, legacy_rules_dir, dry_run)

    dest_rules_md = (
        Path.home() / ".gemini" / "GEMINI.md"
        if is_global
        else target_dir / "AGENTS.md"
    )
    sync_compiled_rules_file(
        root, rules_src, dest_rules_md, target_dir, force_abs=is_global, dry_run=dry_run, cfg=cfg, scope=scope
    )


def sync_codebuddy(
    root: Path,
    skills_root: Path,
    target_dir: Path,
    dry_run: bool,
    cfg: Dict[str, Any],
    scope: Optional[str] = None,
) -> None:
    config_file = target_dir / ".codebuddy" / "settings.json"
    rules_path = format_path_for_target(root / "rules", target_dir, force_abs=False)
    skill_paths = [
        format_path_for_target(d, target_dir, force_abs=False)
        for d in category_skill_dirs(skills_root)
    ]

    existing = {}
    if config_file.exists():
        try:
            existing = json.loads(config_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"❌ 现有配置 JSON 格式错误: {config_file} ({exc})")
            sys.exit(1)

    rules_src = (root / "rules").resolve()
    rules_dirs = []
    for p in existing.get("rulesDirs", []):
        resolved_p = _resolve_config_path(p, target_dir)
        if p == rules_path or resolved_p is None or not _is_within_dir(resolved_p, rules_src):
            rules_dirs.append(p)
    if rules_path not in rules_dirs:
        rules_dirs.append(rules_path)
    skills_dirs = []
    for p in existing.get("skillsDirs", []):
        resolved_p = _resolve_config_path(p, target_dir)
        if p in skill_paths or resolved_p is None or not _is_within_dir(resolved_p, skills_root):
            skills_dirs.append(p)
    for sp in skill_paths:
        if sp not in skills_dirs:
            skills_dirs.append(sp)
    existing["rulesDirs"] = rules_dirs
    existing["skillsDirs"] = skills_dirs

    payload = json.dumps(existing, ensure_ascii=False, indent=2) + "\n"
    if dry_run:
        print(f"[DRY-RUN] 将写入 CodeBuddy 配置: {config_file}")
        print(payload)
        return

    config_file.parent.mkdir(parents=True, exist_ok=True)
    config_file.write_text(payload, encoding="utf-8")
    print(f"✅ 已更新 CodeBuddy 配置: {config_file}")
    sync_compiled_rules_file(
        root, (root / "rules").resolve(), target_dir / "AGENTS.md", target_dir, force_abs=False, dry_run=dry_run, cfg=cfg, scope=scope
    )


def sync_symlinks_into_dir(
    label: str,
    root: Path,
    skills_root: Path,
    dest_root: Path,
    target_dir: Path,
    force_abs: bool,
    dry_run: bool,
) -> None:
    discovered = discover_skills(skills_root)
    if not discovered:
        print(f"⚠️  未发现任何 Skill（可能无权限或目录为空），已跳过同步与清理: {skills_root}")
        return
    skills_root_resolved = skills_root.resolve()

    print(f"🔗 同步目标 ({label}): {dest_root}（共发现 {len(discovered)} 个生效 Skill）")
    if not dry_run:
        dest_root.mkdir(parents=True, exist_ok=True)

    if dest_root.exists():
        for entry in sorted(dest_root.iterdir()):
            if entry.is_symlink():
                try:
                    resolved = entry.resolve(strict=False)
                    if _is_within_dir(resolved, skills_root_resolved) and entry.name not in discovered:
                        if dry_run:
                            print(f"  [DRY-RUN] 清理失效软链: {entry.name}")
                        else:
                            entry.unlink()
                            print(f"  🧹 清理失效软链: {entry.name}")
                except OSError:
                    pass

    created, updated, skipped = 0, 0, 0
    for name, src_dir in discovered.items():
        link_path = dest_root / name
        link_target = _expected_symlink_target(src_dir, dest_root, target_dir, force_abs)

        if link_path.is_symlink():
            current = os.readlink(link_path)
            if current == link_target:
                skipped += 1
                continue
            if dry_run:
                print(f"  [DRY-RUN] 更新软链: {name} -> {link_target}")
            else:
                link_path.unlink()
                link_path.symlink_to(link_target)
            updated += 1
        elif link_path.exists():
            print(f"  ⚠️  跳过非软链本地目录（避免覆盖）: {link_path}")
            skipped += 1
        else:
            if dry_run:
                print(f"  [DRY-RUN] 创建软链: {name} -> {link_target}")
            else:
                link_path.symlink_to(link_target)
            created += 1

    tag = "[DRY-RUN] " if dry_run else "✅ "
    print(f"{tag}{label} 技能同步完成: 新增 {created}, 更新 {updated}, 未变/跳过 {skipped}")


def sync_flat_symlinks(
    ide: str,
    root: Path,
    skills_root: Path,
    target_dir: Path,
    dry_run: bool,
    cfg: Dict[str, Any],
    scope: Optional[str] = None,
) -> None:
    dest_root = target_dir / FLAT_SYMLINK_DIRS[ide]
    sync_symlinks_into_dir(
        label=ide,
        root=root,
        skills_root=skills_root,
        dest_root=dest_root,
        target_dir=target_dir,
        force_abs=False,
        dry_run=dry_run,
    )
    rules_src = (root / "rules").resolve()
    dest_rules_md = target_dir / ("CLAUDE.md" if ide == "claude" else "AGENTS.md")
    sync_compiled_rules_file(
        root, rules_src, dest_rules_md, target_dir, force_abs=False, dry_run=dry_run, cfg=cfg, scope=scope
    )


def sync_scope_only(
    root: Path,
    target_dir: Path,
    is_global: bool,
    dry_run: bool,
    cfg: Dict[str, Any],
    scope: str,
) -> None:
    rules_src = (root / "rules").resolve()
    if is_global:
        sync_compiled_rules_file(
            root, rules_src, Path.home() / ".gemini" / "GEMINI.md", target_dir, force_abs=True, dry_run=dry_run, cfg=cfg, scope=scope
        )
        return

    block_start, _, _ = _marker_tokens(cfg)
    updated_any = False
    for name in ("AGENTS.md", "CLAUDE.md"):
        candidate = target_dir / name
        if candidate.is_file() and block_start in candidate.read_text(encoding="utf-8", errors="ignore"):
            sync_compiled_rules_file(
                root, rules_src, candidate, target_dir, force_abs=False, dry_run=dry_run, cfg=cfg, scope=scope
            )
            updated_any = True
    if not updated_any:
        sync_compiled_rules_file(
            root, rules_src, target_dir / "AGENTS.md", target_dir, force_abs=False, dry_run=dry_run, cfg=cfg, scope=scope
        )


def resolve_default_target(root: Path, cfg: Dict[str, Any]) -> Path:
    repo_mode = str(cfg["project"].get("repo_mode") or "multi-repo").strip().lower()
    if repo_mode == "single-repo":
        return root.resolve()
    return root.parent.resolve()


def _run_git(root: Path, git_args: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *git_args],
        cwd=str(root),
        capture_output=True,
        text=True,
    )


def _dir_has_repo_symlinks(dest_dir: Path, skills_root: Path) -> bool:
    if not dest_dir.is_dir():
        return False
    skills_root_resolved = skills_root.resolve()
    for entry in dest_dir.iterdir():
        if entry.is_symlink():
            try:
                resolved = entry.resolve(strict=False)
                if _is_within_dir(resolved, skills_root_resolved):
                    return True
            except OSError:
                pass
    return False


def _antigravity_config_belongs_to_repo(config_file: Path, target_dir: Path, skills_root: Path) -> bool:
    if not config_file.is_file():
        return False
    try:
        data = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"⚠️  跳过解析损坏的 Antigravity 配置: {config_file} ({exc})")
        return False
    if not isinstance(data, dict):
        return False
    entries = data.get("entries")
    if not isinstance(entries, list):
        return False
    for item in entries:
        if isinstance(item, dict):
            resolved = _resolve_config_path(item.get("path"), target_dir)
            if resolved is not None and _is_within_dir(resolved, skills_root):
                return True
    return False


def _codebuddy_config_belongs_to_repo(config_file: Path, target_dir: Path, root: Path, skills_root: Path) -> bool:
    if not config_file.is_file():
        return False
    try:
        data = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"⚠️  跳过解析损坏的 CodeBuddy 配置: {config_file} ({exc})")
        return False
    if not isinstance(data, dict):
        return False
    rules_src = (root / "rules").resolve()
    rules_dirs = data.get("rulesDirs")
    if isinstance(rules_dirs, list):
        for p in rules_dirs:
            resolved = _resolve_config_path(p, target_dir)
            if resolved is not None and _is_within_dir(resolved, rules_src):
                return True
    skills_dirs = data.get("skillsDirs")
    if isinstance(skills_dirs, list):
        for p in skills_dirs:
            resolved = _resolve_config_path(p, target_dir)
            if resolved is not None and _is_within_dir(resolved, skills_root):
                return True
    return False


def detect_synced_ides(root: Path, skills_root: Path, target_dir: Path, is_global: bool, cfg: Dict[str, Any]) -> List[str]:
    """探测目标工作区中已接入当前知识库仓的 IDE 列表（供 --update 自动重跑使用）。"""
    if is_global:
        global_cfg = Path.home() / ".gemini" / "config" / "skills.json"
        global_md = Path.home() / ".gemini" / "GEMINI.md"
        block_start, _, _ = _marker_tokens(cfg)
        if _antigravity_config_belongs_to_repo(global_cfg, target_dir, skills_root):
            return ["antigravity"]
        if global_md.is_file() and block_start in global_md.read_text(encoding="utf-8", errors="ignore"):
            return ["antigravity"]
        return []

    detected: List[str] = []

    ag_cfg = target_dir / ".agents" / "skills.json"
    if _antigravity_config_belongs_to_repo(ag_cfg, target_dir, skills_root):
        detected.append("antigravity")
    elif _dir_has_repo_symlinks(target_dir / ".agents" / "skills", skills_root):
        detected.append("codex")

    cb_cfg = target_dir / ".codebuddy" / "settings.json"
    if _codebuddy_config_belongs_to_repo(cb_cfg, target_dir, root, skills_root):
        detected.append("codebuddy")

    for ide in ("qoder", "claude", "cursor", "dsh"):
        if _dir_has_repo_symlinks(target_dir / FLAT_SYMLINK_DIRS[ide], skills_root):
            detected.append(ide)

    return detected


def _check_rules_file_drift(
    root: Path,
    rules_src: Path,
    dest_md: Path,
    target_dir: Path,
    force_abs: bool,
    cfg: Dict[str, Any],
    explicit_scope: Optional[str],
) -> Optional[str]:
    if not rules_src.is_dir() or not list(rules_src.glob("*.md")):
        return None
    if not dest_md.is_file():
        return f"{dest_md.name} 缺失"
    block_start, block_end, scope_re = _marker_tokens(cfg)
    effective_scope = explicit_scope or detect_existing_scope(dest_md, scope_re) or "fullstack"
    expected_block, _ = build_rules_block(
        root, rules_src, target_dir, force_abs=force_abs, scope=effective_scope, cfg=cfg
    )
    original = dest_md.read_text(encoding="utf-8", errors="ignore")
    pattern = re.compile(
        re.escape(block_start) + r"[\s\S]*?" + re.escape(block_end),
        re.MULTILINE,
    )
    m = pattern.search(original)
    if not m:
        return f"{dest_md.name} 缺少受控规则块"
    if m.group(0) != expected_block:
        return f"{dest_md.name} 规则块已过期"
    return None


def _check_symlinks_dir_drift(
    skills_root: Path,
    dest_root: Path,
    target_dir: Path,
    force_abs: bool,
) -> Optional[str]:
    discovered = discover_skills(skills_root)
    if not discovered:
        return None
    if not dest_root.is_dir():
        return f"{dest_root.name} 技能软链目录缺失"
    skills_root_resolved = skills_root.resolve()
    for entry in dest_root.iterdir():
        if entry.is_symlink():
            try:
                resolved = entry.resolve(strict=False)
                if _is_within_dir(resolved, skills_root_resolved) and entry.name not in discovered:
                    return f"存在失效软链 {entry.name}"
            except OSError:
                pass
    for name, src_dir in discovered.items():
        link_path = dest_root / name
        expected_target = _expected_symlink_target(src_dir, dest_root, target_dir, force_abs)
        if link_path.is_symlink():
            try:
                if os.readlink(link_path) != expected_target:
                    return f"软链指向需更新 ({name})"
            except OSError:
                return f"软链读取异常 ({name})"
        elif link_path.exists():
            continue
        else:
            return f"缺少技能软链 ({name})"
    return None


def _check_ide_drift(
    ide: str,
    root: Path,
    skills_root: Path,
    target_dir: Path,
    is_global: bool,
    cfg: Dict[str, Any],
    explicit_scope: Optional[str],
) -> List[str]:
    reasons: List[str] = []
    rules_src = (root / "rules").resolve()

    if ide == "antigravity":
        config_file = (
            Path.home() / ".gemini" / "config" / "skills.json"
            if is_global
            else target_dir / ".agents" / "skills.json"
        )
        desired_paths = [
            format_path_for_target(d, target_dir, force_abs=is_global)
            for d in category_skill_dirs(skills_root)
        ]
        if not config_file.is_file():
            reasons.append(f"{config_file.name} 缺失")
        else:
            try:
                data = json.loads(config_file.read_text(encoding="utf-8"))
                entries = data.get("entries", []) if isinstance(data, dict) else []
                existing_paths = {item.get("path") for item in entries if isinstance(item, dict)}
                has_stale = any(
                    isinstance(item, dict)
                    and item.get("path") not in desired_paths
                    and (_resolve_config_path(item.get("path"), target_dir) is not None)
                    and _is_within_dir(_resolve_config_path(item.get("path"), target_dir), skills_root)  # type: ignore[arg-type]
                    for item in entries
                )
                if any(p not in existing_paths for p in desired_paths) or has_stale:
                    reasons.append("Antigravity skills.json 需更新")
            except (OSError, json.JSONDecodeError):
                reasons.append("Antigravity skills.json 格式异常")

        if not is_global:
            if _is_within_dir(skills_root, target_dir):
                sym_drift = _check_symlinks_dir_drift(
                    skills_root, target_dir / ".agents" / "skills", target_dir, force_abs=False
                )
                if sym_drift:
                    reasons.append(f"antigravity: {sym_drift}")

        legacy_rules_dir = (
            Path.home() / ".gemini" / "config" / "rules"
            if is_global
            else target_dir / ".agents" / "rules"
        )
        if legacy_rules_dir.is_dir():
            for entry in legacy_rules_dir.iterdir():
                if entry.is_symlink() and _is_within_dir(entry.resolve(strict=False), rules_src):
                    reasons.append("存在旧版规则软链待清理")
                    break

        dest_md = Path.home() / ".gemini" / "GEMINI.md" if is_global else target_dir / "AGENTS.md"
        rule_drift = _check_rules_file_drift(root, rules_src, dest_md, target_dir, is_global, cfg, explicit_scope)
        if rule_drift:
            reasons.append(rule_drift)
        return reasons

    if ide == "codebuddy":
        config_file = target_dir / ".codebuddy" / "settings.json"
        rules_path = format_path_for_target(root / "rules", target_dir, force_abs=False)
        skill_paths = [
            format_path_for_target(d, target_dir, force_abs=False)
            for d in category_skill_dirs(skills_root)
        ]
        if not config_file.is_file():
            reasons.append("CodeBuddy settings.json 缺失")
        else:
            try:
                data = json.loads(config_file.read_text(encoding="utf-8"))
                rules_dirs = data.get("rulesDirs", []) if isinstance(data, dict) else []
                skills_dirs = data.get("skillsDirs", []) if isinstance(data, dict) else []
                stale_rules = any(
                    p != rules_path
                    and (_resolve_config_path(p, target_dir) is not None)
                    and _is_within_dir(_resolve_config_path(p, target_dir), rules_src)  # type: ignore[arg-type]
                    for p in rules_dirs
                )
                stale_skills = any(
                    p not in skill_paths
                    and (_resolve_config_path(p, target_dir) is not None)
                    and _is_within_dir(_resolve_config_path(p, target_dir), skills_root)  # type: ignore[arg-type]
                    for p in skills_dirs
                )
                if rules_path not in rules_dirs or any(sp not in skills_dirs for sp in skill_paths) or stale_rules or stale_skills:
                    reasons.append("CodeBuddy settings.json 需更新")
            except (OSError, json.JSONDecodeError):
                reasons.append("CodeBuddy settings.json 格式异常")
        rule_drift = _check_rules_file_drift(
            root, rules_src, target_dir / "AGENTS.md", target_dir, False, cfg, explicit_scope
        )
        if rule_drift:
            reasons.append(rule_drift)
        return reasons

    sym_drift = _check_symlinks_dir_drift(
        skills_root, target_dir / FLAT_SYMLINK_DIRS[ide], target_dir, force_abs=False
    )
    if sym_drift:
        reasons.append(f"{ide}: {sym_drift}")
    dest_md = target_dir / ("CLAUDE.md" if ide == "claude" else "AGENTS.md")
    rule_drift = _check_rules_file_drift(root, rules_src, dest_md, target_dir, False, cfg, explicit_scope)
    if rule_drift:
        reasons.append(rule_drift)
    return reasons


def detect_target_drift(
    target_ides: List[str],
    root: Path,
    skills_root: Path,
    target_dir: Path,
    is_global: bool,
    cfg: Dict[str, Any],
    explicit_scope: Optional[str],
) -> Tuple[List[str], List[str], List[Path]]:
    """检查目标工作区的规则块、IDE 配置与技能软链是否落后于当前知识库仓库。"""
    drifted_ides: List[str] = []
    drift_reasons: List[str] = []
    drifted_rule_files: List[Path] = []

    if target_ides:
        for ide in target_ides:
            ide_reasons = _check_ide_drift(ide, root, skills_root, target_dir, is_global, cfg, explicit_scope)
            if ide_reasons:
                drifted_ides.append(ide)
                for r in ide_reasons:
                    if r not in drift_reasons:
                        drift_reasons.append(r)
        return drifted_ides, drift_reasons, drifted_rule_files

    if not is_global:
        block_start, _, _ = _marker_tokens(cfg)
        rules_src = (root / "rules").resolve()
        for name in ("AGENTS.md", "CLAUDE.md"):
            candidate = target_dir / name
            if candidate.is_file() and block_start in candidate.read_text(encoding="utf-8", errors="ignore"):
                rule_drift = _check_rules_file_drift(
                    root, rules_src, candidate, target_dir, False, cfg, explicit_scope
                )
                if rule_drift:
                    drifted_rule_files.append(candidate)
                    if rule_drift not in drift_reasons:
                        drift_reasons.append(rule_drift)

    return drifted_ides, drift_reasons, drifted_rule_files


def _is_git_ancestor(root: Path, ancestor: str, descendant: str) -> bool:
    return _run_git(root, ["merge-base", "--is-ancestor", ancestor, descendant]).returncode == 0


def _script_changed_between(root: Path, old_ref: str, new_ref: str) -> bool:
    diff_proc = _run_git(root, ["diff", "--name-only", old_ref, new_ref])
    if diff_proc.returncode != 0:
        return False
    return any(line.strip() == "scripts/sync_ide.py" for line in diff_proc.stdout.splitlines())


def _extract_skill_name(rel_path: str) -> Optional[str]:
    parts = Path(rel_path).parts
    if len(parts) >= 3 and parts[0] == "skills":
        if parts[1] in CATEGORY_DIRS and len(parts) >= 4:
            return parts[2]
        if not parts[1].startswith((".", "_")):
            return parts[1]
    return None


def _is_skill_manifest(rel_path: str) -> bool:
    p = Path(rel_path)
    return len(p.parts) >= 3 and p.parts[0] == "skills" and p.name in ("SKILL.md", "skill.md")


def _skill_status_changed(root: Path, old_ref: str, new_ref: str, rel_path: str) -> bool:
    old_proc = _run_git(root, ["show", f"{old_ref}:{rel_path}"])
    new_proc = _run_git(root, ["show", f"{new_ref}:{rel_path}"])
    if old_proc.returncode != 0 or new_proc.returncode != 0:
        return False
    old_fm, _ = _parse_frontmatter(old_proc.stdout)
    new_fm, _ = _parse_frontmatter(new_proc.stdout)
    old_meta = old_fm.get("metadata") if isinstance(old_fm.get("metadata"), dict) else {}
    new_meta = new_fm.get("metadata") if isinstance(new_fm.get("metadata"), dict) else {}
    return old_meta.get("status") != new_meta.get("status")


def analyze_update_changes(root: Path, old_ref: str, new_ref: str) -> Dict[str, Any]:
    """分析两次提交间的变更分类与是否需要重跑 IDE 同步。"""
    diff_proc = _run_git(root, ["diff", "--name-status", "-M", old_ref, new_ref])
    rules_changes: List[str] = []
    skill_struct_changes: List[str] = []
    skill_content_names: List[str] = []
    knowledge_changes: List[str] = []
    other_changes: List[str] = []
    core_config_changed = False

    for line in diff_proc.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0].strip()
        paths = parts[1:]
        if not paths:
            continue
        primary = paths[-1]
        display = f"{status} {paths[0]} -> {paths[1]}" if len(paths) >= 2 else f"{status} {primary}"

        if any(p.startswith("rules/") for p in paths):
            rules_changes.append(display)
        elif any(p.startswith("skills/") for p in paths):
            if any(_is_skill_manifest(p) for p in paths) and status.startswith(("A", "D", "R")):
                skill_struct_changes.append(display)
            elif status == "M" and _is_skill_manifest(primary) and _skill_status_changed(root, old_ref, new_ref, primary):
                skill_struct_changes.append(f"STATUS {primary}")
            else:
                sname = _extract_skill_name(primary)
                if sname and sname not in skill_content_names:
                    skill_content_names.append(sname)
                elif not sname:
                    other_changes.append(display)
        elif any(p.startswith("knowledge/") for p in paths):
            knowledge_changes.append(display)
        else:
            other_changes.append(display)
            if any(p in ("strata.yaml", "scripts/sync_ide.py") for p in paths):
                core_config_changed = True

    resync_reasons: List[str] = []
    if rules_changes:
        resync_reasons.append("rules/ 常驻底线规则有变更（需重新编译规则块）")
    if skill_struct_changes:
        resync_reasons.append("Skill 目录新增/移除/重命名或状态变更（需刷新软链与配置）")
    if core_config_changed:
        resync_reasons.append("strata.yaml 或 sync_ide.py 有更新")

    return {
        "rules": rules_changes,
        "skill_struct": skill_struct_changes,
        "skill_content": skill_content_names,
        "knowledge": knowledge_changes,
        "other": other_changes,
        "resync_reasons": resync_reasons,
    }


def print_update_summary(root: Path, old_ref: str, new_ref: str, summary: Dict[str, Any]) -> None:
    log_proc = _run_git(root, ["log", "--oneline", f"{old_ref}..{new_ref}"])
    commits = [l.strip() for l in log_proc.stdout.splitlines() if l.strip()]
    print(f"\n📦 本次共拉取 {len(commits)} 条新提交（{old_ref[:7]}..{new_ref[:7]}）：")
    for c in commits[:10]:
        print(f"   - {c}")
    if len(commits) > 10:
        print(f"   ... 其余 {len(commits) - 10} 条提交已省略")

    print("\n📋 变更分类摘要：")
    if summary["rules"]:
        print(f"   - 常驻规则（rules/，{len(summary['rules'])} 项）：{', '.join(summary['rules'][:6])}")
    if summary["skill_struct"]:
        print(f"   - Skill 目录/状态变动（{len(summary['skill_struct'])} 项）：{', '.join(summary['skill_struct'][:6])}")
    if summary["skill_content"]:
        print(f"   - 已有 Skill 正文更新（{len(summary['skill_content'])} 个，软链实时生效）：{', '.join(summary['skill_content'])}")
    if summary["knowledge"]:
        print(f"   - 知识库文档（knowledge/，{len(summary['knowledge'])} 项，实时生效）：{', '.join(summary['knowledge'][:6])}")
    if summary["other"]:
        print(f"   - 其他文件（{len(summary['other'])} 项）：{', '.join(summary['other'][:6])}")


def run_sync_for_ide(
    ide: str,
    root: Path,
    skills_root: Path,
    target_dir: Path,
    is_global: bool,
    dry_run: bool,
    cfg: Dict[str, Any],
    scope: Optional[str],
) -> None:
    if ide == "antigravity":
        sync_antigravity(root, skills_root, target_dir, is_global, dry_run, cfg, scope=scope)
    elif ide == "codebuddy":
        sync_codebuddy(root, skills_root, target_dir, dry_run, cfg, scope=scope)
    else:
        sync_flat_symlinks(ide, root, skills_root, target_dir, dry_run, cfg, scope=scope)


def _handle_no_remote_change(
    root: Path,
    skills_root: Path,
    target_dir: Path,
    explicit_ide: Optional[str],
    explicit_scope: Optional[str],
    is_global: bool,
    dry_run: bool,
    cfg: Dict[str, Any],
) -> None:
    if explicit_ide:
        run_sync_for_ide(explicit_ide, root, skills_root, target_dir, is_global, dry_run, cfg, explicit_scope)
        return
    if explicit_scope:
        sync_scope_only(root, target_dir, is_global, dry_run, cfg, explicit_scope)
        return

    detected_ides = detect_synced_ides(root, skills_root, target_dir, is_global, cfg)
    drifted_ides, drift_reasons, drifted_rule_files = detect_target_drift(
        detected_ides, root, skills_root, target_dir, is_global, cfg, explicit_scope
    )
    if not drifted_ides and not drifted_rule_files:
        print("ℹ️  本地配置与当前仓库一致，无需更新（如需强制重建，请显式传入 --ide <工具>）。")
        return

    reasons_text = "；".join(drift_reasons)
    if dry_run:
        targets = drifted_ides if drifted_ides else [p.name for p in drifted_rule_files]
        print(f"[DRY-RUN] 检测到本地配置与当前仓库存在漂移（{reasons_text}），执行 --update 后将刷新：{', '.join(targets)}")
        return

    print(f"🔧 检测到本地配置与当前仓库存在漂移（{reasons_text}），正在自动补齐同步...")
    for ide in drifted_ides:
        run_sync_for_ide(ide, root, skills_root, target_dir, is_global, dry_run=False, cfg=cfg, scope=explicit_scope)
    if drifted_rule_files:
        _, _, scope_re = _marker_tokens(cfg)
        for candidate in drifted_rule_files:
            preserved_scope = detect_existing_scope(candidate, scope_re) or "fullstack"
            sync_compiled_rules_file(
                root, (root / "rules").resolve(), candidate, target_dir, force_abs=False, dry_run=False, cfg=cfg, scope=preserved_scope
            )


def run_update_workflow(
    root: Path,
    skills_root: Path,
    target_dir: Path,
    explicit_ide: Optional[str],
    explicit_scope: Optional[str],
    is_global: bool,
    dry_run: bool,
    cfg: Dict[str, Any],
) -> None:
    if _run_git(root, ["rev-parse", "--is-inside-work-tree"]).returncode != 0:
        print(f"❌ 当前目录不是 Git 仓库，无法执行 --update: {root}")
        sys.exit(1)

    branch_proc = _run_git(root, ["rev-parse", "--abbrev-ref", "HEAD"])
    branch = branch_proc.stdout.strip()
    if branch_proc.returncode != 0 or not branch or branch == "HEAD":
        print("❌ 当前处于游离态（detached HEAD），无法执行 --update，请先切回正常分支。")
        sys.exit(1)

    reexec_old_head = os.environ.get("SYNC_IDE_OLD_HEAD", "").strip()
    is_reexec = os.environ.get("SYNC_IDE_REEXEC") == "1" and bool(reexec_old_head)

    if is_reexec and not dry_run:
        old_head = reexec_old_head
        new_head = _run_git(root, ["rev-parse", "HEAD"]).stdout.strip()
    elif dry_run:
        old_head = _run_git(root, ["rev-parse", "HEAD"]).stdout.strip()
        if _run_git(root, ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"]).returncode != 0:
            print("❌ 当前分支未关联上游追踪分支（upstream），请先设置 tracking branch 或手动拉取。")
            sys.exit(1)
        print(f"[DRY-RUN] 正在检查远端更新（{root.name} @ {branch}，不修改工作区）...")
        fetch_proc = _run_git(root, ["fetch"])
        if fetch_proc.returncode != 0:
            print(f"❌ git fetch 失败：\n{(fetch_proc.stderr or fetch_proc.stdout).strip()}")
            sys.exit(1)
        up_head = _run_git(root, ["rev-parse", "@{u}"]).stdout.strip()
        if old_head == up_head:
            print(f"✅ 仓库已是最新提交（{old_head[:7]}），无远端新变更。")
            _handle_no_remote_change(root, skills_root, target_dir, explicit_ide, explicit_scope, is_global, dry_run, cfg)
            return
        if _is_git_ancestor(root, up_head, old_head):
            ahead_cnt = _run_git(root, ["rev-list", "--count", f"{up_head}..{old_head}"]).stdout.strip() or "0"
            print(
                f"✅ 本地分支领先上游 {ahead_cnt} 条提交（HEAD={old_head[:7]}，upstream={up_head[:7]}），"
                "无远端新变更（git pull --ff-only 不会改动仓库）。"
            )
            _handle_no_remote_change(root, skills_root, target_dir, explicit_ide, explicit_scope, is_global, dry_run, cfg)
            return
        if not _is_git_ancestor(root, old_head, up_head):
            ahead_cnt = _run_git(root, ["rev-list", "--count", f"{up_head}..{old_head}"]).stdout.strip() or "?"
            behind_cnt = _run_git(root, ["rev-list", "--count", f"{old_head}..{up_head}"]).stdout.strip() or "?"
            print(
                f"❌ [DRY-RUN] 本地分支与上游已分叉（本地领先 {ahead_cnt} 条，远端领先 {behind_cnt} 条；"
                f"HEAD={old_head[:7]}，upstream={up_head[:7]}）。"
            )
            print("💡 真实执行 git pull --ff-only 将失败；请先合并/变基解决分支分叉后再重试。")
            sys.exit(1)
        new_head = up_head
    else:
        old_head = _run_git(root, ["rev-parse", "HEAD"]).stdout.strip()
        print(f"🔄 正在拉取最新更新（{root.name} @ {branch}）...")
        pull_proc = _run_git(root, ["pull", "--ff-only"])
        if pull_proc.returncode != 0:
            err = (pull_proc.stderr or pull_proc.stdout).strip()
            print(f"❌ git pull --ff-only 失败（已保留现场，未做强制覆盖）：\n{err}")
            print("💡 请先提交/暂存本地改动或解决分支分叉后再重试。")
            sys.exit(1)
        new_head = _run_git(root, ["rev-parse", "HEAD"]).stdout.strip()

        if old_head != new_head and _script_changed_between(root, old_head, new_head):
            script_path = Path(__file__).resolve()
            if script_path.is_file():
                print("🔁 检测到 scripts/sync_ide.py 已更新，正在切换至新版脚本继续完成分析与同步...", flush=True)
                sys.stdout.flush()
                child_env = os.environ.copy()
                child_env["SYNC_IDE_REEXEC"] = "1"
                child_env["SYNC_IDE_OLD_HEAD"] = old_head
                proc = subprocess.run([sys.executable, str(script_path), *sys.argv[1:]], env=child_env)
                sys.exit(proc.returncode)

    if old_head == new_head:
        print(f"✅ 仓库已是最新提交（{old_head[:7]}），无远端新变更。")
        _handle_no_remote_change(root, skills_root, target_dir, explicit_ide, explicit_scope, is_global, dry_run, cfg)
        return

    # 拉取后重新加载可能已更新的 strata.yaml
    if not dry_run:
        cfg = load_strata_config(root)

    summary = analyze_update_changes(root, old_head, new_head)
    print_update_summary(root, old_head, new_head, summary)

    target_ides = [explicit_ide] if explicit_ide else detect_synced_ides(root, skills_root, target_dir, is_global, cfg)
    drifted_ides: List[str] = []
    drift_reasons: List[str] = []
    drifted_rule_files: List[Path] = []
    if not summary["resync_reasons"] and not explicit_ide and not explicit_scope:
        drifted_ides, drift_reasons, drifted_rule_files = detect_target_drift(
            target_ides, root, skills_root, target_dir, is_global, cfg, explicit_scope
        )

    needs_resync = (
        bool(summary["resync_reasons"])
        or bool(explicit_ide)
        or bool(explicit_scope)
        or bool(drifted_ides)
        or bool(drifted_rule_files)
    )
    if not needs_resync:
        print("\n✨ 本次仅更新知识库文档或已有 Skill 正文，已通过软链实时生效，无需重跑 IDE 同步。")
        return

    all_reasons = list(summary["resync_reasons"])
    for r in drift_reasons:
        if r not in all_reasons:
            all_reasons.append(r)
    reasons_text = "；".join(all_reasons) if all_reasons else "显式指定同步参数"

    if dry_run:
        ides_for_preview = target_ides if (summary["resync_reasons"] or explicit_ide or explicit_scope) else (
            drifted_ides if drifted_ides else [p.name for p in drifted_rule_files]
        )
        ide_label = ", ".join(ides_for_preview) if ides_for_preview else "未检测到已接入 IDE（需首次传 --ide）"
        print(f"\n[DRY-RUN] 检测到需重跑同步（{reasons_text}），拉取后将刷新：{ide_label}")
        return

    print(f"\n🔧 检测到需刷新本地配置（{reasons_text}）...")
    ides_to_sync = target_ides if (summary["resync_reasons"] or explicit_ide or explicit_scope) else drifted_ides
    if ides_to_sync:
        for ide in ides_to_sync:
            run_sync_for_ide(ide, root, skills_root, target_dir, is_global, dry_run=False, cfg=cfg, scope=explicit_scope)
        return

    # 若未检测到具体 IDE 目录，但已有受控规则文件且仅规则变动/漂移，补刷新规则块
    block_start, _, scope_re = _marker_tokens(cfg)
    refreshed_rules = False
    for name in ("AGENTS.md", "CLAUDE.md"):
        candidate = target_dir / name
        if candidate.is_file() and block_start in candidate.read_text(encoding="utf-8", errors="ignore"):
            preserved_scope = explicit_scope or detect_existing_scope(candidate, scope_re) or "fullstack"
            sync_compiled_rules_file(
                root, (root / "rules").resolve(), candidate, target_dir, force_abs=False, dry_run=False, cfg=cfg, scope=preserved_scope
            )
            refreshed_rules = True
    if not refreshed_rules or summary["skill_struct"]:
        print(
            f"⚠️  未在 {target_dir} 检测到已接入的 IDE 技能目录；"
            "请运行一次 `python3 <repo>/scripts/sync_ide.py --ide <工具>` 完成首次接入。"
        )


def main() -> None:
    root = repo_root()
    cfg = load_strata_config(root)

    parser = argparse.ArgumentParser(
        description="将知识库分类技能与分级全局规则适配到主流 AI IDE，并支持一键拉取更新与默认范围配置"
    )
    parser.add_argument(
        "--ide",
        choices=["antigravity", "codebuddy", "codex", "qoder", "claude", "cursor", "dsh"],
        help="目标 AI 编程工具（仅切换默认范围或 --update 时可省略）",
    )
    parser.add_argument(
        "--scope",
        choices=list(VALID_SCOPES),
        default=None,
        help="本机默认开发范围：backend（仅后端）| frontend（仅前端）| fullstack（前后端全栈）；未传时沿用上次设置或交互选择",
    )
    parser.add_argument(
        "--target",
        default=None,
        help="目标工作区根目录（multi-repo 默认取上级父仓，single-repo 默认取当前目录；配合 --global 时可省略）",
    )
    parser.add_argument(
        "--global",
        dest="is_global",
        action="store_true",
        help="仅 antigravity 适用：写入本机全局 ~/.gemini/config/skills.json 并同步规则至 ~/.gemini/GEMINI.md",
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="一键拉取本仓库最新提交（git pull --ff-only），展示变更摘要，并仅在涉及规则或 Skill 目录变动时自动重跑同步",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅预览将要写入的配置或软链（配合 --update 时仅检查远端差异，不拉取不写盘）",
    )
    args = parser.parse_args()

    if not args.ide and not args.scope and not args.update:
        parser.error("请至少指定 --ide <工具>（初始化同步）、--scope <范围>（切换默认范围）或 --update（一键拉取更新）")

    skills_root = root / "skills"
    target_dir = Path(args.target).resolve() if args.target else resolve_default_target(root, cfg)

    if args.update:
        run_update_workflow(
            root=root,
            skills_root=skills_root,
            target_dir=target_dir,
            explicit_ide=args.ide,
            explicit_scope=args.scope,
            is_global=args.is_global,
            dry_run=args.dry_run,
            cfg=cfg,
        )
        return

    if not args.ide:
        sync_scope_only(root, target_dir, args.is_global, args.dry_run, cfg, args.scope)
        return

    run_sync_for_ide(args.ide, root, skills_root, target_dir, args.is_global, args.dry_run, cfg, args.scope)


if __name__ == "__main__":
    main()
