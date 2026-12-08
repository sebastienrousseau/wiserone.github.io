.PHONY: all build lint serve theme-sync clean help

all: build

help:
	@echo "make build  - build the site into public/ and run every check"
	@echo "make lint   - ruff check and format, complexity against its baseline"
	@echo "make serve  - build, then serve public/ on http://127.0.0.1:8000"
	@echo "make theme-sync THEME_DIR=<ssg-themes>/themes/wiserone - copy _layouts/ from the theme"
	@echo "make clean  - remove build output"

# build.sh runs the corpus gates, ssg, the post-processing tools and the
# link and SEO checks; prune_output.py drops what must not be served;
# `ssg audit` then checks the final files (WCAG, JSON-LD, CSP/SRI,
# links, metadata, feeds...); verify_output.py refuses an empty, stale
# or half-built tree.
build:
	rm -rf public
	bash build.sh
	python3 tools/prune_output.py public
	ssg audit -o public -f config.toml --skip-network
	python3 tools/verify_output.py public

lint:
	ruff check tools
	ruff format --check tools
	python3 tools/check_complexity.py

serve: build
	python3 -m http.server 8000 --bind 127.0.0.1 --directory public

# The layouts come from the wiserone theme in ssg-themes.github.io; CI
# fails when _layouts/ differs from the theme at its pinned commit.
theme-sync:
	@test -d "$(THEME_DIR)/_layouts" || { echo "theme not found at $(THEME_DIR) (set THEME_DIR)"; exit 1; }
	rm -rf _layouts
	cp -R "$(THEME_DIR)/_layouts" _layouts
	@git --no-pager diff --stat -- _layouts

clean:
	rm -rf public .wrangler
