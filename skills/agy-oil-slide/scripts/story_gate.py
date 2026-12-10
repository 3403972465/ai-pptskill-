#!/usr/bin/env python3
"""Storyline, Ghost-Deck & PPTEval Mechanical Gate Auditor.

Synthesizes the best QA gates from McKinsey consulting decks (Mck-ppt-design-skill),
academic defense standards (academic-pptx-skill), and PPTAgent's 3-axis PPTEval
(Content / Design / Coherence):

  1. Ghost Deck & Action Title Check — flags lazy topic-only labels ("背景", "数据分析",
     "Overview", "Summary") and rewards clear takeaways with verbs/claims/numbers.
  2. Word-Density Budget Check — prevents wall-of-text slides (excludes tables & HUD numbers).
  3. Visual Rhythm & Variety Check — flags consecutive duplicate layouts/backgrounds & monotony.
  4. Evidence & Data Grounding Check — checks factual density (metrics, %, years, units).
  5. Mechanical Gate Output — strict JSON with `passed: true/false`, 0..100 PPTEval scores,
     per-slide breakdown, and prioritized actionable fixes.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any

SLIDE_FILE_RE = re.compile(r"^s(\d+)\.html$", re.IGNORECASE)
SLIDE_META_RE = re.compile(r"<!--\s*slide:\s*(\{.*?\})\s*-->", re.DOTALL)
STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>.*?</style>", re.DOTALL | re.IGNORECASE)
SCRIPT_BLOCK_RE = re.compile(r"<script\b[^>]*>.*?</script>", re.DOTALL | re.IGNORECASE)
TABLE_BLOCK_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.DOTALL | re.IGNORECASE)
HEADING_RE = re.compile(r"<h[12]\b[^>]*>(.*?)</h[12]>", re.DOTALL | re.IGNORECASE)
TAG_RE = re.compile(r"<[^>]+>")
HUD_NUM_RE = re.compile(r"^\s*\d{1,2}\s*/\s*\d{1,2}\s*$")
METRIC_RE = re.compile(
    r"(?:\d+(?:\.\d+)?\s*(?:%|倍|万|亿|小时|分钟|秒|米|公里|千米|年|个月|天|°C|℃|℃|K|px|ms|fps|GB|MB|KB|TB|USD|RMB|\$|¥|€))"
    r"|(?:\b20\d{2}\b|\b19\d{2}\b|\b\d{1,3}(?:,\d{3})+\b)",
    re.IGNORECASE,
)

# Generic lazy topic labels (non-action titles) flagged by Ghost Deck Test
LAZY_TOPIC_TITLES = {
    "背景", "项目背景", "研究背景", "行业背景", "概述", "简介", "目录", "大纲",
    "问题", "现状", "现状分析", "痛点", "挑战", "解决方案", "方案", "产品介绍",
    "核心功能", "技术架构", "架构", "数据分析", "市场分析", "竞品分析", "案例",
    "路线图", "规划", "总结", "结论", "展望", "谢谢", "感谢聆听", "致谢",
    "overview", "introduction", "background", "agenda", "outline", "summary",
    "conclusion", "challenges", "solution", "architecture", "roadmap", "results",
    "discussion", "thank you", "thanks", "q&a", "questions",
}


def _strip_html(raw: str) -> str:
    txt = STYLE_BLOCK_RE.sub(" ", raw)
    txt = SCRIPT_BLOCK_RE.sub(" ", txt)
    txt = TAG_RE.sub(" ", txt)
    txt = html_lib.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def _text_units(text: str) -> int:
    """Count effective reading units: each CJK char = 1 unit, each Latin word = 1 unit."""
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    latin_words = len(re.findall(r"[A-Za-z0-9]+(?:[.'-][A-Za-z0-9]+)*", text))
    return cjk + latin_words


def _is_lazy_title(title: str, slide_idx: int, total_slides: int) -> bool:
    clean = re.sub(r"[\s·•:：\-—|｜。\.!?！？]+", " ", title).strip().lower()
    if not clean:
        return True
    if clean in LAZY_TOPIC_TITLES:
        return True
    # Cover (first) and Closing/CTA (last) slides may be punchy short poetic statements
    if slide_idx in (1, total_slides) and len(clean) >= 2:
        return False
    return False


def _infer_layout_signature(html_text: str, meta: dict[str, Any]) -> str:
    parts: list[str] = []
    if "<table" in html_text.lower():
        parts.append("table")
    if "data-pptx-chart" in html_text:
        parts.append("chart")
    if meta.get("bg_image"):
        parts.append("bg_media")
    if "split" in html_text.lower() or "grid-template-columns" in html_text.lower():
        parts.append("split")
    if "selection" in html_text.lower() or "sel-box" in html_text.lower():
        parts.append("editorial-frame")
    if meta.get("polarity"):
        parts.append(str(meta["polarity"]))
    return "+".join(parts) or "text-canvas"


def audit_deck_story(
    deck_dir: Path,
    *,
    max_units_per_slide: int = 110,
    strict: bool = False,
) -> dict[str, Any]:
    """Run Ghost Deck + Action Title + Word-Density + Rhythm + PPTEval audit on a deck."""
    slides_dir = deck_dir / "web" / "slides"
    if not slides_dir.is_dir():
        return {"ok": False, "passed": False, "error": f"Slides directory not found: {slides_dir}"}

    pairs = []
    for p in slides_dir.iterdir():
        m = SLIDE_FILE_RE.match(p.name)
        if m:
            pairs.append((int(m.group(1)), p))
    pairs.sort(key=lambda kv: kv[0])
    if not pairs:
        return {"ok": False, "passed": False, "error": "No sNN.html slide fragments found"}

    total = len(pairs)
    slide_reports: list[dict[str, Any]] = []
    ghost_deck: list[str] = []
    issues: list[str] = []
    warnings: list[str] = []

    lazy_title_count = 0
    dense_slide_count = 0
    total_metrics = 0
    layout_sigs: list[str] = []
    transitions: list[str] = []
    polarities: list[str] = []

    for idx, (num, path) in enumerate(pairs, 1):
        raw = path.read_text(encoding="utf-8", errors="replace")
        meta: dict[str, Any] = {}
        m_meta = SLIDE_META_RE.search(raw)
        if m_meta:
            try:
                meta = json.loads(m_meta.group(1))
            except Exception:
                meta = {}

        headings = [_strip_html(h) for h in HEADING_RE.findall(raw)]
        headings = [h for h in headings if h and not HUD_NUM_RE.match(h)]
        title = headings[0] if headings else ""
        if not title:
            # Fallback to first short text chunk
            all_txt = _strip_html(raw)
            title = all_txt[:32]

        # Compute prose density excluding tables (Swiss ledger tables are allowed higher cell counts)
        prose_only = _strip_html(TABLE_BLOCK_RE.sub(" ", raw))
        # Remove slide counter like "01 / 07"
        prose_clean = re.sub(r"\b\d{1,2}\s*/\s*\d{1,2}\b", "", prose_only).strip()
        units = _text_units(prose_clean)
        metrics = METRIC_RE.findall(_strip_html(raw))
        total_metrics += len(metrics)

        is_lazy = _is_lazy_title(title, idx, total)
        if is_lazy:
            lazy_title_count += 1
            msg = f"Slide {num}: 标题 '{title}' 偏泛/标签化（未通过 Ghost Deck 结论标题检查），建议改为带观点或数据的行动标题。"
            (issues if strict else warnings).append(msg)

        over_dense = units > max_units_per_slide
        if over_dense:
            dense_slide_count += 1
            issues.append(
                f"Slide {num}: 文本密度过高（{units} 字词 > 上限 {max_units_per_slide}），建议精简成短句或拆页。"
            )

        sig = _infer_layout_signature(raw, meta)
        layout_sigs.append(sig)
        transitions.append(str(meta.get("transition") or "default"))
        polarities.append(str(meta.get("polarity") or "light"))
        ghost_deck.append(f"{num:02d}. {title}")

        slide_reports.append(
            {
                "slide": num,
                "file": path.name,
                "title": title,
                "action_title_ok": not is_lazy,
                "reading_units": units,
                "density_ok": not over_dense,
                "metrics_found": metrics[:8],
                "layout_signature": sig,
                "has_chart": "data-pptx-chart" in raw,
                "has_table": "<table" in raw.lower(),
            }
        )

    # Check visual variety & consecutive monotony
    consec_repeats = sum(1 for a, b in zip(layout_sigs, layout_sigs[1:]) if a == b)
    if total >= 4 and consec_repeats >= max(3, total - 1):
        warnings.append(
            f"版式节奏偏单一：连续 {consec_repeats} 次相邻页结构签名相同（建议穿插图表/表格/分屏/极性反转）。"
        )

    # Compute 3-axis PPTEval scores (0..100)
    action_ratio = (total - lazy_title_count) / float(total)
    density_ratio = (total - dense_slide_count) / float(total)
    evidence_bonus = min(15.0, total_metrics * 2.5)
    content_score = round(min(100.0, 55.0 * action_ratio + 30.0 * density_ratio + evidence_bonus), 1)

    unique_layouts = len(set(layout_sigs))
    variety_ratio = min(1.0, unique_layouts / max(1.0, min(total, 4.0)))
    polarity_bonus = 10.0 if len(set(polarities)) > 1 else 4.0
    design_score = round(min(100.0, 48.0 * density_ratio + 42.0 * variety_ratio + polarity_bonus), 1)

    coherence_penalty = lazy_title_count * 8.0 + (6.0 if total >= 4 and consec_repeats >= total - 1 else 0.0)
    coherence_score = round(max(40.0, min(100.0, 96.0 - coherence_penalty)), 1)

    overall = round((content_score + design_score + coherence_score) / 3.0, 1)
    passed = (len(issues) == 0) and (overall >= 72.0)

    return {
        "ok": True,
        "passed": passed,
        "deck_dir": str(deck_dir),
        "slide_count": total,
        "ppteval": {
            "overall": overall,
            "content": content_score,
            "design": design_score,
            "coherence": coherence_score,
        },
        "ghost_deck": ghost_deck,
        "metrics_total": total_metrics,
        "issues": issues,
        "warnings": warnings,
        "slides": slide_reports,
    }


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="Storyline, Ghost-Deck & PPTEval mechanical quality gate.")
    parser.add_argument("deck", help="Path to deck directory (containing web/slides/sNN.html)")
    parser.add_argument("--max-units", type=int, default=110, help="Max prose reading units per slide (default 110)")
    parser.add_argument("--strict", action="store_true", help="Treat lazy topic titles as blocking issues")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    rep = audit_deck_story(Path(args.deck), max_units_per_slide=args.max_units, strict=args.strict)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        if not rep.get("ok"):
            print(f"ERROR: {rep.get('error')}", file=sys.stderr)
            return 1
        ev = rep["ppteval"]
        print(
            f"PPTEval Overall: {ev['overall']}/100 "
            f"(Content {ev['content']} | Design {ev['design']} | Coherence {ev['coherence']}) "
            f"— {'PASSED' if rep['passed'] else 'NEEDS REVISION'}"
        )
        print("Ghost Deck:")
        for line in rep["ghost_deck"]:
            print(f"  {line}")
        for item in rep["issues"]:
            print(f"  [ISSUE] {item}")
        for item in rep["warnings"]:
            print(f"  [WARN]  {item}")
    return 0 if rep.get("passed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
