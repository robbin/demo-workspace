# 导出、检查与排错

## 只读检查

`uv run .agents/skills/generate-slide/scripts/check_file.py --input Outputs/项目/slides.pdf` 也支持 PPTX，输出 JSON 到标准输出，不写文件。PDF 报实际页数、每页尺寸/旋转/文字量和目标比例问题；非 16:9、混合尺寸仍能完成报告。PPTX 报画幅、页数、形状数、是否单张全页图及是否有备注，不替代实际播放检查。可用 `--size WIDTH HEIGHT` 指定比较的目标比例。

## 脚本接口

`scripts/export.py` 接受可信本地 `.html`、`.htm` 或 `.pdf`，`--out` 必须不存在，含符号链接同名目录也拒绝。发生失败只清理本次独占创建的输出目录，不改源文件。

| 参数 | 默认/行为 |
|---|---|
| `--input` | 必填，项目内静态 HTML 或已有 PDF |
| `--out` | 必填，每轮新目录 |
| `--size WIDTH HEIGHT` | 默认 `1280 720`；明确要其他画幅时同时调整 HTML/CSS，不自动重排 |
| `--pixels` | 逐页 PNG 宽度默认 2560；可选 1920；接受 640—3840，像素高不得超过 4096；允许栅格化在每个轴上最多 1px 的取整误差 |
| `--pptx` | 按需同时打包纯整页图片 PPTX |
| `--notes-json` | 仅搭配 --pptx；UTF-8 JSON 字符串数组，每页一项，顺序一致；null/非数组/非字符串项均报错，CRLF/CR 规范为 LF，不修改源文件 |
| `--allow-image-only` | 仅有意将无可提取文字的 HTML 导出 PDF 时使用；包括可见的 CSS 背景图页面；真正空文档仍拒绝，不是绕过漏字检查 |

已有 HTML 必须有与画布一致的 `@page { size: 1280px 720px; margin: 0; }`（其他尺寸按目标替换）。`--size` 不会自动注入打印规则；缺失时共享渲染器会回退 A4，本技能将以明确提示拒绝，不静默改源文件。HTML 输出的实际 PDF 页尺寸还须等于 CSS 像素尺寸 × 0.75pt。

导出前按实际页名/页序解析当前打印媒体生效的 @page margin，处理普通规则覆盖、选择器优先级、!important、变量与 calc，而非遇到任意非零声明就拒绝。支持普通 @media、@supports、@import，以及命名页、:first、:left、:right。无法可靠推断的页规则（如 @layer 中的 @page、强制左右页插空白、纵向 writing-mode）明确拒绝并提示简化，不擅自覆盖原规则。检查用的隔离样式探针在输出前移除，不改变成品。

已有图片 PDF 可直接转换，会报告无文字；不做 OCR。加密 PDF 要求提供已解锁副本，不接收密码参数，不把密钥写入命令或文件。最多 500 页；一份文稿必须统一实际页尺寸和比例，比例比较有浮点容差，不接受混排横竖页。PDF 的现有旋转以显示后的页面尺寸处理。

PPTX 画幅宽 13⅓ 英寸，高度根据比例计算，默认 7.5 英寸。每页只有一张铺满图片；制作前核对图片比例，不以拉伸纠正画幅错误。PNG 在 PPTX 中保持原始内嵌字节，脚本逐页检查哈希。

## 输出结构

```text
export-01/
  slides.pdf
  slides.pptx                 仅 --pptx 时
  pages/001.png ...           高清逐页图片
  preview/overview.png        每张总览最多 12 页
  preview/overview-02.png ... 大页数自动分组
  render-report.json
  document-render/           仅 HTML 输入，共享渲染器报告与检查副本
```

PDF 是所有图片的画面来源，HTML 打印使用 print media。PDF input 原样复制；不会被重新压缩或去掉链接。但生成的 PNG/PPTX 不携带 PDF 链接、交互或文字层。

默认 2560×1440 对应约 192 DPI（PDF 页面为 960×540pt），1080p 对应约 144 DPI。不要用 900px 的文档缩略图包装最终 PPTX。文件体积取决于内容，不能假定整图 PPTX 必然膨胀某个倍数。

## 自动检查的边界

HTML 检查包括：有效打印页边距、画布宽高、页标识重复/嵌套、元素或文字越出画布、祖先容器造成的裁切、显式裁切/滚动、横向溢出、文字侵入页脚、slide 外可见文字。区分实际裁切的内部容器与传播到浏览器视口的根元素/正文 overflow，后者不按屏幕高度误拦正常分页；复杂祖先遮罩/裁切变换无法可靠检查时明确拒绝。隐藏父节点内的文字不计入小字号检查。正文小于 20 CSS px 给出元素位置与文字片段提醒；页眉/页脚、label、note、small、步骤序号、表头及显式 data-role="annotation" 不计入正文，不把它当投影可读性的保证。

PDF 检查包括：页数与 HTML 页数一致、页面比例及统一尺寸、逐页 DOM 文字字符未丢失。字符比较规范化空白和 Unicode 常见兼容形式，按字符次数核对，不强制 PDF 阅读顺序等于 DOM 顺序；这不是语义比对。

不自动证明：字体覆盖所有字形、所有元素互不遮挡、背景与文字对比合适、图片内文字可读、与逐页稿的观点一致。程序检查后必须看总览和必要的逐页细节。

仅 PDF 输入没有 DOM/source 检查，不能判断输入文件原本就有的缺字、裁切。需要用户原文才能做完整内容核对。

PPTX 检查包括：可重新读取、页数/画幅、每页一张图、图像位置/尺寸、图像字节及页序、显式备注一致。`notes_requested` 表示显式提供备注数组；`notes_included` 与 `notes_pages` 表示实际写入备注的情况，全空数组不会报告已包含备注。warnings 统一为字符串列表。报告中 `application_visual_review: required` 不会因结构检查而自动清除。实际打开检查可另存工作目录验收记录，说明软件、页数、方法和限制。

## 常见失败

- `outside slide`、`overflow`、`text overlaps footer`：检查错误中的页码与元素，修源页面。不能裁掉、缩字或删掉检查。
- `PDF missing HTML characters`：核对字体字形、打印 CSS 是否漏文、特殊字符编码；修复后导出。不要直接放宽成允许丢字。
- 页数不一致：检查 @page、页边距、页面 break 规则和 slide 外内容。
- 比例/尺寸不符：先确认目标格式；不把 A4 PDF 无提示拉伸成 16:9。
- 资源丢失/网络访问：将有权使用的资源放进项目，修相对路径，不放开联网。
- Chromium 缺失：按 `.agents/skills/generate-document/references/runtime.md` 的方法，使用 `export.py` 或 `render.py` 的依赖安装环境；不连接用户 Chrome。
- 输出目录已存在：使用新版本；不要自动删除旧文件。
- PowerPoint/WPS 无法打开或没有可用软件：不要声称已验收兼容性，保留 PDF，报告 PPTX 应用验收待完成。

## 交付说明

导出完成后，将 `Outputs/项目/export-xx/` 下的 `slides.pdf`、总览图 `preview/overview.png` 以及按需生成的 `slides.pptx` 路径清晰报告给用户即可。每轮修订请输出到新的 `export-xx` 目录，不覆盖旧版产物。
