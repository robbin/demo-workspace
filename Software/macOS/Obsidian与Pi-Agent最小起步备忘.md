---
title: Obsidian与Pi-Agent最小起步备忘
type: software-note
tags: [软件, Obsidian, Pi-Agent, macOS]
---

# Obsidian + Pi Agent 最小起步备忘

## 核心组合

1. Obsidian：负责阅读、手动微调、双向链接跳转、数据库表格视图（`.base`）与关系图谱（Graph View）。
2. Pi Agent：直接把工作目录指向你的 Obsidian 仓库根目录，即可自然语言检索、提炼、新建和更新 Markdown 文件。

## 新手避坑

- 不要一上来装十几个第三方插件，先用原生 Obsidian 功能跑通核心场景。
- 每次让 Agent 批量修改或重构目录前，先用 Git 做一个快照提交，随时可一键回滚。
