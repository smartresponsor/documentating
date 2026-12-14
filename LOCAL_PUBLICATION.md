# Local Antora build and publication

Use a clean standalone checkout at the reviewed source commit, not a developer's working tree. Use Node 22 with npm 10 or newer, Python 3 with PyYAML, Pandoc, Bash, curl and sha256sum. Run:

```sh
git rev-parse HEAD
npm ci
bash tools/fetch_pinned_antora_ui.sh
npm run build
```

A nonzero build is not publishable even if `.site_build` contains HTML. The local runner checks the UI SHA-256 before Antora opens it. The pinned GitLab job URL and checksum must be changed together in a reviewed source commit. If the job artifact is unavailable, use an existing copy of the same verified bytes; do not silently substitute a newer UI. Keep that local archive out of Git. Local sitemap timestamps come from the exact source Git commit, and the search catalog is sorted by output path and source identity before indexing. The reproducibility check was exercised with Node 24.24.0, npm 11.21.3, Antora 3.1.12 and Lunr extension 1.0.0-alpha.13; these are tested versions, not new toolchain requirements.

Before promotion, stage a copy of `.site_build` outside both source and publish checkouts. Mirror the public extras of the existing Pages workflow: copy `docs/CNAME` to the output root, copy the public `assets/`, `docs/quality-atlas/`, and `docs/qa-rc/` to their corresponding output directories when present, and create an empty `.nojekyll` in the output root. Inspect the staged file list and reject unpublished material, credentials and unexpected removals. Verify the expected CNAME, homepage, navigation, internal links and assets. Record the exact source commit and a sorted SHA-256 file manifest in the publication commit message or its reviewed evidence. Generate it with `python3 tools/site_manifest.py /path/to/staged-site > /path/outside-staged-site/site.sha256`, then check from inside the staged site with `sha256sum -c /path/outside-staged-site/site.sha256`. Write and keep the manifest outside the site; it is publication evidence, not a public asset.

Fetch `origin/gh-pages` and use a separate clean checkout at its current tip. Copy only the reviewed static artifact, inspect `git diff --stat` and the staged paths (including deletions), then create a normal commit. Recheck the remote tip and push without force only during an approved publication. If Pages reports that it did not promote the branch, stop and inspect its deployment configuration and status; a successful Git push is not proof of deployment. Confirm the public version by comparing the live homepage and at least one changed page or asset to the staged checksums. This process does not change DNS, billing or Pages configuration.
