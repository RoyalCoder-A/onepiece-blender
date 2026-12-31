# One Piece — manga to anime

Chapter by chapter: .cbz (../manga/) -> PNG pages -> reading -> references -> messy
meshes (you) -> rigs -> low-quality Blender scene -> video model -> anime.

Start with `/chapter 1126` in OpenCode (chapters 1126–1203 in `../manga/`). The agent
unpacks the .cbz, reads the chapter, crops references, and stops for your
approval. You sculpt a messy mesh per reference into
`chapters/001/meshes_in/`, then `/rig 1`, `/scene 1`, `/handoff 1`.

Rules and host details: `AGENTS.md`. Human workflow: `workflow/pipeline.md`.
Blender runs locally (macOS or Windows, 5.3.1) — `blender -b scene.blend -P script.py`.
