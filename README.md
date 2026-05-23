
# ArduinoPicoBootloader

Raspberry Pi、Seeed XIAO RP2040などのRP2040を搭載したマイコンボードをブートするアプリです。
マイコンボードをUSBに接続してこのプログラムを実行すると、自動的にマイコンに接続してファームウェア書き込みモードで起動します。

# より詳しい解説

このリポジトリには `ArduinoPicoBootloader.py` があり、シリアルポートを開いてブートローダ起動シーケンスをトリガするためのユーティリティが含まれています。

主な機能
- 利用可能なシリアルポート一覧表示（`--list`）
- hwid に基づく自動ポート選択（`--auto-vid`、デフォルト: `0x2E8A`）
- 明示的なポート指定（`--port COM3`）
- 自動選択のみを表示するドライラン（`--dry-run`）
- 指定ボーレート・待機時間指定（`--baud`, `--wait`）

使い方（PowerShell 例）

```powershell
# 利用可能ポートを表示
python .\ArduinoPicoBootloader.py --list

# COM3 を開く（dry-run）
python .\ArduinoPicoBootloader.py --port COM3 --dry-run

# デフォルトの自動VID (0x2E8A) で自動選択を行い、選択結果のみ表示
python .\ArduinoPicoBootloader.py --dry-run

# 自動選択で見つかったポートを実際に開く (注意: time.sleep は現在コメントアウトされている)
python .\ArduinoPicoBootloader.py --baud 1200 --wait 1.0

# VID を指定して自動選択（例: 0x2E8A を明示）
python .\ArduinoPicoBootloader.py --auto-vid 0x2E8A --dry-run
```

引数
- `--list`: 利用可能なシリアルポートと説明を表示して終了
- `--port`, `-p`: 明示的に開くポート名（例: `COM3` または `/dev/ttyUSB0`）
- `--auto-vid`: hwid に含まれる VID を指定して自動選択（デフォルト: `0x2E8A`）。`--port` 指定時は無視されます。
- `--dry-run`: 自動選択のみを表示し、実際にはポートを開かない
- `--baud`: ボーレート（デフォルト: 1200）
- `--wait`: ポートを開いておく秒数（デフォルト: 1.0）

依存
- `pyserial`（`requirements.txt` に記載）

ビルド（単一実行ファイル）

PyInstaller を使って単一ファイル（consoleあり）でビルドできます。仮想環境をアクティブにした上で次を実行します:

```powershell
# PyInstaller をインストール（仮想環境が選択されていること）
python -m pip install pyinstaller

# onefile, console ビルド
python -m PyInstaller --onefile --console .\ArduinoPicoBootloader.py

# 出力は dist\ArduinoPicoBootloader.exe
```

注意
- 現在 `toggle_port()` 内の `time.sleep(wait)` はコメントアウトされています。実際にポートを開いて1秒待つ動作を復活させたい場合はソース内の該当行を有効化してください。
- 実機でポートを開く場合はデバイスが接続されていて、他のプロセスがポートを使用していないことを確認してください。

ライセンス / 著作権
- このリポジトリのファイルは元の作成者のライセンスに従います（必要であれば README に追記します）。

