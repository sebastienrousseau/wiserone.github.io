"""The redirect page shared by legacy_redirects.py and retire_redirects.py.

A zero-delay meta refresh (the closest a static file gets to a 301), a
rel=canonical at the destination, a visible link, and noindex so the
page itself is never listed. Its style lives in /moved.css: the pages'
Content-Security-Policy, the same as the layouts', allows stylesheets
from the site's own origin only.
"""

from __future__ import annotations

import html
import pathlib

# Byte-identical to the policy in _layouts/partials/csp.html (with the
# site's img_origin), so the audit sees one policy across the site.
CSP = (
    "default-src 'self'; base-uri 'self'; object-src 'none'; "
    "script-src 'self'; style-src 'self'; "
    "img-src 'self' https://cloudcdn.pro data:; font-src 'self'; "
    "connect-src 'self'; manifest-src 'self'; form-action 'self'"
)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<title>Moved: {title}</title>
<meta name="description" content="{description}">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="noindex, follow">
<link rel="stylesheet" href="/moved.css">
</head>
<body>
<h1>{heading}</h1>
<p>{lead} <a href="{target}">{label}</a>.</p>
</body>
</html>
"""

CSS = """:root { color-scheme: light dark; }
body { font: 1rem/1.6 system-ui, sans-serif; margin: 0; padding: 3rem 1.5rem;
       max-width: 34rem; background: #111; color: #f2f2f2; }
a { color: #9cc3ff; }
"""


def render(
    *, title: str, heading: str, lead: str, target: str, label: str, canonical: str = ""
) -> str:
    """One redirect page; `canonical` defaults to `target`."""
    return PAGE.format(
        csp=CSP,
        title=html.escape(title),
        description=html.escape(f"{heading}. {lead} {label}."),
        target=target,
        canonical=canonical or target,
        heading=html.escape(heading),
        lead=html.escape(lead),
        label=html.escape(label),
    )


def write_css(out: pathlib.Path) -> None:
    (out / "moved.css").write_text(CSS, encoding="utf-8")
