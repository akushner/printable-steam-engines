#!/usr/bin/env python3
"""Generate all SolidCraft part scripts, assembly, and print manifests for Option B (Hackworth Radial)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import solidcraft as sc   # noqa: E402
from layout import BETA_F, COLOURS, PHI0, POSE   # noqa: E402

sc.start(os.path.join(HERE, "build"), COLOURS)

import cylinder       # noqa: E402
import frame          # noqa: E402
import piston_valve   # noqa: E402
import crank          # noqa: E402
import valve_gear     # noqa: E402
import fit_test       # noqa: E402
import assembly       # noqa: E402
import printing       # noqa: E402

MODULES = [
    cylinder,
    frame,
    piston_valve,
    crank,
    valve_gear,
    fit_test,
]

if __name__ == "__main__":
    for m in MODULES:
        m.build()
    sc.check_fits()
    sc.hardware()
    assembly.write()
    printing.write(os.path.basename(os.path.dirname(HERE)))
    with open(os.path.join(sc.BUILD, "parts.txt"), "w") as f:
        for nm, title, note, hw in sc.PARTS:
            kind = "hardware" if hw else "copy" if nm in sc.COPIES else "print"
            f.write("%s\t%s\t%s\t%s\n" % (nm, title, kind, note))
    print("wrote %d part scripts; pose: crank %.0f deg, guide %+.1f deg (Ahead), valve %+.2f mm"
          % (len(sc.PARTS), PHI0, BETA_F, POSE["xv"]))
