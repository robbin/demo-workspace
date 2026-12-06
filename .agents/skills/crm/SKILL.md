---
name: crm
description: 当用户查询联系人、规划出差拜访、新增或更新人脉互动记录，或询问“最近该联系谁”“去某城市可以约谁”时使用。
---

# CRM — 个人联系人管理（教学示范版）

## 路径与结构

联系人档案存放在 `CRM/Contacts/` 下，每人一个 Markdown 文件（如 `CRM/Contacts/吴晓燕.md`），由 `CRM/Contacts.base` 提供表格视图。

## 标准字段（YAML Frontmatter）

- `name`：姓名
- `company`：公司或组织
- `title`：职位
- `industry`：行业
- `location`：常驻城市
- `relationship`：关系类型（朋友 / 客户 / 投资人 / 合作伙伴 / 社群成员 / 前同事等）
- `source`：认识渠道
- `last_contact`：最近一次真实联系日期（`YYYY-MM-DD`）
- `status`：状态（`active` / `inactive` / `dormant`）
- `tags`：语义标签；近期想联系的人打上 `想拜访` 标签

## 执行规则

1. 操作前必须先检索并读取对应联系人文件，严禁凭记忆回答。
2. 出差查人脉：按目标城市（`location`）筛选，结合 `relationship`、`last_contact` 和 `想拜访` 标签排出优先级，并检查人物之间的 `[[双向链接]]`，给出合理的组局建议。
3. 更新互动记录：只把已经真实发生的联系写入「## 互动记录」并更新 `last_contact`；尚未发生的约见意向写入「## 近期待联系」或加 `想拜访` 标签，已确定的约见任务同步到 `LifeOS/Reminders/tasks.md`。
4. 新增或批量修改前先列出变更计划，经确认后写入；涉及双方关系时补齐双向链接。
