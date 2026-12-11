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
# The hose barb lies on a flat of its hexagon, so its round parts hang over the bed. It prints at 100 %
# infill, in fine layers, on tree support whose three top layers are PETG (SUPPORT_FILAMENT: plates.py
# sets it), with the gap above them set to nothing. PETG bonds poorly to PLA, so the support should
# break away.
#   tree(auto)        the normal support used before also filled the 4 mm bore from end to end. Kept
#                     to the bed it leaves the bore clear, but more of the thread starts over air
#   30 degrees        the support angle of the 0.20 mm process, written down because the bore depends
#                     on it: at 45 even tree support ran through the bore of the reversing engine's barb
#   0.2 mm sideways   the usual 0.35 is more than a fine layer steps outwards, so much of the round
#                     underside would print over that gap instead of on the PETG
#   overhang speeds   the slicer's own 0.12 mm process slows overhanging walls to these; a layer
#                     height set for one part does not bring them along
# "On build plate only" stays off: it is not what keeps the bore clear.
BARB = dict(SOLID, **FINE, enable_support="1", support_type="tree(auto)", support_on_build_plate_only="0",
            support_threshold_angle="30", support_object_xy_distance="0.2", support_top_z_distance="0",
            support_interface_top_layers="3", support_interface_spacing="0", overhang_1_4_speed="60",
            overhang_2_4_speed="30", overhang_3_4_speed="10")
SUPPORT_FILAMENT = {"barb": "Clear PETG"}
OWN_PLATE = {"barb": "Barb"}    # the one print that needs two filaments has a plate to itself
SEAT = {"bottom_shell_layers": "6"}     # the column's bed face is the valve's seat and is lapped: 1.2 mm solid under it, not 0.6
SLICE = {"column": dict(wall_loops="4", **SEAT), "cyl_block": dict(AIRTIGHT, **FINE), "chest_cover": AIRTIGHT,
         "piston_r": dict(FINE, wall_loops="4"), "piston_rod_r": SOLID, "arm_r": {"wall_loops": "5"},
         "ecc_rod_r": SOLID, "rod_cheek_r": SOLID, "bushing_r": SOLID,
         "crank_hub": dict(FINE, **SOLID), "crank_web": dict(FINE, **SOLID), "crank_cap": dict(FINE, **SOLID),
         "valve_disc": dict(FINE, **SOLID), "valve_driver": SOLID, "seal_washer": dict(FINE, **SOLID),
         "barb": BARB, "flywheel": SOLID}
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
                            "plate": FIT_PLATE if nm in first else OWN_PLATE.get(nm), "optional": False},
                           **({"count": count[nm]} if count[nm] > 1 else {}),
                           **({"support": SUPPORT_FILAMENT[nm]} if nm in SUPPORT_FILAMENT else {}))
                      for nm, title, note, hw in sc.PARTS if nm in count]}


def write(name, module_of):
    printed = [nm for nm, title, note, hw in sc.PARTS if not hw]
    first = [nm for nm in printed if module_of.get(nm) == "fit_test"]
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest(name, printed, first), f, indent=1)
