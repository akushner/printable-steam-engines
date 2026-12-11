#!/usr/bin/env python3
"""Turn the assembled pump through a revolution and check it.

At every step the piston's height the solver finds is compared with layout.py's crank and rod, and the
whole assembly is checked for interference. Parts that pass close to one another without being jointed
are listed with the smallest gap found, so a rubbing pair shows up before it is printed.

Run from scripts/ after build.sh:  python3 verify.py [step_degrees] [--fast]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import layout as g  # noqa: E402

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
ASM = os.path.join(HERE, "..", "solidcraft", "assembly.solidcraft")
OUT = os.path.join(HERE, "build")
# Modelled screw threads, meshed as a screwed-in pair is: where the two helices run side by side the
# kernel's surfaces touch by a few thousandths of a cubic millimetre, which is not a clash.
THREADS = {frozenset(("Head cover", "Outlet barb"))}
THREAD_TOUCH = 0.05     # mm3
# the TPU feet's pegs are a press fit in the base
FITS = {frozenset(("Base", f)) for f in ("Foot", "Foot 2", "Foot 3", "Foot 4")}
NEAR = float(os.environ.get("NEAR", "0.45"))


def groups():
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
    cmds, index = [], []
    for dphi in range(0, 360, step):
        cmds.append({"command": "joint.drive", "params": {"joint": "Crank", "value": dphi, "quiet": True}})
        cmds.append({"command": "occurrence.properties", "params": {"occurrence": "piston"}})
        cmds.append({"command": "inspect.interference", "params": {"budget_s": 120}})
        if near:
            cmds.append({"command": "inspect.clearance", "params": {"clearance": NEAR}})
        index.append(dphi)
    script, result = os.path.join(OUT, "verify.json"), os.path.join(OUT, "verify_result.json")
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f)
    subprocess.run([CLI, "run", script, "--in", ASM, "--results", "--json-out", result, "--quiet"], check=True)
    res = json.load(open(result))
    per = 4 if near else 3
    of, jointed = groups()
    rows, clashes, tight, z0 = [], {}, {}, None
    for i, dphi in enumerate(index):
        block = res[i * per:(i + 1) * per]
        z = block[1]["bodies"][0]["center_of_mass"][2]
        if z0 is None:
            z0 = z
        inter = block[2]
        for it in (block[3].get("near", []) if near else []):
            ga, gb = of.get(it["a"]), of.get(it["b"])
            if ga == gb or frozenset((ga, gb)) in jointed:
                continue
            key = tuple(sorted((it["a"], it["b"])))
            if key not in tight or it["distance_mm"] < tight[key][0]:
                tight[key] = (it["distance_mm"], dphi, [round(x, 1) for x in it["from"]])
        bad = 0
        for it in inter.get("interferences", []):
            pair = frozenset((it["a"], it["b"]))
            if pair in FITS or (pair in THREADS and it["volume_mm3"] < THREAD_TOUCH):
                continue
            bad += 1
            key = tuple(sorted((it["a"], it["b"])))
            if key not in clashes or it["volume_mm3"] > clashes[key][0]:
                clashes[key] = (it["volume_mm3"], dphi, [round(v, 1) for v in it["center"]])
        # the joint's sense is the solver's: take whichever way round matches
        want = [g.wrist_z(g.PHI0 + s * dphi) - g.wrist_z() for s in (1, -1)]
        rows.append((dphi, z - z0, want, bad, len(inter.get("unchecked", []))))
    sense = min((0, 1), key=lambda k: sum(abs(r[1] - r[2][k]) for r in rows))
    return [(d, dz, w[sense], n, u) for d, dz, w, n, u in rows], clashes, tight


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    step = int(args[0]) if args else 15
    rows, clashes, tight = run(step, near="--fast" not in sys.argv)
    print("crank  piston rise  layout.py   error   clashes")
    worst = 0.0
    for d, dz, want, n, u in rows:
        worst = max(worst, abs(dz - want))
        print("%5d  %10.3f  %10.3f  %+7.4f   %d%s" % (d, dz, want, dz - want, n, "  (unchecked %d)" % u if u else ""))
    print("\nlargest disagreement with layout.py: %.4f mm" % worst)
    if tight:
        print("\nunjointed parts closer than %.2f mm (smallest gap over the turn):" % NEAR)
        for (a, b), (dist, d, at) in sorted(tight.items(), key=lambda kv: kv[1][0]):
            print("  %-34s %-34s %5.2f mm  crank +%d, at %s" % (a, b, dist, d, at))
    if clashes:
        print("\ninterference (worst pose for each pair):")
        for (a, b), (vol, d, centre) in sorted(clashes.items(), key=lambda kv: -kv[1][0]):
            print("  %-28s %-28s %8.3f mm3  crank +%d, at %s" % (a, b, vol, d, centre))
        sys.exit(1)
    if worst > 0.01:
        sys.exit("the assembly's piston does not move as layout.py says")
    print("no interference at any crank angle")
