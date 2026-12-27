"""Bambu Studio print-plate manifests for Option A (100% support-free!):
  1. build/plates.json        — Color-coded plates (1 filament per plate on A1, OR fewest multi-color
                                plates on P3C with `--printer P3C --mixed`!).
  2. build/plates_packed.json — Single-filament jam-packed prototype plates (zero TPU, zero filament
                                swaps — crams the entire engine onto minimal 256 x 256 mm beds for
                                fast unattended test printing on A1 or P3C!).
"""
import json
import os

import solidcraft as sc
from layout import COLOURS
from fit_test import COUPONS

FILAMENTS = [
    ("Cast iron", COLOURS["iron"], "PLA"),
    ("Steel grey", COLOURS["steel"], "PLA"),
    ("Red", COLOURS["red"], "PLA"),
    ("Black", COLOURS["black"], "PLA"),
    ("Brass", COLOURS["brass"], "PLA"),
    ("TPU black", COLOURS["black"], "TPU"),
]
FILAMENT = {
    "iron": "Cast iron",
    "cylinder": "Steel grey",
    "steel": "Steel grey",
    "red": "Red",
    "black": "Black",
    "brass": "Brass",
}
TPU_PARTS = {"head_gasket", "window_gasket"}

SLICE_ALL = {"wall_loops": "3", "sparse_infill_density": "20%", "brim_type": "no_brim"}
BRIM = {"brim_type": "outer_only", "brim_width": "5"}
FINE = {"layer_height": "0.12"}
SOLID = {"sparse_infill_density": "100%"}

SLICE = {
    "base": BRIM,
    "cylinder": dict(FINE, ironing_type="topmost"),
    "cylinder_cap": dict(FINE, wall_loops="4"),
    "piston": FINE,
    "flywheel": SOLID,
    "flywheel_tyre": SOLID,
    "barb": dict(SOLID, **FINE),
    "gland_valve": BRIM,
    "crosshead": BRIM,
    "valve_knuckle": BRIM,
    "head_gasket": dict(SOLID, layer_height="0.20"),
    "window_gasket": dict(SOLID, layer_height="0.20"),
    "plaque": dict(SOLID, **FINE, ironing_type="topmost"),
    "window_gasket_template": dict(SOLID, layer_height="0.20"),
    "head_gasket_template": dict(SOLID, layer_height="0.20"),
    "rod_stop": SOLID,
    "fit_pin": SOLID,
    "fit_bore": FINE,
}
FIT_PLATE = "Fit test & templates"
GASKET_PLATE = "TPU gaskets"
FIRST = COUPONS + ("piston",)
OPTIONAL = ("barb", "pto_pulley")


def plate_color(nm):
    if nm in FIRST:
        return FIT_PLATE
    if nm in TPU_PARTS:
        return GASKET_PLATE
    return None


def write(name):
    printed = [nm for nm, title, note, hw in sc.PARTS if not hw]

    # 1. Standard color-coded manifest (works both 1-color-per-plate on A1 AND --mixed on P3C!)
    parts_color = []
    for nm, title, note, hw in sc.PARTS:
        if nm not in printed:
            continue
        fil = "TPU black" if nm in TPU_PARTS else FILAMENT[sc.LOOK[nm]]
        parts_color.append({
            "name": nm,
            "title": title,
            "stl": "../../stl/%s.stl" % nm,
            "filament": fil,
            "settings": SLICE.get(nm, {}),
            "plate": plate_color(nm),
            "optional": nm in OPTIONAL,
        })
    manifest_color = {
        "name": name,
        "defaults": SLICE_ALL,
        "mixed_plates": [FIT_PLATE, GASKET_PLATE],
        "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
        "parts": parts_color,
    }
    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump(manifest_color, f, indent=1)

    # 2. Jam-packed single-filament prototype manifest (NO TPU — uses gasket cutting templates on Plate 1,
    #    crams the entire engine onto minimal 256 x 256 mm beds for fast unattended A1 / P3C test prints!)
    parts_packed = []
    for nm, title, note, hw in sc.PARTS:
        if nm not in printed or nm in TPU_PARTS:
            continue
        parts_packed.append({
            "name": nm,
            "title": title,
            "stl": "../../stl/%s.stl" % nm,
            "filament": "Prototype PLA",
            "settings": SLICE.get(nm, {}),
            "plate": FIT_PLATE if nm in FIRST else None,
            "optional": nm in OPTIONAL,
        })
    manifest_packed = {
        "name": name + "-packed",
        "defaults": SLICE_ALL,
        "mixed_plates": [FIT_PLATE],
        "filaments": [{"name": "Prototype PLA", "colour": COLOURS["steel"], "type": "PLA"}],
        "parts": parts_packed,
    }
    with open(os.path.join(sc.BUILD, "plates_packed.json"), "w") as f:
        json.dump(manifest_packed, f, indent=1)
