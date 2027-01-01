# AI 个人知识库示范工作区（Demo Workspace）

这是一套配套《AI 个人知识库》课程的开源示范工作区，采用「Obsidian（阅读编辑）+ Pi Agent（读写执行）」的本地纯文本架构。

你可以直接克隆或下载本目录，用 Obsidian 打开它，并把 Pi Agent 的工作目录指向这里，立即跟着课程体验 4 个高频真实场景：
1. 扔进几篇资料，10 分钟出一份有依据的深度报告
2. 从过往笔记里提炼主线，直接生成演示 PPT 大纲与成品
3. 用自然语言管理 51 位联系人档案，出差前一句问出组局建议（个人 CRM）
4. 调用自己的真实案例和观点，起草有个人味道的文章或商业提案

## 目录地图

| 目录 | 放什么 |
| --- | --- |
| `Writing/` | 内容创作与个人 IP：`Articles/` 文章项目（三件套）、`Framework/` 观点与方法论、`Videos/` 完整与轻量视频项目、`Topics/Inbox/` 选题池、`Playbook/` 创作与剪辑手册 |
| `Consulting/` | 企业咨询与培训：`Customers/` 客户需求与方案、`Training/` 培训大纲与演示稿、`Business/` 服务与报价说明 |
| `CRM/` | 个人联系人管理：`Contacts/` 51 位虚构联系人档案，`Contacts.base` 原生表格视图 |
| `Notes/` | 外部输入与热点：`News/` AI 行业日报与中英文热点简报、`Clippings/` 网页剪藏文章、`Inbox/` 零散灵感碎片 |
| `Knowledge/` | 长期知识与个人思考：`BookNotes/` 读书笔记、`Jobs/` 乔布斯专题、`Management/` 管理思考、`Startup/` 创业方法与个人心法 |
| `LifeOS/` | 日常运作中枢：`Reminders/` 阶段计划与待办任务、`Investment/` 投资研究与纪律、`Health/` 健康与训练计划、`Notes/` 月度便签 |
| `Software/` | 工具与实践：`macOS/` 本机工具备忘、`Practice/` AI 工作流实践 |
| `Outputs/` | 课程实操成果存放区（报告、PPT 大纲、文章初稿、提案草稿等） |

## 快速开始

1. 用 Obsidian（推荐 1.9 及以上版本，以支持原生 Bases 表格视图）选择「打开本地仓库」，指向本目录。
2. 打开 `知识库地图.md` 看全库地形图，再打开 `CRM/Contacts.base` 看原生联系人表格，打开关系图谱（Graph View）看人物之间的关联网络。
3. 启动 Pi Agent，将工作目录设为本目录，试着向它提问：
   - “帮我查一下北京有哪些做 AI 或投资的联系人，下周去出差优先约谁？”
   - “结合 `Notes/Clippings/` 和 `Writing/Framework/` 里的资料，给我出一份企业落地 AI Agent 的短报告，标注引用来源。”
   - “根据 `Consulting/Customers/` 里星河科技的需求，结合我过去的案例，起草一份培训与咨询提案框架。”

## 内置技能

`.agents/skills/` 下有 8 个技能，每个是一份 `SKILL.md`，说明某类任务该怎么做、产出放哪、有哪些红线。在 Pi Agent 里用 `/skill:名称` 调用，其他 Agent 直接读对应文件即可。

| 技能 | 用途 |
| --- | --- |
| `query` | 按领域路由检索全库并回答，标明出处 |
| `ingest` | 把 `Notes/` 的剪藏与碎片按方案提炼归档 |
| `lint` | 五项健康检查：文件名/tag、孤立页、过时内容、缺链接、frontmatter |
| `crm` | 51 位联系人管理、出差组局、互动记录 |
| `create-article` | 文章项目与多平台发布物料 |
| `save` | 把对话结论存档到 `Notes/Conversation/` |
| `generate-document` | 长文排版为长图 PNG 或 A4 PDF |
| `generate-slide` | 从笔记生成 16:9 演示稿 |

试一句：`/skill:lint` 看健康检查报告，或 `/skill:query` 问「我之前怎么定 AI 落地的优先级」。

## 数据说明

本仓库专为教学与公开演示构建。所有联系人、企业客户需求、咨询案例、个人待办与复盘细节均为虚构或脱敏示范样本，不含任何真实个人隐私或商业机密。
