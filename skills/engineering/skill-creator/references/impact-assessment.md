# 修改技能时的影响评估

## 需要检查的范围

| 检查项 | 命令 |
|--------|------|
| 其他 Skill 与 references 中的引用 | `grep -rn "<skill-name>" skills/` |
| 知识库与项目索引中的引用 | `grep -rn "<skill-name>" README.md INDEX.md CONTRIBUTING.md knowledge/` |

## 常见修改场景

### 修改 name

- [ ] 更新其他 Skill 中的关联引用
- [ ] 更新 `INDEX.md`、`knowledge/INDEX.md` 及项目文档中的路径引用
- [ ] 更新目录名

```bash
# 批量查找引用
grep -rn "old-skill-name" skills/ README.md INDEX.md CONTRIBUTING.md knowledge/
```

### 修改 description

- [ ] 检查引用本 Skill 的描述是否需要同步更新

### 移动文件位置

- [ ] 更新所有 references 引用路径
- [ ] 更新项目文档中的路径

```bash
# 批量更新路径引用
grep -r "references/old-path" skills/ | cut -d: -f1 | sort -u
```

### 修改核心流程

- [ ] 检查依赖本 Skill 的其他 Skill 是否受影响
- [ ] 更新相关文档
- [ ] 记录变更说明

## 自动化检查

```bash
# 使用校验脚本检查影响范围
python3 skills/engineering/skill-creator/scripts/validate_skill.py skills/<category>/<skill-name>
```

## 最佳实践

- ✅ 修改前运行影响检查
- ✅ 保持向后兼容（稳定接口）
- ✅ 更新所有相关文档
- ❌ 不检查影响直接修改
- ❌ 重命名不更新引用
