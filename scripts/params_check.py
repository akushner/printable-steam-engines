#!/usr/bin/env python3
"""Change every parameter of every printed part's design and see that the part rebuilds.

Each base parameter (not the derived ones) is nudged in turn in the built .solidcraft file:
lengths by +0.4 mm, counts by -2. The design must recompute without errors, stay one body,
and either change volume or move (a parameter of the depth stack can shift a link without
reshaping it). Nothing is saved.

    python3 params_check.py MODEL [part ...]     MODEL is a model's folder, after its build.sh has run
"""
import json
import os
import subprocess
import sys
import tempfile

MODEL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
BUILD = os.path.join(MODEL, "scripts", "build")
CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")


def run(design, commands):
    with tempfile.TemporaryDirectory() as tmp:
        script, out = os.path.join(tmp, "s.json"), os.path.join(tmp, "o.json")
        json.dump({"commands": commands}, open(script, "w"))
        r = subprocess.run([CLI, "run", script, "--in", design, "--results", "--json-out", out, "--quiet"],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out):
            return None, (r.stdout + r.stderr).strip()[-300:]
        return json.load(open(out)), ""


def volume(reply):
    """Body count, total volume, and the bounding box as one tuple."""
    bodies = reply.get("bodies", [])
    box = tuple(round(v, 4) for b in bodies for v in b["bbox"]["min"] + b["bbox"]["max"])
    return len(bodies), sum(b.get("volume_mm3", b.get("volume", 0.0)) for b in bodies), box


def main():
    want = sys.argv[2:]
    bad = tried = 0
    for line in open(os.path.join(BUILD, "parts.txt")):
        name, title, kind, note = line.rstrip("\n").split("\t")
        if kind != "print" or (want and name not in want):
            continue
        design = os.path.join(MODEL, "solidcraft", name + ".solidcraft")
        script = json.load(open(os.path.join(BUILD, name + ".json")))["commands"]
        base = [c["params"] for c in script if c["command"] == "parameters.add"
                and c["params"]["expression"].replace(" mm", "").replace(".", "").isdigit()]
        res, err = run(design, [{"command": "inspect.measure", "params": {}}])
        n0, v0, box0 = volume(res[0])
        row = []
        for p in base:
            old = float(p["expression"].replace(" mm", ""))
            new = "%g" % (old - 2) if p.get("unit") == "" else "%g mm" % (old + 0.4)
            res, err = run(design, [{"command": "parameters.change", "params": {"changes": {p["name"]: new}}},
                                    {"command": "inspect.measure", "params": {}}])
            tried += 1
            if res is None:
                row.append("%s: FAILED (%s)" % (p["name"], err.splitlines()[-1] if err else "no reply"))
                bad += 1
                continue
            errors = res[0].get("errors", [])
            n1, v1, box1 = volume(res[1])
            if errors or n1 != 1:
                row.append("%s: FAILED (%d bodies, %s)" % (p["name"], n1, json.dumps(errors)[:120]))
                bad += 1
            elif abs(v1 - v0) < 1e-6 and box1 == box0:
                row.append("%s: no effect" % p["name"])
                bad += 1
            elif abs(v1 - v0) < 1e-6:
                row.append("%s moves it" % p["name"])
            else:
                row.append("%s %+.1f mm3" % (p["name"], v1 - v0))
        print("%-16s %s" % (name, "; ".join(row) if row else "(no parameters)"))
    print("\n%d parameter changes tried, %d problems" % (tried, bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
