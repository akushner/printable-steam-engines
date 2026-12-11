#!/usr/bin/env python3
"""Overhangs of every printed part, in the way up it prints, measured by SolidCraft.

    python3 overhangs.py MODEL [PART ...]     MODEL is a model's folder, after its build.sh has run

The parts are those listed in the model's scripts/build/parts.txt, or in the file $PARTS_FILE names there
(a model's generator can write one for a single module).

Each part's print face (body.print_face in its script) gives the build direction: straight out of the
bed through the part. SolidCraft's inspect.overhang.report then lists every face steeper than 45 degrees
from vertical, above the bed. A line marked <-- is one that prints badly without support:
- a flat face that faces down (a roof, a bridge, the floor of a pocket that opens onto the bed), or
- a sideways hole or round more than 8 mm across, whose top sags.
Small sideways holes, threads and 45 degree cones print well enough and are listed without a mark.
SolidCraft can't measure some faces. A flat one is then judged here from its normal; a sphere or a
torus is listed as "not measured", to be looked at; a cone or thread (ours are 45 degrees) is skipped.
A part whose note says it prints with support is marked so; its marks may be the supported places.

A face that has been looked at and is fine goes in the model's scripts/overhangs_ok.txt, one line each:
part, TAB, the x y z this report gives for it, TAB, why it is fine. It is then listed as "ok", not marked.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

MODEL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
BUILD = os.path.join(MODEL, "scripts", "build")
CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
ANGLE = 45.0
TOLERANCE = 0.5         # degrees: a 45 degree face measures a hair over
MIN_AREA = 2.0          # mm2: smaller is a sliver at the edge of a cone or a hole, or a tiny step
ROUND_R = 4.05          # sideways rounds over 8 mm across sag at the top
OK_FILE = os.path.join(MODEL, "scripts", "overhangs_ok.txt")


def run(design, steps):
    with tempfile.TemporaryDirectory() as d:
        s, o = os.path.join(d, "s.json"), os.path.join(d, "o.json")
        with open(s, "w") as f:
            json.dump(steps, f)
        r = subprocess.run([CLI, "run", s, "--in", design, "--results", "--json-out", o, "--quiet"],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError((r.stdout + r.stderr)[-400:])
        with open(o) as f:
            return [x.get("result", x) if isinstance(x, dict) else x for x in json.load(f)]


def print_face(name):
    with open(os.path.join(BUILD, name + ".json")) as f:
        script = json.load(f)
    steps = script if isinstance(script, list) else script.get("steps") or script.get("commands") or []
    for s in steps:
        if s.get("command") == "body.print_face":
            return s["params"]["body"], s["params"]["point"]
    return None, None


def bed_normal(faces, point):
    """Outward normal of the flat face the part prints on: the plane through the print point, nearest it."""
    best = None
    for f in faces:
        n = f.get("plane_normal")
        if not n:
            continue
        dist = abs(sum((point[i] - f["point"][i]) * n[i] for i in range(3)))
        if dist > 0.01:
            continue
        gap = math.dist(point, f["centroid"])
        if best is None or gap < best[0]:
            best = (gap, n)
    return best[1] if best else None


def accepted():
    ok = []
    if os.path.exists(OK_FILE):
        with open(OK_FILE) as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    part, at, why = line.rstrip("\n").split("\t")
                    ok.append((part, [float(v) for v in at.split()], why))
    return ok


OK = accepted()


def reviewed(name, at):
    for part, p, why in OK:
        if part == name and math.dist(p, at) < 1.5:
            return why
    return None


def check(name, note):
    body, point = print_face(name)
    if body is None:
        return name, ["  no print face in its script"], 0
    design = os.path.join(MODEL, "solidcraft", name + ".solidcraft")
    faces = run(design, [{"command": "model.faces", "params": {"body": body}}])[0]["faces"]
    n = bed_normal(faces, point)
    if n is None:
        return name, ["  its print point %s is on no flat face" % point], 0
    up = [-c for c in n]
    rep = run(design, [{"command": "inspect.overhang.report",
                        "params": {"body": body, "direction": up, "angle": ANGLE,
                                   "angle_tolerance_deg": TOLERANCE}}])[0]
    info = {f["index"]: f for f in faces}
    lines, bad = [], 0
    for f in sorted(rep.get("faces", []), key=lambda f: -f["area_mm2"]):
        if f["area_mm2"] < MIN_AREA:
            continue
        fc = info.get(f["face"], {})
        kind = fc.get("surface_type", "?")
        r = (fc.get("cylinder") or {}).get("radius")
        roof = kind == "plane" or (kind == "cylinder" and r is not None and r >= ROUND_R)
        at = [round(c, 1) for c in f["steepest_point_mm"]]
        why = reviewed(name, at) if roof else None
        bad += roof and not why
        what = kind + (" r%.1f" % r if r else "")
        lines.append("  %-14s %7.1f mm2  %4.0f deg  at %s%s" % (
            what, f["area_mm2"], f["steepest_angle_deg"], " ".join("%.1f" % c for c in at),
            ("  ok: " + why) if why else "  <--" if roof else ""))
    for u in rep.get("unchecked", []):
        fc = info.get(u.get("face"), {})
        kind = fc.get("surface_type", "?")
        if kind == "plane" and fc.get("area", 0) >= MIN_AREA:
            down = -sum(fc["plane_normal"][i] * up[i] for i in range(3))
            high = sum((fc["point"][i] - point[i]) * up[i] for i in range(3))
            if down > 0 and math.degrees(math.asin(min(1.0, down))) > ANGLE + TOLERANCE and high > 0.05:
                at = [round(c, 1) for c in fc["centroid"]]
                why = reviewed(name, at)
                bad += not why
                lines.append("  %-14s %7.1f mm2  %4.0f deg  at %s%s" % (
                    "plane", fc["area"], math.degrees(math.asin(min(1.0, down))), " ".join("%.1f" % c for c in at),
                    ("  ok: " + why) if why else "  <--"))
        elif kind in ("sphere", "torus"):
            lines.append("  %-14s not measured (face %s): look at it" % (kind, u.get("face")))
    return name, lines, bad


def main():
    want = set(sys.argv[2:])
    parts = []
    with open(os.path.join(BUILD, os.environ.get("PARTS_FILE", "parts.txt"))) as f:
        for line in f:
            col = line.rstrip("\n").split("\t")
            if len(col) >= 3 and col[2] == "print" and (not want or col[0] in want):
                parts.append((col[0], col[3] if len(col) > 3 else ""))
    notes = dict(parts)
    with ThreadPoolExecutor(max_workers=int(os.environ.get("OVERHANG_JOBS", "6"))) as ex:
        results = list(ex.map(lambda p: check(*p), parts))
    total = 0
    for name, lines, bad in results:
        total += bad
        note = notes[name].lower()
        supported = "support" in note and "no support" not in note
        print("%s%s%s" % (name, "  (prints with support)" if supported else "", "" if lines else "  clean"))
        for ln in lines:
            print(ln)
            if ln.endswith("<--"):
                print("%-16s%s" % (name, ln), file=sys.stderr)
    print("\n%d printed parts, %d faces that print badly without support and are not in overhangs_ok.txt (marked <--)"
          % (len(results), total))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
