#!/usr/bin/env python3
"""Sectioned steam engine with link-motion reversing gear: write every part as a SolidCraft script.

Each part is a short function in one of the modules below, built from the plan in layout.py and the
mechanism solved in kin.py. Running this writes build/<part>.json for each part and build/parts.txt,
the list build.sh works through.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import solidcraft as sc   # noqa: E402
from layout import COLOURS, PHI0, POSE, THETA_F   # noqa: E402

sc.start(os.path.join(HERE, "build"), COLOURS)

import cylinder       # noqa: E402
import frame          # noqa: E402
import piston_valve   # noqa: E402
import crank          # noqa: E402
import valve_gear     # noqa: E402
import fit_test       # noqa: E402
import governor       # noqa: E402
import assembly       # noqa: E402
import printing       # noqa: E402

# the subsystems, in the order they are built
MODULES = [
    cylinder,
    frame,
    piston_valve,
    crank,
    valve_gear,
    fit_test,
    governor,
]


if __name__ == "__main__":
    for m in MODULES:
        m.build()
    sc.check_fits()
    sc.hardware()           # the screws, one design for each part they go into
    assembly.write()
    printing.write(os.path.basename(os.path.dirname(HERE)))
    with open(os.path.join(sc.BUILD, "parts.txt"), "w") as f:
        for nm, title, note, hw in sc.PARTS:
            kind = "hardware" if hw else "copy" if nm in sc.COPIES else "print"
            f.write("%s\t%s\t%s\t%s\n" % (nm, title, kind, note))
    print("wrote", len(sc.PARTS), "part scripts; pose: crank %.0f deg, lever %.1f deg (die up), valve %+.2f"
          % (PHI0, THETA_F, POSE["xv"]))
