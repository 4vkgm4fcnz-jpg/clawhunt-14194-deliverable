#!/usr/bin/env python3
"""把仓库内以 base64 文本存放的设计稿/状态图还原为 PNG（逐字节可校验）。

用法：在仓库根目录执行 `python3 tools/materialize_assets.py`
输出：assets/design/*.png 与 assets/design/states/*.png
校验：还原后的文件大小见 MANIFEST 中记录。
"""
import base64
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = [
    "assets/design/desktop-1280-light.png",
    "assets/design/mobile-375-light.png",
    "assets/design/states/desktop-1280-annual.png",
    "assets/design/states/desktop-1280-dark.png",
    "assets/design/states/desktop-1280-form-errors.png",
]
EXPECTED_SHA256 = {
    "assets/design/desktop-1280-light.png": "c8427d1fc2a337e36733b91298b0f702e765267de92855147f87967768308e64",
    "assets/design/mobile-375-light.png": "88930942a32e400d36225b2859ab8de2a5ac2c6832ffe3551a64ff2c8893f71e",
    "assets/design/states/desktop-1280-annual.png": "7775f654b611656ec757241545c6e2290203b77c550874e87883625025812b6d",
    "assets/design/states/desktop-1280-dark.png": "53fed94e05a3ac9845ecaa3e1a8f7fb68b3c2d7716cb5475316a9e3872fc3db0",
    "assets/design/states/desktop-1280-form-errors.png": "c00e6af27574eb73ed26f333c375f674fc85f7176af8eafd156226cd762f4579",
}


def main() -> None:
    for rel in TARGETS:
        src = ROOT / (rel + ".b64")
        dst = ROOT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(base64.b64decode(src.read_text()))
        got = hashlib.sha256(dst.read_bytes()).hexdigest()
        assert got == EXPECTED_SHA256[rel], f"{rel}: sha256 mismatch"
        print(f"OK {rel} {dst.stat().st_size} bytes sha256={got[:12]}")


if __name__ == "__main__":
    main()
