# The tools

Python 3 with Pillow and NumPy; the caption font is DejaVu Serif (`/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf`).
The scripts talk only to the museums' public APIs, Wikimedia Commons and Wikidata, at one request a second.

```
python3 -I tools/fetch.py DATA --all                 # every open-access painting, portrait shapes
python3 -I tools/fetch.py DATA-L --all --orient landscape --cache DATA
python3 -I tools/about.py DATA                       # caption line 2 from Wikidata -> about.csv
python3 -I tools/make.py DATA                        # 1620x2160 PNGs in DATA/sized, catalogue.csv
python3 -I tools/verify.py DATA                      # read-only check of every picture
python3 -I tools/rank.py DATA DATA-L --pack-size 1000   # fame order -> packs.csv
```

`about.py`, `make.py` and `verify.py` take `--orient landscape` for the second folder. Without `--all`, `fetch.py`
takes the paintings named in `canon.txt` first (`--target N`). `--budget-gb` limits the disk use (default 30; the
whole collection needs about 70 GB for portrait and 50 GB for landscape). `pdf.py` bundles a pack into full-screen
PDFs. `python3 -I tools/test_rmart.py` runs the offline tests. Each script's head lists all its options.
