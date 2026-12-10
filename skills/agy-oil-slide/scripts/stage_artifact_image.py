#!/usr/bin/env python3
"""Ingest and validate Antigravity image-generator outputs into a deck workspace.

Antigravity's native image-generator subagent writes .jpg/.png files into the
conversation's artifact directory. This helper converts/copies them cleanly into
<deck>/assets/reference/sN.png (or assets/plates/sN-bg.png), checks target aspect
ratio, reports file size, and optionally compresses oversized (>2 MiB) references.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image

RATIO_MAP: dict[str, float] = {
    "16:9": 16.0 / 9.0,
    "3:4": 3.0 / 4.0,
    "9:16": 9.0 / 16.0,
    "1:1": 1.0,
    "4:3": 4.0 / 3.0,
}


def stage_image(
    src: Path,
    out: Path,
    *,
    ratio: str = "16:9",
    tolerance: float = 0.08,
) -> dict[str, Any]:
    if not src.is_file():
        raise FileNotFoundError(f"Source image not found: {src}")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    actual_ratio = w / float(h)
    expected = RATIO_MAP.get(ratio, 16.0 / 9.0)
    ratio_diff = abs(actual_ratio - expected) / expected
    ratio_ok = ratio_diff <= tolerance

    out.parent.mkdir(parents=True, exist_ok=True)
    ext = out.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        im.save(out, format="JPEG", quality=92, optimize=True)
    elif ext == ".webp":
        im.save(out, format="WEBP", quality=92)
    else:
        im.save(out, format="PNG", optimize=True)

    size_bytes = out.stat().st_size
    warnings: list[str] = []
    if not ratio_ok:
        warnings.append(
            f"Aspect ratio mismatch: image is {w}x{h} ({actual_ratio:.3f}), "
            f"expected {ratio} ({expected:.3f})."
        )
    if size_bytes > 2 * 1024 * 1024:
        warnings.append(
            f"Output file is {size_bytes / (1024 * 1024):.2f} MiB (>2 MiB); "
            "run prepare_plate.py prepare-ref before passing as reference image."
        )

    return {
        "ok": True,
        "src": str(src),
        "out": str(out),
        "size": [w, h],
        "ratio": ratio,
        "actual_ratio": round(actual_ratio, 4),
        "ratio_ok": ratio_ok,
        "bytes": size_bytes,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage Antigravity image-generator artifact into deck.")
    parser.add_argument("--src", required=True, help="Source image path from image-generator")
    parser.add_argument("--out", required=True, help="Destination path in deck (e.g. assets/reference/s1.png)")
    parser.add_argument("--ratio", default="16:9", choices=sorted(RATIO_MAP.keys()), help="Expected aspect ratio")
    parser.add_argument("--json", action="store_true", help="Print JSON result")
    args = parser.parse_args()

    res = stage_image(Path(args.src), Path(args.out), ratio=args.ratio)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Staged {res['out']} ({res['size'][0]}x{res['size'][1]}, {res['bytes']} bytes)")
        for w in res["warnings"]:
            print(f"WARN: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
