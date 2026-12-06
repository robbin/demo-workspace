---
name: save
description: Use when the user explicitly asks to save the current conversation, such as "保存聊天记录", "保存对话", or "save conversation". Do not use for a generic request to save a file or code change.
---

# Save - 保存聊天记录

将当前会话总结为结构化 Markdown 文档，保存到 `Notes/Conversation/`。

## 执行步骤

### 1. 回顾会话，确定标题

识别核心主题、重要决策、有价值的观点、执行过的操作，起一个简洁中文标题。

### 2. 组织并写入文件

文件名：`{YYYY-MM-DD}-{标题}.md`，保存到 `Notes/Conversation/`。标题转文件名时按 Vault 规范：去空格与 `/` 等非法字符，用连字符 `-` 连接。同日同主题重名时合并写入同一文件，不改为时间戳或编号。

文档结构：

```markdown
---
title: {标题}
date: {YYYY-MM-DD}
type: conversation
tags: [conversation]
---

# {标题}

> 日期：{YYYY-MM-DD}

## 背景
[一两句话：本次对话的起因和上下文]

## 讨论要点

### {主题1}
[要点总结]

### {主题2}
[要点总结]

## 结论与决策
[结论、决策、行动项]
```

内容原则：保留有价值的观点和结论，去掉闲聊；结构化内容（表格、对比、代码）保留原始格式；优先记录用户的个人观点和决策。

区分讨论中的建议、用户已确认决策、已执行操作与未完成事项；会话记录不自动替代根目录定位文档或 Reminder 任务状态，也不自动更新这些文件。同日同主题合并时保留仍有效的记录，注明决定的修订，不把前后不同阶段的表述拼成同时生效的结论。

写入后告知用户文件路径和内容概要。

## 红线

- 禁止逐条复制对话原文，必须总结提炼
- 禁止遗漏会话中的重要决策或结论
- 禁止添加会话中没有讨论过的内容
- 禁止省略用户表达的个人观点和立场
