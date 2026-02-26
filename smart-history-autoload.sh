#!/bin/bash
# Smart History 自动加载配置
# 运行此脚本以添加到 ~/.zshrc 实现开机自动加载

SCRIPT_PATH="$(cd "$(dirname "$0")" && pwd)/smart-history-autoload.sh"

# 检查是否是添加操作
if [ "$1" = "install" ]; then
    # 检查是否已添加
    if grep -q "smart-history-autoload.sh" ~/.zshrc 2>/dev/null; then
        echo "已添加到 ~/.zshrc，无需重复添加"
        exit 0
    fi
    
    # 添加到 ~/.zshrc
    echo "" >> ~/.zshrc
    echo "# Smart History 自动加载" >> ~/.zshrc
    echo "if [ -f \"$SCRIPT_PATH\" ]; then" >> ~/.zshrc
    echo "    source \"$SCRIPT_PATH\"" >> ~/.zshrc
    echo "fi" >> ~/.zshrc
    
    echo "已添加到 ~/.zshrc"
    echo "请运行: source ~/.zshrc 或重新打开终端"
    exit 0
fi

# 检查是否是卸载操作
if [ "$1" = "uninstall" ]; then
    # 从 ~/.zshrc 中移除
    sed -i '' '/# Smart History 自动加载/,/fi/d' ~/.zshrc 2>/dev/null || \
    sed -i '/# Smart History 自动加载/,/fi/d' ~/.zshrc 2>/dev/null
    echo "已从 ~/.zshrc 中移除"
    exit 0
fi

# Smart History 项目路径
SMART_HISTORY_DIR="/Users/wqz/Documents/work/tools/smart-history"

# 检查项目目录是否存在
if [ -d "$SMART_HISTORY_DIR" ]; then
    # 检查虚拟环境是否存在
    if [ -f "$SMART_HISTORY_DIR/venv/bin/activate" ]; then
        # 激活虚拟环境（如果尚未激活）
        if [ -z "$VIRTUAL_ENV" ]; then
            source "$SMART_HISTORY_DIR/venv/bin/activate"
        fi
        # 创建 alias 使 hist 命令全局可用
        alias hist='python -m smart_history.cli'
    else
        echo "[Smart History] 警告: 虚拟环境不存在，请运行安装脚本"
    fi
else
    echo "[Smart History] 警告: 项目目录不存在: $SMART_HISTORY_DIR"
fi
