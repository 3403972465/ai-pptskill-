#!/usr/bin/env python3
"""Reusable Native HTML + Native PPTX Component Library for Dachuang / Internet+ Gold-Standard Decks.

Every component outputs flat, PPTX-friendly HTML/CSS (zero clip-path, zero complex pseudo-elements,
zero rounded-full rainbow pill clutter) that compiles cleanly via html_to_pptx.py into 100% native
editable PowerPoint/WPS shapes, tables, textboxes, and OOXML <c:chart> graphs.
"""
from __future__ import annotations

import html as html_lib
import json
from typing import Any

DACHUANG_SECTIONS = (
    "01 痛点机遇",
    "02 架构创新",
    "03 竞品实证",
    "04 商业财务",
    "05 团队成长",
    "06 规划价值",
)

DACHUANG_GLOBAL_CSS = r"""
* { box-sizing: border-box; }
.dc-topbar {
  position: absolute; left: 88px; right: 88px; top: 44px; height: 42px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid #DCE4F0;
}
.dc-brand {
  font-family: var(--font-mono); font-size: 15px; font-weight: 600;
  color: #165DFF; letter-spacing: 0.06em; text-transform: uppercase;
}
.dc-nav { display: flex; align-items: center; gap: 22px; }
.dc-nav-item {
  font-family: var(--font-sans); font-size: 15px; font-weight: 400;
  color: #8494AB; padding-bottom: 9px; border-bottom: 2px solid transparent;
}
.dc-nav-item.is-cur {
  color: #0F1F38; font-weight: 600; border-bottom: 2px solid #165DFF;
}
.dc-head {
  position: absolute; left: 88px; right: 88px; top: 104px;
}
.dc-action-title {
  margin: 0; font-family: var(--font-display); font-size: 46px; font-weight: 600;
  color: #0F1F38; line-height: 1.2; letter-spacing: -0.01em;
}
.dc-sub {
  margin: 10px 0 0 0; font-family: var(--font-sans); font-size: 21px; font-weight: 400;
  color: #4F607A; line-height: 1.45;
}
.dc-footer {
  position: absolute; left: 88px; right: 88px; bottom: 32px; height: 28px;
  display: flex; align-items: center; justify-content: space-between;
  border-top: 1px solid #DCE4F0; padding-top: 8px;
}
.dc-source {
  font-family: var(--font-sans); font-size: 14px; color: #64748B;
}
.dc-page {
  font-family: var(--font-mono); font-size: 15px; font-weight: 500;
  color: #4F607A; width: 110px; text-align: right;
}
.dc-card {
  background: #FFFFFF; border: 1px solid #DCE4F0; border-radius: 6px; padding: 24px 26px;
}
.dc-card-accent {
  background: #FFFFFF; border: 1px solid #DCE4F0; border-top: 3px solid #165DFF;
  border-radius: 6px; padding: 22px 26px;
}
.dc-card-signal {
  background: #FFFFFF; border: 1px solid #DCE4F0; border-top: 3px solid #D9381E;
  border-radius: 6px; padding: 22px 26px;
}
.dc-kpi-num {
  font-family: var(--font-mono); font-size: 54px; font-weight: 700;
  color: #0F1F38; line-height: 1.08;
}
.dc-kpi-num.signal { color: #D9381E; }
.dc-kpi-num.accent { color: #165DFF; }
.dc-kpi-lbl {
  margin-top: 8px; font-size: 19px; font-weight: 600; color: #0F1F38;
}
.dc-kpi-desc {
  margin-top: 6px; font-size: 16px; color: #4F607A; line-height: 1.45;
}
.dc-table {
  width: 100%; border-collapse: collapse; background: #FFFFFF;
  border-top: 2px solid #0F1F38; border-bottom: 2px solid #0F1F38;
}
.dc-table th {
  font-size: 18px; font-weight: 600; color: #0F1F38; text-align: left;
  padding: 16px 18px; border-bottom: 1px solid #CBD5E1; background: #F1F5FA;
}
.dc-table td {
  font-size: 17px; color: #334155; padding: 15px 18px;
  border-bottom: 1px solid #E2E8F0; vertical-align: middle; line-height: 1.4;
}
.dc-table th.hl, .dc-table td.hl {
  background: #EEF4FF; color: #0B2A6F; font-weight: 600;
}
.dc-proof-bar {
  background: #0F1F38; color: #F4F7FC; border-radius: 6px; padding: 16px 24px;
  display: flex; align-items: center; justify-content: space-between; gap: 20px;
}
.dc-proof-tag {
  font-family: var(--font-mono); font-size: 14px; font-weight: 600;
  color: #60A5FA; letter-spacing: 0.06em; white-space: nowrap;
}
.dc-proof-txt { font-size: 16px; color: #E2E8F0; line-height: 1.4; }
"""


def render_header(
    *,
    project_code: str,
    section_idx: int,
    action_title: str,
    subtitle: str = "",
    sections: tuple[str, ...] = DACHUANG_SECTIONS,
) -> str:
    """Render top 6-chapter competition progress bar + conclusion-first action title."""
    nav_html = "".join(
        f'<div class="dc-nav-item{" is-cur" if idx == section_idx else ""}">{html_lib.escape(lbl)}</div>'
        for idx, lbl in enumerate(sections, 1)
    )
    sub_html = f'<p class="dc-sub">{subtitle}</p>' if subtitle else ""
    return (
        f'<div class="dc-topbar"><div class="dc-brand">{html_lib.escape(project_code)}</div>'
        f'<div class="dc-nav">{nav_html}</div></div>\n'
        f'<div class="dc-head"><h1 class="dc-action-title">{action_title}</h1>{sub_html}</div>'
    )


def render_footer(*, source: str, page: int, total: int) -> str:
    """Render bottom evidence source footnote + crisp right-aligned slide counter."""
    return (
        f'<div class="dc-footer">'
        f'<div class="dc-source">{html_lib.escape(source)}</div>'
        f'<div class="dc-page">{page:02d} / {total:02d}</div>'
        f"</div>"
    )


def render_chart_box(
    *,
    left: int,
    top: int,
    width: int,
    height: int,
    spec: dict[str, Any],
    card: bool = True,
) -> str:
    """Emit a native dual-end chart container (SVG in HTML + editable <c:chart> in WPS/PowerPoint)."""
    spec_json = html_lib.escape(json.dumps(spec, ensure_ascii=False), quote=True)
    if card:
        inner_w = max(120, width - 36)
        inner_h = max(100, height - 32)
        return (
            f'<div class="dc-card" style="position:absolute;left:{left}px;top:{top}px;width:{width}px;height:{height}px;padding:16px 18px;">'
            f'<div class="oil-chart" style="width:{inner_w}px;height:{inner_h}px;" data-pptx-chart="{spec_json}"></div>'
            f"</div>"
        )
    return (
        f'<div class="oil-chart" style="position:absolute;left:{left}px;top:{top}px;width:{width}px;height:{height}px;" '
        f'data-pptx-chart="{spec_json}"></div>'
    )
