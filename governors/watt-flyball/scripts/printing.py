"""Bambu Studio print-plate manifests for governors/watt-flyball/ (100% support-free!):
  1. build/plates.json        — Color-coded plates (A1 single-filament per plate, OR P3C --mixed!)
  2. build/plates_packed.json — Single-filament jam-packed prototype plate (1 plate! Zero TPU!)
"""
import json
import os

import solidcraft as sc
from layout import COLOURS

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
    "steel": "Steel grey",
    "red": "Red",
    "black": "Black",
    "brass": "Brass",
}
TPU_PARTS = {"gov_window_gasket"}
SLICE_ALL = {"wall_loops": "3", "sparse_infill_density": "20%", "brim_type": "no_brim"}
FINE = {"layer_height": "0.12"}
SOLID = {"sparse_infill_density": "100%"}
SLICE = {
    "gov_valve_body": dict(FINE, wall_loops="4"),
    "gov_barrel": dict(FINE, **SOLID),
    "gov_sleeve": dict(FINE, **SOLID),
    "gov_sleeve_collar": dict(FINE, **SOLID),
    "gov_yoke_front": SOLID,
    "gov_ball": SOLID,
    "gov_ball_cap": SOLID,
    "gov_pulley": SOLID,
    "gov_pto_pulley": SOLID,
    "gov_window_gasket": dict(SOLID, layer_height="0.20"),
    "gov_window_gasket_template": dict(SOLID, layer_height="0.20"),
}


def write(name):
    count = {}
    for nm, title, note, hw in sc.PARTS:
        if hw:
            continue
        src = sc.COPIES.get(nm, nm)
        count[src] = count.get(src, 0) + 1

    parts_color = []
    for nm, title, note, hw in sc.PARTS:
        if nm not in count:
            continue
        fil = "TPU black" if nm in TPU_PARTS else FILAMENT[sc.LOOK[nm]]
        entry = {
            "name": nm,
            "title": title,
            "stl": "../../stl/%s.stl" % nm,
            "filament": fil,
            "settings": SLICE.get(nm, {}),
            "plate": "TPU gasket" if nm in TPU_PARTS else None,
            "optional": False,
        }
        if count[nm] > 1:
            entry["count"] = count[nm]
        parts_color.append(entry)

    with open(os.path.join(sc.BUILD, "plates.json"), "w") as f:
        json.dump({
            "name": name,
            "defaults": SLICE_ALL,
            "mixed_plates": ["TPU gasket"],
            "filaments": [{"name": n, "colour": c, "type": t} for n, c, t in FILAMENTS],
            "parts": parts_color,
        }, f, indent=1)

    parts_packed = []
    for nm, title, note, hw in sc.PARTS:
        if nm not in count or nm in TPU_PARTS:
            continue
        entry = {
            "name": nm,
            "title": title,
            "stl": "../../stl/%s.stl" % nm,
            "filament": "Prototype PLA",
            "settings": SLICE.get(nm, {}),
            "plate": None,
            "optional": False,
        }
        if count[nm] > 1:
            entry["count"] = count[nm]
        parts_packed.append(entry)

    with open(os.path.join(sc.BUILD, "plates_packed.json"), "w") as f:
        json.dump({
            "name": name + "-packed",
            "defaults": SLICE_ALL,
            "mixed_plates": [],
            "filaments": [{"name": "Prototype PLA", "colour": COLOURS["steel"], "type": "PLA"}],
            "parts": parts_packed,
        }, f, indent=1)
