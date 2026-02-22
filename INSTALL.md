# Smart History 安装指南

## 方法一：快速安装（推荐）

### 步骤1：克隆项目并安装
```bash
# 克隆项目
git clone <repository-url>
cd smart-history

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -e .
```

### 步骤2：设置全局快捷方式
```bash
# 方法A：使用提供的包装脚本
sudo cp hist-wrapper.sh /usr/local/bin/hist
sudo chmod +x /usr/local/bin/hist

# 方法B：创建自定义包装脚本
sudo tee /usr/local/bin/hist > /dev/null << 'EOF'
#!/bin/bash
cd "/Users/wqz/Documents/work/tools/smart-history" 2>/dev/null || {
    echo "错误：请先进入 smart-history 目录"
    exit 1
}
source venv/bin/activate
python -m smart_history.cli "$@"
EOF
sudo chmod +x /usr/local/bin/hist
```

### 步骤3：验证安装
```bash
# 测试命令
hist --version
hist --help
```

## 方法二：开发模式安装

如果您需要修改代码或贡献开发：

```bash
# 克隆项目
git clone <repository-url>
cd smart-history

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 创建本地别名（无需sudo）
echo "alias hist='cd /path/to/smart-history && source venv/bin/activate && python -m smart_history.cli'" >> ~/.zshrc
source ~/.zshrc
```

## 方法三：使用 pipx（跨平台）

```bash
# 安装 pipx
brew install pipx  # macOS
# 或 python3 -m pip install pipx  # Linux
# 或 choco install pipx  # Windows

# 使用 pipx 安装
cd smart-history
pipx install .

# 现在可以在任何地方使用
hist --help
```

## 验证安装成功

安装完成后，运行以下命令验证：

```bash
# 1. 检查版本
hist --version
# 应输出：hist, version 0.1.0

# 2. 查看帮助
hist --help
# 应显示所有可用选项

# 3. 测试搜索
hist git --limit 3
# 应显示包含 "git" 的命令

# 4. 测试交互模式（按 Ctrl+C 退出）
hist --interactive
```

## 故障排除

### 问题1：命令找不到
```bash
# 检查是否在 PATH 中
which hist

# 如果不在 PATH 中，手动添加到 PATH
echo 'export PATH="/usr/local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### 问题2：权限被拒绝
```bash
# 使用 sudo 安装全局快捷方式
sudo cp hist-wrapper.sh /usr/local/bin/hist
sudo chmod +x /usr/local/bin/hist
```

### 问题3：虚拟环境问题
```bash
# 重新创建虚拟环境
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

### 问题4：Python 版本问题
```bash
# 检查 Python 版本
python3 --version

# 需要 Python 3.8+
# 如果版本太低，升级 Python 或使用 pyenv
```

### 问题5：历史命令不显示最新命令（zsh 用户）
默认情况下，zsh 不会立即将命令写入历史文件，而是在 shell 退出时批量写入。
这会导致 `hist` 命令看不到刚刚执行的命令。

**解决方案：**
1. **立即写入历史**（临时解决）：
   ```bash
   # 在终端中运行以下命令强制写入历史
   fc -W
   ```

2. **永久配置**（推荐）：
   将以下配置添加到 `~/.zshrc` 文件中：
   ```bash
   # 立即追加命令到历史文件
   setopt INC_APPEND_HISTORY
   # 或者使用 INC_APPEND_HISTORY_TIME 包含时间戳
   # setopt INC_APPEND_HISTORY_TIME

   # 可选：同时启用其他历史相关选项
   setopt SHARE_HISTORY           # 在 shell 间共享历史
   setopt HIST_IGNORE_ALL_DUPS    # 忽略重复命令
   setopt HIST_SAVE_NO_DUPS       # 保存时不保存重复
   ```

   然后重新加载配置：
   ```bash
   source ~/.zshrc
   ```

   **注意**：某些 zsh 配置可能需要重启终端或新开终端标签页才能完全生效。
   如果配置后仍然看不到最新命令，请尝试：
   1. 完全关闭并重新打开终端
   2. 或运行 `exec zsh` 重新启动 shell
   3. 或临时使用 `fc -W` 命令手动写入历史

**对于 bash 用户：**
bash 默认行为不同。如果遇到类似问题，可以运行：
```bash
# 强制写入历史文件
history -w
```

## 更新 Smart History

```bash
# 进入项目目录
cd /path/to/smart-history

# 更新代码
git pull origin main

# 更新依赖
source venv/bin/activate
pip install -e .

# 如果有新依赖
pip install -r requirements.txt
```

## 卸载

### 完全卸载
```bash
# 删除全局命令
sudo rm /usr/local/bin/hist

# 删除项目目录
cd ..
rm -rf smart-history

# 删除用户数据（可选）
rm -rf ~/.smart_history/
```

### 仅删除快捷方式
```bash
sudo rm /usr/local/bin/hist
# 项目文件保留，可以重新链接
```

## 获取帮助

- 查看详细使用指南：[USAGE.md](USAGE.md)
- 查看命令行帮助：`hist --help`
- 报告问题：GitHub Issues

---

**提示**：安装后，可以设置短别名加快输入：
```bash
echo "alias h='hist'" >> ~/.zshrc
source ~/.zshrc
# 现在可以用 h 代替 hist
```