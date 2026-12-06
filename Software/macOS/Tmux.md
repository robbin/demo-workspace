---
tags:
- tools
- terminal
- tmux
---

# Tmux 入门指南

tmux 是**终端多路复用器**。一个终端变成一整套终端操作系统，任务不因 SSH 断线或关闭窗口而中断。

工程师圈里服务器开发标配，尤其适合：远程开发、AI 训练任务、日志监控、长期脚本。

## 安装

```bash
# macOS
brew install tmux

# Ubuntu
sudo apt install tmux

# 验证
tmux -V
```

## 三个核心概念

| 概念 | 类比 | 说明 |
|------|------|------|
| **Session** | 工作空间 | 独立的终端环境，可命名，可后台常驻 |
| **Window** | 浏览器标签页 | Session 内的多个窗口 |
| **Pane** | 分屏 | Window 内的分割终端 |

## 快捷键速查表

> 所有快捷键需先按**前缀键** `Ctrl+b`，再按操作键。

### Session

| 操作 | 快捷键 / 命令 |
|------|--------------|
| 新建 session | `tmux new -s <name>` |
| 查看所有 session | `tmux ls` |
| 进入 session | `tmux attach -t <name>` |
| 退出（保持后台运行） | `Ctrl+b` `d` |
| 删除 session | `tmux kill-session -t <name>` |

### Window（窗口）

| 操作 | 快捷键 |
|------|--------|
| 新建窗口 | `Ctrl+b` `c` |
| 切换到下一个 | `Ctrl+b` `n` |
| 切换到上一个 | `Ctrl+b` `p` |
| 查看窗口列表 | `Ctrl+b` `w` |
| 重命名窗口 | `Ctrl+b` `,` |

### Pane（分屏）

| 操作 | 快捷键 |
|------|--------|
| 垂直分屏（左右） | `Ctrl+b` `%` |
| 水平分屏（上下） | `Ctrl+b` `"` |
| 切换 pane | `Ctrl+b` `方向键` |
| 关闭当前 pane | `exit` 或 `Ctrl+d` |
| 全屏 / 还原当前 pane | `Ctrl+b` `z` |

### 复制模式

| 操作 | 快捷键 |
|------|--------|
| 进入复制模式 | `Ctrl+b` `[` |
| 开始选择文本 | `Space` |
| 复制选中内容 | `Enter` |
| 粘贴 | `Ctrl+b` `]` |
| 退出复制模式 | `q` |

## iTerm2 + Tmux CC 模式

`tmux -CC` 是 iTerm2 专属的集成模式（Control Center Mode）。普通 tmux 在终端内模拟界面，而 CC 模式让 iTerm2 直接接管渲染——tmux 的每个 window 变成 iTerm2 原生 tab，每个 pane 变成 iTerm2 原生分屏。

好处：原生字体渲染、原生滚动、原生复制粘贴、更好的颜色支持，同时保留 tmux session 持久化的核心能力。

### 基本用法

```bash
# 新建 session（CC 模式）
tmux -CC new -s dev

# attach 已有 session（CC 模式）
tmux -CC attach -t dev
tmux -CC a -t dev

# 如果已有同名 session 就 attach，没有就新建
tmux -CC new -s main || tmux -CC attach -t main
```

### iTerm2 Profile 配置

让每次打开新窗口自动进入 tmux：

**iTerm2 → Settings → Profiles → 选中你的 Profile → General → Command**

选择 `Custom Shell`，填入：

```bash
/opt/homebrew/bin/tmux -CC new -s main || /opt/homebrew/bin/tmux -CC attach -t main
```

这样打开 iTerm2 就直接在 tmux 里，关闭窗口也不会杀掉任何进程。

### CC 模式下的操作变化

CC 模式下，大部分 tmux 快捷键被 iTerm2 原生操作替代：

| 操作 | 普通 tmux | CC 模式（iTerm2 原生） |
|------|-----------|----------------------|
| 新建 window | `Ctrl+b c` | `Cmd+T` |
| 切换 window | `Ctrl+b n/p` | `Cmd+数字` / `Cmd+←→` |
| 垂直分屏 | `Ctrl+b %` | `Cmd+D` |
| 水平分屏 | `Ctrl+b "` | `Cmd+Shift+D` |
| 切换 pane | `Ctrl+b 方向键` | `Cmd+Option+方向键` |
| 关闭 pane | `exit` | `Cmd+W` |

Session 管理（新建、切换、detach）仍然用 tmux 命令或快捷键，这部分 iTerm2 不接管。

### ~/.tmux.conf 针对 iTerm2 的补充配置

```bash
# 让 tmux 256 色正常显示
set -g default-terminal "screen-256color"
set -ga terminal-overrides ",xterm-256color:Tc"

# CC 模式下关闭状态栏（iTerm2 tab 已经显示窗口信息，状态栏多余）
# set -g status off
```

### 注意事项

- CC 模式只在本机 iTerm2 有效，SSH 到远程服务器后仍用普通 `tmux attach`
- 远程服务器用普通 tmux，本机用 `tmux -CC attach` 连过去，两者可以混用
- 如果 attach 时不加 `-CC`，会退回普通字符界面模式

## SSH + Tmux 标准工作流

SSH 直接运行程序，断线即死。正确姿势：

```bash
ssh server
tmux new -s train
python train.py

# 断线后重连
ssh server
tmux attach -t train   # 回到原来的终端，程序仍在跑
```

## 推荐基础配置

`~/.tmux.conf`：

```bash
# 开启鼠标（滚动、切换 pane、拖拽调整大小）
set -g mouse on

# vim 键位操作复制模式
setw -g mode-keys vi

# 增加历史行数
set -g history-limit 10000

# 增加 vim 响应
set -g focus-events on
set -g bell-action none

# 可选：改前缀键为 Ctrl+a（更好按）
# unbind C-b
# set-option -g prefix C-a
# bind-key C-a send-prefix
```

重新加载配置：

```bash
tmux source-file ~/.tmux.conf
```

### 关闭 Bell 提示音（iTerm2）

开启 `focus-events on` + `allow-passthrough on` 后，切换窗口可能频繁触发 bell 提示音。这是因为 tmux 内的程序收到 focus event 时输出了 BEL 字符（`\a`），passthrough 让它直接到达 iTerm2。

tmux 的 `bell-action none` 管不到 passthrough 透传的转义序列，需要在 iTerm2 侧解决：

**iTerm2 → Settings → Profiles → Terminal → 取消勾选 Audible Bell**

可选开启 Visual Bell（闪屏提示），或两个都关掉。

## 自动启动工作环境

```bash
#!/bin/bash
tmux new-session -d -s ai

tmux rename-window -t ai:0 "main"

tmux new-window -t ai -n "logs"
tmux send-keys -t ai:logs "tail -f logs/app.log" C-m

tmux new-window -t ai -n "dev"
tmux send-keys -t ai:dev "cd ~/projects" C-m

tmux attach -t ai
```

每天运行一次脚本，工作台自动就位。

## 典型工程师 Tmux 环境

```
ai       → 运行 AI agent
monitor  → 查看日志
server   → SSH 管理服务器
deploy   → 部署系统
```

这些 session 可以持续运行几周甚至几个月。`tmux is home.`