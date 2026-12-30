# -*- coding: utf-8 -*-
"""Touhou Trainer 的轻量本地化模块。

文本以 ``locales/<code>.json`` 独立存放（UTF-8，meta + strings），
运行时根据系统语言、保存的偏好或 --lang 选择语言。打包为单文件 exe 时，
这些 JSON 会随 PyInstaller 一起嵌入，不依赖目标电脑上的 Python 或语言环境。
"""
from __future__ import annotations

import ctypes
import json
import os
import sys
from pathlib import Path

DEFAULT_LANGUAGE = 'en'
FALLBACK_LANGUAGE = 'zh-Hans'
LANGUAGE_ORDER = (
    'zh-Hans', 'zh-Hant', 'ja', 'en', 'ko',
    'ar', 'fr', 'de', 'es', 'ru', 'it', 'id', 'vi', 'pt-BR',
    'th', 'pl', 'nl', 'tr',
)

_NATIVE_NAMES = {
    'zh-Hans': '简体中文',
    'zh-Hant': '繁體中文',
    'ja': '日本語',
    'en': 'English',
    'ko': '한국어',
    'ar': 'العربية',
    'fr': 'Français',
    'de': 'Deutsch',
    'es': 'Español',
    'ru': 'Русский',
    'it': 'Italiano',
    'id': 'Bahasa Indonesia',
    'vi': 'Tiếng Việt',
    'pt-BR': 'Português (Brasil)',
    'th': 'ไทย',
    'pl': 'Polski',
    'nl': 'Nederlands',
    'tr': 'Türkçe',
}

_ALIASES = {
    'zh': 'zh-Hans', 'zh-cn': 'zh-Hans', 'zh-sg': 'zh-Hans', 'zh-my': 'zh-Hans',
    'zh-hans': 'zh-Hans', 'zh-hans-cn': 'zh-Hans', 'chs': 'zh-Hans',
    'zh-tw': 'zh-Hant', 'zh-hk': 'zh-Hant', 'zh-mo': 'zh-Hant',
    'zh-hant': 'zh-Hant', 'zh-hant-tw': 'zh-Hant', 'cht': 'zh-Hant',
    'ja': 'ja', 'ja-jp': 'ja', 'jp': 'ja', 'japanese': 'ja',
    'ko': 'ko', 'ko-kr': 'ko', 'kr': 'ko', 'korean': 'ko',
    'en': 'en', 'en-us': 'en', 'en-gb': 'en', 'english': 'en',
    'ar': 'ar', 'ar-sa': 'ar', 'ar-eg': 'ar', 'arabic': 'ar', 'العربية': 'ar',
    'fr': 'fr', 'fr-fr': 'fr', 'fr-ca': 'fr', 'french': 'fr', 'français': 'fr',
    'de': 'de', 'de-de': 'de', 'de-at': 'de', 'german': 'de', 'deutsch': 'de',
    'es': 'es', 'es-es': 'es', 'es-mx': 'es', 'spanish': 'es', 'español': 'es',
    'ru': 'ru', 'ru-ru': 'ru', 'russian': 'ru', 'русский': 'ru',
    'it': 'it', 'it-it': 'it', 'italian': 'it', 'italiano': 'it',
    'id': 'id', 'id-id': 'id', 'indonesian': 'id', 'bahasa indonesia': 'id',
    'vi': 'vi', 'vi-vn': 'vi', 'vietnamese': 'vi', 'tiếng việt': 'vi',
    'pt': 'pt-BR', 'pt-br': 'pt-BR', 'pt-pt': 'pt-BR',
    'portuguese': 'pt-BR', 'português': 'pt-BR', 'português (brasil)': 'pt-BR',
    'brazilian portuguese': 'pt-BR',
    'th': 'th', 'th-th': 'th', 'thai': 'th', 'ไทย': 'th',
    'pl': 'pl', 'pl-pl': 'pl', 'polish': 'pl', 'polski': 'pl',
    'nl': 'nl', 'nl-nl': 'nl', 'dutch': 'nl', 'nederlands': 'nl',
    'tr': 'tr', 'tr-tr': 'tr', 'turkish': 'tr', 'türkçe': 'tr',
    'simplified chinese': 'zh-Hans', 'traditional chinese': 'zh-Hant',
    '简体中文': 'zh-Hans', '繁體中文': 'zh-Hant', '日本語': 'ja',
    '한국어': 'ko',
}

_state = {
    'language': DEFAULT_LANGUAGE,
    'catalogs': {},
    'fallback': {},
    'initialized': False,
}


def _locale_dirs():
    """返回候选 locales 目录（开发目录 / PyInstaller 解包目录）。"""
    dirs = []
    if getattr(sys, 'frozen', False):
        meipass = getattr(sys, '_MEIPASS', None)
        if meipass:
            dirs.append(Path(meipass) / 'locales')
    else:
        dirs.append(Path(__file__).resolve().parent / 'locales')
    return dirs


def _read_catalog(code):
    for directory in _locale_dirs():
        path = directory / (code + '.json')
        if not path.is_file():
            continue
        try:
            with path.open('r', encoding='utf-8') as f:
                data = json.load(f)
            meta = data.get('meta') or {}
            strings = data.get('strings')
            if not isinstance(strings, dict):
                continue
            return {'meta': meta, 'strings': strings}
        except (OSError, ValueError):
            continue
    return None


def _load_catalogs():
    if _state['catalogs']:
        return
    for code in LANGUAGE_ORDER:
        catalog = _read_catalog(code)
        if catalog is not None:
            _state['catalogs'][code] = catalog
    fallback = _state['catalogs'].get(FALLBACK_LANGUAGE)
    if fallback is None:
        # 开发环境缺文件时让错误可见；不静默吞掉发布包缺数据的问题。
        raise RuntimeError('缺少本地化文本文件：locales/zh-Hans.json')
    _state['fallback'] = fallback['strings']


def normalize_language(code):
    """把各种语言代码/名称归一为受支持的规范代码，无法识别时返回 None。"""
    if not code:
        return None
    raw = str(code).strip().lower().replace('_', '-')
    if raw in _ALIASES:
        return _ALIASES[raw]
    if raw in LANGUAGE_ORDER:
        return raw
    # 例如 zh-hant-hk、en-au 等带地区后缀的写法。
    if raw.startswith('zh-'):
        return 'zh-Hant' if ('hant' in raw or raw.split('-')[1] in ('tw', 'hk', 'mo')) else 'zh-Hans'
    if raw == 'pt' or raw.startswith('pt-'):
        return 'pt-BR'
    for code in ('ar', 'fr', 'de', 'es', 'ru', 'it', 'id', 'vi', 'th', 'pl', 'nl', 'tr'):
        if raw == code or raw.startswith(code + '-'):
            return code
    if raw.startswith('ja') or raw.startswith('ko') or raw.startswith('en'):
        return raw[:2]
    return None


def detect_system_language():
    """读取系统界面语言；不可识别时返回英文。"""
    name = ''
    if sys.platform == 'win32':
        try:
            buf = ctypes.create_unicode_buffer(85)
            fn = ctypes.windll.kernel32.GetUserDefaultLocaleName
            fn.argtypes = [ctypes.c_wchar_p, ctypes.c_int]
            fn.restype = ctypes.c_int
            if fn(buf, len(buf)):
                name = buf.value
        except Exception:
            name = ''
        if not name:
            try:
                langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
                primary = langid & 0x3FF
                name = {
                    0x01: 'ar', 0x04: 'zh-CN', 0x07: 'de', 0x09: 'en',
                    0x0A: 'es', 0x0C: 'fr', 0x10: 'it', 0x11: 'ja',
                    0x12: 'ko', 0x13: 'nl', 0x15: 'pl', 0x16: 'pt-BR',
                    0x19: 'ru', 0x1E: 'th', 0x1F: 'tr', 0x21: 'id',
                    0x2A: 'vi',
                }.get(primary, '')
            except Exception:
                name = ''
    if not name:
        try:
            import locale
            name = locale.getlocale()[0] or ''
        except Exception:
            name = ''
    return normalize_language(name) or DEFAULT_LANGUAGE


def _settings_path():
    base = os.environ.get('APPDATA')
    if base:
        directory = Path(base) / 'TouhouTrainer'
    else:
        directory = Path.home() / '.config' / 'TouhouTrainer'
    return directory / 'settings.json'


def _read_settings():
    try:
        with _settings_path().open('r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def load_saved_language():
    return normalize_language(_read_settings().get('language'))


def save_language_preference(code):
    code = normalize_language(code)
    if not code:
        return
    data = _read_settings()
    data['language'] = code
    try:
        path = _settings_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        # 无法写设置不应阻止程序运行；本次运行仍使用当前语言。
        pass


def init(preferred=None):
    """初始化本地化：优先命令行/参数，其次已保存偏好，再次系统语言。"""
    _load_catalogs()
    code = normalize_language(preferred)
    if code not in _state['catalogs']:
        code = load_saved_language()
    if code not in _state['catalogs']:
        code = detect_system_language()
    if code not in _state['catalogs']:
        code = FALLBACK_LANGUAGE
    _state['language'] = code
    _state['initialized'] = True
    return code


def set_language(code, save=True):
    _load_catalogs()
    normalized = normalize_language(code)
    if normalized not in _state['catalogs']:
        raise ValueError('Unsupported language: %r' % (code,))
    _state['language'] = normalized
    if save:
        save_language_preference(normalized)
    return normalized


def get_language():
    return _state['language']


def languages():
    """返回 [(code, native_name), ...]，按语言菜单顺序排列。"""
    _load_catalogs()
    result = []
    for code in LANGUAGE_ORDER:
        catalog = _state['catalogs'].get(code)
        if not catalog:
            continue
        name = (catalog.get('meta') or {}).get('name') or _NATIVE_NAMES.get(code, code)
        result.append((code, name))
    return result


def language_name(code):
    for item_code, name in languages():
        if item_code == code:
            return name
    return code


def code_for_name(name):
    for code, native_name in languages():
        if native_name == name:
            return code
    return None


def t(key, **kwargs):
    """取当前语言文本；缺失键回退到简体中文，再缺失时返回键名。"""
    current = _state['catalogs'].get(_state['language'], {}).get('strings', {})
    text = current.get(key)
    if text is None:
        text = _state['fallback'].get(key)
    if text is None:
        return key
    if not kwargs:
        return text
    try:
        return text.format(**kwargs)
    except (KeyError, ValueError, IndexError):
        # 单个翻译文件的问题不应让界面操作崩溃。
        return text
