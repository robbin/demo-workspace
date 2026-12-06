---
name: generate-slide
description: 当用户说“generate-slide”“做 slides”“做分享幻灯片”“制作演示稿”，或要求从笔记生成 16:9 演示文稿（HTML / PDF / 整图 PPTX）时使用。支持从主题讨论到确认 slides.md、页面制作、浏览器直接演示或一键脚本导出 PDF/PPTX。
---

# 生成分享幻灯片

面向讲述与投屏的 16:9 演示稿。独立负责内容组织与逐页设计；复用同级 `generate-document` 的无头 Chromium 渲染器进行导出与校验。开始页面设计时读 [设计与内容契约](references/design.md)；导出与排错读 [导出规范](references/export.md)。

## 1. 选择入口

| 已有材料 | 接续位置 |
| --- | --- |
| 主题、大纲、知识库旧笔记 | 先讨论受众与主线，确认 `slides.md` 逐页稿后再做页面 |
| 已确认的 `slides.md` | 直接按模板制作 `index.html` 与 `theme.css` |
| 已有 HTML/CSS | 按原风格检查、导出预览与 PDF/PPTX |
| 已有 PDF | 检查页数与画幅，按需转成整页图片 PPTX |

## 2. 从讨论到逐页稿

- 明确受众、分享目的、大致时长和引用的知识库笔记范围；不编造数据、经历或来源。
- 参考 [逐页稿模板](templates/slides.md) 编写 `slides.md`，必须写明实际上屏文案，不只写“这一页讲什么”。
- 内容大纲与逐页稿经用户确认后再进入页面制作；若用户要求直接出初稿，可先生成并在回复中标明为初稿。

## 3. 页面与工作目录

- 默认输出目录：`Outputs/YYYY-MM-DD-短标题/`（若用户指定目录则沿用）。
- 保留 `slides.md`、`index.html`、`theme.css`、按需 `assets/`，以及每轮独立的导出目录（`export-01/`、`export-02/`）。
- 默认复制 [theme.css](templates/theme.css) 的暖白、深蓝灰、青绿色主题到项目目录，参考 [index.html](templates/index.html) 的四页示例结构编写页面。
- 一页一个 `.slide`，固定 `1280×720`；每页带唯一 `data-page`，`@page` 设置为 `1280px 720px; margin: 0;`。
- 内容过密时优先精简上屏文案、拆页或换布局，不缩小正文硬塞。

## 4. 预览与导出

- 方式 A：零依赖浏览器直接放映与打印（适合未安装 `uv` 的环境）
  直接用浏览器打开 `Outputs/项目/index.html` 即可逐页浏览或全屏展示，使用「打印 → 另存为 PDF（勾选背景图形）」即可获得 16:9 PDF。
- 方式 B：一键脚本导出高清 PDF / 逐页 PNG / 整图 PPTX（需本机安装 `uv`）：

```bash
# HTML → 16:9 文字 PDF + 逐页高清图 + 总览预览（输出目录必须不存在）
uv run .agents/skills/generate-slide/scripts/export.py \
  --input Outputs/项目/index.html --out Outputs/项目/export-01

# 同时生成保真整页图片 PPTX，加 --pptx 即可
uv run .agents/skills/generate-slide/scripts/export.py \
  --input Outputs/项目/index.html --out Outputs/项目/export-02 --pptx
```

仅检查已有 PDF/PPTX 的页数与画幅：

```bash
uv run .agents/skills/generate-slide/scripts/check_file.py --input Outputs/项目/slides.pdf
```

若提示缺少 Chromium，按 `.agents/skills/generate-document/references/runtime.md` 执行一次 `playwright install chromium` 即可。

## 5. 验收与交付

1. 先看总览图 `preview/overview.png` 与关键单页，核对字号、遮挡、边距、页脚页码与投屏可读性。
2. 如生成了 PPTX，说明其为整页高清图片型 PPTX（可调页序与增删页，保留原版式不跑版，不可直接编辑图内文字）。
3. 向用户报告输出目录、页数、画幅、包含的文件类型（HTML / PDF / PPTX）以及待确认项。
