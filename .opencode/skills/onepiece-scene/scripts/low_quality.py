#!/usr/bin/env python3
"""Set a scene to low-quality blocking-preview settings (bpy script).

Usage (direct form):
  blender -b scene.blend -P low_quality.py -- --engine BLENDER_WORKBENCH \
      --percent 25 --fps 24 --start 1 --end 96
Prints one @@JSON@@ line. Does not save; use --save to write a copy.
"""
import argparse
import json
import os
import sys

import bpy

MARK = "@@JSON@@"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--engine", default="BLENDER_WORKBENCH",
                   choices=["BLENDER_WORKBENCH", "BLENDER_EEVEE", "CYCLES"])
    p.add_argument("--percent", type=int, default=25)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=96)
    p.add_argument("--save", default=None)
    a = p.parse_args(argv)

    scene = bpy.context.scene
    scene.render.engine = a.engine
    scene.render.resolution_percentage = max(10, min(100, a.percent))
    scene.render.fps = a.fps
    scene.render.fps_base = 1.0
    scene.frame_start, scene.frame_end = a.start, a.end
    if a.engine == "BLENDER_WORKBENCH":
        try:
            scene.display.shading.light = "STUDIO"
            scene.display.shading.color_type = "MATERIAL"
        except Exception:
            pass
    if a.engine == "BLENDER_EEVEE":
        try:
            scene.eevee.taa_render_samples = 8
        except Exception:
            pass
    result = {"ok": True, "engine": scene.render.engine,
              "resolution_percentage": scene.render.resolution_percentage,
              "fps": scene.render.fps, "frame_range": [a.start, a.end]}
    if a.save:
        path = os.path.abspath(a.save)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if bpy.ops.wm.save_as_mainfile(filepath=path) != {"FINISHED"}:
            raise RuntimeError(f"could not save {path}")
        result["saved"] = path
    print(MARK + json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
