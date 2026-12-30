#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 Touhou Trainer 单文件便携包（内含全部本地化文本）。

用法（在任意目录执行均可）：
    python th20_trainer/build_release.py

脚本会：
1. 校验 locales/*.json 的键名与格式化占位符；
2. 使用 PyInstaller 构建单文件 exe，嵌入 locales 与窗口图标资源；
3. 更新 release/使用说明.txt 中的 exe SHA-256；
4. 生成 release/TouhouTrainer-portable-win64.zip 并输出哈希。

运行环境只需要 Python 3.10+；如果当前环境没有 PyInstaller，脚本会在
临时目录创建 venv 并安装。构建出的 exe 不依赖目标电脑上的 Python 或
外部 locales 目录。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import string
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOCALES_DIR = HERE / 'locales'
ASSETS_DIR = HERE / 'assets'
ICON_FILE = ASSETS_DIR / 'app.ico'
SOURCE = HERE / 'th20_trainer.py'
RELEASE = ROOT / 'release'
EXE_NAME = 'TouhouTrainer'
MANUAL = RELEASE / '使用说明.txt'
ZIP_PATH = RELEASE / 'TouhouTrainer-portable-win64.zip'


def run(cmd, **kwargs):
    print('>', ' '.join(str(x) for x in cmd))
    subprocess.run(cmd, check=True, **kwargs)


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest().upper()


def validate_locales():
    def no_duplicates(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate key: %s' % key)
            result[key] = value
        return result

    def load(path):
        with path.open('r', encoding='utf-8') as f:
            return json.load(f, object_pairs_hook=no_duplicates)

    def fields(text):
        return {name for _lit, name, _fmt, _conv in string.Formatter().parse(text) if name}

    sys.path.insert(0, str(HERE))
    import i18n as catalog_info

    base_data = load(LOCALES_DIR / 'zh-Hans.json')
    base = base_data.get('strings') or {}
    for code in catalog_info.LANGUAGE_ORDER:
        path = LOCALES_DIR / (code + '.json')
        if not path.exists():
            raise SystemExit('缺少语言文件: %s' % path)
        data = load(path)
        meta = data.get('meta') or {}
        strings = data.get('strings')
        if meta.get('code') != code:
            raise SystemExit('%s: meta.code 应为 %s' % (path.name, code))
        if not isinstance(strings, dict):
            raise SystemExit('%s: 缺少 strings 对象' % path.name)
        missing = sorted(set(base) - set(strings))
        extra = sorted(set(strings) - set(base))
        if missing:
            raise SystemExit('%s: 缺少键 %s' % (path.name, missing[:10]))
        if extra:
            raise SystemExit('%s: 多余键 %s' % (path.name, extra[:10]))
        for key, base_text in base.items():
            if fields(base_text) != fields(strings[key]):
                raise SystemExit('%s: 占位符不一致: %s' % (path.name, key))
    print('locales OK:', ', '.join(catalog_info.LANGUAGE_ORDER))


def ensure_pyinstaller():
    """返回可执行 PyInstaller 的 python 命令前缀。"""
    try:
        import PyInstaller  # noqa: F401
        return [sys.executable]
    except ImportError:
        pass
    venv = Path(tempfile.gettempdir()) / 'touhou_trainer_build_venv'
    if os.name == 'nt':
        py = venv / 'Scripts' / 'python.exe'
    else:
        py = venv / 'bin' / 'python'
    if not py.exists():
        run([sys.executable, '-m', 'venv', str(venv)])
    # 每次构建检查并安装，pip 在已安装且版本满足时非常快。
    run([str(py), '-m', 'pip', 'install', '--disable-pip-version-check', '-q', 'pyinstaller'])
    return [str(py)]


def main():
    validate_locales()
    if not ICON_FILE.is_file():
        raise SystemExit('缺少构建图标资源: %s' % ICON_FILE)
    python_cmd = ensure_pyinstaller()
    RELEASE.mkdir(parents=True, exist_ok=True)
    add_data = '%s%s%s' % (LOCALES_DIR, os.pathsep, 'locales')
    add_assets = '%s%s%s' % (ASSETS_DIR, os.pathsep, 'assets')
    run(python_cmd + [
        '-m', 'PyInstaller', '--noconfirm', '--clean', '--onefile', '--windowed',
        '--name', EXE_NAME, '--distpath', str(RELEASE),
        '--workpath', str(ROOT / 'build' / 'pyinstaller'),
        '--specpath', str(ROOT / 'build'),
        '--icon', str(ICON_FILE),
        '--add-data', add_data, '--add-data', add_assets, str(SOURCE),
    ])
    exe = RELEASE / (EXE_NAME + '.exe')
    if not exe.exists():
        raise SystemExit('构建未生成 exe: %s' % exe)
    exe_hash = sha256(exe)
    text = MANUAL.read_text(encoding='utf-8')
    updated, count = re.subn(r'(?m)^[0-9A-Fa-f]{64}\r?$', exe_hash, text, count=1)
    if count != 1:
        raise SystemExit('使用说明.txt 中未找到唯一的 exe SHA-256 行')
    MANUAL.write_text(updated, encoding='utf-8', newline='\n')
    with zipfile.ZipFile(ZIP_PATH, 'w', compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as zf:
        zf.write(exe, exe.name)
        zf.write(MANUAL, MANUAL.name)
    print('EXE_SHA256=' + exe_hash)
    print('ZIP_SHA256=' + sha256(ZIP_PATH))


if __name__ == '__main__':
    main()
