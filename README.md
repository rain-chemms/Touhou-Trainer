# Touhou Trainer

一个面向 Windows 的东方 Project 13 部整数作的实时内存修改器。程序通过读写正在运行的游戏进程内存，提供火力、残机、符卡（炸弹）、分数（仅 TH20）以及伤害、移速、机体射速（含子机）倍率修改。

> 本目录是可直接提交代码仓库的源码快照：包含运行源码、18 套语言文件、完整中文技术手册、各语言 README、发布构建脚本和维护说明。游戏文件、游戏资源、测试临时文件不纳入版本控制；本地构建生成的 exe/zip 位于 `release/`，由 `.gitignore` 排除。

![界面截图](docs/images/screenshot.png)

默认展示简体中文界面。每份本地化 README 都使用对应语言的程序截图，也可在
[语言索引](docs/i18n/README.md) 中直接查看全部 18 种语言截图。

## 本地化 README

[简体中文](docs/i18n/README.zh-Hans.md) · [繁體中文](docs/i18n/README.zh-Hant.md) · [日本語](docs/i18n/README.ja.md) · [English](docs/i18n/README.en.md) · [한국어](docs/i18n/README.ko.md) · [العربية](docs/i18n/README.ar.md) · [Français](docs/i18n/README.fr.md) · [Deutsch](docs/i18n/README.de.md) · [Español](docs/i18n/README.es.md) · [Русский](docs/i18n/README.ru.md) · [Italiano](docs/i18n/README.it.md) · [Bahasa Indonesia](docs/i18n/README.id.md) · [Tiếng Việt](docs/i18n/README.vi.md) · [Português (Brasil)](docs/i18n/README.pt-BR.md) · [ไทย](docs/i18n/README.th.md) · [Polski](docs/i18n/README.pl.md) · [Nederlands](docs/i18n/README.nl.md) · [Türkçe](docs/i18n/README.tr.md)

## 支持作品

TH20 锦上京、TH18 虹龙洞、TH17 鬼形兽、TH16 天空璋、TH15 绀珠传、TH14 辉针城、TH13 神灵庙、TH12 星莲船、TH11 地灵殿、TH10 风神录、TH08 永夜抄、TH07 妖妖梦、TH06 红魔乡。

## 功能概览

- 火力、残机、符卡（炸弹）的读取、设置与锁定；TH20 额外支持分数读写。
- 伤害倍率 0.10～100.00×、自机移速倍率 0.10～10.00×、机体射速（含子机）倍率 0.10～10.00×。
- 射速倍率通过重复执行各作每帧一次的玩家射击排程函数实现，同时覆盖主机与子机，不改变弹幕轨迹、伤害或得分。
- 补丁仅作用于本次运行的游戏进程，关闭倍率或退出修改器后自动恢复。
- 启动时进行版本特征校验，防止把补丁写到不匹配的 exe。
- 18 种界面语言；语言选择使用带滚动条的列表。
- 系统级 DPI 感知；长文本语言采用紧凑字体，避免界面溢出。

## 快速开始

要求 Windows 10/11 64 位、Python 3.10+（建议 3.12，自带 `tkinter`），并已启动对应版本的游戏。

```powershell
cd th20_trainer
python th20_trainer.py
# 指定界面语言和目标作品
python th20_trainer.py --lang en --game th20
```

也可以双击 `th20_trainer\START.bat`。

## 构建便携版

在项目根目录执行：

```powershell
python th20_trainer\build_release.py
```

脚本会校验全部 18 份语言文件，使用 PyInstaller 构建单文件 exe，更新 `release\使用说明.txt` 的 SHA-256，并生成 `release\TouhouTrainer-portable-win64.zip`。缺少 PyInstaller 时，脚本会自动创建临时虚拟环境并安装。构建需要 `release\使用说明.txt` 存在（本源码目录已包含）。构建资源位于 `th20_trainer\assets\`：`app.ico` 是 exe 和窗口图标，`app.png` 是原始图标图；`assets/` 会随 `locales/` 一起嵌入 exe。生成的 exe、zip 和 `build/` 已在 `.gitignore` 中排除。

## 目录结构

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py        # GUI、内存后端、补丁与界面逻辑
│  ├─ i18n.py                # 语言加载、别名解析与回退
│  ├─ build_release.py       # 发布构建脚本
│  ├─ README.md              # 完整技术手册（中文）
│  ├─ START.bat              # 启动脚本
│  ├─ assets/
│  │  ├─ app.ico             # exe / 窗口图标（多尺寸）
│  │  └─ app.png             # 原始图标图
│  └─ locales/
│     ├─ *.json              # 18 套界面语言；每套 185 个文本键
│     └─ README.md           # 语言文件格式与新增语言步骤
├─ release/使用说明.txt       # 最终用户说明；构建脚本会更新其中的 exe 哈希
├─ docs/
│  ├─ AI_HANDOFF.md          # AI 接续项目时的详细注意事项
│  ├─ images/
│  │  ├─ screenshot.png      # 本 README 使用的简体中文截图
│  │  └─ screenshots/        # 18 种语言的程序截图
│  └─ i18n/README*.md        # 18 种语言的 README
├─ AGENTS.md                 # AI 代理入口规则
├─ README.md                 # 本文件
└─ .gitignore
```

## 文档

- [完整技术手册（中文）](th20_trainer/README.md)：逐作地址、实现机制、验证记录与限制。
- [AI 接续维护注意事项](docs/AI_HANDOFF.md)：后续修改功能、语言或构建发布前必读。
- [AI 代理入口规则](AGENTS.md)：简洁的操作约束与入口。
- [语言文件说明](th20_trainer/locales/README.md)：JSON 格式、占位符校验、新增语言步骤。
- [各语言 README 索引](docs/i18n/README.md)。

## 注意事项

- 请仅对合法拥有的游戏使用本修改器。仓库不包含游戏可执行文件、数据文件或资源。
- 补丁只修改运行中的进程内存；关闭修改器或重启游戏后恢复。关闭修改器不会保存当前倍率等运行时状态。
- TH12、TH13、TH14 共用单实例互斥体，同一时间只能运行其中一款。
- TH14 直接启动 `th14.exe`，不要用 `th14 (zh-hans).exe` 中文加载器；TH06 的 exe 文件名是 `東方紅魔郷.exe`。
- 若先启动修改器再改 Windows 显示缩放，窗口可能暂时被系统位图拉伸，重启修改器即可恢复清晰；当前版本尚未支持 Per-Monitor V2。
- 阿拉伯语界面文本已完整翻译并正常显示，但整体布局仍为从左到右。
- 本仓库目前没有添加 LICENSE 文件；正式公开发布前请先确定许可证。
