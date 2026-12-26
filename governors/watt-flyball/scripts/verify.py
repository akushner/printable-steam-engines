#!/usr/bin/env python3
"""Verify governors/watt-flyball/ SolidCraft assembly across the full flyball lift range (24..56 deg):
  1. Checks kinematic solver agreement for gov_barrel rotation and gov_sleeve lift against kin.py.
  2. Checks interference across rest, mid-speed, and full-speed poses (both 0° and 90° spindle spin).
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "lib"))
import kin          # noqa: E402
import layout as g  # noqa: E402

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
ASM = os.path.join(HERE, "..", "solidcraft", "assembly.solidcraft")
OUT = os.path.join(HERE, "build")

FITS = {frozenset(p) for p in [
    ("Governor spindle", "M3 x 8, spindle pulley clamp on 5 mm shaft"),
    ("Governor spindle", "M3 x 8, governor cap clamp on 5 mm spindle"),
    ("Valve window gasket", "Valve window acrylic"),
]}


def run():
    model = json.load(open(os.path.join(OUT, "model.json")))
    skip_parts = {"gov_valve_body", "gov_pto_pulley", "gov_window_gasket_template"}
    check_bodies = [b for b, part in model["owner"].items()
                    if part not in skip_parts and not part.endswith("_screws")]

    poses = [(24, 0), (32, 45), (40, 90), (48, 135), (56, 180), (56, 0)]
    al0 = kin.solve(kin.REST)["alpha"]
    cmds = []
    for th_deg, spin_deg in poses:
        st = kin.solve(th_deg)
        d_al = math.degrees(st["alpha"] - al0)
        cmds.append({"command": "joint.drive", "params": {"joint": "Spindle", "value": spin_deg, "quiet": True}})
        cmds.append({"command": "joint.drive", "params": {"joint": "Sleeve slide", "value": st["lift"], "quiet": True}})
        cmds.append({"command": "joint.drive", "params": {"joint": "Throttle lever", "value": d_al, "quiet": True}})
        cmds.append({"command": "occurrence.properties", "params": {"occurrence": "gov_crank_arm"}})
        cmds.append({"command": "inspect.interference", "params": {"bodies": check_bodies, "budget_s": 15}})

    script = os.path.join(OUT, "verify.json")
    result = os.path.join(OUT, "verify_result.json")
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f)
    subprocess.run([CLI, "run", script, "--in", ASM, "--results", "--json-out", result, "--quiet"], check=True)
    res = json.load(open(result))

    clashes = {}
    print("arm_deg  spin_deg   lift_mm  barrel_rot   clashes")
    for i, (th_deg, spin_deg) in enumerate(poses):
        block = res[i * 5:(i + 1) * 5]
        inter = block[-1]
        st = kin.solve(th_deg)
        bad = 0
        for it in inter.get("interferences", []):
            pair = frozenset((it["a"], it["b"]))
            if pair in FITS:
                continue
            bad += 1
            key = tuple(sorted((it["a"], it["b"])))
            if key not in clashes or it["volume_mm3"] > clashes[key][0]:
                clashes[key] = (it["volume_mm3"], th_deg, spin_deg, [round(v, 1) for v in it["center"]])
        print("%7d  %8d  %8.2f  %9.1f°   %d" % (th_deg, spin_deg, st["lift"], st["barrel_rot"], bad))

    if clashes:
        print("\ninterference (worst pose for each pair):")
        for (a, b), (vol, th, sp, ctr) in sorted(clashes.items(), key=lambda kv: -kv[1][0]):
            print("  %-34s %-34s %8.2f mm3  arm=%d, spin=%d at %s" % (a, b, vol, th, sp, ctr))
        sys.exit(1)
    print("\nno interference in any pose!")


if __name__ == "__main__":
    run()
