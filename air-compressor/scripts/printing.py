"""What plates.py tells the slicer: the filaments, each part's filament, and the settings that differ
from part to part. Written to build/plates.json.

PETG for the frame and the base, to be safe: the frame touches the motor, which can get warm (not
measured). The head, its cover and the tank manifold hold air: they are printed with five walls and six top
and bottom layers, and clear, so that the valves can be watched; the project uses clear PETG for them. The
cylinder's foot is printed the same way. The crank disc, rod, piston and barbs are PLA, like the engine's.
The valve sheet, the tank's gasket and the feet are TPU 95A."""
import json
import os

import solidcraft as sc
from layout import COLOURS

FILAMENTS = [("Grey PETG", COLOURS["iron"], "PETG"), ("Clear PETG", COLOURS["clear"], "PETG"),
             ("Red", COLOURS["red"], "PLA"), ("Light grey", COLOURS["steel"], "PLA"),
             ("Brass", COLOURS["brass"], "PLA"), ("TPU", COLOURS["tpu"], "TPU")]
FILAMENT = {"iron": "Grey PETG", "clear": "Clear PETG", "red": "Red", "steel": "Light grey", "brass": "Brass",
            "tpu": "TPU"}
SLICE_ALL = {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "no_brim"}
AIRTIGHT = {"wall_loops": "5", "top_shell_layers": "6", "bottom_shell_layers": "6"}
STIFF = dict(AIRTIGHT, sparse_infill_density="40%")
FINE = {"layer_height": "0.12"}
SOLID = {"sparse_infill_density": "100%"}
SHEET = {"layer_height": "0.2", "initial_layer_print_height": "0.2", "sparse_infill_density": "100%"}
# A hose barb lies on a flat of its hexagon, so its round parts hang over the bed. It prints at 100 %
# infill, in fine layers, on tree support whose three top layers are PETG (SUPPORT_FILAMENT: plates.py
# sets it), with the gap above them set to nothing. PETG bonds poorly to PLA, so the support should
# break away.
#   tree(auto)        the normal support used before also filled the outlet barbs' 3 mm bores from
#                     end to end (the sensor barb's 1.5 mm bore stayed clear). Kept to the bed it
#                     leaves the bores clear, but more of the thread starts over air
#   30 degrees        the support angle of the 0.20 mm process, written down because the bore depends
#                     on it: at 45 even tree support ran through the bore of the reversing engine's barb
#   0.2 mm sideways   the usual 0.35 is more than a fine layer steps outwards, so much of the round
#                     underside would print over that gap instead of on the PETG
#   overhang speeds   the slicer's own 0.12 mm process slows overhanging walls to these; a layer
#                     height set for one part does not bring them along
# "On build plate only" stays off: it is not what keeps the bore clear. The barbs are the only parts on
# their plate, which has a prime tower, and the slicer wants one layer height on such a plate.
BARB = dict(SOLID, **FINE, enable_support="1", support_type="tree(auto)", support_on_build_plate_only="0",
            support_threshold_angle="30", support_object_xy_distance="0.2", support_top_z_distance="0",
            support_interface_top_layers="3", support_interface_spacing="0", overhang_1_4_speed="60",
            overhang_2_4_speed="30", overhang_3_4_speed="10")
SUPPORT_FILAMENT = {"barb": "Clear PETG", "sensor_barb": "Clear PETG"}
SLICE = {"frame": STIFF, "base": STIFF, "head": AIRTIGHT, "head_cover": AIRTIGHT, "foot": AIRTIGHT,
         "tank_manifold": dict(AIRTIGHT, **SOLID),
         "tank_nut": SOLID, "fit_test": AIRTIGHT, "crank_disc": SOLID,
         "piston": dict(FINE, wall_loops="4", sparse_infill_density="25%"),
         "conrod": SOLID, "pin_washer": SOLID, "barb": BARB,
         "sensor_barb": BARB, "barb_cradle": dict(FINE, **SOLID), "barb_flat": dict(FINE, **SOLID),
         "barb_45": dict(FINE, **SOLID), "valve_sheet": SHEET, "tank_gasket": SHEET,
         "foot_pad": SOLID}
FIT_PLATE = "Fit test"
BARB_TEST_PLATE = "Barb tests"
TEMPLATE_PLATE = "Gasket templates"
FIRST = ("fit_test",)
BARB_TESTS = ("barb_cradle", "barb_flat", "barb_45")
GASKET_TEMPLATES = [
    {"name": "valve_sheet_template", "title": "Valve sheet cutting template",
     "stl": "../../../jigs/stl/valve_sheet_template.stl", "filament": "Light grey",
     "settings": SOLID, "plate": TEMPLATE_PLATE, "optional": False},
    {"name": "tank_gasket_template", "title": "Tank gasket cutting template",
     "stl": "../../../jigs/stl/tank_gasket_template.stl", "filament": "Light grey",
     "settings": SOLID, "plate": TEMPLATE_PLATE, "optional": False},
]


def manifest(name, designs):
    count = {}
    for d in designs:
        src = sc.COPIES.get(d, d)
        count[src] = count.get(src, 0) + 1
    parts = [dict({"name": nm, "title": title, "stl": "../../stl/%s.stl" % nm,
                   "filament": FILAMENT[sc.LOOK[nm]], "settings": SLICE.get(nm, {}),
                   "plate": FIT_PLATE if nm in FIRST else BARB_TEST_PLATE if nm in BARB_TESTS else None,
                   "optional": False},
                  **({"count": count[nm]} if count[nm] > 1 else {}),
                  **({"support": SUPPORT_FILAMENT[nm]} if nm in SUPPORT_FILAMENT else {}))
             for nm, title, note, hw in sc.PARTS if nm in count]
    parts += GASKET_TEMPLATES
    return {"name": name, "defaults": SLICE_ALL, "mixed_plates": [FIT_PLATE, BARB_TEST_PLATE, TEMPLATE_PLATE],
            "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
            "parts": parts}


def write(name):
    printed = [nm for nm, title, note, hw in sc.PARTS if not hw]
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest(name, printed), f, indent=1)
