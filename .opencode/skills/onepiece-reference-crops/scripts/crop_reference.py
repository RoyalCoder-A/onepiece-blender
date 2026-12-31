#!/usr/bin/env python3
"""Crop one manga reference PNG and record it in references/index.json.

Usage:
  crop_reference.py --input page.png --box L,T,R,B --out ref.png \
      --asset char_luffy --page 12 --panel "panel 3" --view front \
      [--margin 0.08] [--index references/index.json]
Requires Pillow.
"""
import argparse
import json
import os
import sys

from PIL import Image


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--box", required=True, help="left,top,right,bottom in source pixels")
    p.add_argument("--out", required=True)
    p.add_argument("--asset", required=True)
    p.add_argument("--page", type=int, required=True)
    p.add_argument("--panel", default="")
    p.add_argument("--view", default="front",
                   choices=["front", "back", "side", "three_quarter", "detail", "wide"])
    p.add_argument("--margin", type=float, default=0.08)
    p.add_argument("--index", default=None, help="references/index.json (default: beside --out)")
    a = p.parse_args()

    try:
        parts = [int(v) for v in a.box.split(",")]
    except ValueError:
        raise SystemExit("--box must be left,top,right,bottom integers")
    if len(parts) != 4 or parts[2] <= parts[0] or parts[3] <= parts[1]:
        raise SystemExit("--box must be left,top,right,bottom with right>left, bottom>top")
    left, top, right, bottom = parts
    if not (0 <= a.margin < 0.5):
        raise SystemExit("--margin must be in [0, 0.5)")

    with Image.open(a.input) as im:
        w, h = im.size
        ml = int((right - left) * a.margin)
        mt = int((bottom - top) * a.margin)
        box = (max(0, left - ml), max(0, top - mt),
               min(w, right + ml), min(h, bottom + mt))
        if box[2] <= box[0] or box[3] <= box[1]:
            raise SystemExit(f"box {box} is empty after clamping to {w}x{h}")
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        im.crop(box).save(a.out, "PNG")

    index_path = a.index or os.path.join(os.path.dirname(os.path.abspath(a.out)), "index.json")
    data = {"chapter": None, "references": []}
    if os.path.isfile(index_path):
        with open(index_path) as f:
            data = json.load(f)
    entry = {
        "asset": a.asset,
        "file": os.path.basename(a.out),
        "source": os.path.basename(a.input),
        "page": a.page,
        "panel": a.panel,
        "view": a.view,
        "box": list(box),
        "source_size": [w, h],
    }
    refs = [r for r in data.get("references", []) if r.get("file") != entry["file"]]
    refs.append(entry)
    data["references"] = refs
    with open(index_path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"wrote {a.out} box={box} ({box[2]-box[0]}x{box[3]-box[1]} from {w}x{h}); index={index_path}")


if __name__ == "__main__":
    main()
