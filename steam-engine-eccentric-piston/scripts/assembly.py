"""Assembly of the 2x Imperial Hedin Eccentric-Piston Steam Engine — true 1-DOF closed-loop mechanism.

Driving the single revolute joint "Crank" (in SolidCraft Play mode, motion studies, or interactive
mouse dragging on the flywheel) moves the ENTIRE engine continuously:
  - Crankshaft + coupling + flywheel + tyre + 40 wheel weights + eccentric
  - Front & back parallelogram connecting rods + guide arms + piston axle + axle cranks + eccentric piston
  - Flat eccentric strap + hanging fulcrum link + bell-crank lever pair + spool valve
"""
import json
import os

import solidcraft as sc
import kin
from layout import *  # noqa: F401,F403

S0 = kin.solve(0.0)
LOOSE = ("fit_test", "acrylic_jig")

FIXED = [
    "stand_front", "stand_rear", "sub_base", "plaque",
    "frame_left", "frame_right", "part_a_top", "part_a_bot",
    "cover_front", "cover_back", "bearing_front", "bearing_back",
    "brg_crank_front", "brg_crank_back",
    "valve_block", "bracket", "flywheel_bearing",
    "brg_fly_front", "brg_fly_rear",
    "steam_connection", "barb",
    "pivot_pin_brk",
]

CRANK_GROUP = [
    "crankshaft",
    "crank_shaft_front", "crank_shaft_back",
    "crank_pin_sf", "crank_pin_sb",
    "coupling", "flywheel_shaft",
    "flywheel", "tyre", "flywheel_weights",
    "eccentric",
    "spacer_shaft", "spacer_shaft_2", "spacer_shaft_3", "spacer_shaft_4",
    "spacer_pin", "spacer_pin_2", "pin_cover",
]

ARM_GROUP = [
    "arm_front", "arm_back",
    "brg_arm_f_bot", "brg_arm_f_top", "brg_arm_b_bot", "brg_arm_b_top",
    "spacer_shaft_5", "spacer_shaft_6", "spacer_shaft_7", "spacer_shaft_8",
]

# In the real engine, the piston, 5 mm brass axle, and both axle cranks are locked together and turn 1:1
# with the crankshaft while rotating inside the guide arms' upper 685ZZ bearings.
PISTON_GROUP = [
    "piston", "axle",
    "crank_axle_front", "crank_axle_back",
    "crank_pin_af", "crank_pin_ab",
    "pin_cover_2", "pin_cover_3",
    "spacer_pin_3", "spacer_pin_4",
]

ROD_FRONT_GROUP = ["rod_front", "brg_rod_f_bot", "brg_rod_f_top"]
ROD_BACK_GROUP = ["rod_back", "brg_rod_b_bot", "brg_rod_b_top"]

LEVER_GROUP = [
    "lever_front", "lever_back",
    "pivot_pin_mid", "pivot_pin_eye", "pivot_pin_str",
]

# Intentional press-fit & meshed helical threads (as on opposed-piston):
FITS = [
    ("Flywheel", "Flywheel tyre", 25.0),     # tyre presses over 40 small grip ribs behind weight channel
    ("Steam connection", "Hose barb", 0.5),  # meshed modelled M8x1.25 / M7.6x1.25 threads
]

AXIS_Y = [0.0, 1.0, 0.0]
TURNS = 1
STEPS = 72
JOINTS = []


def _present(names, lst):
    s = set(names)
    return [x for x in lst if x in s]


def wheel_spec(names):
    """What report.py weighs as the flywheel: the printed wheel, its tyre, and the 40 steel weights."""
    if "flywheel" not in names:
        return None
    import flywheel
    return {"parts": ["flywheel", "tyre"], "weights": int(WEIGHTS), "weight_g": WEIGHT_G,
            "weight_r": flywheel.FLOOR + WEIGHT_T / 2.0}


def write():
    c = []
    names = [nm for nm, title, note, hw in PARTS]
    fixed = _present(names, FIXED)
    cg = _present(names, CRANK_GROUP)
    ag = _present(names, ARM_GROUP)
    pg = _present(names, PISTON_GROUP)
    rfg = _present(names, ROD_FRONT_GROUP)
    rbg = _present(names, ROD_BACK_GROUP)
    lg = _present(names, LEVER_GROUP)
    rigid = ([(cg[0], b) for b in cg[1:]] +
             [(ag[0], b) for b in ag[1:]] +
             [(pg[0], b) for b in pg[1:]] +
             [(rfg[0], b) for b in rfg[1:]] +
             [(rbg[0], b) for b in rbg[1:]] +
             [(lg[0], b) for b in lg[1:]] +
             sc.SCREWED)

    def add(command, **params):
        c.append({"command": command, "params": params})

    for name in names:
        if name not in LOOSE:
            add("component.insert_design", path="../../solidcraft/%s.solidcraft" % name,
                name=name, parent="root")
    add("occurrence.ground", occurrence="baseplate", grounded=True)
    for b in fixed:
        add("joint.as_built", type="rigid", a="baseplate", b=b, name="%s fixed" % b)
    for a, b in rigid:
        add("joint.as_built", type="rigid", a=a, b=b, name="%s on %s" % (b, a))

    def joint(kind, a, b, pt, axis, name, x_axis=None):
        JOINTS.append((a, b, name))
        at = {"occurrence": a, "point": [r4(v) for v in pt], "z": axis}
        if x_axis is not None:
            at["x"] = x_axis
        add("joint.as_built", type=kind, a=a, b=b, name=name, at=at)

    ax, az = S0["axle"]
    qx, qz = S0["piston"]
    p1_s, p1_a = S0["pins"]["shaft1"], S0["pins"]["axle1"]
    p2_s, p2_a = S0["pins"]["shaft2"], S0["pins"]["axle2"]
    b_pt = kin.BRACKET_PIVOT
    m_pt = S0["lever_m"]
    s_pt = S0["spool_eye"]
    r_pt = S0["lever_r"]
    o_pt = S0["ecc_hub"]
    ym = mm(Y_MID)

    # --- Main eccentric-piston closed-loop mechanism (1 DOF driven by "Crank") ---
    joint("revolute", "baseplate", "crankshaft", (0.0, ym, mm(float(Z_CRANK))), AXIS_Y, "Crank")
    joint("revolute", "baseplate", "arm_front", (0.0, ym, mm(float(Z_CRANK))), AXIS_Y, "Arm")
    joint("revolute", "arm_front", "piston", (mm(ax), ym, mm(az)), AXIS_Y, "Axle")
    # Piston centre Q slides vertically along X = 0 while rotating about +Y inside the rectangular chamber
    joint("pin_slot", "baseplate", "piston", (mm(qx), ym, mm(qz)), AXIS_Y, "Chamber", x_axis=[0.0, 0.0, 1.0])
    # Both parallelogram connecting rods (90 deg apart -> no dead centres!)
    joint("revolute", "crank_shaft_front", "rod_front", (mm(p1_s[0]), ym, mm(p1_s[1])), AXIS_Y, "Rod front bottom")
    joint("revolute", "crank_axle_front", "rod_front", (mm(p1_a[0]), ym, mm(p1_a[1])), AXIS_Y, "Rod front top")
    joint("revolute", "crank_shaft_back", "rod_back", (mm(p2_s[0]), ym, mm(p2_s[1])), AXIS_Y, "Rod back bottom")
    joint("revolute", "crank_axle_back", "rod_back", (mm(p2_a[0]), ym, mm(p2_a[1])), AXIS_Y, "Rod back top")

    # --- Valve gear closed-loop mechanism (driven automatically by the eccentric on Crank) ---
    joint("revolute", "eccentric", "strap", (mm(o_pt[0]), ym, mm(o_pt[1])), AXIS_Y, "Strap")
    joint("revolute", "strap", "lever_front", (mm(r_pt[0]), ym, mm(r_pt[1])), AXIS_Y, "Strap pin")
    joint("revolute", "bracket", "link", (mm(b_pt[0]), ym, mm(b_pt[1])), AXIS_Y, "Link top")
    joint("revolute", "link", "lever_front", (mm(m_pt[0]), ym, mm(m_pt[1])), AXIS_Y, "Link bottom")
    joint("revolute", "lever_front", "spool", (mm(s_pt[0]), ym, mm(s_pt[1])), AXIS_Y, "Spool pin")
    joint("slider", "valve_block", "spool", (mm(s_pt[0]), ym, mm(s_pt[1])), [0.0, 0.0, 1.0], "Spool")

    # Motion study for continuous Play mode (2 full turns = 720 deg in 144 steps = 5 deg/frame)
    add("motion.study", name="Running", steps=STEPS,
        keys=[{"joint": "Crank", "points": [[0, 0], [STEPS, 360 * TURNS]]}])

    with open(os.path.join(sc.BUILD, "assembly.json"), "w") as f:
        json.dump({"commands": c}, f, indent=1)
    with open(os.path.join(sc.BUILD, "model.json"), "w") as f:
        json.dump({
            "owner": OWNER,
            "fixed": ["baseplate"] + fixed,
            "rigid": rigid,
            "joints": JOINTS,
            "fits": FITS,
            "fasteners": sc.FASTENERS,
            "wheel": wheel_spec(names),
        }, f, indent=1)
