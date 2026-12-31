#!/usr/bin/env python3
"""Unpack a manga chapter (.cbz / .zip) into sorted PNG pages.

Chapters live in ../manga/ as "One Piece - Chapter 1126.cbz" (a CBZ is a
zip of PNG pages, e.g. 01.png .. 16.png). Default lookup: ../manga by
chapter number; fallback: first *.cbz/*.zip in chapters/NNN/source/.

Usage:
  unpack_chapter.py <chapter> [--archive PATH] [--root chapters] [--force]
Pages are written as chapters/NNN/source/pages/page-001.png, ...
Requires Pillow.
"""
import argparse
import glob
import json
import os
import re
import sys
import zipfile

from PIL import Image

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
ARCHIVE_EXTS = (".cbz", ".zip")


def natural_key(name):
    parts = re.split(r"(\d+)", os.path.basename(name).lower())
    return [(int(p) if p.isdigit() else p) for p in parts]


def find_archive(chapter, root):
    # 1. ../manga/One Piece - Chapter NNNN.cbz (sibling of the repo root,
    #    i.e. parent of root's parent: .../onepiece/manga)
    manga_dir = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(root))), "manga")
    for cand in sorted(glob.glob(os.path.join(manga_dir, "*"))):
        if os.path.splitext(cand)[1].lower() in ARCHIVE_EXTS and \
                re.search(rf"chapter\s*0*{chapter}(?!\d)", os.path.basename(cand), re.I):
            return cand
    # 2. chapters/NNN/source/*.cbz|zip
    src_dir = os.path.join(root, f"{chapter:03d}", "source")
    if os.path.isdir(src_dir):
        cands = sorted(f for f in os.listdir(src_dir)
                       if os.path.splitext(f)[1].lower() in ARCHIVE_EXTS)
        if cands:
            return os.path.join(src_dir, cands[0])
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("chapter", type=int)
    p.add_argument("--archive", dest="archive", default=None,
                   help=".cbz/.zip path (default: ../manga by chapter number)")
    p.add_argument("--zip", dest="zip_alias", default=None, help="alias for --archive")
    p.add_argument("--root", default="chapters")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    if a.chapter < 1:
        raise SystemExit("chapter must be >= 1")
    ch = f"{a.chapter:03d}"
    pages_dir = os.path.join(a.root, ch, "source", "pages")

    zip_path = a.archive or a.zip_alias or find_archive(a.chapter, a.root)
    if not zip_path:
        raise SystemExit(f"no .cbz/.zip for chapter {a.chapter} in ../manga/ or "
                         f"{a.root}/{ch}/source/; pass --archive")
    if not os.path.isfile(zip_path):
        raise SystemExit(f"archive not found: {zip_path}")
    if os.path.isdir(pages_dir) and os.listdir(pages_dir) and not a.force:
        raise SystemExit(f"{pages_dir} already exists; use --force to re-unpack")

    with zipfile.ZipFile(zip_path) as zf:
        entries = sorted(
            (n for n in zf.namelist()
             if not n.endswith("/") and os.path.splitext(n)[1].lower() in IMAGE_EXTS),
            key=natural_key)
        if not entries:
            raise SystemExit(f"no image pages in {zip_path}")
        os.makedirs(pages_dir, exist_ok=True)
        index = {}
        for i, entry in enumerate(entries, 1):
            out_name = f"page-{i:03d}.png"
            with zf.open(entry) as fh, Image.open(fh) as im:
                im.load()
                im.convert("RGB").save(os.path.join(pages_dir, out_name), "PNG")
            index[out_name] = entry
    with open(os.path.join(pages_dir, "_index.json"), "w") as f:
        json.dump({"archive": zip_path, "pages": index}, f, indent=2)
        f.write("\n")
    print(f"unpacked {len(entries)} pages from {zip_path} -> {pages_dir}")


if __name__ == "__main__":
    main()
