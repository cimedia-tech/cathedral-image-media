#!/usr/bin/env python3
"""Copy gate for the Cathedral site.

Enforces the banned-phrase list and em-dash budget from
marketing/CONTENT-STANDARDS.md against rendered page text.

    python scripts/lint_copy.py          # exit 0 = clean, 1 = issues
"""
from __future__ import annotations

import pathlib
import re
import sys

BANNED = [
    "unlock", "unleash", "elevate", "supercharge",
    "game-changer", "game changer", "must-have", "must have",
    "seamless", "seamlessly", "robust", "delve",
    "navigate the landscape", "in today's fast-paced world",
    "here's the thing", "the truth is", "only today",
    "revolutionary", "cutting-edge", "world-class", "best-in-class",
    "take it to the next level", "synergy", "leverage the",
]

TAG = re.compile(r"<(script|style)\b.*?</\1>|<[^>]+>", re.S | re.I)
ROOT = pathlib.Path(__file__).resolve().parent.parent


def visible_text(html: str) -> str:
    html = TAG.sub(" ", html)
    html = html.replace("&amp;", "&").replace("&nbsp;", " ").replace("&#39;", "'")
    return re.sub(r"\s+", " ", html).strip()


def main() -> int:
    pages = sorted(p for p in ROOT.rglob("*.html") if "node_modules" not in p.parts and "scripts" not in p.parts)
    issues: list[str] = []

    for page in pages:
        text = visible_text(page.read_text(encoding="utf-8"))
        low = text.lower()
        for phrase in BANNED:
            if phrase in low:
                issues.append(f"{page.relative_to(ROOT)}: banned phrase '{phrase}'")
        words = len(text.split())
        dashes = text.count("\u2014")
        if words and dashes > max(1, words // 150):
            issues.append(f"{page.relative_to(ROOT)}: {dashes} em-dashes in {words} words (max {max(1, words // 150)})")

    for issue in issues:
        print("FAIL", issue)
    print(f"{len(pages)} pages scanned · {'clean' if not issues else str(len(issues)) + ' issue(s)'}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
