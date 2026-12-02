#!/usr/bin/env python3
"""Offline regression checks: python3 -I tools/test_rmart.py."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import about
import fetch
import make
import verify
from PIL import Image
import numpy as np


class RmartTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='rmart-test-unit-', dir=Path(__file__).resolve().parent)
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(patch.stopall)
        patch.multiple(make, WIDTH=make.WIDTH, HEIGHT=make.HEIGHT, PICTURE=make.PICTURE).start()
        patch.object(fetch, 'ALL', True).start()
        patch.object(fetch, 'ORIENT', 'portrait').start()

    def test_budget_validation_precedes_source_read(self):
        for budget, reads in [('1', 1), ('0', 0), ('nan', 0), ('inf', 0)]:
            with self.subTest(budget=budget), patch.object(sys, 'argv', ['make', str(self.root), '--budget-gb', budget]), \
                 patch.object(make, 'read_csv', return_value=[]) as read, contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    make.main()
                self.assertEqual(read.call_count, reads)

    def test_crop_ties_center_both_axes(self):
        for size, axis in [((2000, 2000), 0), ((1000, 2000), 1)]:
            with self.subTest(size=size):
                box = make.crop_window(Image.new('RGB', size, 'white'))
                self.assertGreater(box[axis], 0)
                self.assertAlmostEqual(box[axis] + box[axis+2], size[axis], delta=8)

    def test_native_orientation_keeps_legacy_render_limits(self):
        fetch.check_dimensions(2400, 2000)
        with self.assertRaises(fetch.Skip):
            fetch.Batch.dimensions(2400, 2000)
        fetch.Batch.dimensions(2000, 2000)
        fetch.ORIENT = 'landscape'
        with self.assertRaises(fetch.Skip):
            fetch.Batch.dimensions(2000, 2000)
        fetch.Batch.dimensions(2400, 2000)
        with self.assertRaises(fetch.Skip):
            fetch.Batch.dimensions(6000, 2000)

    def test_iiif_no_upscale_and_short_side_limit(self):
        for w, h, expected in [(2000, 3000, 2000), (4000, 6000, 2400),
                               (6000, 4000, 3600), (10000, 4000, 6000)]:
            self.assertEqual(fetch.iiif_url('https://iiif.micr.io/test', w, h),
                             f'https://iiif.micr.io/test/full/{expected},/0/default.jpg')

    def test_all_defaults_uncapped_and_without_canon_or_probe(self):
        calls = []
        def source(name):
            return lambda batch, limit, *args: calls.append((name, limit))
        with patch.object(sys, 'argv', ['fetch.py', str(self.root), '--all', '--era-cap', '1']), \
             patch.object(fetch, 'canon', side_effect=AssertionError('canon read')), \
             patch.object(fetch.Client, 'download', side_effect=AssertionError('probe')), \
             patch.object(fetch, 'met', side_effect=source('met')), \
             patch.object(fetch, 'nga', side_effect=source('nga')), \
             patch.object(fetch, 'rijks', side_effect=source('rijks')), \
             patch.object(fetch, 'cleveland', side_effect=source('cleveland')), \
             contextlib.redirect_stdout(io.StringIO()):
            fetch.main()
        self.assertEqual(calls, [(s, float('inf')) for s in ('met', 'nga', 'rijks', 'cleveland')])
        self.assertTrue(fetch.WIDE)
        self.assertIsNone(fetch.ERA_CAP)

    def test_save_every_25_changes(self):
        batch = fetch.Batch(self.root)
        with contextlib.redirect_stdout(io.StringIO()):
            for i in range(24):
                batch.reject(dict(source='Test', source_id=str(i)), 'test')
            self.assertFalse((self.root / 'skipped.csv').exists())
            batch.reject(dict(source='Test', source_id='24'), 'test')
        self.assertEqual(len(fetch.read_csv(self.root / 'skipped.csv')), 25)

    def test_final_save_on_interrupt_and_stop(self):
        for exception in (KeyboardInterrupt(), SystemExit('STOP: test')):
            def interrupted(batch, limit):
                batch.reject(dict(source='Met', source_id='interrupted'), 'test')
                raise exception
            with patch.object(sys, 'argv', ['fetch.py', str(self.root), '--all', '--sources', 'met']), \
                 patch.object(fetch, 'met', side_effect=interrupted), \
                 contextlib.redirect_stdout(io.StringIO()), self.assertRaises(type(exception)):
                fetch.main()
            self.assertEqual(len(fetch.read_csv(self.root / 'skipped.csv')), 1)

    def test_resume_uses_manifest_hash(self):
        row = dict(source='Test', source_id='1', artist='A', title='T', year='1900',
                   museum='M', file='a--t--1900--m.png', notes='test; sha256=' + 'a' * 64)
        batch = fetch.Batch(self.root)
        fetch.source_path(self.root, row).write_bytes(b'not decoded at startup')
        fetch.write_csv(self.root / 'sources.csv', [row])
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('source reread')):
            resumed = fetch.Batch(self.root)
        self.assertEqual(resumed.hashes, {'a' * 64: row['file']})

    def test_rijks_multiple_timespans(self):
        spans = [{'identified_by': [{'content': date, 'language': [
            {'id': 'http://vocab.getty.edu/aat/300388277'}]}]}
                 for date in ('1540 - 1565', '1550 - c. 1555')]
        self.assertEqual(fetch.rijks_year({'timespan': spans}), '1540 - 1565; 1550 - c. 1555')
        self.assertEqual(fetch.rijks_year({'timespan': spans[0]}), '1540 - 1565')
        self.assertEqual(fetch.rijks_year({}), '')

    def test_rijks_pagination(self):
        batch = fetch.Batch(self.root)
        with patch.object(batch.client, 'json', side_effect=[
            {'orderedItems': [{'id': 'one'}], 'next': {'id': '?page=2'}},
            {'orderedItems': [{'id': 'two'}]}]) as call:
            self.assertEqual([i[2]['id'] for i in fetch.rijks_items(batch)], ['one', 'two'])
        self.assertTrue(call.call_args.args[0].endswith('?page=2'))

    def test_cleveland_licences_and_pagination(self):
        batch = fetch.Batch(self.root)
        base = dict(type='Painting', share_license_status='CC0', creators=[],
                    title='Test', creation_date='1900', url='https://example.test/work',
                    images={'print': {'url': 'https://openaccess-cdn.clevelandart.org/a.jpg',
                                      'width': 2400, 'height': 3000}})
        pages = [{'data': [dict(base, id=1, share_license_status='Copyrighted'),
                           dict(base, id=2, type='Drawing'), dict(base, id=3)]},
                 {'data': []}]
        with patch.object(batch.client, 'json', side_effect=pages) as call, \
             patch.object(batch, 'accept') as accept, contextlib.redirect_stdout(io.StringIO()):
            fetch.cleveland(batch, float('inf'))
        self.assertEqual(len(batch.skipped), 2)
        self.assertEqual(accept.call_args.args[0]['source_id'], '3')
        self.assertIn('skip=3', call.call_args.args[0])

    def test_metadata_rejection_precedes_download(self):
        batch = fetch.Batch(self.root)
        row = dict(source='NGA', source_id='1', artist='', title='Test', year='1900',
                   museum='M', source_url='https://example.test/work',
                   image_url='https://api.nga.gov/a.jpg', licence='CC0',
                   src_width=3000, src_height=2000)
        with patch.object(batch.client, 'download', side_effect=AssertionError('downloaded')), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(batch.accept(row))
        self.assertEqual(row['artist'], 'Unknown artist')

    def test_compact_strip_is_exact_despite_error_diffusion(self):
        image = Image.fromarray(np.random.default_rng(0).integers(
            0, 256, (make.HEIGHT, make.WIDTH, 3), dtype=np.uint8))
        image.paste((237, 237, 237), (0, make.PICTURE, make.WIDTH, make.HEIGHT))
        output = make.compact_image(image)
        self.assertEqual(output.mode, 'P')
        self.assertEqual(output.getpalette()[-3:], [237, 237, 237])
        strip = output.convert('RGB').crop((0, make.PICTURE, make.WIDTH, make.HEIGHT))
        self.assertEqual(strip.getextrema(), ((237, 237),) * 3)

    def test_met_rejected_image_is_retained_for_landscape_cache(self):
        portrait = fetch.Batch(self.root / 'portrait')
        row = dict(source='Met', source_id='1', artist='A', title='T', year='1900',
                   museum='M', source_url='https://example.test/work',
                   image_url='https://images.metmuseum.org/test.jpg', licence='CC0')
        path = fetch.source_path(portrait.root, row)
        Image.new('RGB', (2400, 2000), 'red').save(path)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(portrait.accept(dict(row)))
            self.assertTrue(path.exists())
            fetch.ORIENT = 'landscape'
            landscape = fetch.Batch(self.root / 'landscape', portrait.root)
            self.assertTrue(landscape.accept(dict(row)))
        self.assertEqual(path.stat().st_ino,
                         fetch.source_path(landscape.root, row).stat().st_ino)

    def test_cache_obeys_budget(self):
        cache = self.root / 'cache'
        (cache / 'src').mkdir(parents=True)
        (cache / 'src/test.jpg').write_bytes(b'12345')
        batch = fetch.Batch(self.root / 'out', cache)
        with patch.object(fetch, 'LIMIT', 2_000_000_004), self.assertRaises(SystemExit):
            batch.client.download('https://images.metmuseum.org/test.jpg',
                                  batch.root / 'src/test.jpg')
        self.assertFalse((batch.root / 'src/test.jpg').exists())

    def test_life_dates_follow_precision_and_agreement(self):
        self.assertEqual(about.life_dates({'P569': [['+1606-07-15T00:00:00Z', 11]],
                                           'P570': [['+1669-10-04T00:00:00Z', 11]]}),
                         '15 July 1606 – 4 October 1669')
        self.assertEqual(about.life_date([['+1606-07-00T00:00:00Z', 10]]), 'July 1606')
        self.assertEqual(about.life_date([['+1606-01-01T00:00:00Z', 9]]), '1606')
        self.assertEqual(about.life_date([['+1600-00-00T00:00:00Z', 8]]), '')
        self.assertEqual(about.life_date([['+1919-12-03T00:00:00Z', 11], ['+1919-12-17T00:00:00Z', 11]]), 'December 1919')
        self.assertEqual(about.life_date([['+1783-06-19T00:00:00Z', 11], ['+1783-07-08T00:00:00Z', 11]]), '1783')
        self.assertEqual(about.life_date([['+1783-06-19T00:00:00Z', 11], ['+1784-06-19T00:00:00Z', 11]]), '')
        self.assertEqual(about.life_dates({'P569': [['+1841-02-25T00:00:00Z', 11]]}), 'born 25 February 1841')
        self.assertEqual(about.life_dates({'P570': [['+1494-08-11T00:00:00Z', 11]]}), 'died 11 August 1494')
        self.assertEqual(about.life_dates({}), '')

    def test_description_drops_life_years(self):
        for raw, shown in [('Dutch painter and printmaker (1606–1669)', 'Dutch painter and printmaker'),
                           ('American painter, born 1753', 'American painter'),
                           ('painter from the Northern Netherlands', 'Painter from the Northern Netherlands'),
                           ('Flemish painter, 1577-1640', 'Flemish painter'), ('', '')]:
            self.assertEqual(about.description({'description': raw}), shown)

    def test_painter_rules(self):
        ents = {'Q1': {'label': 'Rembrandt', 'aliases': ['Rembrandt van Rijn']},
                'Q2': {'label': 'Giovanni Antonio Canal', 'aliases': ['Canaletto']},
                'Q3': {'label': 'Jan Steen', 'aliases': []}}
        self.assertEqual(about.creator({'P170': ['Q1']}, 'Rembrandt van Rijn', ents), 'Q1')
        self.assertEqual(about.creator({'P170': ['Q2']}, 'Canaletto', ents), 'Q2')
        self.assertEqual(about.creator({'P170': ['Q1', about.ANONYMOUS]}, 'Rembrandt', ents), 'Q1')
        self.assertEqual(about.creator({'P170': [about.ANONYMOUS]}, 'Unknown artist', ents), '')
        self.assertEqual(about.creator({'P170': ['Q1', 'Q3']}, 'Rembrandt', ents), '')
        self.assertEqual(about.creator({'P170': ['Q3']}, 'Rembrandt', ents), '')
        for artist in ('Follower of Rembrandt', 'workshop of Rembrandt', 'Copy after Rembrandt',
                       'after Rembrandt', 'Circle of Rembrandt', 'Unknown artist', ''):
            self.assertEqual(about.creator({'P170': ['Q1']}, artist, ents), '', artist)
        self.assertEqual(about.creator({'P170': ['Q1']}, 'attributed to Rembrandt', ents), 'Q1')

    def test_rijks_role_note_dropped_from_caption_only(self):
        row = dict(source='Rijksmuseum', artist='Adriaen van Ostade (mentioned on object)')
        self.assertEqual(about.clean_artist(row), 'Adriaen van Ostade')
        self.assertEqual(about.clean_artist(dict(row, artist='Jan Steen (signed by artist)')), 'Jan Steen')
        self.assertEqual(about.clean_artist(dict(row, artist='Frans Francken (II)')), 'Frans Francken (II)')
        self.assertEqual(about.clean_artist(dict(row, source='Met')), row['artist'])

    def test_commons_painting_from_artwork_metadata(self):
        (self.root / 'metadata').mkdir()
        (self.root / 'metadata/c.json').write_text(
            '"https://www.wikidata.org/wiki/Q12418#P1476" "https://www.wikidata.org/wiki/Q12418#P571"'
            ' "https://www.wikidata.org/wiki/Q762"')
        self.assertEqual(about.commons_qid(self.root, {'notes': 'x; evidence=metadata/c.json; sha256=1'}), 'Q12418')
        (self.root / 'metadata/d.json').write_text('"wikidata.org/wiki/Q1#P1476" "wikidata.org/wiki/Q2#P571"')
        self.assertEqual(about.commons_qid(self.root, {'notes': 'evidence=metadata/d.json'}), '')

    def test_second_line_shortens_in_order(self):
        draw = make.ImageDraw.Draw(Image.new('RGB', (10, 10)))
        font = make.ImageFont.truetype(make.FONT, make.LINE2)
        full = dict(description='Dutch painter and printmaker', dates='15 July 1606 – 4 October 1669',
                    epoch='Baroque; Dutch Golden Age painting')
        self.assertEqual(make.second_line(full, draw, font), 'Dutch painter and printmaker · '
                         '15 July 1606 – 4 October 1669 · Baroque, Dutch Golden Age painting')
        self.assertEqual(make.second_line(dict(epoch='Northern Renaissance'), draw, font), 'Northern Renaissance')
        self.assertEqual(make.second_line({}, draw, font), '')
        width = lambda n: draw.textlength('x' * n, font=font)
        n = int((make.WIDTH - 36) / width(1))
        self.assertEqual(make.second_line(dict(full, epoch='Baroque; ' + 'x' * n), draw, font),
                         full['description'] + ' · ' + full['dates'] + ' · Baroque')
        self.assertEqual(make.second_line(dict(full, description='x' * n), draw, font),
                         full['dates'] + ' · Baroque')
        self.assertEqual(make.second_line(dict(full, dates='x' * n, epoch='Baroque'), draw, font), 'Baroque')
        self.assertEqual(make.second_line(dict(epoch='x' * (n + 5)), draw, font), '')

    def worst_case_render(self):
        source = self.root / 'src.png'
        Image.new('RGB', (1800, 2400), (0, 0, 0)).save(source)
        row = dict(source='Met', source_id='1', src_width='1800', src_height='2400',
                   artist='Workshop of a Painter With an Exceptionally Long Name',
                   title='Madame Georges Charpentier (Marguerite-Louise Lemonnier, 1848–1904) and Her Children, '
                         'Georgette-Berthe', year='1878', museum='The Metropolitan Museum of Art')
        extra = dict(description='French painter and sculptor', dates='25 February 1841 – 3 December 1919',
                     epoch='Impressionism; Gjóstqy')
        image, box, _ = make.render(source, row, extra)
        return source, row, image, box

    def test_worst_case_caption_stays_inside_strip(self):
        _, _, image, _ = self.worst_case_render()
        self.assertEqual(image.size, (1620, 2160))
        a = np.asarray(image)
        self.assertTrue((a[:make.PICTURE] == 0).all(), 'caption must not touch the picture')
        strip = a[make.PICTURE:]
        self.assertTrue((strip[0] == 237).all() and (strip[-1] == 237).all(), 'glyphs must not touch the strip edges')
        inked = np.flatnonzero((strip != 237).any(axis=(1, 2)))
        self.assertGreater(inked[-1] - inked[0], 70, 'three text lines expected')

    def test_verify_wants_96_px_strip(self):
        source, row, image, box = self.worst_case_render()
        root = self.root / 'set'
        (root / 'sized').mkdir(parents=True)
        name = 'a--b--1878--met.png'
        row = dict(row, file=name, source_url='https://example.org/1', image_url='https://example.org/1.jpg',
                   licence='CC0', crop_window=json.dumps(box), notes='test')
        with (root / 'catalogue.csv').open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=verify.FIELDS, extrasaction='ignore')
            w.writeheader()
            w.writerow(row)
        image.save(root / 'sized' / name, icc_profile=make.SRGB.tobytes())
        self.assertEqual(verify.verify(root, minimum=1), ([], 1))
        old = image.copy()
        old.paste((0, 0, 0), (0, make.PICTURE, 1620, 2160 - 64))
        old.save(root / 'sized' / name, icc_profile=make.SRGB.tobytes())
        errors, _ = verify.verify(root, minimum=1)
        self.assertIn(f'{name}: bottom strip must be 96 px, #ededed', errors)


if __name__ == '__main__':
    unittest.main()
