#!/usr/bin/env python3
"""Check the palette in _layouts/styles.css against WCAG AAA.

Reads the declared custom properties rather than a copy of them: a
checker that asserts hardcoded literals passes happily while the
stylesheet drifts underneath it.

The layouts come from the Almanac theme, which uses the ssg-themes
gallery token vocabulary (--bg, --surface, --ink, --accent, --line...).
Every pair the gallery's own contrast gate checks is checked here, in
every block that declares --bg: light, the dark operating-system block
and the explicit dark choice. Text must reach 7:1 (AAA); borders and
focus rings 3:1 (WCAG 1.4.11).

No text sits on the full-screen photograph: the header, the quote's
card and the footer are opaque, so the flat grounds below are the only
grounds text is drawn on.
"""

from __future__ import annotations

import pathlib
import re

CSS = pathlib.Path(__file__).resolve().parent.parent / "_layouts" / "styles.css"
AAA = 7.0
NONTEXT = 3.0

# (foreground, background, target)
PAIRS = (
    ("--ink", "--bg", AAA),
    ("--ink", "--surface", AAA),
    ("--ink-soft", "--bg", AAA),
    ("--ink-soft", "--surface", AAA),
    ("--ink-muted", "--bg", AAA),
    ("--ink-muted", "--surface", AAA),
    ("--ink-muted", "--surface-soft", AAA),
    ("--accent", "--bg", AAA),
    ("--accent", "--surface", AAA),
    ("--accent", "--surface-soft", AAA),
    ("--accent-ink", "--accent", AAA),
    ("--accent-hover", "--surface", AAA),
    ("--on-accent-soft", "--accent-soft", AAA),
    ("--focus", "--bg", NONTEXT),
    ("--focus", "--surface", NONTEXT),
    ("--line", "--surface", NONTEXT),
    ("--line", "--bg", NONTEXT),
)


def srgb(c: float) -> float:
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * srgb(r) + 0.7152 * srgb(g) + 0.0722 * srgb(b)


def ratio(fg: str, bg: str) -> float:
    a, b = lum(fg), lum(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def blocks(css: str) -> dict[str, dict[str, str]]:
    """Custom properties per selector block that defines --bg."""
    out: dict[str, dict[str, str]] = {}
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel, body = m.group(1).strip(), m.group(2)
        props = dict(re.findall(r"(--[\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8})", body))
        if "--bg" in props:
            label = " ".join(sel.split())[-60:]
            out[label] = props
    return out


def check_block(label: str, props: dict[str, str]) -> int:
    """Print and count the failing pairs of one palette block."""
    failures = 0
    print(f"  {label}")
    for fg, bg, target in PAIRS:
        if fg not in props or bg not in props:
            print(f"    {fg} on {bg}: token not declared  FAIL")
            failures += 1
            continue
        r = ratio(props[fg], props[bg])
        verdict = "ok" if r >= target else "FAIL"
        failures += r < target
        print(f"    {fg:<16} on {bg:<14} {r:5.2f}:1 (need {target})  {verdict}")
    return failures


def main() -> int:
    schemes = blocks(CSS.read_text())
    if len(schemes) < 3:
        print("ERROR: expected light, dark and explicit-dark palette blocks")
        return 1
    failures = sum(check_block(label, props) for label, props in schemes.items())
    if failures:
        print(f"\nERROR: {failures} colour pair(s) below target")
        return 1
    print("\n  every text colour meets WCAG AAA (7:1) and every UI colour 3:1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
