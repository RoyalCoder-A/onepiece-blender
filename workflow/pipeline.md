# One Piece anime pipeline

Manga chapter (.cbz in ../manga/) -> reading -> references -> messy meshes (you) ->
rigs -> low-quality Blender scene -> video model -> anime.

The agent never draws the final anime. It reads, extracts, rigs, and
blocks. You sculpt messy meshes and feed the result to a video model.

## Stages and gates

| # | Stage | Who | Output | Gate |
|---|---|---|---|---|
| 0 | Intake | agent | `source/pages/page-*.png` | .cbz unpacked, page count confirmed |
| 1 | Reading | agent (`manga-reader`) | `reading/reading-notes.md`, `reading/shot-list.json` | every shot cites page/panel |
| 2 | References | agent (`reference-curator`, then `reference-verifier` ×N) | `references/*.png`, `references/index.json`, `references/verification.json` | verification loop clean (no `wrong` verdicts), then **you approve the crops** |
| 3 | Messy meshes | **you** | `meshes_in/<asset>_messy.{blend,obj,fbx,glb}` | one mesh per reference |
| 4 | Rigging | agent (`mesh-rigger`) | `rigged/<asset>_rigged.blend` | `rig_check --require-pass` + stress poses looked at |
| 5 | Scene | agent (`scene-director`) | `scenes/chNNN_scene.blend`, `renders/low/*.png` | `camera_frame --require-pass` per shot, frames 1/middle/last looked at |
| 6 | Handoff | agent | `handoff/` (frames, references, prompts, manifest) | every shot has frames + prompt + references |

State: `chapters/NNN/manifest.json` (`stage` field). `/status` shows it.
All chapter data and chapter-specific scripts live under `chapters/NNN/`
(`scripts/` for build/pose scripts); shared tools live in `.opencode/skills/`.

## Commands

```
/chapter 1126                     scaffold + unpack ../manga/*.cbz + read + references
/refs 1                            re-crop / review references
/rig 1                             rig all meshes_in
/scene 1                           build low-quality scene
/handoff 1                         pack for the video model
/status 1                          where is this chapter?
/blender-check                     verify local Blender (macOS or Windows)
```

## Blender host

Local on the same machine as OpenCode — macOS or Windows, detected, not
assumed. Blender 5.3.1:

```bash
blender -b scene.blend -P script.py     # direct form, detected path
python3 .opencode/skills/blender-core/scripts/run_in_blender.py --blend scene.blend --tool rig_check -- ...
```

SSH fallback (only if OpenCode is elsewhere): `arminhendian@localhost:2223`,
password `01061379` — see `onepiece-blender-host`.

## Handoff contract

`handoff/` is self-contained for the video model:

- `frames/` — low-quality blocking frames (motion guide / first frames)
- `references/` — the approved reference crops
- `prompts/<shot>.md` — camera, blocking, action, assets, duration
- `manifest.json` — which frames/references belong to which shot

## Quality rule

Scenes are low quality on purpose: Workbench/EEVEE, 25%–50%, 2-band toon,
flat ground. Composition, poses, camera, and timing are the deliverable.
The video model adds detail — do not polish materials or lights.
