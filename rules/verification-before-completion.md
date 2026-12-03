---
name: verification-before-completion
description: 宣称代码完成、测试通过或问题修复前，必须提供本次实际执行编译与定向测试的真实输出证据，禁止跳过测试或凭推测宣称通过
metadata:
  version: "1.2.0"
  severity: "mandatory"
  tags: ["代码质量", "测试验证", "防幻觉", "后端", "前端"]
---

# 完成前必须真实验证

## 规则内容

必须在宣称实现完成、测试通过或缺陷已修复前，执行对应编译或定向验证命令并核对真实输出结果，不得仅凭代码阅读或未实际执行的构建成功宣称通过。

## 补充说明

### 执行格式

- 汇报验证结果时，写明**实际执行的命令、目标范围、通过/失败条数**，或明确指出具体的阻塞原因。
- **Java / Maven 项目防跳过测试约定**：许多企业聚合父 POM 默认配置了跳过单测，执行后端单元测试时必须核对输出中存在真实用例统计且**严禁出现 `Tests are skipped.`**，不得将仅完成编译的 `BUILD SUCCESS` 报告为测试通过：
  - 若模块未在 `<configuration>` 中硬编码跳过，显式覆盖参数：`mvn -f <模块pom.xml> -DskipTests=false -Dsurefire.skipTests=false -Dtest=<测试类> test`；
  - 若聚合 POM 的 `maven-surefire-plugin` 硬编码了 `<skipTests>true</skipTests>`（命令行 `-D` 无法覆盖），出现 `Tests are skipped.` 时须先执行 `mvn -pl <模块> -am test-compile`，再通过 IDE JUnit 或 JUnit Platform Launcher 直接运行 `target/test-classes` 下的目标测试类。
- **其他技术栈（Node / Go / Python 等）**：同样须执行实际测试命令（如 `npm test` / `go test` / `pytest`）并核对真实用例通过数。

### 例外情况

- 用户明确指示“由我自行编译/验证，暂不执行构建或测试命令”时，停止执行命令，并在交付结论中显式注明“本次仅完成静态检查，尚未编译和运行测试”。
- 受限于环境依赖、内网仓库或外部测试环境不可达导致无法运行时，准确说明阻塞原因，不得假定通过。

### 边界澄清

- 仅修改纯文档、注释或 Markdown 知识库时，不要求执行代码编译，只需运行对应的校验脚本（如 `validate_knowledge.py` / `validate_skill.py` / `validate_rule.py`）或 `git diff --check`。
