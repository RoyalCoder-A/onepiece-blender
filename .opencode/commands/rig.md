---
description: Rig the messy meshes in chapters/NNN/meshes_in/ on the local Blender host.
agent: mesh-rigger
---

Rig chapter $1: every mesh in `chapters/$1/meshes_in/` (or only $2 if given).
Use the `onepiece-rigging` and `blender-character-rigging` skills. Require
`rig_check --require-pass` and a looked-at `stress_poses` result before
saving to `chapters/$1/rigged/`. Report rig name, bone count, and issues.
