"""The assembly: every part inserted where it was modelled, the joints of the real engine, travel
limits, and three motion studies (ahead, astern, and reversing while running)."""
import json
import os

import gov_kin as gk
import governor as gov
import solidcraft as sc
from layout import *  # noqa: F401,F403
from crank import fly_radii
from fit_test import COUPONS
from valve_gear import DIE_LEN, SLOT_HALF

LOOSE = COUPONS + ("pto_pulley", "thread_test")      # printed, but not part of the engine
FIXED = ["cylinder", "legs", "glass", "gland_piston", "gland_valve", "barb", "frame",
         "pedestal_front", "pedestal_rear", "bracket", "bearing_front", "bearing_rear", "gov_stand", "gov_valve", "gov_barb", "gov_barb_2", "gov_pivot_rod"]
RIGID = [("flywheel", "crank_web"), ("flywheel", "return_crank"),
         ("flywheel", "flywheel_tyre"), ("flywheel", "tail_pin"), ("flywheel", "flywheel_weights"),
         ("crosshead", "piston_rod"), ("crosshead", "piston"),
         ("valve_knuckle", "valve_spindle"), ("valve_knuckle", "valve_driver"), ("valve_knuckle", "valve"),
         ("weigh_shaft", "lifting_arm"),
         ("gov_lay_shaft", "gov_pulley"), ("gov_lay_shaft", "gov_pinion"),
         ("gov_spindle", "gov_gear"), ("gov_spindle", "gov_cap"),
         ("gov_arm", "gov_ball"), ("gov_arm_2", "gov_ball_2"), ("gov_arm", "gov_ball_cap"), ("gov_arm_2", "gov_ball_cap_2"),
         ("gov_arm", "gov_steel_ball"), ("gov_arm_2", "gov_steel_ball_2"), ("gov_sleeve", "gov_collar")]
UP, BACK = [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]
FRONT = [0.0, -1.0, 0.0]     # joint axis toward the viewer: positive turns counter-clockwise as seen
JOINTS = []          # (part, part, joint name) for every moving joint
RUN_STEPS, RUN_TURNS = 72, 4    # the Running study: steps a turn (5 degrees each), and turns
RUN_ARM = 10.0                  # the governor's arms in it, degrees out from rest


def write():
    c = []
    rigid = RIGID + sc.SCREWED          # each part's screws ride with it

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
    rev("frame", "flywheel", (0, 0), "Crank")
    slide("frame", "crosshead", P["wrist"], "Crosshead slide")
    rev("crank_web", "conrod", P["crank"], "Big end")
    rev("crosshead", "conrod", P["wrist"], "Wrist pin")
    rev("return_crank", "ecc_rod", P["ecc"], "Eccentric pin")
    rev("bracket", "link", T, "Trunnion")
    rev("ecc_rod", "link", P["tail"], "Link tail pin")
    rev("link", "die_block", P["slot_c"], "Die in slot")
    rev("die_block", "radius_rod", P["D"], "Die pin")
    slide("cylinder", "valve_knuckle", P["K"], "Valve slide")
    rev("radius_rod", "valve_knuckle", P["K"], "Valve pin")
    rev("frame", "lever", H, "Reversing lever")
    rev("frame", "weigh_shaft", W, "Weigh shaft")
    rev("weigh_shaft", "reach_rod", P["P"], "Reach rod rear pin")
    rev("reach_rod", "lever", P["Q"], "Reach rod front pin")
    rev("lifting_arm", "lifting_link", P["A"], "Lifting pin upper")
    rev("lifting_link", "radius_rod", P["G"], "Lifting pin lower")
    # The governor. The belt turns the lay shaft the same way as the wheel, faster by the pulleys'
    # ratio; the bevel gears turn the spindle at half the lay shaft's speed (backward, as joints go: the
    # pinion meets the gear on the gear's front). The arms hang from the cap,
    # the links join them to the sleeve, and the sleeve slides on the spindle without turning on it.
    def rev3(a, b, pt, z, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type="revolute", a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(v) for v in pt], "z": z})

    rev3("gov_stand", "gov_lay_shaft", (gk.XG, gk.Y_BELT, gk.ZL), FRONT, "Governor lay shaft")
    rev3("gov_stand", "gov_spindle", (gk.XG, gk.YS, gov.Z_FOOT), UP, "Governor spindle")
    pv, lk, _ = gov.arm_pts()
    s = gov.sleeve_pin()
    for arm, lnk, turn, z in (("gov_arm", "gov_link", lambda q: q, FRONT), ("gov_arm_2", "gov_link_2", gov.turn, BACK)):
        rev3("gov_cap", arm, turn((pv[0], gk.YS, pv[1])), z, "Governor arm" + (", back" if arm.endswith("2") else ""))
        rev3(arm, lnk, turn((lk[0], gk.YS, lk[1])), z, "Governor link pin" + (", back" if arm.endswith("2") else ""))
        rev3("gov_sleeve", lnk, turn((s[0], gk.YS, s[1])), z, "Governor sleeve pin" + (", back" if arm.endswith("2") else ""))
    JOINTS.append(("gov_cap", "gov_sleeve", "Governor sleeve"))
    add("joint.as_built", type="slider", a="gov_cap", b="gov_sleeve", name="Governor sleeve",
        at={"occurrence": "gov_cap", "point": [gk.XG, gk.YS, r4(s[1])], "z": UP})
    # The spill valve's lever turns on its rod, and the point midway between its pins stays on the plane
    # midway up the sleeve's groove: that is all the groove asks of the pins.
    rev3("gov_valve", "gov_lever", (gov.PIVOT[0], gk.YS, gov.PIVOT[1]), FRONT, "Governor lever")
    JOINTS.append(("gov_collar", "gov_lever", "Governor fork"))
    add("joint.create", type="point_on_plane", name="Governor fork",
        a={"occurrence": "gov_collar", "point": [gk.XG, gk.YS, r4(gov.Z_PINS)], "z": UP},
        b={"occurrence": "gov_lever", "point": [gk.XG, gk.YS, r4(gov.Z_PINS)]})
    add("joint.motion_link", a="Crank", b="Governor lay shaft", ratio=r4(gk.WHEEL_PITCH / gk.STEPS[gk.STEP_USED]))
    add("joint.motion_link", a="Governor lay shaft", b="Governor spindle", ratio=r4(-gk.PINION / gk.GEAR))
    add("joint.limits", joint="Governor arm", min=0.0, max=r4(gk.TOP - gk.REST))

    over = THETA_R - THETA_F
    # Travel stops, so that dragging a part in the assembly ends where the printed engine does. The
    # lever goes no further than its two end holes. The die block stops where its ends meet the ends
    # of the slot, which is what stops the lever in the print if it is pushed past an end hole.
    add("joint.limits", joint="Reversing lever", min=r4(min(0.0, over)), max=r4(max(0.0, over)))
    stop = SLOT_HALF - DIE_LEN / 2
    add("joint.limits", joint="Die in slot", min=r4(math.degrees((-stop - P["u"]) / kin.RHO)),
        max=r4(math.degrees((stop - P["u"]) / kin.RHO)))
    # Running: the whole engine turning ahead at a steady speed, the governor's balls part way out. It
    # ends exactly where it starts, so played on a loop it runs without a jump. It is listed first.
    add("motion.study", name="Running", steps=RUN_STEPS * RUN_TURNS,
        keys=[{"joint": "Crank", "points": [[0, 0], [RUN_STEPS * RUN_TURNS, -360 * RUN_TURNS]]},
              {"joint": "Reversing lever", "points": [[0, 0], [RUN_STEPS * RUN_TURNS, 0]]},
              {"joint": "Governor arm", "points": [[0, RUN_ARM], [RUN_STEPS * RUN_TURNS, RUN_ARM]]}])
    add("motion.study", name="Ahead", steps=144,
        keys=[{"joint": "Crank", "points": [[0, 0], [144, -720]]},
              {"joint": "Reversing lever", "points": [[0, 0], [144, 0]]}])
    add("motion.study", name="Astern", steps=144,
        keys=[{"joint": "Crank", "points": [[0, 0], [144, 720]]},
              {"joint": "Reversing lever", "points": [[0, over], [144, over]]}])
    add("motion.study", name="Reversing", steps=240,
        keys=[{"joint": "Crank", "points": [[0, 0], [90, -540], [150, -540], [240, 0]]},
              {"joint": "Reversing lever", "points": [[0, 0], [90, 0], [150, over], [240, over]]}])
    # the engine gathering speed: the balls fly out, then fall back as it slows
    add("motion.study", name="Governor", steps=240,
        keys=[{"joint": "Crank", "points": [[0, 0], [240, -1440]]},
              {"joint": "Reversing lever", "points": [[0, 0], [240, 0]]},
              {"joint": "Governor arm", "points": [[0, 0], [60, 0], [120, r4(gk.TOP - gk.REST)], [180, r4(gk.TOP - gk.REST)],
                                                   [240, 0]]}])
    with open(os.path.join(sc.BUILD, "assembly.json"), "w") as f:
        json.dump({"commands": c}, f, indent=1)
    # what verify.py and report.py need to know about the engine
    with open(os.path.join(sc.BUILD, "model.json"), "w") as f:
        json.dump({"owner": OWNER, "fixed": ["base"] + FIXED, "rigid": rigid, "joints": JOINTS,
                   "fasteners": sc.FASTENERS,
                   "wheel": {"parts": ["flywheel", "flywheel_tyre"], "weights": int(WEIGHTS), "weight_g": WEIGHT_G,
                             "weight_r": fly_radii()[2] + WEIGHT_T / 2}}, f, indent=1)
