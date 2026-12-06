---
title: NPM使用方法
type: note
tags: [macOS, 工具]
---

# NPM 使用方法

NPM（Node Package Manager）是随 Node.js 一起安装的包管理工具，用于管理项目的依赖关系。

## 初始化项目

在项目根目录生成 `package.json`：

```bash
npm init
```

## 安装包

安装最新版本（写入 `dependencies`）：

```bash
npm install <package-name> --save
```

安装指定版本：

```bash
npm install <package-name>@<version> --save
```

安装开发依赖（写入 `devDependencies`）：

```bash
npm install <package-name> --save-dev
```

全局安装：

```bash
npm install -g <package-name>
```

## 更新与卸载

更新包：

```bash
npm update <package-name>
```

卸载包（同步更新 `package.json`）：

```bash
npm uninstall <package-name>
```

## 查看包信息

列出项目已安装的包：

```bash
npm list
```

列出全局安装的包：

```bash
npm list -g
```

查看包的详细信息（版本、作者、依赖等）：

```bash
npm view <package-name>
```

搜索包：

```bash
npm search <query>
```

## 运行脚本

执行 `package.json` 中 `scripts` 字段定义的命令：

```bash
npm run <script-name>
```

## 发布包

```bash
npm publish
```

发布前确认已登录 NPM 账号，且 `package.json` 信息完整。