# Building the site

## Canonical build sequence

Do not run raw `npx antora antora-playbook.yml --fetch` against a stale `.antora-src/` tree.

This repository generates parts of `.antora-src/` first, including the Quality Atlas pages, and only then runs Antora.

Use one of the canonical entry points instead:

### NPM

```bash
npm run build
```

### Bash

```bash
tools/build_site.sh
```

### PowerShell

```powershell
tools/build_site.ps1
```

Equivalent manual sequence:

```bash
npm run build:content
npm test
node tools/run_antora.mjs
node tools/run_python.mjs tools/verify_public_site_outputs.py
```

## Why this matters

`tools/generate_quality_baseline_section.py` builds the Quality Atlas index and inserts references to `summary.adoc` and `explorer.adoc`.

`tools/generate_pre_rc_quality_atlas.py` then generates those pages into `.antora-src/`.

If you run Antora directly without rebuilding `.antora-src/` first, the site can fail with missing include or xref errors.

## CI

Build and validate locally from a clean checkout. Run `npm ci` and `bash tools/fetch_pinned_antora_ui.sh` before the canonical build. GitHub Actions checks committed source without compiling Antora; the manual Pages workflow only inspects the already published static artifact. Follow [LOCAL_PUBLICATION.md](LOCAL_PUBLICATION.md) to publish the reviewed artifact with a non-force push to `gh-pages`. Retired remote preview workflows remain available in Git history.
