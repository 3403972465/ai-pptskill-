#!/usr/bin/env python3
"""Import Markdown, TXT, HTML, DOCX, or PDF documents into a structured slide brief.

Zero required third-party dependencies for MD/TXT/HTML/DOCX (uses Python stdlib
zipfile + xml.etree.ElementTree for .docx). Optional PDF text extraction uses
pypdfium2 or pypdf when installed.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

METRIC_RE = re.compile(
    r"(?:[-+]?\d[\d,]*(?:\.\d+)?\s*(?:%|‰|倍|万|亿|千|元|美元|USD|RMB|CNY|km|m|kg|ms|s|GB|TB|MB|°C|℃|Hz|GHz|kW|MW|px|pt))"
)
MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
MD_BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.+)$")
HTML_TAG_RE = re.compile(r"<[^>]+>")


def _extract_metrics(text: str) -> list[str]:
    seen: list[str] = []
    for m in METRIC_RE.findall(text):
        cleaned = re.sub(r"\s+", " ", m).strip()
        if cleaned and cleaned not in seen:
            seen.append(cleaned)
    return seen[:24]


def _parse_markdown(text: str, fallback_title: str) -> dict[str, Any]:
    lines = text.splitlines()
    title = fallback_title
    sections: list[dict[str, Any]] = []
    tables: list[list[list[str]]] = []
    current: dict[str, Any] | None = None

    i = 0
    while i < len(lines):
        line = lines[i]
        m = MD_HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            heading = m.group(2).strip()
            if level == 1 and title == fallback_title:
                title = heading
            current = {
                "level": level,
                "heading": heading,
                "bullets": [],
                "paragraphs": [],
            }
            sections.append(current)
            i += 1
            continue

        # Detect pipe table
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:-]+\|[\s|:-]+\s*$", lines[i + 1]):
            tbl: list[list[str]] = []
            while i < len(lines) and "|" in lines[i]:
                row_raw = lines[i].strip().strip("|")
                if not re.match(r"^[\s|:-]+$", row_raw):
                    tbl.append([c.strip() for c in row_raw.split("|")])
                i += 1
            if tbl:
                tables.append(tbl)
            continue

        bm = MD_BULLET_RE.match(line)
        if bm:
            if current is None:
                current = {"level": 2, "heading": title, "bullets": [], "paragraphs": []}
                sections.append(current)
            current["bullets"].append(bm.group(1).strip())
        elif line.strip():
            if current is None:
                current = {"level": 2, "heading": title, "bullets": [], "paragraphs": []}
                sections.append(current)
            current["paragraphs"].append(line.strip())
        i += 1

    return {
        "title": title,
        "sections": sections,
        "tables": tables,
        "metrics": _extract_metrics(text),
    }


def _parse_docx(path: Path) -> dict[str, Any]:
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(path, "r") as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    body = root.find("w:body", ns)
    if body is None:
        return {"title": path.stem, "sections": [], "tables": [], "metrics": []}

    md_lines: list[str] = []
    tables: list[list[list[str]]] = []

    for child in body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            texts = [t.text or "" for t in child.findall(".//w:t", ns)]
            para = "".join(texts).strip()
            if not para:
                continue
            pstyle = child.find("./w:pPr/w:pStyle", ns)
            style_val = (pstyle.attrib.get(f"{{{ns['w']}}}val", "") if pstyle is not None else "").lower()
            if "heading1" in style_val or style_val in ("1", "title"):
                md_lines.append(f"# {para}")
            elif "heading2" in style_val or style_val == "2":
                md_lines.append(f"## {para}")
            elif "heading3" in style_val or style_val == "3":
                md_lines.append(f"### {para}")
            elif child.find("./w:pPr/w:numPr", ns) is not None:
                md_lines.append(f"- {para}")
            else:
                md_lines.append(para)
        elif tag == "tbl":
            tbl_rows: list[list[str]] = []
            for tr in child.findall("./w:tr", ns):
                row_cells: list[str] = []
                for tc in tr.findall("./w:tc", ns):
                    cell_text = " ".join(
                        "".join(t.text or "" for t in p.findall(".//w:t", ns)).strip()
                        for p in tc.findall(".//w:p", ns)
                    ).strip()
                    row_cells.append(cell_text)
                if any(row_cells):
                    tbl_rows.append(row_cells)
            if tbl_rows:
                tables.append(tbl_rows)

    parsed = _parse_markdown("\n".join(md_lines), path.stem)
    parsed["tables"].extend(tables)
    full_text = "\n".join(md_lines) + "\n" + "\n".join(" ".join(r) for t in tables for r in t)
    parsed["metrics"] = _extract_metrics(full_text)
    return parsed


def _parse_html(text: str, fallback_title: str) -> dict[str, Any]:
    cleaned = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", text, flags=re.I | re.S)
    cleaned = re.sub(r"<h1[^>]*>(.*?)</h1>", r"\n# \1\n", cleaned, flags=re.I | re.S)
    cleaned = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", cleaned, flags=re.I | re.S)
    cleaned = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n### \1\n", cleaned, flags=re.I | re.S)
    cleaned = re.sub(r"<li[^>]*>(.*?)</li>", r"\n- \1\n", cleaned, flags=re.I | re.S)
    cleaned = re.sub(r"<(?:p|div|br|tr)[^>]*>", "\n", cleaned, flags=re.I)
    plain = html_lib.unescape(HTML_TAG_RE.sub("", cleaned))
    return _parse_markdown(plain, fallback_title)


def _parse_pdf(path: Path) -> dict[str, Any]:
    pages_text: list[str] = []
    try:
        import pypdfium2 as pdfium  # type: ignore

        doc = pdfium.PdfDocument(str(path))
        for i in range(len(doc)):
            tp = doc[i].get_textpage()
            pages_text.append(tp.get_text_range())
            tp.close()
        doc.close()
    except ImportError:
        try:
            import pypdf  # type: ignore

            reader = pypdf.PdfReader(str(path))
            for page in reader.pages:
                pages_text.append(page.extract_text() or "")
        except ImportError as exc:
            raise RuntimeError(
                "PDF import requires pypdfium2 or pypdf (install with: pip install pypdfium2)"
            ) from exc
    combined = "\n\n".join(f"## Page {idx + 1}\n{txt}" for idx, txt in enumerate(pages_text) if txt.strip())
    return _parse_markdown(combined, path.stem)


def import_document(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")
    ext = path.suffix.lower()
    if ext in (".md", ".markdown", ".txt"):
        data = _parse_markdown(path.read_text(encoding="utf-8", errors="replace"), path.stem)
    elif ext in (".html", ".htm"):
        data = _parse_html(path.read_text(encoding="utf-8", errors="replace"), path.stem)
    elif ext == ".docx":
        data = _parse_docx(path)
    elif ext == ".pdf":
        data = _parse_pdf(path)
    else:
        raise ValueError(f"Unsupported file format: {ext!r} (supported: .md, .txt, .html, .docx, .pdf)")

    recommended_slides = max(4, min(14, len(data["sections"]) + 2))
    return {
        "ok": True,
        "source": str(path),
        "format": ext.lstrip("."),
        "title": data["title"],
        "section_count": len(data["sections"]),
        "table_count": len(data["tables"]),
        "recommended_slide_count": recommended_slides,
        "metrics": data["metrics"],
        "sections": data["sections"],
        "tables": data["tables"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract structured outline, tables, and metrics from MD/TXT/HTML/DOCX/PDF."
    )
    parser.add_argument("input", help="Source document path")
    parser.add_argument("--out", default=None, help="Optional output JSON path")
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = parser.parse_args()

    result = import_document(Path(args.input))
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.json or not args.out:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"Imported '{result['title']}' ({result['section_count']} sections, "
            f"{result['table_count']} tables, {len(result['metrics'])} metrics) -> {args.out}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
