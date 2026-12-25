#!/usr/bin/env python3
"""Jigs for building the models in this repository: write each as a SolidCraft script.

A jig is a printed tool, not a part of any model, so the jigs have a folder and a print project of their
own. Each is a module here, with a build() that makes it. Running this writes build/<jig>.json for each,
build/parts.txt (the list build.sh works through) and build/plates.json (what plates.py tells the slicer).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import solidcraft as sc   # noqa: E402

COLOURS = {"grey": "#d5d9dc"}
sc.start(os.path.join(HERE, "build"), COLOURS)

import tube_jig           # noqa: E402
import gasket_templates   # noqa: E402

MODULES = [tube_jig, gasket_templates]

# What plates.py tells the slicer: one filament, and the settings that differ from the slicer's own
FILAMENTS = [("Light grey", COLOURS["grey"], "PLA")]
FILAMENT = {"grey": "Light grey"}
SLICE_ALL = {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "no_brim"}
SLICE = {"tube_jig": {"wall_loops": "4"}}       # the saw's slots are cut through its walls: thicker ones wear longer


def manifest(name):
    return {"name": name, "defaults": SLICE_ALL, "mixed_plates": [],
            "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
            "parts": [{"name": nm, "title": title, "stl": "../../stl/%s.stl" % nm, "filament": FILAMENT[sc.LOOK[nm]],
                       "settings": SLICE.get(nm, {}), "plate": None, "optional": False}
                      for nm, title, note, hw in sc.PARTS]}


if __name__ == "__main__":
    for m in MODULES:
        m.build()
    sc.check_fits()
    with open(os.path.join(sc.BUILD, "parts.txt"), "w") as f:
        for nm, title, note, hw in sc.PARTS:
            f.write("%s\t%s\tprint\t%s\n" % (nm, title, note))
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest(os.path.basename(os.path.dirname(HERE))), f, indent=1)
    print("wrote %d jig script%s; the tube jig cuts %g and %g mm, from a tube %g mm outside"
          % (len(sc.PARTS), "" if len(sc.PARTS) == 1 else "s", tube_jig.SHORT, tube_jig.LONG, tube_jig.TUBE_OD))
