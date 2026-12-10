#!/usr/bin/env python3
"""Corporate & Academic PPTX Template DNA Extractor (inspired by agent-slides & PPTAgent).

Analyzes any existing .pptx template file to extract:
  - Canvas aspect ratio & pixel dimensions
  - Exact OOXML theme color scheme (<a:clrScheme>: dk1, lt1, dk2, lt2, accent1..6)
  - Theme typography (<a:fontScheme>: major/minor Latin & East Asian fonts)
  - Slide Master & Layout placeholder contracts (title, subtitle, body, picture, footer zones)
  - Auto-polarity detection (light vs dark ground)

Optionally saves a ready-to-use Style Pack JSON directly into references/style-packs/
(or ~/.gemini/config/agy-oil-slide/style-packs/) so the agent can generate brand-compliant
presentations faithfully matching any corporate or university template.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from pptx import Presentation

NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
EMU_PER_INCH = 914400.0


def _lum(hex_color: str) -> float:
    s = hex_color.lstrip("#")
    if len(s) != 6:
        return 0.5
    r, g, b = int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _extract_theme_xml(pptx_path: Path) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    colors: dict[str, str] = {}
    fonts: dict[str, dict[str, str]] = {"major": {}, "minor": {}}
    with zipfile.ZipFile(pptx_path, "r") as zf:
        theme_names = sorted(n for n in zf.namelist() if re.match(r"ppt/theme/theme\d+\.xml$", n))
        if not theme_names:
            return colors, fonts
        root = ET.fromstring(zf.read(theme_names[0]))

    clr_scheme = root.find(f".//{{{NS_A}}}clrScheme")
    if clr_scheme is not None:
        for child in clr_scheme:
            tag = child.tag.split("}")[-1]
            srgb = child.find(f"{{{NS_A}}}srgbClr")
            sys_clr = child.find(f"{{{NS_A}}}sysClr")
            if srgb is not None and srgb.attrib.get("val"):
                colors[tag] = "#" + srgb.attrib["val"].upper()
            elif sys_clr is not None and sys_clr.attrib.get("lastClr"):
                colors[tag] = "#" + sys_clr.attrib["lastClr"].upper()

    font_scheme = root.find(f".//{{{NS_A}}}fontScheme")
    if font_scheme is not None:
        for slot, tag_name in (("major", "majorFont"), ("minor", "minorFont")):
            node = font_scheme.find(f"{{{NS_A}}}{tag_name}")
            if node is None:
                continue
            for script_key in ("latin", "ea", "cs"):
                el = node.find(f"{{{NS_A}}}{script_key}")
                if el is not None and el.attrib.get("typeface"):
                    fonts[slot][script_key] = el.attrib["typeface"]
            for f_el in node.findall(f"{{{NS_A}}}font"):
                if f_el.attrib.get("script") in ("Hans", "Hant") and f_el.attrib.get("typeface"):
                    fonts[slot]["cjk"] = f_el.attrib["typeface"]
                    break
    return colors, fonts


def _infer_ratio(w_in: float, h_in: float) -> str:
    r = w_in / max(h_in, 0.01)
    if abs(r - 16.0 / 9.0) < 0.08:
        return "16:9"
    if abs(r - 3.0 / 4.0) < 0.08:
        return "3:4"
    if abs(r - 9.0 / 16.0) < 0.08:
        return "9:16"
    if abs(r - 1.0) < 0.08:
        return "1:1"
    if abs(r - 4.0 / 3.0) < 0.08:
        return "4:3"
    return f"{round(w_in * 144)}x{round(h_in * 144)}"


def extract_template_dna(pptx_path: Path) -> dict[str, Any]:
    """Inspect a .pptx template and return a structured Template DNA & Layout Contract."""
    pptx_path = pptx_path.resolve()
    if not pptx_path.is_file():
        raise FileNotFoundError(f"Template PPTX not found: {pptx_path}")

    prs = Presentation(str(pptx_path))
    w_in = float(prs.slide_width) / EMU_PER_INCH
    h_in = float(prs.slide_height) / EMU_PER_INCH
    ratio = _infer_ratio(w_in, h_in)

    theme_colors, theme_fonts = _extract_theme_xml(pptx_path)

    # Determine primary ground, ink, and accent from theme + first slide background
    bg_hex = theme_colors.get("lt1", "#F7F8FA")
    ink_hex = theme_colors.get("dk1", "#141821")
    accent_hex = theme_colors.get("accent1", "#2B5CFF")
    accent2_hex = theme_colors.get("accent2", "#E55328")

    if prs.slides:
        try:
            fill = prs.slides[0].background.fill
            if fill and fill.type is not None and getattr(fill, "fore_color", None) and fill.fore_color.rgb:
                bg_hex = "#" + str(fill.fore_color.rgb).upper()
        except Exception:
            pass

    polarity = "dark" if _lum(bg_hex) < 0.42 else "light"
    if polarity == "dark" and _lum(ink_hex) < 0.5:
        ink_hex = theme_colors.get("lt1", "#F3F6FA")
    elif polarity == "light" and _lum(ink_hex) > 0.55:
        ink_hex = theme_colors.get("dk1", "#141821")

    # Extract layout placeholder zones normalized to 1920x1080 (or ratio-equivalent 100% coords)
    layouts: list[dict[str, Any]] = []
    for idx, layout in enumerate(prs.slide_layouts):
        zones = []
        for ph in layout.placeholders:
            try:
                zones.append(
                    {
                        "idx": ph.placeholder_format.idx,
                        "type": str(ph.placeholder_format.type).split(".")[-1].split(" ")[0],
                        "name": ph.name,
                        "x_pct": round(float(ph.left) / float(prs.slide_width), 4),
                        "y_pct": round(float(ph.top) / float(prs.slide_height), 4),
                        "w_pct": round(float(ph.width) / float(prs.slide_width), 4),
                        "h_pct": round(float(ph.height) / float(prs.slide_height), 4),
                    }
                )
            except Exception:
                continue
        layouts.append({"index": idx, "name": layout.name, "placeholder_count": len(zones), "zones": zones})

    # Inspect sample slide font usage for empirical overrides
    observed_fonts: dict[str, int] = {}
    for s in list(prs.slides)[:12]:
        for sh in s.shapes:
            if not sh.has_text_frame:
                continue
            for para in sh.text_frame.paragraphs:
                for run in para.runs:
                    if run.font.name:
                        observed_fonts[run.font.name] = observed_fonts.get(run.font.name, 0) + len(run.text or "")
    top_fonts = [f for f, _ in sorted(observed_fonts.items(), key=lambda kv: -kv[1])[:4]]

    slug = re.sub(r"[^a-z0-9]+", "-", pptx_path.stem.lower()).strip("-") or "custom-template"
    display_font = theme_fonts["major"].get("cjk") or theme_fonts["major"].get("ea") or theme_fonts["major"].get("latin") or (top_fonts[0] if top_fonts else "Noto Sans SC")
    body_font = theme_fonts["minor"].get("cjk") or theme_fonts["minor"].get("ea") or theme_fonts["minor"].get("latin") or (top_fonts[1] if len(top_fonts) > 1 else display_font)

    style_pack_obj = {
        "id": slug,
        "name": f"{pptx_path.stem}（母版提取）",
        "en_name": f"{pptx_path.stem} Brand Template",
        "polarity": polarity,
        "palette": {
            "bg": bg_hex,
            "ink": ink_hex,
            "ink_muted": "#94A3B8" if polarity == "dark" else "#5B6574",
            "accent": accent_hex,
            "accent_secondary": accent2_hex,
            "theme_scheme": theme_colors,
        },
        "typography": {
            "font_style": "sans",
            "display_font": display_font,
            "body_font": body_font,
            "observed_fonts": top_fonts,
        },
        "theme_json": {
            "ratio": ratio if ratio in ("16:9", "3:4", "9:16", "1:1") else "16:9",
            "bg": bg_hex,
            "ink": ink_hex,
            "accent": accent_hex,
            "font_style": "sans",
            "motion": "refined",
            "bg_motion": "none",
            "style_pack": slug,
        },
        "style_dna": (
            f"Brand template extracted from {pptx_path.name}: {polarity} ground ({bg_hex}), "
            f"primary ink ({ink_hex}), brand accent ({accent_hex}), display font '{display_font}', "
            f"body font '{body_font}', {len(layouts)} master layouts."
        ),
    }

    return {
        "ok": True,
        "source": str(pptx_path),
        "canvas": {"width_in": round(w_in, 3), "height_in": round(h_in, 3), "ratio": ratio},
        "polarity": polarity,
        "theme_colors": theme_colors,
        "theme_fonts": theme_fonts,
        "observed_fonts": top_fonts,
        "slide_count": len(prs.slides),
        "layouts_count": len(layouts),
        "layouts": layouts,
        "style_pack": style_pack_obj,
    }


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="Extract Brand Template DNA & Style Pack from any .pptx file.")
    parser.add_argument("pptx", help="Path to source corporate/academic .pptx template")
    parser.add_argument("--save-pack", help="Optional output path to save extracted Style Pack JSON")
    parser.add_argument("--out-contract", help="Optional output path to save full Template DNA & layout contract JSON")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    dna = extract_template_dna(Path(args.pptx))
    if args.save_pack:
        p = Path(args.save_pack)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(dna["style_pack"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.out_contract:
        c = Path(args.out_contract)
        c.parent.mkdir(parents=True, exist_ok=True)
        c.write_text(json.dumps(dna, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(dna, ensure_ascii=False, indent=2))
    else:
        sp = dna["style_pack"]
        print(
            f"Template DNA extracted: {Path(args.pptx).name} | {dna['canvas']['ratio']} | "
            f"{dna['polarity']} | bg={sp['palette']['bg']} ink={sp['palette']['ink']} accent={sp['palette']['accent']} | "
            f"{dna['layouts_count']} master layouts"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
