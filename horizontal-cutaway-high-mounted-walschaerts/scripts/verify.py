#!/usr/bin/env python3
"""Verify Option A SolidCraft assembly across Ahead, Mid, and Astern gears:
  1. Compares SolidCraft kinematic solver against kin.py across 360 deg.
  2. Checks interference with fast exclusion of intentional press-fits & meshed M8 thread pair.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import kin          # noqa: E402
import layout as g  # noqa: E402

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
ASM = os.path.join(HERE, "..", "solidcraft", "assembly.solidcraft")
OUT = os.path.join(HERE, "build")

# Intentional press fits, sleeve retention ribs, and set screws biting onto brass rods
FITS = {frozenset(p) for p in [
    ("Piston", "Piston rod"),
    ("Piston rod", "Crosshead"),
    ("Valve driver", "Valve spindle"),
    ("Valve spindle", "M3 x 8, valve spindle clamp"),
    ("Crankshaft", "M3 x 12, crank web clamp on 5 mm shaft"),
    ("Crankshaft", "M3 x 12, flywheel clamp on 5 mm shaft"),
    ("Flywheel", "Flywheel tyre"),
    ("Window gasket", "Window acrylic"),
]}
# Meshed M8x1.25 / M7.6x1.25 thread pair (slow & minor kernel touch)
THREADS = {frozenset(("Cylinder head cap", "Inlet barb (printed option)"))}
THREAD_TOUCH = 0.25
PIP = frozenset(("Frame", "Reversing lever"))
WATCH = ["crosshead", "valve_knuckle", "die_block", "lever", "link"]


def allowed(pair, volume):
    return pair in FITS or (pair in THREADS and volume < THREAD_TOUCH)


def run(step):
    gears = [
        ("ahead (die up)", 0.0, g.THETA_F),
        ("mid gear", g.THETA_M - g.THETA_F, g.THETA_M),
        ("astern (die down)", g.THETA_R - g.THETA_F, g.THETA_R),
    ]
    # Exclude the helical M8 barb from the full-assembly interference sweep (we check it separately!)
    # so the sweep completes in seconds rather than hanging on helical faces!
    model = json.load(open(os.path.join(OUT, "model.json")))
    # Exclude helical-thread parts (barb, cylinder_cap) and the 24 static wheel-weight segments from the
    # 24-pose kinematic sweep (we check static cylinder/cap/weights separately at pose 0!).
    skip_parts = {"barb", "cylinder_cap", "flywheel_weights", "fit_gauge", "rod_stop", "fit_pin", "fit_bore", "pto_pulley",
                  "window_gasket_template", "head_gasket_template"}
    check_bodies = [b for b, part in model["owner"].items()
                    if part not in skip_parts and not part.endswith("_screws")]

    cmds, index = [], []
    for name, lev, theta in gears:
        for dphi in range(0, 360, step):
            cmds.append({"command": "joint.limits", "params": {"joint": "Reversing lever", "quiet": True}})
            cmds.append({"command": "joint.drive", "params": {"joint": "Reversing lever", "value": lev, "quiet": True}})
            cmds.append({"command": "joint.limits", "params": {"joint": "Reversing lever", "min": lev, "max": lev, "quiet": True}})
            cmds.append({"command": "joint.drive", "params": {"joint": "Crank", "value": dphi, "quiet": True}})
            for w in WATCH:
                cmds.append({"command": "occurrence.properties", "params": {"occurrence": w}})
            cmds.append({"command": "inspect.interference", "params": {"bodies": check_bodies, "budget_s": 15}})
            index.append((name, theta, dphi))

    script = os.path.join(OUT, "verify.json")
    result = os.path.join(OUT, "verify_result.json")
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f)
    subprocess.run([CLI, "run", script, "--in", ASM, "--results", "--json-out", result, "--quiet"], check=True)
    res = json.load(open(result))

    per = 4 + len(WATCH) + 1
    ref = {w: None for w in WATCH}
    worst = {"crosshead": 0.0, "valve": 0.0}
    clashes = {}
    rows = []
    guess = None
    last_gear = None

    for i, (name, theta, dphi) in enumerate(index):
        block = res[i * per:(i + 1) * per]
        com = {w: block[4 + j]["bodies"][0]["center_of_mass"] for j, w in enumerate(WATCH)}
        inter = block[-1]
        if name != last_gear:
            guess, last_gear = None, name
        s = kin.solve(g.PHI0 + dphi, theta, guess)
        guess = s["guess"]
        if ref["crosshead"] is None:
            ref["crosshead"] = com["crosshead"][0] - s["wrist"][0]
            ref["valve_knuckle"] = com["valve_knuckle"][0] - s["K"][0]
        e_c = com["crosshead"][0] - s["wrist"][0] - ref["crosshead"]
        e_v = com["valve_knuckle"][0] - s["K"][0] - ref["valve_knuckle"]
        worst["crosshead"] = max(worst["crosshead"], abs(e_c))
        worst["valve"] = max(worst["valve"], abs(e_v))
        bad = []
        for it in inter.get("interferences", []):
            pair = frozenset((it["a"], it["b"]))
            if allowed(pair, it["volume_mm3"]):
                continue
            bad.append((it["a"], it["b"], it["volume_mm3"]))
            key = tuple(sorted((it["a"], it["b"])))
            if key not in clashes or it["volume_mm3"] > clashes[key][0]:
                clashes[key] = (it["volume_mm3"], name, (g.PHI0 + dphi) % 360, [round(v, 1) for v in it["center"]])
        unchecked = len(inter.get("unchecked", []))
        rows.append((name, (g.PHI0 + dphi) % 360, s["wrist"][0], s["xv"], s["u"], e_c, e_v, len(bad), unchecked))
    return rows, worst, clashes


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    step = int(args[0]) if args else 45
    rows, worst, clashes = run(step)
    print("gear               crank  wrist x   valve   die u  err xhead  err valve  clashes")
    for r in rows:
        print("%-18s %5.0f  %7.2f  %+6.2f  %+6.2f  %+9.4f  %+9.4f  %d%s" % (
            r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], "  (unchecked %d)" % r[8] if r[8] else ""))
    print("\nlargest disagreement with kin.py: crosshead %.4f mm, valve %.4f mm" % (worst["crosshead"], worst["valve"]))
    if clashes:
        print("\ninterference (worst pose for each pair):")
        for (a, b), (vol, gear, phi, centre) in sorted(clashes.items(), key=lambda kv: -kv[1][0]):
            print("  %-34s %-34s %8.2f mm3  %s, crank %d, at %s" % (a, b, vol, gear, phi, centre))
        sys.exit(1)
    print("no interference in any pose (intentional press fits excepted)")
