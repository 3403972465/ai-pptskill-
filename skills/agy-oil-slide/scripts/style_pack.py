#!/usr/bin/env python3
"""Manage reusable Style Packs for Oil Slide for Antigravity.

Subcommands:
  list                          List built-in and user custom Style Packs
  show <pack_id>                Inspect full palette, typography, and style_dna
  apply <pack_id> --deck <dir>  Write web/theme.json from a Style Pack
  save --deck <dir> --id <id>   Export a deck's web/theme.json as a custom Style Pack
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
BUILTIN_PACKS_DIR = SCRIPT_DIR.parent / "references" / "style-packs"
USER_PACKS_DIR = Path.home() / ".gemini" / "config" / "agy-oil-slide-packs"


def _iter_pack_files() -> list[tuple[str, Path]]:
    found: dict[str, tuple[str, Path]] = {}
    if BUILTIN_PACKS_DIR.is_dir():
        for p in sorted(BUILTIN_PACKS_DIR.glob("*.json")):
            found[p.stem] = ("builtin", p)
    if USER_PACKS_DIR.is_dir():
        for p in sorted(USER_PACKS_DIR.glob("*.json")):
            found[p.stem] = ("user", p)
    return list(found.values())


def load_pack(pack_id: str) -> dict[str, Any]:
    for source, path in _iter_pack_files():
        if path.stem == pack_id:
            data = json.loads(path.read_text(encoding="utf-8"))
            data["_source"] = source
            data["_path"] = str(path)
            return data
    raise FileNotFoundError(f"Style Pack not found: {pack_id!r}")


def list_packs() -> list[dict[str, Any]]:
    items = []
    for source, path in _iter_pack_files():
        data = json.loads(path.read_text(encoding="utf-8"))
        items.append(
            {
                "id": data.get("id", path.stem),
                "name": data.get("name", path.stem),
                "name_en": data.get("name_en", ""),
                "category": data.get("category", ""),
                "polarity": data.get("polarity", "light"),
                "palette": data.get("palette", {}),
                "source": source,
            }
        )
    return items


def apply_pack(
    pack_id: str,
    deck_dir: Path,
    *,
    title: str | None = None,
    ratio: str = "16:9",
    motion: str | None = None,
) -> dict[str, Any]:
    pack = load_pack(pack_id)
    pal = pack.get("palette", {})
    td = pack.get("theme_defaults", {})
    muted = pal.get("muted", "#546270")
    global_css = (
        ".abs { position: absolute; }\n"
        f".slide-eyebrow {{ position: absolute; left: 102px; top: 102px; font-family: var(--font-sans); font-size: 28px; font-weight: 400; color: {muted}; letter-spacing: 0.02em; line-height: 1.2; }}\n"
        f".slide-pagenum {{ position: absolute; right: 100px; top: 104px; font-family: var(--font-num); font-size: 26px; font-weight: 400; color: {muted}; font-variant-numeric: tabular-nums; line-height: 1.2; }}"
    )
    theme = {
        "title": title or deck_dir.name,
        "ratio": ratio,
        "font_style": td.get("font_style", "sans"),
        "polarity": td.get("polarity", pack.get("polarity", "light")),
        "bg": td.get("bg", pal.get("bg", "#F7F9FC")),
        "ink": td.get("ink", pal.get("ink", "#111827")),
        "accent": td.get("accent", pal.get("accent", "#E25328")),
        "motion": motion or td.get("motion", "none"),
        "bg_motion": td.get("bg_motion", "none"),
        "style_pack": pack_id,
        "global_css": global_css,
    }
    web_dir = deck_dir / "web"
    web_dir.mkdir(parents=True, exist_ok=True)
    theme_path = web_dir / "theme.json"
    theme_path.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "pack_id": pack_id,
        "theme_path": str(theme_path),
        "style_dna_zh": pack.get("style_dna_zh", ""),
        "style_dna_en": pack.get("style_dna_en", ""),
    }


def save_pack(deck_dir: Path, pack_id: str, name: str | None = None, style_dna: str = "") -> dict[str, Any]:
    theme_path = deck_dir / "web" / "theme.json"
    if not theme_path.is_file():
        raise FileNotFoundError(f"Deck theme.json not found at {theme_path}")
    theme = json.loads(theme_path.read_text(encoding="utf-8"))
    pack = {
        "id": pack_id,
        "name": name or theme.get("title", pack_id),
        "category": "custom",
        "polarity": theme.get("polarity", "light"),
        "palette": {
            "bg": theme.get("bg", "#F7F9FC"),
            "ink": theme.get("ink", "#111827"),
            "accent": theme.get("accent", "#E25328"),
        },
        "typography": {
            "font_style": theme.get("font_style", "sans"),
        },
        "style_dna_zh": style_dna or f"自定义风格包（底色 {theme.get('bg')} / 墨色 {theme.get('ink')} / 强调色 {theme.get('accent')}）。",
        "theme_defaults": {
            "font_style": theme.get("font_style", "sans"),
            "polarity": theme.get("polarity", "light"),
            "bg": theme.get("bg", "#F7F9FC"),
            "ink": theme.get("ink", "#111827"),
            "accent": theme.get("accent", "#E25328"),
            "motion": theme.get("motion", "none"),
        },
    }
    USER_PACKS_DIR.mkdir(parents=True, exist_ok=True)
    out = USER_PACKS_DIR / f"{pack_id}.json"
    out.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "pack_id": pack_id, "out": str(out)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage reusable agy-oil-slide Style Packs.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List available Style Packs")
    p_list.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show", help="Show a Style Pack in full")
    p_show.add_argument("pack_id")

    p_apply = sub.add_parser("apply", help="Apply a Style Pack to a deck directory")
    p_apply.add_argument("pack_id")
    p_apply.add_argument("--deck", required=True)
    p_apply.add_argument("--title", default=None)
    p_apply.add_argument("--ratio", default="16:9")
    p_apply.add_argument("--motion", default=None, choices=["none", "refined", "cinematic"])
    p_apply.add_argument("--json", action="store_true")

    p_save = sub.add_parser("save", help="Save a deck's theme as a reusable user Style Pack")
    p_save.add_argument("--deck", required=True)
    p_save.add_argument("--id", required=True, dest="pack_id")
    p_save.add_argument("--name", default=None)
    p_save.add_argument("--style-dna", default="")
    p_save.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.cmd == "list":
        packs = list_packs()
        if args.json:
            print(json.dumps(packs, ensure_ascii=False, indent=2))
        else:
            for p in packs:
                pal = p["palette"]
                print(
                    f"{p['id']:<24s} [{p['polarity']:5s}] {p['name']}  "
                    f"(bg={pal.get('bg')} accent={pal.get('accent')}) [{p['source']}]"
                )
    elif args.cmd == "show":
        print(json.dumps(load_pack(args.pack_id), ensure_ascii=False, indent=2))
    elif args.cmd == "apply":
        res = apply_pack(args.pack_id, Path(args.deck), title=args.title, ratio=args.ratio, motion=args.motion)
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else f"Applied {args.pack_id} -> {res['theme_path']}")
    elif args.cmd == "save":
        res = save_pack(Path(args.deck), args.pack_id, name=args.name, style_dna=args.style_dna)
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else f"Saved Style Pack -> {res['out']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
