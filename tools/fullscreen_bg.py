#!/usr/bin/env python3
"""Promote each quote's banner to a full-screen background.

The quote pages carry the banner as an <img> inside the article. This
lifts it out, marks <body> with `data-banner="<key>"`, and writes one
rule per distinct banner to /banners.css, so the stylesheet can paint it
edge to edge behind the whole viewport, the way the original wiserone
site did. No inline style is written: the pages' Content-Security-Policy
allows stylesheets from the site's own origin only.

The image is removed from the flow rather than hidden: leaving it would
download the same bytes twice and put a decorative duplicate in the
accessibility tree.

Pages without a banner (archive, about, 404) are left alone and simply
render on the flat paper colour.
"""

from __future__ import annotations

import hashlib
import html
import pathlib
import re
import sys

# the banner is the only <img> the generator emits, wrapped in its own <p>
IMG_P = re.compile(r"<p>\s*<img[^>]*\bsrc=\"(?P<src>[^\"]+)\"[^>]*>\s*</p>", re.DOTALL)
BODY = re.compile(r"<body(?P<attrs>[^>]*)>")
HEAD_END = "</head>"
SHEET = "/banners.css"
LINK = f'<link rel="stylesheet" href="{SHEET}">'


def banner_key(src: str) -> str:
    """A short, stable name for one banner URL."""
    return hashlib.sha256(src.encode("utf-8")).hexdigest()[:10]


def promote(path: pathlib.Path, banners: dict[str, str]) -> bool:
    text = path.read_text(encoding="utf-8")
    match = IMG_P.search(text)
    if not match:
        return False
    src = html.unescape(match.group("src"))
    if '"' in src or ")" in src:  # refuse to build a broken url()
        return False

    text = text[: match.start()] + text[match.end() :]

    body = BODY.search(text)
    if not body or HEAD_END not in text:
        return False
    key = banner_key(src)
    banners[key] = src
    attrs = body.group("attrs")
    text = (
        text[: body.start()] + f'<body{attrs} data-banner="{key}">' + text[body.end() :]
    )
    text = text.replace(HEAD_END, LINK + HEAD_END, 1)

    path.write_text(text, encoding="utf-8")
    return True


def write_sheet(root: pathlib.Path, banners: dict[str, str]) -> None:
    rules = [
        f'body[data-banner="{key}"]::before{{background-image:url("{src}")}}'
        for key, src in sorted(banners.items())
    ]
    (root / SHEET.lstrip("/")).write_text("\n".join(rules) + "\n", encoding="utf-8")


def main() -> int:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    banners: dict[str, str] = {}
    promoted = sum(promote(p, banners) for p in root.rglob("*.html"))
    write_sheet(root, banners)
    print(
        f"banner promoted to full-screen background on {promoted} page(s), "
        f"{len(banners)} banner(s) in {SHEET}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
