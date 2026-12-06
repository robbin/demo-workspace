---
title: PIP 用法
type: note
tags: [macOS, 工具]
---

# pip 用法

pip 是 Python 的包管理工具，用于安装、升级、卸载和管理 Python 包。

## 常用命令

### 安装包

```bash
pip install requests
```

安装特定版本：

```bash
pip install package_name==version_number
```

从 `requirements.txt` 批量安装依赖：

```bash
pip install -r requirements.txt
```

指定安装源：

```bash
pip install package_name -i https://pypi.org/simple
```

### 升级包

升级单个包：

```bash
pip install --upgrade package_name
```

升级所有已安装的包：

```bash
pip list --outdated --format=freeze | grep -v '^\-e' | cut -d = -f 1 | xargs -n1 pip install -U
```

### 卸载包

```bash
pip uninstall package_name
```

### 查看包信息

列出所有已安装的包：

```bash
pip list
```

查看某个包的详细信息（版本、作者、依赖等）：

```bash
pip show package_name
```

检查包的兼容性：

```bash
pip check
```

### 导出依赖列表

将当前环境的所有包导出为 `requirements.txt`，便于在其他机器上复现环境：

```bash
pip freeze > requirements.txt
```

## 虚拟环境

虚拟环境可以隔离不同项目的依赖，避免版本冲突。

创建虚拟环境：

```bash
python -m venv myenv
```

激活虚拟环境：

- **macOS / Linux**

  ```bash
  source myenv/bin/activate
  ```

- **Windows**

  ```bash
  myenv\Scripts\activate
  ```