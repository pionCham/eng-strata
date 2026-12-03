# Skill 验证工具使用指南

## 工具清单

| 工具 | 用途 | 语言 |
|------|------|------|
| `validate_skill.py` | 深度验证单个 Skill | Python |
| `validate_rule.py` | 深度验证单个 Rule | Python |
| `check_skill_quality.sh` | 批量检查和质量报告 | Bash |

## 快速开始

### 1. 验证单个 Skill / Rule

```bash
# 验证指定 Skill
python3 skills/skill-creator/scripts/validate_skill.py ./skills/my-skill

# 验证指定 Rule
python3 skills/skill-creator/scripts/validate_rule.py ./rules/my-rule.md

# 严格模式（警告视为错误）
python3 skills/skill-creator/scripts/validate_skill.py ./skills/my-skill --strict
```

### 2. 批量检查所有 Skills

```bash
# 检查所有 Skills
./skills/skill-creator/scripts/check_skill_quality.sh -a

# 详细输出
./skills/skill-creator/scripts/check_skill_quality.sh -a -v

# 生成 HTML 报告
./skills/skill-creator/scripts/check_skill_quality.sh -a -r
```

### 3. 集成到 CI/CD

```yaml
# .github/workflows/skill-check.yml
name: Skill Quality Check

on:
  push:
    paths:
      - 'skills/**'

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Check Skills
        run: |
          ./skills/skill-creator/scripts/check_skill_quality.sh -a --strict
```

## 验证规则说明

### 结构检查
- ✅ skill.md 文件存在
- ✅ references/ 文件不超过 5 个
- ✅ scripts/ 文件合理

### Frontmatter 检查
- ✅ 包含 name 字段
- ✅ 包含 description 字段
- ✅ name 符合命名规范（小写、连字符分隔）
- ✅ description 长度 50-300 字符（Rule 为 10-200 字符）

### 内容检查
- ✅ 包含触发条件章节
- ✅ 包含输入章节
- ✅ 包含工作流程章节
- ✅ 代码示例不少于 2 个
- ✅ 无反模式词汇

## 输出说明

```
✅ 验证通过
⚠️  警告（建议优化，但不阻止使用）
❌ 错误（必须修复）
```

## 常见问题

**Q: 验证失败怎么办？**
A: 根据错误提示修改 skill.md，重点关注红色 ❌ 错误。

**Q: 警告需要处理吗？**
A: 建议处理，但不是强制的。使用 `--strict` 模式可将警告视为错误。

**Q: 如何添加自定义规则？**
A: 编辑 `validate_skill.py` 中的 `_validate_*` 方法。

**Q: 如何临时跳过校验？**
A: 使用 `git commit --no-verify`（不推荐，仅用于紧急情况）

**Q: Hook 安装后如何卸载？**
A: 删除 `.git/hooks/pre-commit` 文件即可

**Q: references 文件超过 5 个怎么办？**
A: 对于复杂的 Skill（如 java-mybatis-crud-generator），references 文件超过 5 个是可以接受的。校验脚本的警告仅作为建议，如果文档拆分合理，可以忽略此警告。
