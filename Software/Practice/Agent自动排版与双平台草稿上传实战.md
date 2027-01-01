---
title: Agent自动排版与双平台草稿上传实战
tags:
  - AI-Agent
  - OPC
  - 营销运营
  - 内容工作流
  - 微信公众号
  - Substack
created: 2026-10-14
updated: 2026-10-14
status: 双平台草稿链路已实测-课程素材待改编
source:
  - https://github.com/caol64/wenyan-cli
  - https://github.com/caol64/wenyan-core
  - https://github.com/ma2za/python-substack
  - https://developers.weixin.qq.com/doc/service/api/draftbox/draftmanage/api_draft_add
---

# Agent自动排版与双平台草稿上传实战

> 说明：本篇是作者真实生产环境的进阶案例复盘，用于展示「本地创作 + 脚本封装 + 平台草稿 API」的完整架构思路。本示范工作区的 `.agents/skills/create-article/` 仅包含本地创作与发布物料生成，不包含文中提及的微信／Substack 自动上传脚本与私密凭据配置。

## 一、这个案例解决什么问题

这是一套已经在本人账号上跑通的内容运营工作流：文章在本地确认后，由Agent读取同一份Markdown正文和发布物料，分别完成微信公众号排版、Substack格式转换、封面上传和草稿创建，最后由人预览并正式发布。

它解决的不是“AI能不能写文章”，而是文章写好之后反复复制、排版、选图、填写字段的执行成本。

原来的公众号流程：

```text
本地文章 → 复制到MDNice → 排版 → 复制到公众号
        → 填标题和摘要 → 上传封面 → 插入正文图片 → 填阅读原文
        → 预览 → 发布
```

现在的流程：

```text
确认一份正文＋标题摘要＋两份平台封面
                  ↓
明确授权：“两个平台都上传草稿”
                  ↓
             Agent检查材料
                  ↓
       ┌──────────┴──────────┐
       ↓                     ↓
文颜排版＋微信官方API    python-substack＋现有登录态
       ↓                     ↓
微信公众号草稿箱         Substack未发布草稿
       └──────────┬──────────┘
                  ↓
       分别回读、记录结果、检查显示
                  ↓
        人工预览、决定发布与邮件发送
```

说一句“两个平台都上传草稿”，Agent分别执行两条命令并记录结果。

这个案例适合用于OPC（一人公司）的营销运营课程：一个人负责判断、表达和最终发布，把重复的排版与搬运交给Agent。

## 二、先分清三层：Agent、开源项目、自写脚本

| 层次 | 负责什么 | 本次实现 |
|---|---|---|
| Agent与Skill | 理解请求、读取确认材料、选择平台、执行命令、检查结果、维护记录 | `create-article` |
| 开源工具 | 解决已有的格式转换或平台接入能力 | 文颜、python-substack |
| 自写封装 | 固定输入输出、管理凭据、限制权限、防重复、回读校验 | 三个上传脚本及测试 |

关键区别：当前公众号链路只使用文颜的排版能力，微信接口调用由我们自己的Python程序完成。不是直接执行文颜的`publish`命令，也没有部署文颜Server或MCP。

文颜本身支持上传草稿，但现成能力不等于必须整体照搬。这里选择复用排版器，把凭据、接口白名单、任务记录和失败处理放在自己的小封装中。

Substack链路则实际调用`python-substack`库的建稿能力，并在它的HTTP会话外增加限制。我们没有把整个上游仓库复制进Skill。

### 当前版本与位置

| 组件 | 本次使用方式 |
|---|---|
| 文颜CLI | npm包`@wenyan-md/cli@2.0.12`，安装于`~/.local/share/friday-wechat/` |
| 文颜依赖 | 由该目录的`package-lock.json`锁定；`@xmldom/xmldom`覆盖为`0.9.12` |
| python-substack | `python-substack==0.10.0`，由`uv run`准备隔离缓存环境 |
| WebSocket客户端 | `websocket-client==1.9.0`，用于读取现有Chrome的CDP响应 |
| 微信本地入口 | `.agents/skills/create-article/scripts/wechat_upload.py` |
| 微信远端程序源文件 | `.agents/skills/create-article/scripts/wechat_draft_remote.py` |
| Substack入口 | `.agents/skills/create-article/scripts/substack_upload.py` |

以上版本已实测，升级后运行回归测试。

## 三、共同输入：一份正文，两套平台包装

文章项目结构：

```text
Writing/Articles/YYYY-MM-DD-文章主题/
├── 00-口述与素材.md
├── 01-文章.md
├── 02-发布物料.md
└── assets/
    ├── cover-substack-主题-1024x576.png
    └── cover-wechat-主题-900x383.png
```

- 00：原始输入、确认范围、待核事项、上传任务与结果。
- 01：唯一正文来源，不为公众号和Substack维护两份内容。
- 02：最终标题、摘要、封面选择、平台状态及其他发布物料。
- assets：已确认的封面成品；不把母图或旧候选当作当前封面。

Substack脚本会解析项目文件，微信入口则由Agent把已确认的标题、摘要、封面路径明确传为参数。不能把“推荐标题”当成“最终标题”，也不能凭文件修改时间猜选封面。

### 平台字段对应

| 输入 | 微信公众号 | Substack |
|---|---|---|
| 最终标题 | 标题 | 标题 |
| 已确认摘要 | 摘要字段 | 副标题 |
| 平台封面 | 设置公众号封面，并在正文最前面插入同图 | 作为正文首图；不另外设置分享预览封面 |
| 01正文 | 文颜转换成带内联样式的HTML | 库转换成Substack文档结构 |
| 原文链接 | 默认`https://fankai.me` | 不适用 |

封面在运行时插入，不把图片标记写回01。摘要也不额外重复插入正文。公众号“阅读原文”当前指向个人网站首页，不要求某篇Substack文章已经公开发布。

文章确认后，明确指定上传平台；待核事项保留在00中，发布前处理。

## 四、公众号链路：文颜排版＋微信API

### 接入准备

1. 本机安装Node、uv和文颜CLI。文颜负责把Markdown转换成带样式的HTML，当前使用`default`主题。
2. 在微信开发者平台取得公众号AppID、AppSecret，将VPS公网出口IP加入API白名单。
3. 在macOS“钥匙串访问”→“登录”中新建密码项目：

   | 字段 | 填写内容 |
   |---|---|
   | 项目名称 | `friday.wechat` |
   | 账户名称 | 公众号AppID |
   | 密码 | 公众号AppSecret |

4. 将`wechat_draft_remote.py`部署到VPS的`/opt/friday-wechat/upload.py`，并配置本地脚本的SSH目标。VPS只需Python 3，任务记录保存在`/var/lib/friday-wechat/`。

使用VPS是为了固定微信API的出口IP，不需要常驻服务或新增公网端口。凭据运行时从钥匙串读取，经SSH传入VPS内存。

### 执行流程

```text
本地正文 → 文颜排版 → SSH传给VPS
→ 获取微信令牌 → 上传封面和正文首图 → 创建草稿 → 回读校验
```

同一张图分别作为公众号封面和正文首图上传。草稿自动填好标题、摘要、完整正文及“阅读原文”链接`https://fankai.me`；本地01保持不变。作者留空，原创和赞赏在后台设置。

### 使用命令

从Workspace根目录运行：

```bash
uv run .agents/skills/create-article/scripts/wechat_upload.py \
  --file Writing/Articles/YYYY-MM-DD-文章主题/01-文章.md \
  --cover Writing/Articles/YYYY-MM-DD-文章主题/assets/cover-wechat-主题-900x383.png \
  --title '已确认标题' \
  --digest '已确认摘要' \
  --job-id 'article-YYYYMMDD-topic'
```

默认只做本地检查；确认上传后追加`--upload --confirmed`。`job-id`按文章固定，用于防重复。成功后记录草稿`media_id`，在公众号草稿箱预览。

## 五、Substack链路：Python库＋Chrome登录态

### 接入准备

1. 在指定Chrome中登录Substack，开放仅限本机的CDP端点`http://127.0.0.1:9222`。
2. 本机安装uv，将脚本中的出版物地址设为自己的域名；本案例为`https://fankai.me`。
3. 脚本已声明`python-substack==0.10.0`和`websocket-client==1.9.0`，`uv run`自动准备依赖环境，无需全局安装。

`python-substack`通过非官方接口建稿，接口变化时可能需要适配。脚本从现有Chrome读取登录态，Cookie只在内存中使用。

### 执行流程

```text
读取确认物料 → 检查已有草稿 → 获取Chrome登录态
→ 组合“首图＋正文” → 创建草稿 → 回读校验 → 返回编辑链接
```

标题对应草稿标题，摘要对应副标题。正文转换和首图上传由库完成，本地01保持不变。调用时将`prepublish`、`publish`、`send`、`share_automatically`均设为`False`。

### 使用命令

```bash
uv run .agents/skills/create-article/scripts/substack_upload.py \
  Writing/Articles/YYYY-MM-DD-文章主题/
```

默认只做本地检查；确认上传后追加`--upload --confirmed`。多个封面版本时，用`--cover assets/已确认封面.png`明确选择。

成功后返回草稿ID和编辑链接，并写入00／02。打开编辑页检查首图与正文；slug、分享封面及正式发布时是否发送邮件，在网页确认。

## 六、验收、防重复与故障处理

### 6.1 三层验收

| 层次 | 检查内容 |
|---|---|
| 本地检查 | 材料明确、文件有效、输入符合要求 |
| 接口回读 | 草稿已存在，字段、正文、图片引用正确 |
| 界面预览 | 图片加载、版式、裁切与手机阅读体验 |

代码中的`verified`表示接口回读通过，接下来查看平台预览。

### 6.2 防重复比自动重试重要

典型危险场景：平台已经创建草稿，但客户端没收到响应。如果直接重跑，就可能再建一篇。

本次处理：

- Substack：项目锁、00持久记录、远端同名草稿检查。
- 微信：远端锁、同账号固定`job-id`、持久任务记录。
- 创建得到ID后立即保存，再做其他检查。
- 发生超时或回读差异时保留状态，先查后台，不直接再建。
- 两个平台分别记账，一边成功不代表另一边成功；不能将两边全部重跑作为恢复方式。

微信脚本不会识别所有人工创建的同名草稿，换`job-id`也会绕开原来的记录，所以Agent仍需检查项目历史。Substack同名检查无法识别已经在远端改名的草稿，同样不能替代本地记录。

### 6.3 本次遇到的真实问题

| 问题 | 处理与可复用经验 |
|---|---|
| Substack草稿列表`limit=100`返回400 | 改为`filter="draft"`、每页25项，设置检查上限；不是所有看似合理的分页参数都可用 |
| 标题后的“（推荐）”可能被误上传 | 要求明确最终标题，并拒绝约定的内部标签；不静默改写正常标题 |
| 空副标题可能回读为`null` | 对空值进行有限归一，避免已成功建稿却误报失败 |
| 微信移除文颜根节点`id` | 只忽略已确认的无损差异，不因此重建草稿 |
| 微信把图片`src`改为`data-src`、HTTP改为HTTPS、尺寸路径0改为640 | 校验时归一已观察到的规则，同时保留图片身份、正文与样式校验 |
| 对已有微信草稿补链接后，图片标签变为自闭合写法 | 一次性复核确认只是序列化差异；没有再次创建草稿 |
| Cookie直接以字符串传给库可能失去域范围限制 | 自建有域作用域的会话，并检查每次请求与重定向 |
| 原始异常可能包含响应体、请求地址或凭据 | 输出受控状态与安全错误信息，不把原始异常倾倒到聊天 |

## 七、实测结果与当前边界

### 已完成的验证

2026-10-14，先分别建立测试草稿，再将实际文章《中文互联网的好内容，都去哪儿了？》上传到两个平台。

- Substack：标题、副标题、首图与正文接口回读通过，现有Chrome网页验收完成。
- 公众号：标题、摘要、封面、正文首图与完整排版HTML接口回读通过；后续补入网站首页作为阅读原文。
- 公众号凭据迁移到登录钥匙串后，已实际验证取得令牌及草稿只读查询。
- 本地01正文保持不变；测试和实际上传未调用正式发布、群发或邮件发送接口。
- 最近一轮离线回归共54项通过：Substack 37项、微信远端12项、钥匙串读取5项。
- 公众号后台／手机预览待确认。

项目依据：[[Writing/Articles/2026-10-14-我每天看的三个内容平台/00-口述与素材|实际文章的确认与上传记录]]、[[Writing/Articles/2026-10-14-我每天看的三个内容平台/02-发布物料|双平台物料与状态]]。

离线回归命令，不连接平台或创建草稿：

```bash
uv run --with python-substack==0.10.0 --with websocket-client==1.9.0 \
  python -B -m unittest discover \
  -s .agents/skills/create-article/scripts/tests -v
```

### 当前功能范围

- 没有全自动发布、群发、定时发布或跨平台自动回滚。
- 当前处理普通Markdown正文和一张首图，其他正文图片、复杂HTML、公式和图表暂未接入。
- 不自动更新已有草稿，更不覆盖后台手改；补原文链接是单独授权的一次性操作。
- 没有自动配置公众号原创、赞赏或Substack分享封面。
- 没有全自动凭据续期、无人值守钥匙串解锁或多账号管理。
- Substack依赖非官方接口与登录态，维护成本和稳定性不能与微信官方接口等同。
- 文颜已修补一个已知高危依赖版本，仍有间接依赖审计提示；目前只处理自己的可信稿件。

### 课程化前应处理的差异

微信脚本的标题上限为64字，查询到的官方文档为32字，课程前需统一。本案例标题短于32字，已上传成功。

当前脚本接受的封面格式与大小：公众号为1MiB以内PNG，Substack为20MiB以内PNG。

## 八、实现入口与参考资料

### Workspace现行实现

- 技能入口：`.agents/skills/create-article/SKILL.md`。
- 微信操作规则：`.agents/skills/create-article/references/wechat-upload.md`。
- Substack操作规则：`.agents/skills/create-article/references/substack-upload.md`。
- 源码与回归测试：`.agents/skills/create-article/scripts/`、其下`tests/`。
- 关联方法：[[Software/Practice/Agent与Bot的本质区别]]。本案例用Agent协调任务，但没有因此部署微信消息Bot。

### 外部来源

- [文颜CLI](https://github.com/caol64/wenyan-cli)：命令行排版、主题及上游发布能力。
- [文颜Core](https://github.com/caol64/wenyan-core)：底层渲染与接入库。
- [文颜微信公众号参数说明](https://github.com/caol64/wenyan-core/blob/main/docs/wechat.md)：作者、摘要、原文链接等上游字段。
- [python-substack](https://github.com/ma2za/python-substack)：本次Substack接入所用第三方库。
- [微信官方新增草稿接口](https://developers.weixin.qq.com/doc/service/api/draftbox/draftmanage/api_draft_add)：建稿字段与权限说明。
- [微信官方更新草稿接口](https://developers.weixin.qq.com/doc/service/api/draftbox/draftmanage/api_draft_update)：仅供明确授权的维护操作参考，不表示现有上传命令支持覆盖。
- [Apple钥匙串访问授权说明](https://support.apple.com/en-euro/guide/keychain-access/kyca1243/mac)：一次允许、始终允许与拒绝的区别。

