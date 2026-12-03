#!/usr/bin/env python3
"""
Rule 质量验证脚本
自动检查 Rule 是否符合规范（优先 PyYAML，缺失时自动降级标准库解析）
"""

import sys
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple, Optional


def _parse_yaml_frontmatter(yaml_text: str) -> Dict[str, Any]:
    """优先使用 PyYAML；未安装时降级为标准库 Frontmatter 解析器。"""
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(yaml_text)
        return data if isinstance(data, dict) else {}
    except ImportError:
        pass

    result: Dict[str, Any] = {}
    lines = yaml_text.splitlines()
    i = 0

    def parse_scalar(val: str) -> Any:
        v = val.strip()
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
        raw_val = raw_val.strip()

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


class RuleValidator:
    """Rule 验证器"""

    def __init__(self, rule_path: str):
        self.rule_path = Path(rule_path)
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.rule_name = self.rule_path.stem

    def validate(self) -> Tuple[bool, List[str], List[str]]:
        print(f"\n🔍 验证 Rule: {self.rule_name}")
        print("=" * 50)

        if not self.rule_path.exists():
            self.errors.append(f"❌ Rule 文件不存在: {self.rule_path}")
            self._print_results()
            return False, self.errors, self.warnings

        content = self._read_content()
        if content:
            self._validate_frontmatter(content)
            self._validate_content(content)

        self._validate_naming()
        self._print_results()

        return len(self.errors) == 0, self.errors, self.warnings

    def _read_content(self) -> Optional[str]:
        try:
            with open(self.rule_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            self.errors.append(f"❌ 无法读取 Rule 文件: {e}")
            return None

    def _validate_frontmatter(self, content: str):
        if not content.startswith("---"):
            self.errors.append("❌ Rule 文件必须以 '---' 开头（Frontmatter）")
            return

        parts = content.split("---", 2)
        if len(parts) < 3:
            self.errors.append("❌ Frontmatter 格式错误，缺少结束标记 '---'")
            return

        try:
            frontmatter = _parse_yaml_frontmatter(parts[1])
        except Exception as e:
            self.errors.append(f"❌ Frontmatter YAML 解析错误: {e}")
            return

        if not frontmatter:
            self.errors.append("❌ Frontmatter 为空")
            return

        if "name" not in frontmatter:
            self.errors.append("❌ Frontmatter 缺少 'name' 字段")
        elif frontmatter["name"] != self.rule_name:
            self.warnings.append(f"⚠️ Frontmatter name '{frontmatter['name']}' 与文件名 '{self.rule_name}' 不一致")

        if "description" not in frontmatter:
            self.errors.append("❌ Frontmatter 缺少 'description' 字段")
        else:
            desc = str(frontmatter["description"] or "")
            if not desc or len(desc) < 10:
                self.errors.append(f"❌ Description 太短 ({len(desc)} 字符)，建议 10-200 字符")
            elif len(desc) > 200:
                self.warnings.append(f"⚠️ Description 过长 ({len(desc)} 字符)，建议不超过 200 字符")

        if "metadata" not in frontmatter:
            self.errors.append("❌ Frontmatter 缺少 'metadata' 字段")
        else:
            meta = frontmatter["metadata"]
            if not isinstance(meta, dict):
                self.errors.append("❌ metadata 必须是字典格式")
            else:
                if "severity" not in meta:
                    self.errors.append("❌ metadata 缺少 'severity' 字段（mandatory/recommended）")
                elif meta["severity"] not in ("mandatory", "recommended"):
                    self.errors.append(f"❌ severity 值无效: '{meta['severity']}'，应为 mandatory 或 recommended")
                if "inject" in meta and meta["inject"] not in ("inline", "one-line", "off"):
                    self.errors.append(f"❌ inject 值无效: '{meta['inject']}'，应为 inline / one-line / off")
                if "version" not in meta:
                    self.warnings.append("⚠️ metadata 建议包含 'version' 字段")

        print("  ✓ Frontmatter 验证通过")

    def _validate_content(self, content: str):
        parts = content.split("---", 2)
        body = parts[2] if len(parts) >= 3 else content
        body_without_code = re.sub(r"```[\s\S]*?```", "", body)

        if not re.search(r"##\s*规则内容", body_without_code):
            self.errors.append("❌ 缺少必需章节: '规则内容'")
        else:
            rule_content_match = re.search(r"##\s*规则内容\s*\n+(.+?)(?:\n##|\Z)", body_without_code, re.DOTALL)
            if rule_content_match:
                first_line = rule_content_match.group(1).strip()
                constraint_words = ["必须", "禁止", "只允许", "不允许", "不得", "严禁"]
                if not any(first_line.startswith(word) for word in constraint_words):
                    self.warnings.append(f"⚠️ 规则内容建议以约束词开头（必须/禁止/只允许/不允许），当前开头: '{first_line[:20]}...'")

        supplement_sections = re.findall(r"###\s*(执行格式|例外情况|边界澄清)", body_without_code)
        if supplement_sections:
            print(f"  ✓ 使用了标准补充说明子模式: {', '.join(supplement_sections)}")

        content_length = len(body)
        if content_length > 2000:
            self.warnings.append(f"⚠️ Rule 内容过长 ({content_length} 字符)，建议精简到 500 字以内")

        if "且必须" in body_without_code or "并且禁止" in body_without_code or "同时必须" in body_without_code:
            self.warnings.append("⚠️ 可能包含多条约束，建议拆分为独立的 Rule（原子性原则）")

        print("  ✓ 内容验证通过")

    def _validate_naming(self):
        name = self.rule_name
        if not name.islower():
            self.errors.append(f"❌ Rule 名称必须全小写: {name}")
        if "_" in name:
            self.errors.append(f"❌ Rule 名称应使用连字符而非下划线: {name}")
        if " " in name:
            self.errors.append(f"❌ Rule 名称不能包含空格: {name}")
        for prefix in ["rule-", "check-", "ensure-", "validate-"]:
            if name.startswith(prefix):
                self.warnings.append(f"⚠️ Rule 名称包含冗余前缀: '{prefix}'")
        if len(name) < 5:
            self.warnings.append(f"⚠️ Rule 名称太短 ({len(name)} 字符)，建议更具描述性")
        if len(name) > 60:
            self.warnings.append(f"⚠️ Rule 名称太长 ({len(name)} 字符)，建议不超过 60 字符")

        print("  ✓ 命名验证通过")

    def _print_results(self):
        print("\n" + "=" * 50)
        if self.warnings:
            print("\n⚠️  警告:")
            for warning in self.warnings:
                print(f"   {warning}")
        if self.errors:
            print("\n❌ 错误:")
            for error in self.errors:
                print(f"   {error}")
            print(f"\n💥 {self.rule_name} 验证失败")
        else:
            print(f"\n✅ {self.rule_name} 验证通过!")
            if self.warnings:
                print("   (存在警告，建议优化)")


def validate_all_rules(rules_dir: str) -> Tuple[int, int]:
    rules_path = Path(rules_dir)
    if not rules_path.exists():
        print(f"❌ Rules 目录不存在: {rules_dir}")
        return 0, 0

    passed = 0
    failed = 0

    print("\n" + "=" * 60)
    print("🚀 开始批量验证 Rules")
    print("=" * 60)

    for rule_file in sorted(rules_path.rglob("*.md")):
        validator = RuleValidator(str(rule_file))
        is_valid, _, _ = validator.validate()
        if is_valid:
            passed += 1
        else:
            failed += 1

    print("\n" + "=" * 60)
    print("📊 验证结果汇总")
    print("=" * 60)
    print(f"  ✅ 通过: {passed}")
    print(f"  ❌ 失败: {failed}")
    print(f"  📦 总计: {passed + failed}")

    if failed == 0:
        print("\n🎉 所有 Rules 验证通过!")
    else:
        print(f"\n⚠️  {failed} 个 Rule 需要修复")

    return passed, failed


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Rule 质量验证工具")
    parser.add_argument("path", nargs="?", default=".", help="Rule 文件路径或目录 (默认: 当前目录)")
    parser.add_argument("--all", "-a", action="store_true", help="验证目录下所有 Rules")
    parser.add_argument("--strict", "-s", action="store_true", help="严格模式 (警告视为错误)")

    args = parser.parse_args()
    path = Path(args.path)

    if args.all or path.is_dir():
        passed, failed = validate_all_rules(args.path)
        sys.exit(0 if failed == 0 else 1)
    else:
        validator = RuleValidator(args.path)
        is_valid, errors, warnings = validator.validate()
        if args.strict and warnings:
            is_valid = False
        sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
