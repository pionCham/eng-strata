#!/usr/bin/env python3
"""
Skill 质量验证脚本
自动检查 Skill 是否符合规范（支持多级分类目录递归扫描；优先 PyYAML，缺失时自动降级标准库解析）
"""

import os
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


class SkillValidator:
    """Skill 验证器"""

    # 可选特殊格式技能白名单（如自定义向导类技能可在此豁免固定四章节标题强校验）
    LEGACY_SECTION_WHITELIST: set = set()

    def __init__(self, skill_path: str):
        self.skill_path = Path(skill_path)
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.skill_name = self.skill_path.name
        self.skill_type = "procedural"

    def validate(self) -> Tuple[bool, List[str], List[str]]:
        """执行所有验证"""
        print(f"\n🔍 验证 Skill: {self.skill_name}")
        print("=" * 50)

        self._validate_structure()

        skill_md_content = self._get_skill_md_content()
        if skill_md_content:
            self._validate_frontmatter(skill_md_content)
            self._detect_skill_type(skill_md_content)
            self._validate_content(skill_md_content)

        self._validate_naming()
        self._print_results()

        return len(self.errors) == 0, self.errors, self.warnings

    def _validate_structure(self):
        """验证目录结构"""
        skill_md = self.skill_path / "SKILL.md"
        if not skill_md.exists():
            skill_md = self.skill_path / "skill.md"
        if not skill_md.exists():
            self.errors.append("❌ SKILL.md / skill.md 文件不存在")
            return

        refs_dir = self.skill_path / "references"
        if refs_dir.exists():
            ref_files = list(refs_dir.glob("*.md"))
            if len(ref_files) > 7:
                self.warnings.append(f"⚠️ references 文件较多 ({len(ref_files)} 个)，建议评估是否可合并")

        scripts_dir = self.skill_path / "scripts"
        if scripts_dir.exists():
            script_files = list(scripts_dir.iterdir())
            if len(script_files) > 5:
                self.warnings.append(f"⚠️ scripts 文件较多 ({len(script_files)} 个)")

        print("  ✓ 结构验证通过")

    def _get_skill_md_content(self) -> Optional[str]:
        skill_md = self.skill_path / "SKILL.md"
        if not skill_md.exists():
            skill_md = self.skill_path / "skill.md"
        try:
            with open(skill_md, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            self.errors.append(f"❌ 无法读取 SKILL.md: {e}")
            return None

    def _detect_skill_type(self, content: str):
        frontmatter_match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
        if frontmatter_match:
            try:
                fm = _parse_yaml_frontmatter(frontmatter_match.group(1))
                metadata = fm.get("metadata", {}) if isinstance(fm, dict) else {}
                if isinstance(metadata, dict):
                    self.skill_type = metadata.get("skill_type", "procedural") or "procedural"
            except Exception:
                pass
        print(f"  ℹ️  检测到 Skill 类型: {self.skill_type}")

    def _validate_frontmatter(self, content: str):
        if not content.startswith("---"):
            self.errors.append("❌ SKILL.md 必须以 '---' 开头")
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
        else:
            name = str(frontmatter["name"])
            if not self._is_valid_name(name):
                self.errors.append(f"❌ Skill 名称 '{name}' 不符合规范")
            elif name != self.skill_name:
                self.errors.append(f"❌ Frontmatter name '{name}' 与技能目录名 '{self.skill_name}' 不一致")

        if "description" not in frontmatter:
            self.errors.append("❌ Frontmatter 缺少 'description' 字段")
        else:
            desc = str(frontmatter["description"])
            if not self._is_valid_description(desc):
                self.errors.append(f"❌ Description 不符合规范 (长度: {len(desc)} 字符)")

        metadata = frontmatter.get("metadata", {})
        if isinstance(metadata, dict) and metadata and "skill_type" not in metadata:
            self.warnings.append("⚠️ 建议在 metadata 中声明 skill_type（procedural/reference）")

        print("  ✓ Frontmatter 验证通过")

    def _validate_content(self, content: str):
        if self.skill_name in self.LEGACY_SECTION_WHITELIST:
            if not re.search(r"^##\s+\S+", content, re.MULTILINE):
                self.errors.append("❌ Skill 正文至少需包含一个二级章节 ('## ...')")
            else:
                print(f"  ℹ️  命中存量兼容白名单 ({self.skill_name})，跳过固定四章节强校验")
        elif self.skill_type == "reference":
            self._validate_reference_content(content)
        else:
            self._validate_procedural_content(content)

        lines = content.count("\n")
        if lines > 550:
            self.warnings.append(f"⚠️ SKILL.md 行数过多 ({lines} 行)，建议拆分到 references/")

        print("  ✓ 内容验证通过")

    def _validate_procedural_content(self, content: str):
        required_sections = [
            (r"##\s*触发条件|##\s*When to Use", "触发条件/When to Use"),
            (r"##\s*核心原则|##\s*Core Principles|##\s*Principles", "核心原则/Core Principles"),
            (r"##\s*输入|##\s*输入输出|##\s*Inputs|##\s*Input/Output", "输入/输入输出"),
            (r"##\s*工作流程|##\s*Workflow|##\s*开发流程|##\s*Development Flow", "工作流程/Workflow"),
        ]

        for pattern, name in required_sections:
            if not re.search(pattern, content, re.IGNORECASE):
                self.errors.append(f"❌ 流程型 Skill 缺少必需章节: {name}")

        self._check_description_antipatterns(content)

    def _validate_reference_content(self, content: str):
        required_sections = [
            (r"##\s*概述|##\s*Overview|##\s*What|##\s*简介", "概述/Overview"),
        ]

        for pattern, name in required_sections:
            if not re.search(pattern, content, re.IGNORECASE):
                self.errors.append(f"❌ 参考型 Skill 缺少必需章节: {name}")

        if not re.search(r"##\s*内容索引|##\s*Content|##\s*命令|##\s*Commands", content, re.IGNORECASE):
            self.warnings.append("⚠️ 参考型 Skill 建议包含'内容索引'章节以便快速定位")

    def _check_description_antipatterns(self, content: str):
        frontmatter_match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
        if not frontmatter_match:
            return
        try:
            fm = _parse_yaml_frontmatter(frontmatter_match.group(1))
            desc = str(fm.get("description", "")) if fm else ""
            if not desc:
                return
            anti_patterns = [
                (r"各种|各类", "description 包含过于宽泛的词汇"),
                (r"完整的|全部的|全面的", "description 范围可能过大"),
            ]
            for pattern, message in anti_patterns:
                if re.search(pattern, desc):
                    self.warnings.append(f"⚠️ {message}")
        except Exception:
            pass

    def _validate_naming(self):
        name = self.skill_name
        if not name.islower():
            self.errors.append(f"❌ Skill 名称必须全小写: {name}")
        if "_" in name:
            self.errors.append(f"❌ Skill 名称应使用连字符而非下划线: {name}")
        if " " in name:
            self.errors.append(f"❌ Skill 名称不能包含空格: {name}")
        if len(name) < 5:
            self.errors.append(f"❌ Skill 名称太短 ({len(name)} 字符)，建议至少 5 个字符")
        if len(name) > 50:
            self.errors.append(f"❌ Skill 名称太长 ({len(name)} 字符)，建议不超过 50 个字符")

        meaningless_words = ["helper", "utils", "tool", "common", "general"]
        for word in meaningless_words:
            if word in name.lower():
                self.warnings.append(f"⚠️ Skill 名称包含无意义词汇: '{word}'")

        print("  ✓ 命名验证通过")

    def _is_valid_name(self, name: str) -> bool:
        if not name or not name.islower() or "_" in name or " " in name:
            return False
        return 5 <= len(name) <= 50

    def _is_valid_description(self, desc: str) -> bool:
        if not desc or len(desc) < 20 or len(desc) > 1024:
            return False
        action_verbs_en = ["creating", "building", "generating", "implementing",
                           "configuring", "optimizing", "refactoring", "testing"]
        action_verbs_cn = ["创建", "生成", "开发", "校验", "优化", "重构", "构建", "配置", "设计", "实现", "管理", "部署", "使用", "解析"]
        first_word = desc.split()[0].lower().rstrip(",")
        if (
            self.skill_name not in self.LEGACY_SECTION_WHITELIST
            and first_word not in action_verbs_en
            and not any(desc.startswith(v) for v in action_verbs_cn)
        ):
            self.warnings.append("⚠️ Description 建议以动词开头 (创建/生成/使用/Creating/Building 等)")
        return True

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
            print(f"\n💥 {self.skill_name} 验证失败")
        else:
            print(f"\n✅ {self.skill_name} 验证通过!")
            if self.warnings:
                print("   (存在警告，建议优化)")


def discover_skill_dirs(skills_path: Path) -> List[Path]:
    """递归发现所有包含 SKILL.md 或 skill.md 的生效技能目录（跳过 '.' 与 '_' 前缀目录，如 _archive）。"""
    found: List[Path] = []
    for root, dirs, files in os.walk(skills_path):
        dirs[:] = sorted(
            d
            for d in dirs
            if not d.startswith((".", "_")) and d not in ("references", "scripts", "assets", "examples", "evals", "agents")
        )
        if "SKILL.md" in files or "skill.md" in files:
            found.append(Path(root))
            dirs[:] = []
    return sorted(found)


def validate_all_skills(skills_dir: str) -> Tuple[int, int]:
    """递归验证目录下所有 Skills"""
    skills_path = Path(skills_dir)

    if not skills_path.exists():
        print(f"❌ Skills 目录不存在: {skills_dir}")
        return 0, 0

    passed = 0
    failed = 0

    print("\n" + "=" * 60)
    print("🚀 开始批量验证 Skills（支持分类目录递归扫描）")
    print("=" * 60)

    for skill_dir in discover_skill_dirs(skills_path):
        validator = SkillValidator(str(skill_dir))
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
        print("\n🎉 所有 Skills 验证通过!")
    else:
        print(f"\n⚠️  {failed} 个 Skill 需要修复")

    return passed, failed


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Skill 质量验证工具")
    parser.add_argument("path", nargs="?", default=".", help="Skill 路径或目录 (默认: 当前目录)")
    parser.add_argument("--all", "-a", action="store_true", help="递归验证目录下所有 Skills")
    parser.add_argument("--strict", "-s", action="store_true", help="严格模式 (警告视为错误)")

    args = parser.parse_args()

    if args.all:
        passed, failed = validate_all_skills(args.path)
        sys.exit(0 if failed == 0 else 1)
    else:
        validator = SkillValidator(args.path)
        is_valid, errors, warnings = validator.validate()
        if args.strict and warnings:
            is_valid = False
        sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
