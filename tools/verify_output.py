#!/usr/bin/env python3
"""Refuse to deploy an empty, half-built or stale site.

The deploy replaces the live site with whatever this tree holds, so it
must be complete: the front page and archive exist, enough pages were
built, the front page shows a rendered quote dated today (UTC; the
original bug was a page dated 2024 served as "today"), the sitemap and
search index are populated (ssg's sitemap plugin once emitted an empty
urlset on a clean build, which is invisible unless asserted on), no
build cache or GitHub Pages file is published, security.txt is served
at both paths, and every image the pages load comes from cloudcdn.pro.

Usage: verify_output.py <output-dir>
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

MIN_PAGES = 60
IMAGE_HOST = "https://cloudcdn.pro/"
IMAGE_REFS = re.compile(
    r'<img[^>]*\ssrc="(?P<img>[^"]+)"'
    r'|<link[^>]*rel="(?:icon|apple-touch-icon)"[^>]*href="(?P<icon>[^"]+)"'
    r'|<meta[^>]*(?:property|name)="(?:og|twitter):image"[^>]*content="(?P<card>[^"]+)"'
)
UNPUBLISHED = (".ssg-cache", ".ssg-plugin-cache.json", ".meta", "CNAME", "404")


def structure(out: Path) -> list[str]:
    errors = [
        f"{name} missing"
        for name in ("index.html", "archive.html", "404.html")
        if not (out / name).is_file()
    ]
    pages = sum(1 for _ in out.rglob("*.html"))
    if pages < MIN_PAGES:
        errors.append(f"only {pages} pages built, expected >= {MIN_PAGES}")
    errors += [
        f"{name} would be published" for name in UNPUBLISHED if (out / name).exists()
    ]
    for path in ("security.txt", ".well-known/security.txt"):
        text = (
            (out / path).read_text(encoding="utf-8") if (out / path).is_file() else ""
        )
        if "Expires:" not in text:
            errors.append(f"{path} missing or without Expires")
    return errors


def front_page(out: Path) -> list[str]:
    text = (out / "index.html").read_text(encoding="utf-8")
    today = dt.datetime.now(dt.UTC).date()
    errors = []
    if "<blockquote>" not in text:
        errors.append("index.html has no rendered quote")
    if f"{today.day} {today:%B %Y}" not in text:
        errors.append(f"index.html does not show today ({today})")
    return errors


def indexes(out: Path) -> list[str]:
    errors = []
    urls = (out / "sitemap.xml").read_text(encoding="utf-8").count("<url>")
    if urls < MIN_PAGES:
        errors.append(f"sitemap has {urls} urls, expected >= {MIN_PAGES}")
    entries = len(
        json.loads((out / "search-index.json").read_text(encoding="utf-8"))["entries"]
    )
    if entries < MIN_PAGES:
        errors.append(f"search index has {entries} entries, expected >= {MIN_PAGES}")
    return errors


def images(out: Path) -> list[str]:
    off_cdn = set()
    for page in out.rglob("*.html"):
        for match in IMAGE_REFS.finditer(page.read_text(encoding="utf-8")):
            url = next(group for group in match.groups() if group)
            if not url.startswith(IMAGE_HOST):
                off_cdn.add(url)
    return [f"image not on cloudcdn.pro: {url}" for url in sorted(off_cdn)]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    out = Path(argv[1])
    errors = structure(out)
    if not errors:
        errors = front_page(out) + indexes(out) + images(out)
    for error in errors:
        print(f"verify_output: {error}")
    if errors:
        return 1
    print(
        "verify_output: front page dated today, indexes populated, images on cloudcdn.pro"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
