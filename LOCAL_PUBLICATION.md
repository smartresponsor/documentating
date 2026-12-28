# Local Antora build and publication

Use a clean standalone checkout at the reviewed source commit, not a developer's working tree. Use Node 22 with npm 10 or newer, Python 3 with PyYAML, Pandoc, Bash, curl and sha256sum. Run:

```sh
git rev-parse HEAD
npm ci
bash tools/fetch_pinned_antora_ui.sh
npm run build
```

GitHub Actions does not compile or publish this site. Source checks in Actions are read-only; the manual gh-pages workflow checks the static artifact already on that branch. The local build runs content generation, contract and regression tests, Antora, then public-output verification.

A nonzero build is not publishable even if `.site_build` contains HTML. The local runner checks the UI SHA-256 before Antora opens it. The pinned GitLab job URL and checksum must be changed together in a reviewed source commit. If the job artifact is unavailable, use an existing copy of the same verified bytes; do not silently substitute a newer UI. Keep that local archive out of Git. Local sitemap timestamps come from the exact source Git commit, and the search catalog is sorted by output path and source identity before indexing. The reproducibility check was exercised with Node 24.24.0, npm 11.21.3, Antora 3.1.12 and Lunr extension 1.0.0-alpha.13; these are tested versions, not new toolchain requirements.

Before promotion, stage a copy of `.site_build` outside both source and publish checkouts. Stage the public extras required by GitHub Pages: copy `docs/CNAME` to the output root, copy the public `assets/`, `docs/quality-atlas/`, and `docs/qa-rc/` to their corresponding output directories when present, and create an empty `.nojekyll` in the output root. Inspect the staged file list and reject unpublished material, credentials and unexpected removals. Verify the expected CNAME, homepage, navigation, internal links and assets. Record the exact source commit and a sorted SHA-256 file manifest in the publication commit message or its reviewed evidence. Generate it with `python3 tools/site_manifest.py /path/to/staged-site > /path/outside-staged-site/site.sha256`, then check from inside the staged site with `sha256sum -c /path/outside-staged-site/site.sha256`. Write and keep the manifest outside the site; it is publication evidence, not a public asset.

Fetch `origin/gh-pages` and use a separate clean checkout at its current tip. Copy only the reviewed static artifact, inspect `git diff --stat` and the staged paths (including deletions), then create a normal commit. Recheck the remote tip and push without force only during an approved publication. If Pages reports that it did not promote the branch, stop and inspect its deployment configuration and status; a successful Git push is not proof of deployment. Confirm the public version by comparing the live homepage and at least one changed page or asset to the staged checksums. This process does not change DNS, billing or Pages configuration.

### Ubuntu Gold publication profile

For byte-for-byte comparisons on Ubuntu Gold, use Node **22.23.5**, npm
**10.9.9**, Python **3.12.3**, and PyYAML **6.0.1**, with the Antora **3.1.12**
and Lunr **1.0.0-alpha.13** versions from `npm ci`. This is the verified
publication profile, not a new developer-wide requirement. Record whether
Pandoc is installed: the Gold comparison used the existing fallback without
Pandoc; do not compare a Pandoc build with a fallback build as if their inputs
were identical.

Stage file contents rather than copying ownership or directory modes. From
the checkout after a successful build, use a fresh directory outside both
checkouts:

```sh
stage=$(mktemp -d)
python3 - "$stage" <<'PY'
from pathlib import Path
from shutil import copyfile
import sys

stage = Path(sys.argv[1])

def overlay(source, target):
    for path in sorted(source.rglob('*')):
        destination = target / path.relative_to(source)
        if path.is_symlink():
            raise SystemExit(f'Unexpected symlink in site input: {path}')
        if path.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
        elif path.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            copyfile(path, destination)
        else:
            raise SystemExit(f'Unsupported site input: {path}')

overlay(Path('.site_build'), stage)
for source in map(Path, ('assets', 'docs/quality-atlas', 'docs/qa-rc')):
    if source.is_dir():
        overlay(source, stage / source.name)
copyfile('docs/CNAME', stage / 'CNAME')
(stage / '.nojekyll').write_bytes(b'')
PY
manifest="$stage.sha256"
python3 tools/site_manifest.py "$stage" > "$manifest"
(cd "$stage" && sha256sum -c "$manifest")
```

This prepares and validates files only; it does not publish them. An
isolated pair of builds at `5f6c7b608acff231eb60ba879c4cd8d94afb047b`
matched all 251 staged files on this profile.
