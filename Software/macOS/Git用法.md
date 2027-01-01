---
tags:
- git
- dev-tool
title: Git用法
type: note
updated: 2026-06-14
---

# Git 用法

## 配置

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global color.ui true
git config --global core.editor vim

# 常用别名
git config --global alias.co checkout
git config --global alias.ci commit
git config --global alias.st status
git config --global alias.br branch
git config --global alias.sw switch
git config --global alias.lg "log --oneline --graph --all"
```

配置文件位置：`~/.gitconfig`

## 常用命令

### 添加、提交与删除

```bash
git add <file>                             # 暂存指定文件
git add .                                  # 暂存所有修改
git commit -m "message"                    # 提交
git commit -am "message"                   # 暂存已跟踪文件的修改并提交（不含新文件）
git commit --amend                         # 修改最后一次提交
git rm --cached <file>                     # 从版本库删除，保留本地文件
```

### 撤销与恢复

```bash
git restore <file>                         # 丢弃工作区修改
git restore --staged <file>                # 取消暂存（替代旧版 git reset <file>）
git reset --hard HEAD~1                    # 回退一个提交，丢弃所有修改
git reset --soft HEAD~1                    # 回退一个提交，保留修改在暂存区
git revert <commit>                        # 创建一个新提交来撤销指定提交
```

### 差异与日志

```bash
git diff                                   # 工作区 vs 暂存区
git diff --staged                          # 暂存区 vs 最新提交
git log --oneline --graph                  # 简洁图形化日志
git log -p <file>                          # 查看文件的详细修改历史
git show <commit>                          # 查看某次提交的内容
git blame <file>                           # 查看文件每行的最后修改者
```

### 暂存（Stash）

```bash
git stash                                  # 暂存当前修改
git stash push -m "描述"                    # 暂存并添加说明
git stash list                             # 查看所有暂存
git stash pop                              # 恢复最近的暂存并删除记录
```

## 分支管理

### 查看与创建

```bash
git switch <branch>                        # 切换分支
git switch -c <new_branch>                 # 创建并切换到新分支
git switch -c <new_branch> <base>          # 基于指定分支或提交创建新分支
git branch -a                              # 查看所有分支（含远程）
git branch -v                              # 查看各分支最后提交信息
git branch -d <branch>                     # 删除分支（已合并）
git branch -D <branch>                     # 强制删除分支（未合并）
```

### 合并与变基

```bash
git merge <branch>                         # 将指定分支合并到当前分支
git merge <branch> --no-ff                 # 禁用 Fast-Forward，生成合并提交
git rebase <base_branch>                   # 将当前分支变基到目标分支
git rebase -i HEAD~3                       # 交互式变基：修改、合并、删除最近 3 个提交
git rebase --abort                         # 中止变基
git rebase --continue                      # 解决冲突后继续变基
```

## 远程仓库

```bash
git remote -v                              # 查看远程仓库地址
git remote add origin <url>                # 添加远程仓库
git remote set-url origin <url>            # 修改远程仓库地址

git fetch origin                           # 拉取远程更新（不合并）
git pull                                   # 拉取并合并当前分支的远程更新
git pull --rebase                          # 拉取并变基（避免多余的合并提交）

git push                                   # 推送当前分支到其跟踪的远程分支
git push -u origin <branch>               # 推送并设置上游跟踪关系（首次推送用）
git push origin --delete <branch>          # 删除远程分支

git switch --track origin/<branch>         # 创建本地分支并跟踪远程分支
git branch -u origin/<branch>              # 为当前分支设置上游跟踪
```

## Worktree（多工作树）

普通分支一次只能 checkout 一个，切换需要 stash/pop，上下文会断裂。Worktree 让每个分支拥有独立的工作目录，切换只需切终端窗口。

类比：分支是"同时画好几幅画"，worktree 是给每幅画一张独立的桌子。

| 维度   | 普通分支                   | Worktree               |
| ---- | ---------------------- | ---------------------- |
| 本质   | 一条开发线（逻辑概念）            | 一个工作目录（物理概念）           |
| 同时操作 | 只能 checkout 一个         | 每个分支一个独立目录             |
| 切换代价 | stash → checkout → pop | 切换终端窗口，零成本             |
| 远程推送 | 正常 push                | 一样正常 push，GitHub 看不出区别 |

> Worktree 推到 GitHub 后就是普通分支，GitHub 完全不知道 worktree 的存在。`.worktrees/` 目录是纯本地概念。

### 基本操作

```bash
git worktree add ../hotfix hotfix-branch   # 在新目录检出已有分支
git worktree add ../experiment -b new-feat # 创建新分支并检出到新目录
git worktree list                          # 查看所有工作树
git worktree remove ../hotfix              # 移除工作树
```

### 典型使用场景

- **紧急修复**：正在 feature 分支开发，突然要修 bug——开个 worktree 修，不用 stash 当前进度
- **多任务并行**：多个 AI session 各开一个 worktree，各干各的，干完合回 main
- **代码对照**：同时打开新旧版本的目录，方便比较

### 完整工作流示例

```bash
# 1. 在主仓库旁边开一个 worktree
cd my-project
git worktree add ../my-project-feat -b feat/new-login

# 2. 在新目录中工作
cd ../my-project-feat
# ... 写代码、提交 ...

# 3. 推送并创建 PR
git push -u origin feat/new-login

# 4. PR 合并后清理
cd ../my-project
git worktree remove ../my-project-feat
git branch -d feat/new-login
```

## PR（Pull Request）工作流

PR 是"分支写完了，请求合并到主分支"的正式流程。即使一个人开发，PR 也提供了合并前的审查关卡（代码审查、CI 测试）和清晰的变更记录。

### 完整流程

```bash
# 1. 创建功能分支（可选用 worktree）
git switch -c feat/user-auth

# 2. 写代码，提交
git add .
git commit -m "add user authentication"

# 3. 推送到远程
git push -u origin feat/user-auth

# 4. 创建 PR（使用 GitHub CLI）
gh pr create --title "Add user authentication" --body "描述变更内容"

# 5. PR review 通过后，合并（在 GitHub 上操作，或用 CLI）
gh pr merge --squash --delete-branch

# 6. 本地同步
git switch main
git pull
git branch -d feat/user-auth               # 清理本地分支
```

### GitHub CLI（gh）常用命令

```bash
gh pr create                               # 交互式创建 PR
gh pr list                                 # 查看 PR 列表
gh pr view <number>                        # 查看 PR 详情
gh pr checkout <number>                    # 检出 PR 到本地
gh pr merge --squash --delete-branch       # 合并 PR（squash 压缩提交）

gh repo clone <owner/repo>                 # 克隆仓库
gh issue list                              # 查看 Issue 列表
gh issue create                            # 创建 Issue
```

## 用 Claude Code 驱动完整开发流程

整个 Worktree + Review + PR 流程用自然语言驱动，不需要记 Git 命令。

### 第一步：开 worktree，写代码

你说：
> "开个 worktree，帮我做用户认证功能"

Claude Code 执行：
- 创建 `.worktrees/feat-user-auth/` 目录
- 创建 `feat/user-auth` 分支
- 在隔离的工作区里写代码、跑测试

### 第二步：审查代码

写完后，先自查再交叉审查：

```
/code-review                  ← Claude 自查（快速，抓明显问题）
/codex:review --wait          ← Codex 交叉审查（不同视角，抓盲区）
```

如果 verdict 是 `needs-attention`，看 findings 决定要不要修。要修的话：

```
/codex:rescue --wait "修掉 review 发现的问题"
```

### 第三步：推送并开 PR

你说：
> "推上去开个 PR"

Claude Code 执行：
- `git push -u origin feat/user-auth`
- `gh pr create --title "添加用户认证" --body "..."`
- 返回 PR 链接

### 第四步：合并并清理

你说：
> "没问题，合了吧"

Claude Code 执行：
- `gh pr merge`（合并 PR）
- `git branch -d feat/user-auth`（删本地分支）
- `git push origin --delete feat/user-auth`（删远程分支）
- `git worktree remove .worktrees/feat-user-auth`（清理 worktree）

### 流程总览

```
"开个 worktree，做 XXX 功能"
  ↓
Claude Code 建 worktree + 建分支 + 写代码 + 跑测试
  ↓
/code-review              ← Claude 自查
/codex:review --wait      ← Codex 交叉审查
  ↓
有问题 → /codex:rescue    ← 让 Codex 修复
没问题 → 继续
  ↓
"推上去开个 PR"            ← push + 创建 PR
  ↓
"没问题，合了吧"            ← 合并 PR + 删分支 + 清理 worktree
```

## 其他实用命令

```bash
git cherry-pick <commit>                   # 将某个提交应用到当前分支
git tag v1.0                               # 创建轻量标签
git tag -a v1.0 -m "release 1.0"           # 创建附注标签
git push origin --tags                     # 推送所有标签到远程
git bisect start / bad / good <commit>     # 二分查找引入 bug 的提交
```