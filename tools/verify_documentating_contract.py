#!/usr/bin/env python3
from __future__ import annotations

"""Verify the release-critical Documentating repository contract."""

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    'README.md',
    'package.json',
    'package-lock.json',
    'requirements.txt',
    'antora-playbook.yml',
    'tools/build_antora_site.py',
    'tools/run_antora.mjs',
    'tools/run_python.mjs',
    '.github/workflows/gh-pages.yml',
    '.sync/manifest/component-list.yml',
    'docs/component/documentating/index.md',
    'supplemental-ui/img/marketing-america-corp-mark.svg',
)
FORBIDDEN_COMPONENT_MARKERS = ('TODO', 'FIXME', 'PLACEHOLDER', '**stub**')
FORBIDDEN_RUNTIME_PATHS = ('src/Controller', 'config/routes.yaml', 'config/routes')
NAV_PATH = Path('.antora-src/modules/ROOT/nav.adoc')
PAGES_DIR = Path('.antora-src/modules/ROOT/pages')
NAV_XREF = re.compile(r'xref:([^\[\s]+)')
ANTORA_SOURCE = Path('.antora-src')
LOCAL_IMAGE_DIR = Path('.antora-src/modules/ROOT/assets/images')
IMAGE_MACRO = re.compile(r'(?:image::|image:)([^\s\[]+)\[')


def fail(message: str) -> None:
    print(f'[documentating-contract] ERROR: {message}', file=sys.stderr)
    raise SystemExit(1)


def missing_nav_targets(nav_text: str, pages_dir: Path) -> list[str]:
    """Return relative ROOT nav xrefs whose page file is absent.

    Component-qualified targets (those containing ':') stay outside this check.
    """
    missing: list[str] = []
    seen: set[str] = set()
    for match in NAV_XREF.finditer(nav_text):
        target = match.group(1).split('#', 1)[0]
        if not target or ':' in target or target in seen:
            continue
        seen.add(target)
        if not (pages_dir / target).is_file():
            missing.append(target)
    return missing


def image_stays_inside(image_dir: Path, target: str) -> bool:
    """True only when a relative target resolves to a file inside image_dir."""
    raw = Path(target)
    if raw.is_absolute():
        return False
    root = image_dir.resolve()
    try:
        resolved = (image_dir / target).resolve()
        resolved.relative_to(root)
    except (OSError, RuntimeError, ValueError):
        return False
    return resolved.is_file()


def missing_local_images(source_root: Path, image_dir: Path) -> list[str]:
    """Return bracketed local image macros that are absent or outside image_dir.

    Remote targets and unresolved attributes stay outside this check.
    Plain image: text without macro brackets is not a target.
    Navigation xrefs are not inspected here.
    """
    missing: list[str] = []
    seen: set[str] = set()
    if not source_root.is_dir():
        return missing
    for adoc in sorted(source_root.rglob('*.adoc')):
        text = adoc.read_text(encoding='utf-8')
        for match in IMAGE_MACRO.finditer(text):
            target = match.group(1).split('#', 1)[0].strip()
            if not target or '://' in target or target.startswith('{') or target in seen:
                continue
            seen.add(target)
            if not image_stays_inside(image_dir, target):
                missing.append(target)
    return missing


def main() -> None:
    missing = [path for path in REQUIRED_FILES if not (ROOT / path).is_file()]
    if missing:
        fail(f"missing required files: {', '.join(missing)}")

    package = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
    scripts = package.get('scripts') or {}
    for script in ('verify:content', 'test', 'build:content', 'build'):
        if not scripts.get(script):
            fail(f'missing npm script: {script}')

    requirements = (ROOT / 'requirements.txt').read_text(encoding='utf-8').splitlines()
    if 'PyYAML==6.0.2' not in requirements:
        fail('requirements.txt must pin PyYAML==6.0.2')

    playbook = (ROOT / 'antora-playbook.yml').read_text(encoding='utf-8')
    if 'start_page: ROOT::index.adoc' not in playbook:
        fail('Antora start_page must remain ROOT::index.adoc')
    if 'dir: .site_build' not in playbook:
        fail('Antora output directory must remain .site_build')

    manifest = (ROOT / '.sync/manifest/component-list.yml').read_text(encoding='utf-8')
    if not any(line.strip() == '- Documentating' for line in manifest.splitlines()):
        fail('component registry does not contain Documentating')

    header = (ROOT / 'supplemental-ui/partials/header-content.hbs').read_text(encoding='utf-8')
    footer = (ROOT / 'supplemental-ui/partials/footer.hbs').read_text(encoding='utf-8')
    for required_brand_token in (
        'marketing-america-corp-mark.svg',
        'Marketing America Corp',
        'High Hopes',
    ):
        if required_brand_token not in header and required_brand_token not in footer:
            fail(f'missing required branding token: {required_brand_token}')

    component_page = (ROOT / 'docs/component/documentating/index.md').read_text(encoding='utf-8')
    for marker in FORBIDDEN_COMPONENT_MARKERS:
        if marker.lower() in component_page.lower():
            fail(f'Documentating component page contains forbidden marker: {marker}')

    for relative_path in FORBIDDEN_RUNTIME_PATHS:
        if (ROOT / relative_path).exists():
            fail(f'foreign runtime ownership detected: {relative_path}')

    nav_file = ROOT / NAV_PATH
    if not nav_file.is_file():
        fail(f'missing navigation file: {NAV_PATH.as_posix()}')
    missing_nav = missing_nav_targets(nav_file.read_text(encoding='utf-8'), ROOT / PAGES_DIR)
    if missing_nav:
        fail('navigation xref targets missing pages: ' + ', '.join(missing_nav))

    missing_images = missing_local_images(ROOT / ANTORA_SOURCE, ROOT / LOCAL_IMAGE_DIR)
    if missing_images:
        fail('local image targets missing files: ' + ', '.join(missing_images))

    print('[documentating-contract] OK')


if __name__ == '__main__':
    main()
