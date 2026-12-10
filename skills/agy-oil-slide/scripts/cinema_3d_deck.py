#!/usr/bin/env python3
"""Interactive 60fps Single-File 3D Cinema Presentation Engine for agy-oil-slide v3.0.0.

Inspired by *The Last Boring Slide*: compiles a structured JSON deck spec into a
100% self-contained, zero-CDN, offline-ready single HTML presentation where every act
runs a domain-matched real-time 60fps WebGL2 / 3D Canvas physical simulation with:

  - Multi-beat in-scene narrative progression (Space / Right Arrow advances beats!)
  - 9 domain-customizable real-time 3D visual worlds:
      1. boring-shatter-chamber : Fake "boring traditional slide" -> cobalt select-box
                                  3D glass/paper fracture shatter -> glowing 3D reactor chamber
      2. optical-tower          : 3D perspective monolithic data towers rising from obsidian floor
      3. retort-flow-3d         : 3D cutaway multi-zone fluid/thermal particle simulator
                                  (Beat 0 turbulent high-speed jet -> Beat 1 calmed laminar flow)
      4. split-worlds-drag      : Live mouse/touch draggable split-screen curtain comparing
                                  two simultaneous 60fps 3D physical worlds (Before vs After!)
      5. mesh-constellation     : Rotating 3D tetrahedral mesh + 6-layer glowing physics nodes
      6. radial-flux-eds        : Live 3D radial thermal-flux disc heatmap + spectral staircase
      7. scaleup-cascade        : 3D geometric industrial scale-up wireframe + connected roadmap
      8. holo-software-stage    : Perspective titanium grid + WWDC macOS window frames & budget
      9. titanium-eclipse-finale: Real-time 60fps WebGL2 GLSL mouse-parallax eclipse horizon
  - Bespoke physical scene transitions (portal-in, tear, fold, wash, slam, daybreak, fade)
  - Full presenter chrome: N (notes + timer), O (overview grid), B (Q&A Backup Armor drawer),
    F (fullscreen), H (shortcuts help), idle cursor auto-hide, and base64-inlined local images.

Usage:
    python scripts/cinema_3d_deck.py --spec deck_spec.json --out presentation_3d.html [--assets-dir ./assets]
    python scripts/cinema_3d_deck.py --demo --out demo_3d_cinema.html
"""
from __future__ import annotations

import argparse
import base64
import html as html_lib
import io
import json
import mimetypes
import sys
from pathlib import Path
from typing import Any

from PIL import Image

SCENE_TYPES = (
    "boring-shatter-chamber",
    "optical-tower",
    "retort-flow-3d",
    "split-worlds-drag",
    "mesh-constellation",
    "radial-flux-eds",
    "scaleup-cascade",
    "holo-software-stage",
    "titanium-eclipse-finale",
)


def _encode_image_data_uri(img_path: Path, *, max_width: int = 1600, jpeg_quality: int = 88) -> str:
    """Inline a local figure/screenshot as a compact crisp data URI for 100% offline playback."""
    if not img_path.is_file():
        return ""
    try:
        with Image.open(img_path) as im:
            w, h = im.size
            if w > max_width:
                nh = max(1, int(round(h * (max_width / float(w)))))
                im = im.resize((max_width, nh), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            # Keep crisp PNG for screenshots/scientific plots with flat colors if small, else high-quality WebP/PNG
            if im.mode in ("RGBA", "LA") or (im.width * im.height <= 1_600_000):
                im.save(buf, format="PNG", optimize=True)
                mime = "image/png"
            else:
                im.convert("RGB").save(buf, format="JPEG", quality=jpeg_quality, optimize=True)
                mime = "image/jpeg"
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:{mime};base64,{b64}"
    except Exception:
        mime = mimetypes.guess_type(str(img_path))[0] or "image/png"
        b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"


def _resolve_spec_images(obj: Any, base_dir: Path | None) -> Any:
    """Recursively inline any `image_path` fields into `image_uri` data URIs."""
    if isinstance(obj, list):
        return [_resolve_spec_images(x, base_dir) for x in obj]
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in ("image_path", "hero_image_path", "bg_image_path") and isinstance(v, str) and v.strip():
                p = Path(v)
                if not p.is_absolute() and base_dir is not None:
                    p = (base_dir / p).resolve()
                uri = _encode_image_data_uri(p, max_width=1920)
                if uri:
                    uri_key = k.replace("_path", "_uri")
                    out[uri_key] = uri
            else:
                out[k] = _resolve_spec_images(v, base_dir)
        return out
    return obj


def build_demo_spec() -> dict[str, Any]:
    """Return a clean zero-PII science/engineering demo spec showcasing all 9 3D worlds."""
    return {
        "title": "Thermal-Fluid Digital Twin — 3D Interactive Cinema Deck",
        "brand": "SCIENTIFIC KEYNOTE · 3D CINEMA ENGINE",
        "lang": "zh-CN",
        "palette": {
            "primary": "#2997FF",
            "hot": "#FF6B2B",
            "danger": "#E8453C",
            "success": "#30D158",
            "cyan": "#64D2FF",
        },
        "scenes": [
            {
                "id": "opening",
                "title": "开场破框：真空热力场数字孪生",
                "chapter": "01 / 序幕",
                "scene_type": "boring-shatter-chamber",
                "transition": "portal-in",
                "boring_mock": {
                    "header": "年度科研项目汇报",
                    "title": "关于多物理场建模与优化的初步报告",
                    "bullets": [
                        "一、研究背景与国内外现状概述",
                        "二、数值模拟方法与边界条件设定",
                        "三、初步结果对比与后续工作计划",
                        "四、致谢与参考文献列表",
                    ],
                    "footer": "汇报人：项目组  |  日期：2027",
                },
                "beats": [
                    {"mode": "boring", "notes": "故意停留 2 秒展示传统枯燥模板，随后按下空格撕裂画面进入 3D 反应腔。"},
                    {
                        "mode": "hero",
                        "eyebrow": "INTERACTIVE 3D SCIENTIFIC KEYNOTE · LIVE PHYSICS",
                        "headline": "多物理场耦合数字孪生<br>三维热力流场实时可视化",
                        "sub": "告别静态套娃卡片：以 60fps 实时物理场仿真直击工程瓶颈与核心跃迁。",
                        "kpis": [
                            {"label": "跨工况实测 MAE", "value": "2.38 pp", "sub": "误差压降 81.7%", "color": "#E8453C"},
                            {"label": "核心收得率跃升", "value": "85.62%", "sub": "0.00% 超温返熔", "color": "#2997FF"},
                            {"label": "耦合网格单元", "value": "97,504", "sub": "ASME 三档收敛", "color": "#30D158"},
                        ],
                        "meta": "按 → / Space 推进节拍  ·  按 N 备注  ·  按 O 总览  ·  按 B 专家备答",
                        "notes": "破框进入实时 3D 旋转真空反应腔，一句话亮出三大核心数据指标。",
                    },
                ],
            },
            {
                "id": "tower",
                "title": "瓶颈跃升：从传统工艺到优化方案",
                "chapter": "02 / 痛点与跃迁",
                "scene_type": "optical-tower",
                "transition": "portal-in",
                "bars": [
                    {"label": "传统工艺 A", "value": 48.0, "highlight": False},
                    {"label": "传统工艺 B", "value": 60.0, "highlight": False},
                    {"label": "基准算例 #1", "value": 52.2, "highlight": False},
                    {"label": "旧构型 #2", "value": 72.7, "highlight": False},
                    {"label": "优化新构型", "value": 85.6, "highlight": True},
                ],
                "beats": [
                    {
                        "headline": "传统工艺受限在 60% 以下，放大试验频现反常波动。",
                        "sub": "低矮基准柱体清晰暴露工艺瓶颈与高速射流损耗。",
                        "reveal_hero": False,
                        "notes": "先展示传统工艺和基准试验的局限，引出为什么必须建立三维耦合模型。",
                    },
                    {
                        "headline": "分级流道与热桥截断协同，推动核心收得率跃升至 85.6%。",
                        "sub": "单柱光学聚焦：一眼锁定跨工艺代差。",
                        "reveal_hero": True,
                        "notes": "按下空格抬升主光塔，突出优化方案的代差优势。",
                    },
                ],
            },
            {
                "id": "retort",
                "title": "实时流场：高速射流 vs 均流层流",
                "chapter": "03 / 机理仿真",
                "scene_type": "retort-flow-3d",
                "transition": "fold",
                "zones": [
                    {"name": "加热反应段", "span": "750 mm", "detail": "1120℃ 产气"},
                    {"name": "分级挡板段", "span": "280 mm", "detail": "错孔 + 隔热环"},
                    {"name": "水冷冷凝段", "span": "660 mm", "detail": "定向结晶捕集"},
                ],
                "beats": [
                    {
                        "flow_mode": "jet",
                        "headline": "紧孔结构诱发 197 m/s 贴顶高速射流与 513.7℃ 过热返熔。",
                        "sub": "观察实时粒子轨迹：顶部高速红热气束直接穿透冷凝区导致逸散。",
                        "badge": "优化前 · 197 m/s 贴顶射流",
                        "badge_color": "#E8453C",
                        "notes": "Beat 0 展示优化前的贴顶高速射流跑料现象。",
                    },
                    {
                        "flow_mode": "laminar",
                        "headline": "24.4% 上密下疏双板 + 隔热环：流速直降 75.2% 化作全周层流。",
                        "sub": "流速压降至 48.9 m/s（Ma=0.086），壁温回落 399.8℃ 实现 0.00% 零返熔。",
                        "badge": "优化后 · 48.9 m/s 零返熔层流",
                        "badge_color": "#2997FF",
                        "notes": "Beat 1 实时切换为平稳的蓝色全周层流结晶状态。",
                    },
                ],
            },
            {
                "id": "split",
                "title": "可拖拽双世界：优化前 vs 优化后",
                "chapter": "04 / 核心交互对比",
                "scene_type": "split-worlds-drag",
                "transition": "tear",
                "left_world": {
                    "tag": "BEFORE · 旧构型过热跑料",
                    "headline": "513.7 ℃ 过热返熔",
                    "metrics": ["孔口峰值流速 197.0 m/s", "液相返熔死区 6.84%", "致密结晶占比 54.7%"],
                },
                "right_world": {
                    "tag": "AFTER · 新构型零返熔跃迁",
                    "headline": "399.8 ℃ 全周零返熔",
                    "metrics": ["孔口峰值流速 48.9 m/s (-75.2%)", "液相返熔率 0.00%", "致密结晶跃升 70.5% (+15.8 pp)"],
                },
                "beats": [
                    {
                        "headline": "现场左右拖动分割线，直观对比两种热力物理世界。",
                        "sub": "鼠标按住中央发光滑块任意左右拖拽（支持触控与键盘 [ / ] 微调）。",
                        "notes": "现场拖动分割线，让评委直观看到红热返熔世界与蓝冷零返熔世界的反差。",
                    },
                ],
            },
            {
                "id": "finale",
                "title": "尾声：数字孪生赋能绿色工业放大",
                "chapter": "05 / 结语",
                "scene_type": "titanium-eclipse-finale",
                "transition": "daybreak",
                "beats": [
                    {
                        "eyebrow": "DIGITAL TWIN × GREEN ENGINEERING",
                        "headline": "以多物理场数字孪生<br>赋能工业清洁放大。",
                        "sub": "感谢各位专家聆听，恳请批评指正！",
                        "kpis": [
                            {"label": "误差压缩", "value": "81.7%", "sub": "MAE 2.38 pp", "color": "#E8453C"},
                            {"label": "返熔比例", "value": "0.00%", "sub": "收得率 85.62%", "color": "#2997FF"},
                            {"label": "工业放大", "value": "50 kg", "sub": "多目标帕累托寻优", "color": "#30D158"},
                        ],
                        "footer_left": "3D 实时交互演示引擎 · agy-oil-slide v3.0",
                        "footer_right": "按 B 键可随时呼出专家 Q&A 备答装甲",
                        "notes": "收尾致谢并提示专家可随时调阅备答页。",
                    }
                ],
            },
        ],
        "backups": [
            {
                "id": "B1",
                "title": "备答一：核心控制方程与 ASME 三档网格验证",
                "cards": [
                    {"title": "多物理场守恒边界", "body": "能量守恒偏差 < 0.76%，质量闭合 100.24%–104.78%，全残差 < 10⁻⁴。"},
                    {"title": "ASME V&V 20 网格加密", "body": "粗 42,406 → 基准 97,504 (r₃₂=1.32) → 细 244,296 (r₂₁=1.36)。"},
                ],
            }
        ],
    }


HTML_TEMPLATE = r"""<!doctype html>
<html lang="__LANG__">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
<title>__TITLE__</title>
<style>
:root {
  --bg: #000000;
  --ink: #F5F5F7;
  --muted: #A1A1A6;
  --primary: __PRIMARY__;
  --hot: __HOT__;
  --danger: __DANGER__;
  --success: __SUCCESS__;
  --cyan: __CYAN__;
  --panel: rgba(12, 15, 22, 0.90);
  --font-display: "PingFang SC", "Microsoft YaHei", "SF Pro Display", "Segoe UI", system-ui, sans-serif;
  --font-mono: "SF Mono", "JetBrains Mono", "Consolas", ui-monospace, monospace;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; width: 100%; height: 100%;
  overflow: hidden; background: #000; color: var(--ink);
  font-family: var(--font-display);
  -webkit-font-smoothing: antialiased;
  user-select: none;
}
body.idle { cursor: none; }

/* Full-bleed live 60fps 3D / WebGL2 canvas layers */
#gl-bg, #fx-canvas {
  position: fixed; inset: 0; width: 100%; height: 100%; display: block;
}
#gl-bg { z-index: 1; }
#fx-canvas { z-index: 2; }

/* Crisp editorial typography & interactive overlay stage (scaled cleanly to viewport) */
#stage-overlay {
  position: fixed; inset: 0; z-index: 5; pointer-events: none;
  display: flex; align-items: center; justify-content: center;
}
#slide-viewport {
  position: relative; width: 1920px; height: 1080px;
  flex: none; flex-shrink: 0; min-width: 1920px; min-height: 1080px;
  transform-origin: center center;
  pointer-events: none;
  overflow: hidden;
}
#slide-viewport .interactive { pointer-events: auto; }
.hero-photo-layer {
  position: fixed; inset: -24px; z-index: 1; background-size: cover; background-position: center;
  pointer-events: none; opacity: 0; transition: opacity 0.4s ease, transform 0.12s ease-out;
}

/* Physical transition curtain */
#transition-fx {
  position: fixed; inset: 0; z-index: 18; pointer-events: none; opacity: 0;
  background: #000;
}

/* Whisper-quiet HUD chrome */
#hud-bar {
  position: fixed; left: 28px; right: 28px; bottom: 18px; z-index: 20;
  display: flex; align-items: center; justify-content: space-between;
  font-family: var(--font-mono); font-size: 12.5px; color: rgba(245,245,247,0.58);
  pointer-events: none; transition: opacity 0.35s ease;
}
body.idle #hud-bar { opacity: 0.12; }
#hud-bar.light-hud { color: #334155; }
#hud-bar.light-hud #hud-counter {
  background: rgba(255,255,255,0.88); color: #0F172A; padding: 3px 10px;
  border-radius: 999px; border: 1px solid #CBD5E1;
}
.hud-left, .hud-right { display: flex; align-items: center; gap: 12px; pointer-events: auto; }
.hud-btn {
  background: rgba(15, 20, 30, 0.72); border: 1px solid rgba(255,255,255,0.16);
  color: #E2E8F0; border-radius: 999px; padding: 5px 12px;
  font-family: var(--font-mono); font-size: 12px; cursor: pointer;
  backdrop-filter: blur(8px); transition: all 0.2s ease;
}
.hud-btn:hover { background: var(--primary); border-color: var(--primary); color: #fff; }
.hud-btn.accent { border-color: rgba(41,151,255,0.55); color: #64D2FF; }
.hud-progress {
  width: 140px; height: 3px; background: rgba(255,255,255,0.16); border-radius: 2px; overflow: hidden;
}
.hud-progress > i {
  display: block; height: 100%; width: 0%; background: var(--primary); transition: width 0.35s ease;
}

/* Fake boring traditional PPT slide (Act 1 Beat 0) */
.boring-slide {
  position: absolute; inset: 0; background: #FFFFFF; color: #1E293B;
  font-family: "SimSun", "Songti SC", "Microsoft YaHei", serif;
  padding: 96px 136px; transition: opacity 0.25s ease;
}
.boring-slide .b-top {
  border-bottom: 5px solid #B91C1C; padding-bottom: 22px;
  display: flex; justify-content: space-between; align-items: baseline;
  color: #64748B; font-size: 24px;
}
.boring-slide h1 {
  margin: 68px 0 36px 0; font-size: 62px; font-weight: 700; color: #0F172A; line-height: 1.3;
}
.boring-slide ul {
  margin: 0; padding-left: 44px; font-size: 34px; line-height: 2.15; color: #334155;
}
.boring-slide .b-foot {
  position: absolute; left: 136px; right: 136px; bottom: 72px;
  border-top: 2px solid #CBD5E1; padding-top: 20px;
  display: flex; justify-content: space-between; font-size: 24px; color: #64748B;
}
.boring-hint {
  position: absolute; right: 136px; bottom: 136px;
  font-family: var(--font-mono); font-size: 16px; color: #94A3B8;
  animation: pulseHint 2.2s infinite ease-in-out;
}
@keyframes pulseHint { 0%,100% { opacity: 0.45; } 50% { opacity: 0.95; } }

/* Cobalt Figma/Keynote selection box snapping before shatter */
.select-box-snap {
  position: absolute; left: 92px; top: 72px; width: 1736px; height: 936px;
  border: 3px solid #2B5CFF; pointer-events: none; opacity: 0;
  box-shadow: 0 0 0 1px rgba(43,92,255,0.35), 0 0 42px rgba(43,92,255,0.28);
}
.select-box-snap .handle {
  position: absolute; width: 14px; height: 14px; background: #fff; border: 3px solid #2B5CFF;
}

/* Editorial typography tokens */
.c-top {
  position: absolute; left: 84px; right: 84px; top: 38px;
  display: flex; justify-content: space-between; align-items: center;
  font-family: var(--font-mono); font-size: 13.5px; letter-spacing: 0.1em; color: #8E8E93;
}
.c-top .brand { color: var(--primary); font-weight: 600; }
.c-headline {
  position: absolute; left: 84px; right: 84px; top: 76px; margin: 0;
  font-size: 44px; font-weight: 600; line-height: 1.18; letter-spacing: -0.025em; color: #FFFFFF;
  text-shadow: 0 4px 28px rgba(0,0,0,0.65);
}
.c-sub {
  position: absolute; left: 84px; right: 120px; top: 140px; margin: 0;
  font-size: 20px; font-weight: 400; line-height: 1.48; color: #C7C7CC;
  text-shadow: 0 2px 18px rgba(0,0,0,0.7);
}
.c-kpis {
  position: absolute; display: flex; border-top: 1px solid rgba(255,255,255,0.18); padding-top: 20px;
}
.c-kpi {
  flex: 1; padding: 0 24px 0 0; position: relative;
}
.c-kpi + .c-kpi {
  padding-left: 26px; border-left: 1px solid rgba(255,255,255,0.16);
}
.c-kpi .bar { width: 30px; height: 3px; border-radius: 2px; margin-bottom: 10px; }
.c-kpi .lbl { font-size: 14px; color: #A1A1A6; }
.c-kpi .val { font-family: var(--font-mono); font-size: 44px; font-weight: 700; margin-top: 6px; line-height: 1.06; }
.c-kpi .sub { font-size: 14px; color: #8E8E93; margin-top: 6px; }

/* Draggable Split-Screen Curtain (Act 4 Crown Jewel!) */
.split-handle {
  position: fixed; top: 0; bottom: 0; width: 44px; margin-left: -22px; z-index: 12;
  cursor: ew-resize; display: none; align-items: center; justify-content: center;
  pointer-events: auto;
}
.split-handle .line {
  position: absolute; top: 0; bottom: 0; width: 2px; left: 50%; margin-left: -1px;
  background: linear-gradient(180deg, rgba(255,255,255,0.2), #FFFFFF 45%, #2997FF 55%, rgba(255,255,255,0.2));
  box-shadow: 0 0 18px rgba(41,151,255,0.85);
}
.split-handle .knob {
  position: relative; width: 46px; height: 46px; border-radius: 23px;
  background: rgba(12, 16, 24, 0.92); border: 2px solid #FFFFFF;
  color: #FFFFFF; font-family: var(--font-mono); font-size: 15px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 6px 28px rgba(0,0,0,0.65), 0 0 24px rgba(41,151,255,0.65);
  transition: transform 0.15s ease;
}
.split-handle:hover .knob, .split-handle.dragging .knob { transform: scale(1.12); border-color: #2997FF; }
.split-drag-tip {
  position: absolute; top: 58%; left: 50%; transform: translateX(-50%);
  white-space: nowrap; background: rgba(12,16,24,0.88); border: 1px solid rgba(41,151,255,0.5);
  color: #E2E8F0; font-family: var(--font-mono); font-size: 12px; padding: 4px 10px;
  border-radius: 999px; margin-top: 30px; pointer-events: none;
}

/* Gallery glass card for real 300DPI scientific figures & macOS windows */
.glass-frame {
  background: rgba(12, 16, 24, 0.86); border: 1px solid rgba(180, 206, 240, 0.24);
  border-radius: 18px; backdrop-filter: blur(12px);
}
.white-fig-frame {
  background: rgba(255, 255, 255, 0.96); border: 1px solid rgba(255,255,255,0.3);
  border-radius: 16px; padding: 14px; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 20px 60px rgba(0,0,0,0.55);
}
.mac-bar {
  height: 40px; border-bottom: 1px solid rgba(255,255,255,0.10);
  display: flex; align-items: center; padding: 0 16px; gap: 8px;
}
.mac-dot { width: 10px; height: 10px; border-radius: 5px; display: inline-block; }

/* Speaker notes panel (N) */
#notes-panel {
  position: fixed; left: 0; right: 0; bottom: 0; z-index: 30;
  background: var(--panel); border-top: 1px solid rgba(255,255,255,0.16);
  padding: 20px 36px 26px 36px; display: none; grid-template-columns: 1fr auto; gap: 28px;
  backdrop-filter: blur(14px);
}
#notes-panel.open { display: grid; }
#notes-text { margin: 0; font-size: 18px; line-height: 1.65; color: #F1F5F9; max-width: 82ch; }
#notes-meta { font-family: var(--font-mono); font-size: 14px; color: #94A3B8; text-align: right; line-height: 1.8; }

/* Overview grid (O) */
#overview-modal {
  position: fixed; inset: 0; z-index: 35; background: rgba(7, 9, 14, 0.96);
  display: none; overflow: auto; padding: 48px 56px;
}
#overview-modal.open { display: block; }
.ov-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; }
.ov-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 22px; }
.ov-card {
  background: rgba(18, 22, 32, 0.92); border: 1px solid rgba(255,255,255,0.14);
  border-radius: 14px; padding: 20px 22px; cursor: pointer; text-align: left;
  transition: all 0.2s ease; color: #F5F5F7;
}
.ov-card:hover, .ov-card.active { border-color: var(--primary); transform: translateY(-2px); background: rgba(24,34,54,0.95); }
.ov-card .num { font-family: var(--font-mono); font-size: 12px; color: var(--primary); letter-spacing: 0.1em; }
.ov-card .tt { font-size: 18px; font-weight: 600; margin-top: 8px; line-height: 1.35; }
.ov-card .tp { font-family: var(--font-mono); font-size: 12px; color: #8E8E93; margin-top: 10px; }

/* Q&A Backup Armor Drawer (B) */
#backup-modal {
  position: fixed; inset: 0; z-index: 36; background: rgba(6, 9, 16, 0.95);
  display: none; overflow: auto; padding: 42px 56px; backdrop-filter: blur(16px);
}
#backup-modal.open { display: block; }
.bk-tabs { display: flex; gap: 12px; margin-bottom: 24px; flex-wrap: wrap; }
.bk-tab {
  background: rgba(20, 26, 38, 0.9); border: 1px solid rgba(255,255,255,0.16);
  color: #CBD5E1; border-radius: 10px; padding: 10px 18px; cursor: pointer;
  font-family: var(--font-mono); font-size: 13.5px; font-weight: 600;
}
.bk-tab.active { background: var(--primary); border-color: var(--primary); color: #fff; }
.bk-body { max-width: 1560px; margin: 0 auto; }
.bk-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 24px; }
.bk-card {
  background: rgba(15, 20, 30, 0.92); border: 1px solid rgba(148,179,224,0.22);
  border-top: 3px solid var(--primary); border-radius: 16px; padding: 22px 26px;
}
.bk-card h3 { margin: 0 0 12px 0; font-size: 20px; color: #FFFFFF; }
.bk-card p, .bk-card li { font-size: 15.5px; color: #CBD5E1; line-height: 1.72; }
.bk-table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 14.5px; }
.bk-table th, .bk-table td { padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,0.12); text-align: left; }
.bk-table th { color: #64D2FF; font-family: var(--font-mono); font-size: 13px; }
.bk-fig { width: 100%; max-height: 360px; object-fit: contain; background: #fff; border-radius: 10px; padding: 8px; margin-top: 12px; }

/* Shortcuts Help (H) */
#help-modal {
  position: fixed; right: 28px; bottom: 62px; z-index: 38;
  background: var(--panel); border: 1px solid rgba(255,255,255,0.18);
  border-radius: 14px; padding: 18px 24px; display: none;
  grid-template-columns: auto auto; gap: 8px 22px; font-size: 13.5px;
  backdrop-filter: blur(12px);
}
#help-modal.open { display: grid; }
#help-modal b { font-family: var(--font-mono); color: #64D2FF; }
#help-modal span { color: #CBD5E1; }

.fade-in { animation: fadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both; }
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(18px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
</head>
<body>
<canvas id="gl-bg"></canvas>
<div id="hero-parallax" class="hero-photo-layer"></div>
<canvas id="fx-canvas"></canvas>

<div id="stage-overlay">
  <div id="slide-viewport"></div>
</div>

<div id="split-handle" class="split-handle" role="slider" aria-label="拖动对比优化前后" aria-valuemin="8" aria-valuemax="92" aria-valuenow="50">
  <div class="line"></div>
  <div class="knob">⇄</div>
  <div class="split-drag-tip">◀ 拖动对比 ▶</div>
</div>

<div id="transition-fx"></div>

<div id="hud-bar">
  <div class="hud-left">
    <button class="hud-btn" id="btn-prev" title="上一节拍 (←)">←</button>
    <button class="hud-btn" id="btn-next" title="下一节拍 (→ / Space)">→</button>
    <span id="hud-counter">01 / 09 · BEAT 1/2</span>
    <div class="hud-progress"><i id="hud-prog-bar"></i></div>
  </div>
  <div class="hud-right">
    <button class="hud-btn" id="btn-notes" title="演讲者备注 (N)">N 备注</button>
    <button class="hud-btn" id="btn-overview" title="全部幕次总览 (O)">O 总览</button>
    <button class="hud-btn accent" id="btn-backup" title="评委 Q&A 备答装甲 (B)">B 专家备答</button>
    <button class="hud-btn" id="btn-full" title="全屏演示 (F)">F 全屏</button>
    <button class="hud-btn" id="btn-help" title="快捷键 (H)">?</button>
  </div>
</div>

<div id="notes-panel">
  <p id="notes-text"></p>
  <div id="notes-meta"></div>
</div>

<div id="overview-modal">
  <div class="ov-head">
    <h2 style="margin:0;font-size:26px;font-weight:600;">全部幕次导览（点击任意幕直达）</h2>
    <button class="hud-btn" id="ov-close">ESC 关闭</button>
  </div>
  <div class="ov-grid" id="ov-grid"></div>
</div>

<div id="backup-modal">
  <div class="bk-body">
    <div class="ov-head">
      <h2 style="margin:0;font-size:26px;font-weight:600;color:#64D2FF;">专家 Q&amp;A 备答装甲（随时一键调阅）</h2>
      <button class="hud-btn" id="bk-close">ESC 返回主舞台</button>
    </div>
    <div class="bk-tabs" id="bk-tabs"></div>
    <div id="bk-content"></div>
  </div>
</div>

<div id="help-modal">
  <b>Space / → / 点击</b><span>下一节拍 / 下一幕</span>
  <b>← / Backspace</b><span>回退上一节拍 / 上一幕</span>
  <b>鼠标拖拽 / [ ]</b><span>第 4 幕实时左右对比优化前后</span>
  <b>N</b><span>呼出 / 隐藏演讲者备注与计时器</span>
  <b>O</b><span>全部幕次缩略总览跳转</span>
  <b>B</b><span>呼出专家 Q&amp;A 备答装甲页</span>
  <b>F</b><span>全屏沉浸答辩模式</span>
  <b>1–9</b><span>直达对应幕次</span>
</div>

<script>
const DECK = __DECK_JSON__;

// ============================================================================
// 1. State, Scaling & Navigation Engine
// ============================================================================
const state = {
  sceneIdx: 0,
  beatIdx: 0,
  t: 0,
  sceneAge: 0,
  beatAge: 0,
  mouseX: 0.5,
  mouseY: 0.5,
  targetMouseX: 0.5,
  targetMouseY: 0.5,
  splitX: 0.50,
  draggingSplit: false,
  shatterTime: -1,
  shatterShards: [],
  flowBlend: 0,     // 0 = turbulent high-speed jet, 1 = calmed laminar flow
  towerBlend: 0,    // 0 = low legacy bars, 1 = hero tower launch
  startTime: Date.now(),
  backupIdx: 0,
};

const glCanvas = document.getElementById('gl-bg');
const fxCanvas = document.getElementById('fx-canvas');
const ctx = fxCanvas.getContext('2d');
const viewportEl = document.getElementById('slide-viewport');
const hudBar = document.getElementById('hud-bar');
const hudCounter = document.getElementById('hud-counter');
const hudProgBar = document.getElementById('hud-prog-bar');
const splitHandle = document.getElementById('split-handle');
const transEl = document.getElementById('transition-fx');
const notesPanel = document.getElementById('notes-panel');
const notesText = document.getElementById('notes-text');
const notesMeta = document.getElementById('notes-meta');
const overviewModal = document.getElementById('overview-modal');
const backupModal = document.getElementById('backup-modal');
const helpModal = document.getElementById('help-modal');

let W = window.innerWidth, H = window.innerHeight, DPR = Math.min(2, window.devicePixelRatio || 1);

function resize() {
  W = window.innerWidth;
  H = window.innerHeight;
  DPR = Math.min(2, window.devicePixelRatio || 1);
  glCanvas.width = Math.round(W * DPR);
  glCanvas.height = Math.round(H * DPR);
  fxCanvas.width = Math.round(W * DPR);
  fxCanvas.height = Math.round(H * DPR);
  const scale = Math.min(W / 1920, H / 1080);
  viewportEl.style.transform = `scale(${scale})`;
  updateSplitHandlePos();
}
window.addEventListener('resize', resize);

// Idle cursor hide after 2.6s (just like The Last Boring Slide)
let idleTimer = null;
function bumpIdle() {
  document.body.classList.remove('idle');
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => {
    if (!overviewModal.classList.contains('open') && !backupModal.classList.contains('open')) {
      document.body.classList.add('idle');
    }
  }, 2600);
}
window.addEventListener('pointermove', (e) => {
  state.targetMouseX = e.clientX / Math.max(1, W);
  state.targetMouseY = e.clientY / Math.max(1, H);
  bumpIdle();
  if (state.draggingSplit) {
    state.splitX = Math.max(0.08, Math.min(0.92, e.clientX / Math.max(1, W)));
    updateSplitHandlePos();
    syncSplitTextClipping();
  }
});
window.addEventListener('pointerup', () => {
  state.draggingSplit = false;
  splitHandle.classList.remove('dragging');
});

splitHandle.addEventListener('pointerdown', (e) => {
  e.stopPropagation();
  state.draggingSplit = true;
  splitHandle.classList.add('dragging');
});

function updateSplitHandlePos() {
  splitHandle.style.left = `${(state.splitX * 100).toFixed(2)}%`;
  splitHandle.setAttribute('aria-valuenow', String(Math.round(state.splitX * 100)));
}

function syncSplitTextClipping() {
  const leftEl = document.getElementById('split-left-panel');
  const rightEl = document.getElementById('split-right-panel');
  if (leftEl && rightEl) {
    const pct = (state.splitX * 100).toFixed(2);
    leftEl.style.clipPath = `inset(0 ${(100 - state.splitX * 100).toFixed(2)}% 0 0)`;
    rightEl.style.clipPath = `inset(0 0 0 ${pct}%)`;
  }
}

// ============================================================================
// 2. WebGL 2 Real-Time Optical Shader Backdrop (Titanium Chamber / Eclipse / Split Glow)
// ============================================================================
const gl = glCanvas.getContext('webgl2', { antialias: true, alpha: false });
let glProg = null, glUniforms = {};

const VS_SRC = `#version 300 es
in vec2 aPos;
out vec2 vUv;
void main() {
  vUv = aPos * 0.5 + 0.5;
  gl_Position = vec4(aPos, 0.0, 1.0);
}`;

const FS_SRC = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 fragColor;

uniform vec2 uRes;
uniform float uTime;
uniform int uMode;       // 0=chamber, 1=obsidian-stage, 2=eclipse-horizon, 3=split-thermal, 4=void-dark
uniform float uSplit;
uniform vec2 uMouse;
uniform float uBlend;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1,0)), f.x),
             mix(hash(i + vec2(0,1)), hash(i + vec2(1,1)), f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  for (int i = 0; i < 4; i++) { v += a * noise(p); p *= 2.05; a *= 0.5; }
  return v;
}

vec3 renderChamber(vec2 uv) {
  float asp = uRes.x / uRes.y;
  vec2 par = (uMouse - 0.5) * vec2(0.035, -0.025);
  vec2 center = vec2(0.75, 0.50) + par;
  vec2 p = (uv - center) * vec2(asp, 1.0);
  float r = length(p);
  float ang = atan(p.y, p.x);

  vec3 col = vec3(0.0);
  // Concentric CNC brushed-titanium vacuum flange rings on the right 46%
  float rings = smoothstep(0.54, 0.52, r) * smoothstep(0.22, 0.24, r);
  float groove = 0.5 + 0.5 * sin(r * 92.0);
  float brush = 0.85 + 0.15 * sin(ang * 48.0 + r * 20.0);
  float metalSpec = pow(max(0.0, cos(ang + 0.85 + sin(uTime * 0.4) * 0.25)), 3.0);
  float rim1 = exp(-pow((r - 0.51) / 0.012, 2.0));
  float rim2 = exp(-pow((r - 0.36) / 0.010, 2.0));
  float rim3 = exp(-pow((r - 0.24) / 0.008, 2.0));

  vec3 titanium = vec3(0.24, 0.27, 0.32) * (0.45 + 0.55 * groove) * brush;
  titanium += vec3(0.55, 0.62, 0.72) * metalSpec * 0.65;
  col += titanium * rings * 0.75;
  col += vec3(0.78, 0.84, 0.94) * (rim1 * 0.65 + rim2 * 0.55 + rim3 * 0.75);

  // Inner crystalline sapphire + molten amber plasma ribbon core
  float coreMask = smoothstep(0.245, 0.215, r);
  float facet = fbm(p * 11.0 + vec2(cos(uTime * 0.35), sin(uTime * 0.35)));
  float ribbon = exp(-pow((p.y - 0.12 * sin(p.x * 11.0 - uTime * 1.15)) / 0.032, 2.0));
  vec3 sapphire = mix(vec3(0.04, 0.20, 0.52), vec3(0.22, 0.66, 1.0), facet);
  vec3 molten = vec3(1.0, 0.54, 0.18) * (1.25 + 0.35 * sin(uTime * 2.0 + r * 14.0));
  col += (sapphire * (0.85 + 0.55 * facet) + molten * ribbon * 1.35) * coreMask;
  col += vec3(0.16, 0.52, 1.0) * exp(-max(0.0, r - 0.22) * 9.0) * 0.28;

  // Enforce pure pitch-black left 51% quiet zone for crisp cover typography
  float leftQuiet = smoothstep(0.46, 0.56, uv.x);
  return col * leftQuiet;
}

vec3 renderObsidianStage(vec2 uv) {
  float asp = uRes.x / uRes.y;
  vec2 p = (uv - 0.5) * vec2(asp, 1.0);
  float tr = (p.x * 0.55 + p.y * 0.83) - 0.78;
  float bl = (-p.x * 0.55 - p.y * 0.83) - 0.80;
  float sweep = sin(uTime * 0.55) * 0.28;

  vec3 col = vec3(0.005, 0.007, 0.012);
  col += vec3(0.16, 0.20, 0.28) * (smoothstep(-0.01, 0.08, tr) * 0.16 + smoothstep(-0.01, 0.08, bl) * 0.13);
  float trSpec = exp(-pow((p.x - 0.44 - sweep) / 0.28, 2.0));
  float blSpec = exp(-pow((p.x + 0.56 + sweep * 0.8) / 0.26, 2.0));
  col += vec3(0.22, 0.60, 1.0) * (exp(-pow(tr / 0.008, 2.0)) * (0.45 + 0.85 * trSpec) + exp(-pow(bl / 0.008, 2.0)) * (0.35 + 0.75 * blSpec));
  col += vec3(1.0, 0.48, 0.22) * exp(-pow((tr - 0.045) / 0.006, 2.0)) * (0.25 + 0.75 * exp(-pow((p.x - 0.72) / 0.16, 2.0)));
  return col;
}

vec3 renderEclipse(vec2 uv) {
  float asp = uRes.x / uRes.y;
  vec2 par = (uMouse - 0.5) * vec2(0.04, -0.02);
  float R = 2.45;
  vec2 center = vec2(0.5 + par.x, 0.34 + par.y - R);
  vec2 p = (uv - center) * vec2(asp, 1.0);
  float d = length(p) - R;

  float t = smoothstep(0.14, 0.86, uv.x + 0.05 * sin(uTime * 0.45));
  vec3 tint = mix(vec3(0.16, 0.59, 1.0), vec3(1.0, 0.44, 0.18), t);
  float core = exp(-pow(d / 0.005, 2.0));
  float inner = exp(-max(0.0, -d) * 7.5) * smoothstep(0.02, -0.002, d) * 0.52;
  float outer = exp(-max(0.0, d) * 24.0) * smoothstep(-0.002, 0.015, d) * 0.36;
  float zenith = exp(-pow((uv.x - 0.50 - 0.03 * cos(uTime * 0.5)) / 0.20, 2.0));

  vec3 col = vec3(0.0);
  col += tint * (inner + outer) * (0.92 + 0.08 * cos(uTime * 0.9));
  col += mix(tint, vec3(1.0, 0.98, 0.96), 0.55 + 0.35 * zenith) * core * 1.45;
  if (d > 0.20) col = vec3(0.0);
  return col;
}

vec3 renderSplitThermal(vec2 uv) {
  vec3 col = vec3(0.01, 0.012, 0.02);
  if (uv.x < uSplit) {
    // LEFT WORLD: Overheated 513.7 C turbulent crimson-amber glow along ceiling & retort walls
    float heatWave = fbm(vec2(uv.x * 5.0 - uTime * 0.85, uv.y * 4.0));
    float ceilingHot = exp(-pow((uv.y - 0.68) / 0.24, 2.0));
    float floorHot = exp(-pow((uv.y - 0.25) / 0.20, 2.0)) * 0.45;
    col = mix(vec3(0.06, 0.015, 0.012), vec3(0.38, 0.09, 0.03), ceilingHot * (0.65 + 0.55 * heatWave));
    col += vec3(0.95, 0.36, 0.10) * exp(-pow((uv.y - 0.64 - 0.03 * sin(uv.x * 9.0 - uTime * 3.0)) / 0.06, 2.0)) * 0.38;
    col += vec3(0.45, 0.08, 0.04) * floorHot;
  } else {
    // RIGHT WORLD: Serene 399.8 C sapphire-cyan laminar equilibrium with crystalline sheen
    float calmWave = fbm(vec2(uv.x * 3.5 - uTime * 0.25, uv.y * 3.2));
    float band = exp(-pow((uv.y - 0.48) / 0.32, 2.0));
    col = mix(vec3(0.008, 0.02, 0.048), vec3(0.04, 0.20, 0.42), band * (0.55 + 0.45 * calmWave));
    col += vec3(0.18, 0.64, 1.0) * exp(-pow((uv.y - 0.48) / 0.18, 2.0)) * 0.16;
  }
  // Subtle crisp glow around the draggable split line
  float seam = exp(-pow((uv.x - uSplit) / 0.008, 2.0));
  col += vec3(0.35, 0.72, 1.0) * seam * 0.35;
  return col;
}

void main() {
  vec3 c = vec3(0.0);
  if (uMode == 0) c = renderChamber(vUv);
  else if (uMode == 1) c = renderObsidianStage(vUv);
  else if (uMode == 2) c = renderEclipse(vUv);
  else if (uMode == 3) c = renderSplitThermal(vUv);
  else c = vec3(0.006, 0.008, 0.014);
  fragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

function initWebGL() {
  if (!gl) return;
  const compile = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      console.error(gl.getShaderInfoLog(s));
      return null;
    }
    return s;
  };
  const vs = compile(gl.VERTEX_SHADER, VS_SRC);
  const fs = compile(gl.FRAGMENT_SHADER, FS_SRC);
  if (!vs || !fs) return;
  glProg = gl.createProgram();
  gl.attachShader(glProg, vs);
  gl.attachShader(glProg, fs);
  gl.linkProgram(glProg);
  gl.useProgram(glProg);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, -1,1, 1,-1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(glProg, 'aPos');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  glUniforms = {
    uRes: gl.getUniformLocation(glProg, 'uRes'),
    uTime: gl.getUniformLocation(glProg, 'uTime'),
    uMode: gl.getUniformLocation(glProg, 'uMode'),
    uSplit: gl.getUniformLocation(glProg, 'uSplit'),
    uMouse: gl.getUniformLocation(glProg, 'uMouse'),
    uBlend: gl.getUniformLocation(glProg, 'uBlend'),
  };
}
initWebGL();

// ============================================================================
// 3. Deterministic 60fps 3D Physics Particle & Geometry Simulators
// ============================================================================
const PARTICLES = Array.from({ length: 240 }, (_, i) => {
  // Low-discrepancy R2 quasi-random sequence eliminates vertical banding in laminar CFD flow
  const u = (i * 0.7548776662466927 + 0.13) % 1;
  const v = ((i * 0.5698402909980532 + 0.27) % 1) * 2 - 1;
  const s = (i * 0.6180339887498949 + 0.41) % 1;
  return {
    seed: s,
    u,
    v,
    speed: 0.72 + ((i * 0.38196601125) % 0.56),
    size: 1.6 + ((i * 0.46557123187) % 2.4),
  };
});

const MESH_NODES = Array.from({ length: 72 }, (_, i) => {
  const phi = Math.acos(1 - 2 * (i + 0.5) / 72);
  const theta = Math.PI * (1 + Math.sqrt(5)) * i;
  const rx = 1.65 * Math.cos(theta) * Math.sin(phi);
  const ry = 0.78 * Math.sin(theta) * Math.sin(phi);
  const rz = 0.78 * Math.cos(phi);
  return { x: rx, y: ry, z: rz, layer: i % 6 };
});

function triggerShatter() {
  state.shatterTime = 0;
  state.shatterShards = [];
  const cols = 8, rows = 5;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const cx = (c + 0.5) / cols - 0.5;
      const cy = (r + 0.5) / rows - 0.5;
      state.shatterShards.push({
        x: c / cols, y: r / rows, w: 1 / cols, h: 1 / rows,
        vx: cx * (2.2 + Math.random() * 2.4),
        vy: cy * (1.8 + Math.random() * 2.2) - 0.45,
        rot: (Math.random() - 0.5) * 6.5,
        delay: Math.hypot(cx, cy) * 0.18,
      });
    }
  }
}

function drawSceneCanvas(scene, beat, dt) {
  ctx.save();
  ctx.scale(DPR, DPR);
  ctx.clearRect(0, 0, W, H);
  const st = scene.scene_type;
  const t = state.t;

  // 1. Boring slide fracture shatter + glowing vacuum particles
  if (st === 'boring-shatter-chamber') {
    if (beat.mode === 'hero') {
      // Orbiting metallic vapor dust drifting around right titanium chamber
      const cx = W * 0.75 + (state.mouseX - 0.5) * W * 0.03;
      const cy = H * 0.50 - (state.mouseY - 0.5) * H * 0.02;
      const rad = Math.min(W, H) * 0.28;
      for (let i = 0; i < 65; i++) {
        const p = PARTICLES[i];
        const ang = t * (0.28 + p.speed * 0.35) + p.seed * Math.PI * 2;
        const rr = rad * (0.28 + 0.78 * p.u);
        const px = cx + Math.cos(ang) * rr;
        const py = cy + Math.sin(ang) * rr * 0.92;
        if (px < W * 0.49) continue;
        ctx.fillStyle = i % 3 === 0 ? `rgba(255,148,64,${0.28 + 0.35 * Math.sin(t * 2 + i)})` : `rgba(100,210,255,${0.25 + 0.3 * Math.cos(t * 2.2 + i)})`;
        ctx.beginPath();
        ctx.arc(px, py, p.size * 0.95, 0, Math.PI * 2);
        ctx.fill();
      }
      // Flying shattered white paper tiles right after Beat 0 -> Beat 1
      if (state.shatterTime >= 0 && state.shatterTime < 1.35) {
        state.shatterTime += dt;
        for (const sh of state.shatterShards) {
          const k = Math.max(0, state.shatterTime - sh.delay);
          if (k <= 0) {
            ctx.fillStyle = '#FFFFFF';
            ctx.fillRect(sh.x * W, sh.y * H, sh.w * W + 1, sh.h * H + 1);
            continue;
          }
          const alpha = Math.max(0, 1 - k * 1.15);
          if (alpha <= 0.01) continue;
          const px = (sh.x + sh.w * 0.5) * W + sh.vx * W * k * 0.55;
          const py = (sh.y + sh.h * 0.5) * H + sh.vy * H * k * 0.55 + 0.5 * 980 * k * k;
          const sc = Math.max(0.2, 1 - k * 0.55);
          ctx.save();
          ctx.translate(px, py);
          ctx.rotate(sh.rot * k);
          ctx.scale(sc, sc);
          ctx.fillStyle = `rgba(248, 250, 252, ${alpha})`;
          ctx.strokeStyle = `rgba(43, 92, 255, ${alpha * 0.85})`;
          ctx.lineWidth = 1.5;
          ctx.fillRect(-sh.w * W * 0.5, -sh.h * H * 0.5, sh.w * W, sh.h * H);
          ctx.strokeRect(-sh.w * W * 0.5, -sh.h * H * 0.5, sh.w * W, sh.h * H);
          ctx.restore();
        }
      }
    }
  }

  // 2. Optical 3D Data Towers rising from obsidian reflection plane
  else if (st === 'optical-tower') {
    const targetB = beat.reveal_hero ? 1 : 0;
    state.towerBlend += (targetB - state.towerBlend) * Math.min(1, dt * 4.5);
    const bars = scene.bars || [];
    const baseY = H * 0.70;
    const maxH = H * 0.40;
    // Perspective optical floor grid
    ctx.strokeStyle = 'rgba(100, 150, 220, 0.14)';
    ctx.lineWidth = 1;
    for (let g = 0; g <= 6; g++) {
      const gy = baseY + g * (H * 0.032);
      ctx.beginPath(); ctx.moveTo(W * 0.06, gy); ctx.lineTo(W * 0.94, gy); ctx.stroke();
    }
    const n = bars.length || 1;
    const leftX = W * 0.11;
    const spanW = W * 0.78;
    const stepW = spanW / n;
    const barW = Math.min(130, stepW * 0.52);

    bars.forEach((b, idx) => {
      const isHero = !!b.highlight;
      const frac = isHero ? (0.14 + 0.86 * state.towerBlend) : Math.min(1, state.sceneAge * 1.6);
      const bh = (b.value / 100) * maxH * frac;
      const bx = leftX + idx * stepW + (stepW - barW) * 0.5;
      const by = baseY - bh;

      // Volumetric light beam behind hero monolith
      if (isHero && state.towerBlend > 0.08) {
        const beam = ctx.createLinearGradient(bx, by - 140, bx, baseY);
        beam.addColorStop(0, `rgba(41,151,255,0)`);
        beam.addColorStop(0.5, `rgba(41,151,255,${0.26 * state.towerBlend})`);
        beam.addColorStop(1, `rgba(41,151,255,0.02)`);
        ctx.fillStyle = beam;
        ctx.fillRect(bx - 28, by - 120, barW + 56, bh + 120);
      }

      // Main 3D shaded monolith face + side bevel
      const grad = ctx.createLinearGradient(bx, by, bx, baseY);
      if (isHero) {
        grad.addColorStop(0, '#64D2FF');
        grad.addColorStop(0.35, '#2997FF');
        grad.addColorStop(1, '#082E6B');
      } else {
        grad.addColorStop(0, '#4B5568');
        grad.addColorStop(1, '#1A1F2B');
      }
      ctx.fillStyle = grad;
      ctx.fillRect(bx, by, barW, bh);

      // 3D side bevel
      ctx.fillStyle = isHero ? 'rgba(12, 58, 128, 0.85)' : 'rgba(18, 22, 30, 0.88)';
      ctx.beginPath();
      ctx.moveTo(bx + barW, by);
      ctx.lineTo(bx + barW + 16, by - 10);
      ctx.lineTo(bx + barW + 16, baseY - 10);
      ctx.lineTo(bx + barW, baseY);
      ctx.closePath();
      ctx.fill();

      // Top glossy cap
      ctx.fillStyle = isHero ? '#B8E8FF' : '#64748B';
      ctx.beginPath();
      ctx.moveTo(bx, by);
      ctx.lineTo(bx + 16, by - 10);
      ctx.lineTo(bx + barW + 16, by - 10);
      ctx.lineTo(bx + barW, by);
      ctx.closePath();
      ctx.fill();

      // Mirror floor reflection
      const refl = ctx.createLinearGradient(bx, baseY, bx, baseY + bh * 0.28);
      refl.addColorStop(0, isHero ? 'rgba(41,151,255,0.28)' : 'rgba(100,116,139,0.14)');
      refl.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = refl;
      ctx.fillRect(bx, baseY + 2, barW, bh * 0.28);

      // Value & category typography
      ctx.textAlign = 'center';
      ctx.fillStyle = isHero ? '#FFFFFF' : '#CBD5E1';
      ctx.font = `700 ${isHero ? 30 : 22}px var(--font-mono)`;
      if (!isHero || state.towerBlend > 0.25) {
        ctx.fillText(`${b.value.toFixed(1)}%`, bx + barW * 0.5, by - 22);
      }
      ctx.fillStyle = isHero ? '#64D2FF' : '#94A3B8';
      ctx.font = `600 17px var(--font-display)`;
      ctx.fillText(b.label, bx + barW * 0.5, baseY + 34);
    });
  }

  // 3. Real-time 3D Cutaway Horizontal Retort Particle Flow Simulator
  else if (st === 'retort-flow-3d') {
    const targetF = beat.flow_mode === 'laminar' ? 1 : 0;
    state.flowBlend += (targetF - state.flowBlend) * Math.min(1, dt * 3.8);
    const fb = state.flowBlend;

    const rx = W * 0.08, ry = H * 0.24, rw = W * 0.84, rh = H * 0.39;
    const z1End = rx + rw * (750 / 1690);
    const z2End = rx + rw * (1030 / 1690);

    // Outer 40 mm thick-wall brushed stainless retort shell
    const shellGrad = ctx.createLinearGradient(rx, ry, rx, ry + rh);
    shellGrad.addColorStop(0, '#556072');
    shellGrad.addColorStop(0.12, '#1E2430');
    shellGrad.addColorStop(0.88, '#1A202B');
    shellGrad.addColorStop(1, '#475366');
    ctx.fillStyle = shellGrad;
    ctx.beginPath();
    ctx.roundRect(rx, ry, rw, rh, 22);
    ctx.fill();
    ctx.strokeStyle = 'rgba(180,206,240,0.38)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Inner hollow vacuum cavity
    const wall = Math.max(16, rh * 0.095);
    const ix = rx + wall, iy = ry + wall, iw = rw - wall * 2, ih = rh - wall * 2;
    const cavGrad = ctx.createLinearGradient(ix, iy, ix + iw, iy);
    cavGrad.addColorStop(0, '#2E0F08');
    cavGrad.addColorStop(0.42, '#1C0E0A');
    cavGrad.addColorStop(0.56, '#0B1220');
    cavGrad.addColorStop(1, '#061529');
    ctx.fillStyle = cavGrad;
    ctx.fillRect(ix, iy, iw, ih);

    // Zone 1: Glowing 1120 C ZnO+C briquette pellet bed at bottom of heating zone
    const bedW = (z1End - ix) - 18;
    const bedGlow = ctx.createRadialGradient(ix + bedW * 0.5, iy + ih * 0.85, 10, ix + bedW * 0.5, iy + ih * 0.6, bedW * 0.75);
    bedGlow.addColorStop(0, 'rgba(255, 128, 36, 0.78)');
    bedGlow.addColorStop(0.55, 'rgba(220, 62, 20, 0.25)');
    bedGlow.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = bedGlow;
    ctx.fillRect(ix, iy, bedW + 18, ih);

    for (let p = 0; p < 56; p++) {
      const px = ix + 16 + ((p * 29.7) % Math.max(20, bedW - 24));
      const py = iy + ih - 12 - ((p * 17.3) % (ih * 0.26));
      const glow = 0.55 + 0.45 * Math.sin(t * 2.4 + p);
      ctx.fillStyle = `rgb(${Math.round(180 + 75 * glow)}, ${Math.round(68 + 60 * glow)}, 26)`;
      ctx.beginPath();
      ctx.arc(px, py, 5.2, 0, Math.PI * 2);
      ctx.fill();
    }

    // Zone 2: Baffles + 85 mm white ceramic insulation collar
    const b1x = z1End + 18;
    const b2x = z1End + (z2End - z1End) * 0.48;
    ctx.fillStyle = '#94A3B8';
    if (fb < 0.5) {
      // Single tight top-gap baffle causing 197 m/s ceiling jet
      ctx.fillRect(b1x, iy + ih * 0.22, 12, ih * 0.78);
    } else {
      // Staggered 24.4% double titanium baffles (denser top, wider mid/bottom ports)
      for (const bx of [b1x, b2x]) {
        ctx.fillStyle = '#CBD5E1';
        ctx.fillRect(bx, iy, 10, ih);
        ctx.fillStyle = '#09111E';
        for (let hIdx = 0; hIdx < 6; hIdx++) {
          const hy = iy + 14 + hIdx * ((ih - 28) / 5.4);
          const hh = 5 + hIdx * 2.6;
          ctx.fillRect(bx - 1, hy, 12, hh);
        }
      }
      // 85 mm pure-white ceramic thermal-break insulation ring
      const cerX = z2End - 22;
      ctx.fillStyle = `rgba(248, 250, 252, ${0.95 * fb})`;
      ctx.fillRect(cerX, ry + 3, 22, wall + 6);
      ctx.fillRect(cerX, ry + rh - wall - 9, 22, wall + 6);
    }

    // Zone 3: Condenser sleeve inner wall glow (red 513.7 C overheated vs cool 399.8 C sapphire crystals)
    const sleeveW = (ix + iw) - z2End;
    ctx.fillStyle = fb < 0.5
      ? `rgba(232, 69, 60, ${0.45 * (1 - fb)})`
      : `rgba(41, 151, 255, ${0.42 * fb})`;
    ctx.fillRect(z2End, iy, sleeveW, 8);
    ctx.fillRect(z2End, iy + ih - 8, sleeveW, 8);

    // Live 60fps 220-particle fluid flow field!
    for (let i = 0; i < 200; i++) {
      const p = PARTICLES[i];
      const spd = (1.0 - 0.68 * fb) * (0.28 + 0.22 * p.speed);
      const prog = (p.u + t * spd) % 1.0;
      const px = ix + prog * iw;
      let py;
      if (px < z1End) {
        // Rising smoothly from hot pellet bed
        const k = (px - ix) / Math.max(1, z1End - ix);
        py = iy + ih * (0.82 - k * (0.35 + 0.35 * p.seed)) + Math.sin(t * 2 + i) * 7;
      } else {
        const k = (px - z1End) / Math.max(1, (ix + iw) - z1End);
        // Jet mode: compressed into blazing red top 18% ceiling jet; Laminar mode: calm full-height sine streamlines
        const jetY = iy + ih * (0.06 + 0.14 * Math.abs(p.v)) + Math.sin(k * 16 - t * 9 + i) * 5;
        const lamY = iy + ih * (0.50 + 0.42 * p.v) + Math.sin(k * 5 - t * 2.2 + i * 0.5) * 8;
        py = jetY * (1 - fb) + lamY * fb;
      }
      const rCol = Math.round(255 * (1 - fb * 0.72) + 41 * fb * 0.72);
      const gCol = Math.round(108 * (1 - fb) + 205 * fb);
      const bCol = Math.round(48 * (1 - fb) + 255 * fb);
      const streak = (1 - 0.70 * fb) * 26 + 8;

      ctx.strokeStyle = `rgba(${rCol},${gCol},${bCol},${0.68})`;
      ctx.lineWidth = p.size * 0.85;
      ctx.beginPath();
      ctx.moveTo(px - streak, py);
      ctx.lineTo(px, py);
      ctx.stroke();
    }

    // Millimeter ruler directly underneath retort
    const rY = ry + rh + 24;
    ctx.strokeStyle = 'rgba(255,255,255,0.24)';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(rx, rY); ctx.lineTo(rx + rw, rY); ctx.stroke();
    ctx.fillStyle = '#A1A1A6';
    ctx.font = '600 13px var(--font-mono)';
    ctx.textAlign = 'left';
    ctx.fillText('x = 0 mm · 加热段 750 mm (1120℃)', rx, rY + 22);
    ctx.textAlign = 'center';
    ctx.fillStyle = fb > 0.5 ? '#64D2FF' : '#FF7A2F';
    ctx.fillText(fb > 0.5 ? 'x = 750–1030 mm · 24.4% 错孔双板 + 85 mm 陶瓷隔热环' : 'x = 750 mm · 旧紧孔挡板（顶隙高速射流 197 m/s）', (z1End + z2End) * 0.5, rY + 22);
    ctx.textAlign = 'right';
    ctx.fillStyle = '#A1A1A6';
    ctx.fillText('x = 1690 mm · 抽气口 (95–210 Pa)', rx + rw, rY + 22);
  }

  // 4. Draggable Split-Worlds Dual Live Physics Simulator (Act 4!)
  else if (st === 'split-worlds-drag') {
    const sx = state.splitX * W;
    // LEFT WORLD: Chaotic 197 m/s ceiling red streaks + molten dripping droplets
    ctx.save();
    ctx.beginPath(); ctx.rect(0, 0, sx, H); ctx.clip();
    for (let i = 0; i < 110; i++) {
      const p = PARTICLES[i];
      const prog = (p.u + t * (0.55 + p.speed * 0.55)) % 1.0;
      const px = prog * W;
      const py = H * (0.24 + 0.24 * Math.pow(p.seed, 1.8)) + Math.sin(prog * 14 - t * 8 + i) * 14;
      ctx.strokeStyle = `rgba(255, ${Math.round(70 + p.seed * 80)}, 40, 0.72)`;
      ctx.lineWidth = p.size * 1.1;
      ctx.beginPath(); ctx.moveTo(px - 44, py); ctx.lineTo(px, py); ctx.stroke();
    }
    // Falling molten remelt zinc droplets near bottom-left
    for (let d = 0; d < 26; d++) {
      const p = PARTICLES[d + 120];
      const dy = ((p.u + t * 0.35 * p.speed) % 1.0) * H * 0.42 + H * 0.45;
      const dx = (0.08 + p.seed * 0.84) * W;
      ctx.fillStyle = 'rgba(255, 130, 56, 0.75)';
      ctx.beginPath(); ctx.ellipse(dx, dy, 3.2, 7.5, 0, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();

    // RIGHT WORLD: Serene 48.9 m/s full-height sapphire laminar ribbons + faceted silver-blue zinc crystals
    ctx.save();
    ctx.beginPath(); ctx.rect(sx, 0, W - sx, H); ctx.clip();
    for (let i = 0; i < 90; i++) {
      const p = PARTICLES[i];
      const prog = (p.u + t * (0.12 + p.speed * 0.08)) % 1.0;
      const px = prog * W;
      const py = H * (0.22 + 0.62 * p.seed) + Math.sin(prog * 5 - t * 1.8 + i * 0.4) * 12;
      ctx.strokeStyle = `rgba(74, 188, 255, 0.62)`;
      ctx.lineWidth = p.size * 0.9;
      ctx.beginPath(); ctx.moveTo(px - 22, py); ctx.lineTo(px, py); ctx.stroke();
    }
    // Shimmering hexagonal silver-blue dense zinc crystals along condenser horizon
    for (let c = 0; c < 34; c++) {
      const p = PARTICLES[c + 150];
      const cx = (0.06 + p.seed * 0.88) * W;
      const cy = H * (0.24 + (c % 2 === 0 ? 0.05 : 0.62) + (p.u - 0.5) * 0.08);
      const r = 7 + p.size * 3.5;
      const alpha = 0.22 + 0.25 * Math.sin(t * 1.5 + c);
      ctx.fillStyle = `rgba(186, 230, 255, ${alpha})`;
      ctx.strokeStyle = `rgba(100, 210, 255, ${alpha + 0.2})`;
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let k = 0; k < 6; k++) {
        const a = k * Math.PI / 3 + t * 0.12;
        const vx = cx + Math.cos(a) * r, vy = cy + Math.sin(a) * r;
        if (k === 0) ctx.moveTo(vx, vy); else ctx.lineTo(vx, vy);
      }
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    ctx.restore();
  }

  // 5. Rotating 3D Tetrahedral Mesh Constellation
  else if (st === 'mesh-constellation') {
    const cx = W * (beat.show_figure ? 0.22 : 0.50);
    const cy = H * 0.54;
    const sc = Math.min(W, H) * (beat.show_figure ? 0.22 : 0.30);
    const ry = t * 0.35 + (state.mouseX - 0.5) * 0.6;
    const rx = 0.32 + (state.mouseY - 0.5) * 0.4;
    const cosY = Math.cos(ry), sinY = Math.sin(ry), cosX = Math.cos(rx), sinX = Math.sin(rx);

    const proj = MESH_NODES.map(n => {
      const x1 = n.x * cosY - n.z * sinY;
      const z1 = n.x * sinY + n.z * cosY;
      const y2 = n.y * cosX - z1 * sinX;
      const z2 = n.y * sinX + z1 * cosX + 3.4;
      const f = sc * 2.2 / Math.max(0.5, z2);
      return { sx: cx + x1 * f, sy: cy + y2 * f, z: z2, layer: n.layer };
    });

    const layerColors = ['#FF7A2F', '#F59E0B', '#64D2FF', '#2997FF', '#E8453C', '#30D158'];
    ctx.lineWidth = 1;
    for (let i = 0; i < proj.length; i++) {
      for (let j = i + 1; j < proj.length; j++) {
        const d = Math.hypot(proj[i].sx - proj[j].sx, proj[i].sy - proj[j].sy);
        if (d < sc * 0.52) {
          ctx.strokeStyle = `rgba(100, 180, 255, ${0.22 * (1 - d / (sc * 0.52))})`;
          ctx.beginPath(); ctx.moveTo(proj[i].sx, proj[i].sy); ctx.lineTo(proj[j].sx, proj[j].sy); ctx.stroke();
        }
      }
    }
    proj.forEach((p, idx) => {
      ctx.fillStyle = layerColors[p.layer];
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, Math.max(2, 6.2 - p.z * 0.8), 0, Math.PI * 2);
      ctx.fill();
    });
  }

  // 6. Live 3D Radial Drum-Probe Flux Disc Heatmap
  else if (st === 'radial-flux-eds') {
    const cx = W * 0.25;
    const cy = H * 0.55;
    const rad = Math.min(W, H) * 0.22;
    // Outer ring clearance (15 mm annular gap)
    ctx.strokeStyle = 'rgba(148, 179, 224, 0.35)';
    ctx.setLineDash([6, 6]);
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(cx, cy, rad * 1.14, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([]);

    // Asymmetric 2.94x upper-heavy thermal deposition flux gradient
    const flux = ctx.createRadialGradient(cx, cy - rad * 0.34, rad * 0.08, cx, cy, rad);
    flux.addColorStop(0, '#FFF3B0');
    flux.addColorStop(0.32, '#FF7A2F');
    flux.addColorStop(0.66, '#7C1D4E');
    flux.addColorStop(1, '#0F1B3D');
    ctx.fillStyle = flux;
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.45)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Animated impingement contour rings on upper half
    const pulse = (t * 0.45) % 1;
    ctx.strokeStyle = `rgba(255, 220, 140, ${(1 - pulse) * 0.55})`;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(cx, cy - rad * 0.30, rad * (0.15 + pulse * 0.55), 0, Math.PI * 2);
    ctx.stroke();
  }

  // 7. 3D Scale-up Wireframe Cascade (2.5 kg -> 10 kg -> 50 kg)
  else if (st === 'scaleup-cascade') {
    const scales = [
      { label: '2.5 kg', sub: '小料基准', x: W * 0.19, r: 38, col: '#64748B' },
      { label: '10 kg', sub: 'Ø270 中试闭环', x: W * 0.48, r: 68, col: '#2997FF' },
      { label: '50 kg', sub: 'Ø500 内冷交错盘', x: W * 0.79, r: 102, col: '#30D158' },
    ];
    const cy = H * 0.38;
    scales.forEach((s, idx) => {
      const wob = Math.sin(t * 1.2 + idx * 1.4) * 5;
      ctx.strokeStyle = s.col;
      ctx.lineWidth = idx === 2 ? 2.5 : 1.6;
      for (let ring = -2; ring <= 2; ring++) {
        ctx.globalAlpha = 0.25 + (1 - Math.abs(ring) * 0.28) * 0.65;
        ctx.beginPath();
        ctx.ellipse(s.x + ring * (s.r * 0.32), cy + wob, s.r * 0.46, s.r, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.globalAlpha = 1;
      ctx.fillStyle = '#FFFFFF';
      ctx.font = '700 26px var(--font-mono)';
      ctx.textAlign = 'center';
      ctx.fillText(s.label, s.x, cy + s.r + 36);
      ctx.fillStyle = s.col;
      ctx.font = '600 15px var(--font-display)';
      ctx.fillText(s.sub, s.x, cy + s.r + 60);
    });
  }

  // 8. Holo Software Perspective Architectural Grid
  else if (st === 'holo-software-stage') {
    ctx.strokeStyle = 'rgba(41, 151, 255, 0.11)';
    ctx.lineWidth = 1;
    const horizon = H * 0.72;
    for (let i = -8; i <= 8; i++) {
      ctx.beginPath();
      ctx.moveTo(W * 0.5 + i * 64, horizon);
      ctx.lineTo(W * 0.5 + i * 260, H);
      ctx.stroke();
    }
    for (let r = 0; r < 6; r++) {
      const k = ((r / 6) + (t * 0.12) % (1 / 6));
      const gy = horizon + Math.pow(k, 1.8) * (H - horizon);
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }
  }

  // 9. Titanium Eclipse Subtle Corona Micro-Sparks
  else if (st === 'titanium-eclipse-finale') {
    for (let i = 0; i < 42; i++) {
      const p = PARTICLES[i];
      const px = (0.08 + p.seed * 0.84) * W + Math.sin(t * 0.6 + i) * 14;
      const arcY = H * (0.64 + 0.18 * Math.pow((px / W - 0.5) * 2, 2));
      const py = arcY + ((p.u * 90 - t * 18 * p.speed) % 90);
      const isRight = px > W * 0.5;
      ctx.fillStyle = isRight ? 'rgba(255, 140, 72, 0.55)' : 'rgba(100, 200, 255, 0.55)';
      ctx.beginPath(); ctx.arc(px, py, p.size * 0.7, 0, Math.PI * 2); ctx.fill();
    }
  }

  ctx.restore();
}

// ============================================================================
// 4. Scene Overlay DOM Renderer (Crisp 1920x1080 Scaled Typography & Real Figures)
// ============================================================================
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

function renderKPIHtml(kpis, styleStr) {
  if (!kpis || !kpis.length) return '';
  return `<div class="c-kpis fade-in" style="${styleStr}">` + kpis.map(k => `
    <div class="c-kpi">
      <div class="bar" style="background:${esc(k.color || '#2997FF')};"></div>
      <div class="lbl">${esc(k.label)}</div>
      <div class="val" style="color:${esc(k.color || '#FFFFFF')};">${esc(k.value)}</div>
      <div class="sub">${esc(k.sub || '')}</div>
    </div>
  `).join('') + `</div>`;
}

function renderSceneOverlay() {
  const sc = DECK.scenes[state.sceneIdx];
  const beat = sc.beats[state.beatIdx] || sc.beats[0];
  const st = sc.scene_type;
  const pageNum = `${String(state.sceneIdx + 1).padStart(2, '0')} / ${String(DECK.scenes.length).padStart(2, '0')}`;

  // Show/hide draggable split handle strictly for Act 4
  if (st === 'split-worlds-drag') {
    splitHandle.style.display = 'flex';
    updateSplitHandlePos();
  } else {
    splitHandle.style.display = 'none';
  }

  hudBar.classList.toggle('light-hud', st === 'boring-shatter-chamber' && beat.mode === 'boring');

  let html = '';

  if (st === 'boring-shatter-chamber') {
    if (beat.mode === 'boring') {
      const m = sc.boring_mock || {};
      html = `
        <div class="boring-slide">
          <div class="b-top"><span>${esc(m.header || '学术汇报')}</span><span>01</span></div>
          <h1>${esc(m.title || '课题汇报')}</h1>
          <ul>${(m.bullets || []).map(b => `<li>${esc(b)}</li>`).join('')}</ul>
          <div class="boring-hint">[ 按空格 / 点击任意处，打破传统枯燥模板 → ]</div>
          <div class="b-foot"><span>${esc(m.footer || '')}</span><span>Microsoft PowerPoint · 默认模板</span></div>
        </div>
        <div class="select-box-snap" id="sel-snap">
          <span class="handle" style="left:-7px;top:-7px;"></span>
          <span class="handle" style="right:-7px;top:-7px;"></span>
          <span class="handle" style="left:-7px;bottom:-7px;"></span>
          <span class="handle" style="right:-7px;bottom:-7px;"></span>
        </div>`;
    } else {
      html = `
        <div class="c-top fade-in" style="width:880px;right:auto;"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
        <div class="fade-in" style="position:absolute;left:84px;top:140px;width:64px;height:4px;background:var(--danger);border-radius:2px;"></div>
        <div class="fade-in" style="position:absolute;left:84px;top:164px;width:880px;font-family:var(--font-mono);font-size:16px;font-weight:600;color:var(--primary);letter-spacing:0.12em;">${esc(beat.eyebrow || '')}</div>
        <h1 class="fade-in" style="position:absolute;left:84px;top:210px;width:880px;margin:0;font-size:58px;font-weight:700;color:#FFFFFF;line-height:1.22;letter-spacing:-0.025em;">${beat.headline || ''}</h1>
        <p class="fade-in" style="position:absolute;left:84px;top:442px;width:868px;margin:0;font-size:21px;color:#C7C7CC;line-height:1.58;">${beat.sub || ''}</p>
        ${renderKPIHtml(beat.kpis, 'left:84px;top:586px;width:880px;')}
        <div class="fade-in" style="position:absolute;left:84px;bottom:76px;width:880px;border-top:1px solid rgba(255,255,255,0.16);padding-top:16px;font-size:15.5px;color:#A1A1A6;line-height:1.75;">${beat.meta || ''}</div>
      `;
    }
  }

  else if (st === 'optical-tower') {
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${beat.callouts ? renderKPIHtml(beat.callouts, 'left:84px;top:834px;width:1752px;') : ''}
    `;
  }

  else if (st === 'retort-flow-3d') {
    const zones = sc.zones || [];
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      <div class="fade-in" style="position:absolute;right:84px;top:198px;padding:7px 18px;border-radius:999px;background:rgba(12,16,24,0.88);border:1px solid ${esc(beat.badge_color || '#2997FF')};font-family:var(--font-mono);font-size:14.5px;font-weight:700;color:${esc(beat.badge_color || '#2997FF')};">${esc(beat.badge || '')}</div>
      ${renderKPIHtml(beat.kpis || zones.map((z,i) => ({label: z.name, value: z.span, sub: z.detail, color: ['#FF7A2F','#F59E0B','#2997FF'][i%3]})), 'left:84px;top:796px;width:1752px;')}
    `;
  }

  else if (st === 'split-worlds-drag') {
    const lw = sc.left_world || {};
    const rw = sc.right_world || {};
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>

      <!-- Left Clipped World Telemetry -->
      <div id="split-left-panel" style="position:absolute;inset:0;pointer-events:none;">
        <div style="position:absolute;left:84px;top:256px;width:760px;">
          <div style="font-family:var(--font-mono);font-size:14px;font-weight:700;color:#FF7A2F;letter-spacing:0.12em;">${esc(lw.tag || '')}</div>
          <div style="font-size:64px;font-weight:700;color:#FFFFFF;margin-top:12px;line-height:1.08;">${esc(lw.headline || '')}</div>
          <div style="margin-top:24px;display:flex;flex-direction:column;gap:14px;">
            ${(lw.metrics || []).map(m => `<div style="border-left:3px solid #E8453C;padding-left:16px;font-size:21px;color:#F8D7DA;">${esc(m)}</div>`).join('')}
          </div>
        </div>
      </div>

      <!-- Right Clipped World Telemetry -->
      <div id="split-right-panel" style="position:absolute;inset:0;pointer-events:none;">
        <div style="position:absolute;right:84px;top:256px;width:760px;text-align:right;">
          <div style="font-family:var(--font-mono);font-size:14px;font-weight:700;color:#64D2FF;letter-spacing:0.12em;">${esc(rw.tag || '')}</div>
          <div style="font-size:64px;font-weight:700;color:#FFFFFF;margin-top:12px;line-height:1.08;">${esc(rw.headline || '')}</div>
          <div style="margin-top:24px;display:flex;flex-direction:column;gap:14px;align-items:flex-end;">
            ${(rw.metrics || []).map(m => `<div style="border-right:3px solid #2997FF;padding-right:16px;font-size:21px;color:#E0F2FE;">${esc(m)}</div>`).join('')}
          </div>
        </div>
      </div>

      ${beat.image_uri ? `
        <div class="white-fig-frame fade-in interactive" style="position:absolute;left:50%;transform:translateX(-50%);bottom:88px;width:1060px;height:410px;">
          <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
        </div>` : ''}
    `;
  }

  else if (st === 'mesh-constellation') {
    const layers = sc.layers || [];
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${beat.show_figure && beat.image_uri ? `
        <div class="white-fig-frame fade-in" style="position:absolute;left:620px;top:226px;width:1216px;height:556px;">
          <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
        </div>
        ${renderKPIHtml(beat.kpis, 'left:84px;top:814px;width:1752px;')}
      ` : `
        <div class="fade-in" style="position:absolute;left:84px;top:768px;width:1752px;display:grid;grid-template-columns:repeat(6,1fr);gap:18px;">
          ${layers.map(l => `
            <div style="border-top:3px solid ${esc(l.color)};padding-top:14px;">
              <div style="font-family:var(--font-mono);font-size:12.5px;color:${esc(l.color)};font-weight:700;">${esc(l.tag)}</div>
              <div style="font-size:20px;font-weight:600;color:#fff;margin-top:6px;">${esc(l.title)}</div>
              <div style="font-size:14px;color:#A1A1A6;margin-top:5px;line-height:1.45;">${esc(l.desc)}</div>
            </div>`).join('')}
        </div>
      `}
    `;
  }

  else if (st === 'radial-flux-eds') {
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      <div style="position:absolute;left:84px;top:890px;width:620px;font-family:var(--font-mono);font-size:14px;color:#C7C7CC;border-top:1px solid rgba(255,255,255,0.18);padding-top:14px;">
        <span style="color:#FF7A2F;">上半圆冲刷 33.4</span> &nbsp;vs&nbsp; <span style="color:#64D2FF;">下半圆影区 11.4 mmol/(m²·s)</span> &nbsp;→&nbsp; <strong style="color:#fff;">2.94× 实拍偏析</strong>
      </div>
      ${beat.image_uri ? `
        <div class="white-fig-frame fade-in" style="position:absolute;left:760px;top:222px;width:1076px;height:732px;">
          <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
        </div>
      ` : renderKPIHtml(beat.kpis, 'left:760px;top:360px;width:1076px;flex-direction:column;gap:28px;border-top:none;')}
    `;
  }

  else if (st === 'scaleup-cascade') {
    const steps = sc.steps || [];
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      <div class="fade-in" style="position:absolute;left:84px;top:694px;width:1752px;border-top:1px solid rgba(255,255,255,0.18);padding-top:24px;display:grid;grid-template-columns:repeat(4,1fr);gap:28px;">
        ${steps.map((s,i) => `
          <div>
            <div style="font-family:var(--font-mono);font-size:13px;font-weight:700;color:${esc(s.color)};letter-spacing:0.08em;">0${i+1} · ${esc(s.tag)}</div>
            <div style="font-size:22px;font-weight:600;color:#fff;margin-top:6px;">${esc(s.title)}</div>
            <div style="font-size:15px;color:#A1A1A6;margin-top:6px;line-height:1.55;">${esc(s.desc)}</div>
          </div>`).join('')}
      </div>
    `;
  }

  else if (st === 'holo-software-stage') {
    const wins = beat.windows || [];
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${wins.length ? `
        <div class="fade-in" style="position:absolute;left:84px;top:220px;width:1752px;display:grid;grid-template-columns:repeat(${wins.length},1fr);gap:28px;">
          ${wins.map(w => `
            <div class="glass-frame" style="height:546px;overflow:hidden;">
              <div class="mac-bar">
                <span class="mac-dot" style="background:#FF5F56;"></span>
                <span class="mac-dot" style="background:#FFBD2E;"></span>
                <span class="mac-dot" style="background:#27C93F;"></span>
                <span style="margin-left:8px;font-family:var(--font-mono);font-size:13px;color:${esc(w.color || '#2997FF')};">${esc(w.title)}</span>
              </div>
              <div style="height:500px;padding:12px;display:flex;align-items:center;justify-content:center;">
                ${w.image_uri ? `<img src="${w.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;border-radius:6px;" />` : ''}
              </div>
            </div>`).join('')}
        </div>
      ` : ''}
      ${beat.team ? `
        <div class="fade-in" style="position:absolute;left:84px;top:232px;width:1040px;display:grid;grid-template-columns:1fr 1fr;gap:24px;">
          ${beat.team.map(m => `
            <div style="border-left:3px solid #2997FF;padding:8px 0 8px 20px;">
              <div style="font-size:23px;font-weight:600;color:#fff;">${esc(m.name)} <span style="font-size:14.5px;color:#64D2FF;font-weight:500;">${esc(m.role)}</span></div>
              <div style="font-size:15.5px;color:#C7C7CC;margin-top:8px;line-height:1.58;">${esc(m.duty)}</div>
            </div>`).join('')}
        </div>
        <div class="glass-frame fade-in" style="position:absolute;right:84px;top:232px;width:660px;padding:28px 32px;border-top:3px solid #E8453C;">
          <div style="font-family:var(--font-mono);font-size:13.5px;color:#E8453C;font-weight:700;letter-spacing:0.1em;">BUDGET · 2,000 元精益启动经费</div>
          <div style="margin-top:20px;display:flex;flex-direction:column;gap:16px;">
            ${(beat.budget || []).map(b => `
              <div>
                <div style="display:flex;justify-content:space-between;font-size:16px;color:#F1F5F9;margin-bottom:6px;">
                  <span>${esc(b.name)}</span><strong style="font-family:var(--font-mono);color:${esc(b.color)};">${esc(b.amount)} (${b.pct}%)</strong>
                </div>
                <div style="height:8px;background:rgba(255,255,255,0.10);border-radius:4px;overflow:hidden;">
                  <div style="width:${b.pct}%;height:100%;background:${esc(b.color)};border-radius:4px;"></div>
                </div>
              </div>`).join('')}
          </div>
          <div style="margin-top:20px;padding-top:16px;border-top:1px solid rgba(255,255,255,0.14);font-size:15px;color:#A1A1A6;line-height:1.6;">${esc(beat.mentor || '')}</div>
        </div>
      ` : ''}
      ${renderKPIHtml(beat.kpis, 'left:84px;top:794px;width:1752px;')}
    `;
  }

  else if (st === 'titanium-eclipse-finale') {
    html = `
      <div class="c-top"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
      <div class="fade-in" style="position:absolute;left:96px;right:96px;top:116px;text-align:center;">
        <div style="font-family:var(--font-mono);font-size:15.5px;font-weight:600;color:var(--primary);letter-spacing:0.18em;margin-bottom:16px;">${esc(beat.eyebrow || '')}</div>
        <h1 style="margin:0;font-size:66px;font-weight:700;color:#FFFFFF;line-height:1.18;letter-spacing:-0.025em;">${beat.headline || ''}</h1>
        <p style="margin:18px auto 0 auto;max-width:1180px;font-size:21px;color:#C7C7CC;line-height:1.5;">${beat.sub || ''}</p>
      </div>
      ${renderKPIHtml(beat.kpis, 'left:180px;top:418px;width:1560px;')}
      <div class="fade-in" style="position:absolute;left:88px;right:88px;bottom:68px;display:flex;justify-content:space-between;align-items:flex-end;">
        <div>
          <div style="font-size:34px;font-weight:600;color:#FFFFFF;">${esc(beat.thanks || '感谢各位评审专家聆听，恳请批评指正！')}</div>
          <div style="font-size:16px;color:#C7C7CC;margin-top:6px;">${esc(beat.footer_left || '')}</div>
        </div>
        <div style="text-align:right;font-family:var(--font-mono);font-size:14px;color:#D1D1D6;line-height:1.75;">
          ${beat.footer_right || ''}
        </div>
      </div>
    `;
  }

  // Sync optional 2K photorealistic hero plate behind particle layer (z-index: 1)
  const hp = document.getElementById('hero-parallax');
  if (hp) {
    if (beat.hero_image_uri) {
      hp.style.backgroundImage = `url('${beat.hero_image_uri}')`;
      hp.style.opacity = '1';
    } else {
      hp.style.opacity = '0';
    }
  }
  viewportEl.innerHTML = html;
  if (st === 'split-worlds-drag') syncSplitTextClipping();
  updateHUD();
}

function updateHUD() {
  const sc = DECK.scenes[state.sceneIdx];
  const totalBeats = sc.beats.length;
  hudCounter.textContent = `${String(state.sceneIdx + 1).padStart(2,'0')} / ${String(DECK.scenes.length).padStart(2,'0')} · BEAT ${state.beatIdx + 1}/${totalBeats}`;
  const pct = ((state.sceneIdx + (state.beatIdx + 1) / totalBeats) / DECK.scenes.length) * 100;
  hudProgBar.style.width = `${pct.toFixed(1)}%`;

  const beat = sc.beats[state.beatIdx] || sc.beats[0];
  notesText.textContent = beat.notes || '（本节拍无备注）';
  const elapsedSec = Math.floor((Date.now() - state.startTime) / 1000);
  const mm = String(Math.floor(elapsedSec / 60)).padStart(2, '0');
  const ss = String(elapsedSec % 60).padStart(2, '0');
  notesMeta.innerHTML = `ACT ${state.sceneIdx + 1} / ${DECK.scenes.length}<br>已用时 ${mm}:${ss}`;
}
setInterval(() => { if (notesPanel.classList.contains('open')) updateHUD(); }, 1000);

function playTransition(kind) {
  transEl.style.transition = 'none';
  transEl.style.opacity = '0.92';
  transEl.style.transform = kind === 'portal-in' ? 'scale(1.12)' : (kind === 'tear' ? 'translateX(4%)' : 'scale(1)');
  requestAnimationFrame(() => {
    transEl.style.transition = 'opacity 0.48s cubic-bezier(0.22,1,0.36,1), transform 0.48s cubic-bezier(0.22,1,0.36,1)';
    transEl.style.opacity = '0';
    transEl.style.transform = 'scale(1)';
  });
}

function goTo(sIdx, bIdx = 0) {
  const clampedS = Math.max(0, Math.min(DECK.scenes.length - 1, sIdx));
  const sc = DECK.scenes[clampedS];
  const clampedB = Math.max(0, Math.min(sc.beats.length - 1, bIdx));
  const changedScene = clampedS !== state.sceneIdx;
  const wasBoring = state.sceneIdx === 0 && state.beatIdx === 0 && sc.scene_type === 'boring-shatter-chamber' && clampedB === 1;

  if (wasBoring) {
    // Flash cobalt selection box for 160ms then SHATTER into live 3D chamber!
    const snap = document.getElementById('sel-snap');
    if (snap) snap.style.opacity = '1';
    setTimeout(() => {
      state.sceneIdx = clampedS;
      state.beatIdx = clampedB;
      state.beatAge = 0;
      triggerShatter();
      renderSceneOverlay();
    }, 170);
    return;
  }

  state.sceneIdx = clampedS;
  state.beatIdx = clampedB;
  state.beatAge = 0;
  if (changedScene) {
    state.sceneAge = 0;
    state.shatterTime = -1;
    playTransition(sc.transition || 'fade');
  }
  renderSceneOverlay();
}

function next() {
  const sc = DECK.scenes[state.sceneIdx];
  if (state.beatIdx + 1 < sc.beats.length) {
    goTo(state.sceneIdx, state.beatIdx + 1);
  } else if (state.sceneIdx + 1 < DECK.scenes.length) {
    goTo(state.sceneIdx + 1, 0);
  }
}

function prev() {
  if (state.beatIdx > 0) {
    goTo(state.sceneIdx, state.beatIdx - 1);
  } else if (state.sceneIdx > 0) {
    const prevSc = DECK.scenes[state.sceneIdx - 1];
    goTo(state.sceneIdx - 1, prevSc.beats.length - 1);
  }
}

// ============================================================================
// 5. Modals (Overview Grid, Q&A Backup Armor Drawer, Help)
// ============================================================================
function renderOverview() {
  const grid = document.getElementById('ov-grid');
  grid.innerHTML = DECK.scenes.map((s, idx) => `
    <button class="ov-card ${idx === state.sceneIdx ? 'active' : ''}" data-idx="${idx}">
      <div class="num">${esc(s.chapter)} · ${s.beats.length} BEATS</div>
      <div class="tt">${esc(s.title)}</div>
      <div class="tp">3D ENGINE: ${esc(s.scene_type)}</div>
    </button>
  `).join('');
  grid.querySelectorAll('.ov-card').forEach(btn => {
    btn.addEventListener('click', () => {
      overviewModal.classList.remove('open');
      goTo(Number(btn.dataset.idx), 0);
    });
  });
}

function renderBackup(idx = 0) {
  const backups = DECK.backups || [];
  if (!backups.length) return;
  state.backupIdx = Math.max(0, Math.min(backups.length - 1, idx));
  const tabsEl = document.getElementById('bk-tabs');
  tabsEl.innerHTML = backups.map((b, i) => `
    <button class="bk-tab ${i === state.backupIdx ? 'active' : ''}" data-bi="${i}">${esc(b.id)} · ${esc(b.title)}</button>
  `).join('');
  tabsEl.querySelectorAll('.bk-tab').forEach(btn => {
    btn.addEventListener('click', () => renderBackup(Number(btn.dataset.bi)));
  });

  const cur = backups[state.backupIdx];
  const contentEl = document.getElementById('bk-content');
  contentEl.innerHTML = `<div class="bk-grid">` + (cur.cards || []).map(c => `
    <div class="bk-card" style="border-top-color:${esc(c.color || '#2997FF')};">
      <h3>${esc(c.title)}</h3>
      ${c.body ? `<p>${c.body}</p>` : ''}
      ${c.bullets ? `<ul>${c.bullets.map(li => `<li>${li}</li>`).join('')}</ul>` : ''}
      ${c.table ? `<table class="bk-table"><thead><tr>${c.table.headers.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${c.table.rows.map(r => `<tr>${r.map(v => `<td>${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody></table>` : ''}
      ${c.image_uri ? `<img class="bk-fig" src="${c.image_uri}" />` : ''}
    </div>
  `).join('') + `</div>`;
}

// Wire controls
document.getElementById('btn-next').addEventListener('click', (e) => { e.stopPropagation(); next(); });
document.getElementById('btn-prev').addEventListener('click', (e) => { e.stopPropagation(); prev(); });
document.getElementById('btn-notes').addEventListener('click', (e) => { e.stopPropagation(); notesPanel.classList.toggle('open'); updateHUD(); });
document.getElementById('btn-overview').addEventListener('click', (e) => { e.stopPropagation(); renderOverview(); overviewModal.classList.toggle('open'); });
document.getElementById('ov-close').addEventListener('click', () => overviewModal.classList.remove('open'));
document.getElementById('btn-backup').addEventListener('click', (e) => { e.stopPropagation(); renderBackup(state.backupIdx); backupModal.classList.toggle('open'); });
document.getElementById('bk-close').addEventListener('click', () => backupModal.classList.remove('open'));
document.getElementById('btn-help').addEventListener('click', (e) => { e.stopPropagation(); helpModal.classList.toggle('open'); });
document.getElementById('btn-full').addEventListener('click', (e) => {
  e.stopPropagation();
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
  else document.exitFullscreen?.();
});

// Click anywhere on main stage advances beat (ignoring HUD / split handle / open modals)
fxCanvas.addEventListener('click', () => {
  if (overviewModal.classList.contains('open') || backupModal.classList.contains('open')) return;
  if (DECK.scenes[state.sceneIdx].scene_type === 'split-worlds-drag') return;
  next();
});

window.addEventListener('keydown', (e) => {
  bumpIdle();
  if (e.key === 'Escape') {
    overviewModal.classList.remove('open');
    backupModal.classList.remove('open');
    helpModal.classList.remove('open');
    return;
  }
  if (overviewModal.classList.contains('open') || backupModal.classList.contains('open')) return;
  if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); next(); }
  else if (e.key === 'ArrowLeft' || e.key === 'Backspace' || e.key === 'PageUp') { e.preventDefault(); prev(); }
  else if (e.key === 'n' || e.key === 'N') { notesPanel.classList.toggle('open'); updateHUD(); }
  else if (e.key === 'o' || e.key === 'O') { renderOverview(); overviewModal.classList.toggle('open'); }
  else if (e.key === 'b' || e.key === 'B') { renderBackup(state.backupIdx); backupModal.classList.toggle('open'); }
  else if (e.key === 'h' || e.key === 'H' || e.key === '?') { helpModal.classList.toggle('open'); }
  else if (e.key === 'f' || e.key === 'F') {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
    else document.exitFullscreen?.();
  }
  else if (e.key === '[') { state.splitX = Math.max(0.08, state.splitX - 0.06); updateSplitHandlePos(); syncSplitTextClipping(); }
  else if (e.key === ']') { state.splitX = Math.min(0.92, state.splitX + 0.06); updateSplitHandlePos(); syncSplitTextClipping(); }
  else if (/^[1-9]$/.test(e.key)) {
    const target = Number(e.key) - 1;
    if (target < DECK.scenes.length) goTo(target, 0);
  }
});

// ============================================================================
// 6. Main 60fps Render Loop
// ============================================================================
let lastTs = performance.now();
function tick(now) {
  const dt = Math.min(0.05, (now - lastTs) / 1000);
  lastTs = now;
  state.t += dt;
  state.sceneAge += dt;
  state.beatAge += dt;
  state.mouseX += (state.targetMouseX - state.mouseX) * Math.min(1, dt * 6);
  state.mouseY += (state.targetMouseY - state.mouseY) * Math.min(1, dt * 6);

  const sc = DECK.scenes[state.sceneIdx];
  const beat = sc.beats[state.beatIdx] || sc.beats[0];

  // Choose WebGL 2 shader mode per scene
  let glMode = 1;
  if (sc.scene_type === 'boring-shatter-chamber') {
    glMode = (beat.mode === 'boring' || beat.hero_image_uri) ? 4 : 0;
    const hp = document.getElementById('hero-parallax');
    if (hp) {
      const dx = (state.mouseX - 0.5) * -18;
      const dy = (state.mouseY - 0.5) * -12;
      hp.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0) scale(1.02)`;
    }
  }
  else if (sc.scene_type === 'titanium-eclipse-finale') glMode = 2;
  else if (sc.scene_type === 'split-worlds-drag') glMode = 3;
  else if (sc.scene_type === 'retort-flow-3d' || sc.scene_type === 'radial-flux-eds' || sc.scene_type === 'scaleup-cascade') glMode = 4;

  if (gl && glProg) {
    gl.viewport(0, 0, glCanvas.width, glCanvas.height);
    gl.useProgram(glProg);
    gl.uniform2f(glUniforms.uRes, glCanvas.width, glCanvas.height);
    gl.uniform1f(glUniforms.uTime, state.t);
    gl.uniform1i(glUniforms.uMode, glMode);
    gl.uniform1f(glUniforms.uSplit, state.splitX);
    gl.uniform2f(glUniforms.uMouse, state.mouseX, state.mouseY);
    gl.uniform1f(glUniforms.uBlend, state.flowBlend);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
  }

  drawSceneCanvas(sc, beat, dt);
  requestAnimationFrame(tick);
}

resize();
renderSceneOverlay();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""


def compile_cinema_3d_html(spec: dict[str, Any], *, base_dir: Path | None = None) -> str:
    """Compile a structured 3D Cinema Deck spec dict into a single offline HTML file."""
    resolved = _resolve_spec_images(spec, base_dir)
    pal = resolved.get("palette") or {}
    lang = html_lib.escape(str(resolved.get("lang") or "zh-CN"))
    title = html_lib.escape(str(resolved.get("title") or "3D Cinema Presentation"))
    deck_json = json.dumps(resolved, ensure_ascii=False).replace("</", "<\\/")

    out = HTML_TEMPLATE
    out = out.replace("__LANG__", lang)
    out = out.replace("__TITLE__", title)
    out = out.replace("__PRIMARY__", str(pal.get("primary") or "#2997FF"))
    out = out.replace("__HOT__", str(pal.get("hot") or "#FF6B2B"))
    out = out.replace("__DANGER__", str(pal.get("danger") or "#E8453C"))
    out = out.replace("__SUCCESS__", str(pal.get("success") or "#30D158"))
    out = out.replace("__CYAN__", str(pal.get("cyan") or "#64D2FF"))
    out = out.replace("__DECK_JSON__", deck_json)
    return out


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="Compile a single-file 60fps 3D Interactive Cinema HTML presentation.")
    parser.add_argument("--spec", help="Path to deck spec JSON file")
    parser.add_argument("--assets-dir", help="Optional base directory to resolve relative image_path entries")
    parser.add_argument("--demo", action="store_true", help="Compile the built-in zero-PII 3D cinema demo")
    parser.add_argument("--out", required=True, help="Output self-contained .html path")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.demo:
        spec = build_demo_spec()
        base_dir = None
    elif args.spec:
        spec_p = Path(args.spec).resolve()
        spec = json.loads(spec_p.read_text(encoding="utf-8"))
        base_dir = Path(args.assets_dir).resolve() if args.assets_dir else spec_p.parent
    else:
        raise SystemExit("Provide either --spec <deck_spec.json> or --demo")

    html_str = compile_cinema_3d_html(spec, base_dir=base_dir)
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(html_str, encoding="utf-8")

    res = {
        "ok": True,
        "out": str(out_p.resolve()),
        "scenes": len(spec.get("scenes") or []),
        "backups": len(spec.get("backups") or []),
        "bytes": out_p.stat().st_size,
    }
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Compiled 3D Cinema Deck ({res['scenes']} acts, {res['backups']} backups) -> {res['out']} ({res['bytes']/1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
