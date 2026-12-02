#!/usr/bin/env python3
"""Bundle a sleep-screen pack into swipeable full-screen PDFs for the Paper Pro.

Usage: python3 -I tools/pdf.py MANIFEST OUTDIR [--quality 90] [--max-mb 95]
       [--src PACKDIR --name NAME [--skip-missing]]
MANIFEST is a pack CSV with `orient` and `file` columns (`.rmart/pack-00.csv`);
portrait files come from `.rmart/sized/`, landscape from `.rmart-landscape/sized/`.
With --src, they come from PACKDIR/portrait/ and PACKDIR/landscape/ (a pack as
stored in a pack folder; its catalogue.csv is the manifest); --skip-missing
leaves out files the pack no longer holds.
Each page is one sleep screen, unchanged, JPEG-encoded at native pixels and
229 ppi, so it fills the screen. One PDF set per orientation, because the
tablet sets orientation per document; each set is split into balanced parts
under --max-mb, the 100 MB USB transfer limit. Manifest order is page order.
"""
import argparse
import csv
import io
import math
import sys
from pathlib import Path

from PIL import Image

SIZED = {'portrait': Path('.rmart/sized'), 'landscape': Path('.rmart-landscape/sized')}
PPI = 229


def jpeg(path, quality):
    with Image.open(path) as im:
        im = im.convert('RGB')
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=quality, optimize=True)
        return im.size, buf.getvalue()


def write_pdf(out, title, pages):
    """pages: list of ((w, h), jpeg bytes). One image per page, no margins."""
    objs = [None, None]  # 1 catalog, 2 page tree
    kids = []
    for (w, h), data in pages:
        img = len(objs) + 1
        objs.append(b'<< /Type /XObject /Subtype /Image /Width %d /Height %d '
                    b'/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode '
                    b'/Length %d >>\nstream\n' % (w, h, len(data)) + data + b'\nendstream')
        pw, ph = w * 72 / PPI, h * 72 / PPI
        draw = b'q %.3f 0 0 %.3f 0 0 cm /I Do Q' % (pw, ph)
        objs.append(b'<< /Length %d >>\nstream\n' % len(draw) + draw + b'\nendstream')
        kids.append(len(objs) + 1)
        objs.append(b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.3f %.3f] '
                    b'/Resources << /XObject << /I %d 0 R >> >> /Contents %d 0 R >>'
                    % (pw, ph, img, img + 1))
    objs.append(b'<< /Title (%s) >>' % title.encode('ascii', 'replace'))
    objs[0] = b'<< /Type /Catalog /Pages 2 0 R >>'
    objs[1] = b'<< /Type /Pages /Count %d /Kids [%s] >>' % (
        len(kids), b' '.join(b'%d 0 R' % k for k in kids))
    with open(out, 'wb') as f:
        f.write(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
        offsets = []
        for n, body in enumerate(objs, 1):
            offsets.append(f.tell())
            f.write(b'%d 0 obj\n' % n + body + b'\nendobj\n')
        xref = f.tell()
        f.write(b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1))
        f.writelines(b'%010d 00000 n \n' % o for o in offsets)
        f.write(b'trailer\n<< /Size %d /Root 1 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n'
                % (len(objs) + 1, len(objs), xref))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('manifest', type=Path)
    ap.add_argument('outdir', type=Path)
    ap.add_argument('--quality', type=int, default=90)
    ap.add_argument('--max-mb', type=float, default=95)
    ap.add_argument('--src', type=Path)
    ap.add_argument('--name')
    ap.add_argument('--skip-missing', action='store_true')
    a = ap.parse_args()
    pack = a.name or a.manifest.stem
    sized = {o: a.src / o for o in SIZED} if a.src else SIZED
    rows = list(csv.DictReader(a.manifest.open(newline='')))
    a.outdir.mkdir(parents=True, exist_ok=True)
    for orient, folder in sized.items():
        files = [folder / Path(r['file']).name for r in rows if r['orient'] == orient]
        missing = [f for f in files if not f.is_file()]
        if missing and not a.skip_missing:
            sys.exit(f'missing {len(missing)} {orient} files, first {missing[0]}')
        if missing:
            print(f'{pack} {orient}: skipped {len(missing)} missing files')
            files = [f for f in files if f.is_file()]
        if not files:
            continue
        pages = [jpeg(f, a.quality) for f in files]
        cost = [len(d) + 2000 for _, d in pages]
        parts = math.ceil(sum(cost) / (a.max_mb * 1e6))
        while True:  # fewest balanced parts with every part under --max-mb
            per = math.ceil(len(pages) / parts)
            if max(sum(cost[i:i + per]) for i in range(0, len(pages), per)) <= a.max_mb * 1e6:
                break
            parts += 1
        parts = math.ceil(len(pages) / per)
        for i in range(parts):
            chunk = pages[i * per:(i + 1) * per]
            name = f'{pack}-{orient}' + (f'-{i + 1}of{parts}' if parts > 1 else '')
            out = a.outdir / f'{name}.pdf'
            write_pdf(out, name, chunk)
            size = out.stat().st_size / 1e6
            if size > a.max_mb:
                sys.exit(f'{out} is {size:.1f} MB, over --max-mb; lower --quality')
            print(f'{out}: {len(chunk)} pages, {size:.1f} MB')


if __name__ == '__main__':
    main()
