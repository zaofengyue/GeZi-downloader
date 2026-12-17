#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GeZi 精简发布打包脚本（仅使用 Python 标准库）。

只打包白名单内的运行必需文件，输出带顶层 GeZi/ 目录的纯净 zip。
用法：
    python tools/package_release.py --from-build --out artifacts
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import zipfile

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

REQUIRED_BINARIES = [
    "GeZi-download.exe",
    "GeZi-download.exe.config",
    "GeZi.Core.dll",
    "GeZi.Application.dll",
    "GeZi.DownloadEngine.dll",
    "GeZi.Providers.dll",
    # HTTP/2 传输层必需依赖
    "System.Net.Http.WinHttpHandler.dll",
    "System.Buffers.dll",
    "System.Memory.dll",
    "System.Numerics.Vectors.dll",
    "System.Runtime.CompilerServices.Unsafe.dll",
]

OPTIONAL_BINARIES = [
    # 夸克 / UC 的 TLS 桥接与 VC 运行库
    "libssl-3-x64.dll",
    "libcrypto-3-x64.dll",
    "vcruntime140.dll",
    "vcruntime140_1.dll",
    # 二维码解码
    "zxing.dll",
    # 四网盘内嵌登录（WebView2 托管库与 loader，不含 Runtime）
    "Microsoft.Web.WebView2.Core.dll",
    "Microsoft.Web.WebView2.Wpf.dll",
    "WebView2Loader.dll",
]

TOP_LEVEL_DIR = "GeZi"


def read_version(repo_root: str) -> str:
    csproj = os.path.join(repo_root, "src", "GeZi", "GeZi.csproj")
    try:
        with open(csproj, "r", encoding="utf-8-sig") as f:
            text = f.read()
    except OSError:
        return "0.0.0"
    m = re.search(r"<Version>\s*([^<\s]+)\s*</Version>", text)
    return m.group(1) if m else "0.0.0"


def main() -> int:
    parser = argparse.ArgumentParser(description="打包 GeZi 纯净运行压缩包")
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--from-build", action="store_true", help="从 src/GeZi/bin/Release/net48 打包")
    src_group.add_argument("--from-dir", help="从指定目录打包")
    parser.add_argument("--out", default="artifacts", help="输出目录（默认 artifacts）")
    parser.add_argument("--version", default="", help="可选：覆盖包名中的版本号（不带 v 前缀）")
    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src_dir = os.path.join(repo_root, "src", "GeZi", "bin", "Release", "net48") if args.from_build else os.path.abspath(args.from_dir)
    if not os.path.isdir(src_dir):
        print(f"[错误] 找不到构建输出目录：{src_dir}", file=sys.stderr)
        return 1

    stage: list[tuple[str, str]] = []
    missing: list[str] = []
    for name in REQUIRED_BINARIES:
        path = os.path.join(src_dir, name)
        if os.path.isfile(path):
            stage.append((name, path))
        else:
            missing.append(name)

    if missing:
        print("[错误] 缺少必需运行文件：" + ", ".join(missing), file=sys.stderr)
        return 1

    for name in OPTIONAL_BINARIES:
        path = os.path.join(src_dir, name)
        if os.path.isfile(path):
            stage.append((name, path))
        else:
            print(f"[提示] 可选依赖不存在，已跳过：{name}")

    version = args.version.lstrip("vV").strip() if args.version else read_version(repo_root)
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)
    zip_name = f"GeZi-v{version}-win-x64.zip"
    zip_path = os.path.join(out_dir, zip_name)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr(f"{TOP_LEVEL_DIR}/", b"")
        for name, path in stage:
            zf.write(path, arcname=f"{TOP_LEVEL_DIR}/{name}")

    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"[完成] 已打包 {len(stage)} 个文件 -> {zip_path} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
