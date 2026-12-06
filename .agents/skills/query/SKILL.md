---
name: query
description: 当用户需要从知识库查询定位原则、企业咨询、AI 工具、投资、人生规划、内容方法论或既有笔记时使用，如“查知识库”“从笔记里找”“我之前怎么定的”（also triggers on knowledge base questions）。先检索对应文件再综合回答；联系人查询交 crm。
---

# Query - 知识库查询

> 核心原则：先搜索工作区，再基于已读文件综合回答。知识库没有答案时如实说明；若补充通用知识，必须明确区分来源。

## 第一步：按当前目录确定搜索范围

| 问题涉及 | 优先搜索目录 |
| --- | --- |
| 个人定位、价值观、表达原则、商业模式、当前阶段重点 | 根目录 `个人定位与原则.md`，当前阶段安排查 `LifeOS/Reminders/plan.md`，再按需查 `Knowledge/` |
| 管理、领导力、创业、读书、乔布斯、思维模型、个人心法与复盘 | `Knowledge/Management/`、`Knowledge/Startup/`、`Knowledge/BookNotes/`、`Knowledge/Jobs/`、`Knowledge/RightView/`、`Knowledge/Thoughts/` |
| 软件工具安装、配置、命令、快捷键、排错与本地模型使用 | `Software/macOS/` |
| 开发、设计、AI 工作流与产品实践、技能与记忆管理、本地与远程协作 | `Software/Practice/` |
| 具体产品构想、需求、设计与技术方案 | `Software/Products/` |
| 企业 AI 咨询、企业培训课程、服务边界、客户需求与案例 | `Consulting/Business/`、`Consulting/Training/`、`Consulting/Customers/` |
| 投资、健康、英语、个人事务、月度便签 | `LifeOS/Investment/`、`LifeOS/Health/`、`LifeOS/English/`、`LifeOS/Memos/`、`LifeOS/Notes/` |
| 内容创作、观点方法、选题、文章与视频项目 | `Writing/Framework/`、`Writing/Playbook/`、`Writing/Topics/`、`Writing/Articles/`、`Writing/Videos/` |
| 行业新闻、热点专题与剪藏资料 | `Notes/News/`、`Notes/Clippings/`、`Notes/Inbox/` |
| 当前任务、待办事项与阶段验收 | `LifeOS/Reminders/tasks.md` 与 `LifeOS/Reminders/plan.md`；不用计划推断任务已完成 |
| 联系人、人脉、约见 | 转用 `/crm`，不在本 Skill 直接检索联系人 |
| 无法判断 | 搜索上述内容根目录与 `个人定位与原则.md`；始终排除隐藏配置与 `.stversions/`；默认排除 `Archive/`，用户明确要历史资料时才纳入归档 |

问题跨领域时搜索所有相关路径。

## 第二步：搜索与阅读

1. 先用关键词及同义词检索文本，再按文件名定位候选。
2. 读取最相关文件的完整内容；首轮无结果时换词或扩大到相邻内容目录再搜一次。
3. 通常至少读取 2 个相关文件；若只有 1 个权威文件，明确说明。
4. 不把文件名、搜索片段或未经阅读的内容当作已读证据。

## 第三步：综合回答

```markdown
[基于知识库的回答]

来源：
- [[路径1]] — 要点
- [[路径2]] — 要点
```

每个关键判断标明来源。若来源之间存在时间、口径或观点冲突，先指出冲突，不强行拼成单一结论。

## 第四步：可选的交叉引用建议

只对本次读到的可编辑、长期知识页面检查强关联：内容互补、理论与实践配对、服务与案例配对。发现后先展示双向链接建议，等用户批准再写入。

以下内容默认不建议为一次问答而补链接：Archive、客户项目交付物、联系人记录、原始素材与 Notes 输入。

## 红线

- 禁止不搜索就声称代表知识库回答。
- 禁止只看文件名或搜索片段。
- 禁止把训练数据伪装为知识库来源。
- 禁止未经批准修改文件。
