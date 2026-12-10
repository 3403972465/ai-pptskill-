#!/usr/bin/env python3
"""Generate WPS-universal seamless looping animated GIF cinema backdrops inspired by
'The Last Boring Slide' (zero codec dependency, auto-plays infinitely in WPS Office,
Microsoft PowerPoint, Apple Keynote, and LibreOffice Impress).
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _periodic_fbm(
    xx: np.ndarray,
    yy: np.ndarray,
    shift_x: float,
    shift_y: float = 0.0,
    freq_x: float = 2.0,
    freq_y: float = 2.0,
) -> np.ndarray:
    """Smooth seamless periodic multi-octave pseudo-FBM wave field (exact 2*pi wrap)."""
    val = np.zeros_like(xx, dtype=np.float32)
    amp = 0.5
    fx, fy = freq_x, freq_y
    phases = ((0.3, 1.1), (2.1, 0.7), (4.2, 2.9), (1.4, 5.1))
    for px, py in phases:
        ax = 2.0 * math.pi * (xx * fx - shift_x * fx) + px
        ay = 2.0 * math.pi * (yy * fy - shift_y * fy) + py
        val += amp * (0.55 * np.sin(ax) * np.cos(ay) + 0.45 * np.cos(ax * 0.7 - ay * 1.1 + px))
        fx *= 2.0
        fy *= 2.0
        amp *= 0.52
    return val


def _save_gif(frames: list[Image.Image], out_path: Path, fps: int = 16, colors: int = 192) -> dict[str, Any]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    duration_ms = max(20, int(round(1000.0 / fps)))
    # Build a shared global adaptive palette from 4 evenly spaced keyframes for flicker-free smoothness
    sample_idx = sorted({0, len(frames) // 4, len(frames) // 2, (3 * len(frames)) // 4})
    strip = Image.new("RGB", (frames[0].width, frames[0].height * len(sample_idx)))
    for row, idx in enumerate(sample_idx):
        strip.paste(frames[idx], (0, row * frames[0].height))
    palette_img = strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)

    quantized = [f.quantize(palette=palette_img, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
    return {
        "path": str(out_path),
        "frames": len(frames),
        "fps": fps,
        "size": list(frames[0].size),
        "bytes": out_path.stat().st_size,
    }


def make_scene_01_swiss_orb(w: int = 800, h: int = 450, n_frames: int = 32) -> list[Image.Image]:
    """Slide 1: Stark museum paper (#F7F7F5) + breathing Swiss vermilion red sphere (#E5231B)."""
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    aspect = w / float(h)
    rng = np.random.default_rng(101)
    grain = rng.normal(0.0, 1.1, (h, w, 3)).astype(np.float32)
    base = np.array([247.0, 247.0, 245.0], dtype=np.float32)
    red = np.array([229.0, 35.0, 27.0], dtype=np.float32)

    frames: list[Image.Image] = []
    for i in range(n_frames):
        th = 2.0 * math.pi * i / n_frames
        cx = 0.695 + 0.012 * math.cos(th)
        cy = 0.395 + 0.010 * math.sin(th)
        rad = 0.275 + 0.008 * math.sin(th)

        dx = (xx - cx) * aspect
        dy = yy - cy
        dist = np.sqrt(dx * dx + dy * dy)
        # Subtle warm paper bounce around the sphere
        halo = np.exp(-((dist - rad) / 0.14) ** 2) * (dist >= rad) * 0.045
        # Crisp anti-aliased edge
        edge = np.clip((rad - dist) / (1.8 / h), 0.0, 1.0)
        # Subtle studio top-left subtle tonal shading on the matte vermilion sphere
        shade = 1.0 + 0.06 * (-(dx / max(rad, 1e-4)) * 0.55 - (dy / max(rad, 1e-4)) * 0.65)
        sphere_col = np.clip(red[None, None, :] * shade[:, :, None], 0, 255)

        img = base[None, None, :] * (1.0 - halo[:, :, None]) + red[None, None, :] * halo[:, :, None]
        img = img * (1.0 - edge[:, :, None]) + sphere_col * edge[:, :, None]
        img = np.clip(np.round(img + grain), 0, 255).astype(np.uint8)
        frames.append(Image.fromarray(img))
    return frames


def make_scene_02_stratosphere(w: int = 800, h: int = 450, n_frames: int = 36) -> list[Image.Image]:
    """Slide 2: High-altitude azure sky + seamlessly drifting sunlit cloud sea below."""
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    rng = np.random.default_rng(202)
    grain = rng.normal(0.0, 0.9, (h, w, 3)).astype(np.float32)

    # Rich stratosphere sky gradient (top cerulean -> bright pale horizon -> warm misty lower band)
    top_sky = np.array([42.0, 96.0, 158.0], dtype=np.float32)
    mid_sky = np.array([124.0, 168.0, 212.0], dtype=np.float32)
    hor_sky = np.array([224.0, 236.0, 246.0], dtype=np.float32)
    t1 = np.clip(yy / 0.56, 0.0, 1.0) ** 0.85
    sky = top_sky * (1.0 - t1[:, :, None]) + mid_sky * t1[:, :, None]
    t2 = np.clip((yy - 0.34) / 0.36, 0.0, 1.0) ** 1.25
    sky = sky * (1.0 - t2[:, :, None]) + hor_sky * t2[:, :, None]

    cloud_hi = np.array([252.0, 253.0, 255.0], dtype=np.float32)
    cloud_sh = np.array([148.0, 174.0, 200.0], dtype=np.float32)
    cloud_deep = np.array([112.0, 138.0, 168.0], dtype=np.float32)

    frames: list[Image.Image] = []
    for i in range(n_frames):
        u = i / float(n_frames)
        # 3 parallax cloud decks below y=0.50 (strictly periodic in x)
        f_far = _periodic_fbm(xx, yy * 1.4, shift_x=u * 0.5, freq_x=2.0, freq_y=2.0)
        f_mid = _periodic_fbm(xx, yy * 1.8, shift_x=u * 1.0, freq_x=2.0, freq_y=2.0)
        f_near = _periodic_fbm(xx, yy * 2.2, shift_x=u * 2.0, freq_x=1.0, freq_y=2.0)

        img = sky.copy()
        # Far cloud deck (horizon around y=0.55)
        h_far = 0.57 + 0.048 * f_far
        m_far = np.clip((yy - h_far) / 0.045, 0.0, 1.0)
        shade_far = np.clip((yy - h_far) / 0.14, 0.0, 1.0)
        col_far = cloud_hi * (1.0 - shade_far[:, :, None] * 0.45) + cloud_sh * (shade_far[:, :, None] * 0.45)
        img = img * (1.0 - m_far[:, :, None] * 0.85) + col_far * (m_far[:, :, None] * 0.85)

        # Mid cloud billows (y ~ 0.67)
        h_mid = 0.67 + 0.068 * f_mid
        m_mid = np.clip((yy - h_mid) / 0.032, 0.0, 1.0)
        shade_mid = np.clip((yy - h_mid) / 0.16, 0.0, 1.0)
        col_mid = cloud_hi * (1.0 - shade_mid[:, :, None] * 0.62) + cloud_sh * (shade_mid[:, :, None] * 0.62)
        img = img * (1.0 - m_mid[:, :, None] * 0.94) + col_mid * (m_mid[:, :, None] * 0.94)

        # Foreground cloud sea (y ~ 0.79)
        h_near = 0.79 + 0.072 * f_near
        m_near = np.clip((yy - h_near) / 0.028, 0.0, 1.0)
        shade_near = np.clip((yy - h_near) / 0.17, 0.0, 1.0)
        col_near = cloud_hi * (1.0 - shade_near[:, :, None] * 0.72) + cloud_deep * (shade_near[:, :, None] * 0.72)
        img = img * (1.0 - m_near[:, :, None]) + col_near * m_near[:, :, None]

        # Subtle bright atmospheric mist glow along the cloud horizon
        mist = np.exp(-((yy - 0.59) / 0.08) ** 2) * 0.22
        img = img * (1.0 - mist[:, :, None]) + hor_sky * mist[:, :, None]

        out = np.clip(np.round(img + grain), 0, 255).astype(np.uint8)
        frames.append(Image.fromarray(out))
    return frames


def make_scene_03_sunset_boat(w: int = 800, h: int = 450, n_frames: int = 36) -> list[Image.Image]:
    """Slide 3: Golden sunset ocean horizon + shimmering wave highlights + bobbing origami paper boat."""
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    horizon = 0.40
    sun_x, sun_y = 0.54, 0.375
    rng = np.random.default_rng(303)
    grain = rng.normal(0.0, 1.0, (h, w, 3)).astype(np.float32)

    # Sky gradient (dusk plum-charcoal -> warm amber -> glowing sun horizon)
    sky_top = np.array([38.0, 39.0, 48.0], dtype=np.float32)
    sky_mid = np.array([138.0, 96.0, 74.0], dtype=np.float32)
    sky_hor = np.array([248.0, 206.0, 148.0], dtype=np.float32)
    ty = np.clip(yy / horizon, 0.0, 1.0)
    sky_base = sky_top * (1.0 - ty[:, :, None]) + sky_mid * ty[:, :, None]
    ty2 = np.clip((yy - 0.16) / (horizon - 0.16), 0.0, 1.0) ** 1.5
    sky_base = sky_base * (1.0 - ty2[:, :, None]) + sky_hor * ty2[:, :, None]

    # Sun glow & disc
    aspect = w / float(h)
    sd = np.sqrt(((xx - sun_x) * aspect) ** 2 + (yy - sun_y) ** 2)
    sun_glow = np.exp(-sd * 4.5) * 0.72 + np.exp(-sd * 14.0) * 0.85
    sun_col = np.array([255.0, 245.0, 212.0], dtype=np.float32)

    # Perspective sea coordinates below horizon
    sea_mask = yy >= horizon
    depth = np.maximum(0.012, (yy - horizon) / (1.0 - horizon))
    z_world = 1.0 / depth  # perspective foreshortening
    x_world = (xx - 0.5) * z_world * 1.15

    sea_dark = np.array([24.0, 40.0, 46.0], dtype=np.float32)
    sea_warm = np.array([108.0, 82.0, 56.0], dtype=np.float32)
    glitter_col = np.array([255.0, 234.0, 178.0], dtype=np.float32)

    frames: list[Image.Image] = []
    for i in range(n_frames):
        th = 2.0 * math.pi * i / n_frames
        u = i / float(n_frames)

        # Sky + slow drifting dusk clouds
        cloud_n = _periodic_fbm(xx, yy * 2.4, shift_x=u * 0.5, freq_x=2.0, freq_y=2.0)
        c_band = np.clip((cloud_n + 0.18) * 1.4, 0.0, 1.0) * np.clip(1.0 - yy / (horizon * 0.96), 0.0, 1.0)
        sky = sky_base * (1.0 - c_band[:, :, None] * 0.45) + np.array([62.0, 54.0, 58.0]) * (c_band[:, :, None] * 0.45)
        sky = np.clip(sky + sun_glow[:, :, None] * sun_col * 0.65, 0, 255)

        # Animated perspective ocean waves (strictly periodic in th!)
        w1 = np.sin(z_world * 2.4 + th + 0.9 * np.sin(x_world * 0.7))
        w2 = np.sin(z_world * 5.2 - th * 2.0 + x_world * 1.3)
        w3 = np.cos(z_world * 9.5 + th * 3.0 - x_world * 2.1)
        slope = 0.48 * w1 + 0.32 * w2 + 0.20 * w3

        # Fresnel sky reflection + narrow shimmering golden sun path
        sun_dx = np.abs(xx - sun_x) / (0.045 + 0.22 * depth)
        sun_path = np.exp(-sun_dx * sun_dx * 1.4)
        sparkle = np.clip((slope * 0.5 + 0.5) ** 2.4, 0.0, 1.0) * sun_path
        fresnel = np.clip(1.0 - depth * 0.72, 0.18, 0.85)

        sea = sea_dark * (1.0 - fresnel[:, :, None] * 0.55) + sea_warm * (fresnel[:, :, None] * 0.55)
        sea += (slope[:, :, None] * 0.5 + 0.5) * np.array([22.0, 26.0, 24.0])
        sea += sparkle[:, :, None] * glitter_col * 1.05
        # Soft atmospheric haze right at the horizon
        hor_haze = np.exp(-((yy - horizon) / 0.045) ** 2) * 0.55
        sea = sea * (1.0 - hor_haze[:, :, None]) + sky_hor * hor_haze[:, :, None]

        composed = np.where(sea_mask[:, :, None], sea, sky)
        composed = np.clip(np.round(composed + grain), 0, 255).astype(np.uint8)
        pil_im = Image.fromarray(composed).convert("RGBA")

        # Draw crisp, gently bobbing 3D-shaded white origami paper boat on water!
        boat_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(boat_layer)
        bx = int(w * (0.685 + 0.006 * math.sin(th)))
        by = int(h * (0.76 + 0.012 * math.sin(th + 0.5)))
        s = w / 800.0

        # Water reflection shadow under boat
        bd.polygon(
            [
                (bx - int(74 * s), by + int(6 * s)),
                (bx + int(84 * s), by + int(2 * s)),
                (bx + int(56 * s), by + int(28 * s)),
                (bx - int(48 * s), by + int(26 * s)),
            ],
            fill=(18, 28, 34, 120),
        )
        # Origami boat back sail (warm cream sunlit)
        bd.polygon(
            [
                (bx - int(4 * s), by - int(76 * s)),
                (bx + int(42 * s), by - int(2 * s)),
                (bx - int(36 * s), by - int(4 * s)),
            ],
            fill=(242, 236, 224, 255),
        )
        # Origami boat sunlit right sail facet
        bd.polygon(
            [
                (bx - int(4 * s), by - int(76 * s)),
                (bx + int(42 * s), by - int(2 * s)),
                (bx + int(6 * s), by + int(2 * s)),
            ],
            fill=(255, 251, 244, 255),
        )
        # Hull left shaded facet (cool warm-slate)
        bd.polygon(
            [
                (bx - int(80 * s), by - int(22 * s)),
                (bx + int(6 * s), by + int(2 * s)),
                (bx - int(42 * s), by + int(18 * s)),
            ],
            fill=(196, 194, 192, 255),
        )
        # Hull right sunlit facet (crisp bright paper white)
        bd.polygon(
            [
                (bx + int(6 * s), by + int(2 * s)),
                (bx + int(88 * s), by - int(28 * s)),
                (bx + int(48 * s), by + int(16 * s)),
                (bx - int(42 * s), by + int(18 * s)),
            ],
            fill=(244, 240, 232, 255),
        )
        # Crisp crease highlight
        bd.line(
            [(bx - int(4 * s), by - int(76 * s)), (bx + int(6 * s), by + int(2 * s))],
            fill=(210, 206, 200, 255),
            width=max(1, int(1.5 * s)),
        )
        tilt = 2.4 * math.sin(th)
        boat_rot = boat_layer.rotate(tilt, resample=Image.Resampling.BICUBIC, center=(bx, by))
        pil_im.alpha_composite(boat_rot)
        frames.append(pil_im.convert("RGB"))
    return frames


def make_scene_04_recursive_loop(w: int = 720, h: int = 405, n_frames: int = 32) -> list[Image.Image]:
    """Slide 4: Razor-sharp Swiss nested screen recursion zooming smoothly inward + warm ivory footer."""
    split_y = int(h * 0.70)
    ivory_bottom = (244, 242, 236)
    # Refined Swiss gallery palette for concentric nested slides
    step_cols = [
        (246, 244, 238),  # warm paper
        (20, 24, 34),     # deep obsidian
        (43, 92, 255),    # cobalt blue
        (229, 42, 28),    # swiss vermilion
        (242, 169, 34),   # architectural gold
    ]
    frames: list[Image.Image] = []
    n_layers = 18
    for i in range(n_frames):
        u = i / float(n_frames)
        img = Image.new("RGB", (w, h), ivory_bottom)
        # Render upper kinetic recursion viewport into a 2x supersampled canvas for anti-aliased crisp edges
        ss = 2
        top = Image.new("RGB", (w * ss, split_y * ss), (20, 24, 34))
        d = ImageDraw.Draw(top)
        cx, cy = (w * ss) / 2.0, (split_y * ss) / 2.0
        base_rw, base_rh = w * ss * 0.62, split_y * ss * 0.62

        # Draw outer-to-inner exponentially scaled crisp frames down to tiny core!
        for k in range(n_layers, -6, -1):
            t = k - u
            scale = 1.34 ** (t - 6.0)
            rw = base_rw * scale
            rh = base_rh * scale
            if rw < 3 or rh < 3:
                continue
            col = step_cols[k % len(step_cols)]
            # Subtle alternating tilt (-3.2° .. +3.2°) like nested live feedback monitors
            ang = math.radians(2.8 * math.sin(0.55 * t))
            ca, sa = math.cos(ang), math.sin(ang)
            corners = [(-rw, -rh), (rw, -rh), (rw, rh), (-rw, rh)]
            pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in corners]
            d.polygon(pts, fill=col)
            # Crisp thin inner editorial hairline border on each nested slide
            border_col = (255, 255, 255) if col == (20, 24, 34) else (17, 19, 24)
            d.line(pts + [pts[0]], fill=border_col, width=max(2, int(2.2 * min(1.0, scale))))
            # Tiny architectural registration cross + mini corner square on select frames
            if 0.25 < scale < 1.35:
                mx = cx + (-rw * 0.78) * ca - (-rh * 0.62) * sa
                my = cy + (-rw * 0.78) * sa + (-rh * 0.62) * ca
                mr = max(2, int(5 * scale))
                d.rectangle([mx - mr, my - mr, mx + mr, my + mr], fill=(43, 92, 255))

        top_crisp = top.resize((w, split_y), Image.Resampling.LANCZOS)
        img.paste(top_crisp, (0, 0))
        frames.append(img)
    return frames


def make_scene_05_studio_aim(w: int = 800, h: int = 450, n_frames: int = 32) -> list[Image.Image]:
    """Slide 5: Warm sunlit architectural studio wall + crisp concentric target board + drifting laser aim."""
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    rng = np.random.default_rng(505)
    grain = rng.normal(0.0, 1.2, (h, w, 3)).astype(np.float32)

    # Warm architectural plaster wall lit from upper-right window
    wall_hi = np.array([216.0, 202.0, 184.0], dtype=np.float32)
    wall_lo = np.array([124.0, 108.0, 92.0], dtype=np.float32)
    grad = np.clip(0.35 * (1.0 - xx) + 0.65 * yy, 0.0, 1.0)
    wall = wall_hi * (1.0 - grad[:, :, None]) + wall_lo * grad[:, :, None]

    # Soft diagonal architectural window light shafts across the left wall
    shaft1 = np.exp(-(((xx * 0.9 - yy * 0.55 - 0.04) / 0.11) ** 2))
    shaft2 = np.exp(-(((xx * 0.9 - yy * 0.55 - 0.30) / 0.14) ** 2))
    wall = np.clip(wall + (shaft1 + shaft2)[:, :, None] * np.array([26.0, 22.0, 16.0]), 0, 255)

    # Base studio image with crisp white target canvas panel on right half
    base_pil = Image.fromarray(np.clip(np.round(wall + grain), 0, 255).astype(np.uint8)).convert("RGBA")
    draw = ImageDraw.Draw(base_pil)
    # Soft drop shadow behind target board
    bx0, by0, bx1, by1 = int(w * 0.43), int(h * 0.22), int(w * 0.91), int(h * 0.88)
    draw.rectangle([bx0 + 10, by0 + 12, bx1 + 10, by1 + 12], fill=(64, 54, 44, 65))
    # Crisp matte alabaster board
    draw.rectangle([bx0, by0, bx1, by1], fill=(246, 245, 241, 255), outline=(210, 205, 198, 255), width=2)

    # Precision architectural concentric target rings
    tcx, tcy = int(w * 0.67), int(h * 0.55)
    for r in (22, 48, 76, 106, 136):
        rad = int(r * (h / 450.0))
        draw.ellipse([tcx - rad, tcy - rad, tcx + rad, tcy + rad], outline=(110, 106, 100, 180), width=1)
    # Fine crosshairs
    draw.line([(tcx - int(152 * h / 450.0), tcy), (tcx + int(152 * h / 450.0), tcy)], fill=(155, 150, 144, 130), width=1)
    draw.line([(tcx, tcy - int(152 * h / 450.0)), (tcx, tcy + int(152 * h / 450.0))], fill=(155, 150, 144, 130), width=1)
    # Center bullseye dot
    draw.ellipse([tcx - 5, tcy - 5, tcx + 5, tcy + 5], fill=(214, 168, 72, 230))

    base_arr = np.array(base_pil.convert("RGB"), dtype=np.float32)

    frames: list[Image.Image] = []
    # Origin of precision beam at lower-left studio corner
    ox, oy = 0.0, 0.96
    for i in range(n_frames):
        th = 2.0 * math.pi * i / n_frames
        # Beam aims slightly off bullseye ("one degree off"), oscillating gently
        tx = 0.67
        ty = 0.55 + 0.048 + 0.022 * math.sin(th)
        vx, vy = tx - ox, ty - oy
        vlen = math.hypot(vx, vy)
        ux, uy = vx / vlen, vy / vlen
        # Distance from each pixel to the laser segment
        px, py = xx - ox, yy - oy
        proj = px * ux + py * uy
        perp = np.abs(px * (-uy) + py * ux)
        along = (proj >= 0.0) & (proj <= vlen * 1.45)

        beam_core = np.exp(-((perp / 0.0045) ** 2)) * along
        beam_halo = np.exp(-((perp / 0.026) ** 2)) * along * 0.36
        # Impact glow dot on target board
        imp_d = np.sqrt(((xx - tx) * (w / float(h))) ** 2 + (yy - ty) ** 2)
        impact = np.exp(-((imp_d / 0.024) ** 2)) * 0.95

        # Reference true bullseye faint dashed/ghost line
        vx0, vy0 = 0.67 - ox, 0.55 - oy
        vl0 = math.hypot(vx0, vy0)
        ux0, uy0 = vx0 / vl0, vy0 / vl0
        perp0 = np.abs(px * (-uy0) + py * ux0)
        proj0 = px * ux0 + py * uy0
        ghost_line = np.exp(-((perp0 / 0.003) ** 2)) * ((proj0 >= 0.0) & (proj0 <= vl0)) * 0.28

        glow = (
            beam_core[:, :, None] * np.array([255.0, 246.0, 224.0])
            + beam_halo[:, :, None] * np.array([255.0, 212.0, 148.0])
            + impact[:, :, None] * np.array([235.0, 88.0, 42.0])
            + ghost_line[:, :, None] * np.array([255.0, 255.0, 255.0])
        )
        out = np.clip(np.round(base_arr + glow), 0, 255).astype(np.uint8)
        frames.append(Image.fromarray(out))
    return frames


def make_scene_06_split_worlds(w: int = 800, h: int = 450, n_frames: int = 36) -> list[Image.Image]:
    """Slide 6: 50/50 split screen — monochrome brutalist fog (left) vs sunlit alpine bay ripples (right)."""
    split_x = int(w * 0.54)
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    rng = np.random.default_rng(606)
    grain = rng.normal(0.0, 1.0, (h, w, 3)).astype(np.float32)

    # Pre-render static crisp architectural geometry for LEFT (monochrome brutalism) & RIGHT (sunlit alpine bay)
    canvas = Image.new("RGB", (w, h), (22, 26, 32))
    draw = ImageDraw.Draw(canvas)

    # LEFT: Monochrome atmospheric sky + brutalist geometric towers
    for y in range(h):
        t = y / float(h)
        g = int(42 + 88 * (1.0 - t) ** 1.2)
        draw.line([(0, y), (split_x, y)], fill=(g, g + 3, g + 7))

    # Brutalist architectural blocks & dark monoliths
    towers = [
        (0.00, 0.24, 0.14, 1.00, (32, 36, 42)),
        (0.11, 0.34, 0.25, 1.00, (54, 60, 68)),
        (0.22, 0.44, 0.41, 1.00, (24, 28, 34)),
        (0.36, 0.30, 0.54, 1.00, (44, 49, 57)),
    ]
    for x0, y0, x1, y1, col in towers:
        px0, py0, px1, py1 = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
        draw.rectangle([px0, py0, px1, py1], fill=col)
        # Crisp modernist concrete window louvers
        for gy in range(py0 + 14, py1 - 12, 16):
            for gx in range(px0 + 10, px1 - 12, 18):
                draw.rectangle([gx, gy, gx + 10, gy + 7], fill=(col[0] + 22, col[1] + 24, col[2] + 27))
    # Concrete plaza steps foreground
    for k in range(5):
        sy = int(h * (0.76 + k * 0.048))
        c = 66 - k * 8
        draw.rectangle([0, sy, split_x, sy + 14], fill=(c, c + 2, c + 4))

    # RIGHT: Sunlit alpine sky, snow-capped peaks, turquoise bay, green meadow foreground
    for y in range(h):
        t = np.clip(y / (h * 0.52), 0.0, 1.0)
        r = int(70 + 142 * t)
        g = int(134 + 98 * t)
        b = int(202 + 44 * t)
        draw.line([(split_x, y), (w, y)], fill=(r, g, b))

    # Distant alpine peaks
    draw.polygon(
        [
            (split_x, int(h * 0.52)),
            (int(w * 0.65), int(h * 0.26)),
            (int(w * 0.77), int(h * 0.42)),
            (int(w * 0.89), int(h * 0.22)),
            (w, int(h * 0.36)),
            (w, int(h * 0.56)),
            (split_x, int(h * 0.56)),
        ],
        fill=(146, 174, 200),
    )
    # Sunlit snow ridges
    draw.polygon(
        [(int(w * 0.65), int(h * 0.26)), (int(w * 0.71), int(h * 0.35)), (int(w * 0.62), int(h * 0.36))],
        fill=(242, 246, 252),
    )
    draw.polygon(
        [(int(w * 0.89), int(h * 0.22)), (int(w * 0.96), int(h * 0.32)), (int(w * 0.85), int(h * 0.33))],
        fill=(244, 248, 254),
    )
    # Coastal emerald hills
    draw.polygon(
        [
            (split_x, int(h * 0.58)),
            (int(w * 0.68), int(h * 0.45)),
            (int(w * 0.84), int(h * 0.54)),
            (w, int(h * 0.48)),
            (w, int(h * 0.65)),
            (split_x, int(h * 0.65)),
        ],
        fill=(72, 128, 86),
    )
    # Turquoise bay base
    draw.rectangle([split_x, int(h * 0.60), w, int(h * 0.86)], fill=(36, 134, 158))
    # Sunlit emerald foreground shore
    draw.polygon(
        [
            (split_x, int(h * 0.84)),
            (int(w * 0.72), int(h * 0.79)),
            (w, int(h * 0.88)),
            (w, h),
            (split_x, h),
        ],
        fill=(68, 126, 56),
    )

    base_arr = np.array(canvas, dtype=np.float32)
    left_mask = xx < (split_x / float(w))
    water_mask = (~left_mask) & (yy >= 0.60) & (yy <= 0.85)

    frames: list[Image.Image] = []
    for i in range(n_frames):
        th = 2.0 * math.pi * i / n_frames
        u = i / float(n_frames)
        img = base_arr.copy()

        # Left side: drifting monochrome industrial mist + subtle architectural light sweep
        mist_n = _periodic_fbm(xx * 1.4, yy * 1.6, shift_x=u * 0.5, freq_x=2.0, freq_y=2.0)
        mist = np.clip((mist_n + 0.15) * 0.45, 0.0, 0.38) * left_mask
        scan = np.exp(-(((xx - (0.26 + 0.16 * math.sin(th))) / 0.12) ** 2)) * left_mask * 0.12
        img += (mist + scan)[:, :, None] * np.array([150.0, 158.0, 168.0])

        # Right side: sparkling sunlit water ripples on turquoise bay
        rip = 0.5 + 0.5 * np.sin((yy - 0.60) * 140.0 - th * 2.0 + np.sin(xx * 48.0 + th))
        spark = (rip ** 4.0) * water_mask * 0.55
        img += spark[:, :, None] * np.array([185.0, 236.0, 248.0])

        pil_im = Image.fromarray(np.clip(np.round(img + grain), 0, 255).astype(np.uint8))
        # Tiny white sailboats gliding gently on right turquoise bay
        d = ImageDraw.Draw(pil_im)
        for bx0, by0, speed, sc in ((0.66, 0.70, 0.025, 1.0), (0.81, 0.74, -0.020, 1.25)):
            sx = int(w * (bx0 + speed * math.sin(th)))
            sy = int(h * (by0 + 0.004 * math.cos(th * 2.0)))
            d.polygon(
                [(sx, sy - int(16 * sc)), (sx + int(11 * sc), sy), (sx - int(4 * sc), sy)],
                fill=(252, 254, 255),
            )
            d.line([(sx - int(6 * sc), sy + 2), (sx + int(12 * sc), sy + 2)], fill=(230, 244, 248), width=2)
        frames.append(pil_im)
    return frames


_SPLIT_WORLDS_WEBGL_HTML = r"""<!doctype html>
<html><head><meta charset="utf-8"><style>html,body,canvas{margin:0;padding:0;width:100%;height:100%;display:block;overflow:hidden;background:#000}</style></head>
<body><canvas id="c"></canvas><script>
const canvas = document.getElementById('c');
const gl = canvas.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
const vs = `#version 300 es
in vec2 p; out vec2 uv;
void main() { uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }`;
const fs = `#version 300 es
precision highp float;
in vec2 uv; out vec4 fragColor;
uniform vec2 uRes;
uniform float uPhase;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i), b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0)), d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  mat2 m = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 5; i++) { v += a * noise(p); p = m * p * 2.03; a *= 0.5; }
  return v;
}
float ridgeFbm(vec2 p) {
  float v = 0.0, a = 0.55;
  mat2 m = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 6; i++) {
    float n = 1.0 - abs(noise(p) * 2.0 - 1.0);
    v += a * n * n; p = m * p * 2.05; a *= 0.48;
  }
  return v;
}
float mapBrutal(vec3 p) {
  float ground = p.y;
  vec2 cell = floor(p.xz / 2.4);
  vec2 q = mod(p.xz, 2.4) - 1.2;
  float hRand = hash21(cell + 17.3);
  float cx = abs((cell.x + 0.5) * 2.4);
  float inAvenue = step(cx, 1.3);
  float towerH = mix(1.4 + 5.2 * hRand * hRand, 0.0, inAvenue);
  if (towerH < 0.05) return ground;
  vec2 bSize = vec2(0.86 + 0.14 * hash21(cell + 3.1));
  vec3 d = abs(vec3(q.x, p.y - towerH * 0.5, q.y)) - vec3(bSize.x, towerH * 0.5, bSize.y);
  float box = length(max(d, 0.0)) + min(max(d.x, max(d.y, d.z)), 0.0);
  return min(ground, box);
}
vec3 normBrutal(vec3 p) {
  vec2 e = vec2(0.008, 0.0);
  return normalize(vec3(
    mapBrutal(p + e.xyy) - mapBrutal(p - e.xyy),
    mapBrutal(p + e.yxy) - mapBrutal(p - e.yxy),
    mapBrutal(p + e.yyx) - mapBrutal(p - e.yyx)
  ));
}
vec3 renderLeft(vec2 q, float ph) {
  vec3 ro = vec3(0.28 * sin(ph), 2.35 + 0.08 * cos(ph), -5.8 + 0.35 * sin(ph));
  vec3 ta = vec3(-0.2, 1.35, 4.0);
  vec3 fw = normalize(ta - ro);
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), fw));
  vec3 up = cross(fw, rt);
  vec3 rd = normalize(fw + q.x * rt * 1.15 + q.y * up * 1.15);
  float skyG = clamp(rd.y * 1.8 + 0.25, 0.0, 1.0);
  vec3 skyCol = mix(vec3(0.62, 0.65, 0.69), vec3(0.16, 0.19, 0.23), pow(skyG, 0.75));
  float cloud = fbm(vec2(rd.x * 2.5 + 0.18 * sin(ph), rd.y * 4.0 + 0.08 * cos(ph)));
  skyCol += 0.12 * smoothstep(0.45, 0.82, cloud) * (1.0 - skyG * 0.6);
  float t = 0.0; bool hit = false;
  for (int i = 0; i < 120; i++) {
    vec3 p = ro + rd * t;
    float d = mapBrutal(p);
    if (d < 0.004) { hit = true; break; }
    if (t > 36.0) break;
    vec2 cellStep = (step(0.0, rd.xz) * 2.4 - mod(p.xz, 2.4)) / (rd.xz + sign(rd.xz) * 1e-5);
    float maxCell = max(0.04, min(cellStep.x, cellStep.y) + 0.02);
    t += min(d * 0.65, maxCell);
  }
  vec3 col = skyCol;
  if (hit) {
    vec3 p = ro + rd * t;
    vec3 n = normBrutal(p);
    vec3 lig = normalize(vec3(-0.55 + 0.12 * sin(ph), 0.78, -0.45));
    float dif = clamp(dot(n, lig), 0.0, 1.0);
    float facade = 1.0;
    if (abs(n.y) < 0.5 && p.y > 0.15) {
      float wy = smoothstep(0.32, 0.38, fract(p.y * 3.8));
      float wx = smoothstep(0.18, 0.24, fract((p.x + p.z) * 2.2));
      facade = mix(0.28, 0.96, max(wy, wx));
    }
    float ao = clamp(mapBrutal(p + n * 0.35) / 0.35, 0.22, 1.0);
    vec3 mat = mix(vec3(0.18, 0.20, 0.23), vec3(0.76, 0.78, 0.81), facade);
    if (p.y < 0.02) {
      float tile = smoothstep(0.02, 0.05, abs(fract(p.x * 0.9) - 0.5)) * smoothstep(0.02, 0.05, abs(fract(p.z * 0.9) - 0.5));
      mat = vec3(0.24, 0.26, 0.29) * (0.85 + 0.15 * tile);
    }
    col = mat * (0.28 * ao + 0.82 * dif * ao);
    float fog = 1.0 - exp(-t * t * 0.0042);
    float haze = 0.06 * sin(p.z * 0.35 - ph) + 0.06;
    col = mix(col, skyCol + haze * 0.35, clamp(fog, 0.0, 0.95));
  }
  float lum = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(lum), col, 0.18);
  return pow(clamp(col, 0.0, 1.0), vec3(0.95));
}
float terrainH(vec2 xz) {
  float bayOpen = smoothstep(7.2, 13.5, xz.y + 0.25 * sin(xz.x * 0.45));
  float leftHeadland = smoothstep(0.4, -4.5, xz.x) * smoothstep(2.0, 7.5, xz.y);
  float m = ridgeFbm(xz * 0.14 + vec2(3.2, 1.7)) * (6.2 * bayOpen + 3.4 * leftHeadland);
  float hills = fbm(xz * 0.30 + vec2(8.1, 4.4)) * 1.15 * max(bayOpen, leftHeadland);
  float fgGrass = smoothstep(2.6, 0.2, xz.y) * (0.36 + 0.22 * fbm(xz * 0.9));
  return max(m + hills, fgGrass) - 0.34;
}
vec3 normTerrain(vec2 xz) {
  vec2 e = vec2(0.06, 0.0);
  return normalize(vec3(
    terrainH(xz - e.xy) - terrainH(xz + e.xy),
    2.0 * e.x,
    terrainH(xz - e.yx) - terrainH(xz + e.yx)
  ));
}
vec3 renderRight(vec2 q, float ph) {
  vec3 ro = vec3(0.15 * sin(ph), 2.55 + 0.06 * cos(ph), -1.4);
  vec3 ta = vec3(0.9, 1.15, 10.5);
  vec3 fw = normalize(ta - ro);
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), fw));
  vec3 up = cross(fw, rt);
  vec3 rd = normalize(fw + q.x * rt * 1.15 + q.y * up * 1.15);
  vec3 sunDir = normalize(vec3(0.48, 0.56, 0.68));
  float sy = clamp(rd.y, 0.0, 1.0);
  vec3 skyCol = mix(vec3(0.78, 0.89, 0.98), vec3(0.20, 0.47, 0.80), pow(sy, 0.58));
  float sunAmt = max(dot(rd, sunDir), 0.0);
  skyCol += vec3(1.0, 0.95, 0.86) * (0.20 * pow(sunAmt, 14.0) + 0.28 * pow(sunAmt, 96.0));
  if (rd.y > 0.02) {
    vec2 cuv = rd.xz / (rd.y + 0.22) * 0.35 + vec2(0.12 * sin(ph), 0.08 * cos(ph));
    float cl = smoothstep(0.48, 0.82, fbm(cuv * 2.2));
    skyCol = mix(skyCol, vec3(0.98, 0.99, 1.0), cl * 0.55 * smoothstep(0.02, 0.25, rd.y));
  }
  float t = 0.2; bool hitLand = false;
  for (int i = 0; i < 96; i++) {
    vec3 p = ro + rd * t;
    float diff = p.y - terrainH(p.xz);
    if (diff < 0.015 * t) { hitLand = true; break; }
    if (t > 42.0) break;
    t += max(0.08, diff * 0.42);
  }
  float tWater = (rd.y < -0.001) ? (-ro.y / rd.y) : 1e5;
  bool hitWater = (tWater > 0.0 && tWater < 40.0 && (!hitLand || tWater < t));
  vec3 col = skyCol;
  if (hitWater) {
    vec3 wp = ro + rd * tWater;
    float w1 = sin(wp.x * 9.5 + wp.z * 7.0 - ph * 2.0);
    float w2 = cos(wp.x * 15.0 - wp.z * 11.5 + ph * 3.0);
    float w3 = sin(wp.z * 24.0 - ph * 2.0 + sin(wp.x * 8.0));
    vec3 wn = normalize(vec3(0.024 * (w1 + w2), 1.0, 0.030 * (w2 + w3)));
    vec3 ref = reflect(rd, wn);
    float fres = pow(1.0 - max(dot(-rd, wn), 0.0), 4.0);
    vec3 waterCol = mix(vec3(0.08, 0.38, 0.50), vec3(0.18, 0.58, 0.66), smoothstep(0.0, 0.38, clamp(terrainH(wp.xz) + 0.34, 0.0, 1.0)));
    vec3 skyRef = mix(vec3(0.68, 0.86, 0.96), vec3(0.28, 0.55, 0.82), clamp(ref.y * 2.0, 0.0, 1.0));
    float spec = pow(max(dot(ref, sunDir), 0.0), 140.0);
    col = mix(waterCol, skyRef, 0.25 + 0.62 * fres) + vec3(1.0, 0.97, 0.90) * spec * 1.35;
    col = mix(col, vec3(0.76, 0.88, 0.96), clamp(1.0 - exp(-tWater * 0.028), 0.0, 0.85));
  } else if (hitLand) {
    vec3 p = ro + rd * t;
    vec3 n = normTerrain(p.xz);
    float dif = clamp(dot(n, sunDir), 0.0, 1.0);
    float skyDif = clamp(0.5 + 0.5 * n.y, 0.0, 1.0);
    vec3 grass = mix(vec3(0.16, 0.36, 0.17), vec3(0.32, 0.52, 0.22), fbm(p.xz * 1.2));
    vec3 rock = mix(vec3(0.38, 0.40, 0.44), vec3(0.56, 0.55, 0.53), fbm(p.xz * 2.0));
    vec3 albedo = mix(grass, rock, smoothstep(0.55, 0.82, 1.0 - n.y) + smoothstep(1.2, 2.5, p.y));
    albedo = mix(albedo, vec3(0.95, 0.97, 1.0), clamp(smoothstep(2.0, 3.2, p.y) * smoothstep(0.42, 0.72, n.y), 0.0, 1.0));
    col = albedo * (vec3(1.05, 0.98, 0.88) * dif * 1.05 + vec3(0.45, 0.62, 0.82) * skyDif * 0.52);
    col = mix(col, vec3(0.76, 0.88, 0.96), clamp(1.0 - exp(-t * 0.032), 0.0, 0.88));
  }
  return clamp(col, 0.0, 1.0);
}
void main() {
  float split = 0.54, aspect = uRes.x / uRes.y;
  vec3 col;
  if (uv.x < split) {
    col = renderLeft(vec2((uv.x / split - 0.5) * 2.0 * (split * aspect), (uv.y - 0.5) * 2.0), uPhase);
  } else {
    float rw = 1.0 - split;
    col = renderRight(vec2(((uv.x - split) / rw - 0.5) * 2.0 * (rw * aspect), (uv.y - 0.5) * 2.0), uPhase);
  }
  col *= mix(1.0, 0.74, smoothstep(0.62, 1.0, uv.y));
  fragColor = vec4(pow(clamp(col, 0.0, 1.0), vec3(0.92)), 1.0);
}`;
function compile(t, s) {
  const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
  if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
  return sh;
}
const prog = gl.createProgram();
gl.attachShader(prog, compile(gl.VERTEX_SHADER, vs));
gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fs));
gl.linkProgram(prog); gl.useProgram(prog);
const buf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, buf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, -1,1, 1,-1, 1,1]), gl.STATIC_DRAW);
const loc = gl.getAttribLocation(prog, 'p');
gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
const uRes = gl.getUniformLocation(prog, 'uRes'), uPhase = gl.getUniformLocation(prog, 'uPhase');
window.renderPhase = (w, h, ph) => {
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
  gl.uniform2f(uRes, w, h); gl.uniform1f(uPhase, ph); gl.drawArrays(gl.TRIANGLES, 0, 6); gl.finish();
  return canvas.toDataURL('image/png');
};
</script></body></html>"""


def make_scene_06_split_worlds_webgl(w: int = 720, h: int = 405, n_frames: int = 32) -> list[Image.Image] | None:
    """Cinema-grade WebGL 2 GLSL raymarched split-world scene (Playwright Chromium); returns None if unavailable."""
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return None
    frames: list[Image.Image] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=["--use-gl=angle", "--use-angle=d3d11", "--ignore-gpu-blocklist"],
            )
            page = browser.new_page(viewport={"width": w, "height": h})
            page.set_content(_SPLIT_WORLDS_WEBGL_HTML, wait_until="load")
            for i in range(n_frames):
                phase = 2.0 * math.pi * i / float(n_frames)
                url = page.evaluate("([w,h,ph]) => window.renderPhase(w,h,ph)", [w, h, phase])
                raw = base64.b64decode(url.split(",", 1)[1])
                frames.append(Image.open(io.BytesIO(raw)).convert("RGB"))
            browser.close()
        return frames
    except Exception:
        return None


def make_scene_07_cursor_gif(w: int = 16, h: int = 64, n_frames: int = 20) -> list[Image.Image]:
    """Slide 7: Crisp blinking cobalt editorial text cursor (100% WPS native loop)."""
    frames: list[Image.Image] = []
    white = np.full((h, w, 3), 255, dtype=np.uint8)
    cobalt = np.array([43, 92, 255], dtype=np.uint8)
    for i in range(n_frames):
        # Smooth editorial blink (on 60%, soft fade off 40%)
        alpha = 1.0 if i < int(n_frames * 0.55) else (0.12 if i >= int(n_frames * 0.70) else 0.55)
        bar = white.copy()
        col = np.round(255.0 * (1.0 - alpha) + cobalt * alpha).astype(np.uint8)
        bar[4 : h - 4, 6 : w - 6] = col
        frames.append(Image.fromarray(bar))
    return frames


def generate_all(
    out_dir: Path,
    *,
    width: int = 720,
    height: int = 405,
    fps: int = 16,
    use_webgl: bool = True,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)

    def _build_s06() -> list[Image.Image]:
        if use_webgl:
            gl_frames = make_scene_06_split_worlds_webgl(width, height, 32)
            if gl_frames:
                return gl_frames
        return make_scene_06_split_worlds(width, height, 28)

    jobs = [
        ("s01_swiss_orb.gif", lambda: make_scene_01_swiss_orb(width, height, 28), fps, 96),
        ("s02_stratosphere.gif", lambda: make_scene_02_stratosphere(width, height, 32), fps, 128),
        ("s03_sunset_boat.gif", lambda: make_scene_03_sunset_boat(width, height, 32), fps, 160),
        ("s04_recursive_loop.gif", lambda: make_scene_04_recursive_loop(width, height, 32), fps, 128),
        ("s05_studio_aim.gif", lambda: make_scene_05_studio_aim(width, height, 28), fps, 128),
        ("s06_split_worlds.gif", _build_s06, fps, 160),
        ("s07_cursor.gif", lambda: make_scene_07_cursor_gif(16, 64, 20), fps, 16),
    ]
    results = []
    for fname, fn, scene_fps, colors in jobs:
        frames = fn()
        info = _save_gif(frames, out_dir / fname, fps=scene_fps, colors=colors)
        results.append(info)
    total_bytes = sum(r["bytes"] for r in results)
    return {"ok": True, "out_dir": str(out_dir), "count": len(results), "total_bytes": total_bytes, "files": results}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate WPS-universal animated GIF scenes.")
    parser.add_argument("--out-dir", required=True, help="Output directory for GIF assets")
    parser.add_argument("--width", type=int, default=720)
    parser.add_argument("--height", type=int, default=405)
    parser.add_argument("--no-webgl", action="store_true", help="Disable Playwright WebGL 2 raymarched scene 06")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    res = generate_all(Path(args.out_dir), width=args.width, height=args.height, use_webgl=not args.no_webgl)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Generated {res['count']} WPS animated GIFs ({res['total_bytes'] / (1024 * 1024):.2f} MiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
