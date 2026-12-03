#!/usr/bin/env python3
"""
知识库质量自动校验脚本（零第三方依赖；若安装 PyYAML 则优先使用）

检查项:
  1. knowledge/ 下 baseline / adr / specs 文档的标准 YAML Frontmatter 必填字段与枚举值
  2. adr/ 与 specs/ 的 YYYY-MM-DD-<kebab-topic>.md 命名规范
  3. superseded 状态 ADR 必须声明有效 superseded_by 指向
  4. 必备章节检查与篇幅超限告警（防止把源码明细抄进基线）
  5. knowledge/INDEX.md 生效登记完整性与废弃反向残留检查
  6. Spec 中 scope 与 submodules 一致性检查（自动读取 kb-config.yaml 路径前缀）
  7. knowledge/ 内所有 Markdown 相对路径链接零断链检查
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATED_FILE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

DEFAULT_BACKEND_PREFIXES = ["backend/", "services/"]
DEFAULT_FRONTEND_PREFIXES = ["front", "frontend/", "web/"]


def parse_yaml_frontmatter(yaml_text: str) -> Dict[str, Any]:
    """优先使用 PyYAML；未安装时自动降级为标准库 Frontmatter 解析器。"""
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(yaml_text)
        return data if isinstance(data, dict) else {}
    except ImportError:
        pass

    result: Dict[str, Any] = {}
    lines = yaml_text.splitlines()
    i = 0

    def strip_comment(val: str) -> str:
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

    def parse_scalar(val: str) -> Any:
        v = strip_comment(val)
        if not v or v in ("null", "~"):
            return None
        if v.startswith("[") and v.endswith("]"):
            inner = v[1:-1].strip()
            if not inner:
                return []
            return [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            return v[1:-1]
        if v == "true":
            return True
        if v == "false":
            return False
        return v

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in line:
            i += 1
            continue
        key, raw_val = line.split(":", 1)
        key = key.strip()
        raw_val = strip_comment(raw_val)

        if raw_val in (">", ">-", "|", "|-"):
            block: List[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            result[key] = " ".join(x for x in block if x)
            continue

        if raw_val == "":
            nested_dict: Dict[str, Any] = {}
            nested_list: List[Any] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t")):
                sub = lines[i].strip()
                if not sub or sub.startswith("#"):
                    i += 1
                    continue
                if sub.startswith("- "):
                    nested_list.append(parse_scalar(sub[2:]))
                elif ":" in sub:
                    sk, sv = sub.split(":", 1)
                    nested_dict[sk.strip()] = parse_scalar(sv)
                i += 1
            result[key] = nested_list if nested_list else nested_dict
            continue

        result[key] = parse_scalar(raw_val)
        i += 1

    return result


def load_path_prefixes(knowledge_root: Path) -> Tuple[List[str], List[str]]:
    cfg_file = knowledge_root.parent / "kb-config.yaml"
    if not cfg_file.is_file():
        return DEFAULT_BACKEND_PREFIXES, DEFAULT_FRONTEND_PREFIXES
    text = cfg_file.read_text(encoding="utf-8")
    backend: List[str] = []
    frontend: List[str] = []
    current: Optional[List[str]] = None
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("backend_prefixes:"):
            current = backend
            continue
        if s.startswith("frontend_prefixes:"):
            current = frontend
            continue
        if not raw.startswith((" ", "\t")):
            current = None
            continue
        if current is not None:
            if s.startswith("- "):
                val = s[2:].split("#", 1)[0].strip().strip('"').strip("'")
                if val:
                    current.append(val)
            elif ":" in s:
                current = None
    return backend or DEFAULT_BACKEND_PREFIXES, frontend or DEFAULT_FRONTEND_PREFIXES


def matches_prefix(sub: str, prefixes: List[str]) -> bool:
    norm = sub.strip().rstrip("/")
    for p in prefixes:
        p_norm = p.strip().rstrip("/")
        if not p_norm:
            continue
        if norm == p_norm or norm.startswith(p_norm + "/"):
            return True
    return False


def extract_frontmatter(text: str) -> Tuple[Optional[Dict[str, Any]], str, Optional[str]]:
    if not text.startswith("---"):
        return None, text, "缺少 YAML Frontmatter（必须以 '---' 开头）"
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text, "YAML Frontmatter 缺少结束标记 '---'"
    try:
        fm = parse_yaml_frontmatter(parts[1])
    except Exception as exc:
        return None, parts[2], f"Frontmatter 解析失败: {exc}"
    return fm, parts[2], None


def check_links(md_path: Path, body: str, knowledge_root: Path, errors: List[str]) -> None:
    rel = md_path.relative_to(knowledge_root).as_posix()
    body_no_code = re.sub(r"```[\s\S]*?```", "", body)
    for match in LINK_RE.finditer(body_no_code):
        href = match.group(1).split("#")[0].strip()
        if not href or href.startswith(("http://", "https://", "mailto:")) or "<" in href:
            continue
        target = (md_path.parent / href).resolve()
        if not target.exists():
            errors.append(f"❌ [{rel}] 存在断链: {href}")


def validate_knowledge(knowledge_root: Path, strict: bool = False) -> bool:
    errors: List[str] = []
    warnings: List[str] = []

    if not knowledge_root.exists():
        print(f"❌ 知识库目录不存在: {knowledge_root}")
        return False

    backend_prefixes, frontend_prefixes = load_path_prefixes(knowledge_root)

    index_file = knowledge_root / "INDEX.md"
    index_text = ""
    if not index_file.exists():
        errors.append("❌ 缺少知识库总路由地图: knowledge/INDEX.md")
    else:
        index_text = index_file.read_text(encoding="utf-8")
        check_links(index_file, index_text, knowledge_root, errors)

    glossary = knowledge_root / "glossary.md"
    if not glossary.exists():
        errors.append("❌ 缺少术语表: knowledge/glossary.md")
    else:
        check_links(glossary, glossary.read_text(encoding="utf-8"), knowledge_root, errors)

    active_baselines: List[str] = []
    active_adrs: List[str] = []
    inactive_baselines: List[str] = []
    inactive_adrs: List[str] = []

    # 1. Baseline 校验
    baseline_dir = knowledge_root / "baseline"
    if baseline_dir.is_dir():
        for md in sorted(baseline_dir.glob("*.md")):
            rel = md.relative_to(knowledge_root).as_posix()
            txt = md.read_text(encoding="utf-8")
            fm, body, err = extract_frontmatter(txt)
            if err:
                errors.append(f"❌ [{rel}] {err}")
                continue
            assert fm is not None
            if fm.get("type") != "baseline":
                errors.append(f"❌ [{rel}] Frontmatter type 必须为 'baseline'")
            for field in ("domain", "submodules", "status", "updated", "tags"):
                if not fm.get(field):
                    errors.append(f"❌ [{rel}] Frontmatter 缺少必填字段: {field}")
            status = fm.get("status")
            if status not in ("active", "deprecated"):
                errors.append(f"❌ [{rel}] status 无效: '{status}'（允许: active / deprecated）")
            elif status == "active":
                active_baselines.append(rel)
            else:
                inactive_baselines.append(rel)
            if fm.get("updated") and not DATE_RE.match(str(fm["updated"])):
                errors.append(f"❌ [{rel}] updated 日期格式须为 YYYY-MM-DD: {fm['updated']}")
            for pat, label in [
                (r"##\s*.*职责|##\s*.*定位", "模块定位与职责边界"),
                (r"##\s*.*能力|##\s*.*全貌", "核心能力全貌"),
                (r"##\s*.*不变量|##\s*.*边界|##\s*.*约束", "核心数据不变量/约束"),
            ]:
                if not re.search(pat, body):
                    warnings.append(f"⚠️ [{rel}] 建议包含章节: {label}")
            if txt.count("\n") > 260:
                warnings.append(f"⚠️ [{rel}] 篇幅较长 ({txt.count(chr(10))} 行)，请核对是否误抄源码细节")
            check_links(md, body, knowledge_root, errors)

    # 2. ADR 校验
    adr_dir = knowledge_root / "adr"
    if adr_dir.is_dir():
        for md in sorted(adr_dir.glob("*.md")):
            rel = md.relative_to(knowledge_root).as_posix()
            if not DATED_FILE_RE.match(md.name):
                errors.append(f"❌ [{rel}] 文件名须符合 YYYY-MM-DD-<kebab-topic>.md 规范")
            txt = md.read_text(encoding="utf-8")
            fm, body, err = extract_frontmatter(txt)
            if err:
                errors.append(f"❌ [{rel}] {err}")
                continue
            assert fm is not None
            if fm.get("type") != "adr":
                errors.append(f"❌ [{rel}] Frontmatter type 必须为 'adr'")
            for field in ("domain", "submodules", "status", "date", "tags"):
                if not fm.get(field):
                    errors.append(f"❌ [{rel}] Frontmatter 缺少必填字段: {field}")
            status = fm.get("status")
            if status not in ("active", "superseded", "deprecated"):
                errors.append(f"❌ [{rel}] status 无效: '{status}'（允许: active / superseded / deprecated）")
            elif status == "active":
                active_adrs.append(rel)
            elif status == "superseded":
                inactive_adrs.append(rel)
                sup_by = fm.get("superseded_by")
                if not sup_by:
                    errors.append(f"❌ [{rel}] status=superseded 时必须声明 superseded_by")
                elif not (md.parent / str(sup_by)).resolve().exists():
                    errors.append(f"❌ [{rel}] superseded_by 指向的文件不存在: {sup_by}")
            elif status == "deprecated":
                inactive_adrs.append(rel)
            if fm.get("date") and not DATE_RE.match(str(fm["date"])):
                errors.append(f"❌ [{rel}] date 格式须为 YYYY-MM-DD: {fm['date']}")
            for pat, label in [
                (r"##\s*背景", "背景"),
                (r"##\s*决策结论", "决策结论"),
                (r"##\s*关键约束|##\s*约束与边界", "关键约束"),
                (r"##\s*放弃的备选方案", "放弃的备选方案"),
            ]:
                if not re.search(pat, body):
                    errors.append(f"❌ [{rel}] 缺少必需章节: {label}")
            check_links(md, body, knowledge_root, errors)

    # 3. Specs 校验（跳过 drafts/）
    specs_dir = knowledge_root / "specs"
    if specs_dir.is_dir():
        for md in sorted(specs_dir.glob("*.md")):
            rel = md.relative_to(knowledge_root).as_posix()
            if not DATED_FILE_RE.match(md.name):
                errors.append(f"❌ [{rel}] 文件名须符合 YYYY-MM-DD-<kebab-topic>.md 规范")
            txt = md.read_text(encoding="utf-8")
            fm, body, err = extract_frontmatter(txt)
            if err:
                errors.append(f"❌ [{rel}] {err}")
                continue
            assert fm is not None
            if fm.get("type") != "spec":
                errors.append(f"❌ [{rel}] Frontmatter type 必须为 'spec'")
            for field in ("level", "domain", "submodules", "status", "date"):
                if not fm.get(field):
                    errors.append(f"❌ [{rel}] Frontmatter 缺少必填字段: {field}")
            if fm.get("level") not in ("L2", "L3"):
                errors.append(f"❌ [{rel}] level 无效: '{fm.get('level')}'（允许: L2 / L3）")
            scope = fm.get("scope")
            if scope is not None:
                if scope not in ("backend", "frontend", "fullstack"):
                    errors.append(f"❌ [{rel}] scope 无效: '{scope}'（允许: backend / frontend / fullstack）")
                else:
                    subs = fm.get("submodules") or []
                    if isinstance(subs, str):
                        subs = [subs]
                    has_front = any(matches_prefix(str(s), frontend_prefixes) for s in subs)
                    has_backend = any(matches_prefix(str(s), backend_prefixes) for s in subs)
                    if scope == "backend" and has_front:
                        errors.append(f"❌ [{rel}] scope=backend 时 submodules 不应包含前端路径: {subs}")
                    elif scope == "frontend" and has_backend:
                        errors.append(f"❌ [{rel}] scope=frontend 时 submodules 不应包含后端路径: {subs}")
            status = fm.get("status")
            if status not in ("draft", "approved", "deprecated", "archived"):
                errors.append(f"❌ [{rel}] status 无效: '{status}'（允许: draft / approved / deprecated）")
            elif status == "draft":
                warnings.append(f"⚠️ [{rel}] status 仍为 draft，未定稿草稿应放在 specs/drafts/")
            spec_required = [
                (r"##\s*.*目标与边界", "目标与边界"),
                (r"##\s*.*验收", "验收清单"),
            ]
            if fm.get("level") == "L3":
                spec_required.insert(1, (r"##\s*.*方案选型", "方案选型"))
            for pat, label in spec_required:
                if not re.search(pat, body):
                    warnings.append(f"⚠️ [{rel}] 建议包含章节: {label}")
            check_links(md, body, knowledge_root, errors)

    # 4. INDEX.md 生效登记完整性与废弃反向检查
    if index_text:
        cleaned_index = re.sub(r"<!--[\s\S]*?-->", "", index_text)
        cleaned_index = re.sub(r"```[\s\S]*?```", "", cleaned_index)
        active_index_section = re.split(r"^##\s*三、", cleaned_index, maxsplit=1, flags=re.MULTILINE)[0]

        for rel in active_baselines:
            if rel not in active_index_section:
                errors.append(f"❌ [INDEX.md] 生效路由表未登记生效基线: {rel}")
        for rel in active_adrs:
            if rel not in active_index_section:
                errors.append(f"❌ [INDEX.md] 生效索引区未登记生效 ADR: {rel}")
        for rel in inactive_baselines:
            if rel in active_index_section or Path(rel).name in active_index_section:
                errors.append(f"❌ [INDEX.md] 生效路由表中仍残留已废弃基线（请移除）: {rel}")
        for rel in inactive_adrs:
            if rel in active_index_section or Path(rel).name in active_index_section:
                errors.append(f"❌ [INDEX.md] 生效索引区仍残留已替代/已废弃 ADR（请从生效列表移除）: {rel}")

    print("=" * 60)
    print(f"📚 知识库质量校验: {knowledge_root}")
    print("=" * 60)
    print(f"  生效基线: {len(active_baselines)} | 生效 ADR: {len(active_adrs)}")
    if warnings:
        print("\n⚠️  警告:")
        for w in warnings:
            print(f"  {w}")
    if errors:
        print("\n❌ 错误:")
        for e in errors:
            print(f"  {e}")
        print(f"\n💥 知识库校验失败（{len(errors)} 错误, {len(warnings)} 警告）")
        return False

    print(f"\n✅ 知识库校验通过！（0 错误, {len(warnings)} 警告）")
    return not (strict and warnings)


def main() -> None:
    parser = argparse.ArgumentParser(description="知识库质量校验工具")
    parser.add_argument(
        "path",
        nargs="?",
        default=str(Path(__file__).resolve().parent.parent / "knowledge"),
        help="knowledge 目录路径（默认当前仓库 knowledge/）",
    )
    parser.add_argument("--strict", "-s", action="store_true", help="严格模式（警告视为错误）")
    args = parser.parse_args()
    ok = validate_knowledge(Path(args.path), strict=args.strict)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
