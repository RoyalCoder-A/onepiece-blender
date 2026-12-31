---
name: onepiece-chapter-intake
description: Unpack a manga chapter (.cbz in ../manga/) into sorted PNG pages before anything else. Use first for every chapter — reading and cropping work only from chapters/NNN/source/pages/*.png.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Chapter intake: .cbz -> PNG pages

Manga chapters live in `../manga/` as `.cbz` files (a CBZ is a zip of
PNG pages, e.g. `01.png` … `16.png`), chapters 1126–1203. Before reading,
cropping, or anything else, unpack one chapter into numbered PNGs.

```bash
python3 .opencode/skills/onepiece-chapter-intake/scripts/unpack_chapter.py 1126
# finds ../manga/One Piece - Chapter 1126.cbz automatically
python3 .opencode/skills/onepiece-chapter-intake/scripts/unpack_chapter.py 1126 \
  --archive ../manga/One Piece - Chapter 1126.cbz
```

Output:

```
../manga/One Piece - Chapter 1126.cbz         original .cbz (left in place)
chapters/1126/source/pages/page-001.png       first page (extracted copy)
chapters/1126/source/pages/page-002.png
...
chapters/1126/source/pages/_index.json        output file -> original entry
```

## Rules

- Pages are natural-sorted by filename inside the .cbz (`01, 02, 10`) and
  written as `page-001.png`, `page-002.png`, ... — always read in numeric
  order. The source .cbz is left in `../manga/`; only pages are copied.
- Non-PNG inputs (JPG, WebP, BMP, GIF) are converted to PNG; resolution is
  preserved, never resized or upscaled.
- Non-image entries are ignored; nested folders are flattened into page
  order. Refuses to overwrite an existing `pages/` unless `--force`.
- If no .cbz is found in `../manga/` or `source/`, ask the user — do not
  start reading from a half-extracted folder.

After unpacking, advance the manifest to `reading` and hand over to
`manga-reader`.
