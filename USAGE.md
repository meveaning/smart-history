# Smart History 使用指南

Smart History 是一个增强的命令行历史管理工具，可以帮助您更快地查找、重用和收藏常用命令。

## 📦 快速安装

### 方法一：开发模式安装（推荐开发者）
```bash
# 1. 克隆或下载项目
git clone <repository-url>
cd smart-history

# 2. 创建并激活虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -e .
```

### 方法二：全局安装（日常使用）
```bash
# 创建全局快捷方式（一次性设置）
sudo tee /usr/local/bin/hist > /dev/null << 'EOF'
#!/bin/bash
cd "/Users/wqz/Documents/work/tools/smart-history" 2>/dev/null || cd "$(dirname "$0")/.."
source venv/bin/activate 2>/dev/null || {
    echo "请先安装 Smart History："
    echo "1. git clone <repository-url>"
    echo "2. cd smart-history"
    echo "3. python3 -m venv venv"
    echo "4. pip install -e ."
    exit 1
}
python -m smart_history.cli "$@"
EOF

sudo chmod +x /usr/local/bin/hist
```

安装后，在任何终端都可以直接使用 `hist` 命令。

## 🚀 基本使用

### 查看帮助
```bash
hist --help
```

### 查看版本
```bash
hist --version
```

## 🔍 搜索功能

### 1. 关键词搜索
```bash
# 搜索包含 "git" 的命令
hist git

# 搜索多个关键词
hist "docker run"

# 限制显示结果数量
hist git --limit 5
```

### 2. 正则表达式搜索
```bash
# 使用正则表达式匹配
hist "docker\s+run" --regex

# 搜索以 "git" 开头的命令
hist "^git" --regex
```

### 3. 收藏搜索（使用 -f 选项）
```bash
# 查看所有收藏
hist -f

# 在收藏中搜索
hist git -f

# 收藏中使用正则搜索
hist "docker.*" -f --regex
```

## 💝 收藏功能

### 添加/移除收藏
```bash
# 进入交互模式
hist

# 在交互模式中：
# 1. 使用 ↑↓ 键选择命令
# 2. 按 f 键切换收藏状态
#   ★ 表示已收藏
#   空 表示未收藏
```

### 管理收藏
```bash
# 查看收藏列表
hist -f

# 搜索收藏内容
hist "常用命令" -f

# 注意：收藏存储在 ~/.smart_history/favorites.json
```

## 🖥️ 交互模式

交互模式是 Smart History 的核心功能，提供直观的命令浏览和操作界面。

### 进入交互模式
```bash
# 方法1：直接进入
hist

# 方法2：显式指定
hist --interactive
```

### 交互模式操作

```
📜 Smart History | Filter: 'git' | 25/1000 commands
──────────────────────────────────────────────────
  1. git status
▶ 2. git commit -m "update"
  3. git push origin main
★ 4. git log --oneline
  5. git checkout -b feature
──────────────────────────────────────────────────
↑↓:Navigate • Enter:Copy • f:Toggle favorite • q:Quit
```

| 按键 | 功能 | 说明 |
|------|------|------|
| **↑** | 向上移动 | 选择上一个命令 |
| **↓** | 向下移动 | 选择下一个命令 |
| **Enter** | 复制命令 | 复制选中命令到剪贴板 |
| **f** | 收藏/取消收藏 | 切换当前命令的收藏状态 |
| **q** | 退出 | 退出交互模式 |
| **字符输入** | 实时过滤 | 输入字符立即过滤命令列表 |
| **Backspace** | 删除字符 | 删除过滤条件中的字符 |
| **Esc** | 清空过滤 | 清除所有过滤条件 |

### 实时过滤功能
在交互模式中，**直接输入字符**即可实时过滤命令列表：
- 输入 `git`：立即显示包含 "git" 的命令
- 输入 `docker run`：显示包含这两个词的命令
- 按 `Backspace`：删除最后一个字符
- 按 `Esc`：清空所有过滤条件

## 🎨 高级功能

### 结果去重
Smart History 自动**去重**所有查询结果：
- 相同的命令只显示一次
- 保留时间戳最新的记录
- 适用于所有搜索和交互模式

### 多 Shell 支持
- **bash**: 自动读取 `~/.bash_history`
- **zsh**: 自动读取 `~/.zsh_history`（支持时间戳解析）
- 自动检测当前使用的 shell

### 剪贴板集成
- 自动复制选中命令到系统剪贴板
- 支持 macOS、Linux、Windows 系统
- 复制后显示确认消息

## ⚡ !前缀触发功能

### 快速开始
1. 确保已设置短别名: `alias h='hist'` (安装脚本会提示)
2. 重新加载shell配置: `source ~/.bashrc` 或 `source ~/.zshrc`
3. 使用: `hist !nano`（如果已设置别名 `alias h='hist'`，也可用 `h !nano`）

**重要提示**: `!` 是shell的历史扩展字符，可能会被shell提前解析。如果遇到问题，请使用以下方法：
- 使用引号: `hist '!nano'`（推荐）
- 使用转义: `hist \!nano`（推荐）
- 或使用 `hist` 命令直接搜索: `hist -f nano` 查看收藏命令

### 使用方法

#### 方法1: !前缀（可能受shell扩展影响）
- `hist !<关键词>`: 搜索包含关键词的收藏命令（注意!和关键词之间无空格）
- `hist !`: 显示所有收藏命令
- **重要**: 如果shell扩展导致问题，使用引号：`hist '!<关键词>'`（推荐）或转义：`hist \!<关键词>`

#### 方法2: -e/--execute选项（推荐，无shell扩展问题）
- `hist -e <关键词>`: 搜索并输出包含关键词的收藏命令（默认只输出不直接执行）
- `hist --execute <关键词>`: 同上
- 示例: `hist -e nano`, `hist -e git commit`

#### 交互操作
- 在交互界面中使用↑↓键选择命令，按Enter输出命令（默认配置下不直接执行）

### 示例
```bash
# 方法1: 使用-e/--execute选项（推荐，无shell扩展问题）
hist -e nano
hist --execute git
hist -e "git commit"

# 方法2: 使用!前缀（注意shell扩展）
# 推荐使用引号避免shell扩展问题
hist '!nano'
hist '!git'
hist '!git commit'

# 显示所有收藏命令供选择
hist '!'  # 或 hist -e "" (空关键词)

# 如果遇到shell扩展问题，可以使用转义
hist \!nano

# 或者直接查看收藏命令（不执行）
hist -f nano
```

### 配置选项
```bash
# 查看配置
hist config get prefix_execute_directly

# 修改配置
hist config set prefix_execute_directly false  # 只显示不执行

# 禁用!前缀触发功能
hist config set prefix_trigger_enabled false
```

### 工作原理
1. 当检测到参数以`!`开头时，自动进入收藏命令搜索模式
2. 显示交互式选择器，实时过滤收藏命令
3. 选择命令后，根据配置决定直接执行还是仅输出命令
4. 保持与现有`hist`命令的完全兼容性

## 📁 数据存储

### 配置文件位置
```
~/.smart_history/
├── config.json     # 用户配置
├── favorites.json  # 收藏命令
└── smart_history.db # 历史数据库（未来版本）
```

### 配置文件示例
```json
{
  "default_shell": "auto",
  "page_size": 20,
  "show_timestamps": true,
  "alias": "h",
  "copy_on_select": true
}
```

## 🔧 配置别名

### 设置更短的别名
```bash
# 添加到 ~/.zshrc 或 ~/.bashrc
echo "alias h='hist'" >> ~/.zshrc
source ~/.zshrc

# 使用更短的命令
h git          # 等同于 hist git
h -f           # 等同于 hist -f
h              # 进入交互模式
```

## 🐛 故障排除

### 常见问题

#### 1. 命令找不到
```bash
# 确保虚拟环境已激活
source venv/bin/activate

# 重新安装
pip install -e .
```

#### 2. 历史记录不显示
- 检查 `~/.bash_history` 或 `~/.zsh_history` 文件是否存在
- 确保 shell 有历史记录功能启用

#### 3. 剪贴板不可用
- macOS: 确保系统剪贴板服务正常
- Linux: 安装 xclip 或 xsel
- Windows: 确保 pyperclip 支持

#### 4. 方向键在交互模式中不起作用
```bash
# 设置正确的终端类型
export TERM=xterm-256color
```

## 📋 使用示例

### 场景1：快速找到并重用复杂命令
```bash
# 1. 搜索之前使用过的复杂命令
hist "docker.*build.*tag"

# 2. 进入交互模式选择
hist
# 输入 "docker build" 过滤
# 使用 ↑↓ 选择命令
# 按 Enter 复制到剪贴板
# 在终端中粘贴使用
```

### 场景2：收藏常用工作流
```bash
# 1. 进入交互模式
hist

# 2. 找到常用部署命令
#   输入 "deploy" 过滤
#   按 f 收藏重要命令

# 3. 以后快速访问
hist -f
# 或
hist deploy -f
```

### 场景3：清理重复的历史记录
```bash
# Smart History 自动去重，但您也可以：
# 1. 查看重复的命令
hist | sort | uniq -d

# 2. 使用交互模式浏览去重后的历史
hist
```

## 🔄 更新与维护

### 更新项目
```bash
cd /path/to/smart-history
git pull origin main
source venv/bin/activate
pip install -e .
```

### 清除缓存和数据
```bash
# 清除收藏
rm -rf ~/.smart_history/favorites.json

# 清除配置
rm -rf ~/.smart_history/config.json

# 全部清除
rm -rf ~/.smart_history/
```

## 🤝 贡献与反馈

### 报告问题
1. 检查是否已存在类似问题
2. 提供详细的重现步骤
3. 包括操作系统和 Python 版本信息

### 功能建议
欢迎提出新功能建议或改进意见！

---

## 📞 获取帮助

- 查看帮助：`hist --help`
- 查看版本：`hist --version`
- 进入交互模式：`hist` 或 `hist --interactive`

**提示**：使用 `alias h='hist'` 可以更快速地调用工具！