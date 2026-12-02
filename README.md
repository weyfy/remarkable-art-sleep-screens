# Art sleep screens for the reMarkable Paper Pro

5,566 sleep screens for the reMarkable Paper Pro, made from museum paintings. Each one is cut to the screen
and signed with a small caption: who painted it, what it is called, when, and where it hangs.

![Four sample sleep screens](samples/samples.jpg)

The caption at full size:

![The caption strip of one sleep screen](samples/caption.jpg)

- **The paintings** are the open-access paintings of four museums: The Metropolitan Museum of Art, the National
  Gallery of Art in Washington, the Rijksmuseum and the Cleveland Museum of Art. Only works that the museum itself
  marks as public domain or CC0 are in. No picture is AI-made, upscaled, restored or retouched.
- **The cut**: a picture fills the whole screen, 1620 × 2160 upright or 2160 × 1620 on its side. A painting whose
  shape differs from the screen loses a strip on two sides; the tool keeps the part with the most detail. Nothing
  is rotated, stretched, sharpened or recoloured; embedded colour profiles are converted to sRGB.
- **The caption** is a 96 pixel strip under the picture. Line 1: artist, title, year, museum. Line 2: who the
  painter was, the life dates and the epoch, from Wikidata.
- **The packs**: the paintings are sorted by fame (the number of Wikipedia languages that have an article on the
  painting, then on the painter) and cut into packs of 1000. Pack 01 holds the best known, pack 10 the least.
  Pack 00 is a first selection of well-known works made before the ranking.

| Pack | Upright | On its side | Among them |
|---|---|---|---|
| pack-00 | 300 | 266 | Vincent van Gogh, Wheat Field with Cypresses |
| pack-01 | 616 | 384 | Jean Honoré Fragonard, Young Girl Reading |
| pack-02 | 603 | 397 | Lucas Cranach the Younger and Workshop, Christ and the Adulteress |
| pack-03 | 383 | 617 | Thomas Gainsborough, Portrait of a Young Woman, Called Miss Sparrow |
| pack-04 | 595 | 405 | attributed to Lucas van Leyden, Virgin and Child |
| pack-05 | 546 | 454 | Jacob Maris, A Polder Landscape after a Thunderstorm |

`catalogue/pack-NN.csv` lists every picture: file name, artist, title, the museum and its own object number; from
pack 01 on also year, rank and the Wikidata item. `catalogue/pack-NN.sha256` holds the checksum of every PNG; check
an unpacked pack with `cd pack-NN && sha256sum -c ../catalogue/pack-NN.sha256`.

## Download

The packs are on the [releases page](https://github.com/weyfy/remarkable-art-sleep-screens/releases).

## Put them on the tablet

You need developer mode and SSH (USB cable, `root@10.11.99.1`), and for more than one picture
[xovi](https://github.com/asivery/xovi) with the extension `random-sleep-screen` from
[ingatellent/xovi-qmd-extensions](https://github.com/ingatellent/xovi-qmd-extensions). It shows a random PNG from
`/home/root/sleepScreens/` at every sleep.

1. Unpack the zips of one pack into the same folder. You get `pack-NN/portrait/` with the upright PNGs and
   `pack-NN/landscape/` with the others.
2. Check the free space on the tablet (`df -h /home`); a pack takes about 5 GB.
3. Copy the upright pictures: `scp pack-01/portrait/*.png root@10.11.99.1:/home/root/sleepScreens/`
4. Put the tablet to sleep. The picture changes at every sleep.

Pictures on their side, shown when the tablet sleeps in landscape: also install `enableLandscapeSleep.qmd` from
the same extension collection and `tablet/randomSleepScreenLandscape.qmd` from this repository (both go into
`/home/root/xovi/exthome/qt-resource-rebuilder/`), and copy `pack-NN/landscape/` to
`/home/root/sleepScreens/landscape/`. The file in `tablet/` was written for OS 3.27; another OS version needs
its hashes checked first.

Several packs on one tablet: keep the others in `/home/root/sleepPacks/pack-NN/` and switch with
`tablet/rmpack.sh` (`rmpack` lists the packs, `rmpack 3` makes pack 03 the active one; two renames, no restart).

Without xovi you can still use one picture: it replaces `/usr/share/remarkable/suspended.png` (keep a copy of the
original; an OS update puts the original back).

The pictures also suit any other screen of 1620 × 2160 pixels.

## Make your own

`tools/` holds the scripts that made all of this, from the museum download to the finished packs:
see [tools/README.md](tools/README.md).

## Licences

The scripts and tablet files: MIT, see [LICENSE](LICENSE). The paintings are in the public domain; the museums
publish their photographs of them as open access (CC0 or public domain), which is the condition for a work to be
in this collection. The catalogue names museum and object number for each picture, so every source can be checked.
Caption texts come from the museums' records and from Wikidata (CC0). This project is not affiliated with
reMarkable or with any of the museums.
