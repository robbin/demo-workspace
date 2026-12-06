---
ingested: 2026-04-12
origin: Notes/Conversation/2026-04-12-DESIGN.md设计系统实践.md
tags:
- 前端设计
- AI编码
- Google-Stitch
title: DESIGN.md：给 AI 看的设计规范
---

## 摘要

DESIGN.md 是一种新兴的前端设计方法：在项目根目录放置 Markdown 格式的设计规范文件，让 AI 编码工具生成风格一致的 UI。起源于 Google Stitch 团队（2025 Google I/O）。

## DESIGN.md 是什么

- **本质**：用 Markdown 描述完整设计系统，AI agent 直接读取生成 UI
- **类比**：README.md 描述项目，DESIGN.md 描述设计

### 标准结构（9 章节）

1. Visual Theme & Atmosphere — 风格和情绪基调
2. Color Palette & Roles — 语义化颜色、hex 值、功能角色
3. Typography Rules — 字体族和层级表
4. Component Stylings — 按钮、卡片、输入框、导航状态
5. Layout Principles — 间距系统、网格、留白
6. Depth & Elevation — 阴影系统、层级关系
7. Do's and Don'ts — 设计护栏
8. Responsive Behavior — 断点、触控目标
9. Agent Prompt Guide — 给 AI 的颜色引用和提示词

## 与 Claude Code frontend-design 插件的关系

**互补，不冲突。**
- frontend-design 插件 → 审美方法论（"怎么做出好看的设计"）
- DESIGN.md → 具体设计参数（"我的品牌长什么样"）

插件管"好不好看"，DESIGN.md 管"像不像你"。

## 「范凯说AI」品牌风格实践

**基底选择：Stripe 风格**
- 金融级奢华感 → 传递"值得付费"信号
- 白底 + 轻字重标题 → 与现有 Substack 风格过渡自然
- 精密克制 → 契合"理性锋利"定位

### 关键定制改动

| 维度 | Stripe 原版 | 范凯说AI 版 |
|---|---|---|
| 品牌主色 | 紫色 `#533afd` | 靛蓝 `#2563eb` |
| 能量色 | Ruby/Magenta | 琥珀橙 `#e87a2e`（仅付费 CTA） |
| 中文字体 | 无 | PingFang SC / Noto Sans SC |
| 正文行高 | 1.40 | 1.65-1.70（中文优化） |
| 阅读宽度 | 1080px | 正文区 680px |

### 设计策略

- **琥珀橙只用于付费转化**（"加入会员"按钮、会员卡片），稀缺使用让它成为"这里值钱"的视觉信号
- **轻字重 300 保留**——Stripe 最精髓的决策，"不需要喊叫的权威感"
- **蓝调阴影** `rgba(37,99,235,0.12)` ——连深度都有品牌感

## 资源

- [awesome-design-md](https://github.com/VoltAgent/awesome-design-md) — 66 个品牌的现成 DESIGN.md
- [designmd.ai](https://designmd.ai/) — 100+ 设计系统，支持 MCP 集成
- [Google Stitch 官方文档](https://stitch.withgoogle.com/docs/design-md/overview/) — 格式规范