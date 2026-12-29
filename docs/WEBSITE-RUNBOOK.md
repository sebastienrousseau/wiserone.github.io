# The Wiser One Website Runbook

Domain: wiserone.com · Repository: sebastienrousseau/wiserone.github.io · Worker: wiserone
Last verified: 2026-12-08

## 1. Hosting and deploy
- [x] Workers named by product and type
  (2026-12-29: `wiserone` is now `wiserone-site` and `wiserone-preview` is now
  `wiserone-site-preview`; earlier entries use the old names.)
- [x] wrangler config: preview and env.production, route wiserone.com/*
  (`wrangler.jsonc`; `wrangler@4.168.0 deploy --dry-run` passes for both
  environments, 2026-12-08)
- [x] not_found_handling 404-page; html_handling auto-trailing-slash
  (preview 2026-12-08: `/no-such-page` 404, `/404` 404, `/404/` 404)
- [x] Deploy workflow: preview on pull requests, production from main
  (`deploy-cloudflare.yml`: dry run on pull requests, `wiserone-preview`
  from `feat/**` pushes, `wiserone` from `main` and daily at 00:00 UTC;
  preview runs 1 to 3 on `feat/v0.0.4` succeeded, 2026-12-08)
- [x] Deploy token created by the owner and stored as a secret
  (the preview deploy with `CLOUDFLARE_API_TOKEN` and
  `CLOUDFLARE_ACCOUNT_ID` succeeded, 2026-12-08)
- [ ] GitHub Pages kept as fallback until one release has shipped.
  Pending: the owner's finish script deletes the Pages site once
  wiserone.com is verified on the Worker; the www redirect rule must be
  live first, because GitHub Pages answers www today.

## 2. Cloudflare zone
- [ ] DNSSEC on, DS at registrar, AD returned. Pending: owner zone script
  (`dig +dnssec wiserone.com @1.1.1.1`: no `ad` flag, 2026-12-08).
- [ ] Apex and www proxied; verification records DNS-only. Pending: owner
  zone script (apex and www resolve to Cloudflare, 2026-12-08; record
  types and the verification records not read without a token).
- [x] SPF -all, DMARC reject, null MX, empty DKIM (2026-12-08: TXT
  `v=spf1 -all`; `_dmarc` `p=reject; sp=reject`; MX `0 .`;
  `*._domainkey` `v=DKIM1; p=`)
- [x] CAA (2026-12-08: issue and issuewild for comodoca.com, digicert.com,
  letsencrypt.org, pki.goog, ssl.com)
- [ ] Full (strict), TLS >= 1.2, TLS 1.3, Always HTTPS, HTTPS rewrites.
  Pending: owner zone script (`http://wiserone.com/` answers 301 to
  https; settings not read without a token).
- [ ] HSTS 12 months, includeSubDomains, preload; preload list submitted.
  Pending: owner zone script (HSTS `max-age=31536000; includeSubDomains;
  preload` seen on docs.wiserone.com, 2026-12-08).
- [x] Redirect 1: retired paths. Not applicable as a zone rule: the 1,033
  legacy `/YYYY_MM_DD.html` URLs answer 301 from the Worker's
  `_redirects` (preview: `/2024_01_01.html` 301 to its quote page), and
  the 9 retired quote slugs keep meta-refresh pages.
- [ ] Redirect 2: www to apex, one hop, both schemes. Pending: owner zone
  script (today `http://www.wiserone.com/about/?q=1` takes two hops,
  through GitHub Pages).
- [ ] Redirect 3: /index.html to directory. Pending: owner zone script
  (`/about/index.html` answers 200 today).
- [ ] Redirect 4: trailing slash. Pending: owner zone script; the rule
  leaves out paths with `_` so the legacy `/YYYY_MM_DD` form cannot loop
  with the Worker's 307.
- [ ] Security headers rule, CSP covering every third-party host. Pending:
  owner zone script. Every page carries a CSP meta (own origin, images
  from cloudcdn.pro); `ssg audit` csp_sri gate passes.
- [ ] Cache rule for fingerprinted assets. Pending: owner zone script.
- [ ] WAF managed rules and the scanner/method block rule. Pending: owner
  zone script.
- [ ] Rate limit, log read after one week. Pending: owner zone script.
- [ ] Bot Fight Mode off, no AI-crawler block, Email Obfuscation off.
  Pending: owner zone script.
- [ ] security.txt: Contact
  https://github.com/sebastienrousseau/wiserone.github.io/security/advisories/new,
  Policy https://github.com/sebastienrousseau/wiserone.github.io/security/policy,
  Expires 2027-12-01. Pending: owner zone script; Cloudflare's managed
  security.txt (mailto contact) answers `/.well-known/security.txt` on
  wiserone.com today and shadows the site's file, which the preview
  serves at both paths.

## 3. Build
- [x] ssg at the latest release, pinned in mise (`mise.toml`
  `"cargo:ssg" = "0.0.77"`; CI installs the v0.0.77 musl archive and
  checks SHA-256 4e2633b0...5452, matching the release asset, 2026-12-08)
- [x] Post-build script idempotent; drops unpublished outputs
  (`tools/prune_output.py` second run: "removed 0 nested copies and 0
  root extras"; preview: `/CNAME`, `/news-sitemap.xml` 404, 2026-12-08)
- [x] No development host in the output (`tools/check_seo.py`: 0
  problems; no `127.0.0.1` or `localhost` in the preview front page)

## 4. Pages and SEO
- [x] Canonical, og:url, hreflang, sitemap and links use /x/
  (`tools/check_seo.py public`: 0 problems, 2026-12-08)
- [ ] Titles <= 60, descriptions 110 to 160, unique. Titles: longest 59,
  none duplicated. Descriptions: 217 of 231 sitemap pages are outside
  110 to 160 (the description is the quote, 47 to 139 characters); one
  duplicate. Needs the owner's wording for a longer description.
- [x] One h1 per page (all 231 sitemap pages, 2026-12-08)
- [x] noindex on 404, thank-you and retired pages; not in the sitemap
  (`tools/check_indexing.py` passes; redirect pages carry noindex)
- [x] JSON-LD valid (`ssg audit` jsonld gate OK)
- [x] llms.txt (published by ssg at `/llms.txt`)
- [ ] Every external link 200; forms post to real endpoints. Not checked:
  `ssg audit` ran with `--skip-network`. The site has no forms.
- [ ] Image alt, width and height; social cards. Every image is on
  cloudcdn.pro (`tools/verify_output.py`); the banner is a CSS
  background, so it carries no alt; the social card is the banner
  photograph on every page.

## 5. Search consoles
- [ ] Google Search Console verified; sitemap submitted; old ones removed.
  Pending: owner (two `google-site-verification` TXT records exist).
- [ ] Bing Webmaster Tools verified; sitemap submitted. Pending: owner.
- [ ] Ahrefs Webmaster Tools verified; site audit run. Pending: owner
  (an `ahrefs-site-verification` TXT record exists).
- [ ] Fixed issues sent for validation after the release. Pending: owner.

## 6. Release
- [ ] feat/v<next> pull request, preview checked, merged by the owner.
  Pending: `feat/v0.0.4` pushed and its preview checked (2026-12-08); the
  pull request is opened and merged by `/tmp/wiserone.github.io/finish-release.sh`.

## 7. Verification (live domain, after deploy)
- [ ] Every check in WEBSITE-STANDARD.md section 7 passes. Pending: the
  production deploy.

## Log
- 2026-12-08: wiserone.com moved from GitHub Pages to Workers static
  assets on `feat/v0.0.4`. Preview `wiserone-preview` checked: `/` 200
  and dated 8 December 2026, `/no-such-page` 404, `/404` 404, every
  sitemap URL 200, legacy `/2024_01_01.html` 301 to its quote page,
  `security.txt` at both paths. docs.wiserone.com is the rustdoc of the
  `wiserone` crate, served by GitHub Pages of sebastienrousseau/wiserone
  behind Cloudflare; doc.wiserone.com 301s to its root and drops the
  path (zone script fixes it).
