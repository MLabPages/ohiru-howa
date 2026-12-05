#!/usr/bin/env python3
"""幅 1300px 以下の JPEG を、再エンコードせずコピーする。

上限は scripts/build.py の FULL_MAX_WIDTH と同じ。
再保存すると C2PA の来歴が消えるため、縮小も再圧縮もしない。
"""

from __future__ import annotations

import shutil
import struct
import sys
from pathlib import Path

# scripts/build.py の FULL_MAX_WIDTH と揃える。
FULL_MAX_WIDTH = 1300


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def refuse(reason: str) -> None:
    fail(
        "再エンコードすると C2PA の来歴が消えるため、このスクリプトは画像を変換しません。\n"
        f"幅 {FULL_MAX_WIDTH}px 以下の JPEG を用意し、バイト列のまま images/ に置いてください。\n"
        f"{reason}"
    )


def jpeg_size(path: Path) -> tuple[int, int] | None:
    """JPEG の SOF マーカーから幅と高さを読む。読めなければ None。"""
    with path.open("rb") as handle:
        if handle.read(2) != b"\xff\xd8":
            return None
        while True:
            marker_prefix = handle.read(1)
            if marker_prefix == b"":
                return None
            if marker_prefix != b"\xff":
                continue
            marker = handle.read(1)
            while marker == b"\xff":
                marker = handle.read(1)
            if marker == b"":
                return None
            code = marker[0]
            if code in (0xC0, 0xC1, 0xC2):
                header = handle.read(3)
                size_bytes = handle.read(4)
                if len(header) < 3 or len(size_bytes) < 4:
                    return None
                height, width = struct.unpack(">HH", size_bytes)
                return width, height
            if code == 0xD9 or code == 0xDA:
                return None
            if code == 0x01 or 0xD0 <= code <= 0xD9:
                continue
            length_bytes = handle.read(2)
            if len(length_bytes) < 2:
                return None
            length = struct.unpack(">H", length_bytes)[0]
            if length < 2:
                return None
            if len(handle.read(length - 2)) < length - 2:
                return None


def main() -> None:
    if len(sys.argv) != 3:
        fail("使い方: python3 scripts/optimize_image.py 元画像.jpg images/05-name.jpg")
    src = Path(sys.argv[1])
    dest = Path(sys.argv[2])
    if not src.is_file():
        fail(f"元画像が見つかりません: {src}")

    size = jpeg_size(src)
    if size is None:
        if src.read_bytes()[:2] != b"\xff\xd8":
            refuse(f"JPEG ではありません: {src}")
        refuse(f"画像の寸法を読めません: {src}")
    width, height = size
    if width > FULL_MAX_WIDTH:
        refuse(f"幅が {width}px です（上限は {FULL_MAX_WIDTH}px）: {src}")

    if src.resolve() != dest.resolve():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        if src.read_bytes() != dest.read_bytes():
            fail(f"コピー後のバイト列が原本と一致しません: {dest}")
    copied = dest.stat().st_size
    print(
        f"そのままコピーしました: {dest} （{width}×{height}px、{copied}バイト）。"
        "再エンコードしていないので、C2PA は残ります。"
    )


if __name__ == "__main__":
    main()
