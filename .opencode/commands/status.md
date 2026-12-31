---
description: Show pipeline stage for a chapter (or all chapters).
agent: onepiece-pipeline
---

Report the stage from `chapters/$1/manifest.json` (or scan all
`chapters/*/manifest.json` if $1 is empty): stage, shots, assets, and what
the next gate needs (.cbz unpacked? references approved? meshes in
`meshes_in/`? rig check passed? scene previewed?). Do not change files.
