#!/usr/bin/env python3
"""Air compressor for the engine: write every part as a SolidCraft script.

Each part is a short function in one of the modules below, built from the plan in layout.py. Running
this writes build/<part>.json for each part and build/parts.txt, the list build.sh works through.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import solidcraft as sc   # noqa: E402
from layout import COLOURS, TUBE_LEN, wrist_z, PIN_TDC, PIN_BDC, TUBE_ID   # noqa: E402

sc.start(os.path.join(HERE, "build"), COLOURS)

import frame          # noqa: E402
import running_gear   # noqa: E402
import cylinder       # noqa: E402
import tank           # noqa: E402
import fit_test       # noqa: E402
import barb_tests     # noqa: E402
import assembly       # noqa: E402
import printing       # noqa: E402

MODULES = [frame, running_gear, cylinder, tank, fit_test, barb_tests]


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
    swept = 3.14159265 / 4 * (TUBE_ID / 10) ** 2 * (PIN_TDC - PIN_BDC) / 10
    print("wrote %d part scripts; swept volume %.1f cm3 a turn, tube %.1f mm long"
          % (len(sc.PARTS), swept, TUBE_LEN))
