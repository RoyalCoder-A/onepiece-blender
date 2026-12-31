---
name: onepiece-scene
description: Build the low-quality blocking manga scene in Blender from a shot list and rigged meshes. Use after rigging, before handoff. Covers pose blocking, one camera per shot, light toon shading, framing checks, and low previews.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Low-quality manga scene

Inputs: `chapters/NNN/reading/shot-list.json` +
`chapters/NNN/rigged/*_rigged.blend`. Outputs:
`chapters/NNN/scenes/chNNN_scene.blend` and
`chapters/NNN/renders/low/chNNN_<shot>_####.png`.

Local Blender only (macOS or Windows — detect, see `onepiece-blender-host`).
Use `blender-animation`, `blender-camera-framing`, `blender-stylized-npr`
for the actual tools.

## Build sequence

1. New empty scene. Set low quality first:

   ```bash
   blender_host.py direct -- -b chapters/001/scenes/ch001_scene.blend \
     -P .opencode/skills/onepiece-scene/scripts/low_quality.py -- \
     --engine BLENDER_WORKBENCH --percent 25 --fps 24 --start 1 --end 96
   ```

   (Use `BLENDER_EEVEE` when the toon look needs a real render.)
2. Append/link each rigged file into the scene (never edit the rigged
   input). Keep one collection per shot's cast.
3. Block poses from each shot's `blocking` text: main poses keyed first,
   then breakdowns. Feet planted, characters on the ground plane.
4. One camera per shot. Fit with `camera_frame --create ... --activate`,
   then verify every shot with `camera_frame --require-pass`.
5. Toon readability only: `toon_setup --bands 2 --rim 0.3`, flat/simple
   ground + key props where the space needs to read. No final materials.
6. Render previews with `render_batch` (preview preset, 25%–50%):
   frame 1, middle, and last per shot. Look at them before reporting.

## Where chapter scripts live

Chapter-specific scripts go in `chapters/NNN/scripts/`
(e.g. `build_scene.py`, pose-key scripts, one-off rig fixes) so each
chapter's scripts stay with its data. Shared, reusable tools stay in
`.opencode/skills/*/scripts/`.

## Rules

- Low quality is the deliverable. Composition, pose, camera, and timing
  carry the shot; the video model adds detail. Do not polish.
- If a rigged mesh is missing, stop and say so — do not substitute a
  primitive or another character.
- Frame range and fps come from the shot list's `duration_hint_s`
  (24 fps: frames = seconds x 24). Keep shots separate; a cut is a new
  camera, not a jump in one camera's keys.
