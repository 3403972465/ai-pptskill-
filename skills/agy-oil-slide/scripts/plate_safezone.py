#!/usr/bin/env python3
"""Studio Plate Safe-Zone & Quality Auditor for agy-oil-slide v2.4.0.

Measures exact pixel luminance boundaries of bespoke 2K studio background plates so
slide typography and Bento telemetry never collide with sculptural hero visuals, and
flags low-resolution upscaling or Floyd-Steinberg speckle noise before PPTX compilation.

Usage:
    python scripts/plate_safezone.py <plate.png> [--polarity auto|dark|light] [--json]
    python scripts/plate_safezone.py <plate.png> --check-rect 84,138,876,890 --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


def _compute_luminance(arr: np.ndarray) -> np.ndarray:
    return 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]


def _estimate_speckle_score(lum: np.ndarray, quiet_mask: np.ndarray) -> float:
    """Estimate high-frequency local salt-and-pepper noise inside quiet regions.

    Clean obsidian/ceramic plates score < 1.0; heavily Floyd-Steinberg-dithered dark
    GIF frames typically spike well above 3.5.
    """
    if quiet_mask.shape[0] < 4 or quiet_mask.shape[1] < 4:
        return 0.0
    lap = (
        np.abs(lum[1:-1, 1:-1] - lum[:-2, 1:-1])
        + np.abs(lum[1:-1, 1:-1] - lum[2:, 1:-1])
        + np.abs(lum[1:-1, 1:-1] - lum[1:-1, :-2])
        + np.abs(lum[1:-1, 1:-1] - lum[1:-1, 2:])
    ) * 0.25
    inner_mask = quiet_mask[1:-1, 1:-1]
    if not np.any(inner_mask):
        return 0.0
    return float(np.mean(lap[inner_mask]))


def analyze_plate(
    image_path: Path,
    *,
    polarity: str = "auto",
    canvas_w: int = 1920,
    canvas_h: int = 1080,
    dark_threshold: float = 18.0,
    light_threshold: float = 232.0,
    check_rects: list[tuple[int, int, int, int]] | None = None,
) -> dict[str, Any]:
    """Analyze a studio background plate's resolution, quiet zones, artwork bounds, and noise."""
    p = Path(image_path)
    if not p.exists():
        return {"ok": False, "error": f"File not found: {p}"}

    with Image.open(p) as im:
        orig_w, orig_h = im.size
        is_animated = bool(getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) > 1)
        fmt = (im.format or p.suffix.lstrip(".")).upper()
        rgb = im.convert("RGB")
        arr = np.asarray(rgb, dtype=np.float32)

    lum = _compute_luminance(arr)
    center_lum = float(np.mean(lum[orig_h // 5 : (4 * orig_h) // 5, orig_w // 5 : (4 * orig_w) // 5]))

    pol = polarity.lower().strip()
    if pol not in ("dark", "light"):
        pol = "dark" if center_lum < 128.0 else "light"

    if pol == "dark":
        active_mask = lum > dark_threshold
        quiet_mask = ~active_mask
    else:
        active_mask = lum < light_threshold
        quiet_mask = ~active_mask

    scale_x = canvas_w / float(orig_w)
    scale_y = canvas_h / float(orig_h)

    # Measure pure quiet margins on all four sides (in 1920x1080 canvas coordinates)
    col_active = np.any(active_mask, axis=0)
    row_active = np.any(active_mask, axis=1)

    def _first_true(vec: np.ndarray) -> int:
        idx = np.where(vec)[0]
        return int(idx[0]) if len(idx) else len(vec)

    def _last_true(vec: np.ndarray) -> int:
        idx = np.where(vec)[0]
        return int(idx[-1]) if len(idx) else -1

    # Tolerate <1.5% stray edge pixels when computing clean band spans
    col_ratio = np.mean(active_mask, axis=0)
    row_ratio = np.mean(active_mask, axis=1)
    sig_cols = col_ratio > 0.015
    sig_rows = row_ratio > 0.015

    left_quiet_px = int(round(_first_true(sig_cols) * scale_x))
    right_active_end = _last_true(sig_cols)
    right_quiet_start_px = int(round((right_active_end + 1) * scale_x)) if right_active_end >= 0 else 0
    right_quiet_px = max(0, canvas_w - right_quiet_start_px)

    top_quiet_px = int(round(_first_true(sig_rows) * scale_y))
    bottom_active_end = _last_true(sig_rows)
    bottom_quiet_start_px = int(round((bottom_active_end + 1) * scale_y)) if bottom_active_end >= 0 else 0
    bottom_quiet_px = max(0, canvas_h - bottom_quiet_start_px)

    # Exact artwork focal bounding box
    if np.any(active_mask):
        ys, xs = np.where(active_mask)
        art_bbox = {
            "x": int(round(int(xs.min()) * scale_x)),
            "y": int(round(int(ys.min()) * scale_y)),
            "w": int(round((int(xs.max()) - int(xs.min()) + 1) * scale_x)),
            "h": int(round((int(ys.max()) - int(ys.min()) + 1) * scale_y)),
        }
    else:
        art_bbox = None

    quiet_ratio = float(np.mean(quiet_mask))
    speckle = round(_estimate_speckle_score(lum, quiet_mask), 3)

    warnings: list[str] = []
    if orig_w < 1280 or orig_h < 720:
        warnings.append(
            f"Low-resolution plate ({orig_w}x{orig_h}): upscaling to {canvas_w}x{canvas_h} "
            f"({scale_x:.2f}x) degrades studio sharpness; regenerate at >=1280x720 or 2K PNG."
        )
    if is_animated and fmt == "GIF" and pol == "dark" and speckle >= 1.8:
        warnings.append(
            f"Animated dark GIF shows dithering speckle noise ({speckle:.2f}); "
            f"re-bake with diy_motion_studio.py --dither none or use a 2K lossless PNG plate."
        )
    elif speckle >= 3.0:
        warnings.append(f"High quiet-zone grain/speckle detected ({speckle:.2f}).")

    # Optional rectangle collision checks (in 1920x1080 coordinates)
    rect_checks: list[dict[str, Any]] = []
    for rx, ry, rw, rh in check_rects or []:
        x0 = max(0, min(orig_w, int(round(rx / scale_x))))
        x1 = max(x0 + 1, min(orig_w, int(round((rx + rw) / scale_x))))
        y0 = max(0, min(orig_h, int(round(ry / scale_y))))
        y1 = max(y0 + 1, min(orig_h, int(round((ry + rh) / scale_y))))
        patch_active = active_mask[y0:y1, x0:x1]
        overlap_pct = round(float(np.mean(patch_active)) * 100.0, 2) if patch_active.size else 0.0
        patch_lum = lum[y0:y1, x0:x1]
        rect_checks.append(
            {
                "rect": [rx, ry, rw, rh],
                "overlap_pct": overlap_pct,
                "mean_lum": round(float(np.mean(patch_lum)), 1) if patch_lum.size else 0.0,
                "safe": overlap_pct <= 3.0,
            }
        )

    # Recommend optimal editorial layout archetype from quiet-zone geometry
    if left_quiet_px >= 820:
        recommended_layout = "left-quiet-hero-split"
    elif right_quiet_px >= 820:
        recommended_layout = "right-quiet-hero-split"
    elif top_quiet_px >= 540:
        recommended_layout = "top-quiet-horizon-finale"
    elif top_quiet_px >= 220 and bottom_quiet_px >= 320:
        recommended_layout = "middle-band-cutaway-stage"
    elif quiet_ratio >= 0.78:
        recommended_layout = "full-center-editorial-stage"
    else:
        recommended_layout = "custom-measured-stage"

    return {
        "ok": True,
        "path": str(p),
        "format": fmt,
        "animated": is_animated,
        "size": [orig_w, orig_h],
        "canvas": [canvas_w, canvas_h],
        "polarity": pol,
        "center_mean_lum": round(center_lum, 1),
        "quiet_ratio_pct": round(quiet_ratio * 100.0, 1),
        "quiet_bands_px": {
            "left_w": left_quiet_px,
            "right_w": right_quiet_px,
            "top_h": top_quiet_px,
            "bottom_h": bottom_quiet_px,
        },
        "artwork_bbox_px": art_bbox,
        "speckle_score": speckle,
        "recommended_layout": recommended_layout,
        "rect_checks": rect_checks,
        "warnings": warnings,
        "studio_grade_ok": len(warnings) == 0 and all(rc["safe"] for rc in rect_checks),
    }


def _parse_rect(raw: str) -> tuple[int, int, int, int]:
    parts = [int(round(float(x.strip()))) for x in raw.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("Rect must be x,y,w,h")
    return (parts[0], parts[1], parts[2], parts[3])


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="Analyze 2K studio plate quiet zones, artwork bounds, and noise.")
    parser.add_argument("plate", help="Path to background plate image (.png/.jpg/.gif)")
    parser.add_argument("--polarity", choices=["auto", "dark", "light"], default="auto")
    parser.add_argument("--canvas-w", type=int, default=1920)
    parser.add_argument("--canvas-h", type=int, default=1080)
    parser.add_argument("--check-rect", action="append", type=_parse_rect, default=[], help="Check x,y,w,h text box overlap")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    res = analyze_plate(
        Path(args.plate),
        polarity=args.polarity,
        canvas_w=args.canvas_w,
        canvas_h=args.canvas_h,
        check_rects=args.check_rect,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if not res.get("ok"):
            print(f"ERROR: {res.get('error')}", file=sys.stderr)
            return 1
        qb = res["quiet_bands_px"]
        print(
            f"Plate: {Path(res['path']).name} ({res['size'][0]}x{res['size'][1]} {res['format']}, {res['polarity']}) | "
            f"Quiet: {res['quiet_ratio_pct']}% | Layout: {res['recommended_layout']} | Speckle: {res['speckle_score']}"
        )
        print(
            f"Quiet bands (1920x1080): left={qb['left_w']}px, right={qb['right_w']}px, "
            f"top={qb['top_h']}px, bottom={qb['bottom_h']}px | Artwork bbox: {res['artwork_bbox_px']}"
        )
        for rc in res["rect_checks"]:
            status = "SAFE" if rc["safe"] else "COLLISION"
            print(f"  Rect {rc['rect']}: overlap={rc['overlap_pct']}% (lum={rc['mean_lum']}) -> {status}")
        for w in res["warnings"]:
            print(f"  WARN: {w}")
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
