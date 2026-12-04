#!/usr/bin/env python3
"""Pre-deploy integrity check for the Cathedral site.

Asserts, per page: internal links resolve, images have alt text, SEO head tags
exist, stylesheets are referenced, and the Pinterest verify tag is present.

    python scripts/check_site.py     # exit 0 = all checks pass
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r'(?:href|src)="(/[^"#?]*)"')
IMG = re.compile(r"<img\b[^>]*>", re.I)
failures: list[str] = []
checks = 0


def page_paths() -> list[pathlib.Path]:
    return sorted(p for p in ROOT.rglob("*.html")
                  if "node_modules" not in p.parts and "scripts" not in p.parts)


def resolve(url: str) -> pathlib.Path | None:
    rel = url.lstrip("/")
    direct = ROOT / rel
    if rel and direct.is_file():
        return direct
    if rel == "":
        return ROOT / "index.html"
    index = ROOT / rel / "index.html"
    if index.is_file():
        return index
    return None


def main() -> int:
    global checks
    pages = page_paths()
    titles: dict[str, pathlib.Path] = {}

    for page in pages:
        html = page.read_text(encoding="utf-8")
        rel = page.relative_to(ROOT)
        is_404 = page.name == "404.html"

        # 1 · internal links resolve
        checks += 1
        for url in sorted(set(LINK.findall(html))):
            if url.endswith((".png", ".jpg", ".jpeg", ".svg", ".woff2", ".webp", ".css", ".js")):
                if not (ROOT / url.lstrip("/")).is_file():
                    failures.append(f"{rel}: missing file {url}")
            elif resolve(url) is None:
                failures.append(f"{rel}: broken internal link {url}")

        # 2 · image alt text
        checks += 1
        for tag in IMG.findall(html):
            if not re.search(r'alt="[^"]+"', tag):
                failures.append(f"{rel}: <img> without alt text → {tag[:70]}")

        # 3 · SEO head tags
        checks += 1
        title = re.search(r"<title>(.+?)</title>", html, re.S)
        if not title:
            failures.append(f"{rel}: no <title>")
        else:
            t = title.group(1).strip()
            if t in titles:
                failures.append(f"{rel}: duplicate title with {titles[t].relative_to(ROOT)}")
            titles[t] = page
        if not re.search(r'<meta name="description" content="[^"]{40,}"', html):
            failures.append(f"{rel}: missing or short meta description")

        # 4 · stylesheets
        checks += 1
        for sheet in ("/assets/css/tokens.css", "/assets/css/layout.css"):
            if sheet not in html:
                failures.append(f"{rel}: does not reference {sheet}")

        # 5 · Pinterest verify tag (meta tag claim method)
        if not is_404:
            checks += 1
            if 'name="p:domain_verify"' not in html:
                failures.append(f"{rel}: missing p:domain_verify meta tag")

    for f in failures:
        print("FAIL", f)
    print(f"{len(pages)} pages · {checks} checks · {'ALL PASS' if not failures else str(len(failures)) + ' failure(s)'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
