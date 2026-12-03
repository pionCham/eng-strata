#!/bin/bash
# Skill 质量检查脚本
# 集成多种检查，提供全面的 Skill 质量报告

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 默认配置
SKILLS_DIR="${SKILLS_DIR:-./skills}"
REPORT_DIR="${REPORT_DIR:-./reports}"
VERBOSE=false

# 统计
TOTAL_SKILLS=0
PASSED_SKILLS=0
FAILED_SKILLS=0
WARNINGS=0

# 帮助信息
show_help() {
    cat << EOF
Skill 质量检查工具

用法: $0 [选项] [skill路径]

选项:
    -h, --help          显示帮助信息
    -a, --all           检查所有 Skills
    -v, --verbose       显示详细信息
    -s, --strict        严格模式 (警告视为错误)
    -d, --dir DIR       指定 Skills 目录 (默认: ./skills)
    -r, --report        生成 HTML 报告
    --fix               尝试自动修复问题

示例:
    $0 -a                              # 检查所有 Skills
    $0 ./skills/<category>/<skill>     # 检查指定 Skill
    $0 -a -v                           # 详细检查所有 Skills
    $0 -a -r                           # 检查并生成报告
EOF
}

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[PASS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
    ((WARNINGS++))
}

print_error() {
    echo -e "${RED}[FAIL]${NC} $1"
}

# 检查前置依赖
check_dependencies() {
    local missing=()

    if ! command -v python3 &> /dev/null; then
        missing+=("python3")
    fi

    if [ ${#missing[@]} -ne 0 ]; then
        print_error "缺少依赖: ${missing[*]}"
        exit 1
    fi
}

# 定位主指令文件（优先大写 SKILL.md，兼容存量小写 skill.md）
resolve_skill_md() {
    local skill_path="$1"
    if [ -f "$skill_path/SKILL.md" ]; then
        echo "$skill_path/SKILL.md"
    elif [ -f "$skill_path/skill.md" ]; then
        echo "$skill_path/skill.md"
    else
        echo ""
    fi
}

# 检测 Skill 类型
detect_skill_type() {
    local skill_path="$1"
    local skill_type="procedural"
    local skill_md=$(resolve_skill_md "$skill_path")

    if [ -n "$skill_md" ]; then
        local frontmatter=$(sed -n '/^---$/,/^---$/p' "$skill_md" | head -n -1 | tail -n +2)
        if echo "$frontmatter" | grep -q "skill_type:"; then
            skill_type=$(echo "$frontmatter" | grep "skill_type:" | sed 's/.*skill_type: *//' | tr -d '"' | tr -d "'")
        fi
    fi

    echo "$skill_type"
}

# 检查单个 Skill
check_skill() {
    local skill_path="$1"
    local skill_name=$(basename "$skill_path")
    local skill_md=$(resolve_skill_md "$skill_path")

    ((TOTAL_SKILLS++))

    echo ""
    echo "========================================"
    print_info "检查 Skill: $skill_name"
    echo "========================================"

    local has_error=false

    # 检测 Skill 类型
    local skill_type=$(detect_skill_type "$skill_path")
    print_info "Skill 类型: $skill_type"

    # 1. 检查目录结构
    echo ""
    echo "📁 目录结构检查"
    echo "----------------"

    if [ -z "$skill_md" ]; then
        print_error "SKILL.md / skill.md 不存在"
        has_error=true
    else
        print_success "$(basename "$skill_md") 存在"
    fi

    # 检查 references 目录
    if [ -d "$skill_path/references" ]; then
        local ref_count=$(find "$skill_path/references" -name "*.md" | wc -l)
        if [ $ref_count -gt 7 ]; then
            print_warning "references 文件较多 ($ref_count > 7)，建议评估是否可合并"
        else
            print_success "references 文件数量正常 ($ref_count)"
        fi

        if [ "$VERBOSE" = true ]; then
            echo "   引用文件:"
            find "$skill_path/references" -name "*.md" | while read f; do
                echo "     - $(basename $f)"
            done
        fi
    fi

    # 2. 检查 frontmatter
    echo ""
    echo "📋 Frontmatter 检查"
    echo "-------------------"

    if [ -n "$skill_md" ]; then
        # 提取 frontmatter
        local frontmatter=$(sed -n '/^---$/,/^---$/p' "$skill_md" | head -n -1 | tail -n +2)

        # 检查 name 字段
        if echo "$frontmatter" | grep -q "^name:"; then
            local name=$(echo "$frontmatter" | grep "^name:" | sed 's/name: *//')
            if [[ "$name" =~ ^[a-z0-9-]+$ ]]; then
                print_success "name 格式正确: $name"
            else
                print_error "name 格式错误 (应为小写字母、数字、连字符): $name"
                has_error=true
            fi
        else
            print_error "缺少 name 字段"
            has_error=true
        fi

        # 检查 description 字段
        if echo "$frontmatter" | grep -q "^description:"; then
            local desc=$(echo "$frontmatter" | grep "^description:" | sed 's/description: *//')
            local desc_len=${#desc}

            if [ $desc_len -ge 20 ] && [ $desc_len -le 300 ]; then
                print_success "description 长度正常 ($desc_len 字符)"
            else
                print_warning "description 长度建议 20-300 字符 (当前: $desc_len)"
            fi

            # 检查是否以动词开头
            local first_word=$(echo "$desc" | awk '{print tolower($1)}' | tr -d ',')
            local action_verbs="创建 生成 开发 校验 优化 重构 构建 配置 设计 实现 管理 部署 使用 creating building generating implementing configuring optimizing refactoring testing"
            if [[ "$action_verbs" =~ "$first_word" ]]; then
                print_success "description 以动词开头: $first_word"
            else
                print_warning "description 建议以动词开头 (创建/生成/使用/Creating/Building 等)"
            fi
        else
            print_error "缺少 description 字段"
            has_error=true
        fi

        # 检查 skill_type
        if echo "$frontmatter" | grep -q "skill_type:"; then
            print_success "skill_type 已声明: $skill_type"
        else
            print_warning "建议在 metadata 中声明 skill_type（procedural/reference）"
        fi
    fi

    # 3. 检查内容质量
    echo ""
    echo "📝 内容质量检查（类型: $skill_type）"
    echo "----------------"

    if [ -n "$skill_md" ]; then
        local content=$(cat "$skill_md")

        if [ "$skill_type" = "reference" ]; then
            # 参考型必需章节
            local required_sections=("概述")
            for section in "${required_sections[@]}"; do
                if echo "$content" | grep -qi "## *$section"; then
                    print_success "包含章节: $section"
                else
                    print_error "参考型 Skill 缺少章节: $section"
                    has_error=true
                fi
            done

            # 参考型建议章节
            local suggested_sections=("内容索引" "命令" "Content")
            local has_suggested=false
            for section in "${suggested_sections[@]}"; do
                if echo "$content" | grep -qi "## *$section"; then
                    has_suggested=true
                    break
                fi
            done
            if [ "$has_suggested" = false ]; then
                print_warning "参考型 Skill 建议包含'内容索引'章节"
            fi
        else
            # 流程型必需章节
            local required_sections=("触发条件" "核心原则" "输入" "工作流程")
            for section in "${required_sections[@]}"; do
                if echo "$content" | grep -qi "## *$section"; then
                    print_success "包含章节: $section"
                else
                    # "输入输出" 可替代 "输入"
                    if [ "$section" = "输入" ] && echo "$content" | grep -qi "## *输入输出"; then
                        print_success "包含章节: 输入输出（替代输入）"
                    else
                        print_error "流程型 Skill 缺少章节: $section"
                        has_error=true
                    fi
                fi
            done
        fi

        # 检查内容长度
        local content_len=${#content}
        if [ $content_len -gt 8000 ]; then
            print_warning "skill.md 内容过长 ($content_len 字符)，建议拆分到 references/"
        fi
    fi

    # 4. 使用 Python 验证器进行深度检查
    echo ""
    echo "🔍 深度验证"
    echo "-----------"

    local script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    if [ -f "$script_dir/validate_skill.py" ]; then
        if python3 "$script_dir/validate_skill.py" "$skill_path" 2>/dev/null; then
            print_success "深度验证通过"
        else
            print_error "深度验证失败"
            has_error=true
        fi
    else
        print_warning "validate_skill.py 不存在，跳过深度验证"
    fi

    # 汇总结果
    echo ""
    echo "========================================"
    if [ "$has_error" = false ]; then
        print_success "$skill_name 检查通过!"
        ((PASSED_SKILLS++))
        return 0
    else
        print_error "$skill_name 检查失败!"
        ((FAILED_SKILLS++))
        return 1
    fi
}

# 检查所有 Skills
check_all_skills() {
    print_info "开始检查所有 Skills..."
    print_info "Skills 目录: $SKILLS_DIR"

    if [ ! -d "$SKILLS_DIR" ]; then
        print_error "Skills 目录不存在: $SKILLS_DIR"
        exit 1
    fi

    while IFS= read -r skill_file; do
        check_skill "$(dirname "$skill_file")"
    done < <(find "$SKILLS_DIR" -maxdepth 3 \( -name "SKILL.md" -o -name "skill.md" \) | sort)
}

# 生成报告
generate_report() {
    local report_file="$REPORT_DIR/skill-quality-report-$(date +%Y%m%d-%H%M%S).html"

    mkdir -p "$REPORT_DIR"

    cat > "$report_file" << EOF
<!DOCTYPE html>
<html>
<head>
    <title>Skill 质量检查报告</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h1 { color: #333; }
        .summary { background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0; }
        .success { color: #28a745; }
        .warning { color: #ffc107; }
        .error { color: #dc3545; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background: #f8f9fa; }
    </style>
</head>
<body>
    <h1>Skill 质量检查报告</h1>
    <p>生成时间: $(date)</p>

    <div class="summary">
        <h2>汇总</h2>
        <p>总 Skills: $TOTAL_SKILLS</p>
        <p class="success">通过: $PASSED_SKILLS</p>
        <p class="error">失败: $FAILED_SKILLS</p>
        <p class="warning">警告: $WARNINGS</p>
    </div>
</body>
</html>
EOF

    print_info "报告已生成: $report_file"
}

# 主函数
main() {
    local skill_path=""
    local check_all=false
    local generate_report_flag=false

    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -a|--all)
                check_all=true
                shift
                ;;
            -v|--verbose)
                VERBOSE=true
                shift
                ;;
            -s|--strict)
                STRICT=true
                shift
                ;;
            -d|--dir)
                SKILLS_DIR="$2"
                shift 2
                ;;
            -r|--report)
                generate_report_flag=true
                shift
                ;;
            --fix)
                AUTO_FIX=true
                shift
                ;;
            -*)
                print_error "未知选项: $1"
                show_help
                exit 1
                ;;
            *)
                skill_path="$1"
                shift
                ;;
        esac
    done

    # 检查依赖
    check_dependencies

    # 执行检查
    if [ "$check_all" = true ]; then
        check_all_skills
    elif [ -n "$skill_path" ]; then
        check_skill "$skill_path"
    else
        print_error "请指定 Skill 路径或使用 -a 检查所有"
        show_help
        exit 1
    fi

    # 生成报告
    if [ "$generate_report_flag" = true ]; then
        generate_report
    fi

    # 最终汇总
    echo ""
    echo "========================================"
    echo "📊 最终汇总"
    echo "========================================"
    echo "  总计: $TOTAL_SKILLS"
    echo "  通过: $PASSED_SKILLS"
    echo "  失败: $FAILED_SKILLS"
    echo "  警告: $WARNINGS"
    echo ""

    if [ $FAILED_SKILLS -eq 0 ]; then
        print_success "所有检查通过!"
        exit 0
    else
        print_error "存在 $FAILED_SKILLS 个失败的 Skill"
        exit 1
    fi
}

# 运行主函数
main "$@"
