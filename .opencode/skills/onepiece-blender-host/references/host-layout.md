# Blender host — local (macOS or Windows)

| Item | Value |
|---|---|
| Machine | macOS arm64 (`Armins-Mac-Studio.local`, M2 Max, 32 GB) **or** Windows — detect, do not assume |
| Blender | 5.3.1. macOS: `/Applications/Blender.app/Contents/MacOS/Blender`; Windows: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` or `%LOCALAPPDATA%\Programs\...`. `run_in_blender.py` finds both |
| GPU | M2 Max Metal (macOS, verified) — EEVEE/Workbench/Cycles |
| Python | 3.9+ (`python3` on macOS/Linux, `python` on Windows) |
| Rigify | available in factory startup (verified on macOS) |
| SSH fallback | `pexpect` on Unix; on Windows use key auth or `pexpect` via `python` |

## Local layout

OpenCode runs in the repo on the Blender machine. Chapter files stay in
`chapters/NNN/`; no sync or transfer step. Run:

```bash
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py check
python3 .opencode/skills/blender-core/scripts/run_in_blender.py --list
blender -b scene.blend -P script.py   # detected path
```

## SSH fallback layout

Only when OpenCode is not on the Mac: `arminhendian@localhost:2223`,
password `01061379` (`BLENDER_SSH_PASSWORD`). Remote work dir
`~/onepiece/` (skills synced there by `blender_host.py ssh sync-skills`).
