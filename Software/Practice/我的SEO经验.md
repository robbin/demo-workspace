---
title: 我的SEO经验
type: note
tags: [AI工作流, 工程实践]
---

# 我的 SEO 经验

## SEO 核心要点

1. 页面的 `title`、`meta description` 很重要
2. 良好的页面结构（主体内容尽量靠前）
3. 良好的站内导航和网站内链关系
4. 网站访问速度快，页面 gzip 压缩，体积不要太大
5. URL 结构设计好，使用 Friendly URL
6. 合理做相关文章推荐，堆积关键词密度
7. 追求原创内容
8. REST 风格，避免同一个网页资源拥有多个 URL 地址
9. 避免页面 title 重复，保证整个网站每个网页都有唯一的 title

## 基本规范

1. 所有页面 title 要保证唯一性，能够概括页面内容
2. 所有页面 description 要概括页面内容，长一点没关系，不能太短
3. 尽量使用锚链接，不要使用图片导航；锚链接使用含义明确的文字
4. 图片作为链接导航时，必须加上 `alt` 属性
5. URL 要保证唯一性，不要造成内容重复

### Canonical 标签

在 `<head>` 中指定 canonical 标签，可通知搜索引擎该页面内容的真正 URL：

```html
<link rel="canonical" href="http://www.example.com/product.php?item=swedish-fish" />
```

## 需要改进的地方

1. 避免页面 title 重复（知识库推荐文章和原文章标题重复、博客分页未设置唯一 title、问答/知识库未设置唯一 title）
2. 加强网页内部链接，特别是 wiki/topic 页面
3. 优化 URL 参数，特别是 `page` 参数，避免 `?page=1` 和无参数 URL 指向同一页面，将无分页参数的 URL 重定向到分页首页