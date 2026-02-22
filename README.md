# Smart History

增强型命令行历史管理工具，帮助您更快地查找、重用和收藏常用命令。

## ✨ 核心特性

✅ **智能历史读取** - 自动读取 bash/zsh 历史文件，解析 zsh 时间戳
✅ **快速搜索过滤** - 关键词搜索、正则表达式、实时过滤
✅ **交互式终端界面** - 键盘导航、实时过滤、剪贴板复制
✅ **命令收藏功能** - 收藏常用命令，快速访问（使用 `-f` 选项）
✅ **智能去重** - 自动去除重复命令，保留最新记录
✅ **便捷调用** - 支持短别名，全局可用
✅ **快速执行收藏命令** - 使用 `hist -e 关键词` 或 `hist '!关键词'` 搜索并输出收藏命令（默认只输出不直接执行）

## 📚 文档导航

- **[INSTALL.md](INSTALL.md)** - 详细安装指南（多种安装方法）
- **[USAGE.md](USAGE.md)** - 完整使用手册（功能详解与示例）
- 本文档 - 项目概览与快速开始

## 🚀 快速开始

### 1. 安装
**方法A：使用安装脚本（推荐）**
```bash
# 克隆项目
git clone <repository-url>
cd smart-history

# 运行安装脚本
chmod +x install.sh  # 如果需要
./install.sh
```

**方法B：手动安装**
```bash
# 克隆项目
git clone <repository-url>
cd smart-history

# 创建虚拟环境并安装
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

### 2. 设置全局命令（可选）
安装脚本会自动尝试设置全局命令。如果需要手动设置：
```bash
# 使 hist 命令全局可用
sudo cp hist-wrapper.sh /usr/local/bin/hist
sudo chmod +x /usr/local/bin/hist
```

### 3. 基本使用
```bash
hist --help          # 查看帮助
hist git             # 搜索命令
hist -f              # 查看收藏
hist                 # 进入交互模式
```

## 📤 分享与分发

想要将 Smart History 分享给朋友或同事？这里提供了几种简单的方法：

### 🚀 方法一：使用一键安装脚本（推荐）
项目已包含完整的安装脚本 `install.sh`，只需简单几步：

**分享步骤：**
1. 将整个项目文件夹打包：
   ```bash
   cd /path/to/smart-history
   tar -czf smart-history.tar.gz --exclude=venv --exclude=__pycache__ --exclude="*.pyc" .
   ```

2. 发送 `smart-history.tar.gz` 给朋友

**朋友安装步骤：**
```bash
# 1. 解压
tar -xzf smart-history.tar.gz
cd smart-history

# 2. 运行安装脚本
chmod +x install.sh  # 如果需要
./install.sh

# 3. 按照屏幕提示完成安装
```

### 📦 方法二：Git 仓库分享
如果您使用 Git，这是最方便的方法：

1. **创建远程仓库**（GitHub、GitLab 或 Gitee）
2. **推送代码**：
   ```bash
   git remote add origin <your-repo-url>
   git push -u origin main
   ```
3. **分享仓库链接**

**朋友安装命令：**
```bash
git clone <your-repo-url>
cd smart-history
./install.sh  # 使用安装脚本
# 或手动安装：
# python3 -m venv venv
# source venv/bin/activate
# pip install -e .
```

### 🎯 方法三：直接分享项目文件
最简单的分享方式：

1. **复制整个项目文件夹**（排除 `venv` 和缓存文件）
2. **分享给朋友**
3. **提供以下安装命令**：
   ```bash
   cd smart-history
   python3 -m venv venv
   source venv/bin/activate
   pip install -e .

   # 可选：设置全局命令
   sudo cp hist-wrapper.sh /usr/local/bin/hist
   sudo chmod +x /usr/local/bin/hist
   ```

### ⚙️ 方法四：打包为可分发的包（高级用户）
适合想要发布到 PyPI 的用户：

```bash
# 1. 更新 pyproject.toml 中的项目信息
# 2. 安装构建工具
pip install build twine

# 3. 构建包
python -m build

# 4. 在 dist/ 目录生成：
#    - smart-history-0.1.0.tar.gz
#    - smart_history-0.1.0-py3-none-any.whl

# 5. 分享 .whl 文件，安装命令：
pip install smart_history-0.1.0-py3-none-any.whl
```

### 📝 给接收方的快速指南
复制以下说明发送给朋友：

```
🌟 Smart History - 命令行历史增强工具 🌟

📥 安装步骤：
1. 获取项目文件（压缩包或 git clone）
2. 打开终端，进入项目目录
3. 运行安装脚本：./install.sh
   （或按屏幕指示操作）

🚀 快速测试：
  hist --help     # 查看帮助
  hist git        # 搜索git命令
  hist -f         # 查看收藏
  hist            # 进入交互模式

📚 更多帮助：
  查看 USAGE.md 文件了解完整功能
  查看 INSTALL.md 文件解决安装问题

💡 小技巧：
  设置别名加快输入：alias h='hist'
```

### 🛠️ 安装脚本特性
项目自带的 `install.sh` 脚本包含：
✅ 自动检查 Python 环境
✅ 创建虚拟环境
✅ 安装所有依赖
✅ 尝试设置全局命令
✅ 可选运行测试验证安装
✅ 彩色输出和友好提示
✅ 错误处理和故障排查

**只需运行 `./install.sh`，剩下的交给脚本！**

## 🎯 特色功能演示

```bash
# 去重搜索 - 相同命令只显示一次
hist git

# 收藏管理 - 使用 -f 选项
hist -f              # 查看收藏
hist git -f          # 在收藏中搜索

# 交互模式 - 直观的界面
hist --interactive
# ↑↓ 导航 • Enter 复制 • f 收藏 • q 退出
```

## 🛠️ 开发

```bash
# 开发环境
pip install -e ".[dev]"

# 运行测试
pytest

# 代码质量
black smart_history tests  # 格式化
flake8 smart_history       # 代码检查
```

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

**提示**：安装后建议设置短别名 `alias h='hist'` 以加快输入速度。