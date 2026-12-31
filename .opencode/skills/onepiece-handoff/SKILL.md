---
name: onepiece-handoff
description: Pack a chapter for the video model: low renders, reference crops, and per-shot prompts into chapters/NNN/handoff/. Use after the scene stage passes QA.
license: MIT
metadata:
  author: onepiece-pipeline
  version: "1.0.0"
---

# Video-model handoff

The user takes `chapters/NNN/handoff/` to a video model. The pack must be
self-contained: every shot's blocking frames, every asset's reference crop,
and a prompt that says what to animate and what to keep.

```bash
python3 .opencode/skills/onepiece-handoff/scripts/pack_handoff.py 1
```

This reads `reading/shot-list.json` and `references/index.json`, copies
`renders/low/` and `references/` into `handoff/`, and writes:

- `handoff/manifest.json` — chapter, shots, frames, references per shot
- `handoff/prompts/<shot>.md` — one prompt per shot (template:
  `references/prompt-template.md`)

Prompt rules: describe the blocking frame as the first frame / motion
guide, name the characters and their appearance from the references, state
camera movement only if the shot needs it, and say "keep character designs
consistent with the reference images". Do not describe final colors or
lighting the model should invent beyond the manga panel.

After packing, run `qa-reviewer` (or check yourself): every shot in the
shot list has frames + a prompt, every asset in a shot has a reference.
Advance the manifest to `handoff` (then `done` once the user confirms the
video-model result).
