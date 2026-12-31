---
name: onepiece-manga-reading
description: Read one One Piece manga chapter and turn it into reading notes and a shot list for animation. Use at the start of a chapter, before any reference cropping or Blender work.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Reading a chapter

Input: `chapters/NNN/source/pages/page-*.png` (produced first by
`onepiece-chapter-intake` from the chapter .cbz in ../manga/; read in numeric order).
Output:

- `chapters/NNN/reading/reading-notes.md`
- `chapters/NNN/reading/shot-list.json`

Templates: `references/shot-list-template.json`,
`references/reading-notes-template.md`.

## How to read

1. List `source/pages/page-*.png` first and confirm the count. If `pages/`
   is missing, run `onepiece-chapter-intake` — never read from memory.
2. Go page by page, panel by panel. For each panel note: page, characters
   present, pose/action, framing (wide / medium / close-up / POV), location,
   key props, and what changes versus the previous panel.
3. Group panels into shots: one continuous camera/action beat. A shot ends
   when the framing or the action clearly cuts. Keep shots short; the video
   model works better on beats than on whole pages.
4. Collect assets separately from shots: every character, prop, and location
   that will need a mesh or a reference crop, with the best (clearest,
   most frontal) panel as its reference.

## Shot-list rules

- Every shot cites `source_page` and `panel` (e.g. `"p12, panel 3"`).
- `camera` is a framing suggestion from the manga panel, not a Blender
  decision: `wide | medium | close_up | extreme_close_up | over_shoulder |
  pov | aerial | tracking`.
- `blocking` describes poses in plain words ("Luffy crouched, fists up,
  facing camera-right"). The scene-director turns this into keys.
- Do not transcribe dialogue unless it carries the beat; keep it short.
- Unknowns go in `notes` / `uncertain: true` — e.g. a face never shown.
  Do not invent designs to fill gaps.

After writing both files, advance the manifest to `reading` and hand over
to `reference-curator`.
