#!/usr/bin/env python3
"""Generate all SolidCraft part scripts, assembly, and print manifests for governors/watt-flyball/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "lib"))
import solidcraft as sc   # noqa: E402
from layout import COLOURS, POSE   # noqa: E402

sc.start(os.path.join(HERE, "build"), COLOURS)

import stand          # noqa: E402
import head           # noqa: E402
import valve          # noqa: E402
import assembly       # noqa: E402
import printing       # noqa: E402

MODULES = [stand, head, valve]

if __name__ == "__main__":
    for m in MODULES:
        m.build()
    sc.check_fits()
    sc.hardware()
    assembly.write()
    printing.write("watt-flyball-governor")
    with open(os.path.join(sc.BUILD, "parts.txt"), "w") as f:
        for nm, title, note, hw in sc.PARTS:
            kind = "hardware" if hw else "copy" if nm in sc.COPIES else "print"
            f.write("%s\t%s\t%s\t%s\n" % (nm, title, kind, note))
    print("wrote %d governor part scripts; rest arm=%.0f deg, barrel=%.1f deg (wide open)"
          % (len(sc.PARTS), POSE["th_deg"], POSE["barrel_rot"]))
