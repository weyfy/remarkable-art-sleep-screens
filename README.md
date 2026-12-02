# Art sleep screens for the reMarkable Paper Pro

10,378 sleep screens for the reMarkable Paper Pro, made from museum paintings. Each one is cut to the screen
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
| pack-06 | 542 | 458 | Jehan-Georges Vibert, A Night Class |
| pack-07 | 592 | 408 | Johannes Glauber, Arcadian Landscape with Jupiter and Io |
| pack-08 | 603 | 397 | Joseph Decker, Grapes |
| pack-09 | 688 | 312 | Unknown artist, The false Mansur punished before the judge and expelled from the city, from a Tuti-nama (Tales of a Parrot): Seventeenth Night |
| pack-10 | 578 | 234 | Giovanni Battista Tiepolo, Allegorical Figure Representing Temperance |

`catalogue/pack-NN.csv` lists every picture: file name, artist, title, the museum and its own object number; from
pack 01 on also year, rank and the Wikidata item. `catalogue/pack-NN.sha256` holds the checksum of every PNG; check
an unpacked pack with `cd pack-NN && sha256sum -c ../catalogue/pack-NN.sha256`.

## Download

Every file is a plain zip and unpacks on its own. A pack is complete when all its files are unpacked into the same place.

| Pack | Files |
|---|---|
| pack-00 | [pack-00-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-00-landscape-1.zip) · [pack-00-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-00-portrait-1.zip) |
| pack-01 | [pack-01-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-01-landscape-1.zip) · [pack-01-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-01-landscape-2.zip) · [pack-01-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-01-portrait-1.zip) · [pack-01-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-01-portrait-2.zip) |
| pack-02 | [pack-02-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-02-landscape-1.zip) · [pack-02-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-02-landscape-2.zip) · [pack-02-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-02-portrait-1.zip) · [pack-02-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-02-portrait-2.zip) |
| pack-03 | [pack-03-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-03-landscape-1.zip) · [pack-03-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-03-landscape-2.zip) · [pack-03-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-03-portrait-1.zip) · [pack-03-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-03-portrait-2.zip) |
| pack-04 | [pack-04-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-04-landscape-1.zip) · [pack-04-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-04-landscape-2.zip) · [pack-04-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-04-portrait-1.zip) · [pack-04-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-04-portrait-2.zip) |
| pack-05 | [pack-05-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-05-landscape-1.zip) · [pack-05-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-05-landscape-2.zip) · [pack-05-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-05-portrait-1.zip) · [pack-05-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-05-portrait-2.zip) |
| pack-06 | [pack-06-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-06-landscape-1.zip) · [pack-06-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-06-landscape-2.zip) · [pack-06-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-06-portrait-1.zip) · [pack-06-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-06-portrait-2.zip) |
| pack-07 | [pack-07-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-07-landscape-1.zip) · [pack-07-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-07-landscape-2.zip) · [pack-07-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-07-portrait-1.zip) · [pack-07-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-07-portrait-2.zip) |
| pack-08 | [pack-08-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-08-landscape-1.zip) · [pack-08-landscape-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-08-landscape-2.zip) · [pack-08-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-08-portrait-1.zip) · [pack-08-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-08-portrait-2.zip) |
| pack-09 | [pack-09-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-09-landscape-1.zip) · [pack-09-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-09-portrait-1.zip) · [pack-09-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-09-portrait-2.zip) · [pack-09-portrait-3.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-09-portrait-3.zip) |
| pack-10 | [pack-10-landscape-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-10-landscape-1.zip) · [pack-10-portrait-1.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-10-portrait-1.zip) · [pack-10-portrait-2.zip](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/pack-10-portrait-2.zip) |

Checksums of the zips: [SHA256SUMS](https://github.com/weyfy/remarkable-art-sleep-screens/releases/download/v1/SHA256SUMS).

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
