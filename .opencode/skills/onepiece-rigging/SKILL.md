---
name: onepiece-rigging
description: Rig messy and generated (Pixal3D/Hermes) meshes for the One Piece pipeline in local Blender. Use when meshes_in/ has new files. Wraps blender-character-rigging (Rigify) with the pipeline's audit, retopo, bind, check, and stress-pose gates.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Rigging messy and generated meshes

Inputs: `chapters/NNN/meshes_in/<asset>_messy.{blend,obj,fbx,glb}` (the
user's hand-sculpted meshes) or `<asset>_pixal.{glb,blend}` /
`<asset>_generated.*` (Pixal3D via Hermes). Tell them apart by name, or
by mesh: a generated mesh is a single dense triangle-only mesh.
Outputs: `chapters/NNN/rigged/<asset>_rigged.blend`. Run everything
locally through `onepiece-blender-host` (or `run_in_blender.py` directly).
Generated meshes also load `blender-retopology-uv` and
`blender-texture-baking` for step 1.5.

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

# 1.5 Generated meshes only (Pixal3D / Hermes): retopologize before rigging.
# Hand-sculpted messy meshes skip this step — see Rules. Generated meshes
# are dense, triangle-only, and fused; rigging them directly gives no edge
# loops at shoulders/elbows/knees and uneven weights. Separate hair,
# clothing and props first (see Rules), then:
run -- --blend ..._audit.blend --tool auto_retopo -- \
  --objects char_luffy --method quadriflow --tris 20000 \
  --save ..._retopo.blend
# auto_retopo reports uvs_kept=false for quadriflow and drops shape keys:
# the low copy (<object>_low) has no usable UVs. Unwrap it, then bake
# basecolor/normal/AO from the hidden high-poly source onto it, and rig
# the low copy only.
run -- --blend ..._retopo.blend --tool uv_pack -- \
  --objects char_luffy_low --method smart --res 2048 --save ..._uv.blend
run -- --blend ..._uv.blend --tool bake_maps -- \
  --low char_luffy_low --high char_luffy \
  --maps basecolor normal ao --res 2048 --margin-px 16 \
  --out //textures --save ..._baked.blend
# Inspect the low copy in wireframe and in stress poses before continuing:
# Quadriflow can fuse fingers, thin walls and small props. Fix those
# manually; do not rig a low copy whose silhouette differs from the source.

# 2. Metarig + generate (fit is height/center only — place joints yourself)
# Use the retopo/baked file for generated meshes, the audit file otherwise.
run -- --blend ..._baked.blend --tool rigify_build -- \
  --add basic_human --fit char_luffy --save ..._metarig.blend
# place joints inside the volume, elbows/knees slightly bent -> save fitted.blend
run -- --blend ..._fitted.blend --tool rigify_build -- \
  --metarig META_char_luffy --generate --save ..._control.blend

# 3. Bind + check + stress
# Generated meshes: bind the low copy (char_luffy_low), not the high-poly
# source. Hand-sculpted meshes: bind the mesh as audited.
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
  it without approval. Generated (Pixal3D/Hermes) meshes are the opposite:
  always retopologize them in step 1.5 — the input is a high-poly source
  for baking, not the mesh to rig. Keep the high-poly source in the saved
  file (hidden) so the bake can be redone.
- Separate clothing / hair / hats / props before retopologizing a generated
  mesh, and bind them too — Quadriflow's voxel remesh fuses thin parts
  (fingers, hats, weapons) if they stay joined to the body. Flag parts
  that need masks or separate handling instead of merging everything.
- Never rig a generated mesh straight from `meshes_in/` without checking
  `uvs_kept` / `tris_after` from `auto_retopo` and looking at a wireframe
  + stress render of the low copy. A retopo that lost the silhouette is
  worse than rigging the triangles.
- `rig_check --require-pass` (exit 3 = failed gate) and a looked-at stress
  render are required before moving to the scene stage.
- Keep the metarig in the saved file. Rest pose A or T, feet on the ground
  plane, origin at the feet.
- Non-`.blend` inputs: import locally first (`_bpyx.import_asset`
  via a small `-P` script, or `run_in_blender.py` with an import script),
  then follow the same sequence.
