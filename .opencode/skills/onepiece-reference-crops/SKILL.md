---
name: onepiece-reference-crops
description: Crop reference images from manga pages, one per asset or shot, for the user to mesh from. Use after reading a chapter, before any meshes exist. Writes chapters/NNN/references/*.png and index.json.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.2.0"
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
5. After cropping, run the post-extraction verification loop below.
   Do not present the gate until it finishes. The extractor's own
   web-first check is not enough — a second, independent pass catches
   the mis-IDs the first pass makes (ch1126: "Brook" was Usopp,
   "Nami" was Bonney, "Kuzan" was Garp, and one crop was actually Kuma).

## Crop rule

- Tight around the subject, plus ~8% margin on each side. Include enough
  context to read the pose (whole body where the panel shows it).
- One file per asset. Prefer the most frontal / clearest panel. If only a
  back view exists, crop it and mark `"view": "back"` — do not fake a front.
- Preserve the source resolution; never upscale. PNG output.
- Name: `<asset_id>[_view].png`, e.g. `char_luffy.png`,
  `char_luffy_back.png`, `prop_...`, `loc_...`. Shot-only references
  (no mesh needed) use `shot_s01.png`.

## Re-identification rule (a crop that turns out to be someone else)

A mis-ID is not fixed by renaming alone. When a crop is re-identified
(e.g. ch1126: p3 panel 5 labelled `char_nami` is actually Bonney —
golden anti-eyebrow; p4 panel 5 labelled `char_chopper` is actually
Kuma), the fixer must:

1. Rename the crop to the correct character, keeping its page/panel/box
   — it becomes a second view if that character already has a crop.
2. **Check the plan still has the old asset.** If `shot-list.json`
   shots/assets still need the old character, find a different panel
   in the same chapter for it and crop that as the old asset (Nami =
   p3 panel 4 barrel-holder). Never leave a needed asset with no crop,
   and never drop an asset just because one of its panels was wrong.
3. Update `shot-list.json` to match: the shot for the re-identified
   panel gets the new asset; shots that need the old asset keep it
   (now pointing at the new panel); update `assets[]` best_reference
   for both. A rename with no plan update is an incomplete fix.
4. If no second panel for the old asset exists in the chapter, keep
   the old asset marked `uncertain` / missing and report it — do not
   invent a panel, and do not silently reuse the re-identified crop
   under both names.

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

## Post-extraction verification loop

Runs after every extraction (first pass and every re-crop), owned by the
pipeline lead. The extractor does not verify its own crops — an
independent `reference-verifier` does, one crop at a time.

1. **Verify in parallel, max 16 agents.** Spawn up to 16
   `reference-verifier` subagents at once, **one reference per agent**
   (chunk the list: 16 + 16 + …). Wait for the whole batch, then start
   the next. Never spawn more than 16 concurrently, never give one
   agent two crops. Each verifier is read-only: it opens the crop PNG
   and its `index.json` entry, re-searches the web, and returns exactly
   one JSON verdict (`ok` / `wrong` / `uncertain`, claimed vs. actual,
   evidence URLs, features matched/mismatched, actionable fix — see
   `references/verification-template.json`).
2. **Merge, don't overwrite.** The lead merges verdicts by asset into
   `chapters/NNN/references/verification.json` (previous rounds move
   into `history`), updating only the assets just checked. Verifiers
   write no files, so parallel agents never race on `index.json`.
3. **Fix round.** If any verdict is not `ok`, send back to
   `reference-curator` with **only the flagged notes** — asset, current
   page/panel, claimed vs. actual, evidence, and the verifier's fix.
   The curator fixes only those (re-crop via the script, rename, split
   a two-figure crop, or drop a duplicate) and updates `index.json`.
   It does not re-extract the crops already verified `ok`. A rename
   follows the re-identification rule above: cover the old asset from
   another panel and update `shot-list.json`, or the fix is incomplete.
4. **Coverage check.** Before re-verifying, confirm every
   `shot-list.json` asset still has at least one reference in
   `index.json`, and every reference is used by at least one shot (or
   is a deliberate second view). A rename that orphans an asset, or a
   new crop whose asset no shot uses, goes back to the curator before
   any verifier is spawned.
5. **Re-verify only what changed.** Spawn verifiers (again, max 16 in
   parallel, one per crop) for just the fixed/renamed assets. Merge
   into `verification.json` as the next round.
6. **Loop until clean.** Repeat 3–5 until no verdict is `wrong`.
   `uncertain` may remain only when no clearer panel exists in the
   chapter — flag those to the user at the gate instead of looping
   forever. If the same asset fails twice with the same fix, stop and
   escalate to the user rather than thrashing.

The loop is complete when `verification.json` has `status: "all_ok"`
and zero `wrong` verdicts. Only then present the gate.

## Gate

Present every crop to the user with: asset id, source page/panel, view,
verification status, and what to mesh from it. Then stop. The user
sculpts the messy meshes — this stage ends at approval. If the user
asks for a re-crop, re-run the script, then run the verification loop
again on the changed crops; do not hand-edit PNGs.
