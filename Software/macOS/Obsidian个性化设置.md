---
title: Obsidian 个性化设置
type: note
tags: [macOS, 工具]
---

# Obsidian 个性化设置

 workspace 同步方案见：

1. 设定保存附件的目录 `assets`
2. 修改到深色模式
3. 加载修改过的 CSS
4. 安装 DataView

## Web Clipper 图片本地化

这是一个很好用的小技巧，尤其适合把 Obsidian 当作 LLM 可读知识库时使用。

### 设置方法

1. 在 **Obsidian → 设置 → 文件与链接** 中，将 **附件文件夹路径** 设置为一个固定目录，例如：`assets`
2. 在 **Obsidian → 设置 → 快捷键** 中，搜索 `Download`
3. 找到 **为当前文件下载附件**
4. 给它绑定一个快捷键，例如：`Ctrl+Shift+D`
5. 用 Web Clipper 剪辑文章后，按一下这个快捷键，就可以把文章里的图片下载到本地

### 这样做的好处

- 图片不会只依赖外部 URL，失效风险更低
- 本地知识库更完整，便于归档和同步
- LLM 后续可以直接读取和引用本地图片，而不是依赖网页链接