#!/usr/bin/env python3
"""Negative regression for ROOT nav xref resolution."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from verify_documentating_contract import missing_nav_targets  # noqa: E402


def main() -> None:
    nav_path = ROOT / '.antora-src/modules/ROOT/nav.adoc'
    pages_dir = ROOT / '.antora-src/modules/ROOT/pages'
    real_missing = missing_nav_targets(nav_path.read_text(encoding='utf-8'), pages_dir)
    if real_missing:
        raise SystemExit('[nav-xref-guard] real nav is missing pages: ' + ', '.join(real_missing))

    with tempfile.TemporaryDirectory() as temporary:
        fixture_pages = Path(temporary)
        (fixture_pages / 'index.adoc').write_text('= Home\n', encoding='utf-8')
        synthetic = '\n'.join([
            '* xref:index.adoc[Home]',
            '* xref:index.adoc#start[Home]',
            '* xref:missing-page.adoc[No]',
            '* xref:ROOT:other.adoc[Qualified]',
        ])
        missing = missing_nav_targets(synthetic, fixture_pages)
        if missing != ['missing-page.adoc']:
            raise SystemExit(f'[nav-xref-guard] expected missing-page.adoc, got {missing}')

    print('[nav-xref-guard] OK')


if __name__ == '__main__':
    main()
