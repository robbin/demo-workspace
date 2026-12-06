---
title: Qwen-Image-2.1-Mac本地安装与生图指南
tags:
  - AI
  - 本地生图
  - Qwen-Image
  - MLX
  - MFLUX
  - macOS
created: 2026-09-27
updated: 2026-09-28
source:
---

# Qwen-Image-2.1 Mac 本地安装与生图指南

## 当前结论

2026-09-27，已在 Mac Studio M4 Max、128GB 统一内存上，使用 MFLUX + 原生 MLX 跑通 Qwen-Image-2.1 文生图。

首张作品是《道德经》3:4 文字海报：暖米白纸底、墨黑引文、朱红强调，搭配石缝幼苗。模型原图的出处小字有错误，最终通过 Pillow 和本机宋体替换，得到交付版本。

2026-09-28，进一步跑通同一进程连续生成风景与人像，以及基于原人像的指令换装、背景替换。文生图使用原有发布版环境；指令编辑使用固定源码提交的独立环境，共用已经下载的模型权重。

当前已验证核心生图、单参考图编辑、1152×1536 高分辨率生成及双参考图轮播测试。不代表所有编辑任务、任意数量参考图或长期批量运行都已验收。

## 1. 技术路线

```text
用户描述需求
    ↓
Agent 编写提示词、调用本地脚本
    ↓
MFLUX 0.20.0
    ↓
MLX 0.32.2 / Metal
    ↓
Apple M4 Max GPU
    ↓
Qwen-Image-2.1 生成 PNG
    ↓
检查画面和文字，必要时用 Pillow 精确修正
    ↓
保存到用户指定目录
```

选择 MFLUX 的原因：它已经提供 Qwen-Image-2.1 的原生 MLX 实现、Python API 和命令行，适合 Apple Silicon，无需自己移植模型。

Diffusers + PyTorch MPS 保留为未来兼容性对照或其他任务的备用路线，本次没有额外安装 Diffusers，也没有安装 ComfyUI、建立 MCP 服务或部署常驻生图服务。

MFLUX 自身依赖中包含 PyTorch 和 Transformers，因此环境里能看到这些包；这不代表本次生成是通过 PyTorch MPS 执行的。

## 2. 本机环境与版本

| 项目 | 本次配置 |
|---|---|
| 机器 | Mac Studio，Apple M4 Max |
| 统一内存 | 128GB |
| 系统 | macOS 26.6.2 |
| Python | 3.12，由 uv 管理 |
| 安装方式 | 文生图：uv tool；编辑：独立 uv venv |
| MFLUX | 文生图：0.20.0 发布版；编辑：源码提交，见第 6 节 |
| MLX / mlx-metal | 0.32.2 |
| Transformers | 5.17.0 |
| PyTorch | 2.14.0，随 MFLUX 依赖安装 |
| Pillow | 12.3.0 |
| ModelScope 下载 SDK | 1.40.1，独立 uv 脚本环境 |
| 推理精度 | 未量化，以 BF16 为主；编辑管线 VAE 使用 FP32 |
| MLX 缓存上限 | 8GiB |

8GiB 仅是 MLX 缓存上限，不是模型总内存上限。

实际完整依赖快照保存在：

```text
~/Code/local-image-lab/requirements-lock.txt
```

该文件由 `uv pip freeze` 导出，是版本清单，不是带平台解析和文件哈希的 `uv.lock`。单独固定 MFLUX 版本不会自动固定未来安装时解析到的全部传递依赖。

### 性能速查与精度说明

截至 2026-09-28，所有已完成测试都使用完整原始权重，没有启用 4-bit 或 8-bit 量化。BF16 是 16-bit 浮点格式，与 FP16 不同；“全量”在这里指没有做低比特权重量化，并非整条管线的每一个算子都严格以 16 位运行。

| 用途 | 原始生成尺寸 | 40 步耗时参考 | MLX 峰值分配内存 |
|---|---|---|---|
| 普通 3:4 图片 | 768×1024 | 约 150 秒，已测约 148—161 秒 | 约 39.4GiB，可粗记为 40G |
| 高分辨率 3:4 图片 | 1152×1536 | 约 350 秒，实测 356.14 秒 | 约 51.5GiB |

以上是本机样本，不是性能保证；高分辨率数据来自无参考图生成。内存来自 `mx.get_peak_memory()`，不是整机总占用，也不是磁盘模型文件大小。GiB 为二进制单位，39.4GiB 约等于 42.3GB，51.5GiB 约等于 55.3GB。

源码核对发现：独立编辑管线的 Transformer 和文本／视觉编码器主要使用 BF16，但 VAE 明确使用 FP32，调度器也有 FP32 累积计算。因此此前简称“BF16 生图”准确表达了主精度，但不应理解为全链路纯 BF16。

### 4-bit / 8-bit 量化支持

本机 MFLUX 已提供加载时量化能力，无需先寻找第三方量化权重包：

- CLI：增加 `--quantize 8`（或 `-q 8`），测试 8-bit；`--quantize 4` 测试 4-bit。
- Python：构造模型时把 `quantize=None` 改为 `quantize=8` 或 `quantize=4`。
- 初次仍使用现有完整原始权重加载、转换，不会自动减少已经下载的约 33.1GB 文件。
- 这些开关已经在 CLI 和源码确认，但本机尚未进行量化画质、速度、峰值内存实测。

两个环境的量化范围不同：

| 实现 | 量化范围与保留精度 |
|---|---|
| 发布版纯文生图 `QwenImage21` | Transformer 与 VAE 中支持量化的层可量化；文本编码器明确跳过量化，保持 BF16 |
| 源码版参考图管线 `QwenImage21Edit` | Transformer、文本／视觉编码器中符合条件的层可量化；VAE 保持 FP32、不量化，部分敏感层排除 |

因此，不能用 39.4GiB ÷ 2 或 ÷ 4 推算 8-bit、4-bit 的峰值内存。激活、参考图缓存和未量化组件仍占用内存；量化通常节省权重内存，但不保证更快，也可能影响中文文字、细节和指令遵循。

当前 128GB 机器可继续以未量化版本为质量基线。若要比较量化，建议先试 8-bit，再试 4-bit，固定提示词、seed、尺寸、步数和同一实现，并同时比较画质、耗时与内存。暂未下载、推荐或验证任何第三方预量化仓库，不能将其他运行器的 MLX 权重直接视为本工具兼容版本。

## 3. 模型有哪些组成部分

完整权重约 33.1GB，包括：

| 组件 | 作用 | 大小 |
|---|---|---|
| Qwen3-VL 编码器 | 编码提示词；支持的参考图编辑实现也使用视觉编码能力 | 约 17.5GB |
| 图像生成 Transformer | 生成图像内部表示 | 约 14.2GB |
| VAE | 将内部表示解码为像素图像 | 约 1.4GB |

所谓“7B 模型”主要指图像生成部分，不是完整管线的总参数量。

Qwen3-VL 已包含在本次下载中，不需要另行下载通用 Qwen3-VL 模型。已核对本地 `text_encoder/config.json`，其架构为 `Qwen3VLForConditionalGeneration`。

完整权重包含视觉组件，不等于当前文生图入口已经支持完整的参考图指令编辑。

## 4. 安装 MFLUX

先检查已有工具，避免重复安装：

```bash
command -v uv
uv tool list
```

本次安装命令：

```bash
uv tool install --python 3.12 'mflux==0.20.0'
```

检查生图命令：

```bash
mflux-generate-qwen-2.1 --help
```

本机隔离环境的 Python：

```text
~/.local/share/uv/tools/mflux/bin/python
```

检查 Metal 设备：

```bash
~/.local/share/uv/tools/mflux/bin/python -c \
  'import mlx.core as mx; print(mx.device_info())'
```

本次已成功识别 Apple M4 Max。

导出实际依赖版本：

```bash
uv pip freeze \
  --python ~/.local/share/uv/tools/mflux/bin/python \
  > ~/Code/local-image-lab/requirements-lock.txt
```

以上安装命令用于重建环境；当前机器已经安装完成，不需要每次生图重新执行。

## 5. 从魔搭下载模型

### 来源与完整性

优先使用 Qwen 官方魔搭仓库：

<https://modelscope.cn/models/Qwen/Qwen-Image-2.1>

本次最初尝试 Hugging Face，后按用户要求停止并切换到魔搭。Hugging Face 未完成的缓存暂时保留，未删除。

校验结果：

- 魔搭共下载 29 个文件。
- 7 个权重文件共 33,115,613,408 字节。
- 7 个权重文件的大小和 SHA-256 均与已记录的 Hugging Face revision 一致。
- 下载后逐文件验证大小和 SHA-256，全部通过。
- 魔搭下载日志显示耗时约 6 分钟，不含之后的完整哈希校验时间。

对应的 Hugging Face revision：

```text
790c92633540aa0cb11d9abf19eb46d861714758
```

魔搭下载使用 `master`，它是可变分支。因此额外保留了文件清单和哈希，以记录本次实际下载内容，不能假定未来的 `master` 永远相同。

### 下载脚本

实际脚本：

```text
~/Code/local-image-lab/download-modelscope.py
```

脚本通过 PEP 723 声明独立依赖 `modelscope==1.40.1`，不改动 MFLUX 的工具环境。核心下载调用为：

```python
from modelscope import snapshot_download

path = snapshot_download(
    "Qwen/Qwen-Image-2.1",
    revision="master",
    max_workers=4,
)
```

实际脚本还读取 `modelscope-manifest.json`，逐文件检查哈希，成功后写入 `model.json`。

执行命令：

```bash
uv run --python 3.12 \
  ~/Code/local-image-lab/download-modelscope.py
```

当前已经下载完成，不需要再次运行。以后若分支内容变化，旧清单校验可能失败；应重新核对新版本，而不是跳过校验。

### 本地模型路径

```text
~/.cache/modelscope/models/Qwen--Qwen-Image-2.1/snapshots/master
```

生成时明确传入此本地路径，而非只传 Hugging Face 仓库 ID，避免再次从 Hugging Face 下载。

## 6. 实际生图方法

已实测的脚本：

```text
~/Code/local-image-lab/tao-poster.py
```

核心代码如下，输出路径应每次使用新名字：

```python
import json
from pathlib import Path
import mlx.core as mx
from mflux.models.qwen21.variants.txt2img.qwen_image_21 import QwenImage21

root = Path("~/Code/local-image-lab")
manifest = json.loads((root / "model.json").read_text())

mx.set_cache_limit(8 * 1024**3)
model = QwenImage21(
    model_path=manifest["path"],
    quantize=None,
)
mx.eval(model.parameters())

output = root / "outputs/new-image.png"
if output.exists():
    raise FileExistsError(output)

image = model.generate_image(
    seed=20260927,
    prompt="在这里填写完整的图片设计要求和准确文字",
    width=768,
    height=1024,
    num_inference_steps=40,
)
image.save(path=str(output), export_json_metadata=True)
```

使用 MFLUX 环境运行自己的脚本：

```bash
~/.local/share/uv/tools/mflux/bin/python -u \
  ~/Code/local-image-lab/your-script.py
```

`your-script.py` 是占位名称，应替换为实际创建的脚本。本次 `tao-poster.py` 有防覆盖检查，已有成图时再次运行会主动报错；需要先为下一张图设置新输出名。

命令行也提供 `--prompt-file`、`--seed`、`--width`、`--height`、`--steps` 和 `--metadata` 等参数；本次成功案例走的是上述 Python API，不把尚未执行的 CLI 组合当作已验收方案。

### 基于原图的指令编辑：独立环境

发布版 0.20.0 未提供新的 Qwen 2.1 指令编辑入口。因此额外建立独立环境，不升级或覆盖现有文生图工具。

实际源码位置：

```text
~/Code/local-image-lab/mflux-edit-src
```

已安装的源码提交：

```text
0db686992d65cbd84bd925dfce23b77ad0bedf7d
```

源码包版本号和图片元数据仍显示 `0.20.0`，不能仅凭这个版本号判断是否拥有编辑入口；必须同时记录提交 SHA 和可执行文件路径。

本次从 GitHub 克隆源码，使用以下命令安装：

```bash
uv venv --python 3.12 ~/Code/local-image-lab/edit-env
uv pip install \
  --python ~/Code/local-image-lab/edit-env/bin/python \
  ~/Code/local-image-lab/mflux-edit-src
```

重建时需获取并检出上述提交后再安装，不应直接使用届时最新的主分支。当前环境已就绪，不需要重复安装。

实际编辑命令如下。再次测试时更换输出文件名，避免覆盖原始结果：

```bash
~/Code/local-image-lab/edit-env/bin/mflux-generate-qwen-2.1-edit \
  --model ~/.cache/modelscope/models/Qwen--Qwen-Image-2.1/snapshots/master \
  --base-model qwen-image-2.1 \
  --image-paths ~/Code/local-image-lab/outputs/portrait-01.png \
  --prompt-file ~/Code/local-image-lab/bikini-edit-prompt.txt \
  --width 768 --height 1024 \
  --output-resolution 512 \
  --steps 40 --seed 20260930 \
  --mlx-cache-limit-gb 8 \
  --metadata \
  --output ~/Code/local-image-lab/outputs/portrait-bikini-edit-02.png
```

参数说明：

- `--image-paths`：输入原图，使用参考图指令编辑，而非仅凭文字重画一个人物。
- `--width 768 --height 1024`：最终输出尺寸，3:4。
- `--output-resolution 512`：参考图像素面积预算参数，不表示最终输出只有 512 像素。
- `--steps 40`：本次实测步数。
- 默认启用前缀 KV 缓存，本次未量化，guidance 为 1.0。
- 显式使用魔搭本地路径，未重复下载另一套模型权重。

实际结果：成年女性人像由白色衬衫、花园背景，改为不透明墨绿色两件式泳装、海滩背景。目视检查面容与发型保留较好，但构图、身体姿态有所变化，不是像素级局部替换，也未作人脸相似度定量评估。

元数据记录 `generation_time_seconds=146.78`，这是工具内部生成计时，不等于从启动进程到落盘的完整墙钟时间；不能与后面的 Python 全程计时严格横向比较。本次没有单独记录编辑峰值内存。

### 模型加载与内存生命周期

目前没有守护进程或常驻服务。运行脚本或 CLI 时加载模型，任务结束、进程退出后释放进程内存与 GPU 资源；模型文件继续保留在磁盘，系统可能保留可回收文件缓存。

一批图片可在同一个进程内只加载一次。风景与人像测试就是连续生成两张后退出；没有为每一张重新加载。

## 7. 首张海报的设计与实测

### 设计

- 比例：3:4。
- 尺寸：768×1024。
- 风格：暖米白宣纸、墨黑文字、少量朱红，大量留白。
- 主体：四行引文。
- 配图：石缝中长出的幼苗。
- 提示词要求不添加其他文字、英文或水印。

引文按《道德经》第六十三章常见原文顺序：

> 天下难事，必作于易；天下大事，必作于细。

完整提示词存于：

```text
~/Code/local-image-lab/tao-prompt.txt
```

### 实测数据

| 项目 | 结果 |
|---|---|
| 模型加载并求值 | 约 6.85 秒 |
| 单张生成及保存 | 约 151.23 秒 |
| 步数 | 40 |
| Seed | 20260927 |
| 精度 | BF16，未量化 |
| MLX 峰值分配内存 | 约 39.37GiB |
| 总体结果 | 生成成功，风格和构图符合预期 |

峰值来自 `mx.get_peak_memory()`，不是整机总内存占用。数据只代表这一次 768×1024 生成，不可直接外推到 2K、多参考图或批量任务。

### 中文文字问题及处理

模型主体引文基本可读，但出处小字出现错误，字形风格也并未严格执行简体宋体要求。因此不能把“成功生成文字海报”理解为“所有文字都能百分之百准确”。

本次后处理仅替换错误的出处区域，保留模型生成的主体和插画：

- 使用 Pillow。
- 用邻近纸底颜色重建小字区域。
- 使用系统字体 `/System/Library/Fonts/Supplemental/Songti.ttc`。
- 精确写入 `老子《道德经》第六十三章`。

后处理脚本：

```text
~/Code/local-image-lab/finish-tao-poster.py
```

这是针对本张 768×1024 图片的固定坐标修正，不是可直接应用于任何海报的通用文字修复工具。

### 后续文生图实测：风景与人像

使用 `landscape-portrait.py`，同一进程加载一次模型，连续生成两张。均为 768×1024、40 步、未量化。

| 图片 | 生成及保存耗时 | 输出 |
|---|---|---|
| 山湖风景油画 | 约 156.14 秒 | `outputs/landscape-01.png` |
| 自然光成年女性人像 | 约 160.57 秒 | `outputs/portrait-01.png` |

本次模型加载约 3.89 秒。提示词保存在 `landscape-portrait-prompts.json`，实测数据分别保存在 `landscape-result.json` 和 `portrait-result.json`。

这两个样本与文字海报耗时相近。画面题材不是主要速度决定因素；尺寸、步数、提示词长度、实现与系统负载都会影响速度，不能把 151 秒当作固定值。

当前默认采用 768×1024、3:4，适合手机浏览的大字海报和常规图片。它不属于通常指 1920×1080 视频规格的 1080P。1152×1536 已在后续轮播测试中跑通，数据如下。

### 高分辨率与双参考图：《诗经·蒹葭》五页轮播

2026-09-28 使用独立编辑环境中的 `QwenImage21Edit` API，一次加载模型生成 5 张画面。所有任务 40 步、未量化、开启 KV 缓存，参考图预算 `output_resolution=512`。

| 页 | 原始生成尺寸 | 参考图数量 | 生成及保存耗时 | MLX 峰值分配内存 |
|---|---|---|---|---|
| 1，封面画面 | 1152×1536 | 0 | 356.14 秒 | 51.48GiB |
| 2，蒹葭苍苍／白露为霜 | 768×1024 | 1 | 147.66 秒 | 39.42GiB |
| 3，所谓伊人／在水一方 | 768×1024 | 2 | 154.38 秒 | 39.42GiB |
| 4，溯洄从之／道阻且长 | 768×1024 | 2 | 154.27 秒 | 39.42GiB |
| 5，溯游从之／宛在水中央 | 768×1024 | 2 | 154.33 秒 | 39.42GiB |

第 2 页以第 1 张原始画面为参考；第 3—5 页同时传入第 1、2 张原始画面，不是口头要求保持风格而没有实际传图。模型权重只加载一次。

轮播成品统一导出为 768×1024。模型负责无字水墨画面，Pillow 负责精确排版，避免生僻字错写；画面等比例裁切到下方插画区域，不拉伸。封面副标题“隔水相望，一往情深”为本次配写，并非《诗经》原文，其余四页使用《蒹葭》第一章。

目视结果：纸感、配色和芦苇笔触连贯，第 4 页明显变为岸边山路；第 2、3、5 页与封面构图仍较相似，尤其第 2 页未充分执行芦苇近景要求。因此结论是“高分辨率与双参考图技术链路已跑通，风格延续良好，但多样化构图的指令执行仍有不足”，不能据此保证任意多图融合或主体组合成功。

文件：

- 脚本：`~/Code/local-image-lab/jianjia-carousel.py`
- 原图、逐页提示词、参数与实测数据：`~/Code/local-image-lab/outputs/jianjia/`
- 五张成品：`~/Sync/诗经-蒹葭-轮播/01.png` 至 `05.png`
- 高分辨率原图、五页预览与实测记录：交付目录内的 `测试记录/`

高分辨率原始画面为真实 1152×1536 推理生成，不是将小图放大；最终轮播为统一手机浏览尺寸而重新排版输出。本轮仅测试两张参考图，没有测试三至十张参考图、复杂身份融合或高分辨率与双参考图同时使用的组合。

## 8. 文件与交付位置

工作目录位于知识库外：

```text
~/Code/local-image-lab/
├── requirements-lock.txt          # 实际安装版本清单
├── download.py                    # 最初的 Hugging Face 下载脚本，已停止使用
├── download-modelscope.py         # 魔搭下载与校验
├── hf-manifest.json               # Hugging Face 文件清单
├── modelscope-manifest.json       # 魔搭文件清单与哈希
├── model.json                     # 当前模型来源和本地路径
├── benchmark.py                   # 三张连续生成测试脚本，尚未执行
├── tao-poster.py                  # 首张海报生成脚本，已执行
├── tao-prompt.txt                 # 首张海报完整提示词
├── tao-result.json                # 首张海报实测记录
├── finish-tao-poster.py            # 修正出处并导出
├── landscape-portrait.py          # 连续生成风景、人像，已执行
├── landscape-portrait-prompts.json # 风景、人像提示词
├── landscape-result.json          # 风景耗时和内存记录
├── portrait-result.json           # 人像耗时和内存记录
├── mflux-edit-src/                # 固定提交的编辑版源码
├── edit-env/                      # 独立指令编辑环境
├── edit-requirements-lock.txt      # 编辑环境依赖快照
├── bikini-edit-prompt.txt         # 原图换装提示词
├── logs/                         # 下载和生成日志
└── outputs/                      # 原图、参数和修正版
```

模型原图：

```text
~/Code/local-image-lab/outputs/tao-te-ching-01.png
```

修正版：

```text
~/Code/local-image-lab/outputs/tao-te-ching-final.png
```

按用户指定交付到：

```text
~/Sync/道德经-必作于细-3比4.png
```

后续测试成品也交付到同一目录：

```text
~/Sync/山湖风景-3比4.png
~/Sync/自然光人像-3比4.png
~/Sync/海滩泳装-原图换装-3比4.png
```

编辑原始输出及元数据保存在 `outputs/portrait-bikini-edit-01.png` 与同名 `.metadata.json`；运行日志为 `logs/bikini-edit.log`。

此处是用户主目录下的 `Sync`，不是文件系统根目录 `/Sync`。已确认文件写入；没有验证该目录对应的同步服务和远端同步状态，也没有配置 Google Drive 自动交付。

## 9. 已完成与后续边界

| 能力 | 当前状态 |
|---|---|
| MFLUX / MLX 安装、GPU 识别 | 已完成 |
| 魔搭下载、完整性校验 | 已完成 |
| Qwen 2.1 单张 3:4 文生图 | 已完成 |
| 中文海报生成和局部文字修正 | 已完成 |
| Agent 调用脚本并输出文件 | 已完成 |
| 同一进程连续生成风景、人像两张 | 已完成 |
| 原定 benchmark.py 连续三张测试 | 脚本已写，尚未执行 |
| 1152×1536 高分辨率生成 | 已完成，40 步约 356 秒 |
| 1024 方图、更高尺寸 | 尚未实测 |
| 量化方案对比 | 尚未实测 |
| 单参考图指令换装、背景替换 | 已完成一次测试，使用独立编辑环境 |
| 双参考图风格延续 | 已完成 3 页测试，部分构图变化不足 |
| 三张以上参考图、复杂多主体融合、精确蒙版编辑 | 尚未实测 |
| 通用 CLI 封装、专用 Skill | 尚未建立 |
| 常驻模型服务 | 尚未建立，也暂无需要 |
| 长期批量稳定性 | 用户暂不需要，不作为当前验收目标 |

文生图发布版入口与编辑源码版入口并存。日常文生图继续用原有工具环境；编辑明确调用 `edit-env/bin/mflux-generate-qwen-2.1-edit`。不要混淆两个环境，也不要仅凭包版本号推断能力。

原生 MLX 不意味着自动支持每一种图像模型或每个上游功能；未来新增任务时，应先检查 MFLUX 的具体模型实现，必要时增加独立的 Diffusers 环境。

## 10. 使用注意事项

- 不要把模型缓存、Python 环境放进 Workspace 知识库或同步盘。
- 生图采用本地模型推理，不调用云端生图 API；如果让云端视觉 Agent 检查图片，检查环节仍可能上传图像，不等于整条链路离线。
- 高内存任务建议串行运行；多张图可在一个进程中复用模型，但批量稳定性仍需测试。
- 固定依赖、模型清单、提示词、尺寸、步数和 seed，保留元数据；跨版本或跨 MLX/PyTorch 后端不保证相同 seed 得到相同图片。
- 中文出处、长段落和小字号文字优先检查；必须精确的文字可用本机字体排版，不必反复让模型重画整张图。
- 未经需求驱动，不急着量化、升级主分支或增加复杂服务。
- Qwen-Image-2.1 使用 Qwen Research License。许可证对 Non-Commercial 的定义是研究或评估；个人兴趣、不收费不自动等于已覆盖所有公开使用情形。正式扩大用途前以届时官方条款为准。

## 参考资料

- [Qwen-Image-2.1 魔搭官方仓库](https://modelscope.cn/models/Qwen/Qwen-Image-2.1)
- [Qwen-Image-2.1 Hugging Face 仓库](https://huggingface.co/Qwen/Qwen-Image-2.1)
- [MFLUX 项目](https://github.com/mflux-community/mflux)
- [MFLUX Qwen 2.1 文生图文档](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/qwen21/README.md)
- [MFLUX 已测试提交的参考图编辑文档，已验收单参考图换装案例](https://github.com/mflux-community/mflux/blob/0db686992d65cbd84bd925dfce23b77ad0bedf7d/src/mflux/models/qwen21/reference/README.md)
- [模型许可证](https://huggingface.co/Qwen/Qwen-Image-2.1/blob/main/LICENSE)

相关笔记：[[mlx-whisper-音频转文字]]。
