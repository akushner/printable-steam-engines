"""Slicer manifest for Bambu Studio (written to build/plates.json; no .3mf made during iteration).

Designed for a Bambu Lab A1 with the 4-colour AMS Lite:
  Core 4-slot AMS load (prints the entire running engine in PLA with zero spool swaps):
    Slot 1: Brass / Gold PLA  — frame, Part A, back cover, baseplate, valve block, bearings, spacers,
                                bracket, levers, steam connection, barb, pin covers, plaque, fit test, jig
    Slot 2: Light grey PLA    — piston, cranks, rods, arms, strap, link, spool, shafts, eccentric
    Slot 3: Black / Iron PLA  — Victorian cast-iron stand legs, coupling, arched flywheel bearing
    Slot 4: Red PLA           — 6 in weighted flywheel & press-on tyre

  Optional single-plate swaps (2nd AMS set / optional parts):
    Walnut / Brown PLA        — flat sub_base (or print sub_base in Slot 3 Black PLA for a strict 4-colour build)
    Clear PETG (optional)     — cover_front ONLY if printing instead of cutting 2 mm clear Lucite acrylic
"""
import json
import os

import solidcraft as sc
from layout import COLOURS

FILAMENTS = [
    ("Brass", COLOURS["brass"], "PLA"),
    ("Light grey", COLOURS["steel"], "PLA"),
    ("Black iron", COLOURS["iron"], "PLA"),
    ("Red", COLOURS["red"], "PLA"),
    ("Walnut", COLOURS["wood"], "PLA"),       # single flat sub_base plate (or swap to Black iron for 4 colours total)
    ("Clear", COLOURS["clear"], "PETG"),      # optional cover_front if not using 2 mm Lucite acrylic
]
FILAMENT = {
    "brass": "Brass",
    "steel": "Light grey",
    "iron": "Black iron",
    "red": "Red",
    "wood": "Walnut",
    "clear": "Clear",
}
SLICE_ALL = {"wall_loops": "4", "sparse_infill_density": "25%", "brim_type": "no_brim"}
FINE = {"layer_height": "0.12"}
SOLID = {"sparse_infill_density": "100%"}
BRIM = {"brim_type": "outer_only"}
# The hose barb lies on a hex flat so layers run lengthwise along the ridges/thread for shear strength.
# Uses the repo's proven 30 deg auto tree-support recipe (keeps the 4 mm bore clear!) with a clean
# 0.16 mm Z-gap for easy same-filament PLA breakaway (no 5th PETG spool needed on a 4-colour AMS Lite).
BARB = dict(
    SOLID, **FINE,
    enable_support="1", support_type="tree(auto)", support_on_build_plate_only="0",
    support_threshold_angle="30", support_object_xy_distance="0.2",
    support_top_z_distance="0.16", support_interface_top_layers="2",
    overhang_1_4_speed="60", overhang_2_4_speed="30", overhang_3_4_speed="10",
)
SLICE = {
    "fit_test": dict(FINE, **SOLID),
    "piston": dict(FINE, **SOLID),
    "part_a_top": dict(FINE, **SOLID),
    "part_a_bot": dict(FINE, **SOLID),
    "cover_front": dict(FINE, **SOLID),
    "cover_back": dict(FINE, **SOLID),
    "valve_block": dict(FINE, **SOLID),
    "spool": dict(FINE, **SOLID, **BRIM),
    "crank_shaft_front": dict(SOLID),
    "eccentric": dict(SOLID),
    "spacer_shaft": dict(SOLID),
    "spacer_pin": dict(SOLID),
    "pin_cover": dict(SOLID),
    "flywheel": dict(SOLID),
    "tyre": dict(SOLID),
    "plaque": dict(FINE, **SOLID),
    "steam_connection": dict(FINE, **SOLID),
    "barb": BARB,
    "acrylic_jig": dict(SOLID),
}
FIT_PLATE = "Fit test"
FIRST = ("fit_test", "barb", "acrylic_jig")
OPTIONAL = ("cover_front",)                   # optional when cutting cover_front from 2 mm clear Lucite acrylic


def manifest(name, designs):
    count = {}
    for d in designs:
        src = sc.COPIES.get(d, d)
        count[src] = count.get(src, 0) + 1
    return {
        "name": name,
        "defaults": SLICE_ALL,
        "mixed_plates": [FIT_PLATE],
        "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
        "parts": [
            dict(
                {
                    "name": nm,
                    "title": title,
                    "stl": "../../stl/%s.stl" % nm,
                    "filament": FILAMENT[sc.LOOK[nm]],
                    "settings": SLICE.get(nm, {}),
                    "plate": FIT_PLATE if nm in FIRST else None,
                    "optional": nm in OPTIONAL,
                },
                **({"count": count[nm]} if count[nm] > 1 else {}),
            )
            for nm, title, note, hw in sc.PARTS
            if nm in count
        ],
    }


def write(name):
    printed = [nm for nm, title, note, hw in sc.PARTS if not hw]
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest(name, printed), f, indent=1)
