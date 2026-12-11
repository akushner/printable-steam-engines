#!/usr/bin/env python3
"""Opposed piston engine: write every part as a SolidCraft script.

Each part is a short function in one of the modules below, built from the plan in layout.py. Running
this writes build/<part>.json for each part and build/parts.txt, the list build.sh works through.

    python3 generate.py            every module, the assembly and the print manifest
    python3 generate.py crank      only that module's parts (build/parts_crank.txt): for working on one
    python3 generate.py frame crank --assembly      those modules, and an assembly of just them
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import solidcraft as sc   # noqa: E402
import layout             # noqa: E402

sc.start(os.path.join(HERE, "build"), layout.COLOURS)

NAMES = ["frame", "cylinder", "crank", "linkage", "valve", "flywheel", "fit_test"]
ONLY = [a for a in sys.argv[1:] if not a.startswith("-")]


def parts_file(path):
    with open(path, "w") as f:
        for nm, title, note, hw in sc.PARTS:
            kind = "hardware" if hw else "copy" if nm in sc.COPIES else "print"
            f.write("%s\t%s\t%s\t%s\n" % (nm, title, kind, note))


if __name__ == "__main__":
    module_of = {}                  # part -> the module that makes it
    for name in ONLY or NAMES:
        n = len(sc.PARTS)
        importlib.import_module(name).build()
        module_of.update({part[0]: name for part in sc.PARTS[n:]})
    sc.check_fits()
    sc.hardware()
    if ONLY:
        parts_file(os.path.join(sc.BUILD, "parts_%s.txt" % "_".join(ONLY)))
        print("wrote %d part scripts for %s" % (len(sc.PARTS), ", ".join(ONLY)))
        if "--assembly" in sys.argv:        # those modules put together, to try them before the rest exists
            import assembly
            assembly.write(module_of)
    else:
        import assembly
        import printing
        assembly.write(module_of)
        printing.write(os.path.basename(os.path.dirname(HERE)), module_of)
        parts_file(os.path.join(sc.BUILD, "parts.txt"))
        lo = min(layout.crown(t, 1) for t in range(360))
        hi = max(layout.crown(t, 1) for t in range(360))
        swept = 2 * 3.14159265 / 4 * (layout.TUBE_ID / 10) ** 2 * (hi - lo) / 10
        print("wrote %d part scripts; %.1f cm3 a turn, shaft %.0f mm long" % (len(sc.PARTS), swept, layout.SHAFT_L))
