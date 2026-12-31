---
description: Verify local Blender (macOS or Windows) and the skill tools.
agent: onepiece-pipeline
---

Verify the Blender host:

```bash
python3 .opencode/skills/onepiece-blender-host/scripts/blender_host.py check
python3 .opencode/skills/blender-core/scripts/run_in_blender.py --which
python3 .opencode/skills/blender-core/scripts/run_in_blender.py --list
```

Report the detected OS, Blender version and path, and whether Rigify is
available (`env_report`). If Blender is not found locally, try the SSH
fallback: `blender_host.py ssh check`.
