---
name: onepiece-rigging
description: Rig the user's messy meshes for the One Piece pipeline in local Blender. Use when meshes_in/ has new files. Wraps blender-character-rigging (Rigify) with the pipeline's audit, bind, check, and stress-pose gates.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Rigging messy meshes

Inputs: `chapters/NNN/meshes_in/<asset>_messy.{blend,obj,fbx,glb}`.
Outputs: `chapters/NNN/rigged/<asset>_rigged.blend`. Run everything
locally through `onepiece-blender-host` (or `run_in_blender.py` directly).

## Pick the metarig

| Mesh | Metarig (`rigify_build --add`) |
|---|---|
| Person / humanoid | `basic_human` (use `human` only if a face rig is wanted) |
| Quadruped (dog, horse-like) | `basic_quadruped`, `horse`, `wolf`, `cat` |
| Bird | `bird` |
| Shark / fish-like | `shark` |
| Prop / ship / vehicle | No Rigify — parent to a simple `root` + a few bones, or leave rigid |

## Sequence (per mesh, on copies, local paths)

```bash
# 1. Audit, fix scale only
run -- --blend chapters/001/meshes_in/char_luffy_messy.blend \
  --tool scene_audit -- --objects char_luffy
run -- --blend chapters/001/meshes_in/char_luffy_messy.blend \
  --tool scene_audit -- --objects char_luffy --fix scale \
  --save chapters/001/rigged/char_luffy_audit.blend

# 2. Metarig + generate (fit is height/center only — place joints yourself)
run -- --blend ..._audit.blend --tool rigify_build -- \
  --add basic_human --fit char_luffy --save ..._metarig.blend
# place joints inside the volume, elbows/knees slightly bent -> save fitted.blend
run -- --blend ..._fitted.blend --tool rigify_build -- \
  --metarig META_char_luffy --generate --save ..._control.blend

# 3. Bind + check + stress
run -- --blend ..._control.blend --tool bind_mesh -- \
  --armature RIG_char_luffy --meshes char_luffy --save ..._skinned.blend
run -- --blend ..._skinned.blend --tool rig_check --require-pass -- \
  --armature RIG_char_luffy --meshes char_luffy --profile game
run -- --blend ..._skinned.blend --tool stress_poses -- \
  --armature RIG_char_luffy --save ..._stress.blend
```

Use the actual `rig` name returned by `rigify_build`. See
`blender-character-rigging` for joint placement and weight repair.

## Rules

- The messy mesh is the user's art. Do not retopologize, clean, or re-sculpt
  it. Separate clothing / hair / hats: bind them too, but flag parts that
  need masks or separate handling instead of merging everything.
- `rig_check --require-pass` (exit 3 = failed gate) and a looked-at stress
  render are required before moving to the scene stage.
- Keep the metarig in the saved file. Rest pose A or T, feet on the ground
  plane, origin at the feet.
- Non-`.blend` inputs: import locally first (`_bpyx.import_asset`
  via a small `-P` script, or `run_in_blender.py` with an import script),
  then follow the same sequence.
