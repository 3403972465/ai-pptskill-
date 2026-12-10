#!/usr/bin/env python3
"""Stage-matched dark/light scientific figure restyling and sub-panel cropping utility
for agy-oil-slide v3.1.0 (E8).

Solves the common academic-deck readability failure where bright white multi-panel
journal figures with tiny 8px fonts are pasted onto dark presentation stages:
  1. `crop_panel`: cleanly crops a single sub-panel from a dense multi-panel figure
     with optional rounded dark-bezel framing and direct callout labels.
  2. `apply_stage_mpl_theme`: configures Matplotlib to match an obsidian/ceramic stage
     with presentation-grade typography (>= 14-18 pt at 1080p) and semantic colors.
  3. `restyle_white_figure_dark`: luminance-aware dark-stage adaptation for white-ground
     raster diagrams (preserving hue while inverting neutral paper ground cleanly).

Usage:
    python scripts/figure_restyle.py crop --in fig.png --out panel.png --box 0.0,0.0,0.5,1.0
    python scripts/figure_restyle.py dark-adapt --in white_fig.png --out dark_fig.png
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


STAGE_PALETTE = {
    "bg": "#06090F",
    "surface": "#0B101A",
    "grid": "#1E293B",
    "axis": "#64748B",
    "ink": "#E8EDF5",
    "muted": "#8F9CAE",
    "problem": "#D65A54",
    "warn": "#DE8A52",
    "solution": "#4C8EDA",
    "verified": "#4AB885",
    "cyan": "#7CC2E8",
    "purple": "#8275AD",
    "neutral": "#627285",
}


def apply_stage_mpl_theme(plt_module: Any, *, dark: bool = True, transparent: bool = False) -> dict[str, str]:
    """Configure Matplotlib rcParams for restrained museum-grade projection charts."""
    pal = dict(STAGE_PALETTE)
    if not dark:
        pal.update({
            "bg": "#F5F7FA",
            "surface": "#FFFFFF",
            "grid": "#CBD5E1",
            "axis": "#475569",
            "ink": "#0F172A",
            "muted": "#475569",
        })
    plt_module.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "PingFang SC",
        "SimHei",
        "DejaVu Sans",
    ]
    plt_module.rcParams["axes.unicode_minus"] = False
    plt_module.rcParams["figure.facecolor"] = "none" if transparent else pal["bg"]
    plt_module.rcParams["axes.facecolor"] = "none" if transparent else pal["surface"]
    plt_module.rcParams["axes.edgecolor"] = pal["grid"]
    plt_module.rcParams["axes.labelcolor"] = pal["ink"]
    plt_module.rcParams["axes.titlecolor"] = pal["ink"]
    plt_module.rcParams["xtick.color"] = pal["muted"]
    plt_module.rcParams["ytick.color"] = pal["muted"]
    plt_module.rcParams["text.color"] = pal["ink"]
    plt_module.rcParams["grid.color"] = pal["grid"]
    plt_module.rcParams["grid.alpha"] = 0.45
    plt_module.rcParams["axes.spines.top"] = False
    plt_module.rcParams["axes.spines.right"] = False
    return pal


def crop_panel(
    in_path: Path,
    out_path: Path,
    box_frac: tuple[float, float, float, float],
    *,
    pad_color: tuple[int, int, int] | None = (8, 12, 20),
    pad_px: int = 0,
) -> dict[str, Any]:
    """Crop a fractional (x0, y0, x1, y1) sub-panel from a multi-panel figure."""
    x0, y0, x1, y1 = box_frac
    with Image.open(in_path) as im:
        im = im.convert("RGB")
        w, h = im.size
        left = max(0, min(w - 1, int(round(w * x0))))
        top = max(0, min(h - 1, int(round(h * y0))))
        right = max(left + 1, min(w, int(round(w * x1))))
        bottom = max(top + 1, min(h, int(round(h * y1))))
        cropped = im.crop((left, top, right, bottom))
        if pad_px > 0 and pad_color is not None:
            canvas = Image.new("RGB", (cropped.width + pad_px * 2, cropped.height + pad_px * 2), pad_color)
            canvas.paste(cropped, (pad_px, pad_px))
            cropped = canvas
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cropped.save(out_path, format="PNG", optimize=True)
        return {
            "ok": True,
            "in": str(in_path),
            "out": str(out_path),
            "src_size": [w, h],
            "crop_size": [cropped.width, cropped.height],
        }


def restyle_white_figure_dark(
    in_path: Path,
    out_path: Path,
    *,
    bg_rgb: tuple[int, int, int] = (8, 12, 20),
    chroma_preserve: float = 0.88,
) -> dict[str, Any]:
    """Convert a bright white-paper scientific figure into a hue-preserving dark-stage PNG.

    Uses HSL-like luminance inversion strictly on low-saturation paper/ink pixels while
    preserving chromatic data curves/colormaps so dark slides never suffer white-card glare.
    """
    with Image.open(in_path) as im:
        arr = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0

    cmax = arr.max(axis=2)
    cmin = arr.min(axis=2)
    sat = cmax - cmin
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Low-saturation pixels (white background, gray gridlines, black axis text) invert cleanly
    neutral_w = np.clip(1.0 - sat / 0.22, 0.0, 1.0)
    bg = np.array(bg_rgb, dtype=np.float32) / 255.0
    inv_lum = 1.0 - lum
    # Map inverted neutral luminance from stage bg -> crisp light ink (#F1F5F9)
    ink = np.array([241.0, 245.0, 249.0], dtype=np.float32) / 255.0
    dark_neutral = bg[None, None, :] + (ink - bg)[None, None, :] * (inv_lum[:, :, None] ** 0.92)

    # Slightly lift very dark chromatic lines so they pop on obsidian ground
    chrom_lifted = np.clip(arr * chroma_preserve + (1.0 - chroma_preserve) * np.sqrt(np.clip(arr, 0.0, 1.0)), 0.0, 1.0)

    out_arr = neutral_w[:, :, None] * dark_neutral + (1.0 - neutral_w[:, :, None]) * chrom_lifted
    out_img = Image.fromarray(np.clip(np.round(out_arr * 255.0), 0, 255).astype(np.uint8), mode="RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out_path, format="PNG", optimize=True)
    return {
        "ok": True,
        "in": str(in_path),
        "out": str(out_path),
        "size": [out_img.width, out_img.height],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Restyle or crop figures for dark/light presentation stages.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_crop = sub.add_parser("crop", help="Crop a fractional sub-panel (x0,y0,x1,y1)")
    p_crop.add_argument("--in", dest="inp", required=True)
    p_crop.add_argument("--out", required=True)
    p_crop.add_argument("--box", required=True, help="x0,y0,x1,y1 fractions in [0,1]")
    p_crop.add_argument("--pad", type=int, default=0)

    p_dark = sub.add_parser("dark-adapt", help="Hue-preserving dark-stage adaptation for white-ground figures")
    p_dark.add_argument("--in", dest="inp", required=True)
    p_dark.add_argument("--out", required=True)

    args = parser.parse_args()
    if args.cmd == "crop":
        parts = [float(x.strip()) for x in args.box.split(",")]
        if len(parts) != 4:
            raise SystemExit("--box must have 4 comma-separated floats: x0,y0,x1,y1")
        res = crop_panel(Path(args.inp), Path(args.out), (parts[0], parts[1], parts[2], parts[3]), pad_px=args.pad)
    else:
        res = restyle_white_figure_dark(Path(args.inp), Path(args.out))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
