---
description: Start a chapter: scaffold, unpack its .cbz from ../manga/ to PNG pages, read it, crop references. Stops at reference approval.
agent: onepiece-pipeline
---

Start chapter $1 (archive: $2, default `../manga/One Piece - Chapter $1.cbz`).

1. Scaffold with the `onepiece-pipeline` skill if `chapters/$1/` does not exist.
2. Unpack with `onepiece-chapter-intake` (`--archive $2` if given): .cbz -> sorted `source/pages/*.png`.
4. Delegate reading to `manga-reader`, then references to `reference-curator`.
5. Show the cropped references and stop for approval. Do not mesh, rig, or render yet.
