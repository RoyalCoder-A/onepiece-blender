---
name: onepiece-blender-host
description: Run Blender 5.3.1 directly on this machine (macOS or Windows, local, no SSH). Use for every Blender job in this project. Covers the direct -b/-P form, run_in_blender.py, and an SSH fallback to arminhendian@localhost:2223.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "2.0.0"
---

# Blender host — local (macOS or Windows)

OpenCode runs on the same machine as Blender. The OS is not fixed:
detect it (`blender_host.py check`, `run_in_blender.py --which`) instead
of assuming macOS. Blender is local; there is no syncing or transferring
of chapter files. See `references/host-layout.md`.

```bash
# From the repo root
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py check
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py run -- --list
```

## Direct form (primary)

The canonical call:

```bash
blender -b scene.blend -P script.py   # use the detected Blender path
```

`-b` loads a scene, `-P` runs a Python script; script arguments follow `--`.
Use it for one-off / custom scripts:

```bash
# via the wrapper (sets BLENDER_EXE, runs locally)
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py direct -- \
  -b chapters/001/scenes/ch001_scene.blend \
  -P chapters/001/build_scene.py -- --shot s01
```

Or call Blender directly in the shell when the paths are obvious.

## Skill tools via run_in_blender.py

```bash
python3 .opencode/skills/blender-core/scripts/run_in_blender.py \
  --blend chapters/001/rigged/char_luffy_rigged.blend \
  --tool rig_check --require-pass -- --armature RIG_char_luffy --meshes char_luffy
```

`run_in_blender.py` already discovers Blender on macOS, Windows (Program
Files / LOCALAPPDATA), WSL, and Linux, but set `BLENDER_EXE` explicitly
when in doubt — the wrapper's `run` mode does. Paths are local repo paths. Each call is one Blender process;
feed the returned `saved` path to the next call.

## SSH fallback (only if OpenCode is not on the Mac)

```bash
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py ssh check
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py ssh sync-skills
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py ssh run -- --list
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py ssh direct -- -b ~/onepiece/scene.blend -P ~/onepiece/script.py
```

SSH: `arminhendian@localhost:2223`, password `01061379`
(`BLENDER_SSH_PASSWORD`). In SSH mode only, sync skills to `~/onepiece/`
first and use remote paths. Password auth uses `pexpect` (no `sshpass`).

## Rules

- Low quality: Workbench/EEVEE previews at 25%–50% for scenes. No Cycles
  finals unless the user asks.
- Never put the SSH password in a `.blend`, log file, or video-model prompt.
- Work on copies: every Blender step writes a new `--save` file. Never
  overwrite a `meshes_in/` input.
