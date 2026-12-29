#!/usr/bin/env python3
"""Generate a 6-slug piston fit-test ladder from 26.05 mm to 26.30 mm in 0.05 mm steps.

Matches fit_test.py's exact slug geometry (16 mm tall, 2.0 mm wall, 1.6 mm crown, 0.5 mm bed chamfer,
0.12 mm layer height / 4 walls slicer settings) with the diameter embossed inside ("26.05" .. "26.30")
and 1..6 dots underneath for instant identification.

Run from steam-engine-opposed-piston/scripts/:
    python3 piston_ladder.py
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "lib")))

import solidcraft as sc
from layout import COLOURS, Part, r4
from fit_test import (
    DIGIT_H, DOT_D, DOT_PITCH, FOOT_CHAMFER, MARK_DEEP, SLUG_CROWN, SLUG_L, SLUG_WALL,
)

SIZES = [26.05, 26.10, 26.15, 26.20, 26.25, 26.30]
BUILD_DIR = os.path.join(HERE, "build")
STL_DIR = os.path.abspath(os.path.join(HERE, "..", "stl"))
SOLID_DIR = os.path.abspath(os.path.join(HERE, "..", "solidcraft"))
STEP_DIR = os.path.abspath(os.path.join(HERE, "..", "step"))


def make_slug(k, d):
    tag = "piston_slug_%04d" % int(round(d * 100))
    p = Part(tag, "Piston test slug %.2f mm" % d, "brass")
    c = (0.0, 0.0)
    p.disc("XY", 0.0, c, d, SLUG_L, "Slug")
    p.hole("XY", SLUG_L, c, d - 2 * SLUG_WALL, SLUG_L - SLUG_CROWN, "Inside", "negative")
    p.raw("solid.chamfer", edges=[[r4(d / 2.0), 0.0, 0.0]], distance=FOOT_CHAMFER, name=p._name("Bed edge"))

    # Emboss exact diameter text ("26.05" .. "26.30") inside the cup floor
    nm = p._name("Diameter")
    p._sketch("XY", SLUG_CROWN, nm)
    p.cmds.append({
        "command": "sketch.text",
        "params": {
            "at": [0.0, 1.5],
            "height": DIGIT_H,
            "align": "center",
            "vertical_align": "middle",
            "text": "%.2f" % d,
        },
    })
    p._extrude(MARK_DEEP, "cut", nm, "negative")

    # 1..6 dimple dots below the number (row of 6 fits in 5*1.6 = 8.0 mm << 22 mm inner floor!)
    pts = [(DOT_PITCH * (i - 0.5 * (k - 1)), -5.5) for i in range(k)]
    p.hole("XY", SLUG_CROWN, pts, DOT_D, MARK_DEEP, "Dots", "negative")

    p.write(
        (0.0, 0.0, 0.0),
        "crown down, open side up; no supports; 0.12 mm layers, 4 walls. %.2f mm (%d dot%s)."
        % (d, k, "" if k == 1 else "s"),
    )
    return tag


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    os.makedirs(STL_DIR, exist_ok=True)
    os.makedirs(SOLID_DIR, exist_ok=True)
    os.makedirs(STEP_DIR, exist_ok=True)

    # Initialize solidcraft globals cleanly just like generate.py
    sc.COLOURS.update(COLOURS)
    sc.BUILD = BUILD_DIR
    sc.PARTS.clear()
    sc.LOOK.clear()

    tags = []
    for k, d in enumerate(SIZES, 1):
        tags.append((k, d, make_slug(k, d)))

    # Build all 6 STLs in parallel via solidcraft-cli
    cli = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
    procs = []
    for k, d, tag in tags:
        cmd = [
            cli, "run", os.path.join(BUILD_DIR, f"{tag}.json"),
            "--save", os.path.join(SOLID_DIR, f"{tag}.solidcraft"),
            "--out", os.path.join(STEP_DIR, f"{tag}.step"),
            "--quiet",
        ]
        procs.append((tag, subprocess.Popen(cmd, cwd=BUILD_DIR)))
    for tag, proc in procs:
        rc = proc.wait()
        if rc != 0:
            sys.exit(f"FAIL {tag} (exit {rc})")
        print(f"ok    {tag}")

    # Write a standalone Bambu Studio plate manifest (exact piston slicer settings: 0.12 mm, 4 walls!)
    manifest = {
        "name": "piston-ladder-2605-2630",
        "defaults": {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "no_brim"},
        "mixed_plates": ["Piston ladder 26.05-26.30"],
        "filaments": [{"name": "Brass", "colour": COLOURS["brass"], "type": "PLA"}],
        "parts": [
            {
                "name": tag,
                "title": f"Piston slug {d:.2f} mm ({k} dots)",
                "stl": f"../../stl/{tag}.stl",
                "filament": "Brass",
                "settings": {"layer_height": "0.12", "wall_loops": "4"},
                "plate": "Piston ladder 26.05-26.30",
                "optional": False,
            }
            for k, d, tag in tags
        ],
    }
    manifest_path = os.path.join(BUILD_DIR, "piston_ladder_plates.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=1)
    print(f"wrote {manifest_path}")


if __name__ == "__main__":
    main()
