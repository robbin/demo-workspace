# CRM 联系人文件模板与字段说明

## 标准联系人模板

```markdown
---
name: 姓名
phone: ''
email: ''
wechat: ''
location: ''              # 常驻城市；未知留空
industry: ''              # 行业；未知留空
company: ''
title: ''
relationship: ''          # 朋友 / 客户 / 投资人 / 合作伙伴 / 潜在合作伙伴 / 社群成员 / 前同事等；未知留空
source: ''                # 认识渠道
last_contact: YYYY-MM-DD  # 只填已发生的最近一次联系日期；无互动则留空 ''
status: active            # active / inactive / dormant / warm
tags:
- 标签
---

## 关于
[背景简介、核心专长与共同话题]

## 关系价值
[关系意义、共同关注或彼此可提供的支持；可附带与库内其他联系人的 [[双向链接]]]

## 商业 / 背景
[可选：影响合作判断的背景事实或内部评估；详细方案链接到 Consulting/ 等业务目录]

## 互动记录
- YYYY-MM-DD: 描述（按时间倒序，最新的在最上面）

## 近期待联系
[按需填写：为什么联系、准备聊什么；办完或失效后删除，无当前意向则不加此栏]
```

## 字段与取值约定

- 与 `CRM/Contacts.base` 对齐的核心字段：`name`、`company`、`title`、`industry`、`location`、`relationship`、`last_contact`、`status`。新建档案时务必保留全部 frontmatter 键名，未知值留空 `''`，不要省略或随意改名。
- `status` 取值：
  - `active`：常规活跃跟进中
  - `warm`：已有实质接触，当前事项暂缓但关系保持良好
  - `inactive` / `dormant`：不活跃或长期沉寂
- `tags` 约定：近期想联系的人加上 `想拜访`；其余按行业、城市或主题补充语义标签（不含空格）。
- 双向链接：提到与库内另一位联系人认识、同事、合作或引荐时，使用 `[[姓名]]` 并在对方档案中同步补充。
