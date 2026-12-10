#!/usr/bin/env python3
"""Interactive 60fps Single-File 3D Cinema Presentation Engine for agy-oil-slide v3.1.0.

Inspired by *The Last Boring Slide*: compiles a structured JSON deck spec into a
100% self-contained, zero-CDN, offline-ready single HTML presentation with:

  - Strict visual restraint & academic rigor:
      * Zero CJK SimSun/Songti fallback inside monospace KPI values (automatic .cjk spans)
      * Unified semantic color tokens (--c-problem / --c-warn / --c-solution / --c-verified)
      * Mandatory data-source badges & hatched/dashed fill for simulated predictions vs measured data
      * Clean obsidian studio backdrop with subtle scientific isotherms (zero neon corner diagonals)
      * Dark-stage figure framing (.dark-fig-frame) for zero white-card glare in lecture halls
  - 13 domain-customizable real-time 60fps 3D / editorial scenes:
      1. boring-shatter-chamber : Fake boring traditional slide -> cobalt select-box shatter -> hero stage
      2. optical-tower          : Tufte-clean flat 2D bars with Y-axis, source-typed fills (exp/sim/lit)
      3. literature-matrix      : Swiss hairline literature benchmark matrix + research gap callout
      4. scaleup-cascade        : Proportional engineering retort cross-sections + 3 scientific questions
      5. retort-flow-3d         : Curved velocity-colored CFD streamlines, speed colorbar & flush thermal break
      6. split-worlds-drag      : Live draggable dual-world curtain with viewport-mapped clip-path
      7. geometry-wireframe     : Rotating 3D cylindrical retort + twin baffles + tetrahedral surface mesh
      8. mesh-constellation     : Backward-compatible alias upgraded to support cylindrical retort mesh
      9. roadmap-flow           : Connected horizontal engineering workflow + 3 numbered innovations
     10. dark-figure-stage      : Full-width obsidian figure stage with zero background clutter
     11. radial-flux-eds        : Asymmetric upper-biased (hotspot_bias) 3D flux disc + real teardown/EDS
     12. team-gantt             : Undergraduate modular division + M1-M12 Gantt + hairline budget table
     13. holo-software-stage    : Dark GUI showcase & quantified outcome checklist
     14. titanium-eclipse-finale: Real-time WebGL2 / Canvas2D-fallback eclipse horizon finale
  - Defense-room hardware hardening (v3.1.0):
      * Automatic WebGL2 failure fallback to Canvas2D (never blacks out on Win7 / Intel HD / 360 browser)
      * `?lite=1` low-spec GPU mode & automatic `document.hidden` RAF pause
      * Clicker-safe hotkeys: `Q` opens Q&A Backup Armor drawer; `B` toggles clean black-screen curtain
      * Auto-hiding HUD bar after 2.2s idle; 4:3 / 16:10 / 16:9 letterbox safe scaling
      * Structured teleprompter (N) with core script, anticipated Q&A, and overtime red-alert timer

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
    "literature-matrix",
    "scaleup-cascade",
    "retort-flow-3d",
    "split-worlds-drag",
    "geometry-wireframe",
    "mesh-constellation",
    "roadmap-flow",
    "dark-figure-stage",
    "radial-flux-eds",
    "team-gantt",
    "holo-software-stage",
    "titanium-eclipse-finale",
)


def _encode_image_data_uri(img_path: Path, *, max_width: int = 1920, jpeg_quality: int = 90) -> str:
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
            if im.mode in ("RGBA", "LA") or (im.width * im.height <= 2_100_000):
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
    """Recursively inline any `image_path` / `hero_image_path` / `bg_image_path` fields."""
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
    """Return a clean zero-PII science/engineering demo spec showcasing v3.1.0 rigor & features."""
    return {
        "title": "Thermal-Fluid Digital Twin — 3D Interactive Cinema Deck",
        "brand": "SCIENTIFIC KEYNOTE · 3D CINEMA ENGINE v3.1",
        "lang": "zh-CN",
        "target_minutes": 7,
        "palette": {
            "primary": "#2997FF",
            "hot": "#FF8A3D",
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
                "target_sec": 25,
                "boring_mock": {
                    "header": "年度科研立项汇报",
                    "title": "多物理场耦合建模与优化立项报告",
                    "bullets": [
                        "一、研究背景与国内外现状概述",
                        "二、关键科学问题与研究内容",
                        "三、前期预研基础与技术路线",
                        "四、进度安排、经费与预期成果",
                    ],
                    "footer": "汇报人：项目组  |  日期：2027",
                },
                "beats": [
                    {
                        "mode": "boring",
                        "notes": "停留不超过 2 秒，一句带过传统模板，按下空格撕裂画面进入 3D 反应腔。",
                        "qa_hint": "控制破冰节奏在 2 秒内，避免停留过久。",
                    },
                    {
                        "mode": "hero",
                        "eyebrow": "INTERACTIVE 3D SCIENTIFIC KEYNOTE · LIVE PHYSICS",
                        "headline": "多物理场耦合数字孪生<br>三维热力流场实时可视化",
                        "sub": "严格区分实测基础与立项预测目标，以 60fps 物理场可视化直击工业放大瓶颈。",
                        "kpis": [
                            {"label": "前期跨工况 MAE", "value": "2.38 pp", "sub": "误差压降 81.7%", "color": "#30D158", "source": "实测对账"},
                            {"label": "优化构型目标收得率", "value": "85.62%", "sub": "模型分辨率内无返熔", "color": "#2997FF", "source": "模拟预测"},
                            {"label": "基准耦合网格", "value": "97,504", "sub": "三档加密比 r > 1.32", "color": "#64D2FF", "source": "数值核验"},
                        ],
                        "meta": "按 → / Space 推进  ·  按 N 提词  ·  按 O 总览  ·  按 Q 专家备答  ·  按 B 黑屏",
                        "notes": "破框进入 3D 真空反应腔，一句话亮出立项前基础与立项期核心目标。",
                    },
                ],
            },
            {
                "id": "tower",
                "title": "研究背景：实测基准与模拟预测对照",
                "chapter": "02 / 背景与对照",
                "scene_type": "optical-tower",
                "transition": "portal-in",
                "target_sec": 45,
                "y_label": "金属回收/收得指标 (%)",
                "footnote": "口径说明：灰色柱为文献湿法浸出率（非同口径），实心蓝绿柱为中试火法实测，斜线虚框柱为三维模型预测值。",
                "bars": [
                    {"label": "文献路线 A", "value": 48.0, "source": "lit"},
                    {"label": "文献路线 B", "value": 60.0, "source": "lit"},
                    {"label": "基准试验 #1", "value": 52.2, "source": "exp"},
                    {"label": "紧孔中试 #2", "value": 72.7, "source": "exp"},
                    {"label": "优化方案 V3.2", "value": 85.6, "source": "sim", "highlight": True},
                ],
                "beats": [
                    {
                        "headline": "传统路线受限且放大试验存在显著波动",
                        "sub": "扁平 2D 柱图清晰区分文献基线与中试实测数据，避免跨口径混淆。",
                        "reveal_hero": False,
                        "notes": "先展示文献与实测基准的局限，再引出三维耦合预测方案。",
                    },
                    {
                        "headline": "分级流道与隔热环协同预测收得率达 85.6%",
                        "sub": "斜线虚框明确标注模型预测口径，待立项期工程验证。",
                        "reveal_hero": True,
                        "notes": "按下空格抬升预测柱，强调虚框代表模拟预测值。",
                    },
                ],
            },
            {
                "id": "retort",
                "title": "实时流场：高速射流 vs 均流层流",
                "chapter": "03 / 机理仿真",
                "scene_type": "retort-flow-3d",
                "transition": "fold",
                "target_sec": 45,
                "beats": [
                    {
                        "flow_mode": "jet",
                        "headline": "紧孔结构诱发 197 m/s 贴顶射流与前缘过热返熔",
                        "sub": "观察实时速度着色流线：红热高速气束贴顶穿透冷凝段导致逸散。",
                        "badge": "优化前 · 197 m/s 贴顶射流（实测诊断）",
                        "badge_color": "#E8453C",
                        "notes": "Beat 0 展示优化前的贴顶高速射流跑料现象。",
                    },
                    {
                        "flow_mode": "laminar",
                        "headline": "24.4% 错孔双板与 85 mm 隔热环将流速压降至 48.9 m/s",
                        "sub": "模拟预测壁温降至 399.8℃，模型分辨率内液相返熔区消失（<0.01%）。",
                        "badge": "优化后 · 48.9 m/s 均流层流（模拟预测）",
                        "badge_color": "#2997FF",
                        "notes": "Beat 1 实时切换为平稳的蓝色全周层流结晶状态。",
                    },
                ],
            },
            {
                "id": "split",
                "title": "双世界实时对比：过热跑料 vs 稳定结晶",
                "chapter": "04 / 交互对比",
                "scene_type": "split-worlds-drag",
                "transition": "tear",
                "target_sec": 45,
                "left_world": {
                    "tag": "BEFORE · 旧构型过热返熔（实测诊断）",
                    "headline": "482.1 ℃ 过热返熔",
                    "metrics": ["孔口峰值流速 198.4 m/s", "液相返熔死区 6.84%", "致密结晶占比 54.7%"],
                },
                "right_world": {
                    "tag": "AFTER · 新构型平稳结晶（模拟预测）",
                    "headline": "399.8 ℃ 稳定结晶",
                    "metrics": ["孔口峰值流速 48.9 m/s (-75.4%)", "模型分辨率内无返熔 (<0.01%)", "致密结晶提升至 70.5% (+15.8 pp)"],
                },
                "beats": [
                    {
                        "headline": "同一冷凝套筒，两种热力命运：过热返熔 vs 稳定结晶",
                        "sub": "支持鼠标拖拽中央分割线或按 [ / ] 微调，实时对比两种炉内物理场。",
                        "notes": "现场拖动分割线，演示红热返熔世界与蓝冷稳定结晶世界的边界。",
                    },
                ],
            },
            {
                "id": "wireframe",
                "title": "三维罐体线框与六场物理机制",
                "chapter": "05 / 耦合建模",
                "scene_type": "geometry-wireframe",
                "transition": "portal-in",
                "target_sec": 45,
                "layers": [
                    {"tag": "FIELD 01", "title": "非均匀导热", "desc": "床层等效导热 0.56–0.64 W/(m·K)", "color": "#FF8A3D"},
                    {"tag": "FIELD 02", "title": "内腔漫射辐射", "desc": "32 方向表面辐射，能量偏 <0.76%", "color": "#F59E0B"},
                    {"tag": "FIELD 03", "title": "JMAK 缩核动力学", "desc": "扩散受限延伸指数 n=0.86", "color": "#64D2FF"},
                    {"tag": "FIELD 04", "title": "稀薄滑移流", "desc": "Maxwell 滑移与动态腔压", "color": "#2997FF"},
                    {"tag": "FIELD 05", "title": "气-液/固双分支相变", "desc": "419.53℃ 分界 Hertz–Knudsen 凝结", "color": "#E8453C"},
                    {"tag": "FIELD 06", "title": "高温壳体蠕变", "desc": ">760℃ 割线蠕变松弛校核", "color": "#30D158"},
                ],
                "beats": [
                    {
                        "headline": "基于真实几何构筑六场耦合模型，独立开展三档网格核验",
                        "sub": "移动鼠标旋转三维卧式炉罐线框；底部六栏对应炉内六项真实物理机制。",
                        "notes": "强调六大物理场与网格验证体系清晰解耦。",
                    }
                ],
            },
            {
                "id": "finale",
                "title": "尾声：数字孪生赋能绿色工业放大",
                "chapter": "06 / 结语",
                "scene_type": "titanium-eclipse-finale",
                "transition": "daybreak",
                "target_sec": 30,
                "beats": [
                    {
                        "eyebrow": "DIGITAL TWIN × GREEN ENGINEERING",
                        "headline": "以多物理场数字孪生<br>推进工业单元安全放大",
                        "sub": "聚焦 50 kg 工业尺度放大难题，扎实完成 12 个月立项研究任务。",
                        "kpis": [
                            {"label": "前期实测误差", "value": "2.38 pp", "sub": "立项期冲刺 <1.5 pp", "color": "#30D158", "source": "实测 / 目标"},
                            {"label": "预测套筒峰温", "value": "399.8 ℃", "sub": "低于 419.53℃ 熔点红线", "color": "#2997FF", "source": "模拟预测"},
                            {"label": "工业放大目标", "value": "50 kg", "sub": "Ø500 内冷盘帕累托寻优", "color": "#64D2FF", "source": "立项主攻"},
                        ],
                        "thanks": "感谢各位评审专家聆听，恳请批评指正",
                        "footer_left": "3D 实时交互演示引擎 · agy-oil-slide v3.1",
                        "footer_right": "按 Q 键呼出专家 Q&A 备答装甲  |  按 B 键黑屏",
                        "notes": "收尾致谢，准备按 Q 键应答评委提问。",
                    }
                ],
            },
        ],
        "backups": [
            {
                "id": "Q1",
                "title": "控制方程与三档网格加密核验",
                "cards": [
                    {
                        "title": "核心物理方程与守恒边界",
                        "color": "#2997FF",
                        "bullets": [
                            "<strong>扩散受限 JMAK 缩核动力学：</strong><i>X</i><sub>Zn</sub> = <i>X</i><sub>ceil</sub>(<i>T</i>) · [1 − exp(−(<i>k</i> · <i>t</i><sub>eff</sub>)<sup>0.86</sup>)]",
                            "<strong>守恒检验：</strong>能量守恒偏差 &lt; 0.76%，全残差 &lt; 10<sup>−4</sup>。",
                        ],
                    },
                    {
                        "title": "ASME V&V 20 三档网格加密规格",
                        "color": "#30D158",
                        "table": {
                            "headers": ["网格档位", "四面体单元", "加密比 r", "状态"],
                            "rows": [
                                ["粗网格", "42,406", "—", "已完成"],
                                ["基准网格", "97,504", "r₃₂ = 1.320", "当前选用"],
                                ["细网格", "244,296", "r₂₁ = 1.358", "立项期补算 GCI% 与阶数 p"],
                            ],
                        },
                    },
                ],
                "jumps": [
                    {"q": "问流场与返熔机制", "scene": 2},
                    {"q": "问双世界对比", "scene": 3},
                    {"q": "问六场耦合架构", "scene": 4},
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
  /* Semantic palette tokens (v3.1.0 E5): Red=Problem ONLY, Blue=Solution, Green=Verified */
  --c-problem: __DANGER__;
  --c-warn: __HOT__;
  --c-solution: __PRIMARY__;
  --c-verified: __SUCCESS__;
  --c-cyan: __CYAN__;
  --c-neutral: #94A3B8;
  --primary: __PRIMARY__;
  --hot: __HOT__;
  --danger: __DANGER__;
  --success: __SUCCESS__;
  --cyan: __CYAN__;
  --panel: rgba(10, 14, 22, 0.94);
  --font-display: "PingFang SC", "Microsoft YaHei", "SF Pro Display", "Segoe UI", "Noto Sans CJK SC", system-ui, sans-serif;
  --font-mono: "SF Mono", "JetBrains Mono", "Consolas", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", ui-monospace, sans-serif;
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
.cjk { font-family: var(--font-display); font-weight: 500; letter-spacing: 0.01em; }

/* Full-bleed live 60fps 3D / WebGL2 (with Canvas2D fallback) layers */
#gl-bg, #fx-canvas {
  position: fixed; inset: 0; width: 100%; height: 100%; display: block;
}
#gl-bg { z-index: 1; }
#fx-canvas { z-index: 2; }

/* Crisp editorial typography & interactive overlay stage (4:3 / 16:10 / 16:9 letterbox-safe) */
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

/* Physical transition curtain & Clicker Blackout Curtain (B key) */
#transition-fx {
  position: fixed; inset: 0; z-index: 18; pointer-events: none; opacity: 0; background: #000;
}
#blackout-curtain {
  position: fixed; inset: 0; z-index: 45; background: #000; opacity: 0; pointer-events: none;
  transition: opacity 0.25s ease; display: flex; align-items: flex-end; justify-content: flex-end; padding: 24px 32px;
}
#blackout-curtain.open { opacity: 1; pointer-events: auto; }

/* Auto-hiding HUD chrome (completely hides after 2.2s idle in live presentation!) */
#hud-bar {
  position: fixed; left: 28px; right: 28px; bottom: 16px; z-index: 20;
  display: flex; align-items: center; justify-content: space-between;
  font-family: var(--font-mono); font-size: 12.5px; color: rgba(245,245,247,0.62);
  pointer-events: none; transition: opacity 0.4s ease, transform 0.35s ease;
}
body.idle #hud-bar { opacity: 0; transform: translateY(10px); }
body.idle #hud-bar .hud-left, body.idle #hud-bar .hud-right { pointer-events: none; }
#hud-bar.light-hud { color: #334155; }
#hud-bar.light-hud #hud-counter {
  background: rgba(255,255,255,0.90); color: #0F172A; padding: 3px 10px;
  border-radius: 999px; border: 1px solid #CBD5E1;
}
.hud-left, .hud-right { display: flex; align-items: center; gap: 10px; pointer-events: auto; }
.hud-btn {
  background: rgba(12, 16, 24, 0.78); border: 1px solid rgba(255,255,255,0.16);
  color: #E2E8F0; border-radius: 999px; padding: 5px 12px;
  font-family: var(--font-mono); font-size: 12px; cursor: pointer;
  backdrop-filter: blur(8px); transition: all 0.2s ease;
}
.hud-btn:hover { background: var(--c-solution); border-color: var(--c-solution); color: #fff; }
.hud-btn.accent { border-color: rgba(41,151,255,0.60); color: #64D2FF; }
.hud-progress {
  width: 136px; height: 3px; background: rgba(255,255,255,0.16); border-radius: 2px; overflow: hidden;
}
.hud-progress > i {
  display: block; height: 100%; width: 0%; background: var(--c-solution); transition: width 0.35s ease;
}

/* Fake boring traditional PPT slide (Act 1 Beat 0 — held <=2s) */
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
  margin: 68px 0 36px 0; font-size: 60px; font-weight: 700; color: #0F172A; line-height: 1.3;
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

/* Cobalt selection box snapping before shatter */
.select-box-snap {
  position: absolute; left: 92px; top: 72px; width: 1736px; height: 936px;
  border: 3px solid #2B5CFF; pointer-events: none; opacity: 0;
  box-shadow: 0 0 0 1px rgba(43,92,255,0.35), 0 0 42px rgba(43,92,255,0.28);
}
.select-box-snap .handle {
  position: absolute; width: 14px; height: 14px; background: #fff; border: 3px solid #2B5CFF;
}

/* Restrained Editorial Typography (v3.2.0: two-tone eye-anchor headlines + light/dark polarity) */
.c-top {
  position: absolute; left: 84px; right: 84px; top: 36px;
  display: flex; justify-content: space-between; align-items: center;
  font-family: var(--font-mono); font-size: 13px; letter-spacing: 0.1em; color: rgba(245,245,247,0.38);
}
.c-top .brand { color: rgba(245,245,247,0.44); font-weight: 500; }
.c-top.cover-top .brand { color: var(--c-solution); font-weight: 600; }
.c-headline {
  position: absolute; left: 84px; right: 84px; top: 74px; margin: 0;
  font-size: 42px; font-weight: 500; line-height: 1.2; letter-spacing: -0.015em; color: #FFFFFF;
  text-shadow: 0 4px 24px rgba(0,0,0,0.45);
}
.c-headline .dim { color: #8B97AA; font-weight: 400; }
.c-sub {
  position: absolute; left: 84px; right: 110px; top: 136px; margin: 0;
  font-size: 19px; font-weight: 400; line-height: 1.48; color: #9BA6B8;
  text-shadow: 0 2px 14px rgba(0,0,0,0.55);
}
.c-kpis {
  position: absolute; display: flex; border-top: 1px solid rgba(255,255,255,0.14); padding-top: 18px;
}
.c-kpi { flex: 1; padding: 0 22px 0 0; position: relative; }
.c-kpi + .c-kpi { padding-left: 24px; border-left: 1px solid rgba(255,255,255,0.12); }
.c-kpi .bar { width: 26px; height: 2.5px; border-radius: 2px; margin-bottom: 10px; }
.c-kpi .lbl-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.c-kpi .lbl { font-size: 14.5px; color: #9CA7B8; font-weight: 400; }
.c-kpi .src-tag {
  font-family: var(--font-mono); font-size: 12.5px; padding: 1px 7px; border-radius: 3px;
  border: 1px solid rgba(255,255,255,0.16); color: #B8C4D4; background: rgba(255,255,255,0.04);
}
.c-kpi .val { font-family: var(--font-mono); font-size: 38px; font-weight: 600; margin-top: 6px; line-height: 1.08; }
.c-kpi .sub { font-size: 14px; color: #8591A4; margin-top: 6px; line-height: 1.42; }

/* Cold Ceramic-White Architectural Breathing Polarity (v3.2.0 Light Slides!) */
#slide-viewport.light-slide { color: #0F172A; }
#slide-viewport.light-slide .c-top { color: rgba(15,23,42,0.48); }
#slide-viewport.light-slide .c-top .brand { color: #1E40AF; font-weight: 600; }
#slide-viewport.light-slide .c-headline { color: #0F172A; text-shadow: none; }
#slide-viewport.light-slide .c-headline .dim { color: #64748B; font-weight: 400; }
#slide-viewport.light-slide .c-sub { color: #475569; text-shadow: none; }
#slide-viewport.light-slide .swiss-table th {
  color: #334155; border-bottom: 1.5px solid #0F172A;
}
#slide-viewport.light-slide .swiss-table td {
  color: #1E293B; border-bottom: 1px solid #CBD5E1;
}
#slide-viewport.light-slide .swiss-table tr.highlight-row td {
  background: rgba(37, 99, 235, 0.08); color: #0F172A;
  border-top: 1.5px solid #2563EB; border-bottom: 1.5px solid #2563EB;
}
#slide-viewport.light-slide .gap-callout {
  background: rgba(30, 64, 175, 0.06) !important; color: #1E293B !important;
  border-left-color: #2563EB !important;
}

/* Borderless Floating Transparent-PNG Figure Stage (ZERO triple-nested boxes!) */
.floating-fig {
  display: flex; align-items: center; justify-content: center;
  background: transparent; border: none; padding: 0; overflow: hidden;
}
.eng-frame {
  background: #06090F; border: 1px solid rgba(148, 175, 210, 0.18);
  border-radius: 10px; overflow: hidden;
}
.eng-bar {
  height: 34px; border-bottom: 1px solid rgba(255,255,255,0.08);
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 16px; font-family: var(--font-mono); font-size: 12.5px; color: #7CC2E8;
  background: rgba(255,255,255,0.02);
}

/* Draggable Split-Screen Curtain */
.split-handle {
  position: fixed; top: 0; bottom: 0; width: 46px; margin-left: -23px; z-index: 12;
  cursor: ew-resize; display: none; align-items: center; justify-content: center;
  pointer-events: auto; touch-action: none;
}
.split-handle .line {
  position: absolute; top: 0; bottom: 0; width: 2px; left: 50%; margin-left: -1px;
  background: linear-gradient(180deg, rgba(255,255,255,0.18), #FFFFFF 45%, #2997FF 55%, rgba(255,255,255,0.18));
  box-shadow: 0 0 18px rgba(41,151,255,0.8);
}
.split-handle .knob {
  position: relative; width: 46px; height: 46px; border-radius: 23px;
  background: rgba(10, 14, 22, 0.92); border: 2px solid #FFFFFF;
  color: #FFFFFF; font-family: var(--font-mono); font-size: 15px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 6px 28px rgba(0,0,0,0.65), 0 0 22px rgba(41,151,255,0.6);
  transition: transform 0.15s ease;
}
.split-handle:hover .knob, .split-handle.dragging .knob { transform: scale(1.12); border-color: #2997FF; }
.split-drag-tip {
  position: absolute; top: 58%; left: 50%; transform: translateX(-50%);
  white-space: nowrap; background: rgba(10,14,22,0.86); border: 1px solid rgba(41,151,255,0.45);
  color: #E2E8F0; font-family: var(--font-mono); font-size: 12px; padding: 4px 10px;
  border-radius: 999px; margin-top: 30px; pointer-events: none;
}

/* Dark-Stage Scientific Figure Framing (zero white-card glare!) */
.dark-fig-frame {
  background: #080C14; border: 1px solid rgba(148, 179, 224, 0.22);
  border-radius: 14px; padding: 10px; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 18px 50px rgba(0,0,0,0.55); overflow: hidden;
}
.glass-frame {
  background: rgba(10, 14, 22, 0.88); border: 1px solid rgba(180, 206, 240, 0.22);
  border-radius: 14px; backdrop-filter: blur(10px);
}
.mac-bar {
  height: 36px; border-bottom: 1px solid rgba(255,255,255,0.10);
  display: flex; align-items: center; padding: 0 14px; gap: 7px;
}
.mac-dot { width: 9px; height: 9px; border-radius: 5px; display: inline-block; }

/* Swiss Hairline Editorial Table (Literature Matrix & Budget) */
.swiss-table { width: 100%; border-collapse: collapse; font-size: 16px; }
.swiss-table th {
  text-align: left; padding: 13px 14px; border-bottom: 1.5px solid rgba(255,255,255,0.28);
  font-family: var(--font-mono); font-size: 13.5px; font-weight: 600; color: #94A3B8; letter-spacing: 0.06em;
}
.swiss-table td {
  padding: 13px 14px; border-bottom: 1px solid rgba(255,255,255,0.10); color: #CBD5E1; line-height: 1.48; vertical-align: top;
}
.swiss-table tr.highlight-row td {
  background: rgba(41, 151, 255, 0.11); color: #FFFFFF; border-top: 1px solid rgba(41,151,255,0.45); border-bottom: 1.5px solid rgba(41,151,255,0.55);
}

/* Speaker notes teleprompter (N) */
#notes-panel {
  position: fixed; left: 0; right: 0; bottom: 0; z-index: 30;
  background: var(--panel); border-top: 1px solid rgba(255,255,255,0.18);
  padding: 18px 36px 24px 36px; display: none; grid-template-columns: 1fr 220px; gap: 28px;
  backdrop-filter: blur(14px);
}
#notes-panel.open { display: grid; }
#notes-text { margin: 0; font-size: 17px; line-height: 1.62; color: #F1F5F9; }
#notes-qa { margin: 8px 0 0 0; font-size: 14.5px; color: #93C5FD; line-height: 1.5; }
#notes-meta { font-family: var(--font-mono); font-size: 14px; color: #94A3B8; text-align: right; line-height: 1.8; }
#notes-meta .overtime { color: var(--c-problem); font-weight: 700; }

/* Overview grid (O) */
#overview-modal {
  position: fixed; inset: 0; z-index: 35; background: rgba(7, 9, 14, 0.96);
  display: none; overflow: auto; padding: 44px 56px;
}
#overview-modal.open { display: block; }
.ov-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.ov-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 18px; }
.ov-card {
  background: rgba(16, 20, 30, 0.92); border: 1px solid rgba(255,255,255,0.14);
  border-radius: 12px; padding: 18px 20px; cursor: pointer; text-align: left;
  transition: all 0.2s ease; color: #F5F5F7;
}
.ov-card:hover, .ov-card.active { border-color: var(--c-solution); transform: translateY(-2px); background: rgba(24,34,54,0.95); }
.ov-card .num { font-family: var(--font-mono); font-size: 12px; color: var(--c-solution); letter-spacing: 0.08em; }
.ov-card .tt { font-size: 17px; font-weight: 500; margin-top: 7px; line-height: 1.38; }
.ov-card .tp { font-family: var(--font-mono); font-size: 12px; color: #8E8E93; margin-top: 8px; }

/* Q&A Backup Armor Drawer (Q key — clicker-safe!) */
#backup-modal {
  position: fixed; inset: 0; z-index: 36; background: rgba(6, 9, 16, 0.96);
  display: none; overflow: auto; padding: 38px 56px; backdrop-filter: blur(16px);
}
#backup-modal.open { display: block; }
.bk-tabs { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
.bk-tab {
  background: rgba(18, 24, 36, 0.92); border: 1px solid rgba(255,255,255,0.16);
  color: #CBD5E1; border-radius: 8px; padding: 9px 16px; cursor: pointer;
  font-family: var(--font-mono); font-size: 13.5px; font-weight: 600;
}
.bk-tab.active { background: var(--c-solution); border-color: var(--c-solution); color: #fff; }
.bk-body { max-width: 1580px; margin: 0 auto; }
.bk-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(480px, 1fr)); gap: 22px; }
.bk-card {
  background: rgba(12, 16, 26, 0.94); border: 1px solid rgba(148,179,224,0.20);
  border-top: 2px solid var(--c-solution); border-radius: 12px; padding: 20px 24px;
}
.bk-card h3 { margin: 0 0 12px 0; font-size: 19px; font-weight: 500; color: #FFFFFF; }
.bk-card p, .bk-card li { font-size: 15px; color: #CBD5E1; line-height: 1.72; }
.bk-card ul { margin: 6px 0 0 0; padding-left: 20px; }
.bk-math {
  display: inline-block; font-family: "Cambria Math", "Times New Roman", Georgia, serif;
  font-size: 16.5px; color: #E2E8F0; background: rgba(41,151,255,0.08);
  padding: 2px 8px; border-radius: 5px; border: 1px solid rgba(41,151,255,0.22);
}
.bk-table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 14px; }
.bk-table th, .bk-table td { padding: 9px 10px; border-bottom: 1px solid rgba(255,255,255,0.12); text-align: left; }
.bk-table th { color: #64D2FF; font-family: var(--font-mono); font-size: 12.5px; }
.bk-fig { width: 100%; max-height: 360px; object-fit: contain; background: #080C14; border: 1px solid rgba(255,255,255,0.12); border-radius: 10px; padding: 6px; margin-top: 12px; }
.bk-jumps {
  margin-top: 22px; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.14);
  display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
}
.bk-jump-btn {
  background: rgba(255,255,255,0.05); border: 1px solid rgba(100,210,255,0.35); color: #E2E8F0;
  border-radius: 6px; padding: 6px 12px; font-size: 13px; cursor: pointer; font-family: var(--font-display);
}
.bk-jump-btn:hover { background: var(--c-solution); color: #fff; border-color: var(--c-solution); }

/* Shortcuts Help (H) */
#help-modal {
  position: fixed; right: 28px; bottom: 62px; z-index: 38;
  background: var(--panel); border: 1px solid rgba(255,255,255,0.18);
  border-radius: 12px; padding: 16px 22px; display: none;
  grid-template-columns: auto auto; gap: 8px 20px; font-size: 13.5px;
  backdrop-filter: blur(12px);
}
#help-modal.open { display: grid; }
#help-modal b { font-family: var(--font-mono); color: #64D2FF; }
#help-modal span { color: #CBD5E1; }

.fade-in { animation: fadeUp 0.5s cubic-bezier(0.22, 1, 0.36, 1) both; }
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(14px); }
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
<div id="blackout-curtain"><span style="font-family:var(--font-mono);font-size:12px;color:rgba(255,255,255,0.28);">黑屏暂停中 · 再按 B / ESC 恢复</span></div>

<div id="hud-bar">
  <div class="hud-left">
    <button class="hud-btn" id="btn-prev" title="上一节拍 (← / PageUp)">←</button>
    <button class="hud-btn" id="btn-next" title="下一节拍 (→ / Space / PageDown)">→</button>
    <span id="hud-counter">01 / 11 · BEAT 1/2</span>
    <div class="hud-progress"><i id="hud-prog-bar"></i></div>
  </div>
  <div class="hud-right">
    <button class="hud-btn" id="btn-notes" title="讲者提词与倒计时 (N)">N 提词</button>
    <button class="hud-btn" id="btn-overview" title="全部幕次总览 (O)">O 总览</button>
    <button class="hud-btn accent" id="btn-backup" title="评委 Q&A 备答装甲 (Q，防翻页笔冲突)">Q 专家备答</button>
    <button class="hud-btn" id="btn-full" title="全屏演示 (F)">F 全屏</button>
    <button class="hud-btn" id="btn-help" title="快捷键帮助 (H)">?</button>
  </div>
</div>

<div id="notes-panel">
  <div>
    <p id="notes-text"></p>
    <p id="notes-qa"></p>
  </div>
  <div id="notes-meta"></div>
</div>

<div id="overview-modal">
  <div class="ov-head">
    <h2 style="margin:0;font-size:24px;font-weight:500;">全部幕次导览（点击任意幕直达）</h2>
    <button class="hud-btn" id="ov-close">ESC 关闭</button>
  </div>
  <div class="ov-grid" id="ov-grid"></div>
</div>

<div id="backup-modal">
  <div class="bk-body">
    <div class="ov-head">
      <h2 style="margin:0;font-size:24px;font-weight:500;color:#64D2FF;">专家 Q&amp;A 备答装甲（按 Q 随时调阅，不与翻页笔 B 键冲突）</h2>
      <button class="hud-btn" id="bk-close">ESC 返回主舞台</button>
    </div>
    <div class="bk-tabs" id="bk-tabs"></div>
    <div id="bk-content"></div>
  </div>
</div>

<div id="help-modal">
  <b>Space / → / PageDown</b><span>下一节拍 / 下一幕（适配翻页笔）</span>
  <b>← / PageUp / Backspace</b><span>回退上一节拍 / 上一幕</span>
  <b>鼠标拖拽 / [ ]</b><span>双世界幕实时左右对比</span>
  <b>Q</b><span>呼出 / 关闭专家 Q&amp;A 备答装甲</span>
  <b>B</b><span>黑屏暂停幕布（兼容翻页笔黑屏键）</span>
  <b>N</b><span>讲者提词器 + 目标时长倒计时</span>
  <b>O</b><span>全部幕次总览快速跳转</span>
  <b>F / ?lite=1</b><span>全屏模式 / 低配核显轻量模式</span>
</div>

<script>
const DECK = __DECK_JSON__;
const URL_PARAMS = new URLSearchParams(window.location.search);
const LITE_MODE = URL_PARAMS.get('lite') === '1';

// ============================================================================
// 1. State, Scaling & Defense-Room Hardened Navigation Engine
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
  dragMoved: false,
  shatterTime: -1,
  shatterShards: [],
  flowBlend: 0,
  towerBlend: 0,
  hoverField: -1,
  startTime: Date.now(),
  backupIdx: 0,
  blackout: false,
  paused: false,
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
const blackoutEl = document.getElementById('blackout-curtain');
const notesPanel = document.getElementById('notes-panel');
const notesText = document.getElementById('notes-text');
const notesQa = document.getElementById('notes-qa');
const notesMeta = document.getElementById('notes-meta');
const overviewModal = document.getElementById('overview-modal');
const backupModal = document.getElementById('backup-modal');
const helpModal = document.getElementById('help-modal');

let W = window.innerWidth, H = window.innerHeight, DPR = Math.min(LITE_MODE ? 1.25 : 2, window.devicePixelRatio || 1);

function resize() {
  W = window.innerWidth;
  H = window.innerHeight;
  DPR = Math.min(LITE_MODE ? 1.25 : 2, window.devicePixelRatio || 1);
  glCanvas.width = Math.round(W * DPR);
  glCanvas.height = Math.round(H * DPR);
  fxCanvas.width = Math.round(W * DPR);
  fxCanvas.height = Math.round(H * DPR);
  const scale = Math.min(W / 1920, H / 1080);
  viewportEl.style.transform = `scale(${scale})`;
  updateSplitHandlePos();
  syncSplitTextClipping();
}
window.addEventListener('resize', resize);

// Pause RAF automatically when tab/window is hidden (prevents laptop fan spin)
document.addEventListener('visibilitychange', () => {
  state.paused = document.hidden;
  if (!state.paused) lastTs = performance.now();
});

// Idle HUD & cursor auto-hide after 2.2s (like The Last Boring Slide)
let idleTimer = null;
function bumpIdle() {
  document.body.classList.remove('idle');
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => {
    if (!overviewModal.classList.contains('open') && !backupModal.classList.contains('open') && !notesPanel.classList.contains('open')) {
      document.body.classList.add('idle');
    }
  }, 2200);
}
window.addEventListener('pointermove', (e) => {
  state.targetMouseX = e.clientX / Math.max(1, W);
  state.targetMouseY = e.clientY / Math.max(1, H);
  bumpIdle();
  if (state.draggingSplit) {
    state.dragMoved = true;
    state.splitX = Math.max(0.08, Math.min(0.92, e.clientX / Math.max(1, W)));
    updateSplitHandlePos();
    syncSplitTextClipping();
  }
});
window.addEventListener('pointerup', () => {
  if (state.draggingSplit) {
    state.draggingSplit = false;
    splitHandle.classList.remove('dragging');
    setTimeout(() => { state.dragMoved = false; }, 120);
  }
});

splitHandle.addEventListener('pointerdown', (e) => {
  e.stopPropagation();
  e.preventDefault();
  state.draggingSplit = true;
  state.dragMoved = false;
  splitHandle.classList.add('dragging');
});

function updateSplitHandlePos() {
  splitHandle.style.left = `${(state.splitX * 100).toFixed(2)}%`;
  splitHandle.setAttribute('aria-valuenow', String(Math.round(state.splitX * 100)));
}

// Viewport-mapped pixel-exact clip-path (fixes spillover at ANY drag pos & 4:3 / 16:10 / 16:9!)
function syncSplitTextClipping() {
  const leftEl = document.getElementById('split-left-panel');
  const rightEl = document.getElementById('split-right-panel');
  if (!leftEl || !rightEl) return;
  const rect = viewportEl.getBoundingClientRect();
  const sx = state.splitX * W;
  const vpFrac = rect.width > 1 ? Math.max(0, Math.min(1, (sx - rect.left) / rect.width)) : state.splitX;
  const pct = (vpFrac * 100).toFixed(2);
  const invPct = ((1 - vpFrac) * 100).toFixed(2);
  leftEl.style.clipPath = `inset(0 ${invPct}% 0 0)`;
  rightEl.style.clipPath = `inset(0 0 0 ${pct}%)`;
}

// ============================================================================
// 2. WebGL 2 Real-Time Optical Shader Backdrop + Automatic Canvas2D Fallback
// ============================================================================
let gl = null, glProg = null, glUniforms = {}, webglReady = false;
if (!LITE_MODE) {
  try {
    gl = glCanvas.getContext('webgl2', { antialias: true, alpha: false });
  } catch (_) { gl = null; }
}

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
uniform int uMode;       // 0=chamber, 1=obsidian-isotherm, 2=eclipse-horizon, 3=split-thermal, 4=void-dark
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
  vec2 par = (uMouse - 0.5) * vec2(0.03, -0.02);
  vec2 center = vec2(0.75, 0.50) + par;
  vec2 p = (uv - center) * vec2(asp, 1.0);
  float r = length(p);
  float ang = atan(p.y, p.x);

  vec3 col = vec3(0.0);
  float rings = smoothstep(0.52, 0.50, r) * smoothstep(0.22, 0.24, r);
  float groove = 0.5 + 0.5 * sin(r * 86.0);
  float brush = 0.86 + 0.14 * sin(ang * 56.0 + r * 18.0);
  float metalSpec = pow(max(0.0, cos(ang + 0.85 + sin(uTime * 0.35) * 0.2)), 3.0);
  vec3 steel = vec3(0.22, 0.25, 0.30) * (0.45 + 0.55 * groove) * brush;
  steel += vec3(0.50, 0.58, 0.68) * metalSpec * 0.60;
  col += steel * rings * 0.72;
  // Metallic silver-slate zinc inner sheen + subtle amber rear throat glow
  float coreMask = smoothstep(0.24, 0.21, r);
  float facet = fbm(p * 13.0 + vec2(cos(uTime * 0.25), sin(uTime * 0.25)));
  vec3 zinc = mix(vec3(0.18, 0.22, 0.27), vec3(0.52, 0.60, 0.68), facet);
  vec3 throat = vec3(0.85, 0.44, 0.16) * exp(-r * 8.0) * 0.55;
  col += (zinc * 0.75 + throat) * coreMask;
  float leftQuiet = smoothstep(0.47, 0.57, uv.x);
  return col * leftQuiet;
}

// Restrained obsidian stage with ultra-faint scientific isotherm contours (ZERO corner neon diagonals!)
vec3 renderObsidianIsotherm(vec2 uv) {
  float asp = uRes.x / uRes.y;
  vec2 p = (uv - vec2(0.5, 0.52)) * vec2(asp, 1.0);
  vec3 col = vec3(0.006, 0.009, 0.015);
  float r = length(p * vec2(0.75, 1.1));
  // Gentle radial studio lift near center-bottom
  col += vec3(0.012, 0.022, 0.042) * exp(-r * r * 1.8);
  // Subtle scientific thermal contour rings (alpha <= 0.04, never collides with headers!)
  float field = r * 4.5 + 0.12 * sin(p.x * 3.0 + uTime * 0.18);
  float iso = exp(-pow(abs(fract(field) - 0.5) / 0.018, 2.0));
  float fadeTop = smoothstep(0.90, 0.72, uv.y);
  col += vec3(0.16, 0.36, 0.62) * iso * 0.038 * fadeTop;
  return col;
}

vec3 renderEclipse(vec2 uv) {
  float asp = uRes.x / uRes.y;
  vec2 par = (uMouse - 0.5) * vec2(0.032, -0.015);
  float R = 2.42;
  // Slightly lifted horizon so bottom-left thanks text sits cleanly in deep obsidian contrast
  vec2 center = vec2(0.5 + par.x, 0.36 + par.y - R);
  vec2 p = (uv - center) * vec2(asp, 1.0);
  float d = length(p) - R;

  float t = smoothstep(0.18, 0.82, uv.x + 0.035 * sin(uTime * 0.38));
  vec3 tint = mix(vec3(0.28, 0.56, 0.86), vec3(0.86, 0.52, 0.30), t);
  float core = exp(-pow(d / 0.0045, 2.0));
  float inner = exp(-max(0.0, -d) * 8.2) * smoothstep(0.02, -0.002, d) * 0.42;
  float outer = exp(-max(0.0, d) * 26.0) * smoothstep(-0.002, 0.015, d) * 0.28;
  float zenith = exp(-pow((uv.x - 0.50) / 0.22, 2.0));

  vec3 col = vec3(0.004, 0.006, 0.010);
  col += tint * (inner + outer) * (0.94 + 0.06 * cos(uTime * 0.7));
  col += mix(tint, vec3(0.98, 0.98, 0.99), 0.48 + 0.32 * zenith) * core * 1.25;
  if (d > 0.22) col = vec3(0.004, 0.006, 0.010);
  // Subtle lower-floor darkness floor so footer typography stays 100% crisp
  float floorCalm = smoothstep(0.02, 0.16, uv.y);
  return mix(vec3(0.004, 0.006, 0.010), col, 0.25 + 0.75 * floorCalm);
}

// Cold Ceramic-White Architectural Light Studio Stage (uMode == 5)
vec3 renderCeramicLight(vec2 uv) {
  vec3 base = vec3(0.961, 0.969, 0.980); // #F5F7FA cool ceramic paper
  float lift = exp(-pow(length((uv - vec2(0.5, 0.78)) * vec2(1.1, 1.4)), 2.0) * 1.4);
  vec3 col = base + vec3(0.022, 0.024, 0.020) * lift;
  // Subtle architectural drafting hairlines
  float gx = exp(-pow(abs(fract(uv.x * 12.0) - 0.5) / 0.008, 2.0));
  float gy = exp(-pow(abs(fract(uv.y * 8.0) - 0.5) / 0.008, 2.0));
  col -= vec3(0.018, 0.022, 0.030) * max(gx, gy) * 0.35;
  return col;
}

vec3 renderSplitThermal(vec2 uv) {
  vec3 col = vec3(0.01, 0.012, 0.02);
  if (uv.x < uSplit) {
    float heatWave = fbm(vec2(uv.x * 4.8 - uTime * 0.75, uv.y * 3.8));
    float ceilingHot = exp(-pow((uv.y - 0.68) / 0.25, 2.0));
    float floorHot = exp(-pow((uv.y - 0.24) / 0.20, 2.0)) * 0.38;
    col = mix(vec3(0.055, 0.014, 0.012), vec3(0.36, 0.085, 0.028), ceilingHot * (0.65 + 0.50 * heatWave));
    col += vec3(0.92, 0.35, 0.10) * exp(-pow((uv.y - 0.64 - 0.025 * sin(uv.x * 8.0 - uTime * 2.6)) / 0.06, 2.0)) * 0.34;
    col += vec3(0.40, 0.08, 0.04) * floorHot;
  } else {
    float calmWave = fbm(vec2(uv.x * 3.2 - uTime * 0.22, uv.y * 3.0));
    float band = exp(-pow((uv.y - 0.48) / 0.32, 2.0));
    col = mix(vec3(0.008, 0.020, 0.046), vec3(0.038, 0.18, 0.38), band * (0.55 + 0.45 * calmWave));
    col += vec3(0.16, 0.58, 0.95) * exp(-pow((uv.y - 0.48) / 0.18, 2.0)) * 0.14;
  }
  float seam = exp(-pow((uv.x - uSplit) / 0.007, 2.0));
  col += vec3(0.35, 0.72, 1.0) * seam * 0.32;
  return col;
}

void main() {
  vec3 c = vec3(0.005, 0.008, 0.013);
  if (uMode == 0) c = renderChamber(vUv);
  else if (uMode == 1) c = renderObsidianIsotherm(vUv);
  else if (uMode == 2) c = renderEclipse(vUv);
  else if (uMode == 3) c = renderSplitThermal(vUv);
  else if (uMode == 5) c = renderCeramicLight(vUv);
  else c = vec3(0.005, 0.008, 0.013);
  fragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

function initWebGL() {
  if (!gl) return;
  try {
    const compile = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) return null;
      return s;
    };
    const vs = compile(gl.VERTEX_SHADER, VS_SRC);
    const fs = compile(gl.FRAGMENT_SHADER, FS_SRC);
    if (!vs || !fs) return;
    glProg = gl.createProgram();
    gl.attachShader(glProg, vs);
    gl.attachShader(glProg, fs);
    gl.linkProgram(glProg);
    if (!gl.getProgramParameter(glProg, gl.LINK_STATUS)) return;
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
    webglReady = true;
  } catch (_) {
    webglReady = false;
  }
}
initWebGL();

// Canvas2D fallback backdrop when WebGL2 is unavailable or ?lite=1 is active (zero black screens!)
function drawCanvas2DBackdrop(glMode) {
  if (glMode === 5) {
    ctx.fillStyle = '#F5F7FA'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(15,23,42,0.035)'; ctx.lineWidth = 1;
    for (let i = 1; i < 12; i++) {
      ctx.beginPath(); ctx.moveTo((W / 12) * i, 0); ctx.lineTo((W / 12) * i, H); ctx.stroke();
    }
    return;
  }
  if (glMode === 3) {
    const sx = state.splitX * W;
    const gL = ctx.createLinearGradient(0, 0, 0, H);
    gL.addColorStop(0, '#1A0705'); gL.addColorStop(0.35, '#4A1208'); gL.addColorStop(1, '#120605');
    ctx.fillStyle = gL; ctx.fillRect(0, 0, sx, H);
    const gR = ctx.createLinearGradient(0, 0, 0, H);
    gR.addColorStop(0, '#040B1A'); gR.addColorStop(0.5, '#0B2852'); gR.addColorStop(1, '#040A16');
    ctx.fillStyle = gR; ctx.fillRect(sx, 0, W - sx, H);
  } else if (glMode === 2) {
    ctx.fillStyle = '#030509'; ctx.fillRect(0, 0, W, H);
    const g = ctx.createRadialGradient(W * 0.5, H * 1.15, H * 0.35, W * 0.5, H * 1.15, H * 0.72);
    g.addColorStop(0, 'rgba(41,151,255,0.22)'); g.addColorStop(0.5, 'rgba(255,138,61,0.16)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(180,225,255,0.75)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(W * 0.5, H * 2.1, H * 1.42, Math.PI * 1.25, Math.PI * 1.75); ctx.stroke();
  } else {
    const g = ctx.createRadialGradient(W * 0.5, H * 0.55, 20, W * 0.5, H * 0.55, Math.max(W, H) * 0.72);
    g.addColorStop(0, '#0C1322'); g.addColorStop(1, '#04060A');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
}

// ============================================================================
// 3. Deterministic 60fps 3D Physics Particle & Engineering Geometry Simulators
// ============================================================================
const PARTICLES = Array.from({ length: 240 }, (_, i) => {
  const u = (i * 0.7548776662466927 + 0.13) % 1;
  const v = ((i * 0.5698402909980532 + 0.27) % 1) * 2 - 1;
  const s = (i * 0.6180339887498949 + 0.41) % 1;
  return {
    seed: s, u, v,
    speed: 0.72 + ((i * 0.38196601125) % 0.56),
    size: 1.6 + ((i * 0.46557123187) % 2.2),
  };
});

// Authentic horizontal cylindrical retort wireframe geometry (E9: cylinder + baffles + condenser sleeve)
const RETORT_RINGS = 11;
const RETORT_SEGS = 14;
const RETORT_PTS = [];
for (let ri = 0; ri < RETORT_RINGS; ri++) {
  const xNorm = -1.75 + (ri / (RETORT_RINGS - 1)) * 3.50; // -1.75..+1.75 (1690 mm scaled)
  const zone = xNorm < -0.20 ? 0 : (xNorm < 0.38 ? 1 : 2);
  for (let si = 0; si < RETORT_SEGS; si++) {
    const ang = (si / RETORT_SEGS) * Math.PI * 2;
    RETORT_PTS.push({
      x: xNorm, y: 0.62 * Math.sin(ang), z: 0.62 * Math.cos(ang),
      ri, si, zone,
    });
  }
}

function triggerShatter() {
  state.shatterTime = 0;
  state.shatterShards = [];
  const cols = 7, rows = 4;
  // Irregular triangulated glass/paper fracture shards (cinema-grade, no boxy grid tiles!)
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const x0 = c / cols, y0 = r / rows, x1 = (c + 1) / cols, y1 = (r + 1) / rows;
      const mx = x0 + (0.35 + ((c * 17 + r * 31) % 30) / 100) * (1 / cols);
      const my = y0 + (0.35 + ((c * 23 + r * 13) % 30) / 100) * (1 / rows);
      const tris = [
        [[x0, y0], [x1, y0], [mx, my]],
        [[x1, y0], [x1, y1], [mx, my]],
        [[x1, y1], [x0, y1], [mx, my]],
        [[x0, y1], [x0, y0], [mx, my]],
      ];
      for (const pts of tris) {
        const cx = (pts[0][0] + pts[1][0] + pts[2][0]) / 3 - 0.5;
        const cy = (pts[0][1] + pts[1][1] + pts[2][1]) / 3 - 0.5;
        state.shatterShards.push({
          pts, cx: cx + 0.5, cy: cy + 0.5,
          vx: cx * (2.6 + Math.random() * 2.2),
          vy: cy * (2.1 + Math.random() * 1.9) - 0.55,
          rot: (Math.random() - 0.5) * 7.2,
          delay: Math.hypot(cx, cy) * 0.16,
        });
      }
    }
  }
}

function drawMetallicHexPlate(cx, cy, r, rot, alpha) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(rot);
  const g = ctx.createLinearGradient(-r, -r, r, r);
  g.addColorStop(0, `rgba(226, 236, 246, ${alpha * 0.95})`);
  g.addColorStop(0.45, `rgba(148, 174, 198, ${alpha * 0.72})`);
  g.addColorStop(1, `rgba(54, 78, 108, ${alpha * 0.85})`);
  ctx.fillStyle = g;
  ctx.strokeStyle = `rgba(210, 234, 255, ${Math.min(1, alpha * 1.15)})`;
  ctx.lineWidth = 1.25;
  ctx.beginPath();
  for (let k = 0; k < 6; k++) {
    const a = k * Math.PI / 3;
    const vx = Math.cos(a) * r, vy = Math.sin(a) * r;
    if (k === 0) ctx.moveTo(vx, vy); else ctx.lineTo(vx, vy);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
  // Specular metallic facet ridge inside hex crystal
  ctx.strokeStyle = `rgba(255, 255, 255, ${alpha * 0.55})`;
  ctx.lineWidth = 0.8;
  ctx.beginPath();
  ctx.moveTo(-r * 0.55, -r * 0.3); ctx.lineTo(0, 0); ctx.lineTo(r * 0.6, -r * 0.25);
  ctx.moveTo(0, 0); ctx.lineTo(0, r * 0.65);
  ctx.stroke();
  ctx.restore();
}

function drawSceneCanvas(scene, beat, dt, glMode) {
  ctx.save();
  ctx.scale(DPR, DPR);
  ctx.clearRect(0, 0, W, H);
  if (!webglReady && !(scene.scene_type === 'boring-shatter-chamber' && beat.mode === 'boring')) {
    drawCanvas2DBackdrop(glMode);
  }
  const st = scene.scene_type;
  const t = state.t;
  const pScale = LITE_MODE ? 0.35 : 1.0;

  // 1. Boring slide fracture shatter + metallic zinc vapor dust
  if (st === 'boring-shatter-chamber') {
    if (beat.mode === 'hero') {
      const cx = W * 0.77 + (state.mouseX - 0.5) * W * 0.025;
      const cy = H * 0.50 - (state.mouseY - 0.5) * H * 0.018;
      const rad = Math.min(W, H) * 0.26;
      const cnt = Math.round(48 * pScale);
      for (let i = 0; i < cnt; i++) {
        const p = PARTICLES[i];
        const ang = t * (0.22 + p.speed * 0.28) + p.seed * Math.PI * 2;
        const rr = rad * (0.30 + 0.72 * p.u);
        const px = cx + Math.cos(ang) * rr;
        const py = cy + Math.sin(ang) * rr * 0.92;
        if (px < W * 0.52) continue;
        ctx.fillStyle = i % 4 === 0
          ? `rgba(255,152,78,${0.20 + 0.26 * Math.sin(t * 1.8 + i)})`
          : `rgba(196,220,242,${0.22 + 0.25 * Math.cos(t * 2.0 + i)})`;
        ctx.beginPath();
        ctx.arc(px, py, p.size * 0.85, 0, Math.PI * 2);
        ctx.fill();
      }
      if (state.shatterTime >= 0 && state.shatterTime < 1.15) {
        state.shatterTime += dt;
        for (const sh of state.shatterShards) {
          const k = Math.max(0, state.shatterTime - sh.delay);
          const alpha = k <= 0 ? 1 : Math.max(0, 1 - k * 1.35);
          if (alpha <= 0.01) continue;
          const ox = sh.cx * W, oy = sh.cy * H;
          const px = ox + sh.vx * W * k * 0.62;
          const py = oy + sh.vy * H * k * 0.62 + 0.5 * 1080 * k * k;
          const sc = Math.max(0.15, 1 - k * 0.65);
          ctx.save();
          ctx.translate(px, py);
          ctx.rotate(sh.rot * k);
          ctx.scale(sc, sc);
          ctx.fillStyle = `rgba(244, 247, 251, ${alpha})`;
          ctx.strokeStyle = `rgba(76, 142, 218, ${alpha * 0.72})`;
          ctx.lineWidth = 1.2;
          ctx.beginPath();
          sh.pts.forEach((pt, idx) => {
            const vx = pt[0] * W - ox, vy = pt[1] * H - oy;
            if (idx === 0) ctx.moveTo(vx, vy); else ctx.lineTo(vx, vy);
          });
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
          ctx.restore();
        }
      }
    }
  }

  // 2. Tufte-Clean Flat 2D Scientific Bar Chart (replaces misleading 3D bevels; E3 source typing!)
  else if (st === 'optical-tower') {
    const targetB = beat.reveal_hero ? 1 : 0;
    state.towerBlend += (targetB - state.towerBlend) * Math.min(1, dt * 4.8);
    const bars = scene.bars || [];
    const baseY = H * 0.69;
    const topY = H * 0.25;
    const maxH = baseY - topY;
    const leftX = W * 0.105;
    const rightX = W * 0.915;

    // Crisp Y-axis scale ticks (0% .. 100%)
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.16)';
    ctx.lineWidth = 1;
    ctx.font = '500 14px var(--font-mono)';
    ctx.fillStyle = '#8E98A8';
    ctx.textAlign = 'right';
    for (let v = 0; v <= 100; v += 20) {
      const gy = baseY - (v / 100) * maxH;
      ctx.beginPath(); ctx.moveTo(leftX, gy); ctx.lineTo(rightX, gy); ctx.stroke();
      ctx.fillText(`${v}%`, leftX - 14, gy + 5);
    }
    // Baseline & Y-axis spine
    ctx.strokeStyle = 'rgba(203, 213, 225, 0.36)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(leftX, topY - 12); ctx.lineTo(leftX, baseY); ctx.lineTo(rightX, baseY);
    ctx.stroke();

    // Source legend cleanly placed top-right of chart area
    const legY = topY - 16;
    const legs = [
      { txt: '文献湿法指标（不同口径）', fill: '#526072', hatch: false },
      { txt: '火法中试实测（粗锌毛重）', fill: '#4AB885', hatch: false },
      { txt: 'V3.2 三维模型预测（待验证）', fill: '#4C8EDA', hatch: true },
    ];
    let lx = rightX;
    ctx.font = '500 13.5px var(--font-display)';
    for (let li = legs.length - 1; li >= 0; li--) {
      const lg = legs[li];
      const tw = ctx.measureText(lg.txt).width;
      lx -= tw;
      ctx.fillStyle = '#CBD5E1';
      ctx.textAlign = 'left';
      ctx.fillText(lg.txt, lx, legY);
      lx -= 24;
      ctx.save();
      ctx.fillStyle = lg.hatch ? 'rgba(41,151,255,0.22)' : lg.fill;
      ctx.fillRect(lx, legY - 11, 16, 12);
      if (lg.hatch) {
        ctx.strokeStyle = '#64D2FF'; ctx.lineWidth = 1.3; ctx.setLineDash([3, 2]);
        ctx.strokeRect(lx, legY - 11, 16, 12); ctx.setLineDash([]);
      }
      ctx.restore();
      lx -= 26;
    }

    const n = bars.length || 1;
    const spanW = (rightX - leftX) * 0.94;
    const startX = leftX + (rightX - leftX) * 0.03;
    const stepW = spanW / n;
    const barW = Math.min(132, stepW * 0.54);

    bars.forEach((b, idx) => {
      const src = b.source || (b.highlight ? 'sim' : 'exp');
      const isSim = src === 'sim';
      const isLit = src === 'lit';
      const frac = isSim ? (0.12 + 0.88 * state.towerBlend) : Math.min(1, state.sceneAge * 1.8);
      const bh = (b.value / 100) * maxH * frac;
      const bx = startX + idx * stepW + (stepW - barW) * 0.5;
      const by = baseY - bh;

      ctx.save();
      if (isSim) {
        // Hatched + dashed outline strictly identifies simulated prediction!
        ctx.fillStyle = 'rgba(41, 151, 255, 0.24)';
        ctx.fillRect(bx, by, barW, bh);
        ctx.beginPath(); ctx.rect(bx, by, barW, bh); ctx.clip();
        ctx.strokeStyle = 'rgba(100, 210, 255, 0.52)';
        ctx.lineWidth = 2;
        for (let hx = -bh; hx < barW + bh; hx += 14) {
          ctx.beginPath(); ctx.moveTo(bx + hx, baseY); ctx.lineTo(bx + hx + bh, by); ctx.stroke();
        }
        ctx.restore();
        ctx.save();
        ctx.strokeStyle = '#64D2FF';
        ctx.lineWidth = 2.2;
        ctx.setLineDash([7, 4]);
        ctx.strokeRect(bx, by, barW, bh);
        ctx.setLineDash([]);
      } else {
        const g = ctx.createLinearGradient(bx, by, bx, baseY);
        if (isLit) {
          g.addColorStop(0, '#5E6D80'); g.addColorStop(1, '#2D3748');
        } else {
          g.addColorStop(0, '#4AB885'); g.addColorStop(1, '#1E5B42');
        }
        ctx.fillStyle = g;
        ctx.fillRect(bx, by, barW, bh);
      }
      ctx.restore();

      // Value + Source badge above bar (large legible projection font!)
      ctx.textAlign = 'center';
      if (!isSim || state.towerBlend > 0.25) {
        ctx.fillStyle = isSim ? '#7CC2E8' : (isLit ? '#CBD5E1' : '#8AD4B0');
        ctx.font = `600 ${isSim ? 26 : 22}px var(--font-mono)`;
        ctx.fillText(`${b.value.toFixed(1)}%`, bx + barW * 0.5, by - 14);
        if (isSim) {
          ctx.font = '500 13px var(--font-display)';
          ctx.fillStyle = '#93C5FD';
          ctx.fillText('模型预测', bx + barW * 0.5, by - 42);
        }
      }
      // Large >=18px X-axis label
      ctx.fillStyle = isSim ? '#FFFFFF' : '#CBD5E1';
      ctx.font = '500 17px var(--font-display)';
      ctx.fillText(b.label, bx + barW * 0.5, baseY + 30);
      ctx.fillStyle = '#8E98A8';
      ctx.font = '400 13px var(--font-display)';
      const tagMap = { lit: '文献湿法', exp: '中试实测', sim: 'COMSOL 预测' };
      ctx.fillText(b.sub_tag || tagMap[src] || '', bx + barW * 0.5, baseY + 52);
    });
  }

  // 3. Curved Velocity-Colored CFD Retort Streamline Simulator (P1-2.2 upgraded!)
  else if (st === 'retort-flow-3d') {
    const targetF = beat.flow_mode === 'laminar' ? 1 : 0;
    state.flowBlend += (targetF - state.flowBlend) * Math.min(1, dt * 3.8);
    const fb = state.flowBlend;

    const rx = W * 0.065, ry = H * 0.25, rw = W * 0.80, rh = H * 0.375;
    const z1End = rx + rw * (750 / 1690);
    const z2End = rx + rw * (1030 / 1690);

    // Outer 40 mm thick-wall machined stainless steel retort shell with CAD section hatching
    const shellGrad = ctx.createLinearGradient(rx, ry, rx, ry + rh);
    shellGrad.addColorStop(0, '#4A5668'); shellGrad.addColorStop(0.11, '#1B212C');
    shellGrad.addColorStop(0.89, '#171C26'); shellGrad.addColorStop(1, '#3F4B5C');
    ctx.fillStyle = shellGrad;
    ctx.beginPath(); ctx.roundRect(rx, ry, rw, rh, 12); ctx.fill();
    // Subtle 45-deg industrial section hatching inside 40 mm cast-steel wall thickness
    const wall = Math.max(16, rh * 0.095);
    ctx.save();
    ctx.beginPath(); ctx.roundRect(rx, ry, rw, rh, 12); ctx.clip();
    ctx.strokeStyle = 'rgba(203, 213, 225, 0.10)'; ctx.lineWidth = 1;
    for (let hx = -rh; hx < rw + rh; hx += 16) {
      ctx.beginPath(); ctx.moveTo(rx + hx, ry); ctx.lineTo(rx + hx + rh, ry + rh); ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = 'rgba(180,206,240,0.34)'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.roundRect(rx, ry, rw, rh, 12); ctx.stroke();

    const ix = rx + wall, iy = ry + wall, iw = rw - wall * 2, ih = rh - wall * 2;
    const cavGrad = ctx.createLinearGradient(ix, iy, ix + iw, iy);
    cavGrad.addColorStop(0, '#190B08'); cavGrad.addColorStop(0.42, '#130B09');
    cavGrad.addColorStop(0.55, '#08101C'); cavGrad.addColorStop(1, '#051222');
    ctx.fillStyle = cavGrad;
    ctx.fillRect(ix, iy, iw, ih);

    // Organic natural-repose sintered ZnO+C briquette heap (ZERO periodic grid dots!)
    const bedW = (z1End - ix) - 18;
    const bedGlow = ctx.createRadialGradient(ix + bedW * 0.48, iy + ih * 0.92, 10, ix + bedW * 0.48, iy + ih * 0.65, bedW * 0.72);
    bedGlow.addColorStop(0, 'rgba(222, 118, 48, 0.44)');
    bedGlow.addColorStop(0.58, 'rgba(165, 52, 24, 0.14)');
    bedGlow.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = bedGlow;
    ctx.fillRect(ix, iy, bedW + 18, ih);

    // Sintered bed silhouette + quasi-random briquette pebbles (no repeating columns!)
    ctx.fillStyle = 'rgba(72, 28, 16, 0.78)';
    ctx.beginPath();
    ctx.moveTo(ix + 6, iy + ih);
    ctx.quadraticCurveTo(ix + bedW * 0.25, iy + ih * 0.70, ix + bedW * 0.52, iy + ih * 0.72);
    ctx.quadraticCurveTo(ix + bedW * 0.85, iy + ih * 0.74, ix + bedW, iy + ih);
    ctx.closePath();
    ctx.fill();
    for (let p = 0; p < 62; p++) {
      const pu = (p * 0.7548776662 + 0.09) % 1;
      const pv = (p * 0.5698402909 + 0.17) % 1;
      const px = ix + 14 + pu * Math.max(20, bedW - 28);
      const arch = Math.sin(pu * Math.PI) * 0.24 + 0.04;
      const py = iy + ih - 7 - pv * ih * arch;
      const radP = 3.2 + (p % 4) * 0.9;
      ctx.fillStyle = `rgba(${175 + (p % 5) * 14}, ${78 + (p % 4) * 12}, 36, ${0.52 + 0.25 * pv})`;
      ctx.beginPath(); ctx.ellipse(px, py, radP * 1.25, radP * 0.85, (p * 0.7) % Math.PI, 0, Math.PI * 2); ctx.fill();
    }

    // Zone 2: Baffles + FLUSH-MOUNTED 85 mm white ceramic insulation collar (strictly inside 40 mm steel wall!)
    const b1x = z1End + 18;
    const b2x = z1End + (z2End - z1End) * 0.48;
    if (fb < 0.5) {
      ctx.fillStyle = '#94A3B8';
      ctx.fillRect(b1x, iy + ih * 0.22, 11, ih * 0.78);
    } else {
      for (const bx of [b1x, b2x]) {
        ctx.fillStyle = '#CBD5E1';
        ctx.fillRect(bx, iy, 9, ih);
        ctx.fillStyle = '#09111E';
        for (let hIdx = 0; hIdx < 6; hIdx++) {
          const hy = iy + 12 + hIdx * ((ih - 24) / 5.4);
          const hh = 5 + hIdx * 2.5;
          ctx.fillRect(bx - 1, hy, 11, hh);
        }
      }
      // Strictly flush inside the 40 mm steel wall thickness (ry+1 .. ry+wall-1)!
      const cerX = z2End - 24;
      ctx.fillStyle = `rgba(241, 245, 249, ${0.95 * fb})`;
      ctx.fillRect(cerX, ry + 1, 24, wall - 2);
      ctx.fillRect(cerX, ry + rh - wall + 1, 24, wall - 2);
      ctx.strokeStyle = 'rgba(100,210,255,0.85)'; ctx.lineWidth = 1;
      ctx.strokeRect(cerX, ry + 1, 24, wall - 2);
      ctx.strokeRect(cerX, ry + rh - wall + 1, 24, wall - 2);
    }

    // Condenser inner sleeve thermal indicator strip
    const sleeveW = (ix + iw) - z2End;
    ctx.fillStyle = fb < 0.5 ? `rgba(232, 69, 60, ${0.52 * (1 - fb)})` : `rgba(41, 151, 255, ${0.46 * fb})`;
    ctx.fillRect(z2End, iy, sleeveW, 7);
    ctx.fillRect(z2End, iy + ih - 7, sleeveW, 7);

    // Smooth curved velocity-colored CFD streamlines with continuous C1 transition across z1End!
    const streamlineCount = Math.round(115 * pScale);
    const evalY = (px, p, idx) => {
      const k1 = Math.max(0, Math.min(1, (px - ix) / Math.max(1, z1End - ix)));
      const heatY = iy + ih * (0.82 - k1 * (0.34 + 0.34 * p.seed)) + Math.sin(k1 * 4 + t * 1.4 + idx) * 4;
      const k2 = Math.max(0, Math.min(1, (px - z1End) / Math.max(1, (ix + iw) - z1End)));
      const jetY = iy + ih * (0.06 + 0.14 * Math.abs(p.v)) + Math.sin(k2 * 12 - t * 6.5 + idx) * 4;
      const lamY = iy + ih * (0.50 + 0.42 * p.v) + Math.sin(k2 * 4.5 - t * 1.8 + idx * 0.4) * 6;
      const condY = jetY * (1 - fb) + lamY * fb;
      const u = Math.max(0, Math.min(1, (px - (z1End - 48)) / 96));
      const sm = u * u * (3 - 2 * u);
      return heatY * (1 - sm) + condY * sm;
    };

    ctx.lineCap = 'round';
    for (let i = 0; i < streamlineCount; i++) {
      const p = PARTICLES[i];
      const spd = (1.0 - 0.66 * fb) * (0.24 + 0.18 * p.speed);
      const prog = (p.u + t * spd) % 1.0;
      const pxHead = ix + prog * iw;
      const tailLen = (1 - 0.52 * fb) * 62 + 24;
      const pxTail = Math.max(ix, pxHead - tailLen);

      const inCond = pxHead >= z1End;
      const velFactor = 1 - fb;
      // Warm amber vapor in heating zone; velocity colormap (crimson -> sapphire) in condenser zone
      const rC = inCond ? Math.round(240 * velFactor + 48 * (1 - velFactor)) : 255;
      const gC = inCond ? Math.round(92 * velFactor + 190 * (1 - velFactor)) : 154;
      const bC = inCond ? Math.round(52 * velFactor + 255 * (1 - velFactor)) : 72;

      const grad = ctx.createLinearGradient(pxTail, 0, pxHead, 0);
      grad.addColorStop(0, `rgba(${rC},${gC},${bC},0)`);
      grad.addColorStop(0.65, `rgba(${rC},${gC},${bC},${inCond ? 0.64 : 0.34})`);
      grad.addColorStop(1, `rgba(${Math.min(255, rC + 35)},${Math.min(255, gC + 30)},${Math.min(255, bC + 20)},${inCond ? 0.92 : 0.56})`);
      ctx.strokeStyle = grad;
      ctx.lineWidth = p.size * 0.92;
      ctx.beginPath();
      const segs = 8;
      for (let s = 0; s <= segs; s++) {
        const sx = pxTail + (pxHead - pxTail) * (s / segs);
        const sy = evalY(sx, p, i);
        if (s === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
      }
      ctx.stroke();
    }

    // Velocity colorbar on the right edge (m/s)
    const cbX = rx + rw + 26, cbY = ry + 26, cbW = 14, cbH = rh - 52;
    const cbGrad = ctx.createLinearGradient(cbX, cbY, cbX, cbY + cbH);
    cbGrad.addColorStop(0, '#E8453C'); cbGrad.addColorStop(0.45, '#FF8A3D'); cbGrad.addColorStop(1, '#2997FF');
    ctx.fillStyle = cbGrad; ctx.fillRect(cbX, cbY, cbW, cbH);
    ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.lineWidth = 1; ctx.strokeRect(cbX, cbY, cbW, cbH);
    ctx.fillStyle = '#CBD5E1'; ctx.font = '500 12.5px var(--font-mono)'; ctx.textAlign = 'left';
    ctx.fillText('198 m/s', cbX + 20, cbY + 8);
    ctx.fillText('110 m/s', cbX + 20, cbY + cbH * 0.5 + 4);
    ctx.fillText('49 m/s', cbX + 20, cbY + cbH);
    ctx.fillStyle = '#8E98A8'; ctx.font = '500 12px var(--font-display)';
    ctx.fillText('流速色标', cbX - 2, cbY - 12);

    // Millimeter ruler + inline legend underneath retort
    const rY = ry + rh + 22;
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(rx, rY); ctx.lineTo(rx + rw, rY); ctx.stroke();
    ctx.font = '500 13.5px var(--font-mono)';
    ctx.textAlign = 'left'; ctx.fillStyle = '#94A3B8';
    ctx.fillText('x = 0 mm · 加热还原段 750 mm (1120℃ 球团床)', rx, rY + 22);
    ctx.textAlign = 'center'; ctx.fillStyle = fb > 0.5 ? '#64D2FF' : '#FF8A3D';
    ctx.fillText(fb > 0.5 ? 'x = 750–1030 mm · 24.4% 错孔双板 + 85 mm 嵌入式陶瓷隔热环' : 'x = 750 mm · 旧紧孔单板（顶隙 197 m/s 射流）', (z1End + z2End) * 0.5, rY + 22);
    ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8';
    ctx.fillText('x = 1690 mm · 抽气口 (95–210 Pa)', rx + rw, rY + 22);

    // Compact legend pills below ruler
    const legItems = [
      { col: '#D26028', txt: '圆点：1120℃ 球团床' },
      { col: '#E8453C', txt: '红条：>419.5℃ 过热壁' },
      { col: '#2997FF', txt: '蓝条：399.8℃ 安全套筒' },
      { col: '#F1F5F9', txt: '白块：85 mm 隔热环' },
    ];
    let lgx = rx;
    ctx.font = '400 13px var(--font-display)';
    for (const it of legItems) {
      ctx.fillStyle = it.col;
      ctx.fillRect(lgx, rY + 38, 12, 8);
      ctx.fillStyle = '#94A3B8'; ctx.textAlign = 'left';
      ctx.fillText(it.txt, lgx + 18, rY + 46);
      lgx += ctx.measureText(it.txt).width + 44;
    }
  }

  // 4. Draggable Split-Worlds Dual Live Physics Simulator (with metallic hex zinc plates!)
  else if (st === 'split-worlds-drag') {
    const sx = state.splitX * W;
    // LEFT WORLD: Overheated crimson ceiling jet + falling molten zinc droplets
    ctx.save();
    ctx.beginPath(); ctx.rect(0, 0, sx, H); ctx.clip();
    const lCnt = Math.round(90 * pScale);
    ctx.lineCap = 'round';
    for (let i = 0; i < lCnt; i++) {
      const p = PARTICLES[i];
      const prog = (p.u + t * (0.48 + p.speed * 0.45)) % 1.0;
      const px = prog * W;
      const py = H * (0.24 + 0.24 * Math.pow(p.seed, 1.8)) + Math.sin(prog * 12 - t * 7 + i) * 12;
      const grad = ctx.createLinearGradient(px - 48, py, px, py);
      grad.addColorStop(0, 'rgba(255,90,40,0)');
      grad.addColorStop(1, `rgba(255, ${Math.round(75 + p.seed * 75)}, 42, 0.72)`);
      ctx.strokeStyle = grad;
      ctx.lineWidth = p.size * 1.05;
      ctx.beginPath(); ctx.moveTo(px - 48, py); ctx.lineTo(px, py); ctx.stroke();
    }
    // Tapered molten zinc drips detaching from the hot upper condenser sleeve (not floating raindrops)
    for (let d = 0; d < Math.round(18 * pScale); d++) {
      const p = PARTICLES[d + 120];
      const frac = (p.u + t * 0.28 * p.speed) % 1.0;
      const dy = H * 0.20 + frac * frac * H * 0.66;
      const dx = (0.05 + p.seed * 0.86) * W;
      const dg = ctx.createLinearGradient(dx, dy - 18, dx, dy + 6);
      dg.addColorStop(0, 'rgba(222, 110, 54, 0)');
      dg.addColorStop(1, `rgba(235, 132, 68, ${0.72 * (1 - frac * 0.4)})`);
      ctx.strokeStyle = dg; ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.moveTo(dx, dy - 18); ctx.lineTo(dx, dy); ctx.stroke();
      ctx.fillStyle = `rgba(246, 152, 82, ${0.78 * (1 - frac * 0.35)})`;
      ctx.beginPath(); ctx.arc(dx, dy, 2.8, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();

    // RIGHT WORLD: Calm steel-blue laminar streamlines + wall-anchored hexagonal zinc crystal clusters!
    ctx.save();
    ctx.beginPath(); ctx.rect(sx, 0, W - sx, H); ctx.clip();
    // Subtle brushed steel top & bottom condenser sleeve rims so crystals physically anchor to the cold walls
    const rimT = ctx.createLinearGradient(0, H * 0.16, 0, H * 0.24);
    rimT.addColorStop(0, 'rgba(148,175,205,0.16)'); rimT.addColorStop(1, 'rgba(148,175,205,0)');
    ctx.fillStyle = rimT; ctx.fillRect(sx, H * 0.16, W - sx, H * 0.08);
    const rimB = ctx.createLinearGradient(0, H * 0.84, 0, H * 0.94);
    rimB.addColorStop(0, 'rgba(148,175,205,0)'); rimB.addColorStop(1, 'rgba(148,175,205,0.18)');
    ctx.fillStyle = rimB; ctx.fillRect(sx, H * 0.84, W - sx, H * 0.10);

    const rCnt = Math.round(72 * pScale);
    for (let i = 0; i < rCnt; i++) {
      const p = PARTICLES[i];
      const prog = (p.u + t * (0.10 + p.speed * 0.06)) % 1.0;
      const px = prog * W;
      const py = H * (0.24 + 0.56 * p.seed) + Math.sin(prog * 4.5 - t * 1.4 + i * 0.4) * 9;
      const grad = ctx.createLinearGradient(px - 36, py, px, py);
      grad.addColorStop(0, 'rgba(92,164,230,0)');
      grad.addColorStop(1, 'rgba(124,194,232,0.52)');
      ctx.strokeStyle = grad;
      ctx.lineWidth = p.size * 0.88;
      ctx.beginPath(); ctx.moveTo(px - 36, py); ctx.lineTo(px, py); ctx.stroke();
    }
    // Wall-anchored metallic hexagonal zinc rosettes strictly hugging upper & lower sleeve bands
    for (let c = 0; c < Math.round(30 * pScale); c++) {
      const p = PARTICLES[c + 150];
      const cx = (0.04 + p.seed * 0.92) * W;
      const onTop = c % 2 === 0;
      const cy = onTop ? H * (0.19 + p.u * 0.045) : H * (0.875 + p.u * 0.045);
      const r = 8 + p.size * 3.8;
      const alpha = 0.28 + 0.18 * Math.sin(t * 1.2 + c);
      drawMetallicHexPlate(cx, cy, r, c * 0.52, alpha);
    }
    ctx.restore();
  }

  // 5. True Depth-Sorted Z-Fogged 3D Horizontal Retort Cylinder + Baffles + Translucent Shell (v3.2.0!)
  else if (st === 'geometry-wireframe' || (st === 'mesh-constellation' && !beat.show_figure)) {
    const cx = W * 0.50;
    const cy = H * 0.435;
    const sc = Math.min(W, H) * 0.295;
    const ry = 0.34 + Math.sin(t * 0.26) * 0.14 + (state.mouseX - 0.5) * 0.42;
    const rx = 0.22 + (state.mouseY - 0.5) * 0.25;
    const cosY = Math.cos(ry), sinY = Math.sin(ry), cosX = Math.cos(rx), sinX = Math.sin(rx);

    const proj3 = (x, y, z) => {
      const x1 = x * cosY - z * sinY;
      const z1 = x * sinY + z * cosY;
      const y2 = y * cosX - z1 * sinX;
      const z2 = y * sinX + z1 * cosX + 4.35;
      const f = sc * 2.65 / Math.max(0.6, z2);
      return { sx: cx + x1 * f, sy: cy + y2 * f, z: z2 };
    };

    const projPts = RETORT_PTS.map(pt => ({ ...pt, ...proj3(pt.x, pt.y, pt.z) }));
    const hf = state.hoverField;
    // Collect all cylindrical mesh segments and depth-sort back-to-front with atmospheric Z-fog!
    const segs = [];
    for (let ri = 0; ri < RETORT_RINGS; ri++) {
      for (let si = 0; si < RETORT_SEGS; si++) {
        const a = projPts[ri * RETORT_SEGS + si];
        const b = projPts[ri * RETORT_SEGS + ((si + 1) % RETORT_SEGS)];
        segs.push({ a, b, z: (a.z + b.z) * 0.5, zone: a.zone, diag: false });
        if (ri + 1 < RETORT_RINGS) {
          const c = projPts[(ri + 1) * RETORT_SEGS + si];
          const d = projPts[(ri + 1) * RETORT_SEGS + ((si + 1) % RETORT_SEGS)];
          segs.push({ a, b: c, z: (a.z + c.z) * 0.5, zone: a.zone, diag: false });
          segs.push({ a, b: d, z: (a.z + d.z) * 0.5, zone: a.zone, diag: true });
        }
      }
    }
    segs.sort((u, v) => v.z - u.z); // Painter's algorithm back -> front

    // Subtle backlit thermal/condenser aura behind cylinder
    const pHeat = proj3(-1.1, 0, 0), pCond = proj3(1.1, 0, 0);
    const gH = ctx.createRadialGradient(pHeat.sx, pHeat.sy, 8, pHeat.sx, pHeat.sy, sc * 0.95);
    gH.addColorStop(0, 'rgba(222,138,82,0.16)'); gH.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gH; ctx.fillRect(0, H * 0.18, W, H * 0.55);
    const gC = ctx.createRadialGradient(pCond.sx, pCond.sy, 8, pCond.sx, pCond.sy, sc * 0.95);
    gC.addColorStop(0, 'rgba(76,142,218,0.16)'); gC.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gC; ctx.fillRect(0, H * 0.18, W, H * 0.55);

    for (const s of segs) {
      // Atmospheric depth fog: back ribs (z ~ 5.3) dim to 0.10, front ribs (z ~ 3.4) shine 0.80!
      const depthF = Math.max(0.10, Math.min(0.88, (5.25 - s.z) / 1.85));
      const baseA = s.diag ? depthF * 0.20 : depthF * 0.72;
      let rgb = s.zone === 0 ? '222,138,82' : (s.zone === 1 ? '203,213,225' : '92,164,230');
      let boost = 1.0;
      if (hf >= 0) {
        const match = (hf <= 2 && s.zone === 0) || (hf === 3 && s.zone === 1) || (hf === 4 && s.zone === 2) || (hf === 5);
        boost = match ? 1.35 : 0.25;
        if (hf === 5) rgb = '74,184,133';
      }
      ctx.strokeStyle = `rgba(${rgb}, ${Math.min(0.95, baseA * boost).toFixed(3)})`;
      ctx.lineWidth = s.diag ? 0.7 : (0.75 + depthF * 0.85);
      ctx.beginPath(); ctx.moveTo(s.a.sx, s.a.sy); ctx.lineTo(s.b.sx, s.b.sy); ctx.stroke();
    }

    // Internal twin metallic baffle rings + shaded disc translucency
    for (const bx of [-0.08, 0.16]) {
      ctx.fillStyle = 'rgba(203, 213, 225, 0.08)';
      ctx.strokeStyle = 'rgba(226, 232, 240, 0.82)';
      ctx.lineWidth = 1.9;
      ctx.beginPath();
      for (let k = 0; k <= 28; k++) {
        const a = (k / 28) * Math.PI * 2;
        const p = proj3(bx, 0.56 * Math.sin(a), 0.56 * Math.cos(a));
        if (k === 0) ctx.moveTo(p.sx, p.sy); else ctx.lineTo(p.sx, p.sy);
      }
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }

    // Clean zone callouts with tiny hairline anchor ticks
    const lbls = [
      { x: -1.32, y: -0.86, txt: '还原段 750 mm · 导热 / 辐射 / JMAK', col: '#DE8A52' },
      { x: 0.04,  y:  0.90, txt: '分级双挡板 + 85 mm 嵌入式隔热环', col: '#CBD5E1' },
      { x: 1.32,  y: -0.86, txt: '水冷冷凝段 660 mm · 滑移流 / 相变', col: '#7CC2E8' },
    ];
    ctx.font = '500 14px var(--font-display)'; ctx.textAlign = 'center';
    for (const lb of lbls) {
      const p = proj3(lb.x, lb.y, 0);
      ctx.fillStyle = lb.col;
      ctx.fillText(lb.txt, p.sx, p.sy);
    }
  }

  // 6. Asymmetric Upper-Biased 3D Drum-Probe Radial Flux Heatmap (FIXED P0-5 + E7!)
  else if (st === 'radial-flux-eds' && !beat.hide_disc) {
    const cx = W * 0.255;
    const cy = H * 0.535;
    const rad = Math.min(W, H) * 0.215;
    const bias = typeof scene.hotspot_bias === 'number' ? scene.hotspot_bias : -0.44; // negative = UPPER semicircle!

    // Outer 15 mm annular gap dashed circle
    ctx.strokeStyle = 'rgba(148, 179, 224, 0.38)';
    ctx.setLineDash([6, 6]); ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(cx, cy, rad * 1.13, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([]);

    // Clip to probe front disc (Ø240 mm) and paint authentic upper-impingement vs lower-shadow gradient
    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.clip();
    const flux = ctx.createRadialGradient(cx, cy + rad * bias, rad * 0.06, cx, cy + rad * (bias * 0.35), rad * 1.28);
    flux.addColorStop(0.00, '#FFF5C0');
    flux.addColorStop(0.24, '#FF8A3D');
    flux.addColorStop(0.50, '#9E2A4A');
    flux.addColorStop(0.74, '#182A52');
    flux.addColorStop(1.00, '#091226');
    ctx.fillStyle = flux;
    ctx.fillRect(cx - rad, cy - rad, rad * 2, rad * 2);

    // Subtle pulsing impingement wave strictly inside UPPER semicircle
    const pulse = (t * 0.42) % 1;
    ctx.strokeStyle = `rgba(255, 224, 150, ${(1 - pulse) * 0.52})`;
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.arc(cx, cy + rad * bias, rad * (0.12 + pulse * 0.46), 0, Math.PI * 2);
    ctx.stroke();

    // Horizontal dashed equator dividing upper impingement vs lower shadow zone
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.55)';
    ctx.setLineDash([5, 5]); ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(cx - rad, cy); ctx.lineTo(cx + rad, cy); ctx.stroke();
    ctx.setLineDash([]);

    // Pure unobstructed optical flux gradient (NO band-aid rectangle inside disc!)
    ctx.restore();

    // Disc steel rim
    ctx.strokeStyle = 'rgba(216, 228, 244, 0.58)'; ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.stroke();

    // Crisp external architectural leader lines pointing cleanly outside the disc!
    ctx.strokeStyle = 'rgba(241, 245, 249, 0.68)'; ctx.lineWidth = 1.3;
    // Upper peak leader -> upper-right external callout
    const u0x = cx + rad * 0.20, u0y = cy + rad * bias;
    const u1x = cx + rad * 1.18, u1y = cy - rad * 0.62;
    ctx.beginPath(); ctx.moveTo(u0x, u0y); ctx.lineTo(u1x, u1y); ctx.lineTo(u1x + 150, u1y); ctx.stroke();
    ctx.fillStyle = '#DE8A52'; ctx.beginPath(); ctx.arc(u0x, u0y, 4, 0, Math.PI * 2); ctx.fill();
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.font = '500 15px var(--font-display)';
    ctx.fillText('上半圆射流冲刷区', u1x + 8, u1y - 8);
    ctx.fillStyle = '#DE8A52'; ctx.font = '600 15px var(--font-mono)';
    ctx.fillText('33.4 mmol/(m²·s)', u1x + 8, u1y + 18);

    // Lower shadow leader -> lower-right external callout
    const l0x = cx + rad * 0.18, l0y = cy + rad * 0.46;
    const l1x = cx + rad * 1.18, l1y = cy + rad * 0.56;
    ctx.beginPath(); ctx.moveTo(l0x, l0y); ctx.lineTo(l1x, l1y); ctx.lineTo(l1x + 150, l1y); ctx.stroke();
    ctx.fillStyle = '#7CC2E8'; ctx.beginPath(); ctx.arc(l0x, l0y, 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#CBD5E1'; ctx.font = '500 15px var(--font-display)';
    ctx.fillText('下半圆背风影区', l1x + 8, l1y - 8);
    ctx.fillStyle = '#7CC2E8'; ctx.font = '600 15px var(--font-mono)';
    ctx.fillText('11.4 mmol/(m²·s)', l1x + 8, l1y + 18);

    ctx.fillStyle = '#8F9CAE'; ctx.font = '500 13px var(--font-mono)'; ctx.textAlign = 'center';
    ctx.fillText('Ø240 mm 实体探针前盘 · 外圈 15 mm 环隙', cx, cy - rad * 1.19);
  }

  // 7. CAD Blueprint Proportional Engineering Retort Cutaways (replaces stick-figure boxes!)
  else if (st === 'scaleup-cascade') {
    const cy = H * 0.64;
    const units = [
      { x: W * 0.175, w: 184, h: 72, wall: 7, col: '#8F9CAE', title: '2.5 kg 小料基准', dim: 'Ø270 × 30 mm 料层', note: 'Pe ≈ 3–15 · 扩散主导', plates: 1 },
      { x: W * 0.470, w: 256, h: 92, wall: 9, col: '#4C8EDA', title: '10 kg 中试闭环（前期基础）', dim: 'Ø270×40 mm × 1690 mm', note: 'MAE 2.38 pp · 六炉实测对账', plates: 2 },
      { x: W * 0.795, w: 320, h: 156, wall: 12, col: '#4AB885', title: '50 kg 工业单元（立项主攻）', dim: 'Ø500 mm 多级内冷交错盘', note: 'Pe > 200 · 潜热反转 · 310S 蠕变', plates: 4 },
    ];

    // Subtle hairline vertical guides connecting top Scientific Questions 1-3 down to each scale
    ctx.strokeStyle = 'rgba(148, 175, 210, 0.12)'; ctx.setLineDash([4, 6]); ctx.lineWidth = 1;
    units.forEach(u => {
      ctx.beginPath(); ctx.moveTo(u.x, H * 0.39); ctx.lineTo(u.x, cy - u.h * 0.5 - 38); ctx.stroke();
    });
    ctx.setLineDash([]);

    // CAD transition arrows between scales
    ctx.strokeStyle = 'rgba(148, 175, 210, 0.40)'; ctx.lineWidth = 1.5;
    for (let i = 0; i < 2; i++) {
      const x1 = units[i].x + units[i].w * 0.5 + 16;
      const x2 = units[i + 1].x - units[i + 1].w * 0.5 - 16;
      ctx.beginPath(); ctx.moveTo(x1, cy); ctx.lineTo(x2, cy); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x2 - 8, cy - 5); ctx.lineTo(x2, cy); ctx.lineTo(x2 - 8, cy + 5); ctx.stroke();
    }

    units.forEach((u, idx) => {
      const ux = u.x - u.w * 0.5, uy = cy - u.h * 0.5;
      // Outer CAD steel wall with 45-degree engineering section hatching
      ctx.fillStyle = '#141B27';
      ctx.beginPath(); ctx.roundRect(ux, uy, u.w, u.h, 8); ctx.fill();
      ctx.save();
      ctx.beginPath(); ctx.roundRect(ux, uy, u.w, u.h, 8); ctx.clip();
      ctx.strokeStyle = 'rgba(203, 213, 225, 0.14)'; ctx.lineWidth = 1;
      for (let hx = -u.h; hx < u.w + u.h; hx += 12) {
        ctx.beginPath(); ctx.moveTo(ux + hx, uy); ctx.lineTo(ux + hx + u.h, uy + u.h); ctx.stroke();
      }
      ctx.restore();
      ctx.strokeStyle = u.col; ctx.lineWidth = idx === 2 ? 2.0 : 1.5;
      ctx.beginPath(); ctx.roundRect(ux, uy, u.w, u.h, 8); ctx.stroke();

      // Inner hollow bore
      const ix = ux + u.wall, iy = uy + u.wall, iw = u.w - u.wall * 2, ih = u.h - u.wall * 2;
      const cg = ctx.createLinearGradient(ix, iy, ix + iw, iy);
      cg.addColorStop(0, '#1B0E0B'); cg.addColorStop(0.45, '#0C121D'); cg.addColorStop(1, '#071322');
      ctx.fillStyle = cg; ctx.fillRect(ix, iy, iw, ih);

      // Sintered pellet bed mound inside left 40%
      const bg = ctx.createLinearGradient(ix, iy + ih * 0.55, ix, iy + ih);
      bg.addColorStop(0, 'rgba(222,138,82,0.42)'); bg.addColorStop(1, 'rgba(130,52,26,0.68)');
      ctx.fillStyle = bg;
      ctx.beginPath();
      ctx.moveTo(ix + 2, iy + ih);
      ctx.quadraticCurveTo(ix + iw * 0.21, iy + ih * 0.50, ix + iw * 0.42, iy + ih);
      ctx.closePath(); ctx.fill();

      // Internal baffles / Ø500 inner-cooled staggered plates with water channel manifolds
      for (let p = 0; p < u.plates; p++) {
        const px = ix + iw * (0.48 + p * (0.42 / Math.max(1, u.plates)));
        const topStart = (p % 2 === 0) ? iy : iy + ih * 0.28;
        const ph = ih * 0.70;
        ctx.fillStyle = idx === 2 ? '#4AB885' : '#CBD5E1';
        ctx.fillRect(px, topStart, 6, ph);
        if (idx === 2) {
          ctx.fillStyle = '#7CC2E8';
          ctx.fillRect(px + 2, topStart + 3, 2, ph - 6);
          // External cooling port nozzle on shell rim
          const portY = (p % 2 === 0) ? uy - 5 : uy + u.h - 2;
          ctx.fillStyle = '#7CC2E8';
          ctx.fillRect(px + 1, portY, 4, 7);
        }
      }

      // CAD witness & dimension lines above cylinder
      ctx.strokeStyle = 'rgba(203,213,225,0.28)'; ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(ux, uy - 6); ctx.lineTo(ux, uy - 22);
      ctx.moveTo(ux + u.w, uy - 6); ctx.lineTo(ux + u.w, uy - 22);
      ctx.moveTo(ux, uy - 15); ctx.lineTo(ux + u.w, uy - 15);
      ctx.stroke();
      ctx.fillStyle = u.col; ctx.font = '600 13.5px var(--font-mono)'; ctx.textAlign = 'center';
      ctx.fillText(u.dim, u.x, uy - 24);

      ctx.fillStyle = '#F1F5F9'; ctx.font = '500 18px var(--font-display)';
      ctx.fillText(u.title, u.x, uy + u.h + 32);
      ctx.fillStyle = '#8F9CAE'; ctx.font = '400 14px var(--font-display)';
      ctx.fillText(u.note, u.x, uy + u.h + 54);
    });
  }

  // 8. Holo Software Subtle Perspective Grid
  else if (st === 'holo-software-stage') {
    ctx.strokeStyle = 'rgba(41, 151, 255, 0.08)';
    ctx.lineWidth = 1;
    const horizon = H * 0.74;
    for (let i = -7; i <= 7; i++) {
      ctx.beginPath(); ctx.moveTo(W * 0.5 + i * 70, horizon); ctx.lineTo(W * 0.5 + i * 260, H); ctx.stroke();
    }
    for (let r = 0; r < 5; r++) {
      const k = ((r / 5) + (t * 0.09) % 0.2);
      const gy = horizon + Math.pow(k, 1.8) * (H - horizon);
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }
  }

  // 9. Titanium Eclipse Subtle Corona Micro-Sparks
  else if (st === 'titanium-eclipse-finale' && !beat.outcomes_mode) {
    const cnt = Math.round(34 * pScale);
    for (let i = 0; i < cnt; i++) {
      const p = PARTICLES[i];
      const px = (0.08 + p.seed * 0.84) * W + Math.sin(t * 0.55 + i) * 12;
      const arcY = H * (0.67 + 0.16 * Math.pow((px / W - 0.5) * 2, 2));
      const py = arcY + ((p.u * 80 - t * 14 * p.speed) % 80);
      ctx.fillStyle = px > W * 0.5 ? 'rgba(255, 148, 78, 0.45)' : 'rgba(100, 200, 255, 0.45)';
      ctx.beginPath(); ctx.arc(px, py, p.size * 0.65, 0, Math.PI * 2); ctx.fill();
    }
  }

  ctx.restore();
}

// ============================================================================
// 4. Scene Overlay DOM Renderer (Zero CJK Serif Fallback via fmtVal!)
// ============================================================================
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

// Wraps any CJK runs inside numeric/mono strings in <span class="cjk"> -> ZERO Songti fallback (P0-6 / E4)!
function fmtVal(s) {
  return esc(s).replace(/([\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]+)/g, '<span class="cjk">$1</span>');
}

function renderTopBar(sc, pageNum, isCover = false) {
  return `<div class="c-top ${isCover ? 'cover-top' : ''}">
    <span class="brand">${isCover ? esc(DECK.brand) : esc(DECK.short_brand || DECK.brand)}</span>
    <span>${esc(sc.chapter)} · ${pageNum}</span>
  </div>`;
}

function renderKPIHtml(kpis, styleStr) {
  if (!kpis || !kpis.length) return '';
  return `<div class="c-kpis fade-in" style="${styleStr}">` + kpis.map(k => `
    <div class="c-kpi">
      <div class="bar" style="background:${esc(k.color || '#2997FF')};"></div>
      <div class="lbl-row">
        <span class="lbl">${esc(k.label)}</span>
        ${k.source ? `<span class="src-tag">${esc(k.source)}</span>` : ''}
      </div>
      <div class="val" style="color:${esc(k.color || '#FFFFFF')};">${fmtVal(k.value)}</div>
      <div class="sub">${esc(k.sub || '')}</div>
    </div>
  `).join('') + `</div>`;
}

function renderSceneOverlay() {
  const sc = DECK.scenes[state.sceneIdx];
  const beat = sc.beats[state.beatIdx] || sc.beats[0];
  const st = sc.scene_type;
  const isLight = sc.polarity === 'light';
  const pageNum = `${String(state.sceneIdx + 1).padStart(2, '0')} / ${String(DECK.scenes.length).padStart(2, '0')}`;

  viewportEl.classList.toggle('light-slide', isLight);

  if (st === 'split-worlds-drag') {
    splitHandle.style.display = 'flex';
    const hasFig = !!beat.image_uri;
    // On Beat 2 (wall-temperature curve), tuck split laser softly behind the chart so it NEVER slices through curves!
    splitHandle.style.zIndex = hasFig ? '4' : '12';
    const lineEl = splitHandle.querySelector('.line');
    const knobEl = splitHandle.querySelector('.knob');
    const tipEl = splitHandle.querySelector('.split-drag-tip');
    if (lineEl) lineEl.style.opacity = hasFig ? '0.22' : '1';
    if (knobEl) knobEl.style.opacity = hasFig ? '0' : '1';
    if (tipEl) tipEl.style.display = hasFig ? 'none' : 'block';
    updateSplitHandlePos();
  } else {
    splitHandle.style.display = 'none';
  }
  hudBar.classList.toggle('light-hud', isLight || (st === 'boring-shatter-chamber' && beat.mode === 'boring'));

  let html = '';

  if (st === 'boring-shatter-chamber') {
    if (beat.mode === 'boring') {
      const m = sc.boring_mock || {};
      html = `
        <div class="boring-slide">
          <div class="b-top"><span>${esc(m.header || '学术汇报')}</span><span>01</span></div>
          <h1>${esc(m.title || '课题汇报')}</h1>
          <ul>${(m.bullets || []).map(b => `<li>${esc(b)}</li>`).join('')}</ul>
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
        <div class="c-top cover-top fade-in" style="width:900px;right:auto;"><span class="brand">${esc(DECK.brand)}</span><span>${esc(sc.chapter)} · ${pageNum}</span></div>
        <div class="fade-in" style="position:absolute;left:84px;top:148px;width:56px;height:3px;background:var(--c-solution);border-radius:2px;"></div>
        <div class="fade-in" style="position:absolute;left:84px;top:170px;width:900px;font-family:var(--font-mono);font-size:15.5px;font-weight:500;color:var(--c-cyan);letter-spacing:0.10em;">${esc(beat.eyebrow || '')}</div>
        <h1 class="fade-in" style="position:absolute;left:84px;top:218px;width:920px;margin:0;font-size:52px;font-weight:500;color:#FFFFFF;line-height:1.25;letter-spacing:-0.018em;">${beat.headline || ''}</h1>
        <p class="fade-in" style="position:absolute;left:84px;top:378px;width:880px;margin:0;font-size:20.5px;color:#B8BEC8;line-height:1.6;">${beat.sub || ''}</p>
        ${renderKPIHtml(beat.kpis, 'left:84px;top:528px;width:900px;')}
        <div class="fade-in" style="position:absolute;left:84px;bottom:86px;width:900px;border-top:1px solid rgba(255,255,255,0.16);padding-top:16px;font-size:15.5px;color:#A1A1A6;line-height:1.78;">${beat.meta || ''}</div>
      `;
    }
  }

  else if (st === 'optical-tower') {
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${beat.callouts ? renderKPIHtml(beat.callouts, 'left:84px;top:814px;width:1752px;') : ''}
      ${sc.footnote ? `<div style="position:absolute;left:84px;right:84px;bottom:56px;font-size:13.5px;color:#7C8696;">${esc(sc.footnote)}</div>` : ''}
    `;
  }

  else if (st === 'literature-matrix') {
    const cols = sc.headers || [];
    const rows = sc.rows || [];
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      <div class="fade-in" style="position:absolute;left:84px;right:84px;top:214px;">
        <table class="swiss-table">
          <thead><tr>${cols.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead>
          <tbody>
            ${rows.map(r => `<tr class="${r.highlight ? 'highlight-row' : ''}">${(r.cells || []).map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}
          </tbody>
        </table>
      </div>
      ${beat.gap_summary ? `
        <div class="gap-callout fade-in" style="position:absolute;left:84px;right:84px;bottom:76px;border-left:3px solid var(--c-solution);padding:14px 22px;background:rgba(76,142,218,0.08);font-size:17px;color:#E2E8F0;line-height:1.58;">
          ${beat.gap_summary}
        </div>` : ''}
    `;
  }

  else if (st === 'scaleup-cascade') {
    const qs = sc.questions || [];
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${qs.length ? `
        <div class="fade-in" style="position:absolute;left:84px;right:84px;top:206px;display:grid;grid-template-columns:repeat(${qs.length},1fr);gap:28px;">
          ${qs.map((q, i) => `
            <div style="border-top:2px solid ${esc(q.color || '#2997FF')};padding-top:14px;">
              <div style="font-family:var(--font-mono);font-size:13px;font-weight:600;color:${esc(q.color || '#2997FF')};letter-spacing:0.08em;">SCIENTIFIC QUESTION 0${i+1}</div>
              <div style="font-size:21px;font-weight:500;color:#FFFFFF;margin-top:8px;line-height:1.35;">${esc(q.title)}</div>
              <div style="font-size:15.5px;color:#A1AAB8;margin-top:8px;line-height:1.58;">${esc(q.desc)}</div>
            </div>`).join('')}
        </div>` : ''}
      ${sc.steps ? `
        <div class="fade-in" style="position:absolute;left:84px;top:834px;width:1752px;border-top:1px solid rgba(255,255,255,0.16);padding-top:16px;display:grid;grid-template-columns:repeat(${sc.steps.length},1fr);gap:24px;">
          ${sc.steps.map((s, i) => `
            <div>
              <div style="font-family:var(--font-mono);font-size:12.5px;font-weight:600;color:${esc(s.color)};">0${i+1} · ${esc(s.tag)}</div>
              <div style="font-size:18px;font-weight:500;color:#fff;margin-top:4px;">${esc(s.title)}</div>
              <div style="font-size:14px;color:#94A3B8;margin-top:4px;line-height:1.48;">${esc(s.desc)}</div>
            </div>`).join('')}
        </div>` : ''}
    `;
  }

  else if (st === 'retort-flow-3d') {
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      <div class="fade-in" style="position:absolute;right:126px;top:210px;border-left:2.5px solid ${esc(beat.badge_color || '#4C8EDA')};padding:2px 0 2px 14px;font-family:var(--font-mono);font-size:14px;font-weight:500;color:${esc(beat.badge_color || '#7CC2E8')};letter-spacing:0.04em;">${esc(beat.badge || '')}</div>
      ${renderKPIHtml(beat.kpis, 'left:84px;top:814px;width:1752px;')}
    `;
  }

  else if (st === 'split-worlds-drag') {
    const lw = sc.left_world || {};
    const rw = sc.right_world || {};
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>

      <div id="split-left-panel" style="position:absolute;inset:0;pointer-events:none;">
        <div style="position:absolute;left:84px;top:248px;width:760px;">
          <div style="font-family:var(--font-mono);font-size:14px;font-weight:600;color:#FF8A3D;letter-spacing:0.08em;">${esc(lw.tag || '')}</div>
          <div style="font-size:58px;font-weight:500;color:#FFFFFF;margin-top:12px;line-height:1.1;">${fmtVal(lw.headline || '')}</div>
          <div style="margin-top:22px;display:flex;flex-direction:column;gap:14px;">
            ${(lw.metrics || []).map(m => `<div style="border-left:3px solid var(--c-problem);padding-left:16px;font-size:20px;color:#F8D7DA;">${esc(m)}</div>`).join('')}
          </div>
        </div>
      </div>

      <div id="split-right-panel" style="position:absolute;inset:0;pointer-events:none;">
        <div style="position:absolute;right:84px;top:248px;width:760px;text-align:right;">
          <div style="font-family:var(--font-mono);font-size:14px;font-weight:600;color:#64D2FF;letter-spacing:0.08em;">${esc(rw.tag || '')}</div>
          <div style="font-size:58px;font-weight:500;color:#FFFFFF;margin-top:12px;line-height:1.1;">${fmtVal(rw.headline || '')}</div>
          <div style="margin-top:22px;display:flex;flex-direction:column;gap:14px;align-items:flex-end;">
            ${(rw.metrics || []).map(m => `<div style="border-right:3px solid var(--c-solution);padding-right:16px;font-size:20px;color:#E0F2FE;">${esc(m)}</div>`).join('')}
          </div>
        </div>
      </div>

      ${beat.image_uri ? `
        <div class="dark-fig-frame fade-in interactive" style="position:absolute;left:260px;right:260px;bottom:64px;height:438px;">
          <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
        </div>` : `
        <div style="position:absolute;right:84px;bottom:68px;font-family:var(--font-mono);font-size:13px;color:rgba(226,232,240,0.52);">提示：按住中央分割线左右拖动，或按 [ / ] 键微调</div>`}
    `;
  }

  else if (st === 'geometry-wireframe' || st === 'mesh-constellation') {
    const layers = sc.layers || [];
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${beat.show_figure && beat.image_uri ? `
        <div class="dark-fig-frame fade-in" style="position:absolute;left:84px;right:84px;top:204px;height:560px;">
          <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
        </div>
        ${renderKPIHtml(beat.kpis, 'left:84px;top:798px;width:1752px;')}
      ` : `
        <div class="fade-in interactive" style="position:absolute;left:84px;top:736px;width:1752px;display:grid;grid-template-columns:repeat(6,1fr);gap:18px;">
          ${layers.map((l, idx) => `
            <div class="wf-field-card" data-fidx="${idx}" style="border-top:2px solid ${esc(l.color)};padding-top:12px;cursor:default;">
              <div style="font-family:var(--font-mono);font-size:12px;color:${esc(l.color)};font-weight:600;">${esc(l.tag)}</div>
              <div style="font-size:19px;font-weight:500;color:#fff;margin-top:5px;">${esc(l.title)}</div>
              <div style="font-size:14px;color:#9CA3AF;margin-top:5px;line-height:1.48;">${esc(l.desc)}</div>
            </div>`).join('')}
        </div>
        ${beat.verify_note ? `<div style="position:absolute;left:84px;right:84px;bottom:64px;font-family:var(--font-mono);font-size:13.5px;color:#93C5FD;border-top:1px solid rgba(255,255,255,0.12);padding-top:12px;">${esc(beat.verify_note)}</div>` : ''}
      `}
    `;
  }

  else if (st === 'roadmap-flow') {
    const nodes = beat.flow_nodes || sc.flow_nodes || [];
    const innovs = beat.innovations || sc.innovations || [];
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      <!-- Open Architectural Swiss Hairline Workflow (ZERO SaaS dashboard boxes, ZERO 140px chasm!) -->
      <div class="fade-in" style="position:absolute;left:84px;right:84px;top:230px;display:grid;grid-template-columns:repeat(${nodes.length},1fr);gap:28px;">
        ${nodes.map((n, i) => `
          <div style="border-top:2px solid ${esc(n.color || '#4C8EDA')};padding-top:18px;position:relative;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-family:var(--font-mono);font-size:13px;color:${esc(n.color || '#7CC2E8')};font-weight:600;letter-spacing:0.06em;">${esc(n.phase || 'STAGE ' + (i+1))}</span>
              ${i + 1 < nodes.length ? `<span style="font-family:var(--font-mono);font-size:18px;color:#475569;">→</span>` : ''}
            </div>
            <div style="font-size:23px;font-weight:500;color:#FFFFFF;margin-top:10px;">${esc(n.title)}</div>
            <div style="font-size:15.5px;color:#9BA6B8;margin-top:10px;line-height:1.62;">${esc(n.desc)}</div>
            <div style="margin-top:22px;height:44px;border-left:1px dashed rgba(148,175,210,0.22);margin-left:8px;"></div>
          </div>
        `).join('')}
      </div>
      ${innovs.length ? `
        <div class="fade-in" style="position:absolute;left:84px;right:84px;top:524px;border-top:1px solid rgba(255,255,255,0.16);padding-top:28px;">
          <div style="font-family:var(--font-mono);font-size:13px;color:var(--c-cyan);letter-spacing:0.12em;margin-bottom:22px;">PROJECT INNOVATIONS · 三大核心创新点（对照国内外文献突破）</div>
          <div style="display:grid;grid-template-columns:repeat(${innovs.length},1fr);gap:36px;">
            ${innovs.map((iv, idx) => `
              <div style="border-left:2px solid ${esc(iv.color || '#4C8EDA')};padding-left:20px;">
                <div style="font-family:var(--font-mono);font-size:13px;color:${esc(iv.color || '#7CC2E8')};margin-bottom:6px;">INNOVATION 0${idx+1}</div>
                <div style="font-size:21px;font-weight:500;color:#FFFFFF;line-height:1.38;">${esc(iv.title)}</div>
                <div style="font-size:15.5px;color:#9BA6B8;margin-top:12px;line-height:1.64;">${esc(iv.desc)}</div>
                ${iv.diff ? `<div style="font-size:14px;color:#7CC2E8;margin-top:12px;padding-top:10px;border-top:1px solid rgba(255,255,255,0.08);">较已有研究：${esc(iv.diff)}</div>` : ''}
              </div>`).join('')}
          </div>
        </div>` : ''}
    `;
  }

  else if (st === 'dark-figure-stage') {
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${beat.image_uri ? `
        <div class="floating-fig fade-in" style="position:absolute;left:76px;right:76px;top:200px;height:568px;">
          <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
        </div>` : ''}
      ${renderKPIHtml(beat.kpis, 'left:84px;top:798px;width:1752px;')}
    `;
  }

  else if (st === 'radial-flux-eds') {
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${beat.hide_disc ? `
        ${beat.image_uri ? `
          <div class="floating-fig fade-in" style="position:absolute;left:76px;right:76px;top:204px;height:576px;">
            <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
          </div>` : ''}
        ${renderKPIHtml(beat.kpis, 'left:84px;top:808px;width:1752px;')}
      ` : `
        <div style="position:absolute;left:84px;top:876px;width:820px;font-family:var(--font-mono);font-size:14.5px;color:#B8C4D4;border-top:1px solid rgba(255,255,255,0.14);padding-top:14px;">
          <span style="color:#DE8A52;">上半圆冲刷 33.4</span> &nbsp;vs&nbsp; <span style="color:#7CC2E8;">下半圆背风影区 11.4 mmol/(m²·s)</span> &nbsp;→&nbsp; <strong style="color:#4AB885;">2.94× 实拍偏析吻合</strong>
        </div>
        ${beat.image_uri ? `
          <div class="floating-fig fade-in" style="position:absolute;left:1040px;top:212px;width:796px;height:710px;flex-direction:column;gap:14px;">
            <img src="${beat.image_uri}" style="max-width:100%;max-height:636px;object-fit:contain;border-radius:10px;border:1px solid rgba(148,175,210,0.16);" />
            <div style="font-size:14.5px;color:#9BA6B8;text-align:center;">${esc(beat.fig_caption || '中试 #3 紧孔炉次拆炉圆鼓探针前盘真实照片')}</div>
          </div>` : ''}
      `}
    `;
  }

  else if (st === 'team-gantt') {
    const team = beat.team || sc.team || [];
    const gantt = beat.gantt || sc.gantt || [];
    const budget = beat.budget || sc.budget || [];
    const inkMain = isLight ? '#0F172A' : '#FFFFFF';
    const inkSub = isLight ? '#475569' : '#A1AAB8';
    const inkMute = isLight ? '#64748B' : '#7C8696';
    const ruleCol = isLight ? 'rgba(15,23,42,0.14)' : 'rgba(255,255,255,0.16)';
    const accentHead = isLight ? '#1E40AF' : 'var(--c-cyan)';
    const m0Col = isLight ? '#15803D' : '#8AD4B0';
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>

      <!-- Left Top: Undergraduate modular division (strictly aligned to 1052px width!) -->
      <div class="fade-in" style="position:absolute;left:84px;top:214px;width:1052px;display:grid;grid-template-columns:1fr 1fr;gap:22px 32px;">
        ${team.map(m => `
          <div style="border-left:2.5px solid ${isLight ? '#2563EB' : 'var(--c-solution)'};padding:4px 0 4px 18px;">
            <div style="font-size:21px;font-weight:600;color:${inkMain};">${esc(m.name)} <span style="font-size:14.5px;color:${accentHead};font-weight:500;margin-left:4px;">${esc(m.role)}</span></div>
            <div style="font-size:15px;color:${inkSub};margin-top:8px;line-height:1.58;">${esc(m.duty)}</div>
          </div>`).join('')}
      </div>

      <!-- Left Bottom: M1-M12 Monochrome Steel-Blue Gantt Chart filling vertical space harmoniously! -->
      <div class="fade-in" style="position:absolute;left:84px;top:492px;width:1052px;border-top:1px solid ${ruleCol};padding-top:24px;">
        <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:18px;">
          <span style="font-family:var(--font-mono);font-size:13.5px;color:${accentHead};font-weight:600;letter-spacing:0.08em;">PROJECT GANTT · 立项日起 12 个月执行计划（M1–M12）</span>
          <span style="font-size:13.5px;color:${m0Col};font-weight:500;">前期基础（M0）：已完成 Ø270 中试六炉对账，不占立项工期</span>
        </div>
        <div style="display:grid;grid-template-columns:224px repeat(12,1fr);gap:4px;align-items:center;font-family:var(--font-mono);font-size:12.5px;color:${inkMute};margin-bottom:12px;">
          <span>阶段任务</span>${Array.from({length:12}, (_,i)=>`<span style="text-align:center;">M${i+1}</span>`).join('')}
        </div>
        ${gantt.map(g => `
          <div style="margin-bottom:22px;">
            <div style="display:grid;grid-template-columns:224px repeat(12,1fr);gap:4px;align-items:center;">
              <div style="font-size:15.5px;color:${inkMain};padding-right:8px;font-weight:500;">${esc(g.label)}</div>
              <div style="grid-column:${g.start + 1} / span ${g.span};height:28px;border-radius:4px;background:${esc(g.color || '#2563EB')};display:flex;align-items:center;justify-content:center;padding:0 10px;font-size:13px;color:${esc(g.text_color || '#FFFFFF')};font-weight:600;white-space:nowrap;">${esc(g.short || g.milestone || '')}</div>
            </div>
            ${g.detail ? `<div style="margin-left:228px;margin-top:6px;font-size:14px;color:${inkSub};line-height:1.45;">${esc(g.detail)}</div>` : ''}
          </div>`).join('')}
      </div>

      <!-- Right: Swiss Architectural Hairline Budget Ledger (strictly aligned with bottom of Gantt!) -->
      <div class="fade-in" style="position:absolute;right:84px;top:214px;width:648px;">
        <div style="font-family:var(--font-mono);font-size:13.5px;color:${accentHead};font-weight:600;letter-spacing:0.08em;margin-bottom:14px;">BUDGET · 北科校级启动经费 2,000 元明细</div>
        <table class="swiss-table">
          <thead><tr><th>预算科目</th><th>金额</th><th>占比</th><th>用途说明</th></tr></thead>
          <tbody>
            ${budget.map(b => `
              <tr>
                <td style="color:${inkMain};font-weight:500;">${esc(b.name)}</td>
                <td style="font-family:var(--font-mono);color:${isLight ? '#1E40AF' : esc(b.color || '#7CC2E8')};font-weight:600;white-space:nowrap;">${fmtVal(b.amount)}</td>
                <td style="font-family:var(--font-mono);">${b.pct}%</td>
                <td style="font-size:14px;color:${inkSub};">${esc(b.note || '')}</td>
              </tr>`).join('')}
            <tr class="highlight-row">
              <td style="font-weight:600;">经费合计</td>
              <td style="font-family:var(--font-mono);font-weight:700;">${fmtVal('2,000 元')}</td>
              <td style="font-family:var(--font-mono);font-weight:700;">100%</td>
              <td style="font-size:13.5px;">校级启动标准，各项允许 10% 内调剂</td>
            </tr>
          </tbody>
        </table>
        <div style="margin-top:28px;padding-top:22px;border-top:1px solid ${ruleCol};font-size:15px;color:${inkSub};line-height:1.72;">
          ${beat.mentor || sc.mentor || ''}
        </div>
        ${(beat.feasibility_note || sc.feasibility_note) ? `
          <div style="margin-top:22px;border-left:3px solid ${isLight ? '#15803D' : '#4AB885'};padding:6px 0 6px 16px;font-size:15px;color:${inkMain};line-height:1.68;">
            ${beat.feasibility_note || sc.feasibility_note}
          </div>` : ''}
      </div>
    `;
  }

  else if (st === 'holo-software-stage') {
    const wins = beat.windows || [];
    html = `
      ${renderTopBar(sc, pageNum)}
      <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
      <p class="c-sub fade-in">${beat.sub || ''}</p>
      ${wins.length ? `
        <div class="fade-in" style="position:absolute;left:84px;top:212px;width:1752px;display:grid;grid-template-columns:repeat(${wins.length},1fr);gap:24px;">
          ${wins.map(w => `
            <div class="glass-frame" style="height:536px;overflow:hidden;">
              <div class="mac-bar">
                <span class="mac-dot" style="background:#FF5F56;"></span>
                <span class="mac-dot" style="background:#FFBD2E;"></span>
                <span class="mac-dot" style="background:#27C93F;"></span>
                <span style="margin-left:8px;font-family:var(--font-mono);font-size:13px;color:${esc(w.color || '#64D2FF')};">${esc(w.title)}</span>
              </div>
              <div style="height:496px;padding:10px;display:flex;align-items:center;justify-content:center;background:#080C14;">
                ${w.image_uri ? `<img src="${w.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;border-radius:4px;" />` : ''}
              </div>
            </div>`).join('')}
        </div>` : ''}
      ${renderKPIHtml(beat.kpis, 'left:84px;top:786px;width:1752px;')}
    `;
  }

  else if (st === 'titanium-eclipse-finale') {
    if (beat.outcomes_mode) {
      const items = beat.outcomes || [];
      html = `
        ${renderTopBar(sc, pageNum)}
        <h1 class="c-headline fade-in">${beat.headline || ''}</h1>
        <p class="c-sub fade-in">${beat.sub || ''}</p>
        ${beat.image_uri ? `
          <div class="eng-frame fade-in" style="position:absolute;left:84px;top:214px;width:960px;height:558px;">
            <div class="eng-bar">
              <span>${esc(beat.win_title || 'PROTOTYPE V1.0 · 前期仿真工具工作区')}</span>
              <span style="color:#64748B;">PYTHON / TKINTER WORKSPACE</span>
            </div>
            <div style="height:524px;padding:10px;display:flex;align-items:center;justify-content:center;background:#06090F;">
              <img src="${beat.image_uri}" style="max-width:100%;max-height:100%;object-fit:contain;" />
            </div>
          </div>` : ''}
        <div class="fade-in" style="position:absolute;right:84px;top:214px;width:740px;display:flex;flex-direction:column;gap:18px;">
          <div style="font-family:var(--font-mono);font-size:13px;color:var(--c-cyan);letter-spacing:0.1em;">EXPECTED OUTCOMES · 结题量化考核指标清单</div>
          ${items.map((it, idx) => `
            <div style="border-left:2px solid ${esc(it.color || '#2997FF')};padding:4px 0 4px 18px;">
              <div style="display:flex;justify-content:space-between;align-items:baseline;">
                <span style="font-size:20px;font-weight:500;color:#FFFFFF;">0${idx+1} · ${esc(it.title)}</span>
                <span style="font-family:var(--font-mono);font-size:13px;color:${esc(it.color || '#64D2FF')};">${esc(it.target_time || '')}</span>
              </div>
              <div style="font-size:15px;color:#A1AAB8;margin-top:6px;line-height:1.55;">${esc(it.desc)}</div>
            </div>`).join('')}
        </div>
        ${renderKPIHtml(beat.kpis, 'left:84px;top:808px;width:1752px;')}
      `;
    } else {
      html = `
        ${renderTopBar(sc, pageNum, true)}
        <div class="fade-in" style="position:absolute;left:96px;right:96px;top:116px;text-align:center;">
          <div style="font-family:var(--font-mono);font-size:15px;font-weight:500;color:var(--c-cyan);letter-spacing:0.16em;margin-bottom:16px;">${esc(beat.eyebrow || '')}</div>
          <h1 style="margin:0;font-size:60px;font-weight:500;color:#FFFFFF;line-height:1.2;letter-spacing:-0.02em;">${beat.headline || ''}</h1>
          <p style="margin:18px auto 0 auto;max-width:1160px;font-size:20.5px;color:#B8BEC8;line-height:1.52;">${beat.sub || ''}</p>
        </div>
        ${renderKPIHtml(beat.kpis, 'left:180px;top:410px;width:1560px;')}
        <div class="fade-in" style="position:absolute;left:88px;right:88px;bottom:106px;display:flex;justify-content:space-between;align-items:flex-end;">
          <div>
            <div style="font-size:32px;font-weight:500;color:#FFFFFF;">${esc(beat.thanks || '感谢各位评审专家聆听，恳请批评指正')}</div>
            <div style="font-size:15.5px;color:#B8BEC8;margin-top:8px;">${esc(beat.footer_left || '')}</div>
          </div>
          <div style="text-align:right;font-family:var(--font-mono);font-size:14px;color:#CBD5E1;line-height:1.78;">
            ${beat.footer_right || ''}
          </div>
        </div>
      `;
    }
  }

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

  // Attach interactive hover highlighting for geometry-wireframe field cards
  viewportEl.querySelectorAll('.wf-field-card').forEach(el => {
    el.addEventListener('pointerenter', () => { state.hoverField = Number(el.dataset.fidx); });
    el.addEventListener('pointerleave', () => { state.hoverField = -1; });
  });
  updateHUD();
}

function updateHUD() {
  const sc = DECK.scenes[state.sceneIdx];
  const totalBeats = sc.beats.length;
  hudCounter.textContent = `${String(state.sceneIdx + 1).padStart(2,'0')} / ${String(DECK.scenes.length).padStart(2,'0')} · BEAT ${state.beatIdx + 1}/${totalBeats}`;
  const pct = ((state.sceneIdx + (state.beatIdx + 1) / totalBeats) / DECK.scenes.length) * 100;
  hudProgBar.style.width = `${pct.toFixed(1)}%`;

  const beat = sc.beats[state.beatIdx] || sc.beats[0];
  notesText.textContent = beat.notes || '（本节拍无提词备注）';
  notesQa.textContent = beat.qa_hint ? `【预判评委追问】${beat.qa_hint}` : '';
  const elapsedSec = Math.floor((Date.now() - state.startTime) / 1000);
  const mm = String(Math.floor(elapsedSec / 60)).padStart(2, '0');
  const ss = String(elapsedSec % 60).padStart(2, '0');
  const targetMin = Number(DECK.target_minutes || 7);
  const overtime = elapsedSec > targetMin * 60;
  const actTarget = sc.target_sec ? `本幕建议 ${sc.target_sec}s` : '';
  notesMeta.innerHTML = `ACT ${state.sceneIdx + 1} / ${DECK.scenes.length}<br><span class="${overtime ? 'overtime' : ''}">总计 ${mm}:${ss} / 0${targetMin}:00</span><br>${actTarget}`;
}
setInterval(() => { if (notesPanel.classList.contains('open')) updateHUD(); }, 1000);

function playTransition(kind) {
  transEl.style.transition = 'none';
  transEl.style.opacity = '0.90';
  transEl.style.transform = kind === 'portal-in' ? 'scale(1.08)' : (kind === 'tear' ? 'translateX(3%)' : 'scale(1)');
  requestAnimationFrame(() => {
    transEl.style.transition = 'opacity 0.44s cubic-bezier(0.22,1,0.36,1), transform 0.44s cubic-bezier(0.22,1,0.36,1)';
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
    const snap = document.getElementById('sel-snap');
    if (snap) snap.style.opacity = '1';
    setTimeout(() => {
      state.sceneIdx = clampedS; state.beatIdx = clampedB; state.beatAge = 0;
      triggerShatter(); renderSceneOverlay();
    }, 160);
    return;
  }

  state.sceneIdx = clampedS;
  state.beatIdx = clampedB;
  state.beatAge = 0;
  state.hoverField = -1;
  if (changedScene) {
    state.sceneAge = 0;
    state.shatterTime = -1;
    playTransition(sc.transition || 'fade');
  }
  renderSceneOverlay();
}

function next() {
  const sc = DECK.scenes[state.sceneIdx];
  if (state.beatIdx + 1 < sc.beats.length) goTo(state.sceneIdx, state.beatIdx + 1);
  else if (state.sceneIdx + 1 < DECK.scenes.length) goTo(state.sceneIdx + 1, 0);
}
function prev() {
  if (state.beatIdx > 0) goTo(state.sceneIdx, state.beatIdx - 1);
  else if (state.sceneIdx > 0) {
    const prevSc = DECK.scenes[state.sceneIdx - 1];
    goTo(state.sceneIdx - 1, prevSc.beats.length - 1);
  }
}

// ============================================================================
// 5. Modals (Overview Grid, Clicker-Safe Q&A Backup Armor Drawer, Blackout, Help)
// ============================================================================
function renderOverview() {
  const grid = document.getElementById('ov-grid');
  grid.innerHTML = DECK.scenes.map((s, idx) => `
    <button class="ov-card ${idx === state.sceneIdx ? 'active' : ''}" data-idx="${idx}">
      <div class="num">${esc(s.chapter)} · ${s.beats.length} BEATS${s.target_sec ? ` · ${s.target_sec}s` : ''}</div>
      <div class="tt">${esc(s.title)}</div>
      <div class="tp">${esc(s.scene_type)}</div>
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
  const jumpsHtml = (cur.jumps && cur.jumps.length)
    ? `<div class="bk-jumps"><span style="font-family:var(--font-mono);font-size:12.5px;color:#64D2FF;">高频追问快速跳转主舞台：</span>` +
      cur.jumps.map(j => `<button class="bk-jump-btn" data-s="${j.scene}" data-b="${j.beat || 0}">${esc(j.q)} →</button>`).join('') + `</div>`
    : '';
  contentEl.innerHTML = `<div class="bk-grid">` + (cur.cards || []).map(c => `
    <div class="bk-card" style="border-top-color:${esc(c.color || '#2997FF')};">
      <h3>${esc(c.title)}</h3>
      ${c.body ? `<p>${c.body}</p>` : ''}
      ${c.bullets ? `<ul>${c.bullets.map(li => `<li>${li}</li>`).join('')}</ul>` : ''}
      ${c.table ? `<table class="bk-table"><thead><tr>${c.table.headers.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${c.table.rows.map(r => `<tr>${r.map(v => `<td>${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody></table>` : ''}
      ${c.image_uri ? `<img class="bk-fig" src="${c.image_uri}" />` : ''}
    </div>
  `).join('') + `</div>` + jumpsHtml;

  contentEl.querySelectorAll('.bk-jump-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      backupModal.classList.remove('open');
      goTo(Number(btn.dataset.s), Number(btn.dataset.b || 0));
    });
  });
}

function toggleBlackout() {
  state.blackout = !state.blackout;
  blackoutEl.classList.toggle('open', state.blackout);
}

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

// Click anywhere advances beat (strictly blocked on split-worlds-drag and right after drag!)
fxCanvas.addEventListener('click', () => {
  if (state.dragMoved || state.draggingSplit) return;
  if (overviewModal.classList.contains('open') || backupModal.classList.contains('open') || state.blackout) return;
  if (DECK.scenes[state.sceneIdx].scene_type === 'split-worlds-drag') return;
  next();
});

window.addEventListener('keydown', (e) => {
  bumpIdle();
  if (e.key === 'Escape') {
    overviewModal.classList.remove('open');
    backupModal.classList.remove('open');
    helpModal.classList.remove('open');
    if (state.blackout) toggleBlackout();
    return;
  }
  if (e.key === 'b' || e.key === 'B') { toggleBlackout(); return; }
  if (state.blackout) return;
  if (e.key === 'q' || e.key === 'Q') {
    if (backupModal.classList.contains('open')) backupModal.classList.remove('open');
    else { renderBackup(state.backupIdx); backupModal.classList.add('open'); }
    return;
  }
  if (overviewModal.classList.contains('open') || backupModal.classList.contains('open')) return;
  if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); next(); }
  else if (e.key === 'ArrowLeft' || e.key === 'Backspace' || e.key === 'PageUp') { e.preventDefault(); prev(); }
  else if (e.key === 'n' || e.key === 'N') { notesPanel.classList.toggle('open'); updateHUD(); }
  else if (e.key === 'o' || e.key === 'O') { renderOverview(); overviewModal.classList.toggle('open'); }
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
// 6. Main 60fps Render Loop (with ?lite=1 30fps cap & hidden-tab pause)
// ============================================================================
let lastTs = performance.now();
function tick(now) {
  requestAnimationFrame(tick);
  if (state.paused || state.blackout) return;
  const rawDt = (now - lastTs) / 1000;
  if (LITE_MODE && rawDt < 0.032) return;
  const dt = Math.min(0.05, rawDt);
  lastTs = now;
  state.t += dt;
  state.sceneAge += dt;
  state.beatAge += dt;
  state.mouseX += (state.targetMouseX - state.mouseX) * Math.min(1, dt * 6);
  state.mouseY += (state.targetMouseY - state.mouseY) * Math.min(1, dt * 6);

  const sc = DECK.scenes[state.sceneIdx];
  const beat = sc.beats[state.beatIdx] || sc.beats[0];

  let glMode = sc.polarity === 'light' ? 5 : 1;
  if (sc.polarity !== 'light') {
    if (sc.scene_type === 'boring-shatter-chamber') {
      glMode = (beat.mode === 'boring' || beat.hero_image_uri) ? 4 : 0;
      const hp = document.getElementById('hero-parallax');
      if (hp) {
        const dx = (state.mouseX - 0.5) * -14;
        const dy = (state.mouseY - 0.5) * -10;
        hp.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0) scale(1.02)`;
      }
    }
    else if (sc.scene_type === 'titanium-eclipse-finale') glMode = beat.outcomes_mode ? 1 : 2;
    else if (sc.scene_type === 'split-worlds-drag') glMode = 3;
    else if (sc.scene_type === 'retort-flow-3d' || sc.scene_type === 'radial-flux-eds' || sc.scene_type === 'scaleup-cascade' || sc.scene_type === 'dark-figure-stage') glMode = 4;
  }

  if (webglReady && gl && glProg) {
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

  drawSceneCanvas(sc, beat, dt, glMode);
}

resize();
renderSceneOverlay();
bumpIdle();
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
    out = out.replace("__HOT__", str(pal.get("hot") or "#FF8A3D"))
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
