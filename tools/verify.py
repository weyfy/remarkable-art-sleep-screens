#!/usr/bin/env python3
"""Read-only acceptance gate: python3 -I tools/verify.py .rmart [--orient landscape] [--min 100]

Exit 0 only for at least --min complete RGB PNGs of the orientation's size
(portrait 1620x2160 upright, landscape 2160x1620) and a one-to-one catalogue. Also checks sRGB, safe filenames, source dimensions,
crop bounds, required provenance, 96 px caption strip and --budget-gb (default 30).
--compact also accepts opaque mode P PNGs, checking the strip in RGB.
This script never edits the catalogue or images and makes no network requests.
"""
import argparse
import csv
import io
import json
import math
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageCms

FIELDS = 'file artist title year museum source source_id source_url image_url licence src_width src_height crop_window notes'.split()
LICENCES = {'CC0', 'Public domain', 'PD-Art', 'PD-US', 'PD-old'}
STRIP = 96
# Same table as fetch.py (kept separate so this gate has no local imports).
ORIENTS = {'portrait': dict(size=(1620, 2160), ratio=(0.0, 1.45)),
           'landscape': dict(size=(2160, 1620), ratio=(1.0, 2.6))}
GREY = (237, 237, 237)


def verify(root, orient='portrait', minimum=100, compact=False, budget_gb=30):
    width, height = ORIENTS[orient]['size']
    low, high = ORIENTS[orient]['ratio']
    picture = height - STRIP
    errors = []
    sized = root / 'sized'
    if not sized.is_dir() or sized.is_symlink():
        return ['missing or symlinked sized directory'], 0
    paths = list(sized.iterdir())
    pngs = {p.name: p for p in paths if p.suffix.lower() == '.png'}
    for p in paths:
        if p.name not in pngs or not p.is_file() or p.is_symlink():
            errors.append(f'unexpected file/directory in sized/: {p.name}')
    if len(pngs) < minimum:
        errors.append(f'only {len(pngs)} PNGs; at least {minimum} required')
    catalogue = root / 'catalogue.csv'
    if not catalogue.is_file() or catalogue.is_symlink():
        return errors + ['missing or symlinked catalogue.csv'], len(pngs)
    with catalogue.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            errors.append('catalogue header differs from required columns')
        rows = list(reader)
    names = [r.get('file', '') for r in rows]
    for name, count in Counter(names).items():
        if count != 1:
            errors.append(f'duplicate catalogue file: {name}')
    for name in sorted(set(names) - pngs.keys()):
        errors.append(f'catalogue row without PNG: {name}')
    for name in sorted(pngs.keys() - set(names)):
        errors.append(f'PNG without catalogue row: {name}')
    seen_sources = set()
    for r in rows:
        name = r.get('file', '')
        if not name.isascii() or len(name) > 120 or not re.fullmatch(r'[a-z0-9-]+--[a-z0-9-]+--[a-z0-9-]+--[a-z0-9-]+\.png', name):
            errors.append(f'invalid filename: {name}')
        for field in FIELDS:
            if not isinstance(r.get(field), str) or not r[field].strip():
                errors.append(f'{name}: missing {field}')
        if r.get('licence') not in LICENCES:
            errors.append(f'{name}: licence outside accepted set')
        for field in ('source_url', 'image_url'):
            parsed = urlsplit(r.get(field) or '')
            if parsed.scheme not in ('https', 'http') or not parsed.netloc:
                errors.append(f'{name}: invalid {field}')
        source_key = (r.get('source'), r.get('source_id'))
        if source_key in seen_sources:
            errors.append(f'{name}: duplicate source object')
        seen_sources.add(source_key)
        try:
            w, h = int(r['src_width']), int(r['src_height'])
            if min(w, h) < 1800 or not low <= w / h <= high:
                errors.append(f'{name}: source outside size/aspect limits')
            box = json.loads(r['crop_window'])
            if not isinstance(box, list) or len(box) != 4 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in box):
                raise ValueError('invalid crop coordinates')
            left, top, right, bottom = box
            if not (0 <= left < right <= w + 1e-5 and 0 <= top < bottom <= h + 1e-5):
                errors.append(f'{name}: crop outside source bounds')
            if not math.isclose((right - left) / (bottom - top), width / picture, abs_tol=1e-6):
                errors.append(f'{name}: crop aspect ratio differs from picture area')
        except (ValueError, TypeError, KeyError, ZeroDivisionError):
            errors.append(f'{name}: invalid source dimensions/crop record')
    for name, path in sorted(pngs.items()):
        try:
            with Image.open(path) as im:
                if im.format != 'PNG':
                    errors.append(f'{name}: not a PNG')
                if im.size != (width, height):
                    errors.append(f'{name}: size is {im.size}, expected {(width, height)}')
                if (im.width >= im.height) != (orient == 'landscape'):
                    errors.append(f'{name}: not {orient}')
                if im.mode not in (('RGB', 'P') if compact else ('RGB',)) or 'A' in im.getbands() or 'transparency' in im.info:
                    errors.append(f'{name}: must have an accepted colour mode without alpha/transparency')
                if getattr(im, 'n_frames', 1) != 1:
                    errors.append(f'{name}: animated PNG is not permitted')
                if im.getexif().get(274, 1) != 1:
                    errors.append(f'{name}: orientation tag is not upright')
                icc = im.info.get('icc_profile')
                if not icc or 'srgb' not in ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).lower():
                    errors.append(f'{name}: missing sRGB colour profile')
                im.load()  # Decode the complete image, catching truncated data.
                if im.size == (width, height) and im.mode in ('RGB', 'P'):
                    im = im.convert('RGB')
                    if any(im.getpixel((0, y)) != GREY for y in range(picture, height)):
                        errors.append(f'{name}: bottom strip must be 96 px, #ededed')
                    if im.crop((0, picture, width, height)).getextrema() == ((237, 237),) * 3:
                        errors.append(f'{name}: caption strip has no text')
        except (OSError, ValueError, ImageCms.PyCMSError) as e:
            errors.append(f'{name}: unreadable PNG/profile: {e}')
    usage = sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
    if usage >= budget_gb * 1e9:
        errors.append(f'data directory exceeds {budget_gb:g} GB: {usage} bytes')
    return errors, len(pngs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--compact', action='store_true')
    parser.add_argument('--budget-gb', type=float, default=30)
    parser.add_argument('--orient', choices=sorted(ORIENTS), default='portrait')
    parser.add_argument('--min', type=int, default=100, help='minimum PNG count')
    args = parser.parse_args()
    if not math.isfinite(args.budget_gb) or args.budget_gb <= 0:
        parser.error('--budget-gb must be finite and positive')
    errors, count = verify(args.folder, args.orient, args.min, args.compact, args.budget_gb)
    if errors:
        for error in errors:
            print('FAIL:', error)
        raise SystemExit(1)
    width, height = ORIENTS[args.orient]['size']
    print(f'PASS: {count} PNGs, each {width}x{height} {args.orient} {"RGB/P" if args.compact else "RGB"}/sRGB with no alpha; catalogue is one-to-one, required metadata/licences and crop records valid; data <{args.budget_gb:g} GB.')


if __name__ == '__main__':
    main()
