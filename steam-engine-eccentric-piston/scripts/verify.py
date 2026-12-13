#!/usr/bin/env python3
"""Turn the 2x Imperial Eccentric-Piston Steam Engine through a full revolution by driving ONLY
the single "Crank" joint, verifying SolidCraft's closed-loop solver and Play-mode motion study.

Checks at every crank angle step:
  1. Axle, piston, and spool positions solved by SolidCraft's closed-loop joints match kin.py
     within 0.05 mm.
  2. Zero unintended body interference (only intentional press-fits listed in model.json are allowed).
  3. Unjointed near-misses (< NEAR mm) are reported.
  4. Valve timing (from kin.py): both cylinder ports admit and exhaust in turn, never both to intake
     at once, and spool travel is centred within 0.005 in.

Run from scripts/ after build.sh:  python3 verify.py [step_degrees] [--fast]
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import layout as g  # noqa: E402
import kin  # noqa: E402

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
ASM = os.path.join(HERE, "..", "solidcraft", "assembly.solidcraft")
OUT = os.path.join(HERE, "build")
NEAR = float(os.environ.get("NEAR", "0.45"))


def model():
    return json.load(open(os.path.join(OUT, "model.json")))


def groups(m):
    grp = {}

    def find(x):
        grp.setdefault(x, x)
        while grp[x] != x:
            x = grp[x]
        return x

    for x in m["fixed"][1:]:
        grp[find(x)] = find(m["fixed"][0])
    for a, b in m["rigid"]:
        grp[find(b)] = find(a)
    of = {body: find(part) for body, part in m["owner"].items()}
    jointed = {frozenset((find(a), find(b))) for a, b, _ in m["joints"]}
    return of, jointed


def run(step, near=True):
    m = model()
    fits = {frozenset((a, b)): vol for a, b, vol in m.get("fits", [])}
    cmds, index = [], []
    for theta in range(0, 360, step):
        cmds.append({"command": "joint.drive", "params": {"joint": "Crank", "value": theta, "quiet": True}})
        cmds.append({"command": "occurrence.properties", "params": {"occurrence": "axle"}})
        cmds.append({"command": "occurrence.properties", "params": {"occurrence": "piston"}})
        cmds.append({"command": "occurrence.properties", "params": {"occurrence": "spool"}})
        cmds.append({"command": "inspect.interference", "params": {"budget_s": 120}})
        if near:
            cmds.append({"command": "inspect.clearance", "params": {"clearance": NEAR}})
        index.append(theta)
    script, result = os.path.join(OUT, "verify.json"), os.path.join(OUT, "verify_result.json")
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f)
    subprocess.run([CLI, "run", script, "--in", ASM, "--results", "--json-out", result, "--quiet"], check=True)
    res = json.load(open(result))
    per = 6 if near else 5
    of, jointed = groups(m)
    rows, clashes, tight = [], {}, {}
    s0 = kin.solve(0.0)
    off0 = None
    sp0_z = None
    for i, theta in enumerate(index):
        block = res[i * per:(i + 1) * per]
        ax = block[1]["bodies"][0]["center_of_mass"]
        pi = block[2]["bodies"][0]["center_of_mass"]
        sp = block[3]["bodies"][0]["center_of_mass"]
        s = kin.solve(theta)
        want_ax = (s["axle"][0] * 25.4, s["axle"][1] * 25.4)
        if off0 is None:
            off0 = (pi[0] - s0["piston"][0] * 25.4, pi[2] - s0["piston"][1] * 25.4)
            sp0_z = sp[2]
        a = math.radians(s["phi"] - s0["phi"])
        ox = off0[0] * math.cos(a) + off0[1] * math.sin(a)
        oz = -off0[0] * math.sin(a) + off0[1] * math.cos(a)
        want_pi = (s["piston"][0] * 25.4 + ox, s["piston"][1] * 25.4 + oz)
        sp_err = (sp[2] - sp0_z) - (s["spool_z"] - s0["spool_z"]) * 25.4
        inter = block[4]
        for it in (block[5].get("near", []) if near else []):
            ga, gb = of.get(it["a"]), of.get(it["b"])
            if ga == gb or frozenset((ga, gb)) in jointed:
                continue
            key = tuple(sorted((it["a"], it["b"])))
            if key not in tight or it["distance_mm"] < tight[key][0]:
                tight[key] = (it["distance_mm"], theta, [round(x, 1) for x in it["from"]])
        bad = 0
        for it in inter.get("interferences", []):
            pair = frozenset((it["a"], it["b"]))
            if pair in fits and it["volume_mm3"] <= fits[pair]:
                continue
            bad += 1
            key = tuple(sorted((it["a"], it["b"])))
            if key not in clashes or it["volume_mm3"] > clashes[key][0]:
                clashes[key] = (it["volume_mm3"], theta, [round(v, 1) for v in it["center"]])
        rows.append((theta, (ax[0] - want_ax[0], ax[2] - want_ax[1]),
                     (pi[0] - want_pi[0], pi[2] - want_pi[1]), sp_err, bad, len(inter.get("unchecked", []))))
    return rows, clashes, tight


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    step = int(args[0]) if args else 5
    rows, clashes, tight = run(step, near="--fast" not in sys.argv)
    print("theta  axle err (mm)   piston err (mm)  spool err  clashes")
    worst_ax = worst_pi = worst_sp = 0.0
    for theta, eax, epi, esp, n, u in rows:
        worst_ax = max(worst_ax, math.hypot(*eax))
        worst_pi = max(worst_pi, math.hypot(*epi))
        worst_sp = max(worst_sp, abs(esp))
        print("%5d  (%+7.3f,%+7.3f)  (%+7.3f,%+7.3f)   %+7.4f    %d%s"
              % (theta, eax[0], eax[1], epi[0], epi[1], esp, n, "  (unchecked %d)" % u if u else ""))
    print("\nlargest errors: axle %.4f mm, piston %.4f mm, spool %.4f mm"
          % (worst_ax, worst_pi, worst_sp))
    c = kin.cycle(5)
    dzs = [s["spool_dz"] for s in c]
    in1 = [s["theta"] for s in c if s["cyl_ports"][0] == "intake"]
    in2 = [s["theta"] for s in c if s["cyl_ports"][1] == "intake"]
    both = [s["theta"] for s in c if s["cyl_ports"][0] == "intake" and s["cyl_ports"][1] == "intake"]
    print("spool travel %+.3f..%+.3f in (centre offset %+.5f in); port 1 (upper) intake %d deg;"
          " port 2 (lower) intake %d deg; both to intake: %s"
          % (min(dzs), max(dzs), kin.TRAVEL_CENTRE_OFF, len(in1) * 5, len(in2) * 5, both))
    if not in1 or not in2:
        sys.exit("valve timing: a cylinder port never opens to intake")
    if both:
        sys.exit("valve timing: both cylinder ports open to intake at once")
    if abs(kin.TRAVEL_CENTRE_OFF) > 0.005:
        sys.exit("valve timing: spool travel not centred on the ports (offset %.4f in)"
                 % kin.TRAVEL_CENTRE_OFF)
    if tight:
        print("\nunjointed parts closer than %.2f mm (smallest gap over the turn):" % NEAR)
        for (a, b), (dist, d, at) in sorted(tight.items(), key=lambda kv: kv[1][0]):
            print("  %-34s %-34s %5.2f mm  crank +%d, at %s" % (a, b, dist, d, at))
    if clashes:
        print("\ninterference (worst pose for each pair):")
        for (a, b), (vol, d, centre) in sorted(clashes.items(), key=lambda kv: -kv[1][0]):
            print("  %-28s %-28s %8.3f mm3  crank +%d, at %s" % (a, b, vol, d, centre))
        sys.exit(1)
    if worst_ax > 0.05 or worst_pi > 0.05 or worst_sp > 0.05:
        sys.exit("the assembly does not move as kin.py says")
    print("no interference at any crank angle; closed-loop Play motion matches kin.py")
