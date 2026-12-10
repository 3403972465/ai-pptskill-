#!/usr/bin/env python3
"""Zero-quota deterministic clean-plate extractor for Oil Slide for Antigravity.

When slide text rests on a quiet textured paper or solid color zone (not overlapping
complex foreground illustration), this script removes text cleanly in <0.3s using
seamless mirrored texture tiling sampled from the slide's own background — preserving
100% pixel fidelity of diagrams, rulers, and illustrations with zero AI quota cost
and zero geometry drift.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


def parse_box(spec: str) -> tuple[int, int, int, int]:
    parts = [int(round(float(p.strip()))) for p in spec.split(",")]
    if len(parts) != 4:
        raise ValueError(f"Expected x0,y0,x1,y1 box, got: {spec!r}")
    x0, y0, x1, y1 = parts
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"Invalid non-positive box: {spec!r}")
    return x0, y0, x1, y1


def parse_coord_space(spec: str | None) -> tuple[int, int] | None:
    if not spec:
        return None
    m = re.match(r"^\s*(\d+)\s*[xX]\s*(\d+)\s*$", spec)
    if not m:
        raise ValueError(f"Invalid --coord-space {spec!r}, expected WxH (e.g. 1920x1080)")
    return int(m.group(1)), int(m.group(2))


def scale_box(
    box: tuple[int, int, int, int],
    img_w: int,
    img_h: int,
    coord_space: tuple[int, int] | None,
) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = box
    if coord_space:
        cw, ch = coord_space
        sx, sy = img_w / float(cw), img_h / float(ch)
        x0, y0, x1, y1 = (
            int(round(x0 * sx)),
            int(round(y0 * sy)),
            int(round(x1 * sx)),
            int(round(y1 * sy)),
        )
    return (
        max(0, min(img_w, x0)),
        max(0, min(img_h, y0)),
        max(0, min(img_w, x1)),
        max(0, min(img_h, y1)),
    )


def tile_seamless(patch: np.ndarray, h: int, w: int) -> np.ndarray:
    """Reflect-tile a clean background sample so boundaries are 100% C0-seamless."""
    tile_x = np.concatenate([patch, patch[:, ::-1, :]], axis=1)
    tile = np.concatenate([tile_x, tile_x[::-1, :, :]], axis=0)
    th, tw, _ = tile.shape
    ry = (h + th - 1) // th
    rx = (w + tw - 1) // tw
    return np.tile(tile, (ry, rx, 1))[:h, :w, :]


def auto_find_clean_patch(
    im: np.ndarray,
    exclude_boxes: list[tuple[int, int, int, int]] | None = None,
    patch_w: int = 220,
    patch_h: int = 80,
) -> tuple[int, int, int, int]:
    """Locate the calmest, lowest-variance textured background patch outside excluded regions."""
    h, w, _ = im.shape
    pw = min(patch_w, max(32, w // 5))
    ph = min(patch_h, max(24, h // 8))
    excluded = np.zeros((h, w), dtype=bool)
    for x0, y0, x1, y1 in exclude_boxes or []:
        excluded[y0:y1, x0:x1] = True

    best_score = float("inf")
    best_box = (0, 0, pw, ph)
    step_y = max(16, ph // 2)
    step_x = max(24, pw // 2)

    # Estimate global border median background color
    border = np.concatenate(
        [
            im[:12, :, :].reshape(-1, 3),
            im[-12:, :, :].reshape(-1, 3),
            im[:, :12, :].reshape(-1, 3),
            im[:, -12:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    bg_med = np.median(border, axis=0)

    for y in range(16, max(17, h - ph - 16), step_y):
        for x in range(16, max(17, w - pw - 16), step_x):
            if excluded[y : y + ph, x : x + pw].any():
                continue
            cand = im[y : y + ph, x : x + pw].astype(np.float32)
            # Combine variance + distance to global border background color
            std_val = float(cand.std())
            color_dist = float(np.linalg.norm(cand.mean(axis=(0, 1)) - bg_med))
            max_outlier = float(np.percentile(np.abs(cand - cand.mean(axis=(0, 1))).max(axis=2), 99))
            score = std_val * 2.5 + max_outlier * 1.5 + color_dist * 0.6
            if score < best_score:
                best_score = score
                best_box = (x, y, x + pw, y + ph)
    return best_box


def build_clean_plate(
    src_path: Path,
    out_path: Path,
    *,
    wipe_boxes: list[tuple[int, int, int, int]] | None = None,
    sample_box: tuple[int, int, int, int] | None = None,
    coord_space: tuple[int, int] | None = None,
    feather: int = 6,
    uniform_bg: bool = False,
) -> dict[str, Any]:
    im = np.array(Image.open(src_path).convert("RGB"))
    h, w, _ = im.shape

    scaled_wipes = [scale_box(b, w, h, coord_space) for b in (wipe_boxes or [])]
    if sample_box is not None:
        sx0, sy0, sx1, sy1 = scale_box(sample_box, w, h, coord_space)
    else:
        sx0, sy0, sx1, sy1 = auto_find_clean_patch(im, exclude_boxes=scaled_wipes)

    patch = im[sy0:sy1, sx0:sx1].copy()
    bg_full = tile_seamless(patch, h, w)

    if uniform_bg:
        out = bg_full
        wiped_area_pct = 100.0
    else:
        out = im.copy().astype(np.float32)
        bg_f = bg_full.astype(np.float32)
        mask_total = np.zeros((h, w), dtype=bool)
        for x0, y0, x1, y1 in scaled_wipes:
            out[y0:y1, x0:x1] = bg_f[y0:y1, x0:x1]
            mask_total[y0:y1, x0:x1] = True
            if feather > 0:
                # Feather outer edges that don't touch image border
                if x0 > 0:
                    f0 = max(0, x0 - feather)
                    span = x0 - f0
                    for i, x in enumerate(range(f0, x0)):
                        a = (i + 1) / float(span + 1)
                        out[y0:y1, x] = (1 - a) * out[y0:y1, x] + a * bg_f[y0:y1, x]
                if x1 < w:
                    f1 = min(w, x1 + feather)
                    span = f1 - x1
                    for i, x in enumerate(range(x1, f1)):
                        a = 1.0 - (i + 1) / float(span + 1)
                        out[y0:y1, x] = (1 - a) * out[y0:y1, x] + a * bg_f[y0:y1, x]
                if y0 > 0:
                    f0 = max(0, y0 - feather)
                    span = y0 - f0
                    for i, y in enumerate(range(f0, y0)):
                        a = (i + 1) / float(span + 1)
                        out[y, x0:x1] = (1 - a) * out[y, x0:x1] + a * bg_f[y, x0:x1]
                if y1 < h:
                    f1 = min(h, y1 + feather)
                    span = f1 - y1
                    for i, y in enumerate(range(y1, f1)):
                        a = 1.0 - (i + 1) / float(span + 1)
                        out[y, x0:x1] = (1 - a) * out[y, x0:x1] + a * bg_f[y, x0:x1]
        out = np.round(np.clip(out, 0, 255)).astype(np.uint8)
        wiped_area_pct = round(100.0 * float(mask_total.sum()) / float(h * w), 2)

    # Ghost-residue check inside wiped boxes
    patch_med = np.median(patch.reshape(-1, 3), axis=0)
    max_residue = 0.0
    if not uniform_bg:
        for x0, y0, x1, y1 in scaled_wipes:
            diff = np.abs(out[y0:y1, x0:x1].astype(np.float32) - patch_med).max(axis=2)
            max_residue = max(max_residue, float(np.percentile(diff, 99.5)))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(out_path)
    return {
        "ok": True,
        "src": str(src_path),
        "out": str(out_path),
        "size": [w, h],
        "mode": "uniform_bg" if uniform_bg else "region_wipe",
        "sample_box_px": [sx0, sy0, sx1, sy1],
        "wiped_boxes_px": [list(b) for b in scaled_wipes],
        "wiped_area_pct": wiped_area_pct,
        "ghost_residue_p995": round(max_residue, 2),
        "ghost_free": max_residue < 18.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic zero-quota clean-plate extractor for quiet-zone slide text."
    )
    parser.add_argument("--src", required=True, help="Source reference slide PNG/JPG")
    parser.add_argument("--out", required=True, help="Output clean plate PNG path")
    parser.add_argument(
        "--wipe",
        action="append",
        default=[],
        help="Box to wipe as x0,y0,x1,y1 (repeatable; in --coord-space or source px)",
    )
    parser.add_argument(
        "--sample",
        default=None,
        help="Optional background sample box x0,y0,x1,y1 (auto-detected if omitted)",
    )
    parser.add_argument(
        "--coord-space",
        default=None,
        help="Optional logical canvas space such as 1920x1080 or 1080x1440",
    )
    parser.add_argument("--feather", type=int, default=6, help="Edge feather radius in source px")
    parser.add_argument(
        "--uniform-bg",
        action="store_true",
        help="Generate a full-canvas seamless textured background plate from the clean sample",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON summary")
    args = parser.parse_args()

    if not args.uniform_bg and not args.wipe:
        parser.error("Provide at least one --wipe x0,y0,x1,y1 box or pass --uniform-bg.")

    result = build_clean_plate(
        Path(args.src),
        Path(args.out),
        wipe_boxes=[parse_box(w) for w in args.wipe],
        sample_box=parse_box(args.sample) if args.sample else None,
        coord_space=parse_coord_space(args.coord_space),
        feather=max(0, args.feather),
        uniform_bg=args.uniform_bg,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Saved clean plate -> {result['out']} (ghost_free={result['ghost_free']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
