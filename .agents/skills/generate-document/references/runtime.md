# 本地 HTML 渲染环境

适用于可信本地静态 HTML/CSS 导出 PNG 或 PDF。独立无头 Chromium 不使用用户浏览器或登录态。网络和文件访问限制由脚本实施，Playwright 本身不是离线沙箱。

## 依赖

先检查 `command -v uv`，正常导出直接运行已有脚本，不重复安装。Python 依赖以本技能 `scripts/render.py` 的 PEP 723 头部为准。

缺少匹配 Chromium（`Executable doesn't exist`）时，使用导出脚本的依赖环境安装一次即可：

```bash
uv run --with-requirements .agents/skills/generate-document/scripts/render.py \
  python -m playwright install chromium
```

首次准备可能联网；缓存齐备后可用 `uv run --offline`。无需启动日常 Chrome 或配置浏览器调试端口。

Markdown 转换在已安装 Pandoc 时可直接套用 `templates/` 模板；未安装 Pandoc 时，由 Agent 直接按模板 CSS 结构生成静态 HTML 即可。PDF 的页数、文字提取和预览由脚本中的 PyMuPDF 完成。

## 共享渲染 Python 接口

`scripts/render.py` 提供 `RENDER_API_VERSION = 1` 与 `render(args, *, page_check=None, pdf_viewport=None)`，供 generate-slide 等本地生成器复用同一个隔离浏览器，不是另一个 CLI 模式。

- `args` 含 `input`、`out`、`mode`、`width`、`max_height`、`allow_image_only`，含义与现有 CLI 相同。
- `page_check(page)` 在资源加载与字体等待完成后、输出前执行；同步检查页面，失败抛异常，返回 JSON 可序列化值写入 `metrics.page_check`。
- `pdf_viewport` 仅设置 PDF 模式检查 DOM 所用 `{width, height}`，实际纸张仍由 CSS `@page` 决定；不传时保持原默认值。
- 成功返回与 `render-report.json` 相同的字典；不传新增参数时，已有文档/长图行为不变。改变该契约时须升级版本并运行两个技能的测试。

## 排除故障

- 外部请求、缺资源或禁止访问：把已授权素材置于 HTML 所在项目目录，使用相对路径，不放开网络绕过检查。
- 页面脚本不支持；图表、公式先生成本地 SVG/图片或静态 HTML。禁用脚本不代表任意 HTML 安全。
- 无文字页面如果包含可见 CSS 背景图，也可导出；PDF 仍需显式 --allow-image-only，真正没有内容的文档仍会拒绝。缺失背景资源不会因该参数而放行。
- 字体先检查本机是否存在及其授权；`document.fonts.ready` 不保证覆盖全部字形。可使用项目内字体文件。
- 尺寸或溢出：修 CSS，不裁掉正文。PDF 的 DOM 检查仅能提示，分页后的视觉问题须看预览。
- 输出目录已存在：换新目录。失败时删除仅由本次调用独占创建的未完成目录，不触碰源文件或其他输出。
