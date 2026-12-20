# STAY WITH ME, GREG!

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
