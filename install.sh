#!/bin/bash
# Smart History 一键安装脚本
# 版本: 1.0
# 作者: Smart History 项目

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 显示标题
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}      Smart History 安装程序${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查是否在项目目录中
if [ ! -f "pyproject.toml" ]; then
    print_error "未在项目目录中！"
    echo "请进入 Smart History 项目目录后运行此脚本。"
    echo "如果还没有项目文件，请先下载或克隆项目。"
    exit 1
fi

# 检查 Python
print_info "检查 Python 环境..."
if ! command -v python3 &> /dev/null; then
    print_error "未找到 Python 3"
    echo "Smart History 需要 Python 3.8 或更高版本。"
    echo "请先安装 Python："
    echo "  macOS: brew install python"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "  CentOS/RHEL: sudo yum install python3 python3-pip"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "找到 Python $PYTHON_VERSION"

# 检查 virtualenv 或 venv
print_info "检查虚拟环境支持..."
if python3 -m venv --help &> /dev/null; then
    print_success "python3-venv 可用"
else
    print_error "python3-venv 不可用"
    echo "需要安装 python3-venv："
    echo "  Ubuntu/Debian: sudo apt install python3-venv"
    echo "  CentOS/RHEL: sudo yum install python3-virtualenv"
    exit 1
fi

# 创建虚拟环境
print_info "创建虚拟环境..."
if [ -d "venv" ]; then
    print_warning "虚拟环境已存在，将重新创建"
    rm -rf venv
fi

python3 -m venv venv
if [ $? -ne 0 ]; then
    print_error "创建虚拟环境失败"
    exit 1
fi
print_success "虚拟环境创建成功"

# 激活虚拟环境
print_info "激活虚拟环境并安装依赖..."
source venv/bin/activate

# 升级 pip
print_info "升级 pip..."
pip install --upgrade pip

# 安装项目
print_info "安装 Smart History..."
pip install -e .

if [ $? -ne 0 ]; then
    print_error "安装失败"
    echo "请检查网络连接或查看上面的错误信息"
    exit 1
fi
print_success "Smart History 安装成功"

# 设置全局命令
print_info "设置全局命令..."
if [ -f "hist-wrapper.sh" ]; then
    # 尝试使用 sudo，如果失败则尝试不使用 sudo
    if command -v sudo &> /dev/null; then
        sudo cp hist-wrapper.sh /usr/local/bin/hist 2>/dev/null && \
        sudo chmod +x /usr/local/bin/hist 2>/dev/null
        if [ $? -eq 0 ]; then
            print_success "全局命令设置成功（需要管理员权限）"
        else
            # 尝试用户目录
            mkdir -p ~/.local/bin 2>/dev/null
            cp hist-wrapper.sh ~/.local/bin/hist 2>/dev/null && \
            chmod +x ~/.local/bin/hist 2>/dev/null
            if [ $? -eq 0 ]; then
                print_success "全局命令设置到 ~/.local/bin/hist"
                echo "请将 ~/.local/bin 添加到 PATH 环境变量："
                echo "  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc  # 或 ~/.zshrc"
                echo "  source ~/.bashrc"
            else
                print_warning "无法设置全局命令，但仍可使用虚拟环境中的命令"
            fi
        fi
    else
        print_warning "未找到 sudo，跳过全局命令设置"
    fi
else
    print_warning "未找到 hist-wrapper.sh，跳过全局命令设置"
fi

# 运行测试（可选）
read -p "是否运行测试以确保安装正确？(y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "运行测试..."
    if [ -f "venv/bin/pytest" ]; then
        venv/bin/pytest tests/ -v
    else
        pip install pytest
        pytest tests/ -v
    fi
fi

# 显示完成信息
echo -e "\n${BLUE}========================================${NC}"
echo -e "${GREEN}      🎉 安装完成！${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}📚 使用方法：${NC}"
echo ""
echo "1. 如果设置了全局命令，可以在任何地方使用："
echo "   hist --help          # 查看帮助"
echo "   hist git             # 搜索包含 git 的命令"
echo "   hist -f              # 查看收藏的命令"
echo "   hist                 # 进入交互模式"
echo ""
echo "2. 如果未设置全局命令，需要在项目目录中运行："
echo "   source venv/bin/activate          # 激活虚拟环境"
echo "   python -m smart_history.cli --help # 查看帮助"
echo ""
echo -e "${YELLOW}🚀 快速开始：${NC}"
echo ""
echo "搜索历史命令："
echo "  hist docker           # 搜索 docker 相关命令"
echo "  hist \"git commit\"     # 搜索包含 'git commit' 的命令"
echo "  hist \"^ssh\" --regex   # 使用正则搜索以 ssh 开头的命令"
echo ""
echo "交互模式："
echo "  hist                  # 进入交互模式"
echo "  ↑↓ 键：选择命令"
echo "  Enter：复制到剪贴板"
echo "  f 键：收藏/取消收藏"
echo "  q 键：退出"
echo ""
echo -e "${YELLOW}📖 更多文档：${NC}"
echo ""
echo "查看详细使用指南："
echo "  cat USAGE.md | less"
echo ""
echo "查看安装问题排查："
echo "  cat INSTALL.md | less"
echo ""
echo -e "${YELLOW}🚀 新增功能：快速执行收藏命令${NC}"
echo ""
echo "输入 hist -e 关键词 快速搜索和输出收藏命令（推荐，无shell扩展问题，默认只输出不执行）："
echo "  hist -e nano      # 搜索并输出包含 'nano' 的收藏命令"
echo "  hist -e git       # 搜索并输出包含 'git' 的收藏命令"
echo "  hist -e \"\"        # 显示所有收藏命令供选择（空关键词）"
echo ""
echo "或使用 !前缀（注意shell扩展）："
echo "  hist '!nano'      # 使用引号避免shell扩展"
echo "  hist '!git'       # 同上"
echo "  hist '!'          # 显示所有收藏命令"
echo ""
echo "使用说明："
echo "  1. 设置短别名：alias h='hist'"
echo "  2. 重新加载配置：source ~/.bashrc 或 source ~/.zshrc"
echo "  3. 使用 hist -e 关键词 开始搜索（推荐方法）"
echo "提示：! 是shell历史扩展字符，使用 !前缀时请加引号"
echo ""
echo -e "${YELLOW}💡 小技巧：${NC}"
echo ""
echo "设置短别名加快输入："
echo "  echo \"alias h='hist'\" >> ~/.zshrc  # 或 ~/.bashrc"
echo "  source ~/.zshrc"
echo "然后就可以使用 h 代替 hist："
echo "  h git    # 等同于 hist git"
echo "  h -f     # 等同于 hist -f"
echo "  hist -e nano  # 搜索并输出包含 'nano' 的收藏命令（推荐方法）"
echo "  hist '!nano'  # 同上，使用!前缀（需要引号）"
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}      祝您使用愉快！ 😊${NC}"
echo -e "${BLUE}========================================${NC}"

# 显示虚拟环境激活提示
echo ""
print_warning "注意：当前终端已激活虚拟环境"
echo "要退出虚拟环境，运行：deactivate"
echo "要重新激活，运行：source venv/bin/activate"