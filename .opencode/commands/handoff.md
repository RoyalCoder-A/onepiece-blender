---
description: Pack a chapter (frames + references + prompts) for the video model.
agent: onepiece-pipeline
---

Pack chapter $1 for the video model with the `onepiece-handoff` skill:

```bash
python3 .opencode/skills/onepiece-handoff/scripts/pack_handoff.py $1
```

Check every shot has frames and a prompt and every asset has a reference,
then report the `chapters/$1/handoff/` contents. Update the manifest stage.
