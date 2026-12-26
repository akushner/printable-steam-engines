"""The assembly: every part inserted where it was modelled, the pins and pivots as joints, and a motion
study of the engine running.

The crank is the one driven joint. Each side is then a chain: crank throw, eccentric rod, rocker arm
(on its pivot), piston rod, piston (sliding along the cylinder)."""
import json
import os

import solidcraft as sc
from layout import *  # noqa: F401,F403

BASE = "foot"
FIXED = ["column", "cyl_block", "tube_r", "tube_l", "tube_retainer_r", "tube_retainer_l",
         "oring_tube_l", "oring_tube_r", "oring_block", "bushing_r", "bushing_l",
         "bearing_front", "chest_cover", "barb", "bearing_rear", "oring_cover", "seal_washer"]
# what turns with the shaft (and, below, everything the flywheel module makes)
TURNING = ["crank_hub", "crank_web", "crank_cap", "valve_driver", "valve_disc"]
RIGID = [("ecc_rod_r", "bearing_rod_r"), ("ecc_rod_r", "rod_cheek_r"), ("ecc_rod_l", "bearing_rod_l"),
         ("ecc_rod_l", "rod_cheek_l"), ("arm_r", "pin_mid_r"), ("arm_r", "pin_top_r"), ("arm_l", "pin_mid_l"),
         ("arm_l", "pin_top_l"), ("piston_rod_r", "pin_wrist_r"), ("piston_rod_l", "pin_wrist_l")]
LOOSE_MODULES = ("fit_test",)     # printed, but not part of the engine
LOOSE_PARTS = ("valve_shim",)     # printed timing spacer shim, not assembled inside the running engine
# Pins and press-fit bearings/set screws that intentionally engage by a controlled sliver:
FITS = [("Shaft", "Crank hub", 16.0), ("Shaft", "Valve disc", 3.0), ("Shaft", "Valve driver", 8.0),
        ("Shaft", "Seal washer", 3.0), ("Shaft", "Flywheel", 22.0),
        ("Shaft", "M3 x 8, set screw on the shaft's flat", 5.0),
        ("Shaft", "M3 x 8, set screw on the shaft's flat 1", 5.0),
        ("Shaft", "M3 x 8, set screw on the shaft", 5.0),
        ("Flywheel", "Flywheel tyre", 4.5),
        ("Bearing 687ZZ, right rod", "Crank hub", 3.0), ("Bearing 687ZZ, left rod", "Crank web", 3.0),
        ("Chest cover", "Hose barb", 12.0)]
for _s in ("right", "left"):
    FITS += [("Middle pin, " + _s, "Rocker arm, " + _s, 2.5), ("Middle pin, " + _s, "Eccentric rod, " + _s, 4.0),
             ("Middle pin, " + _s, "Fork cheek, " + _s, 3.0), ("Top pin, " + _s, "Rocker arm, " + _s, 2.5),
             ("Top pin, " + _s, "Piston rod, " + _s, 4.5), ("Wrist pin, " + _s, "Piston, " + _s, 20.0),
             ("Wrist pin, " + _s, "Piston rod, " + _s, 2.5)]
FRONT = [0.0, -1.0, 0.0]
ALONG = [1.0, 0.0, 0.0]
TURNS = 2                         # the motion study: this many turns ...
STEPS = 144                       # ... in this many steps
JOINTS = []


def wheel_spec(names):
    """What report.py weighs as the flywheel: the printed wheel and its sleeve, and the steel in the rim."""
    if "flywheel" not in names:
        return None
    import flywheel
    return {"parts": ["flywheel", "tyre"], "weights": int(WEIGHTS), "weight_g": WEIGHT_G,
            "weight_r": flywheel.FLOOR + WEIGHT_T / 2}


def write(module_of):
    c = []
    names = [nm for nm, title, note, hw in PARTS]
    loose = [nm for nm in names if module_of.get(nm) in LOOSE_MODULES or nm in LOOSE_PARTS]
    wheel = [nm for nm in names if module_of.get(nm) == "flywheel" and not nm.endswith("_screws")]
    turning = [t for t in TURNING + wheel if t in names]
    rigid = [("shaft", t) for t in turning] + [r for r in RIGID if r[1] in names] + sc.SCREWED

    def add(command, **params):
        c.append({"command": command, "params": params})

    for nm in names:
        if nm not in loose:
            add("component.insert_design", path="../../solidcraft/%s.solidcraft" % nm, name=nm, parent="root")
    add("occurrence.ground", occurrence=BASE, grounded=True)
    fixed = [b for b in FIXED if b in names]
    for b in fixed:
        add("joint.as_built", type="rigid", a=BASE, b=b, name="%s fixed" % b)
    for a, b in rigid:
        if a not in loose and b not in loose:
            add("joint.as_built", type="rigid", a=a, b=b, name="%s on %s" % (b, a))

    def joint(kind, a, b, pt, z, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type=kind, a=a, b=b, name=name, at={"occurrence": a, "point": [r4(v) for v in pt], "z": z})

    joint("revolute", "column", "shaft", (0.0, 0.0, ZS), FRONT, "Crank")
    for side, s, brg, on in ((1, "r", Y_BRG1, "crank_hub"), (-1, "l", Y_BRG2, "crank_web")):
        y_rod = 0.5 * (brg[0] + brg[1])
        k = linkage(PHI0, side)
        word = "right" if side > 0 else "left"
        joint("revolute", on, "ecc_rod_" + s, (k["E"][0], y_rod, k["E"][1]), FRONT, "Big end, " + word)
        joint("revolute", "arm_" + s, "ecc_rod_" + s, (k["M"][0], Y_ARM, k["M"][1]), FRONT, "Middle pin, " + word)
        joint("revolute", "bushing_" + s, "arm_" + s, (side * PIVOT_X, Y_ARM, ZP), FRONT, "Pivot, " + word)
        joint("revolute", "arm_" + s, "piston_rod_" + s, (k["T"][0], Y_ARM, k["T"][1]), FRONT, "Top pin, " + word)
        joint("revolute", "piston_" + s, "piston_rod_" + s, (k["W"][0], YC, k["W"][1]), FRONT, "Wrist pin, " + word)
        joint("slider", "cyl_block", "piston_" + s, (k["W"][0], YC, ZC), ALONG, "Piston, " + word)
    add("motion.study", name="Running", steps=STEPS, keys=[{"joint": "Crank", "points": [[0, 0], [STEPS, -360 * TURNS * TURN]]}])
    with open(os.path.join(sc.BUILD, "assembly.json"), "w") as f:
        json.dump({"commands": c}, f, indent=1)
    with open(os.path.join(sc.BUILD, "model.json"), "w") as f:
        json.dump({"owner": OWNER, "fixed": [BASE] + fixed, "rigid": rigid, "joints": JOINTS, "fits": FITS,
                   "fasteners": sc.FASTENERS, "wheel": wheel_spec(names)}, f, indent=1)
