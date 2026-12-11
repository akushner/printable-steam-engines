#!/usr/bin/env python3
"""Drive the SolidCraft assembly through a turn in each gear and check it.

Five lever positions are tried: the three detents and the two halfway
points the gear passes through when it is reversed. For every pose the
crosshead and valve positions the solver finds are compared with
scripts/kin.py, and the whole assembly is checked for interference.
Press fits that overlap on purpose are listed in FITS.

Parts that pass close to one another without being jointed are listed
too, with the smallest gap found, so a rubbing pair shows up before it is
printed.

Run from scripts/ after build.sh:  python3 verify.py [step_degrees] [--fast]
(--fast skips the close-pass report, which takes most of the time.)
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import math         # noqa: E402

import gov_kin as gk  # noqa: E402
import kin          # noqa: E402
import layout as g  # noqa: E402

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
ASM = os.path.join(HERE, "..", "solidcraft", "assembly.solidcraft")
OUT = os.path.join(HERE, "build")

# rods and pins pressed into undersized holes, ribs that a sleeve or a bearing presses over, and the
# clamp screw biting on the spindle: these overlap on purpose
FITS = {frozenset(p) for p in [("Piston", "Piston rod"), ("Piston rod", "Crosshead"),
                               ("Valve driver", "Valve spindle"),
                               ("Valve spindle", "M3 x 6, valve spindle clamp"),
                               ("Flywheel", "Flywheel tyre"), ("Flywheel", "Tail pin"),
                               ("Flywheel", "Bearing 687ZZ"),
                               ("Governor spindle", "M3 x 6, governor gear clamp"),
                               ("Governor spindle", "Governor cap"), ("Governor lay shaft", "Governor pulley"),
                               ("Governor lay shaft", "Governor pinion"),
                               ("Spill valve", "Governor lever pivot")]}
# Modelled screw threads, meshed as a screwed-in pair is: where the two helices run side by side the
# kernel's surfaces touch by a few hundredths of a cubic millimetre, which is not a clash. The most is
# where the spill valve's thread ends at its socket's cone, against the barb's chamfered tip: 0.04 at the
# best turn. Printed, the M7.6 barb has 0.2 mm of clearance all round in the M8 socket.
THREADS = {frozenset(p) for p in [("Spill valve", "Spill valve barb"), ("Spill valve", "Spill valve barb, to the engine"),
                                   ("Cylinder", "Inlet barb")]}
THREAD_TOUCH = 0.05     # mm3


def allowed(pair, volume):
    return pair in FITS or (pair in THREADS and volume < THREAD_TOUCH)


# between detents the lever's cone rides on the face of the quadrant (the lever springs back 0.4 mm)
PIP = frozenset(("Frame", "Reversing lever"))
WATCH = ["crosshead", "valve_knuckle", "die_block", "lever", "link"]
NEAR = float(os.environ.get("NEAR", "0.45"))    # report unjointed parts that come closer than this (mm)


def groups():
    """Parts that never move against each other, and which groups a joint connects."""
    m = json.load(open(os.path.join(OUT, "model.json")))
    grp = {}

    def find(x):
        grp.setdefault(x, x)
        while grp[x] != x:
            x = grp[x]
        return x

    for x in m["fixed"][1:]:
        grp[find(x)] = find("base")
    for a, b in m["rigid"]:
        grp[find(b)] = find(a)
    of = {body: find(part) for body, part in m["owner"].items()}
    jointed = {frozenset((find(a), find(b))) for a, b, _ in m["joints"]}
    return of, jointed


def run(step, near=True):
    half_f, half_r = 0.5 * (g.THETA_F + kin.LEVER_MID), 0.5 * (g.THETA_R + kin.LEVER_MID)
    gears = [("ahead (die up)", 0.0, g.THETA_F), ("between ahead and mid", half_f - g.THETA_F, half_f),
             ("mid gear", kin.LEVER_MID - g.THETA_F, kin.LEVER_MID),
             ("between mid and astern", half_r - g.THETA_F, half_r),
             ("astern (die down)", g.THETA_R - g.THETA_F, g.THETA_R)]
    cmds, index = [], []
    for name, lev, theta in gears:
        for dphi in range(0, 360, step):
            # the detent holds the lever: free it, set it, then pin it while the crank turns
            cmds.append({"command": "joint.limits", "params": {"joint": "Reversing lever", "quiet": True}})
            cmds.append({"command": "joint.drive", "params": {"joint": "Reversing lever", "value": lev, "quiet": True}})
            cmds.append({"command": "joint.limits", "params": {"joint": "Reversing lever", "min": lev, "max": lev,
                                                               "quiet": True}})
            cmds.append({"command": "joint.drive", "params": {"joint": "Crank", "value": dphi, "quiet": True}})
            cmds.append({"command": "joint.inspect", "params": {"joint": "Reversing lever"}})
            for w in WATCH:
                cmds.append({"command": "occurrence.properties", "params": {"occurrence": w}})
            cmds.append({"command": "inspect.interference", "params": {"budget_s": 120}})
            if near:
                cmds.append({"command": "inspect.clearance", "params": {"clearance": NEAR}})
            index.append((name, theta, dphi))
    script = os.path.join(OUT, "verify.json")
    result = os.path.join(OUT, "verify_result.json")
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f)
    subprocess.run([CLI, "run", script, "--in", ASM, "--results", "--json-out", result, "--quiet"], check=True)
    res = json.load(open(result))
    per = 5 + len(WATCH) + (2 if near else 1)
    of, jointed = groups()
    tight = {}
    ref = {w: None for w in WATCH}
    worst = {"crosshead": 0.0, "valve": 0.0}
    clashes = {}
    rows = []
    guess = None
    last_gear = None
    for i, (name, theta, dphi) in enumerate(index):
        block = res[i * per:(i + 1) * per]
        drv_lever, drv_crank, lever_now = block[1], block[3], block[4]
        com = {w: block[5 + j]["bodies"][0]["center_of_mass"] for j, w in enumerate(WATCH)}
        inter, clear = (block[-2], block[-1]) if near else (block[-1], {})
        for it in clear.get("near", []):
            ga, gb = of.get(it["a"]), of.get(it["b"])
            if ga == gb or frozenset((ga, gb)) in jointed:
                continue
            key = tuple(sorted((it["a"], it["b"])))
            if key not in tight or it["distance_mm"] < tight[key][0]:
                tight[key] = (it["distance_mm"], name, (g.PHI0 + dphi) % 360, [round(x, 1) for x in it["from"]])
        if name != last_gear:
            guess, last_gear = None, name
        s = kin.solve(g.PHI0 + dphi, theta, guess)
        guess = s["guess"]
        if ref["crosshead"] is None:
            # offsets from the kinematic points to each part's centre of mass, taken at the first pose
            ref["crosshead"] = com["crosshead"][0] - s["wrist"][0]
            ref["valve_knuckle"] = com["valve_knuckle"][0] - s["K"][0]
        e_c = com["crosshead"][0] - s["wrist"][0] - ref["crosshead"]
        e_v = com["valve_knuckle"][0] - s["K"][0] - ref["valve_knuckle"]
        worst["crosshead"] = max(worst["crosshead"], abs(e_c))
        worst["valve"] = max(worst["valve"], abs(e_v))
        bad = []
        for it in inter.get("interferences", []):
            pair = frozenset((it["a"], it["b"]))
            if allowed(pair, it["volume_mm3"]) or (name.startswith("between") and pair == PIP):
                continue
            bad.append((it["a"], it["b"], it["volume_mm3"]))
            key = tuple(sorted((it["a"], it["b"])))
            if key not in clashes or it["volume_mm3"] > clashes[key][0]:
                clashes[key] = (it["volume_mm3"], name, (g.PHI0 + dphi) % 360, [round(v, 1) for v in it["center"]])
        unchecked = len(inter.get("unchecked", []))
        rows.append((name, (g.PHI0 + dphi) % 360, s["wrist"][0], s["xv"], s["u"], e_c, e_v, len(bad), unchecked,
                     drv_crank.get("moved"), drv_lever.get("moved")))
    return rows, worst, clashes, tight


def governor():
    """Swing the governor's arms from rest to their stop at several turns of the engine (which turn the
    spindle through the belt and the gears), with the lever ahead and astern. Each pose: the sleeve's
    rise and the valve lever's turn against gov_kin.py, the second ball against the first, and
    interference. The arms are set after the crank: turning the crank lets the solver move them."""
    over = g.THETA_R - g.THETA_F
    angles = [0.0, 10.0, 20.0, gk.TOP - gk.REST]
    cmds, index = [], []
    for lev in (0.0, over):
        for a in angles:
            for dphi in range(0, 360, 45):
                cmds.append({"command": "joint.limits", "params": {"joint": "Reversing lever", "quiet": True}})
                cmds.append({"command": "joint.drive", "params": {"joint": "Reversing lever", "value": lev, "quiet": True}})
                cmds.append({"command": "joint.limits", "params": {"joint": "Reversing lever", "min": lev, "max": lev,
                                                                   "quiet": True}})
                cmds.append({"command": "joint.drive", "params": {"joint": "Crank", "value": dphi, "quiet": True}})
                cmds.append({"command": "joint.drive", "params": {"joint": "Governor arm", "value": a, "quiet": True}})
                for occ in ("gov_sleeve", "gov_ball", "gov_ball_2", "gov_lever"):
                    cmds.append({"command": "occurrence.properties", "params": {"occurrence": occ}})
                cmds.append({"command": "inspect.interference", "params": {"budget_s": 120}})
                index.append((lev, a, dphi))
    script, result = os.path.join(OUT, "verify_governor.json"), os.path.join(OUT, "verify_governor_result.json")
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f)
    subprocess.run([CLI, "run", script, "--in", ASM, "--results", "--json-out", result, "--quiet"], check=True)
    res = json.load(open(result))
    per = 10
    rows, clashes, ref, lever0 = [], {}, None, None
    px, pz = gk.X_PIVOT, gk.Z_LEVER + gk.PIVOT_UP

    def where(block):       # (height, distance from the spindle's axis) of a body's centre of mass
        x, y, z = block["bodies"][0]["center_of_mass"]
        return z, math.hypot(x - gk.XG, y - gk.YS)

    for i, (lev, a, dphi) in enumerate(index):
        block = res[i * per:(i + 1) * per]
        z = block[5]["bodies"][0]["center_of_mass"][2]
        (z1, r1), (z2, r2) = where(block[6]), where(block[7])
        lx, _, lz = block[8]["bodies"][0]["center_of_mass"]
        turned = math.atan2(lz - pz, gk.VALVE_SIDE * (px - lx))     # the lever's centre of mass seen from its pivot
        if ref is None:
            ref, lever0 = z, turned
        bad = [(it["a"], it["b"], it["volume_mm3"]) for it in block[9].get("interferences", [])
               if not allowed(frozenset((it["a"], it["b"])), it["volume_mm3"])]
        for x, y, v in bad:
            key = tuple(sorted((x, y)))
            if key not in clashes or v > clashes[key][0]:
                clashes[key] = (v, lev, a, dphi)
        want = gk.lift(math.radians(gk.REST + a))
        rows.append((lev, a, dphi, z - ref, want, math.degrees(turned - lever0), math.degrees(gk.lever_angle(want)),
                     max(abs(z1 - z2), abs(r1 - r2)), len(bad)))
    return rows, clashes


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    step = int(args[0]) if args else 30
    g_rows, g_clashes = governor()
    print("governor: lever   arm  crank   sleeve rise  gov_kin   valve lever  gov_kin   balls differ  clashes")
    worst_lift = worst_pair = worst_turn = 0.0
    for lev, a, dphi, rise, want, turn, turn_want, pair, n in g_rows:
        worst_lift, worst_pair = max(worst_lift, abs(rise - want)), max(worst_pair, pair)
        worst_turn = max(worst_turn, abs(turn - turn_want))
        print("         %5.1f  %4.0f  %5.0f   %8.3f    %8.3f   %7.3f deg  %7.3f    %8.4f      %d"
              % (lev, a, dphi, rise, want, turn, turn_want, pair, n))
    print("governor: largest disagreement with gov_kin.py %.4f mm at the sleeve, %.4f deg at the valve lever; "
          "the two balls differ by at most %.4f mm" % (worst_lift, worst_turn, worst_pair))
    if g_clashes:
        print("\ngovernor interference (worst pose for each pair):")
        for (x, y), (v, lev, a, dphi) in sorted(g_clashes.items(), key=lambda kv: -kv[1][0]):
            print("  %-26s %-26s %8.2f mm3  lever %.1f, arm %.0f deg, crank %d" % (x, y, v, lev, a, dphi))
        sys.exit(1)
    if worst_lift > 0.01 or worst_pair > 0.01 or worst_turn > 0.01:
        sys.exit("governor: the assembly's head does not move as gov_kin.py says")
    print("governor: no interference in any pose\n")
    rows, worst, clashes, tight = run(step, near="--fast" not in sys.argv)
    print("gear               crank  wrist x   valve   die u  err xhead  err valve  clashes")
    for r in rows:
        print("%-18s %5.0f  %7.2f  %+6.2f  %+6.2f  %+9.4f  %+9.4f  %d%s" % (
            r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], "  (unchecked %d)" % r[8] if r[8] else ""))
    print("\nlargest disagreement with kin.py: crosshead %.4f mm, valve %.4f mm" % (worst["crosshead"], worst["valve"]))
    if tight:
        print("\nunjointed parts closer than %.2f mm (smallest gap over the sweep):" % NEAR)
        for (a, b), (dist, gear, phi, at) in sorted(tight.items(), key=lambda kv: kv[1][0]):
            print("  %-34s %-34s %5.2f mm  %s, crank %.0f, at %s" % (a, b, dist, gear, phi, at))
    if clashes:
        print("\ninterference (worst pose for each pair):")
        for (a, b), (vol, gear, phi, centre) in sorted(clashes.items(), key=lambda kv: -kv[1][0]):
            print("  %-18s %-18s %8.2f mm3  %s, crank %.0f, at %s" % (a, b, vol, gear, phi, centre))
        sys.exit(1)
    print("no interference in any pose (press fits excepted)")
