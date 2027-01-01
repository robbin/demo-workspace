---
name: lint
description: 仅当用户明确要求执行“lint”“知识库健康检查”“Vault 健康检查”，或审计孤立页面（orphan pages）、过时内容（stale content）、异常 frontmatter（broken frontmatter）与缺失交叉引用（missing cross-references）时使用。不用于泛化的“检查”请求。
---

# Lint - 知识库健康检查

> 核心原则：只报告，不自动修改。所有修复操作必须等用户批准。

## 第零步：确定检查范围

| 用户输入 | 检查范围 |
| --- | --- |
| `/skill:lint Knowledge/`（或 `/lint Knowledge/` 等路径） | 只检查指定内容目录 |
| `/skill:lint all`（或 `/lint all`） | 当前 Vault 的全部内容根目录，见下方范围 |
| `/skill:lint`（无参数） | 先询问要检查哪个目录 |

`lint all` 包含：根目录 `个人定位与原则.md`、`Knowledge/`、`Software/`、`LifeOS/`、`Writing/`、`Consulting/`、`CRM/` 和 `Notes/`。

永远排除：所有以 `.` 开头的隐藏目录与隐藏文件（如 `.agents/`、`.obsidian/`、`.git/`、`.stversions/`、`.trash/`、`.stfolder/`）、`node_modules/`、`Outputs/`、`Templates/` 及任何嵌套的同类运行配置目录。

默认不检查：所有 `Archive/` 内容；仅当用户显式指定 Archive 路径时才只读检查。`Notes/News/` 是新闻与热点源，不纳入常规 Notes backlog。

## 各目录健康标准

| 目录 | 重点 | 孤立页面是否算问题 |
| --- | --- | --- |
| `Knowledge/`、`Writing/Framework/`、`Writing/Playbook/` | 交叉引用与概念重复 | 是 |
| `Consulting/Business/`、`Consulting/Training/` | 方法论、服务材料的关联与时效 | 是 |
| `Consulting/Customers/`、`Writing/Articles/`、`Writing/Videos/`、`Writing/Topics/` | 项目完整性、语义时效与适用模板；`Writing/Videos/` 按该目录 README 的 workflow 及现有稿件选择完整或轻量模板，不把轻量项目缺 `01` 判错；不把原始素材缺少 frontmatter 当错误 | 否 |
| `Software/macOS/`、`Software/Practice/` | 软件配置、AI 工具链、开发与产品实践的适用环境、版本和时效 | 否 |
| `LifeOS/`（含 `LifeOS/Reminders/`、`LifeOS/Notes/`）、`CRM/` | 时效、关键字段与前后矛盾 | 否 |
| `Notes/Inbox/`、`Notes/Clippings/`、`Notes/Conversation/` | 未处理 backlog（子目录不存在时静默跳过） | 不适用 |

## 五项检查

### 1. 文件名与 tag 规范

- 文件名不得含空格；常规笔记使用连字符 `-`（`Writing/Videos/` 下按 `Writing/Videos/README.md` 约定的编号下划线稿件如 `00_素材与思路.md` 豁免）。
- YAML tag 为非空字符串，只含字母（含中文）、数字、`-`、`_`、`/`；不含空格，纯数字加语义前缀（如 `year-2026`）。
- 对不要求 frontmatter 的原始素材、项目过程稿与发布物料，不把“没有 tag”当错误。

报告：

```text
### 文件名与 tag 规范（N 个问题）
| 文件 | 问题类型 | 当前值 | 建议修正 |
```

### 2. 孤立页面与 backlog

- 对“孤立页面算问题”的目录：以整个 Vault 内的链接为准；统计时必须识别 `[[页面]]`、`[[路径/页面]]`、`[[页面|别名]]`、`[[页面#标题]]` 与 `![[页面]]`。只报告值得建立强关联的孤立知识页。
- 不把工具备忘、项目交付物、素材、联系人页或 Notes 输入当作孤立问题。
- 对 `Notes/` 报告 backlog 数量、最早日期和建议分发方向，不检查孤立链接。

### 3. 过时内容

将超过 90 天未修改的 Markdown 作为“建议复核”候选；文件修改时间不等于内容已经失效。按目录判断语义：

- 投资、工具配置、咨询服务、运营规范：标注“建议核验当前有效性”；
- 读书笔记、心法与历史复盘：仅标注“长期未更新”，不默认是问题；
- 客户项目与 Archive：不以修改时间判定过时。

### 4. 缺失交叉引用

按实际内容根目录分组，读取标题和首段后，只报告强关联文件对：内容互补、理论与实践配对、服务与交付配对、方法论与案例配对。项目文件、联系人记录与 Archive 不强制双向建链。

### 5. frontmatter 结构

对本次范围内的显式文件或内容目录运行只读检测脚本。全量检查先检查根目录 `个人定位与原则.md`，再逐个检查业务目录，不能对 `.` 粗暴递归；其他范围只传入用户指定目标。路径无效或参数不支持时应报错，不能把失败计为检查通过。

```bash
uv run .agents/skills/lint/scripts/frontmatter-check.py 个人定位与原则.md
uv run .agents/skills/lint/scripts/frontmatter-check.py [目标文件或目录] [其他目标...]
# 默认排除 Archive 与隐藏运行目录；显式检查 Archive 时追加 --include-archive
```

（脚本头部已声明依赖，`uv run` 会自动准备 `pyyaml`。若本机未安装 `uv` 但有 `python3` 与 `pyyaml`，可直接运行 `python3 .agents/skills/lint/scripts/frontmatter-check.py ...`。）

检测：疑似重复元数据、空块、未闭合块、根类型异常、YAML 解析错误（包括 `key: -`），以及 `tags` 的空值、空列表项和空字符串；缺少 tags 或空列表 `tags: []` 不由结构检查判错，其他字段的合法 null 不报错。tag 字符、类型与纯数字等完整规范仍由第一项检查负责。

正文开头的普通 Markdown 分隔线不算双 frontmatter；只有其包围的第二段能解析为非空 YAML 映射时，才提示“疑似重复元数据”，由人工核对，不预设第一块是占位，也不自动修复。

## 汇总报告

```text
## Lint 报告汇总（目录名）
| 检查项 | 数量 | 严重程度 |
| --- | --- | --- |
| 文件名与 tag 规范 | X | ⚠️ / ✅ |
| 孤立页面 / Notes backlog | Y | ⚠️ / ✅ |
| 过时内容 | Z | ⚠️ / ✅ |
| 缺失交叉引用 | W | ⚠️ / ✅ |
| frontmatter 结构 | V | ⚠️ / ✅ |

需要我修复哪些问题？
```

修复时仅处理用户批准的项目；Archive 永远不修改。

## 红线

- 禁止检查过程中修改文件。
- 禁止把运行配置、版本备份或隐藏工具目录纳入 Vault 内容检查。
- 禁止把 `Notes/News/` 当作待分发 backlog。
- 禁止把项目交付物、工具备忘、联系人页或 Archive 的孤立状态列为问题。
