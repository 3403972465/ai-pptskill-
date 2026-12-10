#!/usr/bin/env python3
"""Apple Keynote x Scientific Defense Reusable Component Library for agy-oil-slide.

Implements dual-polarity (Obsidian Cinema #000000 + Apple Pearl #F5F5F7) high-craft
slide primitives that compile cleanly into 100% native editable WPS/PowerPoint shapes,
tables, and OOXML <c:chart> graphs:

  - Whisper-quiet Keynote header & footer chrome
  - Asymmetric Apple Bento Launch Grid (1 Giant Hero Tile + 2x2 Satellite Spec Tiles)
  - Properly-nested Bento Native Editable OOXML Chart Container
  - Native-Editable Multi-Stage Technical Roadmap Flowchart (技术路线图)
  - Native-Editable 12-Month Horizontal Gantt Milestone Timeline
  - Backup Q&A Armor Slide Header Tag
"""
from __future__ import annotations

import html as html_lib
import json
import sys
from pathlib import Path
from typing import Any, Sequence

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import native_chart as nc  # noqa: E402

KEYNOTE_SCIENCE_CSS = """
:root {
  --font-display: "PingFang SC", "Microsoft YaHei", "SF Pro Display", "Segoe UI", sans-serif;
  --font-body: "PingFang SC", "Microsoft YaHei", "SF Pro Text", "Segoe UI", sans-serif;
  --font-mono: "SF Mono", "Consolas", "JetBrains Mono", monospace;
}

.ak-top {
  position: absolute; left: 84px; right: 84px; top: 36px; height: 28px;
  display: flex; align-items: center; justify-content: space-between;
  font-family: var(--font-mono); font-size: 13px; letter-spacing: 0.08em;
}
.ak-top.dark { color: #8E8E93; }
.ak-top.light { color: #6E6E73; }
.ak-top .dc-brand { font-weight: 600; color: #2997FF; }
.ak-top.light .dc-brand { color: #0052A5; }

.ak-headline {
  position: absolute; left: 84px; right: 84px; top: 78px; margin: 0;
  font-family: var(--font-display); font-size: 46px; font-weight: 600;
  line-height: 1.16; letter-spacing: -0.025em;
}
.ak-headline.dark { color: #F5F5F7; }
.ak-headline.light { color: #1D1D1F; }

.ak-sub {
  position: absolute; left: 84px; right: 110px; top: 140px; margin: 0;
  font-family: var(--font-body); font-size: 20.5px; font-weight: 400; line-height: 1.45;
}
.ak-sub.dark { color: #A1A1A6; }
.ak-sub.light { color: #6E6E73; }

.ak-footer {
  position: absolute; left: 84px; right: 84px; bottom: 28px; height: 24px;
  display: flex; align-items: center; justify-content: space-between;
  font-family: var(--font-body); font-size: 13px;
}
.ak-footer.dark { color: #A1A1A6; }
.ak-footer.dark .dc-source {
  background: rgba(0, 0, 0, 0.72);
  padding: 2px 10px;
  border-radius: 6px;
}
.ak-footer.light { color: #64748B; }
.ak-footer .dc-page { font-family: var(--font-mono); font-size: 13px; }

.ak-bento-dark {
  background: rgba(13, 17, 25, 0.86);
  border: 1px solid rgba(148, 179, 224, 0.20);
  border-radius: 22px;
  padding: 26px 30px;
  box-sizing: border-box;
}
.ak-bento-glass {
  background: rgba(12, 16, 24, 0.82);
  border: 1px solid rgba(180, 206, 240, 0.22);
  border-radius: 22px;
  padding: 28px 32px;
  box-sizing: border-box;
}
.ak-bento-light {
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 22px;
  padding: 24px 28px;
  box-sizing: border-box;
}

.ak-table {
  width: 100%; border-collapse: collapse; background: rgba(255, 255, 255, 0.94);
  border-radius: 18px; overflow: hidden;
  border-top: 2px solid #0F172A; border-bottom: 1.5px solid #CBD5E1;
  font-size: 16.5px; color: #1D1D1F;
}
.ak-table th {
  text-align: left; font-weight: 600; font-size: 15px; color: #475569;
  padding: 16px 18px; border-bottom: 1px solid #E2E8F0; background: #F8FAFC;
}
.ak-table td {
  padding: 16px 18px; border-bottom: 1px solid #F1F5F9; line-height: 1.48; vertical-align: middle;
}
.ak-table th.hl { color: #0052A5; background: #EEF5FF; }
.ak-table td.hl { background: #F5F9FF; color: #0F172A; font-weight: 500; }

.ak-strip-dark {
  background: rgba(13, 17, 25, 0.88); border: 1px solid rgba(148, 179, 224, 0.22);
  border-left: 3px solid #2997FF; border-radius: 16px;
  padding: 16px 28px; display: flex; align-items: center; gap: 22px; box-sizing: border-box;
}
.ak-strip-light {
  background: #0F172A; border-left: 4px solid #2997FF; border-radius: 16px;
  padding: 16px 28px; display: flex; align-items: center; gap: 22px; box-sizing: border-box;
}
.ak-strip-tag {
  font-family: var(--font-mono); font-size: 13px; font-weight: 700;
  color: #2997FF; letter-spacing: 0.1em; white-space: nowrap;
}
.ak-strip-txt {
  font-size: 16.5px; color: #F5F5F7; line-height: 1.42;
}
""".strip()


def render_keynote_header(
    *,
    brand: str,
    chapter: str,
    headline: str,
    subtitle: str,
    dark: bool,
    page: int,
    total: int,
    backup_tag: str | None = None,
) -> str:
    mode = "dark" if dark else "light"
    right_txt = f"{backup_tag} · {chapter}" if backup_tag else f"{chapter} · {page:02d} / {total:02d}"
    return (
        f'<div class="ak-top {mode}">'
        f'<span class="dc-brand">{html_lib.escape(brand)}</span>'
        f'<span class="dc-nav-item">{html_lib.escape(right_txt)}</span>'
        f"</div>\n"
        f'<h1 class="ak-headline {mode}">{headline}</h1>\n'
        f'<p class="ak-sub {mode}">{subtitle}</p>'
    )


def render_keynote_footer(
    *,
    source: str,
    dark: bool,
    page: int,
    total: int,
    page_label: str | None = None,
) -> str:
    mode = "dark" if dark else "light"
    pg = page_label or f"{page:02d} / {total:02d}"
    return (
        f'<div class="ak-footer {mode}">'
        f'<span class="dc-source">{html_lib.escape(source)}</span>'
        f'<span class="dc-page">{html_lib.escape(pg)}</span>'
        f"</div>"
    )


def render_keynote_chart(
    *,
    left: int,
    top: int,
    width: int,
    height: int,
    spec: dict[str, Any],
    dark: bool,
) -> str:
    """Wrap a native editable OOXML chart inside a rounded Apple Bento card."""
    norm = nc.normalize_chart_spec(spec)
    inner_w = max(240, width - 48)
    inner_h = max(180, height - 48)
    svg = nc.render_chart_svg(norm, width=inner_w, height=inner_h)
    attr = html_lib.escape(json.dumps(norm, ensure_ascii=False), quote=True)
    cls = "ak-bento-dark" if dark else "ak-bento-light"
    return (
        f'<div class="{cls}" '
        f'style="position:absolute;left:{left}px;top:{top}px;width:{width}px;height:{height}px;padding:24px;">'
        f'<div class="oil-chart" style="width:{inner_w}px;height:{inner_h}px;" '
        f'data-pptx-chart="{attr}">{svg}</div>'
        f"</div>"
    )


def render_asymmetric_bento(
    *,
    hero: dict[str, Any],
    satellites: Sequence[dict[str, Any]],
    top: int = 236,
    height: int = 702,
    use_glass: bool = True,
) -> str:
    """Render an Apple Special Event asymmetric Bento launch grid (1 hero + 4 satellites)."""
    cls = "ak-bento-glass" if use_glass else "ak-bento-dark"
    h_accent = html_lib.escape(str(hero.get("accent") or "#2997FF"))
    h_bullets = "<br>".join(
        f'• {line}' for line in (hero.get("bullets") or [])
    )
    parts = [
        f'<div class="{cls}" style="position:absolute;left:84px;top:{top}px;width:684px;height:{height}px;border-top:3px solid {h_accent};">'
        f'<div style="font-family:var(--font-mono);font-size:14.5px;font-weight:700;color:{h_accent};letter-spacing:0.11em;">{html_lib.escape(str(hero.get("eyebrow", "")))}</div>'
        f'<div style="font-family:var(--font-mono);font-size:108px;font-weight:700;color:#FFFFFF;margin-top:42px;line-height:1.0;letter-spacing:-0.03em;">{html_lib.escape(str(hero.get("value", "")))}</div>'
        f'<div style="font-size:25px;font-weight:600;color:{h_accent};margin-top:18px;">{html_lib.escape(str(hero.get("delta", "")))}</div>'
        f'<div style="margin-top:40px;padding-top:26px;border-top:1px solid rgba(255,255,255,0.14);font-size:18.5px;color:#D1D1D6;line-height:1.95;">{h_bullets}</div>'
        f"</div>"
    ]
    sat_h = (height - 28) // 2
    coords = [
        (796, top),
        (1330, top),
        (796, top + sat_h + 28),
        (1330, top + sat_h + 28),
    ]
    for (sx, sy), sat in zip(coords, satellites[:4]):
        sc = html_lib.escape(str(sat.get("accent") or "#2997FF"))
        parts.append(
            f'<div class="{cls}" style="position:absolute;left:{sx}px;top:{sy}px;width:506px;height:{sat_h}px;border-top:3px solid {sc};">'
            f'<div style="font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:{sc};letter-spacing:0.1em;">{html_lib.escape(str(sat.get("eyebrow", "")))}</div>'
            f'<div style="font-family:var(--font-mono);font-size:80px;font-weight:700;color:{sc};margin-top:16px;line-height:1.05;">{html_lib.escape(str(sat.get("value", "")))}</div>'
            f'<div style="font-size:20.5px;font-weight:600;color:#F5F5F7;margin-top:14px;">{html_lib.escape(str(sat.get("title", "")))}</div>'
            f'<div style="font-size:15.5px;color:#A1A1A6;margin-top:6px;line-height:1.45;">{html_lib.escape(str(sat.get("desc", "")))}</div>'
            f"</div>"
        )
    return "\n".join(parts)


def render_process_roadmap(
    *,
    stages: Sequence[dict[str, Any]],
    top: int = 236,
    height: int = 588,
    dark: bool = False,
) -> str:
    """Render a native-editable 4-stage technical roadmap flowchart with directional chevrons."""
    n = max(1, min(4, len(stages)))
    total_w = 1752
    arrow_w = 42
    card_w = (total_w - arrow_w * (n - 1)) // n
    cls = "ak-bento-dark" if dark else "ak-bento-light"
    title_col = "#F5F5F7" if dark else "#1D1D1F"
    body_col = "#D1D1D6" if dark else "#424245"
    rule_col = "#2A2E38" if dark else "#E5E5EA"
    arrow_col = "#2997FF" if dark else "#0052A5"

    parts: list[str] = []
    for idx, st in enumerate(stages[:n]):
        x = 84 + idx * (card_w + arrow_w)
        accent = html_lib.escape(str(st.get("accent") or ("#2997FF" if dark else "#0052A5")))
        badge_bg = html_lib.escape(str(st.get("badge_bg") or ("#0A1324" if dark else "#EEF5FF")))
        badge_fg = html_lib.escape(str(st.get("badge_fg") or accent))
        items_html = "<br>".join(f"• {html_lib.escape(str(it))}" for it in (st.get("items") or []))
        parts.append(
            f'<div class="{cls}" style="position:absolute;left:{x}px;top:{top}px;width:{card_w}px;height:{height}px;border-top:3px solid {accent};padding:22px 24px;">'
            f'<div style="font-family:var(--font-mono);font-size:13px;font-weight:700;color:{accent};letter-spacing:0.08em;">{html_lib.escape(str(st.get("step", f"STEP 0{idx+1}")))}</div>'
            f'<div style="font-size:23px;font-weight:600;color:{title_col};margin-top:8px;line-height:1.25;">{html_lib.escape(str(st.get("title", "")))}</div>'
            f'<div style="margin:18px 0 18px 0;padding:12px 14px;background:{badge_bg};border-radius:12px;">'
            f'<div style="font-family:var(--font-mono);font-size:20px;font-weight:700;color:{badge_fg};">{html_lib.escape(str(st.get("method", "")))}</div>'
            f'<div style="font-size:13.5px;color:{body_col};margin-top:4px;">{html_lib.escape(str(st.get("method_sub", "")))}</div>'
            f"</div>"
            f'<div style="font-size:16.5px;color:{body_col};line-height:1.88;">{items_html}</div>'
            f'<div style="position:absolute;left:24px;right:24px;bottom:20px;padding-top:12px;border-top:1px solid {rule_col};font-family:var(--font-mono);font-size:13.5px;font-weight:600;color:{accent};">'
            f'输出：{html_lib.escape(str(st.get("output", "")))}'
            f"</div>"
            f"</div>"
        )
        if idx < n - 1:
            ax = x + card_w + 4
            ay = top + height // 2 - 17
            circ_bg = "#1D2433" if dark else "#E8F0FE"
            parts.append(
                f'<div style="position:absolute;left:{ax}px;top:{ay}px;width:34px;height:34px;'
                f'background:{circ_bg};border-radius:17px;'
                f'display:flex;align-items:center;justify-content:center;font-family:var(--font-mono);'
                f'font-size:20px;font-weight:700;color:{arrow_col};">→</div>'
            )
    return "\n".join(parts)


def render_gantt_timeline(
    *,
    rows: Sequence[dict[str, Any]],
    top: int = 236,
    height: int = 610,
    total_months: int = 12,
) -> str:
    """Render a native-editable 12-month horizontal Gantt milestone chart inside an Apple Bento card."""
    card_left = 84
    card_w = 1752
    label_w = 430
    deliver_w = 340
    track_w = card_w - 56 - label_w - deliver_w - 36
    row_h = max(84, (height - 110) // max(1, len(rows)))

    header_months = "".join(
        f'<div style="flex:1;text-align:center;font-family:var(--font-mono);font-size:13.5px;color:#6E6E73;">M{m}</div>'
        for m in range(1, total_months + 1)
    )
    status_styles = {
        "done": ("#15803D", "#DCFCE7", "已完成"),
        "active": ("#0052A5", "#DBEAFE", "重点推进"),
        "planned": ("#475569", "#F1F5F9", "计划执行"),
    }

    rows_html: list[str] = []
    for idx, row in enumerate(rows):
        start_m = max(1, int(row.get("start", 1)))
        end_m = max(start_m, min(total_months, int(row.get("end", start_m))))
        status = str(row.get("status", "planned")).lower()
        bar_col, pill_bg, default_tag = status_styles.get(status, status_styles["planned"])
        tag_txt = str(row.get("status_label") or default_tag)
        left_pct = (start_m - 1) / float(total_months) * 100.0
        width_pct = (end_m - start_m + 1) / float(total_months) * 100.0
        ry = 78 + idx * row_h
        border_bottom = "1px solid #F0F0F5" if idx < len(rows) - 1 else "none"
        rows_html.append(
            f'<div style="position:absolute;left:28px;right:28px;top:{ry}px;height:{row_h}px;border-bottom:{border_bottom};">'
            # Left phase title + task
            f'<div style="position:absolute;left:0;top:14px;width:{label_w}px;">'
            f'<div style="font-family:var(--font-mono);font-size:13px;font-weight:700;color:{bar_col};">{html_lib.escape(str(row.get("phase", "")))} · {html_lib.escape(tag_txt)}</div>'
            f'<div style="font-size:20px;font-weight:600;color:#1D1D1F;margin-top:4px;">{html_lib.escape(str(row.get("title", "")))}</div>'
            f'<div style="font-size:14.5px;color:#6E6E73;margin-top:4px;">{html_lib.escape(str(row.get("desc", "")))}</div>'
            f"</div>"
            # Middle Gantt track
            f'<div style="position:absolute;left:{label_w + 18}px;top:30px;width:{track_w}px;height:38px;background:#F5F5F7;border-radius:10px;">'
            f'<div style="position:absolute;left:{left_pct:.2f}%;top:4px;width:{width_pct:.2f}%;height:30px;background:{bar_col};border-radius:8px;'
            f'display:flex;align-items:center;justify-content:center;font-family:var(--font-mono);font-size:13px;font-weight:700;color:#FFFFFF;">'
            f'M{start_m}–M{end_m}'
            f"</div></div>"
            # Right milestone deliverable
            f'<div style="position:absolute;right:0;top:18px;width:{deliver_w}px;background:{pill_bg};border-radius:12px;padding:12px 16px;">'
            f'<div style="font-family:var(--font-mono);font-size:12.5px;font-weight:700;color:{bar_col};">阶段交付 / 里程碑</div>'
            f'<div style="font-size:15.5px;font-weight:600;color:#1D1D1F;margin-top:4px;">{html_lib.escape(str(row.get("deliverable", "")))}</div>'
            f"</div>"
            f"</div>"
        )

    return (
        f'<div class="ak-bento-light" style="position:absolute;left:{card_left}px;top:{top}px;width:{card_w}px;height:{height}px;padding:0;">'
        f'<div style="position:absolute;left:28px;top:24px;width:{label_w}px;font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:#1D1D1F;">阶段与研究任务</div>'
        f'<div style="position:absolute;left:{28 + label_w + 18}px;top:24px;width:{track_w}px;display:flex;">{header_months}</div>'
        f'<div style="position:absolute;right:28px;top:24px;width:{deliver_w}px;font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:#1D1D1F;">考核节点与交付物</div>'
        f'<div style="position:absolute;left:28px;right:28px;top:62px;height:1px;background:#E5E5EA;"></div>'
        + "\n".join(rows_html)
        + "</div>"
    )


# ---------------------------------------------------------------------------
# v2.4.0 De-Boxified Editorial Primitives (Apple Keynote x Swiss Gallery)
# ---------------------------------------------------------------------------


def render_editorial_kpi_ribbon(
    *,
    items: Sequence[dict[str, Any]],
    left: int = 84,
    top: int = 804,
    width: int = 1752,
    height: int = 166,
    dark: bool = False,
) -> str:
    """Render a borderless Swiss/Apple hairline-divided KPI ribbon (zero heavy card boxes)."""
    n = max(1, len(items))
    col_w = width // n
    rule_col = "rgba(255,255,255,0.16)" if dark else "#CBD5E1"
    label_col = "#A1A1A6" if dark else "#475569"
    sub_col = "#8E8E93" if dark else "#64748B"
    default_val = "#FFFFFF" if dark else "#0F172A"

    parts = [
        f'<div style="position:absolute;left:{left}px;top:{top}px;width:{width}px;height:1px;background:{rule_col};"></div>'
    ]
    for idx, it in enumerate(items):
        x = left + idx * col_w
        accent = html_lib.escape(str(it.get("accent") or ("#2997FF" if dark else "#0052A5")))
        val_col = html_lib.escape(str(it.get("value_color") or accent or default_val))
        pad_l = 0 if idx == 0 else 28
        w_inner = col_w - pad_l - 18
        if idx > 0:
            parts.append(
                f'<div style="position:absolute;left:{x}px;top:{top + 22}px;width:1px;height:{height - 34}px;background:{rule_col};"></div>'
            )
        parts.append(
            f'<div style="position:absolute;left:{x + pad_l}px;top:{top + 20}px;width:{w_inner}px;height:{height - 20}px;">'
            f'<div style="width:28px;height:3px;background:{accent};border-radius:2px;margin-bottom:10px;"></div>'
            f'<div style="font-size:14px;color:{label_col};font-weight:500;">{html_lib.escape(str(it.get("label", "")))}</div>'
            f'<div style="font-family:var(--font-mono);font-size:44px;font-weight:700;color:{val_col};margin-top:6px;line-height:1.06;letter-spacing:-0.02em;">{html_lib.escape(str(it.get("value", "")))}</div>'
            f'<div style="font-size:14px;color:{sub_col};margin-top:6px;line-height:1.4;">{html_lib.escape(str(it.get("sub", "")))}</div>'
            f"</div>"
        )
    return "\n".join(parts)


def render_hairline_stack(
    *,
    items: Sequence[dict[str, Any]],
    left: int = 84,
    top: int = 228,
    width: int = 756,
    height: int = 618,
    dark: bool = True,
) -> str:
    """Render a borderless vertical editorial metric stack separated by 1px Swiss hairlines."""
    n = max(1, len(items))
    row_h = height // n
    rule_col = "rgba(255,255,255,0.14)" if dark else "#CBD5E1"
    title_col = "#F5F5F7" if dark else "#0F172A"
    desc_col = "#A1A1A6" if dark else "#475569"

    parts: list[str] = []
    for idx, it in enumerate(items):
        ry = top + idx * row_h
        accent = html_lib.escape(str(it.get("accent") or ("#2997FF" if dark else "#0052A5")))
        eyebrow = str(it.get("eyebrow") or "")
        unit = str(it.get("unit") or "")
        if idx > 0:
            parts.append(
                f'<div style="position:absolute;left:{left}px;top:{ry}px;width:{width}px;height:1px;background:{rule_col};"></div>'
            )
        eyebrow_html = (
            f'<div style="font-family:var(--font-mono);font-size:12.5px;font-weight:700;color:{accent};letter-spacing:0.09em;margin-bottom:6px;">{html_lib.escape(eyebrow)}</div>'
            if eyebrow
            else ""
        )
        unit_html = (
            f' <span style="font-size:18px;font-weight:500;color:{desc_col};">{html_lib.escape(unit)}</span>'
            if unit
            else ""
        )
        parts.append(
            f'<div style="position:absolute;left:{left}px;top:{ry + (18 if idx > 0 else 4)}px;width:{width}px;height:{row_h - 14}px;">'
            f'<div style="position:absolute;left:0;top:6px;width:4px;height:44px;background:{accent};border-radius:2px;"></div>'
            f'<div style="position:absolute;left:22px;top:0;width:{width - 22}px;">'
            f"{eyebrow_html}"
            f'<div style="font-family:var(--font-mono);font-size:48px;font-weight:700;color:{accent};line-height:1.04;letter-spacing:-0.02em;">{html_lib.escape(str(it.get("value", "")))}{unit_html}</div>'
            f'<div style="font-size:20px;font-weight:600;color:{title_col};margin-top:8px;">{html_lib.escape(str(it.get("title", "")))}</div>'
            f'<div style="font-size:15.5px;color:{desc_col};margin-top:5px;line-height:1.48;">{html_lib.escape(str(it.get("desc", "")))}</div>'
            f"</div></div>"
        )
    return "\n".join(parts)


def render_macos_window_frame(
    *,
    left: int,
    top: int,
    width: int,
    height: int,
    title: str,
    img_src: str,
    img_alt: str = "",
    accent: str = "#2997FF",
) -> str:
    """Render a WWDC-style dark-titanium macOS hardware window bezel around a real app screenshot."""
    bar_h = 44
    inner_w = width - 24
    inner_h = height - bar_h - 18
    return (
        f'<div style="position:absolute;left:{left}px;top:{top}px;width:{width}px;height:{height}px;'
        f'background:rgba(13,17,25,0.92);border:1px solid rgba(180,206,240,0.24);border-radius:18px;box-sizing:border-box;">'
        f'<div style="position:absolute;left:0;top:0;width:{width}px;height:{bar_h}px;'
        f'border-bottom:1px solid rgba(255,255,255,0.10);display:flex;align-items:center;padding:0 18px;box-sizing:border-box;gap:8px;">'
        f'<span style="width:10px;height:10px;border-radius:5px;background:#FF5F56;display:inline-block;"></span>'
        f'<span style="width:10px;height:10px;border-radius:5px;background:#FFBD2E;display:inline-block;"></span>'
        f'<span style="width:10px;height:10px;border-radius:5px;background:#27C93F;display:inline-block;"></span>'
        f'<span style="margin-left:10px;font-family:var(--font-mono);font-size:13px;font-weight:600;color:{html_lib.escape(accent)};letter-spacing:0.04em;">{html_lib.escape(title)}</span>'
        f"</div>"
        f'<div style="position:absolute;left:12px;top:{bar_h + 8}px;width:{inner_w}px;height:{inner_h}px;display:flex;align-items:center;justify-content:center;">'
        f'<img src="{html_lib.escape(img_src)}" alt="{html_lib.escape(img_alt or title)}" '
        f'style="width:{inner_w}px;height:{inner_h}px;object-fit:contain;display:block;border-radius:8px;" />'
        f"</div></div>"
    )


def render_open_roadmap(
    *,
    stages: Sequence[dict[str, Any]],
    left: int = 84,
    top: int = 418,
    width: int = 1752,
    height: int = 432,
    dark: bool = False,
) -> str:
    """Render an open Swiss architectural 4-stage pipeline with connected top rail (zero heavy cards)."""
    n = max(1, min(4, len(stages)))
    col_w = width // n
    rail_y = top + 20
    rail_col = "rgba(255,255,255,0.18)" if dark else "#CBD5E1"
    title_col = "#FFFFFF" if dark else "#0F172A"
    body_col = "#D1D1D6" if dark else "#475569"

    parts = [
        f'<div style="position:absolute;left:{left + 20}px;top:{rail_y}px;width:{width - col_w + 18}px;height:2px;background:{rail_col};"></div>'
    ]
    for idx, st in enumerate(stages[:n]):
        x = left + idx * col_w
        accent = html_lib.escape(str(st.get("accent") or ("#2997FF" if dark else "#0052A5")))
        badge_bg = html_lib.escape(str(st.get("badge_bg") or ("rgba(41,151,255,0.14)" if dark else "#EEF5FF")))
        badge_fg = html_lib.escape(str(st.get("badge_fg") or accent))
        items_html = "<br>".join(f"• {html_lib.escape(str(it))}" for it in (st.get("items") or []))
        if idx > 0:
            parts.append(
                f'<div style="position:absolute;left:{x}px;top:{top + 66}px;width:1px;height:{height - 80}px;background:{rail_col};"></div>'
            )
        pad_l = 0 if idx == 0 else 28
        cw = col_w - pad_l - 22
        parts.append(
            # Circular step milestone node sitting cleanly on the top horizontal rail (zero text intersecting rail!)
            f'<div style="position:absolute;left:{x + pad_l}px;top:{top}px;width:40px;height:40px;border-radius:20px;'
            f'background:{accent};display:flex;align-items:center;justify-content:center;'
            f'font-family:var(--font-mono);font-size:15px;font-weight:700;color:#FFFFFF;">0{idx + 1}</div>'
            # Open typographic body strictly below the horizontal rail
            f'<div style="position:absolute;left:{x + pad_l}px;top:{top + 52}px;width:{cw}px;height:{height - 54}px;">'
            f'<div style="font-family:var(--font-mono);font-size:13px;font-weight:700;color:{accent};letter-spacing:0.08em;">'
            f'{html_lib.escape(str(st.get("step", f"STEP 0{idx+1}")))}</div>'
            f'<div style="font-size:25px;font-weight:600;color:{title_col};margin-top:4px;line-height:1.25;">{html_lib.escape(str(st.get("title", "")))}</div>'
            f'<div style="margin:12px 0 14px 0;padding:10px 14px;background:{badge_bg};border-left:3px solid {accent};border-radius:6px;">'
            f'<div style="font-family:var(--font-mono);font-size:17.5px;font-weight:700;color:{badge_fg};">{html_lib.escape(str(st.get("method", "")))}</div>'
            f'<div style="font-size:13.5px;color:{body_col};margin-top:3px;">{html_lib.escape(str(st.get("method_sub", "")))}</div>'
            f"</div>"
            f'<div style="font-size:16px;color:{body_col};line-height:1.86;">{items_html}</div>'
            f'<div style="position:absolute;left:0;right:0;bottom:4px;padding-top:10px;border-top:1px solid {rail_col};font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:{accent};">'
            f'交付：{html_lib.escape(str(st.get("output", "")))}'
            f"</div></div>"
        )
    return "\n".join(parts)


def render_open_gantt(
    *,
    rows: Sequence[dict[str, Any]],
    left: int = 84,
    top: int = 224,
    width: int = 1752,
    height: int = 612,
    total_months: int = 12,
) -> str:
    """Render an open Swiss horizontal Gantt milestone schedule directly on the canvas (zero outer card)."""
    label_w = 446
    deliver_w = 356
    track_w = width - label_w - deliver_w - 52
    row_h = max(92, (height - 68) // max(1, len(rows)))

    header_months = "".join(
        f'<div style="flex:1;text-align:center;font-family:var(--font-mono);font-size:13.5px;font-weight:600;color:#64748B;">M{m}</div>'
        for m in range(1, total_months + 1)
    )
    status_styles = {
        "done": ("#15803D", "#ECFDF5", "已完成"),
        "active": ("#0052A5", "#EEF5FF", "重点推进"),
        "planned": ("#334155", "#F1F5F9", "计划执行"),
    }

    parts = [
        f'<div style="position:absolute;left:{left}px;top:{top}px;width:{width}px;height:2px;background:#0F172A;"></div>',
        f'<div style="position:absolute;left:{left}px;top:{top + 16}px;width:{label_w}px;font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:#0F172A;letter-spacing:0.06em;">阶段与核心研究任务</div>',
        f'<div style="position:absolute;left:{left + label_w + 22}px;top:{top + 16}px;width:{track_w}px;display:flex;">{header_months}</div>',
        f'<div style="position:absolute;left:{left + width - deliver_w}px;top:{top + 16}px;width:{deliver_w}px;font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:#0F172A;letter-spacing:0.06em;">考核里程碑与交付</div>',
        f'<div style="position:absolute;left:{left}px;top:{top + 50}px;width:{width}px;height:1px;background:#CBD5E1;"></div>',
    ]
    for idx, row in enumerate(rows):
        start_m = max(1, int(row.get("start", 1)))
        end_m = max(start_m, min(total_months, int(row.get("end", start_m))))
        status = str(row.get("status", "planned")).lower()
        bar_col, pill_bg, default_tag = status_styles.get(status, status_styles["planned"])
        tag_txt = str(row.get("status_label") or default_tag)
        left_pct = (start_m - 1) / float(total_months) * 100.0
        width_pct = (end_m - start_m + 1) / float(total_months) * 100.0
        ry = top + 58 + idx * row_h
        if idx > 0:
            parts.append(
                f'<div style="position:absolute;left:{left}px;top:{ry - 4}px;width:{width}px;height:1px;background:#E2E8F0;"></div>'
            )
        parts.append(
            f'<div style="position:absolute;left:{left}px;top:{ry + 14}px;width:{label_w}px;">'
            f'<div style="font-family:var(--font-mono);font-size:13px;font-weight:700;color:{bar_col};letter-spacing:0.06em;">{html_lib.escape(str(row.get("phase", "")))} · {html_lib.escape(tag_txt)}</div>'
            f'<div style="font-size:21px;font-weight:600;color:#0F172A;margin-top:5px;">{html_lib.escape(str(row.get("title", "")))}</div>'
            f'<div style="font-size:14.5px;color:#64748B;margin-top:4px;">{html_lib.escape(str(row.get("desc", "")))}</div>'
            f"</div>"
            f'<div style="position:absolute;left:{left + label_w + 22}px;top:{ry + 36}px;width:{track_w}px;height:36px;background:rgba(15,23,42,0.06);border-radius:8px;">'
            f'<div style="position:absolute;left:{left_pct:.2f}%;top:4px;width:{width_pct:.2f}%;height:28px;background:{bar_col};border-radius:6px;'
            f'display:flex;align-items:center;justify-content:center;font-family:var(--font-mono);font-size:13px;font-weight:700;color:#FFFFFF;">'
            f'M{start_m}–M{end_m}'
            f"</div></div>"
            f'<div style="position:absolute;left:{left + width - deliver_w}px;top:{ry + 20}px;width:{deliver_w}px;background:{pill_bg};border-left:3px solid {bar_col};border-radius:6px;padding:12px 16px;box-sizing:border-box;">'
            f'<div style="font-family:var(--font-mono);font-size:12px;font-weight:700;color:{bar_col};">阶段交付</div>'
            f'<div style="font-size:15.5px;font-weight:600;color:#0F172A;margin-top:4px;">{html_lib.escape(str(row.get("deliverable", "")))}</div>'
            f"</div>"
        )
    parts.append(
        f'<div style="position:absolute;left:{left}px;top:{top + 58 + len(rows) * row_h}px;width:{width}px;height:1.5px;background:#CBD5E1;"></div>'
    )
    return "\n".join(parts)
