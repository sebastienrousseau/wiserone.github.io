# wiserone.com

The public site for **The Wiser One** — a daily quote, published as a
static site and served from Cloudflare Workers static assets at
[wiserone.com](https://wiserone.com).

Built with [SSG](https://github.com/sebastienrousseau/static-site-generator).

## Layout

```
_data/site.json       site metadata (title, description, url, …)
_data/quotes/*.json   the quotes — the source of truth for all content
_layouts/             page templates, CSS and JS
_posts/               generated markdown — do not edit by hand
tools/build_posts.py  regenerates _posts/ from _data/quotes/
tools/unescape_content.py  post-build fixup, see below
build.sh              the content build (corpus gates, ssg, post-processing)
Makefile              make build / make lint / make theme-sync
wrangler.jsonc        the Workers that serve public/
public/               build output, gitignored
```

`_posts/` is derived. To change content, edit `_data/quotes/*.json` and
rebuild; anything written directly into `_posts/` is deleted on the next
build.

## Building

```sh
mise install   # ssg 0.0.77 and ruff, pinned in mise.toml
make build     # build.sh, prune, ssg audit, output checks
make lint      # ruff check and format, complexity baseline
```

Output lands in `public/`. `make serve` serves it on
http://127.0.0.1:8000.

The layouts in `_layouts/` come from the `wiserone` theme in
[ssg-themes](https://github.com/sebastienrousseau/ssg-themes.github.io);
CI fails when they differ from the theme at its pinned commit
(`THEME_SHA` in `.github/workflows/quality-gate.yml`). Change the
theme first, then `make theme-sync THEME_DIR=<checkout>/themes/wiserone`.

## The daily quote

`index.html` is the quote for the current day, chosen as
`day-of-year % number-of-quotes`. That is deterministic for a given day,
so a rebuild produces the same page, and it advances on its own without
anyone editing content. The workflow therefore runs on a daily schedule
as well as on push — without that, the front page would freeze on
whatever day the last push happened.

## Why there is a post-build fixup

`tools/unescape_content.py` exists because ssg renders markdown to HTML
correctly and then escapes the result when it substitutes `{{content}}`,
so a page would show literal `&lt;blockquote&gt;` text.

It only rewrites the block inside `<main>`. The same content is also
interpolated into `meta[name=twitter:description]` and the JSON-LD
block, where it is correctly escaped and must stay that way: unescaping
it there yields a `content="<div lang="en">…"` attribute that ends at
the first inner quote, and JSON-LD that no longer parses.

## Deployment

`.github/workflows/deploy-cloudflare.yml` runs `make build` and deploys
`public/` with Wrangler: a dry run on pull requests, the
`wiserone-preview` Worker on workers.dev for `feat/**` pushes, and the
`wiserone` Worker on the `wiserone.com/*` route from `main` and every
day at 00:00 UTC. The build refuses to deploy a tree whose front page
is not dated today, that has fewer than 60 pages, an empty sitemap or
search index, or an image loaded from outside cloudcdn.pro
(`tools/verify_output.py`). A missing page answers 404 with the site's
own page; `worker/notFound.js` makes `/404` answer 404 too.

`docs/WEBSITE-RUNBOOK.md` records the hosting, zone and SEO checks.
