#!/usr/bin/env python3
"""Reduce the built site to what the host should serve.

- ssg writes sitemap.xml, rss.xml, news-sitemap.xml, robots.txt and
  manifest.json into every page directory as well as the root. Pages
  link only the root copies, so the nested ones go.
- The news sitemap lists every dated page as news, and robots.txt does
  not name it; it goes everywhere. So does the CNAME file, which only
  GitHub Pages read, and ssg's build caches.
- The 404 page is published only as the root 404.html (already noindex,
  see not_found.py), so /404/ is not a 200 page that search engines
  report as a soft 404.

Idempotent: a second run removes nothing.

Usage: prune_output.py <output-dir>
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

NESTED_COPIES = (
    "sitemap.xml",
    "rss.xml",
    "news-sitemap.xml",
    "robots.txt",
    "manifest.json",
)
DROPPED_FILES = ("news-sitemap.xml", "CNAME", ".ssg-plugin-cache.json", "_headers")
# `partials` is the empty directory ssg mirrors from _layouts/partials/.
DROPPED_DIRS = (".ssg-cache", ".meta", "404", "partials")


def drop_nested_copies(out: Path) -> int:
    removed = 0
    for page in out.rglob("index.html"):
        if page.parent == out:
            continue
        for name in NESTED_COPIES:
            copy = page.parent / name
            if copy.is_file():
                copy.unlink()
                removed += 1
    return removed


def drop_root_extras(out: Path) -> int:
    removed = 0
    for name in DROPPED_FILES:
        path = out / name
        if path.is_file():
            path.unlink()
            removed += 1
    for name in DROPPED_DIRS:
        path = out / name
        if path.is_dir():
            shutil.rmtree(path)
            removed += 1
    return removed


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    out = Path(argv[1])
    if not (out / "404.html").is_file():
        sys.exit(f"prune_output: {out}/404.html is missing")
    nested = drop_nested_copies(out)
    extras = drop_root_extras(out)
    print(f"prune_output: removed {nested} nested copies and {extras} root extras")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
