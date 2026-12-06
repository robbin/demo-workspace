---
title: iTerm2 shortcuts
type: note
tags: [macOS, 工具]
---

# iTerm2 快捷键

## Tab 切换

| 操作 | 快捷键 |
|------|--------|
| 下一个 Tab | `Cmd + →` 或 `Cmd + Shift + }` |
| 上一个 Tab | `Cmd + ←` 或 `Cmd + Shift + {` |

## 分屏

| 操作 | 快捷键 |
|------|--------|
| 垂直分屏 | `Cmd + D` |
| 水平分屏 | `Cmd + Shift + D` |
| 切换到上方 pane | `Cmd + Option + ↑` |
| 切换到下方 pane | `Cmd + Option + ↓` |
| 向左/上切换 pane | `Cmd + [` |
| 向右/下切换 pane | `Cmd + ]` |

## 查找

| 操作 | 快捷键 |
|------|--------|
| 查找 | `Cmd + F` |
| 继续查找 | `Cmd + G` |

## 其他常用

| 操作 | 快捷键 |
|------|--------|
| 切换全屏 | `Cmd + Enter` |
| 自动补全 | `Cmd + ;` |
| 粘贴历史 | `Shift + Cmd + H` |
| 回放功能 | `Option + Cmd + B` |
| 光标定位 | `Cmd + /` |
| Expose Tabs | `Option + Cmd + E` |

## 彩色终端

在 `~/.profile` 中添加：

```bash
export CLICOLOR=1
export LSCOLORS=gxfxcxdxbxegedabagacad
```