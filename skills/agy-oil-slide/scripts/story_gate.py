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
CHROME_BLOCK_RE = re.compile(
    r'<(?:div|span)\b[^>]*class="[^"]*\b(?:dc-nav-item|dc-brand|dc-source|dc-page|hud-num|ak-top|ak-footer)\b[^"]*"[^>]*>.*?</(?:div|span)>',
    re.DOTALL | re.IGNORECASE,
)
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


# 6 core judge-scored pillars for Dachuang / China International College Students' Innovation Competition
DACHUANG_PILLARS: dict[str, tuple[str, tuple[str, ...]]] = {
    "pain_bg": ("行业痛点与背景", ("痛点", "背景", "困境", "缺口", "瓶颈", "传统", "损失", "率低", "挑战")),
    "core_tech": ("核心技术与创新壁垒", ("架构", "算法", "自研", "专利", "软著", "模型", "技术", "创新", "核心", "精度")),
    "competitor": ("竞品多维对标", ("竞品", "对比", "对标", "优势", "优于", "传统方案", "同类", "替代")),
    "validation": ("落地实证与佐证材料", ("试点", "实测", "验证", "合同", "应用", "落地", "示范", "检测", "效果")),
    "business_fin": ("商业模式与财务预测", ("商业", "盈利", "营收", "利润", "市场", "定价", "客群", "毛利", "成本", "TAM", "SaaS")),
    "team_growth": ("学生主体成长与团队价值", ("团队", "成员", "调研", "导师", "成长", "规划", "里程碑", "社会价值", "双碳", "减碳")),
}

# Absolute / promotional claims flagged by E2 Academic Rigor Guard
ABSOLUTE_CLAIMS_RE = re.compile(
    r"(?:0\.00%|首次(?:全闭环|实现|提出|突破)|一举拉升|彻底斩断|彻底终结|骤降|完全消除|零缺陷|绝对安全|100%完美)",
    re.IGNORECASE,
)

# Proposal-framed timeline contradiction check (E1): claiming M1-M6 already done in a proposal!
PROPOSAL_TIMELINE_BUG_RE = re.compile(
    r"(?:M1[–\-~]M[456]\s*[（(]?已完成|终稿就绪|已完备.*SCI|SCI\s*定稿就绪)",
    re.IGNORECASE,
)

# Positive metric terms that should never be styled with problem-red (#E8453C / #DC2626) (E5)
POSITIVE_METRIC_RE = re.compile(r"(?:降幅|压缩|致密|达标|安全|通过|提升|精校|闭合)")
NEGATIVE_CONTEXT_RE = re.compile(r"(?:反常|跑锌|反跌|返熔|过热|失灵|风险|偏差|痛点|局限)")
PROBLEM_RED_HEX = {"#e8453c", "#dc2626", "#ef4444", "#b91c1c", "#ff3b30"}


def audit_cinema_spec(spec: dict[str, Any], *, profile: str = "srtp") -> dict[str, Any]:
    """Audit a cinema_3d_deck JSON spec for E1 (proposal framing), E2 (absolute claims),
    E3 (source tagging), and E5 (semantic color consistency)."""
    scenes = spec.get("scenes") or []
    text_chunks: list[str] = []
    warnings: list[str] = []
    issues: list[str] = []
    absolute_hits: list[str] = []
    color_conflicts: list[str] = []
    untagged_sim_bars = 0

    def _collect(obj: Any) -> None:
        if isinstance(obj, str):
            text_chunks.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                _collect(x)
        elif isinstance(obj, dict):
            # Check E5 semantic color misuse on KPI dicts
            if "label" in obj and "value" in obj and "color" in obj:
                col = str(obj.get("color") or "").strip().lower()
                blob = f"{obj.get('label', '')} {obj.get('value', '')} {obj.get('sub', '')}"
                if col in PROBLEM_RED_HEX and POSITIVE_METRIC_RE.search(blob) and not NEGATIVE_CONTEXT_RE.search(blob):
                    color_conflicts.append(f"正向指标误用警示红 ({col}): {obj.get('label')} = {obj.get('value')}")
            # Check E3 source tag on highlighted bars
            if "bars" in obj and isinstance(obj["bars"], list):
                nonlocal untagged_sim_bars
                for b in obj["bars"]:
                    if isinstance(b, dict) and b.get("highlight") and not b.get("source"):
                        untagged_sim_bars += 1
            for k, v in obj.items():
                if k not in ("notes", "qa_hint", "image_uri", "hero_image_uri"):
                    _collect(v)

    _collect(scenes)
    corpus = "\n".join(text_chunks)

    for m in ABSOLUTE_CLAIMS_RE.finditer(corpus):
        tok = m.group(0)
        if tok not in absolute_hits:
            absolute_hits.append(tok)
    if absolute_hits:
        warnings.append(f"[E2 学术严谨性] 检测到绝对化/宣传腔表述 {absolute_hits}，建议改为中性量化措辞（如 '模型分辨率内无返熔'、'据检索尚未见'）。")

    if profile == "srtp":
        m_tl = PROPOSAL_TIMELINE_BUG_RE.search(corpus)
        if m_tl:
            issues.append(f"[E1 立项/结题边界] 检测到结题化时间线表述 '{m_tl.group(0)}'，立项答辩应明确区分前期基础（M0）与立项后 M1–M12 计划。")
        missing_pillars: list[str] = []
        for _key, (label, kws) in SRTP_PILLARS.items():
            if not any(kw.lower() in corpus.lower() for kw in kws):
                missing_pillars.append(label)
        if missing_pillars:
            issues.append(f"[E1 SRTP 必答板块缺失] 缺少：{', '.join(missing_pillars)}")

    if untagged_sim_bars:
        warnings.append(f"[E3 数据来源标注] 有 {untagged_sim_bars} 根高亮柱状图未标注 source (exp/sim/lit)，易混淆实测与预测。")
    for cc in color_conflicts:
        warnings.append(f"[E5 语义色板冲突] {cc}")

    return {
        "ok": True,
        "passed": len(issues) == 0,
        "profile": profile,
        "scene_count": len(scenes),
        "absolute_claims": absolute_hits,
        "color_conflicts": color_conflicts,
        "untagged_sim_bars": untagged_sim_bars,
        "issues": issues,
        "warnings": warnings,
    }


# 6 core faculty-scored pillars for University SRTP / Research Proposal Defense
SRTP_PILLARS: dict[str, tuple[str, tuple[str, ...]]] = {
    "scientific_value": ("立项依据与科学价值", ("痛点", "瓶颈", "双碳", "绿色", "资源化", "意义", "矛盾", "反常", "科学问题")),
    "literature_gap": ("国内外现状与研究空白", ("国内外", "文献", "研究现状", "割裂", "局限", "空白", "对标", "对比")),
    "tech_route": ("研究内容与整体技术路线", ("技术路线", "方案", "耦合", "建模", "流程", "架构", "方法", "关键问题")),
    "innovation_prelim": ("核心创新点与前期预研基础", ("创新", "突破", "前置", "前期", "预研", "实测", "验证", "误差")),
    "feasibility_risk": ("可行性、风险与应对预案", ("可行", "平台", "超算", "数据", "风险", "预案", "补测", "校准", "安全")),
    "team_budget_outcomes": ("本科生分工、进度与经费预期", ("分工", "团队", "导师", "进度", "阶段", "经费", "预算", "成果", "论文", "软著")),
}


def audit_deck_story(
    deck_dir: Path,
    *,
    max_units_per_slide: int = 110,
    strict: bool = False,
    profile: str = "general",
) -> dict[str, Any]:
    """Run Ghost Deck + Action Title + Word-Density + Rhythm + PPTEval audit on a deck.

    When profile == 'dachuang', additionally checks the 6 national competition judge pillars,
    native chart/table visual evidence, and 5-minute roadshow speaker-notes pacing budget.
    """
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

    # Competition & SRTP research slides carry structured KPIs/diagrams; cap body prose cleanly at 340 CJK units
    effective_max_units = max(max_units_per_slide, 340) if profile in ("dachuang", "srtp") else max_units_per_slide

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
    bg_images: list[str] = []
    box_fatigue_slides: list[int] = []
    all_deck_text_chunks: list[str] = []
    chart_count = 0
    table_count = 0
    backup_slides: list[int] = []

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
            all_txt = _strip_html(raw)
            title = all_txt[:32]

        full_text = _strip_html(raw)
        all_deck_text_chunks.append(full_text)

        prose_only = _strip_html(CHROME_BLOCK_RE.sub(" ", TABLE_BLOCK_RE.sub(" ", raw)))
        prose_clean = re.sub(r"\b\d{1,2}\s*/\s*\d{1,2}\b", "", prose_only).strip()
        units = _text_units(prose_clean)
        metrics = METRIC_RE.findall(full_text)
        total_metrics += len(metrics)

        has_chart = "data-pptx-chart" in raw
        has_table = "<table" in raw.lower()
        if has_chart:
            chart_count += 1
        if has_table:
            table_count += 1

        is_backup = str(meta.get("role") or "").strip().lower() == "backup" or title.startswith(("备答", "附录", "Backup", "Appendix"))
        if is_backup:
            backup_slides.append(num)

        is_lazy = _is_lazy_title(title, idx, total)
        if is_lazy:
            lazy_title_count += 1
            msg = f"Slide {num}: 标题 '{title}' 偏泛/标签化（未通过 Ghost Deck 结论标题检查），建议改为带观点或数据的行动标题。"
            (issues if strict else warnings).append(msg)

        over_dense = units > effective_max_units
        if over_dense:
            dense_slide_count += 1
            issues.append(
                f"Slide {num}: 文本密度过高（{units} 字词 > 上限 {effective_max_units}），建议精简成短句或拆页。"
            )

        sig = _infer_layout_signature(raw, meta)
        layout_sigs.append(sig)
        transitions.append(str(meta.get("transition") or "default"))
        polarities.append(str(meta.get("polarity") or "light"))
        bg_img = str(meta.get("bg_image") or "").strip()
        bg_images.append(bg_img)
        card_hits = len(re.findall(r"\b(?:ak-bento-(?:light|dark|glass)|dc-card)\b", raw))
        if card_hits >= 5:
            box_fatigue_slides.append(num)
        ghost_deck.append(f"{num:02d}. {'[备答] ' if is_backup else ''}{title}")

        slide_reports.append(
            {
                "slide": num,
                "file": path.name,
                "title": title,
                "is_backup": is_backup,
                "action_title_ok": not is_lazy,
                "reading_units": units,
                "density_ok": not over_dense,
                "metrics_found": metrics[:8],
                "layout_signature": sig,
                "card_containers": card_hits,
                "bg_image": bg_img,
                "has_chart": has_chart,
                "has_table": has_table,
            }
        )

    consec_repeats = sum(1 for a, b in zip(layout_sigs, layout_sigs[1:]) if a == b)
    if total >= 4 and consec_repeats >= max(3, total - 1):
        warnings.append(
            f"版式节奏偏单一：连续 {consec_repeats} 次相邻页结构签名相同（建议穿插图表/表格/分屏/极性反转）。"
        )

    max_same_bg_streak = 1
    cur_streak = 1
    for a, b in zip(bg_images, bg_images[1:]):
        if a and a == b:
            cur_streak += 1
            max_same_bg_streak = max(max_same_bg_streak, cur_streak)
        else:
            cur_streak = 1
    if total >= 6 and max_same_bg_streak >= 4:
        warnings.append(
            f"背景底板连续重复（连续 {max_same_bg_streak} 页复用同一 bg_image）：建议交替差异化 2K 亮/暗底板或主题剖视主视觉。"
        )
    if total >= 6 and len(box_fatigue_slides) >= max(3, int(total * 0.45)):
        warnings.append(
            f"卡片盒审美疲劳风险（第 {box_fatigue_slides} 页各自堆叠 >=5 个圆角卡片）：建议改用开放无框排版 + 1px 细线分割（render_editorial_kpi_ribbon / render_hairline_stack / render_open_roadmap）。"
        )

    # Optional Dachuang / SRTP rubric evaluation
    dachuang_report: dict[str, Any] | None = None
    if profile in ("dachuang", "srtp"):
        active_pillars = SRTP_PILLARS if profile == "srtp" else DACHUANG_PILLARS
        pillar_label = "SRTP 立项答辩必答维度缺失" if profile == "srtp" else "大创国赛必答维度缺失"
        corpus = "\n".join(all_deck_text_chunks)
        covered: dict[str, bool] = {}
        missing_labels: list[str] = []
        for key, (label, kws) in active_pillars.items():
            hit = any(kw.lower() in corpus.lower() for kw in kws)
            covered[key] = hit
            if not hit:
                missing_labels.append(label)
                issues.append(f"{pillar_label}：{label}（评委核心打分点，请补充对应页面或证据）。")

        # E2 Academic rigor guard on slide decks too
        abs_hits = sorted(set(ABSOLUTE_CLAIMS_RE.findall(corpus)))
        if abs_hits:
            warnings.append(f"[E2 学术严谨性] 检测到绝对化/宣传腔表述 {abs_hits}，建议改为中性量化措辞。")
        if profile == "srtp":
            m_tl = PROPOSAL_TIMELINE_BUG_RE.search(corpus)
            if m_tl:
                warnings.append(f"[E1 立项/结题边界] 检测到结题化表述 '{m_tl.group(0)}'，请确保立项计划与前期基础（M0）界线清晰。")

        if chart_count == 0:
            warnings.append("答辩演示建议至少包含 1 个原生可编辑数据图表（data-pptx-chart，如痛点对比或经费分布）。")
        if table_count == 0:
            warnings.append("答辩演示建议至少包含 1 个客观文献/竞品多维对标矩阵表（<table>）。")

        notes_path = deck_dir / "notes" / "speaker-notes.md"
        notes_units = 0
        est_minutes = 0.0
        if notes_path.is_file():
            raw_notes = notes_path.read_text(encoding="utf-8", errors="replace")
            # Exclude backup/appendix slide notes from main timed pitch budget
            main_note_chunks: list[str] = []
            cur_is_backup = False
            for line in raw_notes.splitlines():
                m_head = re.match(r"^##\s+Slide\s+(\d+)(.*)$", line.strip(), re.IGNORECASE)
                if m_head:
                    s_num = int(m_head.group(1))
                    cur_is_backup = (s_num in backup_slides) or ("backup" in m_head.group(2).lower()) or ("备答" in m_head.group(2))
                    continue
                if line.strip().startswith("#"):
                    continue
                if not cur_is_backup:
                    main_note_chunks.append(line)
            notes_units = _text_units("\n".join(main_note_chunks))
            est_minutes = round(notes_units / 260.0, 2)
            max_min = 7.5 if profile == "srtp" else 5.8
            if est_minutes > max_min:
                warnings.append(f"主陈述超时风险：核心演讲稿约 {notes_units} 字（预计 {est_minutes} 分钟 > {max_min} 分钟），建议精简口播。")
            elif est_minutes < 3.0:
                warnings.append(f"演讲稿偏短（约 {notes_units} 字 / {est_minutes} 分钟），建议补充每页口播细节与答辩锚点。")

        dachuang_report = {
            "pillars_covered": sum(1 for v in covered.values() if v),
            "pillars_total": len(active_pillars),
            "pillars": covered,
            "missing_pillars": missing_labels,
            "native_charts": chart_count,
            "comparison_tables": table_count,
            "backup_slides": backup_slides,
            "speaker_notes_units": notes_units,
            "est_pitch_minutes": est_minutes,
        }

    action_ratio = (total - lazy_title_count) / float(total)
    density_ratio = (total - dense_slide_count) / float(total)
    evidence_bonus = min(15.0, total_metrics * 2.0)
    content_score = round(min(100.0, 55.0 * action_ratio + 30.0 * density_ratio + evidence_bonus), 1)
    if dachuang_report is not None:
        pillar_ratio = dachuang_report["pillars_covered"] / float(dachuang_report["pillars_total"])
        content_score = round(min(100.0, content_score * 0.65 + pillar_ratio * 35.0), 1)

    unique_layouts = len(set(layout_sigs))
    variety_ratio = min(1.0, unique_layouts / max(1.0, min(total, 4.0)))
    polarity_bonus = 10.0 if len(set(polarities)) > 1 else 4.0
    visual_bonus = min(10.0, chart_count * 4.0 + table_count * 4.0)
    design_score = round(min(100.0, 44.0 * density_ratio + 36.0 * variety_ratio + polarity_bonus + visual_bonus), 1)

    coherence_penalty = lazy_title_count * 8.0 + (6.0 if total >= 4 and consec_repeats >= total - 1 else 0.0)
    coherence_score = round(max(40.0, min(100.0, 96.0 - coherence_penalty)), 1)

    overall = round((content_score + design_score + coherence_score) / 3.0, 1)
    passed = (len(issues) == 0) and (overall >= 72.0)

    out: dict[str, Any] = {
        "ok": True,
        "passed": passed,
        "profile": profile,
        "deck_dir": str(deck_dir),
        "slide_count": total,
        "ppteval": {
            "overall": overall,
            "content": content_score,
            "design": design_score,
            "coherence": coherence_score,
        },
        "visual_craft": {
            "box_fatigue_slides": box_fatigue_slides,
            "max_same_bg_streak": max_same_bg_streak,
        },
        "ghost_deck": ghost_deck,
        "metrics_total": total_metrics,
        "issues": issues,
        "warnings": warnings,
        "slides": slide_reports,
    }
    if dachuang_report is not None:
        out["dachuang"] = dachuang_report
    return out


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="Storyline, Ghost-Deck & PPTEval mechanical quality gate.")
    parser.add_argument("deck", help="Path to deck directory (containing web/slides/sNN.html)")
    parser.add_argument("--profile", choices=("general", "dachuang", "srtp"), default="general", help="Scoring profile (general, dachuang national gold rubric, or srtp research proposal rubric)")
    parser.add_argument("--max-units", type=int, default=110, help="Max prose reading units per slide (default 110; dachuang/srtp auto-uses 340)")
    parser.add_argument("--strict", action="store_true", help="Treat lazy topic titles as blocking issues")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    rep = audit_deck_story(Path(args.deck), max_units_per_slide=args.max_units, strict=args.strict, profile=args.profile)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        if not rep.get("ok"):
            print(f"ERROR: {rep.get('error')}", file=sys.stderr)
            return 1
        ev = rep["ppteval"]
        print(
            f"PPTEval [{rep['profile']}] Overall: {ev['overall']}/100 "
            f"(Content {ev['content']} | Design {ev['design']} | Coherence {ev['coherence']}) "
            f"— {'PASSED' if rep['passed'] else 'NEEDS REVISION'}"
        )
        if rep.get("dachuang"):
            dc = rep["dachuang"]
            tag = "SRTP Pillars" if rep["profile"] == "srtp" else "Dachuang Pillars"
            bkp = f" | Backup: {len(dc.get('backup_slides', []))}" if dc.get("backup_slides") else ""
            print(
                f"{tag}: {dc['pillars_covered']}/{dc['pillars_total']} | "
                f"Charts: {dc['native_charts']} | Tables: {dc['comparison_tables']}{bkp} | "
                f"Est Pitch: {dc['est_pitch_minutes']} min ({dc['speaker_notes_units']} units)"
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
