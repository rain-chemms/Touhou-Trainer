# Touhou Trainer

一个面向 Windows 的东方 Project 13 部整数作的实时内存修改器。它读取并修改正在运行的游戏进程内存，提供伤害、移速和机体射速（含子机）倍率。程序不修改游戏文件，也不包含任何游戏数据。

![界面截图](../images/screenshots/screenshot.zh-Hans.png)

## 支持作品

| 编号 | 官方英文标题 |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## 功能

- 在各作支持范围内读取、设置和锁定当前火力、残机、符卡（炸弹），并在游戏提供时读写分数。
- 伤害倍率（0.10～100.00×）、自机移速倍率（0.10～10.00×），以及同时作用于主机与子机的射速倍率（0.10～10.00×）。
- 补丁只作用于当前运行的游戏进程；关闭倍率或退出修改器时会恢复原始数据与代码字节。
- 启动时对目标游戏 exe 进行版本特征校验。
- 18 种界面语言，语言列表带滚动条。
- 系统级 DPI 感知与 Tk 字体自动缩放。

## 界面语言

简体中文、繁體中文、日本語、English、한국어、العربية、Français、Deutsch、Español、Русский、Italiano、Bahasa Indonesia、Tiếng Việt、Português (Brasil)、ไทย、Polski、Nederlands、Türkçe。

每种语言的 README 链接见[语言索引](README.md)。

## 运行要求

- Windows 10 或 11，64 位。
- Python 3.10 或更高版本（建议 3.12），并带有标准库 `tkinter`。
- 只有构建便携 exe 时才需要 PyInstaller；构建脚本缺少它时会自动在临时虚拟环境中安装。
- 需要目标作品的对应可执行文件正在运行，且版本与档案中的特征一致。

## 从源码运行

在项目根目录执行：

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` 接受上表中的作品编号；`--lang` 接受 locale 文件使用的语言代码（例如 `en`、`de`、`pt-BR`、`zh-Hans`）。也可以双击 `START.bat`。

## 构建便携版

在项目根目录执行：

```powershell
python th20_trainer\build_release.py
```

脚本会校验全部语言文件，使用 PyInstaller 构建单文件 exe，更新 `release/使用说明.txt` 中的 SHA-256，并生成 `release/TouhouTrainer-portable-win64.zip`。语言 JSON 会被嵌入 exe。构建必须存在 `release/使用说明.txt`（本源码目录已包含），生成的 exe 与 zip 不纳入源码仓库。

## 目录结构

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI、内存后端与运行时补丁
│  ├─ i18n.py               # 语言加载、别名与回退
│  ├─ build_release.py      # 发布包构建脚本
│  ├─ README.md             # 完整技术手册（中文）
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 份语言 JSON
├─ release/使用说明.txt      # 最终用户说明与哈希更新文件
├─ docs/
│  ├─ AI_HANDOFF.md         # AI 接续项目的详细注意事项
│  ├─ images/
│  └─ i18n/                 # 各语言 README
├─ AGENTS.md                # AI 代理入口规则
├─ README.md                # 项目主入口
└─ .gitignore
```

## 文档

- [完整技术手册（中文）](../../th20_trainer/README.md)
- [AI 接续注意事项](../AI_HANDOFF.md)
- [语言索引](README.md)
- [项目主入口](../../README.md)

## 说明与限制

- 请仅对合法拥有的游戏使用本修改器；仓库不包含游戏可执行文件、数据文件或资源。
- 修改器只改进程内存。关闭修改器或重启游戏会恢复原值与原代码字节。
- TH12、TH13、TH14 共用同一个单实例互斥体，同一时间只能运行其中一款。
- 如果先启动修改器、再更改 Windows 显示缩放，窗口可能暂时发虚；重启修改器后会按新 DPI 重绘。当前版本尚未使用 Per-Monitor V2 处理混合缩放的多显示器场景。
- 阿拉伯语文本已完整翻译并正常显示，但界面整体仍按从左到右布局。
