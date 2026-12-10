#!/usr/bin/env python3
"""Minimalist Swiss-editorial local Studio Workbench for Oil Slide for Antigravity.

Zero third-party dependencies (Python 3.10+ stdlib only). Binds strictly to
127.0.0.1 with an ephemeral CSRF token. Features:
  - Filmstrip navigation across all slides + live scaled stage preview
  - Ref vs Restored HTML side-by-side visual parity toggle
  - Live editing of web/slides/sNN.html and notes/speaker-notes.md with instant deck_shell rebuild
  - Motion preset switcher (none / refined / cinematic) & Style Pack theme controls
  - One-click native .pptx compilation (html_to_pptx.py) and LibreOffice PDF export
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import secrets
import shutil
import subprocess
import sys
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
DECK_SHELL = SCRIPT_DIR / "deck_shell.py"
HTML_TO_PPTX = SCRIPT_DIR / "html_to_pptx.py"
VERIFY_DECK = SCRIPT_DIR / "verify_deck.py"
STYLE_PACK_SCRIPT = SCRIPT_DIR / "style_pack.py"
MOTION_BG_SCRIPT = SCRIPT_DIR / "generate_motion_bg.py"
DIY_MOTION_SCRIPT = SCRIPT_DIR / "diy_motion_studio.py"
STORY_GATE_SCRIPT = SCRIPT_DIR / "story_gate.py"

SLIDE_FILE_RE = re.compile(r"^s(\d+)\.html$", re.IGNORECASE)
SLIDE_META_RE = re.compile(r"<!--\s*slide:\s*(\{.*?\})\s*-->", re.DOTALL)
NOTES_HEADING_RE = re.compile(
    r"^\s*##\s+(?:Slide|Page|第|P|S)\s*0*(\d+)\b.*$", re.IGNORECASE | re.MULTILINE
)


def patch_slide_frontmatter(html_text: str, slide_num: int, updates: dict[str, Any]) -> str:
    """Safely update JSON metadata inside <!-- slide: {...} --> without touching slide body."""
    m = SLIDE_META_RE.search(html_text)
    if m:
        try:
            meta = json.loads(m.group(1))
        except Exception:
            meta = {"slide_number": slide_num}
        for k, v in updates.items():
            if v is not None:
                meta[k] = v
        new_tag = f"<!-- slide: {json.dumps(meta, ensure_ascii=False)} -->"
        return html_text[: m.start()] + new_tag + html_text[m.end() :]
    meta = {"slide_number": slide_num}
    for k, v in updates.items():
        if v is not None:
            meta[k] = v
    return f"<!-- slide: {json.dumps(meta, ensure_ascii=False)} -->\n" + html_text


def find_soffice() -> str | None:
    if sys.platform == "win32":
        cands = (
            shutil.which("soffice.com"),
            "C:/Program Files/LibreOffice/program/soffice.com",
            "C:/Program Files (x86)/LibreOffice/program/soffice.com",
            shutil.which("soffice"),
            "C:/Program Files/LibreOffice/program/soffice.exe",
        )
    else:
        cands = (
            shutil.which("soffice"),
            shutil.which("libreoffice"),
            "/Applications/LibreOffice.app/Contents/MacOS/soffice",
            "/usr/bin/soffice",
        )
    for c in cands:
        if c and Path(c).is_file():
            return str(c)
    return None


def parse_notes_md(path: Path) -> dict[int, str]:
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace")
    matches = list(NOTES_HEADING_RE.finditer(text))
    notes: dict[int, str] = {}
    for idx, m in enumerate(matches):
        slide_num = int(m.group(1))
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        notes[slide_num] = text[start:end].strip()
    return notes


def write_notes_md(path: Path, notes: dict[int, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    parts = [f"## Slide {num}\n{notes[num].strip()}\n" for num in sorted(notes.keys()) if notes[num].strip()]
    path.write_text("\n".join(parts), encoding="utf-8")


def inspect_deck_state(deck_dir: Path) -> dict[str, Any]:
    theme_path = deck_dir / "web" / "theme.json"
    slides_dir = deck_dir / "web" / "slides"
    ref_dir = deck_dir / "assets" / "reference"
    notes_path = deck_dir / "notes" / "speaker-notes.md"

    theme: dict[str, Any] = {}
    if theme_path.is_file():
        theme = json.loads(theme_path.read_text(encoding="utf-8"))

    notes_map = parse_notes_md(notes_path)
    slides: list[dict[str, Any]] = []
    if slides_dir.is_dir():
        pairs = []
        for p in slides_dir.iterdir():
            m = SLIDE_FILE_RE.match(p.name)
            if m:
                pairs.append((int(m.group(1)), p))
        for num, p in sorted(pairs):
            raw = p.read_text(encoding="utf-8", errors="replace")
            ref_file = ref_dir / f"s{num}.png"
            if not ref_file.is_file():
                ref_file = ref_dir / f"s{num}.jpg"
            slides.append(
                {
                    "slide": num,
                    "file": p.name,
                    "html": raw,
                    "notes": notes_map.get(num, ""),
                    "has_ref": ref_file.is_file(),
                    "ref_url": f"/deck/assets/reference/{ref_file.name}" if ref_file.is_file() else None,
                }
            )

    # List available Style Packs
    packs: list[dict[str, Any]] = []
    if STYLE_PACK_SCRIPT.is_file():
        try:
            out = subprocess.check_output(
                [sys.executable, str(STYLE_PACK_SCRIPT), "list", "--json"],
                text=True,
                timeout=10,
            )
            packs = json.loads(out)
        except Exception:
            packs = []

    return {
        "deck_dir": str(deck_dir),
        "title": theme.get("title", deck_dir.name),
        "ratio": theme.get("ratio", "16:9"),
        "theme": theme,
        "slides": slides,
        "style_packs": packs,
        "has_index": (deck_dir / "web" / "index.html").is_file(),
    }


def rebuild_deck_html(deck_dir: Path) -> tuple[bool, str]:
    theme_path = deck_dir / "web" / "theme.json"
    slides_dir = deck_dir / "web" / "slides"
    out_html = deck_dir / "web" / "index.html"
    ratio = "16:9"
    if theme_path.is_file():
        try:
            ratio = json.loads(theme_path.read_text(encoding="utf-8")).get("ratio", "16:9")
        except Exception:
            pass
    cmd = [
        sys.executable,
        str(DECK_SHELL),
        "--slides-dir",
        str(slides_dir),
        "--theme",
        str(theme_path),
        "--ratio",
        ratio,
        "--out",
        str(out_html),
        "--json",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return proc.returncode == 0, (proc.stdout or proc.stderr).strip()


def compile_deck_pptx(deck_dir: Path) -> tuple[bool, str, str | None]:
    html_path = deck_dir / "web" / "index.html"
    notes_path = deck_dir / "notes" / "speaker-notes.md"
    theme_path = deck_dir / "web" / "theme.json"
    title = deck_dir.name
    if theme_path.is_file():
        try:
            t = json.loads(theme_path.read_text(encoding="utf-8")).get("title")
            if t:
                title = re.sub(r'[<>:"/\\|?*]+', "_", str(t)).strip() or deck_dir.name
        except Exception:
            pass
    out_pptx = deck_dir / "dist" / f"{title}.pptx"
    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(HTML_TO_PPTX),
        "--html",
        str(html_path),
        "--out",
        str(out_pptx),
        "--audit",
        "--json",
    ]
    if notes_path.is_file():
        cmd.extend(["--notes", str(notes_path)])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return proc.returncode == 0, (proc.stdout or proc.stderr).strip(), (str(out_pptx) if proc.returncode == 0 else None)


def export_deck_pdf(deck_dir: Path) -> tuple[bool, str, str | None]:
    ok, msg, pptx_str = compile_deck_pptx(deck_dir)
    if not ok or not pptx_str:
        return False, f"PPTX build failed before PDF export: {msg}", None
    soffice = find_soffice()
    if not soffice:
        return False, "LibreOffice (soffice) not found; install LibreOffice to export PDF.", None
    out_dir = deck_dir / "dist"
    proc = subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), pptx_str],
        capture_output=True,
        text=True,
        timeout=90,
    )
    pdf_path = Path(pptx_str).with_suffix(".pdf")
    return proc.returncode == 0 and pdf_path.is_file(), (proc.stdout or proc.stderr).strip(), str(pdf_path)


WORKBENCH_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Oil Slide Studio — Antigravity Workbench</title>
<link rel="icon" href="data:," />
<style>
:root {
  --bg: #0E141C;
  --panel: #141C27;
  --panel-2: #1A2432;
  --border: #243142;
  --ink: #EEF2F7;
  --muted: #8B9BAE;
  --accent: #E85324;
  --accent-soft: rgba(232, 83, 36, 0.14);
  --ok: #22C55E;
  --mono: "JetBrains Mono", "Cascadia Code", Consolas, monospace;
  --sans: "Noto Sans SC", "Microsoft YaHei", "PingFang SC", -apple-system, sans-serif;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; height: 100%; overflow: hidden;
  background: var(--bg); color: var(--ink);
  font-family: var(--sans); font-size: 13px; -webkit-font-smoothing: antialiased;
}
.shell {
  display: grid;
  grid-template-rows: 52px 1fr;
  grid-template-columns: 196px 1fr 428px;
  height: 100vh;
}
header {
  grid-column: 1 / -1;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 20px; background: var(--panel); border-bottom: 1px solid var(--border);
}
.brand { display: flex; align-items: center; gap: 10px; font-weight: 500; letter-spacing: 0.01em; }
.brand-dot { width: 10px; height: 10px; border-radius: 3px; background: var(--accent); }
.deck-title { color: var(--muted); font-weight: 400; margin-left: 8px; padding-left: 12px; border-left: 1px solid var(--border); }
.toolbar { display: flex; align-items: center; gap: 8px; }
button {
  appearance: none; border: 1px solid var(--border); background: var(--panel-2);
  color: var(--ink); padding: 6px 12px; border-radius: 6px; font-family: var(--sans);
  font-size: 12px; cursor: pointer; transition: border-color .15s, background .15s;
}
button:hover { border-color: #465B75; background: #223042; }
button.primary { background: var(--accent); border-color: var(--accent); color: #FFF; font-weight: 500; }
button.primary:hover { background: #D4471B; border-color: #D4471B; }
button.active { border-color: var(--accent); background: var(--accent-soft); color: #FF8964; }
aside.filmstrip {
  background: var(--panel); border-right: 1px solid var(--border);
  overflow-y: auto; padding: 14px 12px; display: flex; flex-direction: column; gap: 8px;
}
.strip-label {
  font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em;
  color: var(--muted); padding: 0 6px 4px;
}
.slide-item {
  display: flex; align-items: center; gap: 10px; padding: 10px 12px;
  border-radius: 8px; border: 1px solid transparent; cursor: pointer;
  background: transparent; color: var(--ink); text-align: left;
}
.slide-item:hover { background: var(--panel-2); }
.slide-item.active {
  background: var(--accent-soft); border-color: rgba(232, 83, 36, 0.5);
}
.slide-idx {
  font-family: var(--mono); font-size: 12px; color: var(--muted); width: 22px; flex-shrink: 0;
}
.slide-item.active .slide-idx { color: var(--accent); font-weight: 600; }
.slide-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 12.5px; }
main.stage-wrap {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 24px; gap: 14px; background: #0B1017; position: relative; overflow: hidden;
}
.canvas-grid {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; gap: 18px;
}
.frame-col {
  flex: 1; min-width: 0; max-width: 100%; max-height: 100%;
  display: flex; flex-direction: column; align-items: stretch; gap: 8px;
}
.frame-head {
  display: flex; align-items: center; justify-content: space-between;
  font-family: var(--mono); font-size: 11px; color: var(--muted);
  letter-spacing: 0.04em; text-transform: uppercase; padding: 0 2px;
}
.frame-box {
  width: 100%; aspect-ratio: 16 / 9;
  background: #141D26; border: 1px solid var(--border); border-radius: 8px;
  overflow: hidden; position: relative; box-shadow: 0 22px 60px rgba(0,0,0,0.45);
}
.frame-box iframe, .frame-box img {
  width: 100%; height: 100%; border: 0; display: block; object-fit: contain;
}
.stage-footer {
  display: flex; align-items: center; gap: 14px; color: var(--muted); font-size: 12px;
}
aside.inspector {
  background: var(--panel); border-left: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
.tabs {
  display: flex; border-bottom: 1px solid var(--border); padding: 0 12px; gap: 4px;
}
.tab {
  border: 0; border-bottom: 2px solid transparent; border-radius: 0; background: transparent;
  padding: 12px 10px; color: var(--muted); font-size: 12px;
}
.tab.active { color: var(--ink); border-bottom-color: var(--accent); background: transparent; }
.tab-body { flex: 1; overflow-y: auto; padding: 16px; display: none; flex-direction: column; gap: 14px; }
.tab-body.active { display: flex; }
label { display: block; font-size: 11px; color: var(--muted); margin-bottom: 6px; letter-spacing: 0.04em; text-transform: uppercase; }
textarea, select, input[type="text"] {
  width: 100%; background: var(--bg); color: var(--ink); border: 1px solid var(--border);
  border-radius: 6px; padding: 10px; font-family: var(--mono); font-size: 12px; line-height: 1.5;
  outline: none;
}
textarea:focus, select:focus, input:focus { border-color: var(--accent); }
textarea.code { min-height: 280px; resize: vertical; }
textarea.notes { min-height: 120px; font-family: var(--sans); resize: vertical; }
.pack-card {
  padding: 10px 12px; border: 1px solid var(--border); border-radius: 8px; background: var(--bg);
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
}
.swatches { display: flex; gap: 5px; }
.swatch { width: 16px; height: 16px; border-radius: 4px; border: 1px solid rgba(255,255,255,0.18); }
.status-bar {
  padding: 10px 16px; border-top: 1px solid var(--border);
  font-family: var(--mono); font-size: 11.5px; color: var(--muted); background: #101720;
  white-space: pre-wrap; max-height: 92px; overflow-y: auto;
}
.status-ok { color: var(--ok); }
.diy-preview-wrap {
  position: relative; width: 100%; aspect-ratio: 16 / 9; flex-shrink: 0; min-height: 186px;
  border-radius: 8px; overflow: hidden; border: 1px solid var(--border);
  background: #060910; box-shadow: 0 10px 28px rgba(0,0,0,0.4);
}
.diy-preview-wrap canvas { width: 100%; height: 100%; display: block; }
.diy-preview-bar {
  position: absolute; left: 8px; right: 8px; bottom: 8px;
  display: flex; align-items: center; justify-content: space-between;
  pointer-events: none;
}
.diy-chip {
  pointer-events: auto;
  font-family: var(--mono); font-size: 10.5px; color: #EEF2F7;
  background: rgba(11, 16, 23, 0.72); border: 1px solid rgba(255,255,255,0.16);
  padding: 3px 8px; border-radius: 4px; backdrop-filter: blur(6px);
}
.diy-chip-btn { cursor: pointer; }
.diy-chip-btn:hover { border-color: var(--accent); }
.diy-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.color-field {
  display: flex; align-items: center; gap: 8px;
  background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 5px 8px;
}
.color-field input[type="color"] {
  width: 24px; height: 22px; border: 0; background: transparent; padding: 0; cursor: pointer;
}
.color-field span { font-family: var(--mono); font-size: 11.5px; color: var(--ink); }
.slider-row { display: flex; flex-direction: column; gap: 4px; }
.slider-head { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); }
.slider-head strong { font-family: var(--mono); font-weight: 500; color: var(--ink); }
input[type="range"] { width: 100%; accent-color: var(--accent); cursor: pointer; }
.diy-desc { font-size: 11.5px; color: var(--muted); line-height: 1.45; margin-top: 4px; }
.diy-err {
  font-family: var(--mono); font-size: 11px; color: #FCA5A5; background: rgba(127,29,29,0.35);
  border: 1px solid rgba(248,113,113,0.4); border-radius: 6px; padding: 8px; display: none;
}
textarea.glsl-code { min-height: 148px; font-size: 11.5px; line-height: 1.45; resize: vertical; }
.diy-actions { display: flex; flex-direction: column; gap: 8px; }
.diy-actions-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
</style>
</head>
<body>
<div class="shell">
  <header>
    <div class="brand">
      <span class="brand-dot"></span>
      <span>Oil Slide Studio</span>
      <span class="deck-title" id="deckTitle">Loading...</span>
    </div>
    <div class="toolbar">
      <button id="btnCompare" onclick="toggleCompare()">Ref vs HTML 对比</button>
      <button onclick="saveAndRebuild()">保存并重编译 HTML</button>
      <button class="primary" onclick="exportPptx()">导出原生 PPTX</button>
      <button onclick="exportPdf()">导出 PDF</button>
    </div>
  </header>

  <aside class="filmstrip">
    <div class="strip-label">Slides</div>
    <div id="slideList"></div>
  </aside>

  <main class="stage-wrap">
    <div class="canvas-grid" id="canvasGrid">
      <div class="frame-col" id="refBox" style="display:none;">
        <div class="frame-head"><span>Reference Plate</span><span id="refMeta"></span></div>
        <div class="frame-box">
          <img id="refImg" alt="Reference slide" />
        </div>
      </div>
      <div class="frame-col" id="liveBox">
        <div class="frame-head"><span>Editable HTML (Live)</span><span id="liveMeta"></span></div>
        <div class="frame-box">
          <iframe id="liveFrame" src="about:blank"></iframe>
        </div>
      </div>
    </div>
    <div class="stage-footer">
      <button onclick="stepSlide(-1)">← 上一页</button>
      <span id="slideCounter">01 / 01</span>
      <button onclick="stepSlide(1)">下一页 →</button>
    </div>
  </main>

  <aside class="inspector">
    <div class="tabs">
      <button class="tab active" data-tab="edit" onclick="switchTab('edit')">代码与备注</button>
      <button class="tab" data-tab="diy" onclick="switchTab('diy')">动态 DIY</button>
      <button class="tab" data-tab="theme" onclick="switchTab('theme')">主题与动效</button>
      <button class="tab" data-tab="export" onclick="switchTab('export')">导出与核验</button>
    </div>

    <div class="tab-body active" id="tab-edit">
      <div>
        <label>演讲者备注（写入 PPTX 备注栏）</label>
        <textarea class="notes" id="notesInput" placeholder="输入本页演讲提示..."></textarea>
      </div>
      <div>
        <label>单页 HTML 分片（web/slides/sNN.html）</label>
        <textarea class="code" id="htmlInput" spellcheck="false"></textarea>
      </div>
      <button class="primary" onclick="saveAndRebuild()">保存修改并刷新预览</button>
    </div>

    <div class="tab-body" id="tab-diy">
      <div class="diy-preview-wrap">
        <canvas id="diyPreviewCanvas" width="384" height="216"></canvas>
        <div class="diy-preview-bar">
          <span class="diy-chip" id="diyPreviewTag">WebGL2 · 实时预览</span>
          <button class="diy-chip diy-chip-btn" id="diyPlayBtn" onclick="toggleDiyPlay()">暂停</button>
        </div>
      </div>
      <div class="diy-err" id="diyGlslErr"></div>

      <div>
        <label>动态背景引擎（全周期无缝循环 · WPS 通用）</label>
        <select id="diyEngine" onchange="onDiyEngineChange()"></select>
        <div class="diy-desc" id="diyEngineDesc"></div>
      </div>

      <div id="diyWorldRow" class="diy-grid-2" style="display:none;">
        <div>
          <label>左侧 3D 世界</label>
          <select id="diyWorldLeft" onchange="onDiyParamChange()"></select>
        </div>
        <div>
          <label>右侧 3D 世界</label>
          <select id="diyWorldRight" onchange="onDiyParamChange()"></select>
        </div>
      </div>

      <div id="diyShapeRow" style="display:none;">
        <label>几何主体形态</label>
        <select id="diyShape" onchange="onDiyParamChange()"></select>
      </div>

      <div id="diyPropRow" style="display:none;">
        <label>海面前景元素</label>
        <select id="diyProp" onchange="onDiyParamChange()"></select>
      </div>

      <div id="diyStarterRow" style="display:none;">
        <label>GLSL 创意着色器模板（可继续自由修改代码）</label>
        <select id="diyGlslStarter" onchange="onDiyStarterChange()"></select>
      </div>

      <div class="diy-grid-2">
        <div id="diyWrapBg">
          <label>底色 Ground</label>
          <div class="color-field"><input type="color" id="diyBg" value="#0A0F1A" oninput="onDiyParamChange()" /><span id="diyBgHex">#0A0F1A</span></div>
        </div>
        <div id="diyWrapColA">
          <label>主色 Accent A</label>
          <div class="color-field"><input type="color" id="diyColA" value="#2B5CFF" oninput="onDiyParamChange()" /><span id="diyColAHex">#2B5CFF</span></div>
        </div>
        <div id="diyWrapColB">
          <label>辅色 Accent B</label>
          <div class="color-field"><input type="color" id="diyColB" value="#E5231B" oninput="onDiyParamChange()" /><span id="diyColBHex">#E5231B</span></div>
        </div>
        <div id="diyWrapColC">
          <label>高光 / 第三色 C</label>
          <div class="color-field"><input type="color" id="diyColC" value="#F2A922" oninput="onDiyParamChange()" /><span id="diyColCHex">#F2A922</span></div>
        </div>
      </div>

      <div class="diy-grid-2">
        <div class="slider-row" id="diyWrapSplit" style="display:none;">
          <div class="slider-head"><span>分屏比例 Split X</span><strong id="diySplitVal">0.54</strong></div>
          <input type="range" id="diySplit" min="0.22" max="0.78" step="0.01" value="0.54" oninput="onDiyParamChange()" />
        </div>
        <div class="slider-row" id="diyWrapPosX">
          <div class="slider-head"><span>焦点位置 X</span><strong id="diyPosXVal">0.68</strong></div>
          <input type="range" id="diyPosX" min="0.12" max="0.88" step="0.01" value="0.68" oninput="onDiyParamChange()" />
        </div>
        <div class="slider-row" id="diyWrapPosY">
          <div class="slider-head"><span>焦点 / 切线 Y</span><strong id="diyPosYVal">0.52</strong></div>
          <input type="range" id="diyPosY" min="0.10" max="0.88" step="0.01" value="0.52" oninput="onDiyParamChange()" />
        </div>
        <div class="slider-row" id="diyWrapScale">
          <div class="slider-head"><span>缩放 / 密度</span><strong id="diyScaleVal">1.00</strong></div>
          <input type="range" id="diyScale" min="0.45" max="2.00" step="0.05" value="1.00" oninput="onDiyParamChange()" />
        </div>
        <div class="slider-row" id="diyWrapIntensity">
          <div class="slider-head"><span>动感 / 亮度</span><strong id="diyIntensityVal">1.00</strong></div>
          <input type="range" id="diyIntensity" min="0.30" max="2.00" step="0.05" value="1.00" oninput="onDiyParamChange()" />
        </div>
      </div>

      <div id="diyCodeRow" style="display:none;">
        <label>自定义 GLSL 着色器代码（可用 uv / uPhase / uBg / uColA / uColB / uColC / fbm）</label>
        <textarea class="glsl-code" id="diyShaderCode" spellcheck="false" oninput="scheduleDiyShaderCompile()"></textarea>
      </div>

      <div class="diy-grid-2">
        <div>
          <label>同步本页 WPS 转场</label>
          <select id="diyTransition">
            <option value="">保持本页原转场</option>
            <option value="fade">fade — 淡入淡出</option>
            <option value="zoom">zoom — 缩放穿入</option>
            <option value="uncover">uncover — 向上揭开 (p:pull)</option>
            <option value="wipe">wipe — 横向擦除</option>
            <option value="push">push — 物理推入</option>
            <option value="split">split — 垂直劈裂</option>
            <option value="morph">morph — 平滑过渡 (含淡出回退)</option>
          </select>
        </div>
        <div>
          <label>WPS 动图画质与帧数</label>
          <select id="diyQuality">
            <option value="720x405x28">标准高清 (720×405 · 28帧)</option>
            <option value="640x360x24">轻量极速 (640×360 · 24帧)</option>
            <option value="800x450x32">影院细腻 (800×450 · 32帧)</option>
          </select>
        </div>
      </div>

      <div class="diy-actions">
        <button class="primary" id="btnBakeApply" onclick="bakeDiyMotion(false)">烘焙为 WPS 动图并应用到当前页</button>
        <div class="diy-actions-row">
          <button onclick="bakeDiyMotion(true)">烘焙并直出 WPS PPTX</button>
          <button onclick="randomizeDiyPalette()">瑞士审美配色灵感</button>
        </div>
      </div>
    </div>

    <div class="tab-body" id="tab-theme">
      <div>
        <label>动态背景预设（GPU 60fps 呼吸光场）</label>
        <select id="bgMotionSelect" onchange="saveTheme()">
          <option value="none">none — 静止纯粹底面</option>
          <option value="titanium-sheen">titanium-sheen — 苹果深钛金属扫光（暗底）</option>
          <option value="apple-aurora">apple-aurora — WWDC 暗场呼吸极光（暗底）</option>
          <option value="obsidian-mesh">obsidian-mesh — 黑曜石静谧微光（暗底）</option>
          <option value="ceramic-prism">ceramic-prism — 陶瓷白折射天光（浅底）</option>
        </select>
      </div>
      <div>
        <label>动效档位（HTML + PPTX 双端同步）</label>
        <select id="motionSelect" onchange="saveTheme()">
          <option value="none">none — 静态克制（默认推荐）</option>
          <option value="refined">refined — 轻盈克制入场</option>
          <option value="cinematic">cinematic — 苹果发布会节奏（含 Morph）</option>
        </select>
      </div>
      <div>
        <label>字体搭配（font_style）</label>
        <select id="fontSelect" onchange="saveTheme()">
          <option value="sans">sans — 现代修长无衬线</option>
          <option value="tech">tech — 科技等宽数显</option>
          <option value="serif">serif — 思源宋体编辑风</option>
          <option value="editorial">editorial — 仿宋画册风</option>
          <option value="poster">poster — 海报强标题</option>
          <option value="wenkai">wenkai — 霞鹜文楷</option>
        </select>
      </div>
      <div>
        <label>内置与自定义 Style Packs</label>
        <div id="packList" style="display:flex;flex-direction:column;gap:8px;"></div>
      </div>
    </div>

    <div class="tab-body" id="tab-export">
      <p style="margin:0;color:var(--muted);line-height:1.6;">
        支持直接从当前工作台编译 100% 原生可编辑 PowerPoint（含演讲者备注与锁定的高清底图）、导出 LibreOffice PDF、生成无缝循环 .mp4 苹果动态背景，或执行快速 HTML 视觉保真核验。
      </p>
      <button class="primary" onclick="exportPptx()">编译原生 .pptx（含审核）</button>
      <button onclick="exportPdf()">导出 .pdf（LibreOffice）</button>
      <button onclick="generateMotionVideo()">生成当前预设循环 .mp4 动态背景</button>
      <button onclick="runStoryGate()">叙事与 PPTEval 质检（Ghost Deck）</button>
      <button onclick="runVerify()">运行快速 HTML 视觉核验</button>
      <div id="storyGateBox" style="display:none;background:var(--bg);border:1px solid var(--border);border-radius:8px;padding:12px;font-size:12px;line-height:1.55;"></div>
    </div>

    <div class="status-bar" id="statusBar">Ready.</div>
  </aside>
</div>
<script>
const CSRF = "__CSRF_TOKEN__";
let STATE = null;
let ACTIVE = 1;
let COMPARE = false;

function setStatus(msg, ok = false) {
  const el = document.getElementById("statusBar");
  el.textContent = msg;
  el.className = ok ? "status-bar status-ok" : "status-bar";
}

async function api(path, body = null) {
  const opts = body === null
    ? { method: "GET" }
    : { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF }, body: JSON.stringify(body) };
  const res = await fetch(path, opts);
  return await res.json();
}

async function loadState() {
  STATE = await api("/api/state");
  document.getElementById("deckTitle").textContent = `${STATE.title} (${STATE.ratio})`;
  document.getElementById("bgMotionSelect").value = STATE.theme.bg_motion || "none";
  document.getElementById("motionSelect").value = STATE.theme.motion || "none";
  document.getElementById("fontSelect").value = STATE.theme.font_style || "sans";
  renderSlideList();
  renderPacks();
  if (STATE.slides.length) selectSlide(Math.min(ACTIVE, STATE.slides.length));
}

function renderSlideList() {
  const host = document.getElementById("slideList");
  host.innerHTML = "";
  for (const s of STATE.slides) {
    const btn = document.createElement("button");
    btn.className = "slide-item" + (s.slide === ACTIVE ? " active" : "");
    btn.innerHTML = `<span class="slide-idx">${String(s.slide).padStart(2, "0")}</span><span class="slide-name">${s.file}</span>`;
    btn.onclick = () => selectSlide(s.slide);
    host.appendChild(btn);
  }
}

function renderPacks() {
  const host = document.getElementById("packList");
  host.innerHTML = "";
  for (const p of STATE.style_packs || []) {
    const card = document.createElement("div");
    card.className = "pack-card";
    const pal = p.palette || {};
    card.innerHTML = `
      <div style="min-width:0;flex:1;">
        <div style="font-weight:500;">${p.name}</div>
        <div style="font-size:11px;color:var(--muted);">${p.id} · ${p.polarity}</div>
      </div>
      <div class="swatches">
        <span class="swatch" style="background:${pal.bg || '#fff'}"></span>
        <span class="swatch" style="background:${pal.ink || '#000'}"></span>
        <span class="swatch" style="background:${pal.accent || '#e85324'}"></span>
      </div>
      <button style="padding:4px 8px;font-size:11px;" onclick="applyStylePack('${p.id}')">套用</button>`;
    host.appendChild(card);
  }
}

async function applyStylePack(packId) {
  setStatus(`Applying Style Pack '${packId}' & rebuilding...`);
  const res = await api("/api/apply-style-pack", { pack_id: packId });
  if (res.ok) {
    setStatus(`Style Pack '${packId}' applied & rebuilt!`, true);
    await loadState();
  } else {
    setStatus(`Style Pack failed: ${res.error}`);
  }
}

function selectSlide(num) {
  ACTIVE = num;
  const s = STATE.slides.find(x => x.slide === num);
  if (!s) return;
  renderSlideList();
  document.getElementById("slideCounter").textContent =
    `${String(num).padStart(2, "0")} / ${String(STATE.slides.length).padStart(2, "0")}`;
  document.getElementById("htmlInput").value = s.html;
  document.getElementById("notesInput").value = s.notes || "";
  document.getElementById("liveMeta").textContent = `${s.file} · bg_motion=${STATE.theme.bg_motion || "none"}`;
  document.getElementById("liveFrame").src = `/deck/web/index.html?slide=${num}&live=1&_t=${Date.now()}`;
  const refBox = document.getElementById("refBox");
  const refImg = document.getElementById("refImg");
  if (COMPARE && s.ref_url) {
    document.getElementById("refMeta").textContent = `s${num}`;
    refImg.src = s.ref_url;
    refBox.style.display = "flex";
  } else {
    refBox.style.display = "none";
  }
}

function stepSlide(delta) {
  if (!STATE || !STATE.slides.length) return;
  const next = Math.max(1, Math.min(STATE.slides.length, ACTIVE + delta));
  selectSlide(next);
}

function toggleCompare() {
  COMPARE = !COMPARE;
  document.getElementById("btnCompare").classList.toggle("active", COMPARE);
  selectSlide(ACTIVE);
}

function switchTab(id) {
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t.dataset.tab === id));
  document.querySelectorAll(".tab-body").forEach(b => b.classList.toggle("active", b.id === "tab-" + id));
  if (id === "diy") ensureDiyInit();
}

/* ==================== DIY Motion Studio (Live WebGL2 + WPS GIF Baker) ==================== */
let DIY_CAT = null;
let DIY_GL = null;
let DIY_PROG = null;
let DIY_UNIFORMS = {};
let DIY_PLAYING = true;
let DIY_PHASE = 0.0;
let DIY_RAF = null;
let DIY_LAST_TS = 0;
let DIY_COMPILE_TIMER = null;
let DIY_PAL_IDX = 0;

const CURATED_PALETTES = [
  { bg: "#F7F7F5", a: "#E5231B", b: "#2B5CFF", c: "#111318" },
  { bg: "#06080D", a: "#2997FF", b: "#7C3AED", c: "#38BDF8" },
  { bg: "#0B1220", a: "#FF6A1A", b: "#2B5CFF", c: "#FFE4B8" },
  { bg: "#F3F1EA", a: "#1C242E", b: "#5C6F7E", c: "#C83E2B" },
  { bg: "#0D1520", a: "#38BDF8", b: "#1E3A5F", c: "#F97316" },
  { bg: "#10131A", a: "#F2A922", b: "#E5231B", c: "#2B5CFF" },
];

function hexToVec3(hex) {
  let h = (hex || "#2B5CFF").replace("#", "");
  if (h.length === 3) h = h.split("").map(c => c + c).join("");
  const n = parseInt(h, 16);
  if (Number.isNaN(n)) return [0.17, 0.36, 1.0];
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

async function ensureDiyInit() {
  if (!DIY_CAT) {
    DIY_CAT = await api("/api/diy-catalog");
    populateDiySelects();
    initDiyWebGL();
    onDiyEngineChange();
  }
  if (!DIY_RAF) {
    DIY_LAST_TS = performance.now();
    DIY_RAF = requestAnimationFrame(diyRenderLoop);
  }
}

function populateDiySelects() {
  const engSel = document.getElementById("diyEngine");
  engSel.innerHTML = DIY_CAT.engines.map(e => `<option value="${e.id}">${e.name}</option>`).join("");
  engSel.value = "split-worlds";

  const wOpts = DIY_CAT.worlds.map(w => `<option value="${w.id}">${w.name}</option>`).join("");
  document.getElementById("diyWorldLeft").innerHTML = wOpts;
  document.getElementById("diyWorldRight").innerHTML = wOpts;
  document.getElementById("diyWorldLeft").value = "brutalist";
  document.getElementById("diyWorldRight").value = "alpine";

  document.getElementById("diyShape").innerHTML = DIY_CAT.shapes.map(s => `<option value="${s.id}">${s.name}</option>`).join("");
  document.getElementById("diyProp").innerHTML = DIY_CAT.props.map(p => `<option value="${p.id}">${p.name}</option>`).join("");
  document.getElementById("diyGlslStarter").innerHTML = Object.entries(DIY_CAT.glsl_starters)
    .map(([k, v]) => `<option value="${k}">${v.name}</option>`).join("");
}

function initDiyWebGL() {
  const canvas = document.getElementById("diyPreviewCanvas");
  DIY_GL = canvas.getContext("webgl2", { antialias: false, preserveDrawingBuffer: false });
  if (!DIY_GL) {
    showDiyErr("当前浏览器未启用 WebGL2，仍可直接点击烘焙由后台渲染 WPS 动图。");
    return;
  }
  const gl = DIY_GL;
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, -1,1, 1,-1, 1,1]), gl.STATIC_DRAW);
}

function showDiyErr(msg) {
  const el = document.getElementById("diyGlslErr");
  if (!msg) { el.style.display = "none"; el.textContent = ""; return; }
  el.style.display = "block";
  el.textContent = msg;
}

function compileDiyShader() {
  if (!DIY_GL || !DIY_CAT) return;
  const gl = DIY_GL;
  const eng = document.getElementById("diyEngine").value;
  let fs;
  if (eng === "custom-glsl") {
    const body = (document.getElementById("diyShaderCode").value || "").trim();
    fs = body.includes("void main(")
      ? DIY_CAT.glsl_header + "\n" + body
      : DIY_CAT.glsl_header + "\nvec3 renderScene() {\n" + body + "\n}\nvoid main() { fragColor = vec4(clamp(renderScene(), 0.0, 1.0), 1.0); }\n";
  } else {
    const body = DIY_CAT.engine_bodies[eng] || DIY_CAT.engine_bodies["swiss-orb"];
    fs = DIY_CAT.glsl_header + "\n" + body + "\nvoid main() { fragColor = vec4(clamp(renderScene(), 0.0, 1.0), 1.0); }\n";
  }
  const vsSrc = `#version 300 es\nin vec2 p; out vec2 uv;\nvoid main(){ uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }`;
  function mk(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(sh) || "Shader compile failed";
      gl.deleteShader(sh);
      throw new Error(log);
    }
    return sh;
  }
  try {
    const vs = mk(gl.VERTEX_SHADER, vsSrc);
    const fsh = mk(gl.FRAGMENT_SHADER, fs);
    const prog = gl.createProgram();
    gl.attachShader(prog, vs);
    gl.attachShader(prog, fsh);
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
    if (DIY_PROG) gl.deleteProgram(DIY_PROG);
    DIY_PROG = prog;
    gl.useProgram(prog);
    const loc = gl.getAttribLocation(prog, "p");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    DIY_UNIFORMS = {};
    for (const u of ["uRes","uPhase","uBg","uColA","uColB","uColC","uScale","uIntensity","uPos","uSplit","uModeA","uModeB"]) {
      DIY_UNIFORMS[u] = gl.getUniformLocation(prog, u);
    }
    showDiyErr("");
    document.getElementById("diyPreviewTag").textContent = `WebGL2 · ${eng}`;
  } catch (err) {
    showDiyErr("GLSL 错误: " + err.message);
  }
}

function setColorInput(id, hexId, val) {
  if (!val) return;
  document.getElementById(id).value = val;
  document.getElementById(hexId).textContent = val.toUpperCase();
}

function onDiyEngineChange() {
  if (!DIY_CAT) return;
  const engId = document.getElementById("diyEngine").value;
  const meta = DIY_CAT.engines.find(e => e.id === engId) || DIY_CAT.engines[0];
  document.getElementById("diyEngineDesc").textContent = meta.desc || "";
  const cset = new Set(meta.controls || []);
  const show = (id, on) => { document.getElementById(id).style.display = on ? "" : "none"; };
  show("diyWorldRow", cset.has("world_left"));
  show("diyShapeRow", cset.has("shape"));
  show("diyPropRow", cset.has("prop"));
  show("diyStarterRow", cset.has("glsl_starter"));
  show("diyCodeRow", cset.has("shader_code"));
  show("diyWrapBg", cset.has("bg_color"));
  show("diyWrapColA", cset.has("color_a"));
  show("diyWrapColB", cset.has("color_b"));
  show("diyWrapColC", cset.has("color_c"));
  show("diyWrapSplit", cset.has("split_x"));
  show("diyWrapPosX", cset.has("pos_x"));
  show("diyWrapPosY", cset.has("pos_y"));
  show("diyWrapScale", cset.has("scale"));
  show("diyWrapIntensity", cset.has("intensity"));

  const d = meta.defaults || {};
  setColorInput("diyBg", "diyBgHex", d.bg_color);
  setColorInput("diyColA", "diyColAHex", d.color_a);
  setColorInput("diyColB", "diyColBHex", d.color_b);
  setColorInput("diyColC", "diyColCHex", d.color_c);
  if (d.world_left) document.getElementById("diyWorldLeft").value = d.world_left;
  if (d.world_right) document.getElementById("diyWorldRight").value = d.world_right;
  if (d.shape) document.getElementById("diyShape").value = d.shape;
  if (d.prop) document.getElementById("diyProp").value = d.prop;
  if (d.split_x != null) document.getElementById("diySplit").value = d.split_x;
  if (d.pos_x != null) document.getElementById("diyPosX").value = d.pos_x;
  if (d.pos_y != null) document.getElementById("diyPosY").value = d.pos_y;
  if (d.scale != null) document.getElementById("diyScale").value = d.scale;
  if (d.intensity != null) document.getElementById("diyIntensity").value = d.intensity;
  if (d.glsl_starter) document.getElementById("diyGlslStarter").value = d.glsl_starter;
  if (d.shader_code) document.getElementById("diyShaderCode").value = d.shader_code;
  onDiyParamChange();
  compileDiyShader();
}

function onDiyStarterChange() {
  if (!DIY_CAT) return;
  const k = document.getElementById("diyGlslStarter").value;
  const st = DIY_CAT.glsl_starters[k];
  if (!st) return;
  setColorInput("diyBg", "diyBgHex", st.bg_color);
  setColorInput("diyColA", "diyColAHex", st.color_a);
  setColorInput("diyColB", "diyColBHex", st.color_b);
  setColorInput("diyColC", "diyColCHex", st.color_c);
  document.getElementById("diyPosX").value = st.pos_x;
  document.getElementById("diyPosY").value = st.pos_y;
  document.getElementById("diyScale").value = st.scale;
  document.getElementById("diyIntensity").value = st.intensity;
  document.getElementById("diyShaderCode").value = st.code;
  onDiyParamChange();
  compileDiyShader();
}

function onDiyParamChange() {
  document.getElementById("diyBgHex").textContent = document.getElementById("diyBg").value.toUpperCase();
  document.getElementById("diyColAHex").textContent = document.getElementById("diyColA").value.toUpperCase();
  document.getElementById("diyColBHex").textContent = document.getElementById("diyColB").value.toUpperCase();
  document.getElementById("diyColCHex").textContent = document.getElementById("diyColC").value.toUpperCase();
  document.getElementById("diySplitVal").textContent = Number(document.getElementById("diySplit").value).toFixed(2);
  document.getElementById("diyPosXVal").textContent = Number(document.getElementById("diyPosX").value).toFixed(2);
  document.getElementById("diyPosYVal").textContent = Number(document.getElementById("diyPosY").value).toFixed(2);
  document.getElementById("diyScaleVal").textContent = Number(document.getElementById("diyScale").value).toFixed(2);
  document.getElementById("diyIntensityVal").textContent = Number(document.getElementById("diyIntensity").value).toFixed(2);
}

function scheduleDiyShaderCompile() {
  clearTimeout(DIY_COMPILE_TIMER);
  DIY_COMPILE_TIMER = setTimeout(compileDiyShader, 260);
}

function toggleDiyPlay() {
  DIY_PLAYING = !DIY_PLAYING;
  document.getElementById("diyPlayBtn").textContent = DIY_PLAYING ? "暂停" : "播放";
}

function randomizeDiyPalette() {
  const pal = CURATED_PALETTES[DIY_PAL_IDX % CURATED_PALETTES.length];
  DIY_PAL_IDX += 1;
  setColorInput("diyBg", "diyBgHex", pal.bg);
  setColorInput("diyColA", "diyColAHex", pal.a);
  setColorInput("diyColB", "diyColBHex", pal.b);
  setColorInput("diyColC", "diyColCHex", pal.c);
  onDiyParamChange();
}

function collectDiySpec() {
  const [w, h, frames] = document.getElementById("diyQuality").value.split("x").map(Number);
  return {
    engine: document.getElementById("diyEngine").value,
    bg_color: document.getElementById("diyBg").value,
    color_a: document.getElementById("diyColA").value,
    color_b: document.getElementById("diyColB").value,
    color_c: document.getElementById("diyColC").value,
    world_left: document.getElementById("diyWorldLeft").value,
    world_right: document.getElementById("diyWorldRight").value,
    shape: document.getElementById("diyShape").value,
    prop: document.getElementById("diyProp").value,
    split_x: Number(document.getElementById("diySplit").value),
    pos_x: Number(document.getElementById("diyPosX").value),
    pos_y: Number(document.getElementById("diyPosY").value),
    scale: Number(document.getElementById("diyScale").value),
    intensity: Number(document.getElementById("diyIntensity").value),
    glsl_starter: document.getElementById("diyGlslStarter").value,
    shader_code: document.getElementById("diyShaderCode").value,
    width: w || 720,
    height: h || 405,
    frames: frames || 28,
    fps: 16,
    colors: 144,
  };
}

function diyRenderLoop(ts) {
  DIY_RAF = requestAnimationFrame(diyRenderLoop);
  const diyVisible = document.getElementById("tab-diy").classList.contains("active");
  if (!diyVisible || !DIY_GL || !DIY_PROG || !DIY_CAT) { DIY_LAST_TS = ts; return; }
  const dt = Math.min(0.08, (ts - DIY_LAST_TS) / 1000.0);
  DIY_LAST_TS = ts;
  if (DIY_PLAYING) DIY_PHASE = (DIY_PHASE + dt * 2.2) % (Math.PI * 2);

  const gl = DIY_GL;
  const spec = collectDiySpec();
  const U = DIY_UNIFORMS;
  gl.viewport(0, 0, gl.canvas.width, gl.canvas.height);
  gl.useProgram(DIY_PROG);
  if (U.uRes) gl.uniform2f(U.uRes, gl.canvas.width, gl.canvas.height);
  if (U.uPhase) gl.uniform1f(U.uPhase, DIY_PHASE);
  if (U.uBg) gl.uniform3fv(U.uBg, hexToVec3(spec.bg_color));
  if (U.uColA) gl.uniform3fv(U.uColA, hexToVec3(spec.color_a));
  if (U.uColB) gl.uniform3fv(U.uColB, hexToVec3(spec.color_b));
  if (U.uColC) gl.uniform3fv(U.uColC, hexToVec3(spec.color_c));
  if (U.uScale) gl.uniform1f(U.uScale, spec.scale);
  if (U.uIntensity) gl.uniform1f(U.uIntensity, spec.intensity);
  if (U.uPos) gl.uniform2f(U.uPos, spec.pos_x, spec.pos_y);
  if (U.uSplit) gl.uniform1f(U.uSplit, spec.split_x);
  let modeA = 0, modeB = 1;
  if (spec.engine === "split-worlds") {
    modeA = Math.max(0, DIY_CAT.worlds.findIndex(w => w.id === spec.world_left));
    modeB = Math.max(0, DIY_CAT.worlds.findIndex(w => w.id === spec.world_right));
  } else if (spec.engine === "swiss-orb") {
    modeA = Math.max(0, DIY_CAT.shapes.findIndex(s => s.id === spec.shape));
  } else if (spec.engine === "sunset-ocean") {
    modeA = Math.max(0, DIY_CAT.props.findIndex(p => p.id === spec.prop));
  }
  if (U.uModeA) gl.uniform1i(U.uModeA, modeA);
  if (U.uModeB) gl.uniform1i(U.uModeB, modeB);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
}

async function bakeDiyMotion(alsoExportPptx) {
  const spec = collectDiySpec();
  const transition = document.getElementById("diyTransition").value;
  const btn = document.getElementById("btnBakeApply");
  btn.disabled = true;
  setStatus(`正在烘焙第 ${ACTIVE} 页 WPS 通用动态 GIF (${spec.engine}, ${spec.width}×${spec.height}, ${spec.frames} 帧)...`);
  try {
    const res = await api("/api/bake-diy-motion", {
      slide: ACTIVE,
      spec,
      apply_to_slide: true,
      transition: transition || null,
      also_export_pptx: !!alsoExportPptx,
    });
    if (res.ok) {
      let msg = `已烘焙并应用到 S${ACTIVE}: ${res.gif_rel} (${(res.bytes / 1024).toFixed(0)} KB, ${res.frames}帧 · ${res.renderer})`;
      if (res.pptx_out) msg += `\n已同步导出 WPS PPTX -> ${res.pptx_out}`;
      setStatus(msg, true);
      await loadState();
    } else {
      setStatus("烘焙失败: " + (res.error || "unknown error"));
    }
  } finally {
    btn.disabled = false;
  }
}

async function saveAndRebuild() {
  setStatus("Saving slide & rebuilding HTML...");
  const res = await api("/api/save-slide", {
    slide: ACTIVE,
    html: document.getElementById("htmlInput").value,
    notes: document.getElementById("notesInput").value,
  });
  if (res.ok) {
    setStatus("Saved & rebuilt web/index.html", true);
    await loadState();
  } else {
    setStatus("Error: " + (res.error || "failed"));
  }
}

async function saveTheme() {
  setStatus("Updating theme & rebuilding...");
  const res = await api("/api/save-theme", {
    bg_motion: document.getElementById("bgMotionSelect").value,
    motion: document.getElementById("motionSelect").value,
    font_style: document.getElementById("fontSelect").value,
  });
  if (res.ok) {
    setStatus("Theme updated & HTML rebuilt", true);
    await loadState();
  } else {
    setStatus("Theme error: " + (res.error || "failed"));
  }
}

async function generateMotionVideo() {
  const preset = document.getElementById("bgMotionSelect").value;
  const chosen = preset === "none" ? "titanium-sheen" : preset;
  setStatus(`Generating seamless looping .mp4 (${chosen})...`);
  const res = await api("/api/generate-motion-bg", { preset: chosen });
  setStatus(res.ok ? `Loop MP4 saved -> ${res.mp4}` : `Motion video failed: ${res.error}`, !!res.ok);
}

async function exportPptx() {
  setStatus("Compiling native .pptx (with speaker notes)...");
  const res = await api("/api/export-pptx", {});
  setStatus(res.ok ? `PPTX exported -> ${res.out}` : `PPTX failed: ${res.error}`, !!res.ok);
}

async function exportPdf() {
  setStatus("Exporting PDF via LibreOffice...");
  const res = await api("/api/export-pdf", {});
  setStatus(res.ok ? `PDF exported -> ${res.out}` : `PDF failed: ${res.error}`, !!res.ok);
}

async function runVerify() {
  setStatus("Running headless Chromium visual verification...");
  const res = await api("/api/verify-html", {});
  setStatus(res.ok ? "HTML visual verification PASSED!" : `Verify issues: ${res.error}`, !!res.ok);
}

async function runStoryGate() {
  setStatus("Running Storyline & PPTEval mechanical quality gate...");
  const res = await api("/api/story-gate", {});
  const box = document.getElementById("storyGateBox");
  if (!res.ok) {
    setStatus("Story gate error: " + (res.error || "failed"));
    return;
  }
  const ev = res.ppteval || {};
  const badge = res.passed ? '<span style="color:#22C55E;font-weight:600;">PASSED</span>' : '<span style="color:#F59E0B;font-weight:600;">NEEDS REVISION</span>';
  const ghost = (res.ghost_deck || []).map(l => `<div style="color:var(--muted);">${l}</div>`).join("");
  const warns = [...(res.issues || []), ...(res.warnings || [])].map(w => `<div style="color:#FCA5A5;margin-top:4px;">• ${w}</div>`).join("");
  box.style.display = "block";
  box.innerHTML = `<div style="display:flex;justify-content:space-between;margin-bottom:6px;"><strong>PPTEval ${ev.overall}/100</strong>${badge}</div><div style="font-family:var(--mono);font-size:11px;color:var(--muted);margin-bottom:8px;">Content ${ev.content} · Design ${ev.design} · Coherence ${ev.coherence}</div><div style="font-size:11px;margin-bottom:4px;color:var(--ink);">Ghost Deck 标题流：</div>${ghost}${warns}`;
  setStatus(`PPTEval: ${ev.overall}/100 (${res.passed ? "PASSED" : "NEEDS REVISION"})`, !!res.passed);
}

window.addEventListener("keydown", e => {
  if (document.activeElement.tagName === "TEXTAREA" || document.activeElement.tagName === "INPUT") return;
  if (e.key === "ArrowLeft") stepSlide(-1);
  if (e.key === "ArrowRight") stepSlide(1);
});

loadState();
</script>
</body>
</html>
"""


def make_handler(deck_dir: Path, csrf_token: str):
    deck_root = deck_dir.resolve()

    class WorkbenchHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            pass

        def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict[str, Any]:
            if self.headers.get("X-CSRF-Token") != csrf_token:
                raise PermissionError("Invalid CSRF token")
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(min(length, 5 * 1024 * 1024))
            return json.loads(raw.decode("utf-8") or "{}")

        def do_GET(self) -> None:
            parsed = urllib.parse.urlsplit(self.path)
            path = parsed.path
            if path in ("/", "/index.html"):
                body = WORKBENCH_HTML.replace("__CSRF_TOKEN__", csrf_token).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/api/state":
                self._send_json(inspect_deck_state(deck_root))
                return
            if path == "/api/diy-catalog":
                if DIY_MOTION_SCRIPT.is_file():
                    env = dict(os.environ, PYTHONIOENCODING="utf-8")
                    proc = subprocess.run(
                        [sys.executable, str(DIY_MOTION_SCRIPT), "--catalog"],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        env=env,
                        timeout=15,
                    )
                    if proc.returncode == 0:
                        self._send_json(json.loads(proc.stdout))
                        return
                self._send_json({"ok": False, "error": "diy_motion_studio.py unavailable"}, 500)
                return
            if path.startswith("/deck/"):
                rel = urllib.parse.unquote(path[len("/deck/") :])
                target = (deck_root / rel).resolve()
                if not str(target).startswith(str(deck_root)) or not target.is_file():
                    self.send_error(HTTPStatus.NOT_FOUND)
                    return
                ctype, _ = mimetypes.guess_type(str(target))
                data = target.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            try:
                data = self._read_json()
            except PermissionError as exc:
                self._send_json({"ok": False, "error": str(exc)}, 403)
                return
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, 400)
                return

            path = urllib.parse.urlsplit(self.path).path
            if path == "/api/save-slide":
                slide_num = int(data.get("slide", 0))
                html_text = str(data.get("html", ""))
                notes_text = str(data.get("notes", ""))
                slide_path = deck_root / "web" / "slides" / f"s{slide_num:02d}.html"
                if not slide_path.is_file():
                    slide_path = deck_root / "web" / "slides" / f"s{slide_num}.html"
                slide_path.parent.mkdir(parents=True, exist_ok=True)
                slide_path.write_text(html_text, encoding="utf-8")
                notes_path = deck_root / "notes" / "speaker-notes.md"
                notes_map = parse_notes_md(notes_path)
                notes_map[slide_num] = notes_text
                write_notes_md(notes_path, notes_map)
                ok, out = rebuild_deck_html(deck_root)
                self._send_json({"ok": ok, "output": out, "error": None if ok else out})
                return

            if path == "/api/save-theme":
                theme_path = deck_root / "web" / "theme.json"
                theme = json.loads(theme_path.read_text(encoding="utf-8")) if theme_path.is_file() else {}
                for key in ("bg_motion", "bg_video", "motion", "font_style", "bg", "ink", "accent"):
                    if key in data and data[key] is not None:
                        theme[key] = data[key]
                theme_path.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                ok, out = rebuild_deck_html(deck_root)
                self._send_json({"ok": ok, "output": out, "error": None if ok else out})
                return

            if path == "/api/generate-motion-bg":
                preset = str(data.get("preset") or "titanium-sheen")
                out_mp4 = deck_root / "assets" / "plates" / f"bg-{preset}.mp4"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(MOTION_BG_SCRIPT),
                        "--preset",
                        preset,
                        "--out",
                        str(out_mp4),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                if proc.returncode == 0:
                    payload = json.loads(proc.stdout)
                    self._send_json({"ok": True, "mp4": payload.get("mp4"), "poster": payload.get("poster")})
                else:
                    self._send_json({"ok": False, "error": (proc.stderr or proc.stdout)[-400:]})
                return

            if path == "/api/bake-diy-motion":
                if not DIY_MOTION_SCRIPT.is_file():
                    self._send_json({"ok": False, "error": "diy_motion_studio.py not found"}, 500)
                    return
                slide_num = max(1, int(data.get("slide") or 1))
                spec = data.get("spec") or {}
                apply_to_slide = bool(data.get("apply_to_slide", True))
                transition = data.get("transition") or None
                also_export_pptx = bool(data.get("also_export_pptx", False))

                eng_slug = re.sub(r"[^a-z0-9_-]+", "-", str(spec.get("engine") or "custom").lower()).strip("-") or "custom"
                motion_dir = deck_root / "assets" / "motion"
                motion_dir.mkdir(parents=True, exist_ok=True)
                gif_name = f"diy_s{slide_num:02d}_{eng_slug}.gif"
                out_gif = motion_dir / gif_name
                recipe_path = motion_dir / f"diy_s{slide_num:02d}_{eng_slug}.diy.json"
                recipe_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")

                env = dict(os.environ, PYTHONIOENCODING="utf-8")
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(DIY_MOTION_SCRIPT),
                        "--spec",
                        str(recipe_path),
                        "--out",
                        str(out_gif),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=env,
                    timeout=180,
                )
                if proc.returncode != 0:
                    err_txt = (proc.stderr or proc.stdout or "bake failed").strip()
                    try:
                        err_obj = json.loads(proc.stdout)
                        err_txt = err_obj.get("error") or err_txt
                    except Exception:
                        pass
                    self._send_json({"ok": False, "error": err_txt[-500:]})
                    return

                bake_info = json.loads(proc.stdout)
                gif_rel = f"../assets/motion/{gif_name}"
                if apply_to_slide:
                    slide_path = deck_root / "web" / "slides" / f"s{slide_num:02d}.html"
                    if not slide_path.is_file():
                        slide_path = deck_root / "web" / "slides" / f"s{slide_num}.html"
                    if slide_path.is_file():
                        raw_html = slide_path.read_text(encoding="utf-8", errors="replace")
                        updates: dict[str, Any] = {"bg_image": gif_rel}
                        if spec.get("bg_color"):
                            updates["bg"] = str(spec["bg_color"])
                        if transition:
                            updates["transition"] = str(transition)
                        slide_path.write_text(patch_slide_frontmatter(raw_html, slide_num, updates), encoding="utf-8")
                    ok_rb, rb_msg = rebuild_deck_html(deck_root)
                    if not ok_rb:
                        self._send_json({"ok": False, "error": f"GIF baked, but deck rebuild failed: {rb_msg}"})
                        return

                pptx_out = None
                if also_export_pptx:
                    ok_p, msg_p, pptx_out = compile_deck_pptx(deck_root)
                    if not ok_p:
                        self._send_json({"ok": False, "error": f"GIF applied, but PPTX export failed: {msg_p}"})
                        return

                self._send_json(
                    {
                        "ok": True,
                        "gif_rel": gif_rel,
                        "gif_url": f"/deck/assets/motion/{gif_name}",
                        "recipe": str(recipe_path),
                        "bytes": bake_info.get("bytes", 0),
                        "frames": bake_info.get("frames", 0),
                        "engine": bake_info.get("engine", eng_slug),
                        "renderer": bake_info.get("renderer", "webgl2"),
                        "applied": apply_to_slide,
                        "pptx_out": pptx_out,
                    }
                )
                return

            if path == "/api/export-pptx":
                ok, out, pptx_out = compile_deck_pptx(deck_root)
                self._send_json({"ok": ok, "out": pptx_out, "error": None if ok else out})
                return

            if path == "/api/export-pdf":
                ok, out, pdf_out = export_deck_pdf(deck_root)
                self._send_json({"ok": ok, "out": pdf_out, "error": None if ok else out})
                return

            if path == "/api/apply-style-pack":
                pack_id = str(data.get("pack_id") or "").strip()
                if not pack_id or not STYLE_PACK_SCRIPT.is_file():
                    self._send_json({"ok": False, "error": "Missing pack_id or style_pack.py"}, 400)
                    return
                env = dict(os.environ, PYTHONIOENCODING="utf-8")
                proc = subprocess.run(
                    [sys.executable, str(STYLE_PACK_SCRIPT), "apply", pack_id, "--deck", str(deck_root), "--json"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=env,
                    timeout=30,
                )
                if proc.returncode != 0:
                    self._send_json({"ok": False, "error": (proc.stderr or proc.stdout)[-400:]})
                    return
                ok, out = rebuild_deck_html(deck_root)
                self._send_json({"ok": ok, "output": out, "error": None if ok else out})
                return

            if path == "/api/story-gate":
                if not STORY_GATE_SCRIPT.is_file():
                    self._send_json({"ok": False, "error": "story_gate.py not found"}, 500)
                    return
                env = dict(os.environ, PYTHONIOENCODING="utf-8")
                proc = subprocess.run(
                    [sys.executable, str(STORY_GATE_SCRIPT), str(deck_root), "--json"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=env,
                    timeout=30,
                )
                try:
                    self._send_json(json.loads(proc.stdout))
                except Exception:
                    self._send_json({"ok": False, "error": (proc.stderr or proc.stdout)[-400:]})
                return

            if path == "/api/verify-html":
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(VERIFY_DECK),
                        "--html",
                        str(deck_root / "web" / "index.html"),
                        "--ref-dir",
                        str(deck_root / "assets" / "reference"),
                        "--out-dir",
                        str(deck_root / "verify"),
                        "--skip-pptx",
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
                ok = proc.returncode == 0
                self._send_json({"ok": ok, "error": None if ok else (proc.stderr or proc.stdout)[-400:]})
                return

            self._send_json({"ok": False, "error": "Unknown API endpoint"}, 404)

    return WorkbenchHandler


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch local Studio Workbench for an agy-oil-slide deck.")
    parser.add_argument("deck", help="Path to deck directory (containing web/slides & web/theme.json)")
    parser.add_argument("--port", type=int, default=0, help="Localhost port (0 = auto-assign free port)")
    parser.add_argument("--no-open", action="store_true", help="Do not open browser automatically")
    args = parser.parse_args()

    deck_dir = Path(args.deck).expanduser().resolve()
    if not deck_dir.is_dir():
        raise SystemExit(f"Deck directory not found: {deck_dir}")

    token = secrets.token_urlsafe(24)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(deck_dir, token))
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"
    print(f"Oil Slide Studio Workbench running at {url}")
    print("Press Ctrl+C to stop.")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
