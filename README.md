# AI 个人知识库示范工作区（Demo Workspace）

这是一套配套《AI 个人知识库》课程的开源示范工作区，采用「Obsidian（阅读编辑）+ AI Agent（读写执行）」的本地纯文本架构。默认面向 Pi Agent 演示，也兼容 Claude Code、Codex、Cursor 等支持 `AGENTS.md` 或 `.agents/skills/` 的工具。

你可以直接克隆或下载本目录，用 Obsidian 打开它，并把 Agent 的工作目录指向这里，立即跟着课程体验 4 个高频真实场景：
1. 扔进几篇资料，10 分钟出一份有依据的深度报告
2. 从过往笔记里提炼主线，直接生成 16:9 演示稿大纲与成品
3. 用自然语言管理 51 位联系人档案，出差前一句问出组局建议（个人 CRM）
4. 调用自己的真实案例和观点，起草有个人味道的文章或商业提案

## 目录地图

| 路径 | 放什么 |
| --- | --- |
| `AGENTS.md` / `CLAUDE.md` | Agent 协作规则、目录职责与操作红线（`CLAUDE.md` 指向 `AGENTS.md`） |
| `个人定位与原则.md` | 给 AI 看的个人说明书：业务矩阵、做事与表达原则 |
| `知识库地图.md` | 全库 209 篇笔记的结构地图、七条思想暗线与可视化星图入口 |
| `Writing/` | 内容创作与个人 IP：`Articles/` 文章项目（三件套）、`Framework/` 观点与方法论、`Videos/` 完整与轻量视频项目、`Topics/Inbox/` 选题池、`Playbook/` 创作与剪辑手册 |
| `Consulting/` | 企业咨询与培训：`Customers/` 客户需求与方案、`Training/` 培训大纲与演示稿、`Business/` 服务与报价说明 |
| `CRM/` | 个人联系人管理：`Contacts/` 51 位虚构联系人档案，`Contacts.base` 原生表格视图 |
| `Notes/` | 外部输入与热点：`News/` AI 行业日报与中英文热点简报、`Clippings/` 网页剪藏文章、`Inbox/` 零散灵感碎片 |
| `Knowledge/` | 长期知识与个人思考：`BookNotes/` 读书笔记、`Jobs/` 乔布斯专题、`Management/` 管理思考、`Startup/` 创业方法与个人心法 |
| `LifeOS/` | 日常运作中枢：`Reminders/` 阶段计划与待办任务、`Investment/` 投资研究与纪律、`Health/` 健康与训练计划、`Notes/` 月度便签 |
| `Software/` | 工具与实践：`macOS/` 本机工具备忘、`Practice/` AI 工作流实践 |
| `Templates/` | Obsidian 核心插件「模板」对应的基础模板（联系人、读书笔记、月度便签） |
| `Outputs/` | 课程实操成果存放区（已内置交互式知识库星图与 16:9 演示稿示例） |

## 快速开始

1. 用 Obsidian（推荐 1.9 及以上版本，以支持原生 Bases 表格视图）选择「打开本地仓库」，指向本目录。无需安装第三方插件。
2. 打开 `知识库地图.md` 看全库地形图，打开 `CRM/Contacts.base` 看原生联系人表格，打开 `Outputs/示例-AI个人知识库分享/index.html` 预览演示稿成品，再打开关系图谱（Graph View）看人物与笔记之间的关联网络。
3. 启动你的 AI Agent（Pi Agent、Claude Code、Codex 等），将工作目录设为本目录，试着直接提问体验 4 个场景：
   - 场景一（深度报告）：“结合 `Notes/Clippings/` 和 `Writing/Framework/` 里的资料，给我出一份企业落地 AI Agent 的短报告，标注引用来源，并排版成 HTML 放到 `Outputs/`。”
   - 场景二（演示幻灯片）：“基于 `Writing/Framework/AI时代方法论.md` 和 `Software/Practice/Agent与Bot的本质区别.md`，用 `generate-slide` 技能帮我规划一份 8 页 16:9 分享幻灯片大纲。”
   - 场景三（个人 CRM）：“帮我查一下北京有哪些做 AI 或投资的联系人，下周去出差优先约谁？”
   - 场景四（文章与提案）：“根据 `Consulting/Customers/` 里星河科技的需求，结合我过去的案例，起草一份培训与咨询提案框架。”

## 内置技能与运行环境

`.agents/skills/` 下有 8 个完整自包含技能，每个是一份 `SKILL.md`，说明触发条件、产出位置与红线边界。在 Pi Agent 里可用 `/skill:名称` 调用；其他 Agent 可用 `/名称` 或直接用自然语言说明任务并让它读取对应 `SKILL.md`。

| 技能 | 用途 |
| --- | --- |
| `query` | 按领域路由检索全库并回答，标明出处 |
| `ingest` | 把 `Notes/` 的剪藏与碎片按方案提炼归档 |
| `lint` | 五项健康检查：文件名/tag、孤立页、过时内容、缺链接、frontmatter |
| `crm` | 51 位联系人管理、出差组局、互动记录 |
| `create-article` | 文章项目与多平台发布物料 |
| `save` | 把对话结论存档到 `Notes/Conversation/` |
| `generate-document` | 长文排版为静态 HTML、手机长图 PNG 或 A4 PDF |
| `generate-slide` | 从笔记生成 16:9 演示稿（HTML / PDF / 整图 PPTX） |

试一句：`/skill:lint Knowledge/` 看健康检查报告，或 `/skill:query` 问「我之前怎么定 AI 落地的优先级」。

本地导出环境说明：
- 零依赖模式：`generate-document` 与 `generate-slide` 默认生成自包含静态 HTML，直接用浏览器打开即可阅读、演示或「打印 → 另存为 PDF」。
- 一键高清导出（可选）：如需用脚本批量导出高清 PNG / PDF / 整图 PPTX，本机安装 `uv` 后执行一次无头浏览器准备即可：

```bash
uv run --with-requirements .agents/skills/generate-document/scripts/render.py \
  python -m playwright install chromium
```

## 改造成你自己的个人知识库

体验完示范场景后，可以按三步把它改成自己的日常仓库：

1. 直接保留骨架：`AGENTS.md`、`CLAUDE.md`、`.agents/skills/`、`.obsidian/`、`Templates/`、`CRM/Contacts.base`。
2. 替换成你自己的 4 个核心文件：`个人定位与原则.md`、`LifeOS/Reminders/plan.md`、`LifeOS/Reminders/tasks.md`、`Writing/Playbook/内容创作风格规范.md`。
3. 清理示范内容：按需清空或替换 `CRM/Contacts/`、`Consulting/`、`Writing/`、`Notes/`、`Knowledge/`、`LifeOS/` 下的示范文件，再运行一次 `lint` 技能确认无断链与格式问题。

## 数据说明

本仓库专为教学与公开演示构建。联系人档案、企业客户需求、咨询案例与个人待办均为虚构或脱敏示范样本；部分公开发表的文章与视频案例保留公开链接供参考，不含私密凭据、后台编辑链接或商业机密。
