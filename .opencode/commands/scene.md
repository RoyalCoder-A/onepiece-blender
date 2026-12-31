---
description: Build the low-quality blocking scene for a chapter from its shot list and rigged meshes.
agent: scene-director
---

Build the scene for chapter $1 using the `onepiece-scene` skill, shot list
in `chapters/$1/reading/shot-list.json`, and rigged meshes in
`chapters/$1/rigged/`. Low quality only: blocking poses, one camera per
shot, light toon shading, 25%-50% previews in `chapters/$1/renders/low/`.
Verify every shot with `camera_frame --require-pass` and look at frames
1, middle, and last.
