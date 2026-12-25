#!/usr/bin/env python3
"""Negative regression for unresolved local Antora image assets."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from verify_documentating_contract import LOCAL_IMAGE_DIR, missing_local_images  # noqa: E402


def main() -> None:
    real_missing = missing_local_images(ROOT / '.antora-src', ROOT / LOCAL_IMAGE_DIR)
    if real_missing:
        raise SystemExit('[local-asset-guard] real images are missing: ' + ', '.join(real_missing))

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        source = root / 'pages'
        source.mkdir()
        images = root / 'images'
        images.mkdir()
        (images / 'present.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding='utf-8')
        (source / 'article.adoc').write_text(
            '\n'.join([
                'image::present.svg[Present]',
                'image::missing-chart.svg[Missing]',
                'image::https://example.invalid/remote.svg[Remote]',
                'image:{unresolved}.svg[Attribute]',
            ]) + '\n',
            encoding='utf-8',
        )
        missing = missing_local_images(source, images)
        if missing != ['missing-chart.svg']:
            raise SystemExit(f'[local-asset-guard] expected missing-chart.svg, got {missing}')

    print('[local-asset-guard] OK')


if __name__ == '__main__':
    main()
