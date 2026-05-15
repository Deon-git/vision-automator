# GitHub 开源准备指南

## 0. 前置检查：清理敏感文件

在上传之前，请手动删除以下文件（已经在 .gitignore 中）：

```powershell
# 删除临时截图
Remove-Item wx_*.png, check_result.txt -ErrorAction SilentlyContinue

# 删除 Python 缓存
Get-ChildItem -Path . -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
Get-ChildItem -Path . -Recurse -Filter *.pyc | Remove-Item -Force
```

## 1. 安装 GitHub CLI

Windows (使用 winget):
```powershell
winget install --id GitHub.cli
```

或者从 https://cli.github.com/ 下载安装

## 2. 登录 GitHub

```powershell
gh auth login
```

按提示选择：
- GitHub.com
- HTTPS
- Login with a web browser

## 3. 创建 git 仓库并提交

```powershell
# 初始化 git
git init

# 添加文件
git add .

# 首次提交
git commit -m "Initial commit: Vision Automator - pure vision automation framework"

# 重命名分支为 main
git branch -M main
```

## 4. 创建 GitHub 仓库并推送

```powershell
# 创建新仓库（公开）
gh repo create vision-automator --public --source=. --remote=origin --push

# 或者，如果你已经在 GitHub 网页上创建了仓库：
# git remote add origin https://github.com/你的用户名/vision-automator.git
# git push -u origin main
```

## 5. 后续推送更新

```powershell
# 查看状态
git status

# 添加更改
git add .

# 提交
git commit -m "描述你的更改"

# 推送
git push
```

---

## GitHub CLI 常用命令参考

| 命令 | 说明 |
|------|------|
| `gh repo create` | 创建新仓库 |
| `gh repo view` | 查看仓库信息 |
| `gh repo clone` | 克隆仓库 |
| `gh issue create` | 创建 Issue |
| `gh pr create` | 创建 Pull Request |
| `gh release create` | 创建 Release |
| `gh auth login` | 登录 |
| `gh auth logout` | 登出 |

---

## 推荐的仓库设置（网页端操作）

1. **描述** (Description): 
   - 纯视觉自动化框架 | Pure vision-based automation framework
   
2. **Topics**:
   - `automation`, `python`, `ocr`, `opencv`, `computer-vision`, `gui-automation`

3. **启用功能**:
   - ☑️ Issues
   - ☑️ Discussions (可选)
   - ☑️ Wiki (可选)

