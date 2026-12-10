#!/usr/bin/env python3
"""Generate seamless looping Apple Keynote-style animated background videos (.mp4 + poster .png)
locally with zero AI quota, and optionally embed them as auto-playing background layers in .pptx.

Uses vectorized NumPy procedural light-field synthesis (exact 2*pi periodic trajectories for
zero-seam looping) piped directly to FFmpeg (auto-discovering system ffmpeg or Playwright's
bundled ffmpeg binary).
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

PRESETS: dict[str, dict[str, Any]] = {
    "apple-aurora": {
        "base": (6.0, 9.0, 15.0),
        "orbs": [
            # (color_rgb, cx, cy, rx_amp, ry_amp, phase, sx, sy, weight)
            ((41.0, 151.0, 255.0), 0.28, 0.26, 0.14, 0.10, 0.0, 0.52, 0.48, 0.42),
            ((124.0, 88.0, 245.0), 0.74, 0.72, 0.15, 0.12, 2.1, 0.56, 0.46, 0.30),
            ((56.0, 189.0, 248.0), 0.56, 0.34, 0.12, 0.14, 4.2, 0.44, 0.42, 0.22),
        ],
        "sheen": None,
        "grain": 1.1,
    },
    "titanium-sheen": {
        "base": (7.0, 9.0, 13.0),
        "orbs": [
            ((148.0, 163.0, 184.0), 0.76, 0.76, 0.12, 0.09, 0.6, 0.58, 0.46, 0.22),
            ((41.0, 151.0, 255.0), 0.22, 0.78, 0.10, 0.08, 3.1, 0.46, 0.42, 0.20),
        ],
        "sheen": {"color": (218.0, 228.0, 242.0), "width": 0.24, "amp": 0.22, "strength": 0.22},
        "grain": 1.0,
    },
    "obsidian-mesh": {
        "base": (8.0, 10.0, 14.0),
        "orbs": [
            ((195.0, 206.0, 220.0), 0.74, 0.24, 0.12, 0.10, 0.0, 0.58, 0.52, 0.16),
            ((96.0, 112.0, 132.0), 0.26, 0.78, 0.11, 0.09, 2.8, 0.56, 0.48, 0.20),
        ],
        "sheen": None,
        "grain": 1.2,
    },
    "ceramic-prism": {
        "base": (244.0, 246.0, 250.0),
        "orbs": [
            ((186.0, 214.0, 248.0), 0.78, 0.22, 0.12, 0.09, 0.0, 0.54, 0.48, 0.55),
            ((210.0, 226.0, 244.0), 0.20, 0.80, 0.11, 0.08, 2.4, 0.58, 0.46, 0.48),
            ((255.0, 255.0, 255.0), 0.48, 0.44, 0.10, 0.08, 4.1, 0.46, 0.40, 0.42),
        ],
        "sheen": None,
        "grain": 0.8,
        "blend_mode": "lerp",
    },
}


def find_ffmpeg() -> str | None:
    if sys_ff := shutil.which("ffmpeg"):
        return sys_ff
    cache_roots: list[Path] = []
    if env_p := os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        cache_roots.append(Path(env_p))
    if sys.platform == "win32":
        if la := os.environ.get("LOCALAPPDATA"):
            cache_roots.append(Path(la) / "ms-playwright")
    elif sys.platform == "darwin":
        cache_roots.append(Path.home() / "Library" / "Caches" / "ms-playwright")
    else:
        cache_roots.append(Path.home() / ".cache" / "ms-playwright")

    exe_names = ("ffmpeg-win64.exe", "ffmpeg.exe") if sys.platform == "win32" else ("ffmpeg-mac", "ffmpeg-linux", "ffmpeg")
    for root in cache_roots:
        if not root.is_dir():
            continue
        for sub in sorted(root.glob("ffmpeg-*"), reverse=True):
            for name in exe_names:
                cand = sub / name
                if cand.is_file():
                    return str(cand)
    return None


def render_frame(
    preset_name: str,
    xx: np.ndarray,
    yy: np.ndarray,
    theta: float,
    grain_field: np.ndarray,
) -> np.ndarray:
    cfg = PRESETS[preset_name]
    base = np.array(cfg["base"], dtype=np.float32)
    h, w = xx.shape
    frame = np.broadcast_to(base, (h, w, 3)).copy()
    is_lerp = cfg.get("blend_mode") == "lerp"

    for col, cx0, cy0, rx, ry, phase, sx, sy, weight in cfg["orbs"]:
        cx = cx0 + rx * math.cos(theta + phase)
        cy = cy0 + ry * math.sin(theta + phase)
        dist2 = ((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2
        falloff = np.exp(-2.6 * dist2) * (weight * (0.90 + 0.10 * math.sin(theta + phase)))
        c_vec = np.array(col, dtype=np.float32)
        if is_lerp:
            a = np.clip(falloff, 0.0, 0.85)[:, :, None]
            frame = frame * (1.0 - a) + c_vec * a
        else:
            frame += falloff[:, :, None] * c_vec

    sheen = cfg.get("sheen")
    if sheen:
        # Smooth diagonal specular wave drifting periodically across the canvas
        proj = 0.72 * xx + 0.42 * yy
        center = 0.54 + sheen["amp"] * math.sin(theta)
        band = np.exp(-(((proj - center) / sheen["width"]) ** 2)) * sheen["strength"]
        c_vec = np.array(sheen["color"], dtype=np.float32)
        frame += band[:, :, None] * c_vec

    frame += grain_field * float(cfg.get("grain", 1.0))
    return np.clip(np.round(frame), 0, 255).astype(np.uint8)


def detect_video_encoder(ffmpeg: str) -> tuple[str, str, list[str]]:
    """Detect best available video encoder from ffmpeg (-encoders).

    Returns (codec_name, preferred_ext, ffmpeg_codec_args).
    """
    try:
        out = subprocess.check_output(
            [ffmpeg, "-hide_banner", "-encoders"],
            stderr=subprocess.STDOUT,
            text=True,
            timeout=10,
        )
    except Exception:
        out = ""
    if "libx264" in out:
        return (
            "libx264",
            ".mp4",
            ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart"],
        )
    if "libopenh264" in out:
        return ("libopenh264", ".mp4", ["-c:v", "libopenh264", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
    if "mpeg4" in out:
        return ("mpeg4", ".mp4", ["-c:v", "mpeg4", "-q:v", "4", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
    if "libvpx-vp9" in out:
        return (
            "libvpx-vp9",
            ".webm",
            ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "30", "-deadline", "realtime", "-cpu-used", "5", "-pix_fmt", "yuv420p"],
        )
    if "libvpx" in out:
        return ("libvpx", ".webm", ["-c:v", "libvpx", "-b:v", "2M", "-pix_fmt", "yuv420p"])
    raise RuntimeError(f"No supported video encoder found in {ffmpeg}")


def generate_motion_bg(
    preset: str,
    out_video: Path,
    *,
    width: int = 1280,
    height: int = 720,
    duration: float = 8.0,
    fps: int = 24,
    poster_path: Path | None = None,
) -> dict[str, Any]:
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset {preset!r}. Choose from: {', '.join(PRESETS.keys())}")
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError(
            "FFmpeg not found. Install FFmpeg or run `python -m playwright install chromium` "
            "(which bundles FFmpeg)."
        )

    codec, pref_ext, codec_args = detect_video_encoder(ffmpeg)
    actual_out = out_video if out_video.suffix.lower() == pref_ext else out_video.with_suffix(pref_ext)

    # Render procedural light field at clean 480x270 (or proportional) then bicubic-upscale in FFmpeg;
    # soft radial/mesh gradients are inherently band-limited so upscaling is silky smooth & super fast!
    synth_w = 480
    synth_h = max(240, int(round(synth_w * height / float(width))))
    if synth_h % 2 == 1:
        synth_h += 1

    xs = np.linspace(0.0, 1.0, synth_w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, synth_h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    rng = np.random.default_rng(2026)
    grain_field = rng.normal(0.0, 1.0, (synth_h, synth_w, 3)).astype(np.float32)

    total_frames = max(24, int(round(duration * fps)))
    actual_out.parent.mkdir(parents=True, exist_ok=True)
    poster_out = poster_path or actual_out.with_name(f"{actual_out.stem}-poster.png")

    # Save crisp high-res static poster from frame 0
    f0 = render_frame(preset, xx, yy, 0.0, grain_field)
    Image.fromarray(f0).resize((width, height), Image.Resampling.BICUBIC).save(poster_out)

    with tempfile.TemporaryDirectory(prefix="agy-motion-bg-") as tmp:
        mjpeg_path = Path(tmp) / "frames.mjpeg"
        buf = io.BytesIO()
        with mjpeg_path.open("wb") as fh:
            for i in range(total_frames):
                theta = (2.0 * math.pi * i) / float(total_frames)
                rgb = render_frame(preset, xx, yy, theta, grain_field)
                pil_frame = Image.fromarray(rgb).resize((width, height), Image.Resampling.BICUBIC)
                buf.seek(0)
                buf.truncate(0)
                pil_frame.save(buf, format="JPEG", quality=93)
                fh.write(buf.getvalue())

        cmd = [
            ffmpeg,
            "-y",
            "-f",
            "image2pipe",
            "-c:v",
            "mjpeg",
            "-r",
            str(fps),
            "-i",
            str(mjpeg_path),
            *codec_args,
            "-an",
            str(actual_out),
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=180)
        rc = proc.returncode
        stderr_bytes = proc.stderr or b""
    if rc != 0 or not actual_out.is_file():
        raise RuntimeError(f"FFmpeg encoding failed (rc={rc}): {stderr_bytes.decode('utf-8', 'replace')[-500:]}")

    return {
        "ok": True,
        "preset": preset,
        "video": str(actual_out),
        "mp4": str(actual_out),
        "codec": codec,
        "mime_type": "video/webm" if actual_out.suffix.lower() == ".webm" else "video/mp4",
        "poster": str(poster_out),
        "size": [width, height],
        "duration_s": duration,
        "fps": fps,
        "bytes": actual_out.stat().st_size,
        "ffmpeg": ffmpeg,
    }


def embed_video_bg_in_pptx(
    pptx_path: Path,
    mp4_path: Path,
    poster_path: Path,
    *,
    slide_indices: list[int] | None = None,
) -> dict[str, Any]:
    """Embed an auto-playing, muted, looping background video at the bottom z-order of PPTX slides."""
    from lxml import etree
    from pptx import Presentation

    prs = Presentation(str(pptx_path))
    targets = slide_indices or list(range(1, len(prs.slides) + 1))
    embedded: list[int] = []

    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"

    for s_idx in targets:
        if s_idx < 1 or s_idx > len(prs.slides):
            continue
        slide = prs.slides[s_idx - 1]
        mime = "video/webm" if mp4_path.suffix.lower() == ".webm" else "video/mp4"
        movie = slide.shapes.add_movie(
            str(mp4_path),
            0,
            0,
            prs.slide_width,
            prs.slide_height,
            poster_frame_image=str(poster_path),
            mime_type=mime,
        )
        # Move the movie shape element to the very bottom of spTree (right after nvGrpSpPr & grpSpPr)
        sp_tree = slide.shapes._spTree
        el = movie._element
        sp_tree.remove(el)
        insert_at = 0
        for idx, child in enumerate(sp_tree):
            local = etree.QName(child).localname
            if local in ("nvGrpSpPr", "grpSpPr"):
                insert_at = idx + 1
        sp_tree.insert(insert_at, el)

        # Configure PowerPoint/Keynote auto-play & infinite loop on the movie's timing node if present
        timing = slide._element.find(f"{{{p_ns}}}timing")
        if timing is not None:
            for c_media in timing.iter(f"{{{p_ns}}}cMediaNode"):
                c_media.set("vol", "0")
                c_tn = c_media.find(f"{{{p_ns}}}cTn")
                if c_tn is not None:
                    c_tn.set("repeatCount", "indefinite")
                    st_lst = c_tn.find(f"{{{p_ns}}}stCondLst")
                    if st_lst is not None:
                        for cond in list(st_lst):
                            cond.set("delay", "0")
                            for child in list(cond):
                                cond.remove(child)
        embedded.append(s_idx)

    prs.save(str(pptx_path))
    return {"ok": True, "pptx": str(pptx_path), "embedded_slides": embedded}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate seamless Apple Keynote-style looping .mp4 backgrounds locally."
    )
    parser.add_argument(
        "--preset",
        default="titanium-sheen",
        choices=sorted(PRESETS.keys()),
        help="Motion light-field preset",
    )
    parser.add_argument("--out", required=True, help="Output .mp4 path")
    parser.add_argument("--poster", default=None, help="Optional static poster .png path")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--duration", type=float, default=8.0, help="Seamless loop duration in seconds")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument(
        "--embed-pptx",
        default=None,
        help="Optional existing .pptx path to inject this looping video as bottom-layer background",
    )
    parser.add_argument(
        "--slides",
        default=None,
        help="Comma-separated 1-based slide numbers for --embed-pptx (default: all slides)",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    res = generate_motion_bg(
        args.preset,
        Path(args.out),
        width=args.width,
        height=args.height,
        duration=args.duration,
        fps=args.fps,
        poster_path=Path(args.poster) if args.poster else None,
    )
    if args.embed_pptx:
        indices = [int(x.strip()) for x in args.slides.split(",") if x.strip()] if args.slides else None
        embed_res = embed_video_bg_in_pptx(
            Path(args.embed_pptx),
            Path(res["mp4"]),
            Path(res["poster"]),
            slide_indices=indices,
        )
        res["pptx_embed"] = embed_res

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Generated {res['mp4']} ({res['bytes']} bytes) + poster {res['poster']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
