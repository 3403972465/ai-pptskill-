#!/usr/bin/env python3
"""Environment & dependency health check for Oil Slide for Antigravity (agy-oil-slide).

Checks Python runtime, core packages (Pillow, python-pptx, Playwright + Chromium),
PDF rasterizers (pypdfium2 / PyMuPDF / pdftoppm), LibreOffice (preferring soffice.com
on Windows), Node.js 22+, and slender CJK fonts across Windows / macOS / Linux.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _module_version(name: str) -> str | None:
    try:
        from importlib.metadata import version

        return version(name)
    except Exception:
        return None


def _find_soffice() -> tuple[str | None, str]:
    if sys.platform == "win32":
        candidates = (
            (shutil.which("soffice.com"), "soffice.com (PATH)"),
            ("C:/Program Files/LibreOffice/program/soffice.com", "soffice.com"),
            ("C:/Program Files (x86)/LibreOffice/program/soffice.com", "soffice.com (x86)"),
            (shutil.which("soffice"), "soffice (PATH)"),
            ("C:/Program Files/LibreOffice/program/soffice.exe", "soffice.exe"),
        )
    else:
        candidates = (
            (shutil.which("soffice"), "soffice (PATH)"),
            (shutil.which("libreoffice"), "libreoffice (PATH)"),
            ("/Applications/LibreOffice.app/Contents/MacOS/soffice", "LibreOffice.app"),
            ("/usr/bin/soffice", "/usr/bin/soffice"),
        )
    for path, label in candidates:
        if path and Path(path).is_file():
            return str(path), label
    return None, "missing"


def _check_playwright_chromium() -> tuple[bool, str]:
    if not _has_module("playwright"):
        return False, "playwright package not installed"
    # Fast filesystem probe first to avoid launching a browser during quick doctor checks
    cache_roots = []
    if env_path := os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        cache_roots.append(Path(env_path))
    if sys.platform == "win32":
        local_app = os.environ.get("LOCALAPPDATA")
        if local_app:
            cache_roots.append(Path(local_app) / "ms-playwright")
    elif sys.platform == "darwin":
        cache_roots.append(Path.home() / "Library" / "Caches" / "ms-playwright")
    else:
        cache_roots.append(Path.home() / ".cache" / "ms-playwright")

    for root in cache_roots:
        if root.is_dir():
            matches = sorted(root.glob("chromium-*")) + sorted(root.glob("chromium_headless_shell-*"))
            if matches:
                return True, f"found {matches[-1].name} in {root}"
    return False, "Chromium binary not found (run: python -m playwright install chromium)"


def _check_node() -> tuple[bool, str]:
    node = shutil.which("node")
    if not node and sys.platform == "win32":
        for cand in (
            Path("C:/Program Files/nodejs/node.exe"),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "nodejs" / "node.exe",
        ):
            if cand.is_file():
                node = str(cand)
                break
    if not node:
        return False, "node not found (optional unless using scripts/oiloil-image.mjs)"
    try:
        out = subprocess.check_output([node, "--version"], text=True, timeout=5).strip()
        major = int(out.lstrip("v").split(".")[0])
        return major >= 22, f"{out} ({node})" + ("" if major >= 22 else " — Node 22+ recommended")
    except Exception as exc:
        return False, f"failed to query node: {exc}"


def _check_cjk_fonts() -> tuple[bool, list[str]]:
    found: list[str] = []
    if sys.platform == "win32":
        fonts_dir = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        probes = {
            "Noto Sans SC": ("NotoSansSC-VF.ttf", "NotoSansSC-Regular.ttf", "NotoSansCJKsc-Regular.otf"),
            "Microsoft YaHei Light": ("msyhl.ttc",),
            "Microsoft YaHei": ("msyh.ttc",),
            "DengXian Light": ("Dengl.ttf",),
            "Noto Serif SC": ("NotoSerifSC-VF.ttf", "NotoSerifSC-Regular.ttf"),
        }
        if fonts_dir.is_dir():
            for label, files in probes.items():
                if any((fonts_dir / f).is_file() for f in files):
                    found.append(label)
    elif sys.platform == "darwin":
        for label, path in (
            ("PingFang SC", "/System/Library/Fonts/PingFang.ttc"),
            ("Hiragino Sans GB", "/System/Library/Fonts/Hiragino Sans GB.ttc"),
            ("Songti SC", "/System/Library/Fonts/Supplemental/Songti.ttc"),
        ):
            if Path(path).is_file():
                found.append(label)
    else:
        fc = shutil.which("fc-list")
        if fc:
            try:
                out = subprocess.check_output([fc, ":lang=zh", "family"], text=True, timeout=5)
                for fam in ("Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans", "WenQuanYi"):
                    if fam.lower() in out.lower():
                        found.append(fam)
            except Exception:
                pass
    return len(found) > 0, found


def run_doctor() -> dict[str, Any]:
    py_ok = sys.version_info >= (3, 10)
    pil_ok = _has_module("PIL")
    pptx_ok = _has_module("pptx")
    pw_ok = _has_module("playwright")
    chromium_ok, chromium_detail = _check_playwright_chromium()
    soffice_path, soffice_label = _find_soffice()
    soffice_ok = soffice_path is not None

    pdftoppm_path = shutil.which("pdftoppm")
    pypdfium_ok = _has_module("pypdfium2")
    pymupdf_ok = _has_module("fitz")
    pdf_raster_ok = bool(pdftoppm_path or pypdfium_ok or pymupdf_ok)
    pdf_raster_backends = [
        name
        for name, ok in (
            ("pdftoppm", bool(pdftoppm_path)),
            ("pypdfium2", pypdfium_ok),
            ("pymupdf", pymupdf_ok),
        )
        if ok
    ]

    node_ok, node_detail = _check_node()
    fonts_ok, fonts_found = _check_cjk_fonts()

    checks = [
        {
            "name": "Python 3.10+",
            "required": True,
            "ok": py_ok,
            "detail": platform.python_version(),
            "fix": None if py_ok else "Install Python 3.10+ from https://www.python.org/",
        },
        {
            "name": "Pillow",
            "required": True,
            "ok": pil_ok,
            "detail": _module_version("pillow") or ("installed" if pil_ok else "missing"),
            "fix": None if pil_ok else "pip install pillow",
        },
        {
            "name": "python-pptx",
            "required": True,
            "ok": pptx_ok,
            "detail": _module_version("python-pptx") or ("installed" if pptx_ok else "missing"),
            "fix": None if pptx_ok else "pip install python-pptx",
        },
        {
            "name": "Playwright + Chromium",
            "required": True,
            "ok": pw_ok and chromium_ok,
            "detail": (
                f"playwright {_module_version('playwright') or ''} — {chromium_detail}"
                if pw_ok
                else "playwright missing"
            ),
            "fix": None
            if (pw_ok and chromium_ok)
            else "pip install playwright && python -m playwright install chromium",
        },
        {
            "name": "LibreOffice (PPTX PDF audit)",
            "required": False,
            "ok": soffice_ok,
            "detail": f"{soffice_label}: {soffice_path}" if soffice_ok else "not installed",
            "fix": None
            if soffice_ok
            else (
                "winget install --id TheDocumentFoundation.LibreOffice"
                if sys.platform == "win32"
                else "brew install --cask libreoffice"
                if sys.platform == "darwin"
                else "sudo apt install libreoffice-impress"
            ),
        },
        {
            "name": "PDF Rasterizer (PPTX visual diff)",
            "required": False,
            "ok": pdf_raster_ok,
            "detail": ", ".join(pdf_raster_backends) if pdf_raster_backends else "none found",
            "fix": None if pdf_raster_ok else "pip install pypdfium2",
        },
        {
            "name": "Node.js 22+ (optional CLI)",
            "required": False,
            "ok": node_ok,
            "detail": node_detail,
            "fix": None
            if node_ok
            else (
                "winget install --id OpenJS.NodeJS"
                if sys.platform == "win32"
                else "brew install node"
            ),
        },
        {
            "name": "Slender CJK Fonts",
            "required": False,
            "ok": fonts_ok,
            "detail": ", ".join(fonts_found) if fonts_found else "no standard CJK fonts detected",
            "fix": None if fonts_ok else "Install Noto Sans SC (https://fonts.google.com/noto/specimen/Noto+Sans+SC)",
        },
    ]

    core_ready = all(c["ok"] for c in checks if c["required"])
    full_visual_audit_ready = core_ready and soffice_ok and pdf_raster_ok
    fixes = [c["fix"] for c in checks if c["fix"]]
    return {
        "ok": core_ready,
        "core_ready": core_ready,
        "full_visual_audit_ready": full_visual_audit_ready,
        "platform": sys.platform,
        "checks": checks,
        "suggested_fixes": fixes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check agy-oil-slide runtime dependencies.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    parser.add_argument("--no-fail", action="store_true", help="Always exit 0 (useful for informational CI steps).")
    args = parser.parse_args()

    report = run_doctor()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if (args.no_fail or report["core_ready"]) else 1

    print("Oil Slide for Antigravity — Environment Doctor")
    print("=" * 64)
    for item in report["checks"]:
        badge = "PASS" if item["ok"] else ("FAIL" if item["required"] else "WARN")
        req = "required" if item["required"] else "optional"
        print(f"[{badge:4s}] {item['name']:<32s} ({req})  {item['detail']}")
        if item["fix"]:
            print(f"       -> Fix: {item['fix']}")
    print("-" * 64)
    if report["full_visual_audit_ready"]:
        print("Status: READY (core build + full HTML/PPTX visual diff enabled)")
    elif report["core_ready"]:
        print("Status: CORE READY (HTML & PPTX build ready; optional audit tools missing)")
    else:
        print("Status: ACTION NEEDED (install required dependencies above)")
    return 0 if (args.no_fail or report["core_ready"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
