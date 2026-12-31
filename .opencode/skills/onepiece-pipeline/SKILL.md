---
name: onepiece-pipeline
description: Chapter state and gates for the One Piece manga-to-anime pipeline. Use to scaffold a chapter, advance its stage, or find out where a chapter stands before delegating to manga-reader, reference-curator, mesh-rigger, or scene-director.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Pipeline state

One folder per chapter, zero-padded: `chapters/001/`. State is
`chapters/NNN/manifest.json`. Stages in order:

`intake -> reading -> references -> meshes -> rigging -> scene -> handoff -> done`

## Scaffold a chapter

```bash
python3 .opencode/skills/onepiece-pipeline/scripts/scaffold_chapter.py 1
python3 .opencode/skills/onepiece-pipeline/scripts/scaffold_chapter.py 1052 --title "Some Title"
```

Creates the folder layout (see `AGENTS.md`) and a manifest at `intake`.
Never scaffold over an existing chapter; the script refuses.

## Rules

- Manga source is `../manga/One Piece - Chapter NNNN.cbz` (1126–1203).
  Unpack first with `onepiece-chapter-intake` -> `source/pages/*.png`.
  Never copy or edit the original .cbz.
- Advance `stage` only when the gate evidence exists: reading notes + shot
  list, approved references, meshes present, `rig_check` passed, scene
  framed + previewed. The `onepiece-pipeline` agent owns this.
- `/status` reads manifests; the scaffold script is the only writer that
  creates one. Update `stage` / `updated` by hand (or via the agent) after
  each gate — keep it truthful, it is the handoff to the next session.
