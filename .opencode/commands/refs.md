---
description: Re-crop or review references for a chapter, verify them in parallel, and show them for approval.
agent: onepiece-pipeline
---

For chapter $1:

1. (Re-)crop references from `chapters/$1/source/pages/` using
   `chapters/$1/reading/shot-list.json` via `reference-curator` and the
   `onepiece-reference-crops` skill.
2. Run the verification loop: spawn up to 16 `reference-verifier`
   subagents in parallel, one crop per agent, comparing each crop with
   online references. Merge verdicts into
   `chapters/$1/references/verification.json`, send only non-`ok`
   verdicts back to `reference-curator` to fix, and re-verify only the
   fixed crops. Repeat until no `wrong` verdict remains.
3. Show every crop with asset id, source page/panel, view, and
   verification status. Stop after showing them — the user meshes from
   these.
