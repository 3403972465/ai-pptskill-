#!/usr/bin/env python3
"""Zero-PII Pre-Push Repository Security Scanner for agy-oil-slide.

Scans tracked/workspace text files for accidental personal information leaks:
  - Chinese mobile phone numbers (1[3-9]\\d{9})
  - Hardcoded personal Windows/macOS home paths containing real usernames
  - Optional custom forbidden keywords (--forbid or PII_BLOCKLIST env var)

Exits with code 0 when clean, code 1 when any match is detected.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Sequence

TEXT_EXTS = {
    ".py", ".md", ".txt", ".json", ".js", ".mjs", ".ts", ".yml", ".yaml",
    ".html", ".css", ".svg", ".sh", ".ps1", ".toml", ".cfg", ".ini",
}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "verify"}

PHONE_RE = re.compile(r"(?<![\d.])(1[3-9]\d{9})(?!\d)")
WIN_HOME_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+([^\\/\s\"'<>|]+)", re.IGNORECASE)
SAFE_USER_PLACEHOLDERS = {
    "<user>", "user", "username", "runneradmin", "administrator", "default", "you", "yourname",
}


def scan_repo(
    root: Path,
    *,
    forbidden: Sequence[str] = (),
) -> dict:
    findings: list[dict] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_EXTS:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        for lineno, line in enumerate(text.splitlines(), 1):
            for m in PHONE_RE.finditer(line):
                findings.append({"file": rel, "line": lineno, "kind": "phone", "match": m.group(1)})
            for m in WIN_HOME_RE.finditer(line):
                uname = m.group(1).strip()
                if uname.lower() not in SAFE_USER_PLACEHOLDERS and not uname.startswith(("{", "$", "%", "<")):
                    findings.append({"file": rel, "line": lineno, "kind": "home_path", "match": m.group(0)})
            for tok in forbidden:
                tok_s = tok.strip()
                if tok_s and tok_s in line:
                    findings.append({"file": rel, "line": lineno, "kind": "forbidden_token", "match": tok_s})

    return {
        "ok": len(findings) == 0,
        "root": str(root),
        "findings_count": len(findings),
        "findings": findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-PII pre-push scanner.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root to scan")
    parser.add_argument("--forbid", action="append", default=[], help="Additional forbidden literal token (repeatable)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    extra = list(args.forbid)
    env_block = os.environ.get("PII_BLOCKLIST", "")
    if env_block:
        extra.extend(t.strip() for t in env_block.split(",") if t.strip())

    report = scan_repo(Path(args.root).resolve(), forbidden=extra)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if report["ok"]:
            print(f"PII Audit PASSED: 0 findings in {report['root']}")
        else:
            print(f"PII Audit FAILED: {report['findings_count']} finding(s) in {report['root']}")
            for f in report["findings"][:30]:
                print(f"  [{f['kind']}] {f['file']}:{f['line']} -> {f['match']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
