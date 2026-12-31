#!/usr/bin/env python3
"""Pack chapters/NNN for the video model: frames + references + prompts.

Usage: pack_handoff.py <chapter-number> [--root chapters]
"""
import argparse
import json
import os
import shutil
import sys

PROMPT_TEMPLATE = """# {shot_id} — video model prompt

- Source: chapter {chapter}, {source_page} ({panel})
- Camera: {camera}
- Blocking (first frame / motion guide): {blocking}
- Action: {action}
- Dialogue: {dialogue}
- Assets: {assets}

Use the blocking frame as the motion guide and the reference images for
character designs. Keep character designs consistent with the reference
images. {duration_note}
"""


def load(path):
    with open(path) as f:
        return json.load(f)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("chapter", type=int)
    p.add_argument("--root", default="chapters")
    a = p.parse_args()
    ch = f"{a.chapter:03d}"
    base = os.path.join(a.root, ch)
    shot_path = os.path.join(base, "reading", "shot-list.json")
    idx_path = os.path.join(base, "references", "index.json")
    if not os.path.isfile(shot_path):
        raise SystemExit(f"missing {shot_path} — read the chapter first")
    if not os.path.isfile(idx_path):
        raise SystemExit(f"missing {idx_path} — crop references first")
    shots = load(shot_path).get("shots", [])
    refs = load(idx_path).get("references", [])
    if not shots:
        raise SystemExit(f"{shot_path} has no shots")

    out = os.path.join(base, "handoff")
    for sub in ("frames", "references", "prompts"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)

    frames_copied, refs_copied = [], []
    low_dir = os.path.join(base, "renders", "low")
    if os.path.isdir(low_dir):
        for name in sorted(os.listdir(low_dir)):
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".mp4")):
                shutil.copy2(os.path.join(low_dir, name),
                             os.path.join(out, "frames", name))
                frames_copied.append(f"frames/{name}")
    for r in refs:
        src = os.path.join(base, "references", r.get("file", ""))
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(out, "references", r["file"]))
            refs_copied.append(f"references/{r['file']}")

    ref_by_asset = {}
    for r in refs:
        ref_by_asset.setdefault(r.get("asset"), []).append(r.get("file"))

    manifest_shots = []
    for s in shots:
        sid = s.get("id", "?")
        duration = s.get("duration_hint_s")
        note = (f"Duration: about {duration} seconds at 24 fps."
                if duration else "Duration: follow the blocking frames.")
        prompt = PROMPT_TEMPLATE.format(
            shot_id=sid, chapter=a.chapter, source_page=s.get("source_page", "?"),
            panel=s.get("panel", ""), camera=s.get("camera", "medium"),
            blocking=s.get("blocking", ""), action=s.get("action", ""),
            dialogue=s.get("dialogue") or "none", assets=", ".join(s.get("assets", [])),
            duration_note=note)
        with open(os.path.join(out, "prompts", f"{sid}.md"), "w") as f:
            f.write(prompt)
        manifest_shots.append({
            "id": sid, "camera": s.get("camera"),
            "prompt": f"prompts/{sid}.md",
            "references": {aid: ref_by_asset.get(aid, []) for aid in s.get("assets", [])},
        })

    manifest = {"chapter": a.chapter, "id": ch,
                "frames": frames_copied, "references": refs_copied,
                "shots": manifest_shots}
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print(f"handoff {out}: {len(frames_copied)} frames, {len(refs_copied)} references, "
          f"{len(manifest_shots)} prompts")


if __name__ == "__main__":
    main()
