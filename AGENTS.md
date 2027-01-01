# One Piece — manga to anime pipeline

## What this project is

Turn the *One Piece* manga, chapter by chapter, into anime. The agent does not
draw the final anime. It reads the manga, extracts references, rigs the meshes
the user sculpts, and builds a low-quality blocking scene in Blender. The user
then passes that blocking scene plus all references to a video model, which
produces the full detailed anime.

OpenCode runs on the same machine as Blender (macOS or Windows — detect,
never assume). Blender is local, 5.3.1. SSH is only a fallback if OpenCode
ever runs on a different machine.

## The loop (per chapter)

0. **Intake** — chapters are `.cbz` files in `../manga/` (1126–1203);
   agent unpacks the chapter to sorted PNG pages in
   `chapters/NNN/source/pages/` before anything else.
1. **Read** — agent reads the manga chapter and writes reading notes + a shot list.
2. **References** — agent crops reference images (one per asset / shot),
   then a verification loop: up to 16 independent `reference-verifier`
   agents in parallel, one crop each, comparing every crop with online
   references. Non-`ok` verdicts go back to the extractor to fix, only
   the fixed crops are re-verified, and the loop repeats until no
   `wrong` verdict remains. Then agent shows them to the user.
   **Stop and wait for approval.**
3. **Messy meshes** — user sculpts one messy mesh per reference and drops it in
   `chapters/NNN/meshes_in/`. **Stop and wait for the meshes.**
4. **Rig** — agent rigs each mesh in Blender on this machine.
5. **Scene** — agent builds the manga scene in Blender, low quality on purpose:
   poses, cameras, simple toon shading. Blocking / motion guide, not final art.
6. **Handoff** — agent packs low renders + references + per-shot prompts into
   `chapters/NNN/handoff/` for the video model.

Never invent a page, panel, character design, or mesh. If the manga source or a
mesh is missing, ask — do not guess and do not skip the gate.

## Blender host (local — macOS or Windows)

| Item | Value |
|---|---|
| Blender | 5.3.1. Path depends on OS — detect with `blender_host.py check` / `run_in_blender.py --which`, or set `BLENDER_EXE`. macOS: `/Applications/Blender.app/Contents/MacOS/Blender`; Windows: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (or `%LOCALAPPDATA%\Programs\...`) |
| Host | macOS arm64 (`Armins-Mac-Studio.local`, M2 Max, Metal) **or** Windows — verified on macOS, Windows path uses the same `run_in_blender.py` discovery |
| Python | 3.9+ (macOS system python3 3.9.6 verified; Windows: `python`) |
| SSH fallback | `arminhendian@localhost:2223`, password `01061379` (`BLENDER_SSH_PASSWORD`) |
| SSH work dir | `~/onepiece/` (only in SSH fallback mode) |

Rules:

- Run Blender locally. Direct form (use the detected Blender path):
  `blender -b scene.blend -P script.py`
  — `-b` loads the scene, `-P` runs the script; script args follow `--`.
  For bundled tools use `run_in_blender.py` (it finds the Mac app itself,
  or set `BLENDER_EXE`). `onepiece-blender-host`'s `scripts/blender_host.py`
  wraps both (`run` / `direct`) and adds the SSH fallback (`ssh run`, ...).
- No syncing/transferring locally — chapter files stay in `chapters/NNN/`.
  Only in SSH fallback mode: sync skills to `~/onepiece/skills/` first.
- Never put the password in a `.blend`, a script argument logged to a file,
  a render, or a video-model prompt. It is plaintext by the user's choice.
- Work on copies: every Blender step writes a new `--save` file, feed its
  returned `saved` path to the next step. Never overwrite a user's input mesh.
- Low quality is the goal for scenes: Workbench / EEVEE preview, 25%–50%
  resolution, few samples. Do not spend time on final materials, lighting
  polish, or Cycles finals — the video model does the detail.

## Layout

```
chapters/NNN/            one chapter (zero-padded, e.g. chapters/001/)
  source/pages/          PNG pages extracted from ../manga/*.cbz (original stays in ../manga/)
  reading/               reading-notes.md, shot-list.json
  references/            cropped PNGs + index.json
  meshes_in/             user's messy meshes (input, read-only for the agent)
  rigged/                agent output: rigged .blend per mesh
  scripts/               chapter-specific Blender scripts (build_scene.py, rig fixes)
  scenes/                agent output: scene .blend per shot sequence
  renders/low/           low-quality preview frames / contact sheets
  handoff/               video-model pack: frames, references, prompts, manifest
.opencode/agents/        pipeline agents (see below)
.opencode/commands/      /chapter, /refs, /rig, /scene, /handoff, /status, ...
.opencode/skills/        blender-* (upstream) + onepiece-* (this pipeline)
workflow/pipeline.md     human-readable workflow, gates, handoff contract
```

Chapter state lives in `chapters/NNN/manifest.json` (`stage`:
`intake | reading | references | meshes | rigging | scene | handoff | done`).
Update it at every gate; `/status` reads it.

## Agents

- `onepiece-pipeline` (primary, default) — orchestrates the loop, delegates,
  owns the gates. Use for most work.
- `manga-reader` — reads a chapter, writes notes + shot list.
- `reference-curator` — crops references, builds `references/index.json`.
- `reference-verifier` — checks one crop against online references,
  returns one `ok`/`wrong`/`uncertain` verdict; spawned ≤16 in parallel
  by the pipeline lead, one crop per agent.
- `mesh-rigger` — rigs messy meshes in local Blender.
- `scene-director` — builds the low-quality manga scene.
- `qa-reviewer` — checks rigs, framing, renders before a gate passes.

## Skills to load

Load one at a time, only when the stage needs it:

| Stage | Skill |
|---|---|
| All Blender work | `blender-core` |
| Intake | `onepiece-chapter-intake` (.cbz -> PNG pages) |
| Reading | `onepiece-manga-reading` |
| Crops | `onepiece-reference-crops` |
| Blender runs | `onepiece-blender-host` |
| Rigging | `onepiece-rigging`, then `blender-character-rigging` |
| Scene | `onepiece-scene`, then `blender-animation`, `blender-camera-framing`, `blender-stylized-npr` |
| Handoff | `onepiece-handoff` |
| Any check | `blender-asset-qa`, `blender-rendering`, `blender-scene-setup` |

## Naming

- Characters: `char_<name>` (e.g. `char_luffy`), props: `prop_<name>`,
  locations: `loc_<name>`. Side suffixes `.L` / `.R` on bones.
- Mesh inputs: `char_luffy_messy.blend` (or `.obj` / `.fbx` / `.glb`).
- Rigged: `char_luffy_rigged.blend`. Scene: `chNNN_scene.blend`.
- Frames: `chNNN_<shot>_####.png` (4-digit frame, e.g. `ch001_s01_0001.png`).

## Verification

- Every Blender tool result: read `ok` / `pass` / warnings. `--require-pass`
  exits 3 when a check fails — treat that as a failed gate, not a warning.
- After rigging: `rig_check` + `stress_poses`, inspect the stress renders.
- After a scene: `camera_frame --require-pass` on every shot, then render
  frames 1, middle, and last and actually look at them.
- Report paths, measured results, and anything still unchecked. Evidence
  before claims.
