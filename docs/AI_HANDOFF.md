# AI 接续开发注意事项

本文供后续接手项目的 AI 编码代理阅读。项目入口是 `E:\Games\Touhou\-sht--main\Touhou Trainer`；本目录是准备提交仓库的源码快照。最近一次功能快照日期：2026-12-30。

## 1. 当前功能状态

- 支持 13 个作品：TH20、TH18、TH17、TH16、TH15、TH14、TH13、TH12、TH11、TH10、TH08、TH07、TH06。
- 数值功能：火力、残机、符卡（炸弹）读写与锁定；TH20 还支持分数读写。
- 倍率功能：
  - 伤害倍率 0.10～100.00×（运行时补丁；TH17 使用原生字段）。
  - 自机移速倍率 0.10～10.00×。
  - 机体射速（含子机）倍率 0.10～10.00×；全部 13 作均已实现并在真实关卡中验证过排程调用比例。
- 界面语言：18 种；每份 locale 有 185 个文本键。
- 语言选择：`ScrollDropdown` 自定义弹层，`tk.Listbox` + 右侧滚动条，一次显示约 10 项。
- DPI：系统级 DPI 感知（`SetProcessDpiAwareness(1)`），启动时按实际 DPI 设置 Tk scaling；长文本/新语言使用 9pt 紧凑字体，窗口 1080×1000。
- 版本控制内容不含 `TouhouTrainer.exe` 和 zip；本地构建产物位于 `release/`，由 `.gitignore` 排除；`release/使用说明.txt` 会由构建脚本更新哈希。

功能、地址和实测记录的详细说明在 [`th20_trainer/README.md`](../th20_trainer/README.md)。若文档与代码有冲突，以当前源码和实际版本校验结果为准，并应回头修正文档。

## 2. 文件与架构

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py   # 主程序：GUI、内存封装、13 作后端、倍率补丁
│  ├─ i18n.py           # locale 加载、代码别名、系统语言检测、回退
│  ├─ build_release.py  # PyInstaller 构建、哈希更新、zip
│  ├─ README.md         # 完整技术手册（中文，约 48 KB）
│  ├─ START.bat
│  ├─ assets/           # app.ico（构建图标）/ app.png（原始图片）
│  └─ locales/          # 18 个 JSON + README.md
├─ release/使用说明.txt
├─ docs/
│  ├─ AI_HANDOFF.md
│  ├─ images/screenshot.png
│  ├─ images/screenshots/   # 18 种语言的程序截图
│  └─ i18n/README*.md
├─ AGENTS.md
├─ README.md
└─ .gitignore
```

### 关键类（`th20_trainer.py`）

- `GameMemory`：打开进程、模块基址/版本特征校验、读写内存、分配远程调用页并调用游戏函数。
- `Backend`：TH20 专用数值和补丁逻辑；现在从 `FireRateMixin` 继承，并接收 profile。
- `LegacyBackend`：TH15/TH16/TH18 的静态数值、HUD 通知和倍率。
- `MultiplierMixin`：TH06–TH14/TH17 的伤害与移速逻辑，继承 `FireRateMixin`。
- `TH08Backend`：TH06/TH07/TH08 的早期浮点状态、原生 setter 与校验和刷新。
- `StaticStateBackend`：TH10–TH14/TH17 的静态 int 状态和 HUD 通知。
- `FireRateMixin`：所有作品共用的射速排程包装器管理。
- `TrainerApp`：Tkinter 界面、连接/自动重连、倍率开关、语言重建与 tick 循环。
- `ScrollDropdown`：带滚动列表的语言下拉控件。

### 入口与语言

- 程序入口：`th20_trainer.py` 的 `main()`。
- 语言顺序：`i18n.LANGUAGE_ORDER`（18 项）。
- 默认语言：`en`；缺失键回退：`zh-Hans`。
- 语言偏好保存在 `%APPDATA%\TouhouTrainer\settings.json`，只保存语言选择；不保存运行时补丁状态。

## 3. 关键实现细节（改动前必读）

### 3.1 伤害倍率

- TH06–TH10、TH13、TH14 等：在伤害函数调用点写 `E8 rel32`，包装器调用原函数后缩放 EAX。
- TH06/07/08：`EnemyManager` 有 70 上限；修改器同步缩放上限。代价是每击得分也会随伤害提高；文档已注明。
- TH11/TH12：特殊弧形/环形路径有 30/70/80 曲线上限，伤害倍率改为在最终汇合点执行（`return_hook`），不是调用点包装。
- TH17：使用游戏原生伤害/移速字段，不走代码补丁。
- TH13/TH14：函数内部会先做上限截断；包装器在其返回后乘倍率。

不要只改伤害函数返回值就宣称修复了所有作品；先检查调用方是否还有后置上限。新作品必须做上限审计。

### 3.2 移速倍率

- TH06–TH08：缩放玩家对象 / ShtFile 中的四个 float 速度档位。
- TH10–TH14：缩放玩家对象中的四个 int。
- TH17：原生 float 字段。
- 有些作品需要通过指针链找到玩家对象；改动时保持“首次应用保存基准值”的模式。

### 3.3 射速倍率

- 每作都有一个每帧一次的直接调用点，`profile['fire_rate']` 保存 `tick_rva`、`sites`、`conv`、`ret_bytes`。
- 包装器位于临时 RWX 页：`+0x200` 倍率×1000，`+0x204` 累加器，`+0x208` this，`+0x20C` 栈参数，`+0x210` 本帧调用次数，`+0x214` 最后返回值。
- `+0x218`/`+0x21C` 是诊断计数：包装器入口次数 / 原排程函数实际执行次数。测试 2.00× 时应满足 `calls == 2 × entries`。
- 支持 `conv='ecx'`、`conv='eax'`、`conv='stack'`。TH06 是 cdecl（`ret_bytes=0`）；TH12 是 stdcall（`ret_bytes=4`）；TH10/TH11/TH13 使用 `eax=this`。
- 射速不是修改 SHT 的 `fireInterval`；它通过重复执行完整排程函数推进虚拟帧，所以不会漏掉 `fireFrame` 相位，主机与子机同时加速。
- 当前 `count==0` 时返回包装器入口前保存的 EAX。当前 13 作调用方不检查排程函数返回值，所以没出问题；若将来把机制复用到有返回值检查的函数，必须提供对应的成功返回值。
- 提高倍率会增加单位时间弹幕数量，可能占满弹池或掉帧；UI/文档建议用户从 1.50–3.00× 试起。

### 3.4 本地化

- 18 个 locale 文件，每个 185 键；键、占位符必须与 `zh-Hans.json` 一致。
- `build_release.py` 会验证键名和格式化占位符；新增/修改语言后必须重新构建。
- 新增语言：
  1. 复制 `en.json`，改 `meta.code/name` 与 185 个文本。
  2. 更新 `i18n.py` 的 `LANGUAGE_ORDER`、`_NATIVE_NAMES`、`_ALIASES`，必要时更新系统语言主 ID 映射。
  3. 更新 `_FONT_FAMILIES`，必要时更新 `_COMPACT_FONT_LANGS` / `_CONSOLAS_LANGS`。
  4. 新增 `docs/i18n/README.<code>.md` 并在两个语言索引中登记。
  5. 运行构建校验并做界面截图检查。
- 新增语言可能有长文本；当前窗口 1080×1000，长语言使用 9pt 紧凑字体。增加更长语言时要检查宽度、换行和日志区高度。
- 阿拉伯语形状连接正常，但整体布局仍是 LTR；若要做完整 RTL，需要镜像列顺序、pack 方向、对齐和滚动条位置，目前未实现。
- `ScrollDropdown` 会在打开时给 root 绑一个 `<Button-1>` 用来点击外部关闭，关闭/销毁时解绑；修改语言控件时保持这一清理逻辑，避免重建界面后残留绑定。
- `docs/images/screenshot.png` 是主 README 使用的简体中文截图；`docs/images/screenshots/screenshot.<code>.png` 是 18 种语言的程序截图，每份 `docs/i18n/README.<code>.md` 引用自己语言的截图。改动界面布局或新增语言后要同步重截对应截图；截图应使用运行中的 GUI，并确保窗口尺寸、语言和状态一致。

### 3.5 DPI

- `main()` 在 Tk root 创建前调用 `SetProcessDpiAwareness(1)`（System DPI Aware）。
- 启动后 Tk 会按系统 DPI 设置 scaling；本机 150% 时约 `2.0`。
- 当前没有 Per-Monitor V2，也没有对布局中所有固定像素值做 DPI 化。用户先启动修改器再改 Windows 缩放，或把窗口拖到缩放不同的显示器时，Windows 仍可能位图拉伸，导致暂时发虚；重启修改器可以恢复。
- 若以后升级 Per-Monitor V2，不能只改 API：需要处理 `WM_DPICHANGED`、重建界面，并把窗口尺寸、padding、wraplength、固定高度等像素值统一 DPI 化。当前采用紧凑字体的方案是有意折中。

### 3.6 构建与发布

```powershell
python th20_trainer\build_release.py
```

- 需要 `release\使用说明.txt`。脚本只更新其中唯一的 64 位 SHA-256 行，并用它和 exe 生成 zip。
- `locales/` 通过 PyInstaller 的 `--add-data "th20_trainer/locales;locales"` 嵌入 exe。
- `th20_trainer/assets/` 通过 `--add-data "th20_trainer/assets;assets"` 嵌入；`assets/app.ico` 同时传给 PyInstaller 的 `--icon`，运行时由 `root.iconbitmap(resource_path('assets/app.ico'))` 设置窗口/任务栏图标。
- 缺少 PyInstaller 时，脚本会在 `%TEMP%\touhou_trainer_build_venv` 创建临时虚拟环境并安装。
- 构建会生成 `build/`、`release/TouhouTrainer.exe` 和 `release/TouhouTrainer-portable-win64.zip`。这些产物已在 `.gitignore` 中排除，不要误提交。
- 在提取后的 `Touhou Trainer` 目录完成构建验证并生成带新图标的 exe/zip（2026-12-30）：
  - EXE SHA-256：`047ECD8BDF58287B36BEAF77E82BBA874D245DDDBBA57D2644585F8E05C2F585`
  - ZIP SHA-256：`2FE7E84249FAA98F7247633615F41EFFDF60663C5C24F46BF7334A6436AF7120`
  - `release/使用说明.txt` 已写入该 exe 哈希。本地 release/ 中的 exe 与 zip 不纳入 Git；`build/`、临时 venv 和缓存已清理。
- 发布包生成后还要清理 `build/`、临时 venv、`th20_trainer/__pycache__` 和 `%APPDATA%\TouhouTrainer\settings.json`。

## 4. 测试与回归清单

### 运行中验证

1. 启动目标游戏（关闭同互斥体的其它 TH12/13/14 实例），进入关卡。
2. 启动修改器，核对 exe 版本校验通过。
3. 对新增/修改的补丁验证：安装 → 更新倍率 → 退出/关闭还原 → 进程存活。
4. 射速倍率测试用页面诊断计数：
   - 2.00×：应满足 `calls == 2 × entries`；
   - 1.50× / 0.50×：应分别得到平均 1.5 / 0.5 的执行比例；
   - 13 作均曾在真实关卡中用 2.00× 验证过，关闭后调用点恢复原始 bytes。
5. 伤害/移速若只做“补丁安装/还原”而不测实际命中数，应在文档中如实写验证范围；不要把它写成已测量实际扣血。

### 菜单与本地化测试

- 用 `--lang <code>` 启动并确认标题、按钮、长文本、日志区。
- 重点检查：德语/荷兰语/葡萄牙语/俄语等长文本，阿拉伯语字形，泰语字形，以及新增语言的按钮宽度。
- 语言列表的回归点：弹层高度约 10 行、滚动条可见、滚轮/上下键/Enter/Esc/点击外部关闭。
- `root.after` 回调在界面重建后可能触发旧的 tick；测试脚本在销毁 root 前应取消 pending after。

### 本地测试环境

- 本机原始工作区：`E:\Games\Touhou\-sht--main`。
- 本机游戏目录：`E:\Games\Touhou\` 下各作品目录；具体 exe 名称和版本指纹见完整手冊。
- TH06 exe 文件名不是 `th06.exe`，而是 `東方紅魔郷.exe`。
- TH12/TH13/TH14 共用 `"Touhou 12 App"` 互斥体，测试时先关闭另两款。
- TH10/11/12/13 的整合版启动时可能弹出分辨率/窗口模式对话框，需先手动确认。
- 测试后不要留下游戏、修改器、`pythonw` 进程；清理测试设置和构建产物。

## 5. 已知限制与后续建议

- 当前导出修改器不支持 Per-Monitor V2 动态 DPI；高 DPI 多屏继续使用前建议重启。
- 阿拉伯语布局尚未镜像；如果需要正式 RTL，做全局布局方向重构。
- 除现有 18 种语言外，新增语言需要同时更新 UI JSON、README Markdown、语言索引和字体映射。
- 部分语言/作品副标题由机器翻译加人工审校，或保留官方英文副标题；如要官方本地化标题，请以发行方译名为准。
- 伤害和移速的实际命中数值测量覆盖不均匀：TH08 的 70 上限有真实关卡数值对比，其余作品更多是补丁地址/页/字节/还原验证；新增改动不要夸大验证范围。
- 当前没有 LICENSE 文件；正式公开仓库前需确定许可证与第三方声明策略。
- 运行时代码只用 Python 标准库；PyInstaller 仅在构建时使用。

## 6. 继续工作时的工作流

1. 先读本文件、`AGENTS.md` 和 `th20_trainer/README.md` 的相关章节。
2. 确认要改的功能属于哪个后端/语言/构建层，查看现有 profile 与类。
3. 修改源码时同步更新本地化键（18 份 JSON）、README/使用说明和相关语言 Markdown。
4. 运行 `python th20_trainer\build_release.py` 做语言校验和发布构建。
5. 在真实运行的游戏里做最小充分回归；保留测试证据（入口/调用计数、字节恢复、进程存活）。
6. 清理测试临时文件和 `%APPDATA%` 设置，确认 `.gitignore` 没有漏掉构建产物。
7. 提交前用 `git status` / diff 检查没有把 exe、zip、build、settings 或游戏文件纳入版本控制。
