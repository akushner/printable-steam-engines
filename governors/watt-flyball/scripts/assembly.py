"""SolidCraft assembly for the standalone Modular Watt Flyball Governor (governors/watt-flyball/):
every part inserted in place, exact spindle + flyball + sleeve + lever + tie-link + rotary barrel
joints, plus a live Governing motion study showing the balls rising while spinning AND rotating
the brass throttle barrel visibly behind the clear front acrylic window!"""
import json
import os

import solidcraft as sc
from layout import *  # noqa: F401,F403

LOOSE = ("gov_pto_pulley", "gov_pto_pulley_screws", "gov_window_gasket_template")
FIXED = [
    "gov_bridge", "gov_bearing_lower", "gov_bearing_upper",
    "gov_valve_body", "gov_window_gasket", "gov_glass", "gov_window_frame",
]
RIGID = [
    ("gov_spindle", "gov_spacer"),
    ("gov_spindle", "gov_pulley"),
    ("gov_spindle", "gov_cap"),
    ("gov_sleeve", "gov_sleeve_collar"),
    ("gov_arm", "gov_ball"),
    ("gov_arm", "gov_ball_cap"),
    ("gov_arm", "gov_steel_ball"),
    ("gov_arm_2", "gov_ball_2"),
    ("gov_arm_2", "gov_ball_cap_2"),
    ("gov_arm_2", "gov_steel_ball_2"),
    ("gov_lever", "gov_yoke_front"),
    ("gov_barrel", "gov_crank_arm"),
]
FRONT = [0.0, -1.0, 0.0]
UP = [0.0, 0.0, 1.0]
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
    add("occurrence.ground", occurrence="gov_stand", grounded=True)
    for b in FIXED:
        add("joint.as_built", type="rigid", a="gov_stand", b=b, name="%s fixed" % b)
    for a, b in rigid:
        if a in LOOSE or b in LOOSE:
            continue
        add("joint.as_built", type="rigid", a=a, b=b, name="%s on %s" % (b, a))

    def rev(a, b, pt, axis, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type="revolute", a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(pt[0]), r4(pt[1]), r4(pt[2])], "z": axis})

    def slide(a, b, pt, axis, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type="slider", a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(pt[0]), r4(pt[1]), r4(pt[2])], "z": axis})

    Q = POSE
    # Spinning vertical spindle + flyball head!
    rev("gov_stand", "gov_spindle", (XG, YS, 60.0), UP, "Spindle")
    slide("gov_spindle", "gov_sleeve", (XG, YS, Q["sz"]), UP, "Sleeve slide")
    add("joint.limits", joint="Sleeve slide", min=0.0, max=r4(kin.S_MAX))

    # Front & back flyball arms + links (4-bar Watt head on spindle!)
    rev("gov_cap", "gov_arm", (Q["pv"][0], YS, Q["pv"][1]), FRONT, "Arm 1")
    rev("gov_arm", "gov_link", (Q["lk"][0], YS, Q["lk"][1]), FRONT, "Link 1 top")
    rev("gov_sleeve", "gov_link", (Q["sp"][0], YS, Q["sp"][1]), FRONT, "Link 1 bot")

    pv2, lk2, sp2 = turn(Q["pv"]), turn(Q["lk"]), turn(Q["sp"])
    rev("gov_cap", "gov_arm_2", (pv2[0], YS, pv2[1]), [0.0, 1.0, 0.0], "Arm 2")
    rev("gov_arm_2", "gov_link_2", (lk2[0], YS, lk2[1]), [0.0, 1.0, 0.0], "Link 2 top")
    rev("gov_sleeve", "gov_link_2", (sp2[0], YS, sp2[1]), [0.0, 1.0, 0.0], "Link 2 bot")

    # Throttle lever (with bolted front straddle yoke!) + vertical tie link + balanced rotary barrel!
    al_tot = math.degrees(kin.solve(kin.TOP)["alpha"] - kin.solve(kin.REST)["alpha"])
    rev("gov_stand", "gov_lever", (LP[0], Y_CRANK[0], LP[1]), FRONT, "Throttle lever")
    add("joint.limits", joint="Throttle lever", min=0.0, max=r4(al_tot))
    # Lock Throttle lever & straddle yoke permanently into gov_sleeve's square groove!
    # Max geometric linearization error across +/-12.6 deg is 0.015 mm; dragging either the flyballs,
    # sleeve, OR throttle lever moves the whole chain together and NEVER pops the yoke off the spindle!
    add("joint.motion_link", a="Sleeve slide", b="Throttle lever", ratio=r4(al_tot / kin.S_MAX))
    rev("gov_lever", "gov_tie_link", (Q["B"][0], Y_CRANK[0], Q["B"][1]), FRONT, "Tie upper")
    rev("gov_tie_link", "gov_crank_arm", (Q["C"][0], Y_CRANK[0], Q["C"][1]), FRONT, "Tie lower")
    rev("gov_valve_body", "gov_barrel", (XV, Y_V_FRONT, ZV), FRONT, "Barrel throttle")

    # Motion study: spindle spins 4 turns while balls smoothly rise from 24° -> 56° -> 24° and
    # the coupled straddle yoke + brass rotary barrel visibly close & re-open behind the clear window!
    add("motion.study", name="Governing", steps=144,
        keys=[
            {"joint": "Spindle", "points": [[0, 0], [144, 1440]]},
            {"joint": "Sleeve slide", "points": [[0, 0], [72, r4(kin.S_MAX)], [144, 0]]},
        ])

    with open(os.path.join(sc.BUILD, "assembly.json"), "w") as f:
        json.dump({"commands": c}, f, indent=1)
    with open(os.path.join(sc.BUILD, "model.json"), "w") as f:
        json.dump({
            "owner": OWNER,
            "fixed": ["gov_stand"] + FIXED,
            "rigid": rigid,
            "joints": JOINTS,
            "fasteners": sc.FASTENERS,
        }, f, indent=1)
