#!/usr/bin/env python3
"""DIY Motion Studio — Parametric & WebGL 2 GLSL Seamless-Loop GIF Baker for WPS/PPTX.

Lets both users (via Oil Slide Studio Workbench) and Antigravity agents DIY completely
custom animated cinema backdrops that play natively, silently, and infinitely in
WPS Presentation, Microsoft PowerPoint, Apple Keynote, and LibreOffice Impress.

Supported engines (all strictly 2*pi periodic for zero-seam looping):
  1. swiss-orb          - Swiss paper + breathing sphere / ring / monolith / dual-orb
  2. aurora-fluid       - Apple Keynote volumetric breathing aurora silk ribbons
  3. stratosphere-clouds- High-altitude sky gradient + 3-layer parallax cloud sea
  4. sunset-ocean       - Cinema dusk/dawn horizon + shimmering waves + optional boat/lighthouse
  5. recursive-frames   - Crisp nested Swiss geometric screen recursion tunnel
  6. laser-reticle      - Sunlit plaster wall + precision target reticle + drifting laser beam
  7. split-worlds       - WebGL 2 raymarched 50/50 split screen (mix & match 6 3D worlds!)
  8. kinetic-grid       - Precision Swiss architectural grid + glowing traveling light pulses
  9. titanium-horizon   - Pure obsidian top quiet zone + Apple-grade luminous eclipse horizon arc
 10. obsidian-bevel     - Pure obsidian center stage + machined titanium/sapphire edge bevel sweeps
 11. custom-glsl        - Freeform GLSL ES 3.00 fragment shader (+ 5 built-in shader starters)
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Color & Spec Utilities
# ---------------------------------------------------------------------------

def hex_to_rgb01(hex_str: str, fallback: tuple[float, float, float] = (0.17, 0.36, 1.0)) -> tuple[float, float, float]:
    s = (hex_str or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return fallback
    try:
        return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)
    except ValueError:
        return fallback


def hex_to_rgb255(hex_str: str, fallback: tuple[int, int, int] = (43, 92, 255)) -> tuple[int, int, int]:
    r, g, b = hex_to_rgb01(hex_str, (fallback[0] / 255.0, fallback[1] / 255.0, fallback[2] / 255.0))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


# ---------------------------------------------------------------------------
# Catalog Metadata (shared by CLI, Python API, and Oil Slide Studio UI)
# ---------------------------------------------------------------------------

WORLD_OPTIONS: list[dict[str, str]] = [
    {"id": "brutalist", "name": "粗野主义混凝土雾城", "en": "Brutalist Concrete Fog"},
    {"id": "alpine", "name": "阿尔卑斯雪峰峡湾", "en": "Alpine Peaks & Fjord"},
    {"id": "cyber-grid", "name": "精密赛博透视网格", "en": "Cyber Perspective Grid"},
    {"id": "desert-dunes", "name": "金色光影流动沙丘", "en": "Sunlit Desert Dunes"},
    {"id": "obsidian-pillars", "name": "黑曜石镜面柱廊", "en": "Obsidian Mirror Pillars"},
    {"id": "deep-cosmos", "name": "深空星云与引力环", "en": "Deep Cosmos Nebula"},
]

WORLD_ID_TO_INT = {w["id"]: idx for idx, w in enumerate(WORLD_OPTIONS)}

SHAPE_OPTIONS: list[dict[str, str]] = [
    {"id": "sphere", "name": "呼吸几何球体"},
    {"id": "ring", "name": "极简轨道圆环"},
    {"id": "monolith", "name": "悬浮旋转方碑"},
    {"id": "dual-orb", "name": "双星交轨焦点"},
]

SHAPE_ID_TO_INT = {s["id"]: idx for idx, s in enumerate(SHAPE_OPTIONS)}

PROP_OPTIONS: list[dict[str, str]] = [
    {"id": "boat", "name": "3D 折纸帆船"},
    {"id": "lighthouse", "name": "海岬灯塔剪影"},
    {"id": "none", "name": "纯粹波光海面"},
]

PROP_ID_TO_INT = {p["id"]: idx for idx, p in enumerate(PROP_OPTIONS)}

CUSTOM_GLSL_STARTERS: dict[str, dict[str, Any]] = {
    "black-hole": {
        "name": "黑洞引力透镜与吸积盘",
        "bg_color": "#05070D",
        "color_a": "#FF7A1A",
        "color_b": "#2B5CFF",
        "color_c": "#FFE8C8",
        "pos_x": 0.65,
        "pos_y": 0.50,
        "scale": 1.0,
        "intensity": 1.0,
        "code": r"""// 黑洞引力透镜与吸积盘 (Strictly 2*PI periodic)
vec2 p = (uv - uPos) * vec2(uRes.x / uRes.y, 1.0) / max(0.35, uScale);
float r = length(p);
float ang = atan(p.y, p.x);

// Subtle deep starfield
vec2 st = floor(uv * vec2(180.0, 100.0));
float star = step(0.992, hash21(st)) * (0.45 + 0.55 * sin(uPhase + hash21(st + 9.1) * 6.283));
vec3 col = uBg + vec3(star * 0.75);

// Warped accretion halo
float swirl = fbm(vec2(r * 6.0 - 0.35 * sin(uPhase), ang * 2.0 + sin(uPhase) * 0.6));
float diskY = abs(p.y * 3.6 - 0.05 * sin(p.x * 8.0 + uPhase));
float disk = exp(-diskY * 14.0) * smoothstep(0.14, 0.25, r) * exp(-max(0.0, r - 0.24) * 3.2);
float ring = exp(-pow((r - 0.215) / 0.022, 2.0));
float glow = exp(-max(0.0, r - 0.18) * 5.0) * 0.45;

// Doppler beaming (brighter left side of accretion flow)
float doppler = 0.65 + 0.55 * smoothstep(-0.35, 0.35, -p.x);
vec3 plasma = mix(uColB, uColA, clamp(swirl * 1.4, 0.0, 1.0));
col += plasma * (disk * 1.65 * doppler + glow * 0.85) * uIntensity;
col += uColC * (ring * (0.95 + 0.3 * sin(ang * 3.0 - uPhase)) + disk * 0.45) * uIntensity;

// Event horizon shadow
float hole = smoothstep(0.185, 0.198, r);
col *= hole;
return col;""",
    },
    "ink-wash": {
        "name": "东方水墨山水流动晕染",
        "bg_color": "#F3F1EA",
        "color_a": "#1C242E",
        "color_b": "#5C6F7E",
        "color_c": "#C83E2B",
        "pos_x": 0.72,
        "pos_y": 0.26,
        "scale": 1.0,
        "intensity": 1.0,
        "code": r"""// 东方水墨流动晕染 (Xuan Paper + Flowing Sumi-e Ridges + Vermilion Seal)
vec3 col = uBg;
float grain = (hash21(floor(uv * uRes * 0.5)) - 0.5) * 0.025;
col += grain;

// 4 layered misty mountain ink silhouettes drifting gently
for (int i = 0; i < 4; i++) {
  float fi = float(i);
  float baseH = 0.52 - fi * 0.11;
  float freq = (2.1 + fi * 1.15) * uScale;
  float drift = 0.12 * sin(uPhase + fi * 1.2) * (1.0 + fi * 0.3);
  float ridge = baseH + 0.14 * (fbm(vec2(uv.x * freq + fi * 3.7 + drift, fi * 1.9)) - 0.45);
  float mask = smoothstep(ridge + 0.015, ridge - 0.02, uv.y);
  float mist = smoothstep(ridge - 0.22, ridge, uv.y);
  vec3 ink = mix(uColB, uColA, fi / 3.0);
  float alpha = mask * mix(0.28, 0.88, fi / 3.0) * (0.35 + 0.65 * mist) * uIntensity;
  col = mix(col, ink, clamp(alpha, 0.0, 0.94));
}

// Subtle floating red seal sun / stamp accent
vec2 sp = (uv - uPos) * vec2(uRes.x / uRes.y, 1.0);
float sunR = 0.065 * uScale + 0.004 * sin(uPhase);
float sun = smoothstep(sunR + 0.004, sunR - 0.004, length(sp));
col = mix(col, uColC, sun * 0.88);
return col;""",
    },
    "liquid-titanium": {
        "name": "苹果液态钛金属流体波纹",
        "bg_color": "#07090F",
        "color_a": "#3B82F6",
        "color_b": "#A8B8D0",
        "color_c": "#F5F7FA",
        "pos_x": 0.50,
        "pos_y": 0.50,
        "scale": 1.0,
        "intensity": 1.0,
        "code": r"""// 苹果液态钛金属波纹 (Domain-warped metallic sheen)
vec2 p = (uv - 0.5) * vec2(uRes.x / uRes.y, 1.0) * 2.2 * uScale;
vec2 q = vec2(
  fbm(p + vec2(0.35 * cos(uPhase), 0.35 * sin(uPhase))),
  fbm(p + vec2(4.2 + 0.35 * sin(uPhase), 1.8 - 0.35 * cos(uPhase)))
);
float h = fbm(p + q * 2.1 * uIntensity);
float h2 = fbm(p + q * 2.1 * uIntensity + vec2(0.03, 0.02));
float spec = clamp((h2 - h) * 18.0, 0.0, 1.0);

vec3 col = mix(uBg, uColA * 0.55, smoothstep(0.25, 0.78, h));
col = mix(col, uColB, smoothstep(0.45, 0.85, q.x) * 0.55);
col += uColC * pow(spec, 2.2) * 0.85 * uIntensity;
col *= 1.0 - 0.38 * length(uv - 0.5);
return col;""",
    },
    "topo-contour": {
        "name": "精密测绘动态等高线地图",
        "bg_color": "#0D1520",
        "color_a": "#38BDF8",
        "color_b": "#1E3A5F",
        "color_c": "#F97316",
        "pos_x": 0.50,
        "pos_y": 0.50,
        "scale": 1.0,
        "intensity": 1.0,
        "code": r"""// 精密测绘等高线地形图 (Animated Topographic Isolines)
vec2 p = (uv - uPos) * vec2(uRes.x / uRes.y, 1.0) * 2.4 * uScale;
float elev = fbm(p + vec2(0.22 * cos(uPhase), 0.22 * sin(uPhase)))
           + 0.35 * fbm(p * 2.1 - vec2(0.18 * sin(uPhase), 0.18 * cos(uPhase)));
float bands = elev * 14.0;
float line = abs(fract(bands) - 0.5);
float major = abs(fract(bands * 0.25) - 0.5);
float thinLine = 1.0 - smoothstep(0.025, 0.06, line);
float boldLine = 1.0 - smoothstep(0.012, 0.03, major);

vec3 col = mix(uBg, uColB, smoothstep(0.35, 1.05, elev) * 0.65);
col = mix(col, uColA, thinLine * 0.55 * uIntensity);
col = mix(col, uColC, boldLine * 0.78 * uIntensity);

// Sweeping radar elevation scanline
float scan = exp(-pow((uv.x - fract(uPhase / 6.2831853)) / 0.035, 2.0));
col += uColA * scan * (0.18 + 0.45 * thinLine);
return col;""",
    },
    "neon-rain": {
        "name": "暗夜建筑雨幕光斑散景",
        "bg_color": "#0A0E17",
        "color_a": "#2B5CFF",
        "color_b": "#E5231B",
        "color_c": "#F5D08A",
        "pos_x": 0.50,
        "pos_y": 0.50,
        "scale": 1.0,
        "intensity": 1.0,
        "code": r"""// 暗夜玻璃雨幕与温暖光斑散景 (Bokeh + Falling Rain Streaks)
vec3 col = mix(uBg, uColA * 0.28, uv.y * 0.7);
float asp = uRes.x / uRes.y;

// Soft pulsing bokeh lights in distance
for (int i = 0; i < 10; i++) {
  float fi = float(i);
  vec2 c = vec2(hash21(vec2(fi, 3.1)), 0.25 + 0.55 * hash21(vec2(fi, 7.7)));
  c.x += 0.015 * sin(uPhase + fi * 1.3);
  float r = (0.04 + 0.06 * hash21(vec2(fi, 11.4))) * uScale;
  float d = length((uv - c) * vec2(asp, 1.0));
  float bokeh = smoothstep(r, r * 0.45, d) * (0.55 + 0.45 * sin(uPhase + fi * 2.1));
  vec3 bCol = (i % 3 == 0) ? uColA : ((i % 3 == 1) ? uColB : uColC);
  col += bCol * bokeh * 0.34 * uIntensity;
}

// Fine diagonal falling rain streaks (strictly periodic in uPhase)
vec2 rv = uv * vec2(48.0 * uScale, 6.0);
float colId = floor(rv.x);
float speed = 1.0 + floor(hash21(vec2(colId, 1.7)) * 2.0);
float yScroll = fract(rv.y + speed * (uPhase / 6.2831853) + hash21(vec2(colId, 5.2)));
float streak = smoothstep(0.18, 0.0, abs(fract(rv.x) - 0.5)) * smoothstep(0.0, 0.7, yScroll) * smoothstep(1.0, 0.85, yScroll);
col += mix(uColA, vec3(0.92, 0.96, 1.0), 0.7) * streak * 0.28 * uIntensity;
return col;""",
    },
}

ENGINE_CATALOG: list[dict[str, Any]] = [
    {
        "id": "swiss-orb",
        "name": "瑞士呼吸几何焦点",
        "desc": "克制留白纸纹底面 + 呼吸悬浮球体 / 圆环 / 方碑 / 双星",
        "controls": ["bg_color", "color_a", "color_b", "shape", "pos_x", "pos_y", "scale", "intensity"],
        "defaults": {
            "bg_color": "#F7F7F5",
            "color_a": "#E5231B",
            "color_b": "#2B5CFF",
            "color_c": "#111318",
            "shape": "sphere",
            "pos_x": 0.70,
            "pos_y": 0.56,
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "aurora-fluid",
        "name": "苹果流光呼吸极光",
        "desc": "Apple Keynote 暗场/浅场丝绸极光流体波，可自由定三色",
        "controls": ["bg_color", "color_a", "color_b", "color_c", "scale", "intensity"],
        "defaults": {
            "bg_color": "#06080D",
            "color_a": "#2997FF",
            "color_b": "#7C3AED",
            "color_c": "#38BDF8",
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "stratosphere-clouds",
        "name": "平流层流动云海",
        "desc": "高空蔚蓝天穹 + 三层视差翻涌阳光云海",
        "controls": ["bg_color", "color_a", "color_b", "pos_y", "scale", "intensity"],
        "defaults": {
            "bg_color": "#265EA0",
            "color_a": "#DCEAF6",
            "color_b": "#7D9EC2",
            "pos_y": 0.44,
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "sunset-ocean",
        "name": "落日波光海平线",
        "desc": "电影感暮光海面 + 实时波纹反光 + 可选折纸船 / 灯塔",
        "controls": ["bg_color", "color_a", "color_b", "prop", "pos_x", "pos_y", "intensity"],
        "defaults": {
            "bg_color": "#262834",
            "color_a": "#F8CE92",
            "color_b": "#182830",
            "prop": "boat",
            "pos_x": 0.54,
            "pos_y": 0.60,
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "recursive-frames",
        "name": "瑞士嵌套画框递归",
        "desc": "无限向内推进的色彩嵌套监视器画框，自带微倾呼吸感",
        "controls": ["bg_color", "color_a", "color_b", "color_c", "pos_y", "scale", "intensity"],
        "defaults": {
            "bg_color": "#F4F2EC",
            "color_a": "#2B5CFF",
            "color_b": "#E5231B",
            "color_c": "#F2A922",
            "pos_y": 0.30,
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "laser-reticle",
        "name": "建筑光影靶心扫描",
        "desc": "暖调建筑灰泥光影墙 + 精密同心圆靶板 + 偏移光束扫描",
        "controls": ["bg_color", "color_a", "color_b", "pos_x", "pos_y", "scale", "intensity"],
        "defaults": {
            "bg_color": "#C7B8A5",
            "color_a": "#FFF2D6",
            "color_b": "#E55428",
            "pos_x": 0.67,
            "pos_y": 0.45,
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "split-worlds",
        "name": "WebGL 双世界自由分屏",
        "desc": "左右两半独立 3D 光线步进世界，6 种主题任意混搭 + 自由调分屏比",
        "controls": ["world_left", "world_right", "split_x", "color_a", "color_b", "intensity"],
        "defaults": {
            "bg_color": "#11161E",
            "color_a": "#2B5CFF",
            "color_b": "#F2A922",
            "world_left": "brutalist",
            "world_right": "alpine",
            "split_x": 0.54,
            "intensity": 1.0,
        },
    },
    {
        "id": "kinetic-grid",
        "name": "瑞士精密脉冲网格",
        "desc": "建筑测绘极简网格 + 沿轴高速穿梭的高亮信号光脉冲",
        "controls": ["bg_color", "color_a", "color_b", "scale", "intensity"],
        "defaults": {
            "bg_color": "#0C111B",
            "color_a": "#2B5CFF",
            "color_b": "#E5231B",
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "titanium-horizon",
        "name": "钛金日蚀地平线（零噪点暗场）",
        "desc": "上方 65% 纯黑安静文字区 + 底部三分之一冷蓝到熔金光学日蚀弧光，无灰雾噪点",
        "controls": ["bg_color", "color_a", "color_b", "color_c", "pos_y", "scale", "intensity"],
        "defaults": {
            "bg_color": "#000000",
            "color_a": "#2997FF",
            "color_b": "#FF7A2F",
            "color_c": "#F8FAFC",
            "pos_y": 0.34,
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "obsidian-bevel",
        "name": "黑曜石钛金光学折角（零遮罩内容暗底）",
        "desc": "中央 85% 纯黑高对比内容舞台 + 右上与左下极简钛金属折角高光掠过",
        "controls": ["bg_color", "color_a", "color_b", "color_c", "scale", "intensity"],
        "defaults": {
            "bg_color": "#000000",
            "color_a": "#2997FF",
            "color_b": "#E86A33",
            "color_c": "#C8D8EC",
            "scale": 1.0,
            "intensity": 1.0,
        },
    },
    {
        "id": "custom-glsl",
        "name": "自由 GLSL 着色器工坊",
        "desc": "终极自由 DIY：内置黑洞/水墨/液态钛/等高线/雨夜模板，支持实时改代码",
        "controls": ["glsl_starter", "bg_color", "color_a", "color_b", "color_c", "pos_x", "pos_y", "scale", "intensity", "shader_code"],
        "defaults": {
            "glsl_starter": "black-hole",
            "bg_color": "#05070D",
            "color_a": "#FF7A1A",
            "color_b": "#2B5CFF",
            "color_c": "#FFE8C8",
            "pos_x": 0.65,
            "pos_y": 0.50,
            "scale": 1.0,
            "intensity": 1.0,
            "shader_code": CUSTOM_GLSL_STARTERS["black-hole"]["code"],
        },
    },
]

# ---------------------------------------------------------------------------
# Unified GLSL ES 3.00 Shader Library (exact 1:1 WYSIWYG between browser & bake!)
# ---------------------------------------------------------------------------

GLSL_COMMON_HEADER = r"""#version 300 es
precision highp float;
in vec2 uv;
out vec4 fragColor;

uniform vec2 uRes;
uniform float uPhase;      // 0 .. 2*PI exact seamless periodic loop
uniform vec3 uBg;
uniform vec3 uColA;
uniform vec3 uColB;
uniform vec3 uColC;
uniform float uScale;
uniform float uIntensity;
uniform vec2 uPos;
uniform float uSplit;
uniform int uModeA;        // world_left / shape / prop
uniform int uModeB;        // world_right

const float PI = 3.14159265359;
const float TAU = 6.28318530718;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i), b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0)), d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  mat2 m = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 5; i++) {
    v += a * noise(p);
    p = m * p * 2.03;
    a *= 0.5;
  }
  return v;
}
float ridgeFbm(vec2 p) {
  float v = 0.0, a = 0.55;
  mat2 m = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 6; i++) {
    float n = 1.0 - abs(noise(p) * 2.0 - 1.0);
    v += a * n * n;
    p = m * p * 2.05;
    a *= 0.48;
  }
  return v;
}
float periodicWave(vec2 p, float shiftX, float fx, float fy) {
  float val = 0.0, amp = 0.5;
  vec2 ph[4] = vec2[4](vec2(0.3,1.1), vec2(2.1,0.7), vec2(4.2,2.9), vec2(1.4,5.1));
  for (int i = 0; i < 4; i++) {
    float ax = TAU * (p.x * fx - shiftX * fx) + ph[i].x;
    float ay = TAU * (p.y * fy) + ph[i].y;
    val += amp * (0.55 * sin(ax) * cos(ay) + 0.45 * cos(ax * 0.7 - ay * 1.1 + ph[i].x));
    fx *= 2.0; fy *= 2.0; amp *= 0.52;
  }
  return val;
}
"""

ENGINE_SHADER_BODIES: dict[str, str] = {
    "swiss-orb": r"""
vec3 renderScene() {
  float asp = uRes.x / uRes.y;
  float amp = 0.014 * uIntensity;
  vec2 c = uPos + vec2(amp * cos(uPhase), amp * 0.85 * sin(uPhase));
  vec2 d = (uv - c) * vec2(asp, 1.0);
  float dist = length(d);
  float rad = 0.275 * uScale + 0.008 * uIntensity * sin(uPhase);
  float px = 1.8 / uRes.y;

  vec3 col = uBg + (hash21(floor(uv * uRes)) - 0.5) * 0.012;
  if (uModeA == 0) {
    // Sphere
    float halo = exp(-pow((dist - rad) / 0.14, 2.0)) * step(rad, dist) * 0.08 * uIntensity;
    float edge = smoothstep(rad + px, rad - px, dist);
    float shade = 1.0 + 0.08 * (-(d.x / max(rad, 1e-4)) * 0.55 + (d.y / max(rad, 1e-4)) * 0.65);
    col = mix(col, uColA, halo);
    col = mix(col, clamp(uColA * shade, 0.0, 1.0), edge);
  } else if (uModeA == 1) {
    // Architectural Orbital Ring
    float thick = 0.048 * uScale;
    float ringD = abs(dist - rad);
    float edge = smoothstep(thick + px, thick - px, ringD);
    float glow = exp(-ringD / 0.08) * 0.14 * uIntensity;
    float ang = atan(d.y, d.x);
    vec3 ringCol = mix(uColA, uColB, 0.5 + 0.5 * sin(ang - uPhase));
    col = mix(col, ringCol, glow);
    col = mix(col, ringCol, edge);
  } else if (uModeA == 2) {
    // Floating Rotating Swiss Monolith
    float a = 0.16 * sin(uPhase) * uIntensity;
    mat2 rot = mat2(cos(a), -sin(a), sin(a), cos(a));
    vec2 q = rot * d;
    vec2 b = vec2(0.22, 0.30) * uScale;
    vec2 sd = abs(q) - b;
    float boxD = length(max(sd, 0.0)) + min(max(sd.x, sd.y), 0.0);
    // Soft offset shadow
    vec2 qs = rot * (d - vec2(0.03, -0.035));
    vec2 sds = abs(qs) - b;
    float shD = length(max(sds, 0.0)) + min(max(sds.x, sds.y), 0.0);
    float sh = smoothstep(0.06, -0.02, shD) * 0.16;
    col *= (1.0 - sh);
    float edge = smoothstep(px, -px, boxD);
    vec3 face = mix(uColA, uColB, clamp((q.y / b.y) * 0.35 + 0.5, 0.0, 1.0) * 0.35);
    col = mix(col, face, edge);
  } else {
    // Dual Orbiting Spheres
    vec2 c1 = uPos + vec2(0.11 * uScale * cos(uPhase), 0.07 * uScale * sin(uPhase));
    vec2 c2 = uPos - vec2(0.12 * uScale * cos(uPhase), 0.08 * uScale * sin(uPhase));
    float d1 = length((uv - c1) * vec2(asp, 1.0));
    float d2 = length((uv - c2) * vec2(asp, 1.0));
    float r1 = 0.22 * uScale, r2 = 0.145 * uScale;
    col = mix(col, uColB, exp(-max(0.0, d2 - r2) / 0.10) * 0.12 * uIntensity);
    col = mix(col, uColB, smoothstep(r2 + px, r2 - px, d2));
    col = mix(col, uColA, exp(-max(0.0, d1 - r1) / 0.12) * 0.12 * uIntensity);
    col = mix(col, uColA, smoothstep(r1 + px, r1 - px, d1));
  }
  return col;
}
""",
    "aurora-fluid": r"""
vec3 renderScene() {
  vec2 p = uv;
  float asp = uRes.x / uRes.y;
  vec2 q = (p - 0.5) * vec2(asp, 1.0) * uScale;
  vec3 col = uBg;

  // 3 silky volumetric Apple Keynote aurora ribbons (exact 2*PI periodic!)
  float w1 = sin(q.x * 2.4 + uPhase + 0.65 * sin(q.y * 3.1 - uPhase));
  float r1 = exp(-pow((q.y - 0.14 * w1 + 0.08) / 0.24, 2.0));

  float w2 = cos(q.x * 1.9 - uPhase + 0.55 * cos(q.y * 2.5 + uPhase * 2.0));
  float r2 = exp(-pow((q.y + 0.16 * w2 - 0.06) / 0.28, 2.0));

  float w3 = sin(q.x * 3.2 + uPhase * 2.0 - q.y * 1.8);
  float r3 = exp(-pow((q.y - 0.11 * w3 - 0.18) / 0.19, 2.0));

  float lumBg = dot(uBg, vec3(0.299, 0.587, 0.114));
  if (lumBg > 0.55) {
    // Light ceramic prism mode: soft additive pastel glaze
    col = mix(col, uColA, clamp(r1 * 0.26 * uIntensity, 0.0, 0.6));
    col = mix(col, uColB, clamp(r2 * 0.22 * uIntensity, 0.0, 0.5));
    col = mix(col, uColC, clamp(r3 * 0.18 * uIntensity, 0.0, 0.45));
  } else {
    // Dark keynote titanium mode: luminous additive silk
    col += uColA * r1 * 0.52 * uIntensity;
    col += uColB * r2 * 0.44 * uIntensity;
    col += uColC * r3 * 0.36 * uIntensity;
    // Diagonal studio titanium sheen highlight
    float sheen = exp(-pow(((q.x * 0.72 + q.y * 0.68) - 0.55 * sin(uPhase)) / 0.26, 2.0));
    col += mix(uColA, vec3(1.0), 0.65) * sheen * 0.14 * uIntensity;
  }
  col += (hash21(floor(uv * uRes)) - 0.5) * 0.014;
  return clamp(col, 0.0, 1.0);
}
""",
    "stratosphere-clouds": r"""
vec3 renderScene() {
  float u = uPhase / TAU;
  float yDown = 1.0 - uv.y;
  float horizon = clamp(1.0 - uPos.y, 0.28, 0.72);
  vec3 midSky = mix(uBg, uColA, 0.48);
  float t1 = pow(clamp(yDown / horizon, 0.0, 1.0), 0.85);
  vec3 sky = mix(uBg, midSky, t1);
  float t2 = pow(clamp((yDown - horizon * 0.58) / (horizon * 0.65), 0.0, 1.0), 1.25);
  sky = mix(sky, uColA, t2);

  vec3 cloudHi = vec3(0.99, 0.995, 1.0);
  vec3 cloudDeep = mix(uColB, uBg * 0.65, 0.35);

  float amp = 0.055 * uScale * uIntensity;
  float fFar = periodicWave(vec2(uv.x, yDown * 1.4), u * 0.5, 2.0, 2.0);
  float fMid = periodicWave(vec2(uv.x, yDown * 1.8), u * 1.0, 2.0, 2.0);
  float fNear = periodicWave(vec2(uv.x, yDown * 2.2), u * 2.0, 1.0, 2.0);

  vec3 col = sky;
  float hFar = horizon + amp * 0.85 * fFar;
  float mFar = smoothstep(hFar, hFar + 0.045, yDown);
  col = mix(col, mix(cloudHi, uColB, smoothstep(hFar, hFar + 0.14, yDown) * 0.45), mFar * 0.85);

  float hMid = horizon + 0.10 + amp * 1.15 * fMid;
  float mMid = smoothstep(hMid, hMid + 0.032, yDown);
  col = mix(col, mix(cloudHi, uColB, smoothstep(hMid, hMid + 0.16, yDown) * 0.62), mMid * 0.94);

  float hNear = horizon + 0.22 + amp * 1.25 * fNear;
  float mNear = smoothstep(hNear, hNear + 0.028, yDown);
  col = mix(col, mix(cloudHi, cloudDeep, smoothstep(hNear, hNear + 0.17, yDown) * 0.72), mNear);

  float mist = exp(-pow((yDown - (horizon + 0.02)) / 0.08, 2.0)) * 0.22;
  col = mix(col, uColA, mist);
  return clamp(col + (hash21(floor(uv * uRes)) - 0.5) * 0.01, 0.0, 1.0);
}
""",
    "sunset-ocean": r"""
float sdTri(vec2 p, vec2 a, vec2 b, vec2 c) {
  vec2 e0 = b - a, e1 = c - b, e2 = a - c;
  vec2 v0 = p - a, v1 = p - b, v2 = p - c;
  vec2 pq0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0.0, 1.0);
  vec2 pq1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0.0, 1.0);
  vec2 pq2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0.0, 1.0);
  float s = sign(e0.x * e2.y - e0.y * e2.x);
  vec2 d = min(min(
    vec2(dot(pq0, pq0), s * (v0.x * e0.y - v0.y * e0.x)),
    vec2(dot(pq1, pq1), s * (v1.x * e1.y - v1.y * e1.x))),
    vec2(dot(pq2, pq2), s * (v2.x * e2.y - v2.y * e2.x)));
  return -sqrt(d.x) * sign(d.y);
}
vec3 renderScene() {
  float asp = uRes.x / uRes.y;
  float horizon = clamp(uPos.y, 0.30, 0.72);
  vec2 sunPos = vec2(uPos.x, horizon + 0.025);
  float u = uPhase / TAU;

  // Sky
  vec3 skyMid = mix(uBg, uColA, 0.45);
  float ty = clamp((1.0 - uv.y) / max(0.05, 1.0 - horizon), 0.0, 1.0);
  vec3 sky = mix(uBg, skyMid, ty);
  sky = mix(sky, uColA, pow(clamp((ty - 0.42) / 0.58, 0.0, 1.0), 1.4));
  float cn = periodicWave(vec2(uv.x, uv.y * 2.4), u * 0.5, 2.0, 2.0);
  float cb = clamp((cn + 0.18) * 1.4, 0.0, 1.0) * smoothstep(horizon, 0.96, uv.y);
  sky = mix(sky, uBg * 1.35, cb * 0.42);
  float sd = length((uv - sunPos) * vec2(asp, 1.0));
  float sunGlow = exp(-sd * 4.5) * 0.65 + exp(-sd * 14.0) * 0.85;
  sky += mix(uColA, vec3(1.0, 0.98, 0.92), 0.55) * sunGlow * 0.68 * uIntensity;

  // Perspective Sea below horizon
  float depth = max(0.012, (horizon - uv.y) / max(0.05, horizon));
  float zW = 1.0 / depth;
  float xW = (uv.x - 0.5) * zW * 1.15;
  float w1 = sin(zW * 2.4 + uPhase + 0.9 * sin(xW * 0.7));
  float w2 = sin(zW * 5.2 - uPhase * 2.0 + xW * 1.3);
  float w3 = cos(zW * 9.5 + uPhase * 3.0 - xW * 2.1);
  float slope = 0.48 * w1 + 0.32 * w2 + 0.20 * w3;

  float sunDx = abs(uv.x - sunPos.x) / (0.045 + 0.22 * depth);
  float sparkle = pow(clamp(slope * 0.5 + 0.5, 0.0, 1.0), 2.3) * exp(-sunDx * sunDx * 1.4);
  float fres = clamp(1.0 - depth * 0.72, 0.18, 0.85);
  vec3 sea = mix(uColB, mix(uColB, uColA, 0.42), fres * 0.58);
  sea += (slope * 0.5 + 0.5) * vec3(0.08, 0.10, 0.09);
  sea += sparkle * mix(uColA, vec3(1.0, 0.96, 0.84), 0.5) * 1.12 * uIntensity;
  sea = mix(sea, uColA, exp(-pow((uv.y - horizon) / 0.045, 2.0)) * 0.52);

  vec3 col = (uv.y < horizon) ? sea : sky;

  // Optional crisp foreground prop (0 = origami boat, 1 = lighthouse, 2 = none)
  if (uModeA == 0) {
    vec2 bc = vec2(0.685 + 0.006 * sin(uPhase), horizon * 0.38 - 0.012 * sin(uPhase + 0.5));
    float tilt = 0.042 * sin(uPhase) * uIntensity;
    mat2 rot = mat2(cos(tilt), -sin(tilt), sin(tilt), cos(tilt));
    vec2 bp = rot * ((uv - bc) * vec2(asp, 1.0));
    // Reflection shadow
    float sh = smoothstep(0.025, 0.0, length((bp - vec2(0.0, -0.045)) * vec2(0.45, 1.9)) - 0.045);
    col = mix(col, uColB * 0.5, sh * 0.45);
    // Back sail, sunlit right sail, left shaded hull, right crisp hull
    if (sdTri(bp, vec2(-0.006, 0.165), vec2(0.088, 0.005), vec2(-0.075, 0.008)) < 0.0) col = vec3(0.94, 0.92, 0.88);
    if (sdTri(bp, vec2(-0.006, 0.165), vec2(0.088, 0.005), vec2(0.012, -0.004)) < 0.0) col = vec3(1.0, 0.985, 0.96);
    if (sdTri(bp, vec2(-0.165, 0.045), vec2(0.012, -0.004), vec2(-0.088, -0.040)) < 0.0) col = vec3(0.76, 0.75, 0.74);
    if (sdTri(bp, vec2(0.012, -0.004), vec2(0.185, 0.058), vec2(0.100, -0.036)) < 0.0
     || sdTri(bp, vec2(0.012, -0.004), vec2(0.100, -0.036), vec2(-0.088, -0.040)) < 0.0) col = vec3(0.95, 0.94, 0.91);
  } else if (uModeA == 1) {
    // Minimalist headland lighthouse silhouette + sweeping beacon beam
    vec2 lp = (uv - vec2(0.78, horizon)) * vec2(asp, 1.0);
    float tower = step(abs(lp.x), mix(0.024, 0.012, clamp(lp.y / 0.18, 0.0, 1.0))) * step(0.0, lp.y) * step(lp.y, 0.18);
    float rock = step(lp.y, 0.025 * cos(lp.x * 14.0)) * step(abs(lp.x), 0.14) * step(-0.03, lp.y);
    col = mix(col, uBg * 0.55, max(tower, rock));
    vec2 lamp = lp - vec2(0.0, 0.175);
    float beamAng = 0.25 * sin(uPhase);
    vec2 bDir = vec2(-cos(beamAng), sin(beamAng));
    float proj = dot(lamp, bDir);
    float perp = abs(lamp.x * (-bDir.y) + lamp.y * bDir.x);
    float beam = exp(-pow(perp / (0.015 + max(0.0, proj) * 0.22), 2.0)) * smoothstep(0.0, 0.04, proj) * exp(-proj * 1.4);
    col += mix(uColA, vec3(1.0), 0.6) * (beam * 0.65 + exp(-length(lamp) * 32.0) * 1.2) * uIntensity;
  }
  return clamp(col + (hash21(floor(uv * uRes)) - 0.5) * 0.01, 0.0, 1.0);
}
""",
    "recursive-frames": r"""
vec3 renderScene() {
  float splitY = clamp(uPos.y, 0.0, 0.45);
  if (uv.y < splitY) {
    return uBg;
  }
  float u = uPhase / TAU;
  vec2 topUv = vec2(uv.x, (uv.y - splitY) / max(0.05, 1.0 - splitY));
  vec2 p = topUv - 0.5;
  vec3 pal[5] = vec3[5](uBg, vec3(0.08, 0.095, 0.13), uColA, uColB, uColC);
  vec3 col = vec3(0.08, 0.095, 0.13);

  float baseScale = 0.62 * uScale;
  for (int k = 18; k >= -5; k--) {
    float t = float(k) - u;
    float sc = pow(1.34, t - 6.0);
    vec2 halfB = vec2(baseScale * sc);
    if (halfB.x < 0.004) continue;
    float ang = radians(2.8 * uIntensity * sin(0.55 * t));
    mat2 rot = mat2(cos(ang), -sin(ang), sin(ang), cos(ang));
    vec2 q = rot * p;
    vec2 ad = abs(q) - halfB;
    float d = max(ad.x, ad.y);
    if (d < 0.0) {
      int idx = ((k % 5) + 5) % 5;
      vec3 fCol = pal[idx];
      float edge = smoothstep(-0.003 * min(1.2, sc + 0.4), 0.0, d);
      vec3 bCol = (idx == 1) ? vec3(0.95) : vec3(0.07, 0.08, 0.10);
      col = mix(fCol, bCol, edge * 0.85);
    }
  }
  return col;
}
""",
    "laser-reticle": r"""
vec3 renderScene() {
  float asp = uRes.x / uRes.y;
  // Warm plaster architectural wall gradient + diagonal window light shafts
  float grad = clamp(0.35 * (1.0 - uv.x) + 0.65 * (1.0 - uv.y), 0.0, 1.0);
  vec3 wall = mix(uBg * 1.08, uBg * 0.62, grad);
  float s1 = exp(-pow((uv.x * 0.9 - (1.0 - uv.y) * 0.55 - 0.04) / 0.11, 2.0));
  float s2 = exp(-pow((uv.x * 0.9 - (1.0 - uv.y) * 0.55 - 0.30) / 0.14, 2.0));
  wall += (s1 + s2) * vec3(0.10, 0.085, 0.06);

  // Target board shadow + matte white architectural board
  vec2 tc = uPos;
  vec2 boardHalf = vec2(0.24, 0.33) * uScale;
  vec2 bp = uv - tc;
  vec2 shD = abs(bp - vec2(0.014, -0.022)) - boardHalf;
  if (max(shD.x, shD.y) < 0.0) wall *= 0.65;

  vec3 col = wall;
  vec2 bd = abs(bp) - boardHalf;
  if (max(bd.x, bd.y) < 0.0) {
    col = vec3(0.965, 0.96, 0.945);
    if (max(bd.x, bd.y) > -0.003) col = vec3(0.82, 0.80, 0.77);
    vec2 rp = bp * vec2(asp, 1.0);
    float r = length(rp);
    // 5 concentric reticle rings
    for (int i = 1; i <= 5; i++) {
      float rr = (0.048 + float(i - 1) * 0.063) * uScale;
      float ring = 1.0 - smoothstep(0.0014, 0.0032, abs(r - rr));
      col = mix(col, vec3(0.42, 0.40, 0.38), ring * 0.72);
    }
    // Crosshairs
    float maxCross = 0.34 * uScale;
    float cx = (1.0 - smoothstep(0.0012, 0.0026, abs(rp.y))) * step(abs(rp.x), maxCross);
    float cy = (1.0 - smoothstep(0.0012, 0.0026, abs(rp.x))) * step(abs(rp.y), maxCross);
    col = mix(col, vec3(0.62, 0.60, 0.57), max(cx, cy) * 0.55);
    // Bullseye gold dot
    col = mix(col, vec3(0.84, 0.66, 0.28), smoothstep(0.013, 0.010, r));
  }

  // Oscillating off-bullseye precision laser beam from lower-left
  vec2 orig = vec2(0.0, 0.04);
  vec2 tgt = tc + vec2(0.0, -(0.048 + 0.024 * sin(uPhase)) * uIntensity);
  vec2 dir = normalize(tgt - orig);
  float vlen = length(tgt - orig);
  vec2 rel = uv - orig;
  float proj = dot(rel, dir);
  float perp = abs(rel.x * (-dir.y) + rel.y * dir.x);
  float along = step(0.0, proj) * step(proj, vlen * 1.48);

  float core = exp(-pow(perp / 0.0045, 2.0)) * along;
  float halo = exp(-pow(perp / 0.026, 2.0)) * along * 0.36;
  float imp = exp(-pow(length((uv - tgt) * vec2(asp, 1.0)) / 0.025, 2.0)) * 0.95;

  col += uColA * (core * 1.0 + halo * 0.85) * uIntensity;
  col += uColB * imp * uIntensity;
  return clamp(col + (hash21(floor(uv * uRes)) - 0.5) * 0.012, 0.0, 1.0);
}
""",
    "split-worlds": r"""
// --- 6 Mix-and-Match 3D Raymarched / Procedural Worlds ---
float mapBrutal(vec3 p) {
  float ground = p.y;
  vec2 cell = floor(p.xz / 2.4);
  vec2 q = mod(p.xz, 2.4) - 1.2;
  float hRand = hash21(cell + 17.3);
  float cx = abs((cell.x + 0.5) * 2.4);
  float towerH = mix(1.4 + 5.2 * hRand * hRand, 0.0, step(cx, 1.3));
  if (towerH < 0.05) return ground;
  vec2 bSize = vec2(0.86 + 0.14 * hash21(cell + 3.1));
  vec3 d = abs(vec3(q.x, p.y - towerH * 0.5, q.y)) - vec3(bSize.x, towerH * 0.5, bSize.y);
  return min(ground, length(max(d, 0.0)) + min(max(d.x, max(d.y, d.z)), 0.0));
}
vec3 normBrutal(vec3 p) {
  vec2 e = vec2(0.008, 0.0);
  return normalize(vec3(
    mapBrutal(p + e.xyy) - mapBrutal(p - e.xyy),
    mapBrutal(p + e.yxy) - mapBrutal(p - e.yxy),
    mapBrutal(p + e.yyx) - mapBrutal(p - e.yyx)));
}
vec3 worldBrutalist(vec2 q, float ph) {
  vec3 ro = vec3(0.28 * sin(ph), 2.35 + 0.08 * cos(ph), -5.8 + 0.35 * sin(ph));
  vec3 fw = normalize(vec3(-0.2, 1.35, 4.0) - ro);
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), fw));
  vec3 rd = normalize(fw + q.x * rt * 1.15 + q.y * cross(fw, rt) * 1.15);
  float skyG = clamp(rd.y * 1.8 + 0.25, 0.0, 1.0);
  vec3 skyCol = mix(vec3(0.62, 0.65, 0.69), vec3(0.16, 0.19, 0.23), pow(skyG, 0.75));
  float t = 0.0; bool hit = false;
  for (int i = 0; i < 110; i++) {
    vec3 p = ro + rd * t;
    float d = mapBrutal(p);
    if (d < 0.004) { hit = true; break; }
    if (t > 36.0) break;
    vec2 cs = (step(0.0, rd.xz) * 2.4 - mod(p.xz, 2.4)) / (rd.xz + sign(rd.xz) * 1e-5);
    t += min(d * 0.65, max(0.04, min(cs.x, cs.y) + 0.02));
  }
  vec3 col = skyCol;
  if (hit) {
    vec3 p = ro + rd * t, n = normBrutal(p);
    float dif = clamp(dot(n, normalize(vec3(-0.55 + 0.12 * sin(ph), 0.78, -0.45))), 0.0, 1.0);
    float fac = 1.0;
    if (abs(n.y) < 0.5 && p.y > 0.15) {
      fac = mix(0.28, 0.96, max(smoothstep(0.32, 0.38, fract(p.y * 3.8)), smoothstep(0.18, 0.24, fract((p.x + p.z) * 2.2))));
    }
    float ao = clamp(mapBrutal(p + n * 0.35) / 0.35, 0.22, 1.0);
    vec3 mat = (p.y < 0.02) ? vec3(0.25, 0.27, 0.30) : mix(vec3(0.18, 0.20, 0.23), vec3(0.76, 0.78, 0.81), fac);
    col = mix(mat * (0.28 * ao + 0.82 * dif * ao), skyCol, clamp(1.0 - exp(-t * t * 0.0042), 0.0, 0.95));
  }
  float lum = dot(col, vec3(0.299, 0.587, 0.114));
  return pow(clamp(mix(vec3(lum), col, 0.18), 0.0, 1.0), vec3(0.95));
}

float alpineH(vec2 xz) {
  float bayOpen = smoothstep(7.2, 13.5, xz.y + 0.25 * sin(xz.x * 0.45));
  float lh = smoothstep(0.4, -4.5, xz.x) * smoothstep(2.0, 7.5, xz.y);
  float m = ridgeFbm(xz * 0.14 + vec2(3.2, 1.7)) * (6.2 * bayOpen + 3.4 * lh);
  float hills = fbm(xz * 0.30 + vec2(8.1, 4.4)) * 1.15 * max(bayOpen, lh);
  float fg = smoothstep(2.6, 0.2, xz.y) * (0.36 + 0.22 * fbm(xz * 0.9));
  return max(m + hills, fg) - 0.34;
}
vec3 worldAlpine(vec2 q, float ph) {
  vec3 ro = vec3(0.15 * sin(ph), 2.55 + 0.06 * cos(ph), -1.4);
  vec3 fw = normalize(vec3(0.9, 1.15, 10.5) - ro);
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), fw));
  vec3 rd = normalize(fw + q.x * rt * 1.15 + q.y * cross(fw, rt) * 1.15);
  vec3 sunDir = normalize(vec3(0.48, 0.56, 0.68));
  vec3 skyCol = mix(vec3(0.78, 0.89, 0.98), vec3(0.20, 0.47, 0.80), pow(clamp(rd.y, 0.0, 1.0), 0.58));
  float t = 0.2; bool hitL = false;
  for (int i = 0; i < 88; i++) {
    vec3 p = ro + rd * t;
    float df = p.y - alpineH(p.xz);
    if (df < 0.015 * t) { hitL = true; break; }
    if (t > 42.0) break;
    t += max(0.08, df * 0.42);
  }
  float tW = (rd.y < -0.001) ? (-ro.y / rd.y) : 1e5;
  bool hitW = (tW > 0.0 && tW < 40.0 && (!hitL || tW < t));
  vec3 col = skyCol;
  if (hitW) {
    vec3 wp = ro + rd * tW;
    vec3 wn = normalize(vec3(0.024 * (sin(wp.x*9.5+wp.z*7.0-ph*2.0)+cos(wp.x*15.0-wp.z*11.5+ph*3.0)), 1.0, 0.03 * sin(wp.z*24.0-ph*2.0)));
    vec3 ref = reflect(rd, wn);
    float fres = pow(1.0 - max(dot(-rd, wn), 0.0), 4.0);
    vec3 wCol = mix(vec3(0.08, 0.38, 0.50), vec3(0.18, 0.58, 0.66), smoothstep(0.0, 0.38, clamp(alpineH(wp.xz) + 0.34, 0.0, 1.0)));
    col = mix(wCol, vec3(0.62, 0.82, 0.95), 0.25 + 0.6 * fres) + vec3(1.0, 0.97, 0.90) * pow(max(dot(ref, sunDir), 0.0), 140.0) * 1.3;
    col = mix(col, vec3(0.76, 0.88, 0.96), clamp(1.0 - exp(-tW * 0.028), 0.0, 0.85));
  } else if (hitL) {
    vec3 p = ro + rd * t;
    vec2 e = vec2(0.06, 0.0);
    vec3 n = normalize(vec3(alpineH(p.xz-e.xy)-alpineH(p.xz+e.xy), 0.12, alpineH(p.xz-e.yx)-alpineH(p.xz+e.yx)));
    vec3 alb = mix(vec3(0.20, 0.42, 0.19), vec3(0.45, 0.46, 0.49), smoothstep(0.55, 0.82, 1.0 - n.y) + smoothstep(1.2, 2.5, p.y));
    alb = mix(alb, vec3(0.95, 0.97, 1.0), clamp(smoothstep(2.0, 3.2, p.y) * smoothstep(0.42, 0.72, n.y), 0.0, 1.0));
    col = alb * (vec3(1.05, 0.98, 0.88) * clamp(dot(n, sunDir), 0.0, 1.0) + vec3(0.45, 0.62, 0.82) * 0.45);
    col = mix(col, vec3(0.76, 0.88, 0.96), clamp(1.0 - exp(-t * 0.032), 0.0, 0.88));
  }
  return clamp(col, 0.0, 1.0);
}

vec3 worldCyberGrid(vec2 q, float ph, vec3 accent) {
  vec3 col = vec3(0.03, 0.05, 0.10);
  float horizon = 0.06;
  if (q.y > horizon) {
    // Deep cyber dusk sky + glowing digital horizon sun
    float g = clamp((q.y - horizon) * 1.2, 0.0, 1.0);
    col = mix(accent * 0.42, vec3(0.03, 0.05, 0.11), pow(g, 0.65));
    float dSun = length(q - vec2(0.0, horizon + 0.18));
    col += mix(accent, vec3(1.0, 0.95, 0.9), 0.4) * exp(-dSun * 4.5) * 0.85 * uIntensity;
  } else {
    float z = 0.65 / max(0.015, horizon - q.y);
    float x = q.x * z;
    float zMove = z + (ph / TAU) * 2.0;
    float gx = 1.0 - smoothstep(0.03, 0.08, abs(fract(x * 0.75) - 0.5));
    float gz = 1.0 - smoothstep(0.03, 0.08, abs(fract(zMove * 0.75) - 0.5));
    float grid = max(gx, gz);
    float fade = exp(-z * 0.12);
    col = mix(vec3(0.03, 0.05, 0.10), accent * 1.25, grid * fade * uIntensity);
    col += accent * exp(-abs(q.y - horizon) * 18.0) * 0.65;
  }
  return clamp(col, 0.0, 1.0);
}

float duneH(vec2 xz, float ph) {
  return 0.75 * sin(xz.x * 0.42 + 0.6 * sin(xz.y * 0.25)) + 0.35 * sin(xz.y * 0.55 - xz.x * 0.25 + 0.2 * sin(ph)) + 0.15 * fbm(xz * 0.5);
}
vec3 worldDesertDunes(vec2 q, float ph) {
  vec3 ro = vec3(0.25 * sin(ph), 2.1, -3.5);
  vec3 fw = normalize(vec3(0.0, 0.4, 6.0) - ro);
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), fw));
  vec3 rd = normalize(fw + q.x * rt * 1.15 + q.y * cross(fw, rt) * 1.15);
  vec3 sunDir = normalize(vec3(-0.65 + 0.18 * sin(ph), 0.34, 0.65));
  vec3 skyCol = mix(vec3(0.95, 0.76, 0.54), vec3(0.24, 0.46, 0.74), pow(clamp(rd.y * 1.4, 0.0, 1.0), 0.65));
  float t = 0.2; bool hit = false;
  for (int i = 0; i < 80; i++) {
    vec3 p = ro + rd * t;
    float df = p.y - duneH(p.xz, ph);
    if (df < 0.015 * t) { hit = true; break; }
    if (t > 38.0) break;
    t += max(0.08, df * 0.5);
  }
  vec3 col = skyCol;
  if (hit) {
    vec3 p = ro + rd * t;
    vec2 e = vec2(0.05, 0.0);
    vec3 n = normalize(vec3(duneH(p.xz-e.xy, ph)-duneH(p.xz+e.xy, ph), 0.10, duneH(p.xz-e.yx, ph)-duneH(p.xz+e.yx, ph)));
    float dif = clamp(dot(n, sunDir), 0.0, 1.0);
    vec3 sand = mix(vec3(0.48, 0.26, 0.14), vec3(0.96, 0.74, 0.46), pow(dif, 0.75));
    col = mix(sand, vec3(0.95, 0.78, 0.58), clamp(1.0 - exp(-t * 0.042), 0.0, 0.88));
  }
  return clamp(col, 0.0, 1.0);
}

vec3 worldObsidianPillars(vec2 q, float ph, vec3 accent) {
  vec3 ro = vec3(0.2 * sin(ph), 1.65, -4.5 + 0.3 * cos(ph));
  vec3 fw = normalize(vec3(0.0, 1.1, 4.0) - ro);
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), fw));
  vec3 rd = normalize(fw + q.x * rt * 1.15 + q.y * cross(fw, rt) * 1.15);
  vec3 col = mix(vec3(0.04, 0.05, 0.08), accent * 0.28, exp(-abs(rd.y) * 5.0));
  // Architectural vertical obsidian monoliths reflected in mirror floor
  float t = 0.2; bool hit = false;
  for (int i = 0; i < 72; i++) {
    vec3 p = ro + rd * t;
    vec2 cell = floor(p.xz / 3.0);
    vec2 pq = mod(p.xz, 3.0) - 1.5;
    float inGap = step(abs((cell.x + 0.5) * 3.0), 1.6);
    float dBox = length(max(abs(pq) - vec2(0.55), 0.0)) + min(max(abs(pq.x)-0.55, abs(pq.y)-0.55), 0.0);
    float d = mix(dBox, 10.0, inGap);
    d = min(d, p.y);
    if (d < 0.01) { hit = true; break; }
    if (t > 28.0) break;
    t += max(0.04, d * 0.65);
  }
  if (hit) {
    vec3 p = ro + rd * t;
    float rim = exp(-abs(fract(p.y * 0.85 - ph / TAU) - 0.5) * 18.0) * step(0.05, p.y);
    vec3 mat = (p.y < 0.03) ? vec3(0.06, 0.08, 0.12) + accent * 0.12 * sin(p.z * 2.0 - ph) : vec3(0.09, 0.10, 0.13);
    col = mix(mat + accent * rim * 0.9 * uIntensity, vec3(0.04, 0.05, 0.08), clamp(1.0 - exp(-t * 0.08), 0.0, 0.92));
  }
  return clamp(col, 0.0, 1.0);
}

vec3 worldDeepCosmos(vec2 q, float ph, vec3 accent) {
  vec3 col = vec3(0.02, 0.03, 0.07);
  float n1 = fbm(q * 2.2 + vec2(0.25 * cos(ph), 0.25 * sin(ph)));
  float n2 = fbm(q * 3.6 - vec2(0.2 * sin(ph), 0.2 * cos(ph)));
  col += accent * pow(n1, 2.0) * 0.85 * uIntensity;
  col += vec3(0.65, 0.35, 0.95) * pow(n2, 2.4) * 0.55 * uIntensity;
  // Crisp planetary ring halo
  float r = length(q - vec2(0.0, -0.05));
  col += mix(accent, vec3(1.0), 0.5) * exp(-pow((r - 0.42) / 0.022, 2.0)) * 0.72;
  // Twinkling stars
  vec2 st = floor(q * 65.0);
  float star = step(0.988, hash21(st)) * (0.5 + 0.5 * sin(ph + hash21(st + 4.1) * TAU));
  col += vec3(star * 0.9);
  return clamp(col, 0.0, 1.0);
}

vec3 evalWorld(int mode, vec2 q, float ph, vec3 accent) {
  if (mode == 0) return worldBrutalist(q, ph);
  if (mode == 1) return worldAlpine(q, ph);
  if (mode == 2) return worldCyberGrid(q, ph, accent);
  if (mode == 3) return worldDesertDunes(q, ph);
  if (mode == 4) return worldObsidianPillars(q, ph, accent);
  return worldDeepCosmos(q, ph, accent);
}

vec3 renderScene() {
  float split = clamp(uSplit, 0.15, 0.85);
  float asp = uRes.x / uRes.y;
  vec3 col;
  if (uv.x < split) {
    vec2 q = vec2((uv.x / split - 0.5) * 2.0 * (split * asp), (uv.y - 0.5) * 2.0);
    col = evalWorld(uModeA, q, uPhase, uColA);
  } else {
    float rw = 1.0 - split;
    vec2 q = vec2(((uv.x - split) / rw - 0.5) * 2.0 * (rw * asp), (uv.y - 0.5) * 2.0);
    col = evalWorld(uModeB, q, uPhase, uColB);
  }
  col *= mix(1.0, 0.76, smoothstep(0.64, 1.0, uv.y));
  return pow(clamp(col, 0.0, 1.0), vec3(0.93));
}
""",
    "kinetic-grid": r"""
vec3 renderScene() {
  float asp = uRes.x / uRes.y;
  vec2 g = uv * vec2(16.0 * asp, 16.0) * uScale;
  vec2 cell = floor(g);
  vec2 f = fract(g);
  float gx = 1.0 - smoothstep(0.018, 0.042, min(f.x, 1.0 - f.x));
  float gy = 1.0 - smoothstep(0.018, 0.042, min(f.y, 1.0 - f.y));
  float grid = max(gx, gy);

  vec3 col = uBg;
  col = mix(col, uColA, grid * 0.26 * uIntensity);

  // Traveling periodic orthogonal signal pulses along rows & columns
  float u = uPhase / TAU;
  float pulseX = exp(-pow(fract(uv.x - u - hash21(vec2(cell.y, 2.1))) / 0.14, 2.0)) * gy;
  float pulseY = exp(-pow(fract(uv.y + u - hash21(vec2(cell.x, 7.3))) / 0.14, 2.0)) * gx;
  col += uColA * pulseX * 0.95 * uIntensity;
  col += uColB * pulseY * 0.95 * uIntensity;

  // Crisp glowing intersection crosses
  float crossDot = smoothstep(0.11, 0.03, length(min(f, 1.0 - f)));
  float blink = 0.35 + 0.65 * sin(uPhase + hash21(cell) * TAU);
  col += mix(uColA, uColB, step(0.5, hash21(cell + 9.2))) * crossDot * blink * 0.45 * uIntensity;
  return clamp(col, 0.0, 1.0);
}
""",
    "titanium-horizon": r"""
vec3 renderScene() {
  // Pure obsidian upper quiet zone (top ~65%) + razor-sharp curved titanium eclipse horizon
  float asp = uRes.x / uRes.y;
  float R = 2.35 / max(0.5, uScale);
  vec2 center = vec2(0.5, uPos.y - R);
  vec2 p = (uv - center) * vec2(asp, 1.0);
  float d = length(p) - R;

  // Dual-tone Apple Keynote sapphire-to-molten-copper spectral gradient along the arc
  float drift = 0.07 * sin(uPhase);
  float t = smoothstep(0.16, 0.84, uv.x + drift);
  vec3 rimTint = mix(uColA, uColB, t);

  // Crisp optical core line + controlled atmospheric bloom strictly hugging the horizon
  float core = exp(-pow(d / 0.0055, 2.0));
  float innerGlow = exp(-max(0.0, -d) * 7.5) * smoothstep(0.02, -0.002, d) * 0.48;
  float outerCorona = exp(-max(0.0, d) * 26.0) * smoothstep(-0.002, 0.012, d) * 0.34;
  float zenith = exp(-pow((uv.x - 0.50 - 0.04 * cos(uPhase)) / 0.19, 2.0));
  float breathe = 0.90 + 0.10 * cos(uPhase);

  vec3 col = uBg;
  col += rimTint * (innerGlow + outerCorona) * uIntensity * breathe;
  col += mix(rimTint, uColC, 0.55 + 0.35 * zenith) * core * 1.35 * uIntensity * breathe;

  // Clamp upper 60% strictly quiet so headline typography sits on pure obsidian
  float quiet = smoothstep(0.46, 0.34, uv.y);
  col = mix(uBg, col, 1.0 - quiet * 0.0);
  if (d > 0.18) col = uBg;
  return clamp(col, 0.0, 1.0);
}
""",
    "obsidian-bevel": r"""
vec3 renderScene() {
  // Pure obsidian central stage (85%+ quiet) with razor-sharp corner titanium bevel glints
  float asp = uRes.x / uRes.y;
  vec2 p = (uv - 0.5) * vec2(asp, 1.0);

  // Diagonal architectural chamfer lines strictly hugging upper-right & lower-left corners
  float trLine = (p.x * 0.55 + p.y * 0.83) - (0.76 / max(0.65, uScale));
  float blLine = (-p.x * 0.55 - p.y * 0.83) - (0.78 / max(0.65, uScale));

  float trRim = exp(-pow(trLine / 0.009, 2.0));
  float trRim2 = exp(-pow((trLine - 0.048) / 0.007, 2.0));
  float trBody = smoothstep(-0.005, 0.09, trLine) * 0.14;

  float blRim = exp(-pow(blLine / 0.009, 2.0));
  float blBody = smoothstep(-0.005, 0.09, blLine) * 0.12;

  // Periodic optical specular sweep running cleanly along the machined titanium chamfers
  float sweep = sin(uPhase) * 0.28;
  float trSpec = exp(-pow((p.x - 0.42 - sweep) / 0.24, 2.0));
  float trWarm = exp(-pow((p.x - 0.72 + sweep * 0.5) / 0.14, 2.0));
  float blSpec = exp(-pow((p.x + 0.58 + sweep * 0.8) / 0.24, 2.0));

  vec3 col = uBg;
  col += vec3(0.18, 0.21, 0.27) * (trBody + blBody);
  col += mix(uColA, uColC, 0.45) * (trRim * (0.45 + 0.85 * trSpec) + blRim * (0.35 + 0.75 * blSpec)) * uIntensity;
  col += mix(uColC, uColB, 0.65) * trRim2 * (0.30 + 0.90 * trWarm) * uIntensity;
  return clamp(col, 0.0, 1.0);
}
""",
}


def build_fragment_shader(engine: str, shader_code: str = "") -> str:
    if engine == "custom-glsl":
        body = (shader_code or CUSTOM_GLSL_STARTERS["black-hole"]["code"]).strip()
        if "void main(" in body:
            return GLSL_COMMON_HEADER + "\n" + body
        return (
            GLSL_COMMON_HEADER
            + "\nvec3 renderScene() {\n"
            + body
            + "\n}\nvoid main() { fragColor = vec4(clamp(renderScene(), 0.0, 1.0), 1.0); }\n"
        )
    body = ENGINE_SHADER_BODIES.get(engine, ENGINE_SHADER_BODIES["swiss-orb"])
    return GLSL_COMMON_HEADER + "\n" + body + "\nvoid main() { fragColor = vec4(clamp(renderScene(), 0.0, 1.0), 1.0); }\n"


def get_catalog() -> dict[str, Any]:
    """Return full catalog + GLSL shader sources for 1:1 browser live preview in Oil Slide Studio."""
    return {
        "engines": ENGINE_CATALOG,
        "worlds": WORLD_OPTIONS,
        "shapes": SHAPE_OPTIONS,
        "props": PROP_OPTIONS,
        "glsl_starters": CUSTOM_GLSL_STARTERS,
        "glsl_header": GLSL_COMMON_HEADER,
        "engine_bodies": ENGINE_SHADER_BODIES,
    }


def _build_bake_html(frag_shader: str) -> str:
    fs_json = json.dumps(frag_shader)
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>html,body,canvas{{margin:0;padding:0;width:100%;height:100%;display:block;overflow:hidden;background:#000}}</style></head>
<body><canvas id="c"></canvas><script>
const canvas = document.getElementById('c');
const gl = canvas.getContext('webgl2', {{ preserveDrawingBuffer: true, antialias: false }});
if (!gl) throw new Error('WebGL2 unavailable');
const vs = `#version 300 es
in vec2 p; out vec2 uv;
void main() {{ uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }}`;
const fs = {fs_json};
function compile(type, src) {{
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('GLSL: ' + gl.getShaderInfoLog(s));
  return s;
}}
const prog = gl.createProgram();
gl.attachShader(prog, compile(gl.VERTEX_SHADER, vs));
gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fs));
gl.linkProgram(prog);
if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error('LINK: ' + gl.getProgramInfoLog(prog));
gl.useProgram(prog);
const buf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, buf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, -1,1, 1,-1, 1,1]), gl.STATIC_DRAW);
const loc = gl.getAttribLocation(prog, 'p');
gl.enableVertexAttribArray(loc);
gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

const U = {{
  uRes: gl.getUniformLocation(prog, 'uRes'),
  uPhase: gl.getUniformLocation(prog, 'uPhase'),
  uBg: gl.getUniformLocation(prog, 'uBg'),
  uColA: gl.getUniformLocation(prog, 'uColA'),
  uColB: gl.getUniformLocation(prog, 'uColB'),
  uColC: gl.getUniformLocation(prog, 'uColC'),
  uScale: gl.getUniformLocation(prog, 'uScale'),
  uIntensity: gl.getUniformLocation(prog, 'uIntensity'),
  uPos: gl.getUniformLocation(prog, 'uPos'),
  uSplit: gl.getUniformLocation(prog, 'uSplit'),
  uModeA: gl.getUniformLocation(prog, 'uModeA'),
  uModeB: gl.getUniformLocation(prog, 'uModeB'),
}};

window.renderFrame = (cfg) => {{
  if (canvas.width !== cfg.w || canvas.height !== cfg.h) {{
    canvas.width = cfg.w; canvas.height = cfg.h;
    gl.viewport(0, 0, cfg.w, cfg.h);
  }}
  if (U.uRes) gl.uniform2f(U.uRes, cfg.w, cfg.h);
  if (U.uPhase) gl.uniform1f(U.uPhase, cfg.phase);
  if (U.uBg) gl.uniform3fv(U.uBg, cfg.bg);
  if (U.uColA) gl.uniform3fv(U.uColA, cfg.colA);
  if (U.uColB) gl.uniform3fv(U.uColB, cfg.colB);
  if (U.uColC) gl.uniform3fv(U.uColC, cfg.colC);
  if (U.uScale) gl.uniform1f(U.uScale, cfg.scale);
  if (U.uIntensity) gl.uniform1f(U.uIntensity, cfg.intensity);
  if (U.uPos) gl.uniform2f(U.uPos, cfg.posX, cfg.posY);
  if (U.uSplit) gl.uniform1f(U.uSplit, cfg.splitX);
  if (U.uModeA) gl.uniform1i(U.uModeA, cfg.modeA);
  if (U.uModeB) gl.uniform1i(U.uModeB, cfg.modeB);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
  gl.finish();
  return canvas.toDataURL('image/png');
}};
</script></body></html>"""


def _fallback_pillow_frames(spec: dict[str, Any], w: int, h: int, n_frames: int) -> list[Image.Image]:
    """Pure NumPy/Pillow periodic fallback when Playwright/WebGL2 is unavailable."""
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    bg = np.array(hex_to_rgb255(spec.get("bg_color", "#0A0F1A")), dtype=np.float32)
    ca = np.array(hex_to_rgb255(spec.get("color_a", "#2B5CFF")), dtype=np.float32)
    cb = np.array(hex_to_rgb255(spec.get("color_b", "#E5231B")), dtype=np.float32)
    px = float(spec.get("pos_x", 0.65))
    py = 1.0 - float(spec.get("pos_y", 0.50))
    sc = float(spec.get("scale", 1.0))
    asp = w / float(h)
    frames: list[Image.Image] = []
    for i in range(n_frames):
        ph = 2.0 * math.pi * i / n_frames
        cx = px + 0.02 * math.cos(ph)
        cy = py + 0.02 * math.sin(ph)
        dist = np.sqrt(((xx - cx) * asp) ** 2 + (yy - cy) ** 2)
        wave = 0.5 + 0.5 * np.sin(xx * 6.283 * sc + ph) * np.cos(yy * 6.283 * sc - ph)
        orb = np.exp(-((dist / (0.28 * sc)) ** 2))
        img = bg[None, None, :] * (1.0 - orb[:, :, None] * 0.75) + ca[None, None, :] * (orb[:, :, None] * 0.75)
        img = img * (1.0 - wave[:, :, None] * 0.25) + cb[None, None, :] * (wave[:, :, None] * 0.25)
        frames.append(Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8)))
    return frames


def save_seamless_gif(
    frames: list[Image.Image],
    out_path: Path,
    *,
    fps: int = 16,
    colors: int = 240,
    dither: str = "none",
) -> dict[str, Any]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    duration_ms = max(20, int(round(1000.0 / max(1, fps))))
    n = len(frames)
    sample_idx = sorted({0, n // 4, n // 2, (3 * n) // 4})
    strip = Image.new("RGB", (frames[0].width, frames[0].height * len(sample_idx)))
    for row, idx in enumerate(sample_idx):
        strip.paste(frames[idx], (0, row * frames[0].height))
    pal = strip.quantize(colors=max(16, min(256, colors)), method=Image.Quantize.MEDIANCUT)
    # Default dither="none" prevents ugly Floyd-Steinberg salt-and-pepper speckling
    # on smooth dark obsidian gradients when scaled to 1920x1080 in WPS/PowerPoint.
    dither_mode = Image.Dither.FLOYDSTEINBERG if str(dither).lower() in ("floyd", "fs", "floydsteinberg") else Image.Dither.NONE
    q_frames = [f.quantize(palette=pal, dither=dither_mode) for f in frames]
    q_frames[0].save(
        out_path,
        save_all=True,
        append_images=q_frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
    return {
        "ok": True,
        "path": str(out_path),
        "frames": n,
        "fps": fps,
        "dither": "floyd" if dither_mode == Image.Dither.FLOYDSTEINBERG else "none",
        "size": [frames[0].width, frames[0].height],
        "bytes": out_path.stat().st_size,
    }


def bake_diy_gif(spec: dict[str, Any], out_path: Path, *, force_pillow: bool = False) -> dict[str, Any]:
    """Bake a custom DIY motion spec into a WPS-universal seamless looping animated GIF."""
    engine = str(spec.get("engine") or "swiss-orb").strip().lower()
    w = max(160, min(1280, int(spec.get("width", 960))))
    h = max(90, min(720, int(spec.get("height", 540))))
    n_frames = max(8, min(60, int(spec.get("frames", 28))))
    fps = max(8, min(24, int(spec.get("fps", 16))))
    colors = max(32, min(256, int(spec.get("colors", 240))))
    dither = str(spec.get("dither") or "none").strip().lower()
    shader_code = str(spec.get("shader_code") or "")
    if engine == "custom-glsl" and not shader_code.strip():
        starter = str(spec.get("glsl_starter") or "black-hole")
        shader_code = CUSTOM_GLSL_STARTERS.get(starter, CUSTOM_GLSL_STARTERS["black-hole"])["code"]

    mode_a = 0
    mode_b = 1
    if engine == "split-worlds":
        mode_a = WORLD_ID_TO_INT.get(str(spec.get("world_left") or "brutalist"), 0)
        mode_b = WORLD_ID_TO_INT.get(str(spec.get("world_right") or "alpine"), 1)
    elif engine == "swiss-orb":
        mode_a = SHAPE_ID_TO_INT.get(str(spec.get("shape") or "sphere"), 0)
    elif engine == "sunset-ocean":
        mode_a = PROP_ID_TO_INT.get(str(spec.get("prop") or "boat"), 0)

    cfg_base = {
        "w": w,
        "h": h,
        "bg": list(hex_to_rgb01(str(spec.get("bg_color") or "#0A0F1A"))),
        "colA": list(hex_to_rgb01(str(spec.get("color_a") or "#2B5CFF"))),
        "colB": list(hex_to_rgb01(str(spec.get("color_b") or "#E5231B"))),
        "colC": list(hex_to_rgb01(str(spec.get("color_c") or "#F2A922"))),
        "scale": max(0.3, min(3.0, float(spec.get("scale", 1.0)))),
        "intensity": max(0.1, min(2.5, float(spec.get("intensity", 1.0)))),
        "posX": max(0.05, min(0.95, float(spec.get("pos_x", 0.65)))),
        "posY": max(0.05, min(0.95, float(spec.get("pos_y", 0.50)))),
        "splitX": max(0.15, min(0.85, float(spec.get("split_x", 0.54)))),
        "modeA": mode_a,
        "modeB": mode_b,
    }

    frames: list[Image.Image] = []
    renderer = "webgl2"
    if not force_pillow:
        frag_shader = build_fragment_shader(engine, shader_code)
        html = _build_bake_html(frag_shader)
        try:
            from playwright.sync_api import sync_playwright

            launch_arg_sets = (
                ["--use-gl=angle", "--use-angle=d3d11", "--ignore-gpu-blocklist"]
                if sys.platform == "win32"
                else ["--ignore-gpu-blocklist"]
            )
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=launch_arg_sets)
                page = browser.new_page(viewport={"width": w, "height": h})
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.set_content(html, wait_until="load")
                if errors:
                    browser.close()
                    raise RuntimeError("; ".join(errors))
                for i in range(n_frames):
                    cfg = dict(cfg_base, phase=2.0 * math.pi * i / float(n_frames))
                    url = page.evaluate("(c) => window.renderFrame(c)", cfg)
                    raw = base64.b64decode(url.split(",", 1)[1])
                    frames.append(Image.open(io.BytesIO(raw)).convert("RGB"))
                browser.close()
        except Exception as exc:
            if engine == "custom-glsl":
                return {"ok": False, "error": f"GLSL compile/render error: {exc}"}
            frames = _fallback_pillow_frames(spec, w, h, n_frames)
            renderer = "pillow-fallback"
    else:
        frames = _fallback_pillow_frames(spec, w, h, n_frames)
        renderer = "pillow-fallback"

    res = save_seamless_gif(frames, out_path, fps=fps, colors=colors, dither=dither)
    res["engine"] = engine
    res["renderer"] = renderer
    return res


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="DIY Motion Studio — Bake custom seamless WPS animated GIFs.")
    parser.add_argument("--catalog", action="store_true", help="Print full DIY engine catalog JSON")
    parser.add_argument("--spec", help="Path to JSON spec file")
    parser.add_argument("--engine", default="swiss-orb", help="Engine ID (swiss-orb, aurora-fluid, split-worlds, custom-glsl, ...)")
    parser.add_argument("--preset", help="GLSL starter preset ID when --engine custom-glsl")
    parser.add_argument("--shader-file", help="Path to custom GLSL snippet file")
    parser.add_argument("--bg-color", default=None)
    parser.add_argument("--color-a", default=None)
    parser.add_argument("--color-b", default=None)
    parser.add_argument("--color-c", default=None)
    parser.add_argument("--world-left", default="brutalist")
    parser.add_argument("--world-right", default="alpine")
    parser.add_argument("--shape", default="sphere")
    parser.add_argument("--prop", default="boat")
    parser.add_argument("--split-x", type=float, default=0.54)
    parser.add_argument("--pos-x", type=float, default=None)
    parser.add_argument("--pos-y", type=float, default=None)
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--intensity", type=float, default=1.0)
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=540)
    parser.add_argument("--frames", type=int, default=28)
    parser.add_argument("--fps", type=int, default=16)
    parser.add_argument("--colors", type=int, default=240)
    parser.add_argument("--dither", choices=["none", "floyd"], default="none", help="GIF quantization dither mode (default: none to avoid dark-gradient speckles)")
    parser.add_argument("--out", help="Output .gif path")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.catalog:
        print(json.dumps(get_catalog(), ensure_ascii=False, indent=2))
        return 0

    if not args.out:
        raise SystemExit("--out <path.gif> is required unless --catalog is passed")

    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    else:
        eng_meta = next((e for e in ENGINE_CATALOG if e["id"] == args.engine), ENGINE_CATALOG[0])
        spec = dict(eng_meta["defaults"])
        spec["engine"] = args.engine
        if args.engine == "custom-glsl" and args.preset and args.preset in CUSTOM_GLSL_STARTERS:
            st = CUSTOM_GLSL_STARTERS[args.preset]
            spec.update({k: v for k, v in st.items() if k != "name"})
            spec["glsl_starter"] = args.preset
            spec["shader_code"] = st["code"]
        if args.shader_file:
            spec["shader_code"] = Path(args.shader_file).read_text(encoding="utf-8")
        for k, v in (
            ("bg_color", args.bg_color),
            ("color_a", args.color_a),
            ("color_b", args.color_b),
            ("color_c", args.color_c),
            ("pos_x", args.pos_x),
            ("pos_y", args.pos_y),
        ):
            if v is not None:
                spec[k] = v
        spec.update(
            {
                "world_left": args.world_left,
                "world_right": args.world_right,
                "shape": args.shape,
                "prop": args.prop,
                "split_x": args.split_x,
                "scale": args.scale,
                "intensity": args.intensity,
                "width": args.width,
                "height": args.height,
                "frames": args.frames,
                "fps": args.fps,
                "colors": args.colors,
                "dither": args.dither,
            }
        )

    res = bake_diy_gif(spec, Path(args.out))
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if res.get("ok"):
            print(f"Baked DIY GIF ({res['engine']}, {res['renderer']}, {res['frames']}f) -> {res['path']} ({res['bytes']/1024:.1f} KB)")
        else:
            print(f"Bake failed: {res.get('error')}", file=sys.stderr)
            return 1
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
