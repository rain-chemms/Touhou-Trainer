# Touhou Trainer

13 本の東方 Project 本編作品に対応した Windows 用デスクトップトレーナーです。
実行中のゲームメモリを読み書きし、必要に応じてダメージ・移動速度・射速（自機と
オプション）の倍率を実行時に変更できます。ゲームファイルは変更せず、ゲーム
データも含みません。

![Interface screenshot](../images/screenshots/screenshot.ja.png)

## 対応作品

| ID | 公式英語タイトル |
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

## 機能

- 現在の火力、残機、スペルカード（ボム）、およびゲームが公開している場合は
  スコアの読み取り・設定・固定。
- 実行時のダメージ倍率（0.10～100.00 倍）、自機の移動速度倍率（0.10～10.00 倍）、
  自機とオプションの両方に適用される射速倍率（0.10～10.00 倍）。
- パッチは実行中のプロセスにのみ適用され、倍率を無効にするかトレーナーを
  終了すると元に戻ります。
- 選択したゲーム実行ファイルのバージョンを自動検証。
- 18 言語に対応したインターフェースと、スクロール可能な言語一覧。
- システムの DPI に対応し、Tk のフォントを自動的にスケーリングします。

## インターフェース言語

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

各言語の README へのリンクは[言語インデックス](README.md)を参照してください。

## 動作環境

- Windows 10 または 11（64 ビット）。
- Python 3.10 以上（Python 3.12 を推奨）、標準ライブラリの `tkinter` が必要。
- PyInstaller はポータブル版の実行ファイルをビルドする場合にのみ必要です。
  ビルドスクリプトは、見つからない場合は一時的な仮想環境にインストールします。
- 対応するゲームバージョンの実行ファイルがすでに起動している必要があります。

## ソースから実行

プロジェクトのルートで実行します：

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` は上記の ID を受け付けます。`--lang` はロケールファイルが使用する
インターフェース言語コード（例：`en`、`de`、`pt-BR`、`zh-Hans`）を受け付けます。
トレーナーは `START.bat` からも起動できます。

## ポータブル版をビルド

プロジェクトのルートで実行します：

```powershell
python th20_trainer\build_release.py
```

スクリプトはすべてのロケールファイルを検証し、PyInstaller で単一ファイルの
実行ファイルをビルドし、`release/使用说明.txt` の SHA-256 を更新して、
`release/TouhouTrainer-portable-win64.zip` を作成します。ローカライズされた
JSON ファイルは実行ファイルに埋め込まれます。`release/使用说明.txt` は存在
している必要があります。このソースツリーに含まれていますが、生成される exe と
zip は意図的にコミットしていません。

## プロジェクト構成

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI、メモリバックエンド、実行時パッチ
│  ├─ i18n.py               # 言語の読み込み、エイリアス、フォールバック
│  ├─ build_release.py      # リリースビルドスクリプト
│  ├─ README.md             # 技術マニュアル全文（中国語）
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 言語の JSON カタログ
├─ release/使用说明.txt      # エンドユーザー向けマニュアルとハッシュのプレースホルダー／更新ファイル
├─ docs/
│  ├─ AI_HANDOFF.md         # AI エージェント向けの詳細な引き継ぎメモ
│  ├─ images/
│  └─ i18n/                 # 各言語の README
├─ AGENTS.md                # AI エージェント向けの簡潔な入口ルール
├─ README.md                # プロジェクトのメイン入口
└─ .gitignore
```

## ドキュメント

- [技術マニュアル全文（中国語）](../../th20_trainer/README.md)
- [AI 向け引き継ぎメモ](../AI_HANDOFF.md)
- [言語インデックス](README.md)
- [プロジェクトのメイン入口](../../README.md)

## 注意事項と制限

- トレーナーは、法的に所有しているゲームでのみ使用してください。ゲームの
  実行ファイル、データファイル、アセットはこのリポジトリに含まれていません。
- トレーナーはプロセスのメモリのみを変更します。トレーナーを閉じるかゲームを
  再起動すると、元の値とコードバイトに戻ります。
- 一部の作品は単一インスタンスのミューテックスを共有しています（TH12、TH13、
  TH14）。同時に実行できるのは 1 本だけです。
- トレーナーの実行中に Windows の表示スケーリングを変更すると、トレーナーを
  再起動するまでウィンドウが一時的にぼけて見えることがあります。このバージョン
  の Per-Monitor V2 は、マルチモニター環境でのスケーリング変更には対応していません。
- アラビア語のテキストはすべて翻訳され表示されますが、インターフェース全体の
  レイアウトは依然として左から右です。
