# chapters/

One folder per chapter, zero-padded: `chapters/001/`, `chapters/1052/`.

Create one with:

```bash
python3 .opencode/skills/onepiece-pipeline/scripts/scaffold_chapter.py 1
```

Chapters are `.cbz` files in `../manga/` (`One Piece - Chapter 1126.cbz`, etc.).
Run `/chapter 1126` — intake unpacks it to `source/pages/` automatically.
Layout: `source/pages/` (PNGs from the .cbz), `reading/`, `references/`,
`meshes_in/` (your messy meshes), `rigged/`, `scenes/`, `scripts/`
(chapter-specific Blender scripts), `renders/low/`, `handoff/`.
State: `manifest.json`.
