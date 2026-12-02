#!/bin/sh
# Switch the reMarkable sleep-screen pack. Runs on the tablet (BusyBox sh).
#   rmpack            list packs, mark the active one
#   rmpack 2          make pack-02 active
# The active pack is /home/root/sleepScreens (portrait PNGs + landscape/), the
# folder random-sleep-screen and randomSleepScreenLandscape.qmd read; the
# others wait in /home/root/sleepPacks/pack-NN/. A switch is two renames on
# /home, so it is instant and needs no restart. sleepScreens/.pack names it.
set -eu
live=${RMPACK_LIVE:-/home/root/sleepScreens}
store=${RMPACK_STORE:-/home/root/sleepPacks}
cur=$(cat "$live/.pack" 2>/dev/null || echo pack-00)
if [ $# -eq 0 ]; then
    for d in "$live" "$store"/pack-*; do
        [ -d "$d" ] || continue
        name=$(basename "$d"); [ "$d" = "$live" ] && name="$cur (active)"
        echo "$name: $(ls "$d"/*.png 2>/dev/null | wc -l) portrait, $(ls "$d"/landscape/*.png 2>/dev/null | wc -l) landscape"
    done
    exit 0
fi
want=$(printf 'pack-%02d' "$1")
[ "$want" = "$cur" ] && { echo "$want is already active"; exit 0; }
[ -d "$store/$want" ] || { echo "no $store/$want" >&2; exit 1; }
[ -e "$store/$cur" ] && { echo "$store/$cur exists; not overwriting" >&2; exit 1; }
echo "$cur" > "$live/.pack"
mv "$live" "$store/$cur"
mv "$store/$want" "$live"
echo "$want" > "$live/.pack"
echo "active: $want (was $cur)"
