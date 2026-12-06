---
created: 2026-05-15
tags:
- claude-code
- codex
- openclaw
- keyboard-shortcut
---

# AI Coding CLI 多行输入与外部编辑器快捷键

## 输入框内换行

在 CLI 输入框中直接换行，用于编写多行提示词。

| 快捷键 | 备注 |
|--------|------|
| `Shift+Enter` | 通用，GUI 风格 |
| `Ctrl+J` | 终端层面发送换行符（LF），效果相同 |

## 打开外部编辑器

在 CLI 输入框中打开外部编辑器（由 `$EDITOR` / `$VISUAL` 环境变量决定），用于编辑长提示词。

| 工具          | 快捷键      | 备注                          |
| ----------- | -------- | --------------------------- |
| Claude Code | `Ctrl+G` | v2.0.10 引入，保存退出后内容回填输入框     |
| Codex CLI   | `Ctrl+G` | 优先读取 `$VISUAL`，其次 `$EDITOR` |
| Pi Agent    | `Ctrl+G` |                             |

## 环境变量设置

```bash
export EDITOR=vi
export VISUAL=vi
```