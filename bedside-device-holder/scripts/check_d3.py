#!/usr/bin/env python3
"""Numeric checks of the production holder (Concept D3), measured by SolidCraft's kernel.

    python3 check_d3.py [MODEL] [--design FILE.solidcraft]

MODEL is the model's folder (default: the one this script is in), after build.sh has run.
--design checks another saved design instead, an older build for instance, to see which checks
it fails.

Each check is a number worked out from the design intent, not read back from the build:
- the size, that it is one closed sound body, the five #6 screw holes and a straight driver path
  to each of them;
- for the features the review marks asked for, small probe boxes that must be empty (material
  was removed there: a chamfer, a round, a window, the centre well) or solid (the material that
  must stay beside it). A probe is a box body laid over the part; inspect.interference then
  gives the volume the two share. Empty is under 1 % of the box, solid over 99 %.

Coordinates are the design's (X across, Y out from the bedstand with Y = 0 its face, Z up from
the bed). The STL part-reviewer shows is the same part moved in Y only: STL y = design y + the
STL's bbox min y.

Exit status 1 when a check fails.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
NAME = "concept_d3_outboard_sill"

# ---------------------------------------------------------------- the design intent, in numbers
W2, D, H = 99.5, 50.1, 62.0          # half width, depth of the cradle's front face, body height
BAYS = (-51.5, 51.5)                 # phone bay centres; each cord gap is 34 mm wide
SIZE = (199.0, 63.48, 76.0)          # overall, with the balconies (their rounded noses reach 63.48)
SCREWS = [(-88.0, 68.0), (0.0, 68.0), (88.0, 68.0), (-84.0, 14.0), (84.0, 14.0)]
SCREW_D = 3.9

EMPTY, SOLID = "empty", "solid"


def probes():
    """(mark, what, min corner, max corner, expected)"""
    out = []

    def add(mark, what, lo, hi, want):
        out.append((mark, what, lo, hi, want))

    def both(mark, what, lo, hi, want):
        """The probe and its mirror image in X."""
        add(mark, what + " (right)", lo, hi, want)
        add(mark, what + " (left)", (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), want)

    # id=5222 "seems like a wonky chamfer": one rolled 1.8 mm lip all round each balcony's top
    # edge, on a wall that is 3.0 mm everywhere round the cup.
    both(5222, "balcony flank top edge is rounded", (61.3, 52.6, 13.7), (61.6, 53.6, 14.0), EMPTY)
    both(5222, "balcony nose top edge is rounded", (59.1, 61.1, 13.7), (59.4, 61.4, 14.0), EMPTY)
    both(5222, "balcony wall beside the cup is whole", (58.8, 55.2, 10.8), (61.4, 56.2, 11.8), SOLID)
    both(5222, "balcony wall round the nose is whole", (57.9, 59.9, 10.8), (58.9, 60.9, 11.8), SOLID)
    both(5222, "plug cup is open", (55.0, 54.5, 11.0), (58.0, 57.0, 13.8), EMPTY)

    # id=5817 "chamfer here and the bay on the left side": one 1.4 mm chamfer along the front top
    # rim, the shoulders, both sides of both cord gaps, the sills, the R12 corners and the sides.
    for edge, s in ((-68.5, -1.0), (-34.5, 1.0), (34.5, -1.0), (68.5, 1.0)):
        x = sorted((edge, edge + 0.4 * s))
        add(5817, "cord gap edge at x=%g is chamfered" % edge, (x[0], D - 0.4, 35.0), (x[1], D, 36.0), EMPTY)
        x = sorted((edge + 1.1 * s, edge + 1.5 * s))
        add(5817, "wall behind that chamfer is whole", (x[0], D - 0.9, 35.0), (x[1], D - 0.5, 36.0), SOLID)
    for bx in BAYS:
        add(5817, "sill front edge of the bay at x=%g is chamfered" % bx,
            (bx + 11.0, D - 0.4, 13.6), (bx + 11.8, D, 14.0), EMPTY)
    add(5817, "top rim is chamfered", (-0.5, D - 0.4, H - 0.4), (0.5, D, H), EMPTY)
    add(5817, "gap shoulder is chamfered", (-32.0, D - 0.3, 59.25), (-31.75, D, 59.5), EMPTY)
    both(5817, "R12 corner top edge is chamfered", (95.6, 46.2, H - 0.3), (95.9, 46.5, H), EMPTY)
    both(5817, "side wall top edge is chamfered", (W2 - 0.4, 20.0, H - 0.4), (W2, 21.0, H), EMPTY)

    # id=5988 "the heavy wall here seems unfortunate": two 3 mm fins and an open well, a slit in
    # the spine, and nothing solid behind the centre windows.
    add(5988, "centre well is open", (-4.0, 30.0, 8.0), (4.0, 44.0, 60.0), EMPTY)
    both(5988, "3 mm fin beside the well is whole", (5.2, 30.0, 40.0), (7.8, 44.0, 50.0), SOLID)
    add(5988, "spine slit is open", (-1.5, 46.0, 20.0), (1.5, 50.0, 45.0), EMPTY)
    both(5988, "spine mullion is whole", (3.5, 46.2, 20.0), (8.0, 49.6, 22.0), SOLID)
    both(5988, "nothing stands behind the centre arch window", (9.0, 41.0, 10.0), (14.0, 45.6, 20.0), EMPTY)

    # id=6236 "why is this design element not carried through to the sides?": the leaf window,
    # the arch window and the honeycomb pocket on both side walls.
    both(6236, "side leaf window is open right through", (94.0, 29.7, 33.5), (W2 + 0.1, 30.7, 34.5), EMPTY)
    both(6236, "side arch window is open right through", (94.0, 34.0, 10.0), (W2 + 0.1, 36.0, 13.0), EMPTY)
    both(6236, "side honeycomb pocket is recessed", (98.4, 13.0, 49.0), (W2 + 0.1, 15.0, 51.0), EMPTY)
    both(6236, "side wall behind the panel is whole", (95.5, 5.0, 20.0), (99.0, 6.5, 40.0), SOLID)

    # What must not have changed: the device pockets.
    both(None, "phone bay is clear", (12.0, 29.0, 6.5), (90.0, 45.0, 61.0), EMPTY)
    add(None, "tablet slot is clear", (-93.0, 4.7, 6.5), (93.0, 23.7, 61.0), EMPTY)
    return out


def run(design, steps):
    with tempfile.TemporaryDirectory() as tmp:
        s, o = os.path.join(tmp, "s.json"), os.path.join(tmp, "o.json")
        with open(s, "w") as f:
            json.dump(steps, f)
        r = subprocess.run([CLI, "run", s, "--in", design, "--results", "--json-out", o, "--quiet"],
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("solidcraft-cli failed: " + (r.stdout + r.stderr)[-600:])
        with open(o) as f:
            return [x.get("result", x) if isinstance(x, dict) else x for x in json.load(f)]


def main():
    args = sys.argv[1:]
    design = None
    if "--design" in args:
        i = args.index("--design")
        design = args[i + 1]
        del args[i:i + 2]
    model = os.path.abspath(args[0]) if args else os.path.dirname(HERE)
    design = design or os.path.join(model, "solidcraft", NAME + ".solidcraft")
    if not os.path.exists(design):
        raise SystemExit("no design at %s (run build.sh first)" % design)

    body = run(design, [{"command": "inspect.measure", "params": {}}])[0]["bodies"]
    part = body[0]["name"]
    ps = probes()
    steps = [{"command": "inspect.check_body", "params": {"tiny_mm": 0.05}},
             {"command": "inspect.holes", "params": {"body": part}}]
    for x, z in SCREWS:
        # a 6.5 mm driver shaft, 50 mm straight out from the rim of the screw's countersink
        steps.append({"command": "inspect.socket_reach",
                      "params": {"edge": [x, 4.2, z + 4.1], "diameter": 6.5, "length": 50.0}})
    for k, (_, _, lo, hi, _) in enumerate(ps):
        steps.append({"command": "solid.box",
                      "params": {"corner": list(lo), "length": hi[0] - lo[0], "width": hi[1] - lo[1],
                                 "height": hi[2] - lo[2], "operation": "new", "body_name": "probe%d" % k}})
    steps.append({"command": "inspect.interference", "params": {"bodies": [part], "against": "*"}})
    res = run(design, steps)
    sound, holes, reach, clash = res[0], res[1], res[2:2 + len(SCREWS)], res[-1]

    rows = []       # (mark, what, expected, measured, ok)

    def row(mark, what, want, got, ok):
        rows.append((mark, what, want, got, bool(ok)))

    b = body[0]["bbox"]
    size = [b["max"][i] - b["min"][i] for i in range(3)]
    row(None, "overall size, mm", "%.1f x %.2f x %.1f" % SIZE, "%.1f x %.2f x %.1f" % tuple(size),
        all(abs(size[i] - SIZE[i]) <= 0.05 for i in range(3)))
    row(None, "bodies, closed", "1, closed", "%d, %s" % (len(body), "closed" if body[0]["closed"] else "OPEN"),
        len(body) == 1 and body[0]["closed"])
    row(None, "body check", "no errors", "%s, %d errors" % (sound["verdict"], sound["bodies"][0]["errors"]),
        sound["bodies"][0]["errors"] == 0)
    found = sorted((round(h["center"][0], 2), round(h["center"][2], 2)) for h in holes["holes"]
                   if abs(h["diameter"] - SCREW_D) < 0.01 and h["through"] and abs(abs(h["axis"][1]) - 1.0) < 1e-6)
    row(None, "through holes %.1f mm along Y" % SCREW_D, "%d at %s" % (len(SCREWS), sorted(SCREWS)),
        "%d at %s" % (len(found), found), found == sorted(SCREWS))
    for (x, z), r in zip(SCREWS, reach):
        row(None, "6.5 mm driver reaches the screw at (%g, %g)" % (x, z), "clear for 50 mm",
            "clear" if r["clear"] else "blocked by %s" % r["blocked"], r["clear"])

    shared = {i["b"] if i["a"] == part else i["a"]: i["volume_mm3"] for i in clash["interferences"]}
    for k, (mark, what, lo, hi, want) in enumerate(ps):
        vol = (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2])
        frac = shared.get("probe%d" % k, 0.0) / vol
        ok = frac <= 0.01 if want == EMPTY else frac >= 0.99
        row(mark, what, want, "%.0f %% solid" % (100.0 * frac), ok)

    width = max(len(r[1]) for r in rows)
    bad = 0
    for mark, what, want, got, ok in rows:
        bad += not ok
        print("%-4s  %-7s %-*s  expected %-22s measured %s" % (
            "PASS" if ok else "FAIL", ("id=%d" % mark) if mark else "", width, what, want + ",", got))
    print("\n%s: %d checks, %d failed" % (os.path.relpath(design), len(rows), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
