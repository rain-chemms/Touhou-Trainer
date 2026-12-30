# Touhou Trainer 本地化文本

每个受支持语言一个 JSON 文件，文件名为语言代码：

| 文件 | 语言 | 菜单名称 |
|---|---|---|
| `zh-Hans.json` | 简体中文 | 简体中文 |
| `zh-Hant.json` | 繁體中文 | 繁體中文 |
| `ja.json` | 日本語 | 日本語 |
| `en.json` | English | English |
| `ko.json` | 한국어 | 한국어 |
| `ar.json` | العربية | العربية |
| `fr.json` | Français | Français |
| `de.json` | Deutsch | Deutsch |
| `es.json` | Español | Español |
| `ru.json` | Русский | Русский |
| `it.json` | Italiano | Italiano |
| `id.json` | Bahasa Indonesia | Bahasa Indonesia |
| `vi.json` | Tiếng Việt | Tiếng Việt |
| `pt-BR.json` | Português (Brasil) | Português (Brasil) |
| `th.json` | ไทย | ไทย |
| `pl.json` | Polski | Polski |
| `nl.json` | Nederlands | Nederlands |
| `tr.json` | Türkçe | Türkçe |

## 文件格式

UTF-8（无 BOM），结构统一为：

```json
{
  "meta": {
    "code": "en",
    "name": "English",
    "version": 1
  },
  "strings": {
    "app.title": "Touhou Trainer",
    "damage.enabled": "Damage multiplier active: {factor:.2f}x (this run)"
  }
}
```

- `meta.code` 必须与文件名一致；`meta.name` 用于界面语言下拉框（显示该语言自己的名称）。
- `strings` 是扁平的点分键表；键名在所有语言文件中必须完全一致。
- 所有语言必须保留 `zh-Hans.json` 中出现的格式化占位符（例如 `{game}`、`{mp}`、`{factor:.2f}`、`{n:,}`）。占位符使用 Python `str.format` 语法。
- 新增或修改语言文本只需要编辑对应 JSON；界面代码只通过 `i18n.t('键名', ...)` 取值，不直接写字符串。

## 运行时选择

1. 命令行 `--lang`（例如 `--lang en`、`--lang zh-Hant`）优先；
2. 其次读取 `%APPDATA%\TouhouTrainer\settings.json` 中保存的 `language`；
3. 再次读取系统界面语言；
4. 仍无法识别时使用英文；任何缺失键回退到 `zh-Hans`。

在界面右上角切换语言会立即重建界面并保存偏好；已连接的游戏、已启用的伤害/移速/射速补丁不会丢失。

## 字体

`th20_trainer.py` 的 `apply_ui_fonts()` 按语言选用 Windows 自带字体，尽量覆盖对应文字系统：

| 语言 | 界面字体 |
|---|---|
| 简体中文 | Microsoft YaHei UI |
| 繁體中文 | Microsoft JhengHei UI |
| 日本語 | Yu Gothic UI |
| English | Segoe UI |
| 한국어 | Malgun Gothic |
| العربية | Segoe UI |
| Français / Deutsch / Español / Italiano | Segoe UI |
| Русский | Segoe UI |
| Bahasa Indonesia / Tiếng Việt / Português (Brasil) | Segoe UI |
| ไทย | Leelawadee UI |
| Polski / Nederlands / Türkçe | Segoe UI |

字体不存在时 Tk/Windows 会回退到系统可用字体；如要支持其他文字系统，建议在 `apply_ui_fonts()` 中增加对应字体并做实际渲染测试。

## 添加新语言

1. 复制 `en.json`，修改 `meta.code`、`meta.name` 和 `strings`。
2. 在 `i18n.py` 的 `LANGUAGE_ORDER` 中加入语言代码，在 `_NATIVE_NAMES`/`_ALIASES` 中加入名称与别名。
3. 在 `th20_trainer.py` 的 `_FONT_FAMILIES` 中指定字体。
4. 执行 `python th20_trainer/build_release.py`：构建脚本会校验键名/占位符，并通过 PyInstaller `--add-data` 把整个 `locales` 目录嵌入单文件 exe。

## 发布包

`build_release.py` 使用：

```text
--add-data "th20_trainer/locales;locales"
```

因此运行时从 PyInstaller 的 `_MEIPASS/locales` 读取文本，不依赖目标电脑的 Python、环境变量或外部翻译文件。若手工构建，请保留这个参数；否则 exe 会因缺少 `locales/zh-Hans.json` 而无法初始化。

## 后续适配建议

- **术语统一**：为「残机 / 符卡 / 子机 / 火力」等游戏术语维护一份术语表，避免同一概念在不同界面位置出现不同译法。
- **数字与日期格式**：当前分数使用 `{n:,}` 的英文千位逗号格式，时间使用 `HH:MM:SS`。若继续扩展到使用空格、点号或阿拉伯数字变体的语言，建议改用 locale-aware 的数字/日期格式。
- **复数与语序**：目前用命名占位符（`{n}`、`{ml}`、`{game}`）解决大部分语序问题；如果新增需要复数变化的语言，建议引入 CLDR/ICU 复数规则或在文本中提供完整句式。
- **从右到左（RTL）语言**：阿拉伯语已有完整文本并使用 Segoe UI 渲染，但当前 `pack/grid` 布局仍按从左到右排列，尚未做整体镜像。
- **界面外文本**：除程序界面外，`使用说明.txt`、README 和安装器/发布页也应提供对应语言版本；这比只翻译运行界面更能保证完整体验。
- **字体覆盖**：新增语言时先确认系统字体覆盖该文字系统；必要时提供自备字体的回退链。
- **回归测试**：建议对每种语言至少做一次启动截图检查，并额外做一次长文本/伪本地化（Pseudo-localization）检查，避免翻译后出现截断或控件重叠。
