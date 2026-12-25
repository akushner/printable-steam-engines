"""The assembly: every part inserted where it was modelled, the crank, the rod's two pins and the piston's
slide as joints, and a motion study of the pump running."""
import json
import os

import solidcraft as sc
from layout import *  # noqa: F401,F403

# printed or bought, but not part of the pump: the tank's manifold sits on a bottle, the coupon and barb
# variants are tests
LOOSE = ("fit_test", "tank_manifold", "tank_gasket", "tank_nut", "sensor_barb", "tank_barb_in", "tank_barb_out",
         "barb_cradle", "barb_flat", "barb_45")
FIXED = ["frame", "motor", "foot", "head", "valve_sheet", "head_cover", "barb", "tube",
         "foot_pad", "foot_pad_2", "foot_pad_3", "foot_pad_4"]
RIGID = [("crank_disc", "motor_shaft"), ("crank_disc", "pin_washer"), ("crank_disc", "pin_washer_2"),
         ("conrod", "bearing_big"), ("conrod", "bearing_small")]
FRONT = [0.0, -1.0, 0.0]
JOINTS = []


def write():
    c = []
    rigid = RIGID + sc.SCREWED

    def add(command, **params):
        c.append({"command": command, "params": params})

    for name, title, note, hw in PARTS:
        if name not in LOOSE:
            add("component.insert_design", path="../../solidcraft/%s.solidcraft" % name, name=name, parent="root")
    add("occurrence.ground", occurrence="base", grounded=True)
    for b in FIXED:
        add("joint.as_built", type="rigid", a="base", b=b, name="%s fixed" % b)
    for a, b in rigid:
        add("joint.as_built", type="rigid", a=a, b=b, name="%s on %s" % (b, a))

    def joint(kind, a, b, pt, z, name):
        JOINTS.append((a, b, name))
        add("joint.as_built", type=kind, a=a, b=b, name=name,
            at={"occurrence": a, "point": [r4(v) for v in pt], "z": z})

    pin, wz = crank_pin(), wrist_z()
    joint("revolute", "frame", "crank_disc", (0.0, 0.0, ZA), FRONT, "Crank")
    joint("revolute", "crank_disc", "conrod", (pin[0], YC, pin[1]), FRONT, "Big end")
    joint("revolute", "piston", "conrod", (0.0, YC, wz), FRONT, "Wrist pin")
    joint("slider", "frame", "piston", (0.0, YC, wz), [0.0, 0.0, 1.0], "Piston")
    add("motion.study", name="Running", steps=144, keys=[{"joint": "Crank", "points": [[0, 0], [144, -720]]}])
    with open(os.path.join(sc.BUILD, "assembly.json"), "w") as f:
        json.dump({"commands": c}, f, indent=1)
    with open(os.path.join(sc.BUILD, "model.json"), "w") as f:
        json.dump({"owner": OWNER, "fixed": ["base"] + FIXED, "rigid": rigid, "joints": JOINTS,
                   "fasteners": sc.FASTENERS, "wheel": {"parts": ["crank_disc"]}}, f, indent=1)
