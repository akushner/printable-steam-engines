"""SolidCraft assembly for Option A (High-Mounted Walschaerts Horizontal Cutaway Engine):
every part inserted in place, exact revolute & slider joints, travel stops, and Ahead / Astern /
Reversing motion studies."""
import json
import os

import solidcraft as sc
from layout import *  # noqa: F401,F403
from crank import fly_radii
from fit_test import COUPONS
from valve_gear import DIE_LEN, SLOT_HALF

LOOSE = COUPONS + ("pto_pulley",)       # printed helpers, not mounted on the engine itself
FIXED = [
    "cylinder", "cylinder_cap", "head_gasket", "window_gasket", "glass", "window_frame",
    "legs", "plaque", "gland_piston", "gland_valve", "barb",
    "frame", "pedestal_front", "cap_front", "pedestal_rear", "cap_rear",
    "bearing_front", "bearing_rear",
]
RIGID = [
    ("flywheel", "crankshaft"),
    ("flywheel", "crank_web"),
    ("flywheel", "front_spacer"),
    ("flywheel", "return_crank"),
    ("flywheel", "flywheel_tyre"),
    ("flywheel", "flywheel_weights"),
    ("crosshead", "piston_rod"),
    ("crosshead", "piston"),
    ("valve_knuckle", "valve_spindle"),
    ("valve_knuckle", "valve_driver"),
    ("valve_knuckle", "valve"),
]
FRONT = [0.0, -1.0, 0.0]     # joint axis toward viewer: positive angle turns CCW as seen from front
JOINTS = []


def write():
    c = []
    rigid = RIGID + sc.SCREWED

    def add(command, **params):
        c.append({"command": command, "params": params})

    for name, title, note, hw in PARTS:
        if name in LOOSE:
            continue
        add("component.insert_design", path="../../solidcraft/%s.solidcraft" % name, name=name, parent="root")
    add("occurrence.ground", occurrence="base", grounded=True)
    for b in FIXED:
        add("joint.as_built", type="rigid", a="base", b=b, name="%s fixed" % b)
    for a, b in rigid:
        add("joint.as_built", type="rigid", a=a, b=b, name="%s on %s" % (b, a))

    def rev(a, b, pt, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type="revolute", a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(pt[0]), 0.0, r4(pt[1] + ZA)], "z": FRONT})

    def slide(a, b, pt, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type="slider", a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(pt[0]), 0.0, r4(pt[1] + ZA)], "z": [1.0, 0.0, 0.0]})

    P = POSE
    rev("frame", "flywheel", (0.0, 0.0), "Crank")
    slide("frame", "crosshead", P["wrist"], "Crosshead slide")
    rev("crank_web", "conrod", P["crank"], "Big end")
    rev("crosshead", "conrod", P["wrist"], "Wrist pin")
    rev("return_crank", "ecc_rod", P["ecc"], "Eccentric pin")
    rev("frame", "link", T, "Trunnion")
    rev("ecc_rod", "link", P["tail"], "Link tail pin")
    rev("link", "die_block", P["slot_c"], "Die in slot")
    rev("die_block", "radius_rod", P["D"], "Die pin")
    slide("cylinder", "valve_knuckle", P["K"], "Valve slide")
    rev("radius_rod", "valve_knuckle", P["K"], "Valve pin")
    rev("frame", "lever", W, "Reversing lever")
    rev("lever", "lifting_link", P["A"], "Lifting pin upper")
    rev("lifting_link", "radius_rod", P["G"], "Lifting pin lower")

    over = THETA_R - THETA_F
    mid_ang = THETA_M - THETA_F
    # Detent-lock parameters + Configurations!
    # Default active config "Ahead (locked)" locks Reversing lever at 0 deg so dragging the flywheel by
    # hand spins the engine smoothly with ZERO lever flop! Switch configs to "Mid (locked)", "Astern (locked)",
    # or "Free lever" in one click; all motion studies automatically switch to "Free lever" at step 0!
    add("parameters.add", name="lever_min", expression="0", unit="deg",
        comment="Reversing lever lower limit (0 in Ahead locked; -39.89 in Astern/Free)")
    add("parameters.add", name="lever_max", expression="0", unit="deg",
        comment="Reversing lever upper limit (0 in Ahead/Free; -39.89 in Astern locked)")
    add("joint.limits", joint="Reversing lever", min="lever_min", max="lever_max")
    add("config.configure", params=["lever_min", "lever_max"])
    add("config.row", name="Default", rename="Ahead (locked)")
    add("config.row", name="Mid (locked)", values={"param:lever_min": str(r4(mid_ang)), "param:lever_max": str(r4(mid_ang))})
    add("config.row", name="Astern (locked)", values={"param:lever_min": str(r4(over)), "param:lever_max": str(r4(over))})
    add("config.row", name="Free lever", values={"param:lever_min": str(r4(min(0.0, over))), "param:lever_max": str(r4(max(0.0, over)))})

    stop = SLOT_HALF - DIE_LEN / 2
    add("joint.limits", joint="Die in slot",
        min=r4(math.degrees((-stop - P["u"]) / kin.RHO)),
        max=r4(math.degrees((stop - P["u"]) / kin.RHO)))

    # Continuous 4-turn seamless loop (listed first, works from any active configuration!)
    add("motion.study", name="Running", steps=288,
        configs=[{"step": 0, "config": "Ahead (locked)"}],
        keys=[{"joint": "Crank", "points": [[0, 0], [288, -1440]]},
              {"joint": "Reversing lever", "points": [[0, 0], [288, 0]]}])
    add("motion.study", name="Ahead", steps=144,
        configs=[{"step": 0, "config": "Ahead (locked)"}],
        keys=[{"joint": "Crank", "points": [[0, 0], [144, -720]]},
              {"joint": "Reversing lever", "points": [[0, 0], [144, 0]]}])
    add("motion.study", name="Astern", steps=144,
        configs=[{"step": 0, "config": "Free lever"}],
        keys=[{"joint": "Crank", "points": [[0, 0], [144, 720]]},
              {"joint": "Reversing lever", "points": [[0, over], [144, over]]}])
    add("motion.study", name="Reversing", steps=240,
        configs=[{"step": 0, "config": "Free lever"}],
        keys=[{"joint": "Crank", "points": [[0, 0], [90, -540], [150, -540], [240, 0]]},
              {"joint": "Reversing lever", "points": [[0, 0], [90, 0], [150, over], [240, over]]}])

    with open(os.path.join(sc.BUILD, "assembly.json"), "w") as f:
        json.dump({"commands": c}, f, indent=1)
    with open(os.path.join(sc.BUILD, "model.json"), "w") as f:
        json.dump({
            "owner": OWNER,
            "fixed": ["base"] + FIXED,
            "rigid": rigid,
            "joints": JOINTS,
            "fasteners": sc.FASTENERS,
            "wheel": {
                "parts": ["flywheel", "flywheel_tyre"],
                "weights": int(WEIGHTS),
                "weight_g": WEIGHT_G,
                "weight_r": fly_radii()[2] + WEIGHT_T / 2,
            },
        }, f, indent=1)
