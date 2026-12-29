#!/usr/bin/env python3
"""Generate SolidCraft command scripts for the bedside Pixel 9/10 & Tab S11 holder."""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import solidcraft as sc  # noqa: E402
import layout            # noqa: E402

sc.start(os.path.join(HERE, "build"), layout.COLOURS)

if __name__ == "__main__":
    importlib.import_module("cradles").build()
    importlib.import_module("concepts").build()
    with open(os.path.join(sc.BUILD, "parts.txt"), "w") as f:
        for nm, title, note, hw in sc.PARTS:
            kind = "hardware" if hw else "print"
            f.write("%s\t%s\t%s\t%s\n" % (nm, title, kind, note))
    print("wrote %d part scripts for bedside-device-holder" % len(sc.PARTS))
