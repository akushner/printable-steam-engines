#!/usr/bin/env python3
"""Eccentric-Piston Steam Engine (Robert S. Hedin, 2x imperial scale): generate all SolidCraft scripts."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
sys.path.insert(0, HERE)
import solidcraft as sc   # noqa: E402
from layout import COLOURS  # noqa: E402

sc.start(os.path.join(HERE, "build"), COLOURS)

import kin  # noqa: E402
import frame  # noqa: E402
import piston  # noqa: E402
import rods  # noqa: E402
import shafts  # noqa: E402
import flywheel  # noqa: E402
import valve  # noqa: E402
import fit_test  # noqa: E402
import assembly  # noqa: E402
import printing  # noqa: E402

MODULES = [frame, piston, rods, shafts, flywheel, valve, fit_test]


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
    print("wrote %d part scripts" % len(sc.PARTS))
