---
name: onepiece-reference-crops
description: Crop reference images from manga pages, one per asset or shot, for the user to mesh from. Use after reading a chapter, before any meshes exist. Writes chapters/NNN/references/*.png and index.json.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.1.0"
---

# Cropping references

Input: `chapters/NNN/source/pages/` PNGs + `chapters/NNN/reading/shot-list.json`.
Output: `chapters/NNN/references/<asset_id>.png` + `references/index.json`
(template: `references/index-template.json`).

## Web-first identity check (do this BEFORE cropping)

Never identify a character from the manga panel alone — visual-only IDs
are unreliable (ch1126: a "Brook" was Usopp, "Nami" was Bonney, "Kuzan"
was Garp, "Holly" was Some, a "Luffy front" was the Barto ship).

1. For every named asset, search the web first (One Piece Wiki / chapter
   summary) for: identity, distinguishing features (hair, hat, outfit,
   markings), and whether they actually appear in this chapter / panel.
2. Match those features against the comic page, using in-panel captions
   and dialogue as the tie-breaker. If no feature matches, the panel
   belongs to someone else — find the right panel, or mark `uncertain`.
3. Crop from the comic PNG only. Web images are for identification, never
   saved as the reference crop itself.
4. Record the evidence in `index.json` per entry: `identity_source`
   (web URL / caption / dialogue) plus the distinguishing features matched.
5. After first-pass crops, do a second-pass audit: re-open every crop and
   re-check it against its web reference. Fix or rename any mismatch
   before presenting the gate. Do not trust the first pass.

## Crop rule

- Tight around the subject, plus ~8% margin on each side. Include enough
  context to read the pose (whole body where the panel shows it).
- One file per asset. Prefer the most frontal / clearest panel. If only a
  back view exists, crop it and mark `"view": "back"` — do not fake a front.
- Preserve the source resolution; never upscale. PNG output.
- Name: `<asset_id>[_view].png`, e.g. `char_luffy.png`,
  `char_luffy_back.png`, `prop_...`, `loc_...`. Shot-only references
  (no mesh needed) use `shot_s01.png`.

## Script

```bash
python3 .opencode/skills/onepiece-reference-crops/scripts/crop_reference.py \
  --input chapters/001/source/pages/page-012.png \
  --box 120,80,640,900 --out chapters/001/references/char_luffy.png \
  --asset char_luffy --page 12 --panel "panel 3" --view front \
  --index chapters/001/references/index.json
```

`--box` is `left,top,right,bottom` in source pixels. The script expands the
box by the margin, clamps to the image, writes the PNG, and appends/updates
the `index.json` entry (one per `--out` path). Run `--help` for options.

## Gate

Present every crop to the user with: asset id, source page/panel, view, and
what to mesh from it. Then stop. The user sculpts the messy meshes — this
stage ends at approval. If the user asks for a re-crop, re-run the script;
do not hand-edit PNGs.
