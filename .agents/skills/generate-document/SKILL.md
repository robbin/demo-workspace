---
name: generate-document
description: 当用户要求将文字、Markdown 或 HTML 排版为手机长图、便签 PNG、书籍 PDF、报告、提案或报价 PDF，或说 generate-document 时使用。提供淡雅便签、书籍、商务三套模板，默认生成可直接用浏览器打开和打印的静态 HTML；本机安装 uv 与无头 Chromium 时支持一键导出高质量 PNG/PDF。16:9 分享幻灯片交 generate-slide。
---

# 生成文档

将已确认内容排版为美观的静态 HTML、手机长图 PNG 或可搜索文字的 PDF。默认忠实保留原文，不自动摘要、翻译、润色或添加署名与联系方式。

## 1. 选择样式与输出

| 请求 | 模板 | 输出与规范 |
| --- | --- | --- |
| 手机长图、便签分享 | `templates/long-image.html` | 浅暖白便签风格，深灰文字；PNG，见 [图片规范](references/image.md) |
| 书籍、长文章 | `templates/book.html` | A4、宋体、章节分页；PDF，见 [PDF 规范](references/pdf.md) |
| 报告、提案、报价 | `templates/business.html` | A4、深蓝封头、分类标签、章节标识与表格；PDF，见 [PDF 规范](references/pdf.md) |
| 自定义 HTML/CSS | 不套模板 | 按用途选择 PNG 或 PDF |
| 16:9 分享幻灯片 | 转交 `generate-slide` | 逐页内容策划、16:9 固定画幅检查与 PDF/PPTX 导出 |

## 2. 准备项目与生成 HTML

- 默认输出目录：`Outputs/YYYY-MM-DD-短标题/`（若已有指定项目目录则沿用该目录），保留原文 `source.md`、`index.html` 与导出目录。
- 默认不覆盖已有文件或旧版本导出目录，重做时使用新目录（如 `export-02`）。
- 两种生成 `index.html` 的方式（优先检查 `command -v pandoc`）：
  1. 已安装 Pandoc（推荐）：直接套用本技能 `templates/` 下的 Pandoc 模板生成 `index.html`：
     ```bash
     pandoc Outputs/项目/source.md --from=markdown --to=html5 --standalone \
       --template=".agents/skills/generate-document/templates/business.html" \
       --metadata title="文档标题" > Outputs/项目/index.html
     ```
  2. 未安装 Pandoc（零依赖兜底）：直接参考 `templates/` 中对应模板的 HTML 与 CSS 结构，将原文转换为自包含的静态 `Outputs/项目/index.html`（确保替换掉 `$body$` 等模板占位符，并把 Obsidian 双链转换为普通文本）。

## 3. 导出成品

- 方式 A：零依赖浏览器查看与打印（适合未安装 `uv` 的环境）
  直接在浏览器打开 `Outputs/项目/index.html`，即可预览效果并使用浏览器的「打印 → 另存为 PDF」导出文档。
- 方式 B：一键脚本导出高清 PNG / PDF（需本机安装 `uv`，脚本自动启动独立无头 Chromium，不连接日常 Chrome）：

```bash
# 手机长图：宽 1080，默认高度上限 16000
uv run .agents/skills/generate-document/scripts/render.py \
  --input Outputs/项目/index.html --mode png --out Outputs/项目/export-01

# PDF：默认 A4，附带逐页缩略预览
uv run .agents/skills/generate-document/scripts/render.py \
  --input Outputs/项目/index.html --mode pdf --out Outputs/项目/export-01
```

`--out` 目录必须不存在；导出成功后会生成 `document.png` 或 `document.pdf`、预览图及 `render-report.json`。若提示缺少 Chromium 或需排查环境问题，读取 [运行环境](references/runtime.md)。

## 4. 验收与交付

1. 检查原文完整性、标题层级、字体、图片、表格与横向溢出。
2. 导出 PNG/PDF 后检查预览图与页数，发现断页或溢出时修改源 HTML/CSS 并输出到新目录，不靠缩小正文硬塞。
3. 向用户报告输出路径、模板类型、尺寸或页数，以及仍需手动确认的细节。
