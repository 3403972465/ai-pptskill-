#!/usr/bin/env python3
"""Dual-End Native Editable Data Charts for Oil Slide for Antigravity.

Inspired by Anthropic's pptx skill, Presenton, and McKinsey consulting decks:
  - In HTML (web/index.html): renders a razor-sharp Swiss-editorial inline SVG chart
    with hairline axes, direct numeric data labels, and restrained palette.
  - In native .pptx (html_to_pptx.py): emits a 100% genuine editable OOXML <c:chart>
    (via python-pptx CategoryChartData) whose underlying spreadsheet can be double-clicked
    and edited directly inside WPS Presentation, Microsoft PowerPoint, and Apple Keynote!

Supported chart types:
  - column (vertical bars)
  - bar (horizontal bars)
  - line (line with crisp circular markers)
  - doughnut (clean hollow ring)
  - pie (editorial pie chart)
"""
from __future__ import annotations

import html as html_lib
import json
import math
from typing import Any

from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.util import Pt

SWISS_PALETTE = ("#2B5CFF", "#E5231B", "#0F172A", "#0EA5E9", "#F2A922", "#10B981")


def _parse_hex(hex_str: str | None, fallback: str = "#2B5CFF") -> tuple[int, int, int]:
    s = (hex_str or fallback).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        s = fallback.lstrip("#")
    try:
        return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    except ValueError:
        return (43, 92, 255)


def _rgb(hex_str: str | None, fallback: str = "#2B5CFF") -> RGBColor:
    r, g, b = _parse_hex(hex_str, fallback)
    return RGBColor(r, g, b)


def _fmt_num(v: float, unit: str = "") -> str:
    if abs(v - round(v)) < 1e-6:
        txt = f"{int(round(v)):,}"
    elif abs(v) >= 100:
        txt = f"{v:,.1f}"
    else:
        txt = f"{v:.2f}".rstrip("0").rstrip(".")
    return f"{txt}{unit}"


def normalize_chart_spec(spec: dict[str, Any]) -> dict[str, Any]:
    chart_type = str(spec.get("type") or "column").strip().lower()
    if chart_type not in ("column", "bar", "line", "doughnut", "pie"):
        chart_type = "column"
    categories = [str(c) for c in (spec.get("categories") or [])]
    raw_series = spec.get("series") or []
    series: list[dict[str, Any]] = []
    for idx, s in enumerate(raw_series):
        if not isinstance(s, dict):
            continue
        vals = [float(v) for v in (s.get("values") or [])]
        if not vals:
            continue
        series.append(
            {
                "name": str(s.get("name") or f"Series {idx + 1}"),
                "values": vals,
                "color": str(s.get("color") or SWISS_PALETTE[idx % len(SWISS_PALETTE)]),
            }
        )
    if not categories and series:
        categories = [f"#{i + 1}" for i in range(len(series[0]["values"]))]
    raw_palette = [str(c) for c in (spec.get("palette") or []) if str(c).strip()]
    palette = raw_palette if raw_palette else list(SWISS_PALETTE)
    raw_bar_colors = [str(c) for c in (spec.get("bar_colors") or []) if str(c).strip()]
    highlight_index = spec.get("highlight_index", None)
    if highlight_index is not None:
        try:
            highlight_index = int(highlight_index)
            if highlight_index < 0 and categories:
                highlight_index = len(categories) + highlight_index
        except (TypeError, ValueError):
            highlight_index = None
    ink = str(spec.get("ink") or "#141821")
    is_dark = sum(_parse_hex(ink, "#141821")) > 480
    muted_color = str(spec.get("muted_color") or ("#3A3F4B" if is_dark else "#CBD5E1"))
    return {
        "type": chart_type,
        "title": str(spec.get("title") or "").strip(),
        "unit": str(spec.get("unit") or "").strip(),
        "categories": categories,
        "series": series,
        "palette": palette,
        "bar_colors": raw_bar_colors,
        "highlight_index": highlight_index,
        "muted_color": muted_color,
        "ink": ink,
        "muted": str(spec.get("muted") or "#64748B"),
        "grid": str(spec.get("grid") or ("rgba(255,255,255,0.12)" if is_dark else "rgba(100,116,139,0.22)")),
        "show_legend": bool(spec.get("show_legend", len(series) > 1 or chart_type in ("pie", "doughnut"))),
        "show_labels": bool(spec.get("show_labels", True)),
    }


def _bar_fill_hex(spec: dict[str, Any], series_idx: int, cat_idx: int) -> str:
    """Resolve bar color with Storytelling-With-Data pre-attentive highlight support."""
    base = spec["series"][series_idx]["color"]
    if len(spec["series"]) == 1:
        bcols = spec.get("bar_colors") or []
        if cat_idx < len(bcols):
            return bcols[cat_idx]
        hi = spec.get("highlight_index")
        if hi is not None:
            return base if cat_idx == hi else str(spec.get("muted_color") or "#CBD5E1")
    return base


def add_native_pptx_chart(
    slide: Any,
    left_emu: int,
    top_emu: int,
    width_emu: int,
    height_emu: int,
    raw_spec: dict[str, Any],
    *,
    font_name: str = "Microsoft YaHei",
) -> Any | None:
    """Insert a 100% native editable OOXML <c:chart> onto a python-pptx slide."""
    spec = normalize_chart_spec(raw_spec)
    if not spec["categories"] or not spec["series"]:
        return None

    type_map = {
        "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
        "bar": XL_CHART_TYPE.BAR_CLUSTERED,
        "line": XL_CHART_TYPE.LINE_MARKERS,
        "doughnut": XL_CHART_TYPE.DOUGHNUT,
        "pie": XL_CHART_TYPE.PIE,
    }
    xl_type = type_map[spec["type"]]

    chart_data = CategoryChartData()
    chart_data.categories = spec["categories"]
    series_list = spec["series"][:1] if spec["type"] in ("pie", "doughnut") else spec["series"]
    for s in series_list:
        vals = s["values"][: len(spec["categories"])]
        if len(vals) < len(spec["categories"]):
            vals = vals + [0.0] * (len(spec["categories"]) - len(vals))
        chart_data.add_series(s["name"], vals)

    graphic_frame = slide.shapes.add_chart(xl_type, left_emu, top_emu, width_emu, height_emu, chart_data)
    chart = graphic_frame.chart
    ink_rgb = _rgb(spec["ink"], "#141821")
    muted_rgb = _rgb(spec["muted"], "#64748B")

    # Title styling
    if spec["title"]:
        chart.has_title = True
        tf = chart.chart_title.text_frame
        tf.text = spec["title"]
        for p in tf.paragraphs:
            p.font.name = font_name
            p.font.size = Pt(15)
            p.font.bold = False
            p.font.color.rgb = ink_rgb
    else:
        chart.has_title = False

    # Legend styling
    chart.has_legend = spec["show_legend"]
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.name = font_name
        chart.legend.font.size = Pt(10)
        chart.legend.font.color.rgb = muted_rgb

    # Series palette & direct data labels
    plot = chart.plots[0]
    if spec["show_labels"]:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.font.name = font_name
        dl.font.size = Pt(10)
        dl.font.color.rgb = ink_rgb
        if spec["type"] in ("pie", "doughnut"):
            try:
                dl.show_percentage = True
                dl.show_value = False
                dl.show_category_name = False
                dl.font.bold = True
                dl.font.color.rgb = RGBColor(255, 255, 255)
            except Exception:
                pass
        elif spec["type"] in ("column", "bar"):
            try:
                dl.position = XL_LABEL_POSITION.OUTSIDE_END
            except Exception:
                pass

    palette = spec.get("palette") or list(SWISS_PALETTE)
    if spec["type"] in ("pie", "doughnut"):
        s0 = chart.series[0]
        for idx, pt in enumerate(s0.points):
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = _rgb(palette[idx % len(palette)])
    else:
        for idx, ser in enumerate(chart.series):
            col_rgb = _rgb(series_list[idx]["color"])
            if spec["type"] == "line":
                ser.format.line.color.rgb = col_rgb
                ser.format.line.width = Pt(2.5)
                ser.smooth = False
            else:
                ser.format.fill.solid()
                ser.format.fill.fore_color.rgb = col_rgb
                ser.format.line.fill.background()
                # Storytelling-With-Data pre-attentive per-bar color highlighting
                if len(series_list) == 1 and (spec.get("bar_colors") or spec.get("highlight_index") is not None):
                    for pt_idx, pt in enumerate(ser.points):
                        pt.format.fill.solid()
                        pt.format.fill.fore_color.rgb = _rgb(_bar_fill_hex(spec, 0, pt_idx))
                        pt.format.line.fill.background()

        # Restrained hairline axes (Swiss editorial aesthetic)
        try:
            cat_ax = chart.category_axis
            cat_ax.tick_labels.font.name = font_name
            cat_ax.tick_labels.font.size = Pt(10)
            cat_ax.tick_labels.font.color.rgb = muted_rgb
            cat_ax.has_major_gridlines = False
            cat_ax.format.line.color.rgb = muted_rgb
        except Exception:
            pass
        try:
            val_ax = chart.value_axis
            val_ax.tick_labels.font.name = font_name
            val_ax.tick_labels.font.size = Pt(10)
            val_ax.tick_labels.font.color.rgb = muted_rgb
            val_ax.has_major_gridlines = True
            _is_dark_chart = sum(_parse_hex(spec["ink"], "#141821")) > 480
            val_ax.major_gridlines.format.line.color.rgb = RGBColor(48, 54, 68) if _is_dark_chart else RGBColor(210, 216, 224)
            val_ax.format.line.fill.background()
        except Exception:
            pass

    return graphic_frame


def render_chart_svg(raw_spec: dict[str, Any], width: int = 860, height: int = 440) -> str:
    """Render a matching Swiss-editorial SVG for web/index.html HTML parity."""
    spec = normalize_chart_spec(raw_spec)
    cats = spec["categories"]
    series = spec["series"]
    if not cats or not series:
        return ""
    ink = html_lib.escape(spec["ink"])
    muted = html_lib.escape(spec["muted"])
    grid = html_lib.escape(spec["grid"])
    unit = spec["unit"]

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="100%" height="100%" style="display:block;overflow:visible;">'
    ]
    top_pad = 54 if spec["title"] else 24
    if spec["title"]:
        parts.append(
            f'<text x="12" y="30" fill="{ink}" font-size="22" font-weight="500" '
            f'font-family="var(--font-sans, sans-serif)">{html_lib.escape(spec["title"])}</text>'
        )

    bot_pad = 64 if spec["show_legend"] else 42
    left_pad = 120 if spec["type"] == "bar" else 64
    right_pad = 36
    pw = max(120, width - left_pad - right_pad)
    ph = max(100, height - top_pad - bot_pad)

    if spec["type"] in ("pie", "doughnut"):
        vals = series[0]["values"][: len(cats)]
        tot = sum(max(0.0, v) for v in vals) or 1.0
        cx, cy = width * 0.42, top_pad + ph * 0.50
        r_out = min(pw, ph) * 0.42
        r_in = r_out * 0.56 if spec["type"] == "doughnut" else 0.0
        ang = -math.pi / 2.0
        palette = spec.get("palette") or list(SWISS_PALETTE)
        for idx, v in enumerate(vals):
            frac = max(0.0, v) / tot
            sweep = frac * 2.0 * math.pi
            a1 = ang + sweep
            large = 1 if sweep > math.pi else 0
            x0, y0 = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)
            x1, y1 = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
            col = palette[idx % len(palette)]
            if r_in > 0:
                xi0, yi0 = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
                xi1, yi1 = cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)
                d = (
                    f"M {x0:.1f} {y0:.1f} A {r_out:.1f} {r_out:.1f} 0 {large} 1 {x1:.1f} {y1:.1f} "
                    f"L {xi0:.1f} {yi0:.1f} A {r_in:.1f} {r_in:.1f} 0 {large} 0 {xi1:.1f} {yi1:.1f} Z"
                )
            else:
                d = f"M {cx:.1f} {cy:.1f} L {x0:.1f} {y0:.1f} A {r_out:.1f} {r_out:.1f} 0 {large} 1 {x1:.1f} {y1:.1f} Z"
            parts.append(f'<path d="{d}" fill="{col}" />')
            # Clean right-hand legend list
            ly = top_pad + 36 + idx * 34
            lx = width * 0.72
            parts.append(f'<rect x="{lx:.1f}" y="{ly - 12:.1f}" width="12" height="12" rx="2" fill="{col}" />')
            parts.append(
                f'<text x="{lx + 20:.1f}" y="{ly:.1f}" fill="{ink}" font-size="16" '
                f'font-family="var(--font-sans, sans-serif)">{html_lib.escape(cats[idx])} · '
                f'{html_lib.escape(_fmt_num(v, unit))}</text>'
            )
            ang = a1
    else:
        all_vals = [v for s in series for v in s["values"]]
        vmax = max(all_vals) if all_vals else 1.0
        vmax = vmax * 1.15 if vmax > 0 else 1.0
        n_cat = len(cats)
        n_ser = len(series)

        if spec["type"] == "bar":
            # Horizontal clustered bars
            for g in range(5):
                gx = left_pad + pw * g / 4.0
                parts.append(f'<line x1="{gx:.1f}" y1="{top_pad}" x2="{gx:.1f}" y2="{top_pad + ph}" stroke="{grid}" stroke-width="1" />')
            group_h = ph / max(1, n_cat)
            bar_h = min(32.0, (group_h * 0.68) / max(1, n_ser))
            for ci, cat in enumerate(cats):
                cy0 = top_pad + ci * group_h + (group_h - bar_h * n_ser) / 2.0
                parts.append(
                    f'<text x="{left_pad - 12}" y="{top_pad + ci * group_h + group_h * 0.55:.1f}" '
                    f'text-anchor="end" fill="{muted}" font-size="16">{html_lib.escape(cat)}</text>'
                )
                for si, ser in enumerate(series):
                    val = ser["values"][ci] if ci < len(ser["values"]) else 0.0
                    bw = max(2.0, (max(0.0, val) / vmax) * pw)
                    by = cy0 + si * bar_h
                    bfill = html_lib.escape(_bar_fill_hex(spec, si, ci))
                    parts.append(f'<rect x="{left_pad}" y="{by:.1f}" width="{bw:.1f}" height="{max(4.0, bar_h - 3):.1f}" fill="{bfill}" rx="2" />')
                    if spec["show_labels"]:
                        parts.append(
                            f'<text x="{left_pad + bw + 8:.1f}" y="{by + bar_h * 0.68:.1f}" fill="{ink}" '
                            f'font-size="15" font-family="var(--font-mono, monospace)">{html_lib.escape(_fmt_num(val, unit))}</text>'
                        )
        else:
            # Horizontal hairline gridlines
            for g in range(5):
                gy = top_pad + ph * (1.0 - g / 4.0)
                gv = vmax * g / 4.0
                parts.append(f'<line x1="{left_pad}" y1="{gy:.1f}" x2="{left_pad + pw}" y2="{gy:.1f}" stroke="{grid}" stroke-width="1" />')
                parts.append(
                    f'<text x="{left_pad - 10}" y="{gy + 5:.1f}" text-anchor="end" fill="{muted}" '
                    f'font-size="14" font-family="var(--font-mono, monospace)">{html_lib.escape(_fmt_num(gv))}</text>'
                )
            group_w = pw / max(1, n_cat)
            for ci, cat in enumerate(cats):
                cx = left_pad + (ci + 0.5) * group_w
                parts.append(
                    f'<text x="{cx:.1f}" y="{top_pad + ph + 26}" text-anchor="middle" fill="{muted}" font-size="16">{html_lib.escape(cat)}</text>'
                )

            if spec["type"] == "column":
                bar_w = min(56.0, (group_w * 0.62) / max(1, n_ser))
                for ci in range(n_cat):
                    gx0 = left_pad + ci * group_w + (group_w - bar_w * n_ser) / 2.0
                    for si, ser in enumerate(series):
                        val = ser["values"][ci] if ci < len(ser["values"]) else 0.0
                        bh = max(2.0, (max(0.0, val) / vmax) * ph)
                        bx = gx0 + si * bar_w
                        by = top_pad + ph - bh
                        bfill = html_lib.escape(_bar_fill_hex(spec, si, ci))
                        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{max(6.0, bar_w - 4):.1f}" height="{bh:.1f}" fill="{bfill}" rx="2" />')
                        if spec["show_labels"]:
                            parts.append(
                                f'<text x="{bx + (bar_w - 4) / 2.0:.1f}" y="{by - 8:.1f}" text-anchor="middle" '
                                f'fill="{ink}" font-size="15" font-family="var(--font-mono, monospace)">{html_lib.escape(_fmt_num(val, unit))}</text>'
                            )
            else:
                # Line chart with crisp markers
                for ser in series:
                    pts = []
                    for ci in range(n_cat):
                        val = ser["values"][ci] if ci < len(ser["values"]) else 0.0
                        px = left_pad + (ci + 0.5) * group_w
                        py = top_pad + ph - (max(0.0, val) / vmax) * ph
                        pts.append((px, py, val))
                    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
                    parts.append(f'<polyline fill="none" stroke="{ser["color"]}" stroke-width="3" points="{poly}" />')
                    for px, py, val in pts:
                        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{ser["color"]}" stroke="#FFFFFF" stroke-width="2" />')
                        if spec["show_labels"]:
                            parts.append(
                                f'<text x="{px:.1f}" y="{py - 12:.1f}" text-anchor="middle" fill="{ink}" '
                                f'font-size="15" font-family="var(--font-mono, monospace)">{html_lib.escape(_fmt_num(val, unit))}</text>'
                            )

        if spec["show_legend"]:
            ly = height - 14
            lx = left_pad
            for ser in series:
                parts.append(f'<rect x="{lx}" y="{ly - 11}" width="12" height="12" rx="2" fill="{ser["color"]}" />')
                parts.append(f'<text x="{lx + 18}" y="{ly}" fill="{muted}" font-size="15">{html_lib.escape(ser["name"])}</text>')
                lx += 28 + len(ser["name"]) * 14 + 28

    parts.append("</svg>")
    return "".join(parts)
