"""What plates.py tells the slicer: the filaments, each part's filament, and the settings that differ
from part to part. Written to build/plates.json.

PLA everywhere except the two clear parts. The cylinder block and the chest cover are printed clear so
that the pistons and the valve show through them, and with five walls and six top and bottom layers so that
they hold air. The project uses clear PETG for them because the barb's support already needs it; clear PLA
should do too. Parts that must be round and stiff (pistons, crank discs, the valve) print fine and solid,
and so does the hose barb, which lies on its side."""
import json
import os

import solidcraft as sc
from fit_test import PRINTS_AS      # each test piece prints with the settings of the part it stands for
from layout import COLOURS

FILAMENTS = [("Dark grey", COLOURS["iron"], "PLA"), ("Clear PETG", COLOURS["clear"], "PETG"),
             ("Red", COLOURS["red"], "PLA"), ("Light grey", COLOURS["steel"], "PLA"), ("Brass", COLOURS["brass"], "PLA")]
FILAMENT = {"iron": "Dark grey", "clear": "Clear PETG", "red": "Red", "steel": "Light grey", "brass": "Brass"}
SLICE_ALL = {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "no_brim"}
AIRTIGHT = {"wall_loops": "5", "top_shell_layers": "6", "bottom_shell_layers": "6"}
FINE = {"layer_height": "0.12"}
SOLID = {"sparse_infill_density": "100%"}
SEAT = {"bottom_shell_layers": "6"}     # the column's bed face is the valve's seat and is lapped: 1.2 mm solid under it
# 100% SUPPORT-FREE! chest_cover now slices at 0.12 mm (matching fit_test_tube!) and barb prints flat with zero PETG tree support!
SLICE = {"foot": {"wall_loops": "4", "sparse_infill_density": "25%"},
         "column": dict(wall_loops="4", **SEAT),
         "cyl_block": dict(AIRTIGHT, **FINE),
         "chest_cover": dict(AIRTIGHT, **FINE),
         "tube_retainer_r": SOLID,
         "piston_r": dict(FINE, wall_loops="4"), "piston_rod_r": SOLID, "arm_r": {"wall_loops": "5"},
         "ecc_rod_r": SOLID, "rod_cheek_r": SOLID, "bushing_r": SOLID,
         "crank_hub": dict(FINE, **SOLID), "crank_web": dict(FINE, **SOLID), "crank_cap": dict(FINE, **SOLID),
         "valve_disc": dict(FINE, **SOLID), "valve_driver": SOLID, "seal_washer": dict(FINE, **SOLID),
         "valve_shim": dict(FINE, **SOLID),
         "barb": dict(FINE, **SOLID),
         "flywheel": SOLID}
FIT_PLATE = "Fit test"


def manifest(name, designs, first):
    count = {}
    for d in designs:
        src = sc.COPIES.get(d, d)
        count[src] = count.get(src, 0) + 1
    return {"name": name, "defaults": SLICE_ALL, "mixed_plates": [FIT_PLATE],
            "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
            "parts": [dict({"name": nm, "title": title, "stl": "../../stl/%s.stl" % nm,
                            "filament": FILAMENT[sc.LOOK[nm]], "settings": SLICE.get(PRINTS_AS.get(nm, nm), {}),
                            "plate": FIT_PLATE if nm in first else None, "optional": False},
                           **({"count": count[nm]} if count[nm] > 1 else {}))
                      for nm, title, note, hw in sc.PARTS if nm in count]}


def manifest_packed(name, designs, first):
    """Jam-packed rapid-prototype A1 pack: 1 prototype PLA color + Clear PETG (no multi-color swaps!)."""
    count = {}
    for d in designs:
        src = sc.COPIES.get(d, d)
        count[src] = count.get(src, 0) + 1
    parts = []
    for nm, title, note, hw in sc.PARTS:
        if nm not in count:
            continue
        is_clear = sc.LOOK[nm] == "clear"
        fil = "Clear PETG" if is_clear else "Prototype PLA"
        plate = FIT_PLATE if nm in first else ("Clear PETG" if is_clear else None)
        entry = {"name": nm, "title": title, "stl": "../../stl/%s.stl" % nm,
                 "filament": fil, "settings": SLICE.get(PRINTS_AS.get(nm, nm), {}),
                 "plate": plate, "optional": False}
        if count[nm] > 1:
            entry["count"] = count[nm]
        parts.append(entry)
    return {"name": name + "-packed", "defaults": SLICE_ALL, "mixed_plates": [FIT_PLATE],
            "filaments": [{"name": "Prototype PLA", "colour": COLOURS["steel"], "type": "PLA"},
                          {"name": "Clear PETG", "colour": COLOURS["clear"], "type": "PETG"}],
            "parts": parts}


def write(name, module_of):
    printed = [nm for nm, title, note, hw in sc.PARTS if not hw]
    first = [nm for nm in printed if module_of.get(nm) == "fit_test"]
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest(name, printed, first), f, indent=1)
    with open(os.path.join(sc.BUILD, "plates_packed.json"), "w") as f:
        json.dump(manifest_packed(name, printed, first), f, indent=1)
