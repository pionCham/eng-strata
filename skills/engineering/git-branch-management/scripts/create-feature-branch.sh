#!/bin/bash
# 在指定业务子模块中基于远端主干批量创建同名特性分支（不修改父仓 submodule 指针）
# 用法: ./create-feature-branch.sh <branch-name> <子项目路径列表，逗号分隔> [基准引用，默认自动探测 origin/main 或 origin/master]
# 示例: ./create-feature-branch.sh feat/order-cancel backend/order-service,frontend

set -euo pipefail

BRANCH_NAME="${1:-}"
SUBMODULES="${2:-}"
BASE_REF="${3:-}"

if [ -z "$BRANCH_NAME" ] || [ -z "$SUBMODULES" ]; then
  echo "用法: ./create-feature-branch.sh <特性分支名> <子项目路径列表，逗号分隔> [基准引用]"
  echo "示例: ./create-feature-branch.sh feat/order-cancel backend/order-service,frontend"
  exit 1
fi

if [[ "$BRANCH_NAME" == "master" || "$BRANCH_NAME" == "main" || "$BRANCH_NAME" == "develop" ]]; then
  echo "❌ 禁止使用受保护主干分支名: $BRANCH_NAME"
  exit 1
fi

IFS=',' read -ra SUBS <<< "$SUBMODULES"
for sub_path in "${SUBS[@]}"; do
  sub_path="$(echo "$sub_path" | xargs)"
  [ -z "$sub_path" ] && continue
  echo "=== 处理业务子模块: $sub_path -> $BRANCH_NAME ==="
  git -C "$sub_path" fetch origin
  target_base="$BASE_REF"
  if [ -z "$target_base" ]; then
    if git -C "$sub_path" rev-parse --verify --quiet origin/main >/dev/null; then
      target_base="origin/main"
    else
      target_base="origin/master"
    fi
  fi
  git -C "$sub_path" checkout -b "$BRANCH_NAME" "$target_base"
  git -C "$sub_path" push -u origin "$BRANCH_NAME"
done

echo "✅ 子模块特性分支创建并推送完成（未改动父仓 submodule 指针）。"
