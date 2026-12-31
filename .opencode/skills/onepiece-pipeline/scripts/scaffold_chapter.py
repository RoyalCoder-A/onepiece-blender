#!/usr/bin/env python3
"""Scaffold chapters/NNN/ with the pipeline layout and manifest.json.

Usage: scaffold_chapter.py <chapter-number> [--title "..."] [--root DIR]
"""
import argparse
import json
import os
import sys
from datetime import date

DIRS = ["source", "reading", "references", "meshes_in", "rigged",
        "scenes", "scripts", "renders/low", "handoff"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("chapter", type=int)
    p.add_argument("--title", default="")
    p.add_argument("--root", default="chapters")
    a = p.parse_args()
    if a.chapter < 1:
        raise SystemExit("chapter must be >= 1")
    ch = f"{a.chapter:03d}"
    base = os.path.join(a.root, ch)
    if os.path.exists(base):
        raise SystemExit(f"{base} already exists; not overwriting")
    for d in DIRS:
        os.makedirs(os.path.join(base, d), exist_ok=True)
    for d in ("source", "references", "meshes_in", "rigged", "scenes",
              "scripts", "renders/low", "handoff"):
        open(os.path.join(base, d, ".gitkeep"), "w").close()
    manifest = {
        "chapter": a.chapter,
        "id": ch,
        "title": a.title,
        "stage": "intake",
        "source": None,
        "shots": 0,
        "assets": [],
        "updated": date.today().isoformat(),
    }
    with open(os.path.join(base, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print(f"scaffolded {base} (stage=intake)")


if __name__ == "__main__":
    main()
