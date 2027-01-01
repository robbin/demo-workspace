#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML>=6,<7"]
# ///
"""技能目录结构检查：每个技能目录必须有 SKILL.md，frontmatter 含非空 name 与
description，且 name 与目录名一致。只读，不修改任何文件。

用法：uv run .agents/skills/lint/scripts/skill-check.py [技能根目录，默认 .agents/skills]
也兼容旧用法：uv run --with pyyaml python3 .agents/skills/lint/scripts/skill-check.py
退出码：0=无问题，1=有问题，2=参数或路径无效。
"""
import pathlib
import sys

import yaml


def split_frontmatter(text):
    """返回 (frontmatter文本, 错误信息)。"""
    lines = text.lstrip('\ufeff').splitlines()
    if not lines or lines[0].strip() != '---':
        return None, '缺少 YAML frontmatter'
    for index in range(1, len(lines)):
        if lines[index].strip() == '---':
            return '\n'.join(lines[1:index]), None
    return None, 'frontmatter 未闭合'


def check_skill(skill_dir):
    errors = []
    skill_md = skill_dir / 'SKILL.md'
    if not skill_md.is_file():
        return ['缺少 SKILL.md']
    text, error = split_frontmatter(skill_md.read_text(encoding='utf-8'))
    if error:
        return [error]
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return [f'frontmatter YAML 解析失败：{exc}']
    if not isinstance(data, dict):
        return ['frontmatter 根类型不是映射']
    name = data.get('name')
    if not isinstance(name, str) or not name.strip():
        errors.append('缺少非空 name 字段')
    elif name.strip() != skill_dir.name:
        errors.append(f'name「{name.strip()}」与目录名「{skill_dir.name}」不一致')
    description = data.get('description')
    if not isinstance(description, str) or not description.strip():
        errors.append('缺少非空 description 字段')
    return errors


def main(targets):
    roots = []
    for item in targets:
        path = pathlib.Path(item)
        if not path.exists():
            print(f'路径不存在：{item}', file=sys.stderr)
            return 2
        roots.append(path)

    problems = 0
    checked = 0
    for root in roots:
        entries = sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(('.', '_')))
        for skill_dir in entries:
            checked += 1
            for message in check_skill(skill_dir):
                problems += 1
                print(f'{skill_dir}: {message}')

    print(f'扫描 {checked} 个技能，发现 {problems} 个问题')
    return 0 if problems == 0 else 1


if __name__ == '__main__':
    args = sys.argv[1:] or ['.agents/skills']
    sys.exit(main(args))
