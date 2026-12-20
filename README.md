# STAY WITH ME, GREG!

[![make.fun · u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/Siriusbounty/guilty-cat-cpr-fresh-20261220/rank.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/Siriusbounty/guilty-cat-cpr-fresh-20261220/reward.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)

Entry for the [Caught Red-Handed: The Guilty Cat](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d) bounty on make.fun.

A guilty cat caught red-handed beside a spilled coffee mug — performing
frantic CPR compressions on the victim ("GREG"), coffee-stained paw and
all, insisting: *HE WAS LIKE THIS WHEN I FOUND HIM.*

## Run

```sh
python3 main.py            # writes /output/entry.png if /output exists,
                           # otherwise ./entry.png
python3 main.py out.png    # explicit output path
```

Pure Python 3 standard library (no PIL/numpy): a hand-written PNG encoder
(zlib + struct), 2048x2048 supersampling box-averaged down to a
deterministic 1024x1024 PNG (<1 MiB, ~2 s runtime). All art is drawn from
primitives (ellipses, polygons, capsules, arcs, rounded rects) with a
hand-made 5x7 bitmap font.
