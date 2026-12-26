"""SolidCraft assembly for Option B (Hackworth Radial Valve Gear Horizontal Cutaway Engine):
every part inserted in place, exact 11-joint kinematic loop (pure straight slider for slide_block!),
detent-locked Configurations, and Running / Ahead / Astern / Reversing motion studies."""
import json
import os

import solidcraft as sc
from layout import *  # noqa: F401,F403
from crank import fly_radii
from fit_test import COUPONS
from valve_gear import DIE_LEN, SLOT_HALF

LOOSE = COUPONS + ("pto_pulley",)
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

    def slide(a, b, pt, axis, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type="slider", a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(pt[0]), 0.0, r4(pt[1] + ZA)], "z": axis})

    Q = POSE
    ux, uz = Q["slot_dir"]
    rev("frame", "flywheel", (0.0, 0.0), "Crank")
    slide("frame", "crosshead", Q["wrist"], [1.0, 0.0, 0.0], "Crosshead slide")
    rev("crank_web", "conrod", Q["crank"], "Big end")
    rev("crosshead", "conrod", Q["wrist"], "Wrist pin")
    rev("frame", "guide", P, "Reversing lever")
    rev("return_crank", "ecc_rod", Q["ecc"], "Eccentric pin")
    slide("guide", "slide_block", Q["S"], [r4(ux), 0.0, r4(uz)], "Slide in guide")
    rev("slide_block", "ecc_rod", Q["S"], "Eccentric top pin")
    rev("slide_block", "valve_rod", Q["S"], "Valve rod pin")
    slide("cylinder", "valve_knuckle", Q["K"], [1.0, 0.0, 0.0], "Valve slide")
    rev("valve_rod", "valve_knuckle", Q["K"], "Valve pin")

    # Rotation CCW from Ahead (+24.5 deg): Mid = +24.5 deg, Astern = +49.0 deg!
    mid_ang = BETA_F - BETA_M
    over = BETA_F - BETA_R
    add("parameters.add", name="lever_min", expression="0", unit="deg",
        comment="Reversing guide lower limit (0 in Ahead locked; +49 in Astern locked)")
    add("parameters.add", name="lever_max", expression="0", unit="deg",
        comment="Reversing guide upper limit (0 in Ahead locked; +49 in Astern/Free)")
    add("joint.limits", joint="Reversing lever", min="lever_min", max="lever_max")
    add("config.configure", params=["lever_min", "lever_max"])
    add("config.row", name="Default", rename="Ahead (locked)")
    add("config.row", name="Mid (locked)", values={"param:lever_min": str(r4(mid_ang)), "param:lever_max": str(r4(mid_ang))})
    add("config.row", name="Astern (locked)", values={"param:lever_min": str(r4(over)), "param:lever_max": str(r4(over))})
    add("config.row", name="Free lever", values={"param:lever_min": str(r4(min(0.0, over))), "param:lever_max": str(r4(max(0.0, over)))})

    stop = SLOT_HALF - DIE_LEN / 2
    add("joint.limits", joint="Slide in guide", min=r4(-stop - Q["s"]), max=r4(stop - Q["s"]))

    # Motion studies (listed with seamless 4-turn Running loop first!)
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
