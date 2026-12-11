"""What plates.py tells the slicer: the filaments, each part's filament, and the settings that differ
from part to part. Written to build/plates.json, and the governor's to build/plates_governor.json: it
is its own print project, so the engine's plates stay as they were. build/plates_together.json is the
two as one project."""
import json
import os

import solidcraft as sc
from layout import COLOURS, WEIGHT_KIND
from fit_test import COUPONS

# A filament is (name, colour, material). The cylinder and the bright links are printed from the same one.
FILAMENTS = [("Dark grey", COLOURS["iron"], "PLA"), ("Light grey", COLOURS["steel"], "PLA"),
             ("Red", COLOURS["red"], "PLA"), ("Black", COLOURS["black"], "PLA"), ("Brass", COLOURS["brass"], "PLA"),
             ("Clear", COLOURS["glass"], "PETG")]
FILAMENT = {"iron": "Dark grey", "cylinder": "Light grey", "steel": "Light grey", "red": "Red", "black": "Black",
            "brass": "Brass", "glass": "Clear"}
# Slicer settings, by the slicer's own names: for every part, then where a part differs.
SLICE_ALL = {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "no_brim"}
BRIM = {"brim_type": "outer_only", "brim_width": "5"}       # the tall narrow parts
FINE = {"layer_height": "0.12"}                             # the bore, the piston that slides in it, and the barbs
SOLID = {"sparse_infill_density": "100%"}
# Support whose top layers are PETG, which bonds poorly to PLA, so that the support should break away.
# The filament is named per part below (SUPPORT_FILAMENT); plates.py sets it. This one may stand on
# the part: it is for the pockets of the flywheel that takes nuts.
PETG_SUPPORT = {"enable_support": "1", "support_type": "normal(auto)", "support_top_z_distance": "0",
                "support_bottom_z_distance": "0", "support_interface_top_layers": "3",
                "support_interface_spacing": "0"}
# A hose barb lies on a flat of its hexagon, so its round parts hang over the bed. It prints at 100 %
# infill, in fine layers, on tree support whose three top layers are PETG, with the gap above them set
# to nothing.
#   tree(auto)        the normal support used before also filled the 3 mm bore from end to end. Kept
#                     to the bed it leaves the bore clear, but more of the thread starts over air
#   30 degrees        the support angle of the 0.20 mm process, written down because the bore depends
#                     on it: at 45 even tree support runs through the bore
#   0.2 mm sideways   the usual 0.35 is more than a fine layer steps outwards, so much of the round
#                     underside would print over that gap instead of on the PETG
#   overhang speeds   the slicer's own 0.12 mm process slows overhanging walls to these; a layer
#                     height set for one part does not bring them along
# "On build plate only" stays off: it is not what keeps the bore clear, and on the engine's barb it
# puts six more PETG layers round the hexagon, each one a change of filament.
BARB = dict(SOLID, **FINE, enable_support="1", support_type="tree(auto)", support_on_build_plate_only="0",
            support_threshold_angle="30", support_object_xy_distance="0.2", support_top_z_distance="0",
            support_interface_top_layers="3", support_interface_spacing="0", overhang_1_4_speed="60",
            overhang_2_4_speed="30", overhang_3_4_speed="10")
SUPPORT_FILAMENT = {"gov_barb": "Clear", "barb": "Clear"}
# the wheel needs support only in the nuts' pockets; the strip's channel is open at the front
NUT_POCKETS = WEIGHT_KIND == "nuts"
if NUT_POCKETS:
    SUPPORT_FILAMENT["flywheel"] = "Clear"
# The barbs have plates of their own: they are the prints that need PETG as well, and so a prime tower,
# and the slicer wants one layer height on a plate that has one. The thread test goes with the engine's
# barb, in the same fine layers. Printing the engine and the governor together, all of them share a plate.
OWN_PLATE = {"barb": "Barb", "thread_test": "Barb", "gov_barb": "Barbs"}
TOGETHER = "Barbs"
# support standing on the bed only: under the cylinder's inlet boss, and nowhere inside it
BED_SUPPORT = {"enable_support": "1", "support_type": "normal(auto)", "support_on_build_plate_only": "1"}
SLICE = {"cylinder": dict(FINE, ironing_type="topmost", **BED_SUPPORT), "fit_test_bore": dict(FINE, ironing_type="topmost"),
         "piston": FINE, "flywheel": dict(SOLID, **PETG_SUPPORT) if NUT_POCKETS else SOLID, "flywheel_tyre": SOLID, "glass": SOLID,
         "barb": BARB, "weigh_shaft": BRIM, "valve_knuckle": BRIM, "crosshead": BRIM, "gland_valve": BRIM,
         "gov_ball": SOLID, "gov_ball_cap": SOLID, "gov_pinion": SOLID, "gov_gear": SOLID, "gov_cap": BRIM, "gov_valve": SOLID,
         "gov_barb": BARB, "thread_test": dict(SOLID, **FINE)}
FIT_PLATE = "Fit test"          # the plate printed before all the others: the coupons and the piston
FIRST = COUPONS + ("piston",)
OPTIONAL = ("glass",)           # printed only if asked for: the window is better cut from acrylic


def manifest(name, designs, together=False):
    """The parts a project prints, and how many of each: a second one of a part (the governor's arms,
    balls and links, the valve's barbs) is printed from the first one's STL. On a printer whose
    filaments share plates, only the fit test keeps a plate of its own."""
    count = {}
    for d in designs:
        src = sc.COPIES.get(d, d)
        count[src] = count.get(src, 0) + 1
    return {"name": name, "defaults": SLICE_ALL, "mixed_plates": [FIT_PLATE],
            "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
            "parts": [dict({"name": nm, "title": title, "stl": "../../stl/%s.stl" % nm,
                            "filament": FILAMENT[sc.LOOK[nm]], "settings": SLICE.get(nm, {}),
                            "plate": plate(nm, together), "optional": nm in OPTIONAL},
                           **({"count": count[nm]} if count[nm] > 1 else {}),
                           **({"support": SUPPORT_FILAMENT[nm]} if nm in SUPPORT_FILAMENT else {}))
                      for nm, title, note, hw in sc.PARTS if nm in count]}


def plate(nm, together):
    if nm in FIRST:
        return FIT_PLATE
    if nm in OWN_PLATE:
        return TOGETHER if together else OWN_PLATE[nm]
    return None


def write(name):
    """The governor's parts are the ones named gov_..."""
    printed = [nm for nm, title, note, hw in sc.PARTS if not hw]
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest(name, [nm for nm in printed if not nm.startswith("gov_")]), f, indent=1)
    with open(os.path.join(sc.BUILD, "plates_governor.json"), "w") as f:
        json.dump(manifest(name + "-governor", [nm for nm in printed if nm.startswith("gov_")]), f, indent=1)
    with open(os.path.join(sc.BUILD, "plates_together.json"), "w") as f:
        json.dump(manifest(name + "-with-governor", printed, together=True), f, indent=1)
