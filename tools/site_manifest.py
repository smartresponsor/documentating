"""Emit a sorted sha256sum manifest for a reviewed static site."""
import argparse
import hashlib
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('site', type=Path)
site = parser.parse_args().site
if site.is_symlink() or not (site / 'index.html').is_file():
    parser.error('expected a site directory with index.html')

paths = sorted(site.rglob('*'), key=lambda path: path.relative_to(site).as_posix())
rows = []
for path in paths:
    relative = path.relative_to(site).as_posix()
    if path.is_symlink() or any(ch in relative for ch in '\\\r\n'):
        parser.error(f'unsupported site path: {relative!r}')
    if path.is_dir():
        continue
    if not path.is_file():
        parser.error(f'expected a regular file: {relative!r}')
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    rows.append((digest.hexdigest(), relative))
for checksum, relative in rows:
    print(f'{checksum}  {relative}')
