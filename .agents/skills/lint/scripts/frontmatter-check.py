#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML>=6,<7"]
# ///
"""frontmatter 检查：疑似重复元数据 / 空块 / 未闭合 / 根类型异常 /
YAML 解析错误（含 key: -）/ tags 空项。其他字段的合法 null 不报错。

用法：uv run .agents/skills/lint/scripts/frontmatter-check.py 目标文件或目录 [其他目标...] [--include-archive]
也兼容旧用法：uv run --with pyyaml python3 .agents/skills/lint/scripts/frontmatter-check.py 目标文件或目录 [其他目标...] [--include-archive]
默认排除隐藏运行目录与 Archive；--include-archive 仅在显式检查 archive 时使用（兼容旧参数 --include-archives）。
只读，不修改任何文件。退出码：0=无问题，1=有问题，2=参数或路径无效。
"""
import argparse
import os
import pathlib
import sys
import yaml

parser = argparse.ArgumentParser(description="只读检查显式 Markdown 文件或目录的 frontmatter")
parser.add_argument("targets", nargs="+", type=pathlib.Path)
parser.add_argument("--include-archive", "--include-archives", action="store_true")
options = parser.parse_args()
include_archive = options.include_archive
exclude = {
    ".agents", ".claude", ".obsidian", ".stversions", ".trash", ".git",
    ".scripts", ".stfolder", ".wrangler", "node_modules",
}
def excluded(part):
    return part in exclude or part.startswith(".") or (part == "Archive" and not include_archive)


# 遍历前剪枝，不进入 .stversions 等排除目录后再过滤结果。
files = set()
for root in options.targets:
    if not root.exists():
        parser.error(f"目标不存在：{root}")
    if root.is_symlink():
        parser.error(f"不检查符号链接目标：{root}")
    if any(excluded(part) for part in root.resolve().parts):
        parser.error(f"目标位于排除范围：{root}")
    if root.is_file():
        if root.suffix != ".md":
            parser.error(f"目标文件不是 Markdown：{root}")
        files.add(root.resolve())
    elif root.is_dir():
        def walk_error(error):
            parser.error(f"无法读取目录：{error}")

        for current, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
            dirs[:] = [name for name in dirs if not excluded(name)]
            files.update(
                (pathlib.Path(current) / name).resolve()
                for name in names
                if name.endswith(".md") and not excluded(name)
                and not (pathlib.Path(current) / name).is_symlink()
            )
    else:
        parser.error(f"目标不是普通文件或目录：{root}")

issues = []
for p in sorted(files):
    lines = p.read_text(encoding="utf-8").split("\n")
    if not lines or lines[0].strip() != "---": 
        continue
    close = next(
        (i for i in range(1, min(len(lines), 200)) if lines[i].strip() == "---"),
        None,
    )
    if close is None:
        issues.append(f"{p}: 未闭合 front matter（有起始 --- 无闭合）")
        continue
    body = "\n".join(lines[1:close]).strip()
    rest = "\n".join(lines[close + 1 :]).lstrip("\n")
    # 正文水平线不是元数据。仅对完整、非空的第二个 YAML 映射提示疑似重复。
    rest_lines = rest.split("\n")
    if rest_lines and rest_lines[0].strip() == "---":
        close2 = next(
            (i for i in range(1, min(len(rest_lines), 200)) if rest_lines[i].strip() == "---"),
            None,
        )
        if close2 is not None:
            body2 = "\n".join(rest_lines[1:close2]).strip()
            try:
                second = yaml.safe_load(body2)
            except yaml.YAMLError:
                second = None
            if isinstance(second, dict) and second:
                issues.append(f"{p}: 疑似重复元数据（正文开头有第二个 YAML 映射块，需人工核对）")

    # 第二块提示不替代第一块的结构检查。
    if body in ("", "{}"):
        issues.append(f"{p}: 空 front matter")
    else:
        try:
            data = yaml.safe_load(body)
            if not isinstance(data, dict):
                issues.append(f"{p}: front matter 根类型异常（{type(data).__name__}）")
            elif "tags" in data:
                tags = data["tags"]
                if tags is None or (isinstance(tags, str) and not tags.strip()):
                    issues.append(f"{p}: tags 为空值")
                elif isinstance(tags, list):
                    for index, tag in enumerate(tags, start=1):
                        if tag is None or (isinstance(tag, str) and not tag.strip()):
                            issues.append(f"{p}: tags 第 {index} 项为空（空列表项或空字符串）")
        except yaml.YAMLError as e:
            first_line = str(e).split("\n")[0][:60]
            issues.append(f"{p}: YAML 解析错误（{first_line}）")

print(f"扫描 {len(files)} 个 md 文件，发现 {len(issues)} 个问题")
for issue in issues:
    print(f"  {issue}")
sys.exit(1 if issues else 0)
