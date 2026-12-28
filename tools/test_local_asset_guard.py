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
        nested = images / 'nested'
        nested.mkdir()
        (nested / 'ok.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding='utf-8')
        outside = root / 'outside.svg'
        outside.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding='utf-8')
        absolute = root / 'absolute.svg'
        absolute.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding='utf-8')
        try:
            (images / 'escape.svg').symlink_to(outside)
        except (OSError, NotImplementedError):
            if sys.platform != 'win32':
                raise
            pass  # Windows without Developer Mode may prohibit symlink creation.
        absolute_target = absolute.resolve().as_posix()
        (source / 'article.adoc').write_text(
            '\n'.join([
                'image::present.svg[Present]',
                'image:nested/ok.svg[Nested]',
                'image::nested/../present.svg[Normalized]',
                'image::missing-chart.svg[Missing]',
                'image::https://example.invalid/remote.svg[Remote]',
                'image:{unresolved}.svg[Attribute]',
                'image:example-not-a-macro',
                'image::../outside.svg[Outside]',
                f'image::{absolute_target}[Absolute]',
                'image::escape.svg[Symlink]',
            ]) + '\n',
            encoding='utf-8',
        )
        missing = missing_local_images(source, images)
        expected = ['missing-chart.svg', '../outside.svg', absolute_target]
        expected.append('escape.svg')  # Reject a missing target or a symlink escape.
        if missing != expected:
            raise SystemExit(f'[local-asset-guard] expected {expected}, got {missing}')

    print('[local-asset-guard] OK')


if __name__ == '__main__':
    main()
