"""シリアルポートを1200bpsで開き、待機してから閉じるシンプルなユーティリティ。

一部のArduino/RP2040ボードはポートを1200bpsで開くとブートローダモードに入るため、そのトリガー用途に使えます。

使い方:
    python ArduinoPicoBootloader.py --list
    python ArduinoPicoBootloader.py --port COM3

このスクリプトは pyserial（serial および serial.tools.list_ports）を使用します。
"""
from __future__ import annotations

import argparse
import time
from typing import List, Tuple, Optional

import serial
from serial.tools import list_ports


def list_serial_ports() -> List[Tuple[str, str, str, str]]:
    """利用可能なシリアルポートの (デバイス名, 説明, メーカー, hwid) のリストを返す。

    各フィールドは利用可能なら対応する文字列を返し、存在しない場合は空文字列を返す。
    """
    result: List[Tuple[str, str, str, str]] = []
    for p in list_ports.comports():
        dev = getattr(p, 'device', '') or ''
        desc = getattr(p, 'description', '') or ''
        manu = getattr(p, 'manufacturer', '') or ''
        hwid = getattr(p, 'hwid', '') or ''
        result.append((dev, desc, manu, hwid))
    return result


def toggle_port(port: str, baud: int = 1200, wait: float = 1.0) -> None:
    """指定ポートを指定ボーレートで開き、指定秒数待ってから閉じる。

    エラー時は serial.SerialException を送出する可能性がある。
    """
    print(f"{port} を {baud} bps で開きます")
    # コンテキストマネージャを使い、エラーが発生しても確実にポートを閉じる。
    with serial.Serial(port, baud, timeout=1) as ser:
        # 短いスリープによりホストOSが実際にオープン信号を送るのを待つ。
        # ユーザーの要求により、ポートを開いて待機してから閉じる処理はコメントアウトします。
        # time.sleep(wait)
        pass
    print(f"{port} を閉じました")


def main() -> None:
    parser = argparse.ArgumentParser(description="シリアルポートを1200bpsで1秒開いて閉じます（デフォルト）")
    parser.add_argument('--list', action='store_true', help='利用可能なシリアルポートを表示して終了')
    parser.add_argument('--port', '-p', help='開くシリアルポート（例: COM3 や /dev/ttyUSB0）')
    parser.add_argument('--auto-vid', default='0x2E8A', help='hwid 内に含まれる VID を指定して自動的に該当ポートを選択（デフォルト: 0x2E8A）')
    parser.add_argument('--dry-run', action='store_true', help='自動選択のみを表示し、実際にはポートを開かない')
    parser.add_argument('--baud', type=int, default=1200, help='使用するボーレート（デフォルト: 1200）')
    parser.add_argument('--wait', type=float, default=1.0, help='ポートを開いておく秒数（デフォルト: 1.0）')

    args = parser.parse_args()

    if args.list:
        ports = list_serial_ports()
        if not ports:
            print('シリアルポートが見つかりませんでした')
        else:
            print('利用可能なシリアルポート:')
            for dev, desc, manu, hwid in ports:
                parts = [dev]
                if desc:
                    parts.append(desc)
                if manu:
                    parts.append(f"manufacturer: {manu}")
                if hwid:
                    parts.append(f"hwid: {hwid}")
                print('  ' + ' - '.join(parts))
        return

    # --port が指定されている場合は自動選択を行わない
    # --auto-vid が指定されていれば hwid を見て自動選択を試みる（ただし --port が無指定の場合）
    if args.auto_vid and not args.port:
        # normalize to upper hex without 0x prefix for searching
        vid_raw = args.auto_vid.lower()
        if vid_raw.startswith('0x'):
            vid_search = vid_raw[2:].upper()
        else:
            vid_search = vid_raw.upper()

        def find_port_by_vid(vid_hex: str) -> Optional[str]:
            """hwid に VID を含む最初のポート名を返す（見つからなければ None）。"""
            for dev, desc, manu, hwid in list_serial_ports():
                if hwid and vid_hex in hwid.upper():
                    return dev
            return None

        auto_port = find_port_by_vid(vid_search)
        if auto_port:
            print(f"VID {args.auto_vid} に一致するポートを自動選択: {auto_port}")
            args.port = auto_port
        else:
            print(f"VID {args.auto_vid} に一致するポートは見つかりませんでした")

    # dry-run が指定されていれば選択されたポートを表示して終了（実際には開かない）
    if args.dry_run:
        if args.port:
            print(f"(dry-run) 選択されたポート: {args.port}")
        else:
            print('(dry-run) ポートが選択されていません')
        return

    if not args.port:
        parser.error('--port を指定するか、--list でポートを確認してください')

    try:
        toggle_port(args.port, baud=args.baud, wait=args.wait)
    except serial.SerialException as e:
        print(f"シリアルエラー: {e}")
    except Exception as e:
        print(f"予期しないエラー: {e}")


if __name__ == '__main__':
    main()
