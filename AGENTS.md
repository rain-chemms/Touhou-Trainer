# AI Agent Entry

本仓库是 Touhou Trainer 的源码仓库；开始编码前先阅读：

- [`docs/AI_HANDOFF.md`](docs/AI_HANDOFF.md) — 项目现状、实现细节、测试与已知限制。
- [`th20_trainer/README.md`](th20_trainer/README.md) — 完整技术手册和逐作地址。

必须遵守的约束：

1. 在 `Touhou Trainer` 目录内修改代码；不要改到旧的工作副本。
2. 运行时代码只依赖 Python 标准库；不要把 PyInstaller 变成运行时依赖。
3. 新增/修改任何界面文本时，必须同步更新 `th20_trainer/locales/` 下全部语言文件，并保持占位符一致。
4. 不要提交游戏文件、exe、zip、`build/`、`__pycache__/` 或 `%APPDATA%` 设置。
5. 运行时补丁必须可还原：关闭倍率、断开连接或退出修改器时恢复原始字节；不要在磁盘上保存补丁状态。
6. 不要凭猜测给新版本/新作品写内存地址；必须核对版本特征和源码/反汇编，并在真实游戏里验证。
7. 构建前检查 `release/使用说明.txt` 存在；提交前清理构建产物和测试进程。
