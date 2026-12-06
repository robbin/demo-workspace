---
title: Agent与Bot的本质区别
type: note
created: 2026-10-12
updated: 2026-10-12
tags: [agent, bot, 工作流, 认知框架]
---

# Agent 与 Bot 的本质区别

## 一句话

普通 Agent Session 是每次现搭现拆的一次性工作台；Bot 是创建时就配好使命，可以长期反复执行同类任务、并持续积累的岗位。

## 主人的原始理解

> Bot 有独立的记忆，权限，技能和 MCP 设定，也有独立的工作目录。你可以理解成：
>
> 普通 Agent Session 是每次执行前，临时通过 Context 准备好上下文，执行完就彻底释放结束了，一次性的任务。
>
> Bot 是设定好所有的执行环境，然后可以在这个环境下长期执行同类型的任务。
>
> Bot 被创建出来就已经赋予了特定的使命了，就不需要每次在 Bot 上开启一次 Session 的时候再临时通过 Context 传递。
>
> Bot 上的一次 Session 执行完毕，只释放当前对话的信息，但是使命、任务都在，并且随着一次次 Session 的执行，还在持续积累记忆和技能。是一个可以进化的、多次执行同类型任务的 Agent。

## 两个比喻

### 外包师傅与全职员工

普通 Agent 是临时叫来的外包师傅。每次上门，你得从头讲一遍家里的情况、工具在哪、哪些东西不能碰。活干完他走了，这次学到的东西也一起消失；下次来的是另一个陌生的临时工，你还得再讲一遍。

Bot 是招进来的全职员工。入职当天就配好了工位、工牌、钥匙、权限和岗位职责，被创造出来那一刻就带着自己的使命。之后每次找他，他只处理当天这件事；散会只结束这次对话，他的人、他的职责、他对你越来越深的了解都还在。

每次在 Bot 上开一个 Session，相当于员工早上来上班。下班只是离开办公室，不是离职。

### 一次性进程与常驻服务

Session 像跑一个一次性进程，临时塞参数进去，跑完进程退出、内存全部释放；Bot 像一个常驻服务，配了配置文件、持久化存储和权限，随时接任务，数据不断写进库。

## 概念核验（2026-10-12）

结论：主体理解与业界通行的区分一致，有三处措辞需要收紧。

一致的骨干部分：

- Session 的上下文是临时装配的，跑完即释放。Augment Code 分类列出哪些产物跨 session 存续：对话历史和工具输出不存续，只有写入外部存储（记忆系统、规则文件、数据库、向量库）的东西才活下来。
- Bot 的持久性来自配置层，不在模型层：身份、权限、技能、使命都写在 session 之外。
- 长期 Agent 会积累记忆、越用越顺手，有大量工程实践支持。mem0 的说法是 context window 是内存，不是硬盘。

需要收紧的三处：

| 原表述 | 更准确的说法 | 原因 |
| --- | --- | --- |
| 执行完就彻底释放 | 释放的是这次运行的上下文窗口与临时环境，不是痕迹 | 写过的文件、提交的代码、改过的外部状态都会留下 |
| 不需要每次再临时通过 Context 传递 | 不需要每次手工交代 | 记忆仍要在每次开 Session 时被装载进 context window，只是这一步被自动化了 |
| 会持续积累记忆和技能 | 这是设计出来的能力上限，不是默认行为 | 未经整理的自动记忆会沉淀过期假设，反过来污染后续判断 |

业界把这件事拆成两层：memory 是跨会话的持久存储，context engineering 是每次决定把哪些装进窗口。两层都要有，缺一个就分别走向失忆和囤积。

来源：

- [Agent Memory vs. Context Engineering（Augment Code）](https://www.augmentcode.com/guides/agent-memory-vs-context-engineering)
- [Memory vs Context Window（mem0）](https://mem0.ai/library/context-engineering/context-window-is-ram-not-storage-why-most-agent-failures-happen-how-to-fix-them-in-2026)

## 推论与判断

以下是主人的判断，属于预测，不是已核验的事实：

- 马斯克的方向是对的，xAI 在全力推 Grok Bot。
- 企业应用里 Bot 会成为主流，用量大幅超过 Agent。理由是 Agent 还要靠人一次次下命令驱动，大部分时间在 standby 空转、无所事事；Bot 设定好以后长期自动运行，Token 消耗会比现在的 Agent 再上一个台阶。
- 凡是非创意类、重复执行工作的岗位职责，未来一定是 Bot 替代白领员工。
- 未来很多小公司可能真的是 OPC：少数几个人加一大堆 Bots。

## 相关事实核验：xAI Grok Bot（2026-10-12）

xAI 已发布 Grok Bot 测试版，官方定位就是「可以交办真实工作的 AI 队友」，与上述判断高度呼应：

- 每个 Bot 有自己的云端电脑，能登录你已经在用的工具，跨应用、收件箱和网站工作，包括没有干净 API 或 MCP 的平台。
- 端到端完成任务，只在需要批准时才回来找人；可以在手机和桌面之间继续同一个会话线程。
- 会记住对话、学习你的做事方式，越合作越锋利；可以跟着你走一遍流程并把它存成 routine，下次自己跑。
- 支持多个 Bot 并行，其中一个 Bot 管理其他 Bot（chief of staff 模式）；Bot 之间能互相发消息、在线程里共享上下文。
- 内部原型阶段已经在跑销售外呼、市场活动、办公运营、修 bug 等岗位。
- 目前是 beta，随订阅档位提供，企业版开放 waitlist。

来源：

- [Introducing Grok Bot（xAI 官方）](https://x.ai/news/introducing-grok-bot)
- [xAI Launches Grok Bot（Unite.AI）](https://www.unite.ai/xai-launches-grok-bot-always-on-ai-teammates-with-their-own-cloud-computers)

## 与既有笔记的关系

- [[Paseo-Bot的长期工作流与记忆管理]]：讲具体机制，即 Bot 怎么配、Team 怎么协作、Memory 怎么防过期。本篇讲概念区分，两篇互补。
- [[AI自治的三个层次]]：普通 Session 的发起权永远在人手上；Bot 加上 Routine，才第一次把发起权也交出去。
