#!/usr/bin/env python3
"""Volume, body count and printed size of every part, read back from the built designs and STLs.

    python3 report.py MODEL        MODEL is a model's folder, after its build.sh has run
A part that reports more than one body has a feature that failed to join; an
STL with open edges has two faces that only touch (a wall of no thickness).
"""
import json
import os
import struct
import subprocess
import sys

MODEL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
BUILD = os.path.join(MODEL, "scripts", "build")
CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")


def measure(name):
    path = os.path.join(MODEL, "solidcraft", name + ".solidcraft")
    out = subprocess.run([CLI, "eval", "--in", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out).get("bodies", [])


def stl_size(name):
    """(x, y, z) extent of the binary STL as it will lie on the bed, and its count of edges not shared by two faces."""
    with open(os.path.join(MODEL, "stl", name + ".stl"), "rb") as f:
        f.seek(80)
        n = struct.unpack("<I", f.read(4))[0]
        data = f.read(50 * n)
    lo, hi = [1e9] * 3, [-1e9] * 3
    edges = {}
    for i in range(n):
        v = struct.unpack_from("<9f", data, 50 * i + 12)
        for k in range(9):
            lo[k % 3] = min(lo[k % 3], v[k])
            hi[k % 3] = max(hi[k % 3], v[k])
        p = [tuple(round(c, 4) for c in v[k:k + 3]) for k in (0, 3, 6)]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            e = (p[a], p[b]) if p[a] < p[b] else (p[b], p[a])
            edges[e] = edges.get(e, 0) + 1
    return [hi[i] - lo[i] for i in range(3)], sum(1 for c in edges.values() if c != 2)


def stl_mass(name, density=1.24e-3):
    """Mass (g) and moment of inertia about the vertical axis through the centroid (g mm2), printed solid."""
    with open(os.path.join(MODEL, "stl", name + ".stl"), "rb") as f:
        f.seek(80)
        n = struct.unpack("<I", f.read(4))[0]
        data = f.read(50 * n)
    vol = cx = cy = second = 0.0
    for i in range(n):
        v = struct.unpack_from("<9f", data, 50 * i + 12)
        a, b, c = v[0:3], v[3:6], v[6:9]
        d = (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
             + a[2] * (b[0] * c[1] - b[1] * c[0]))
        vol += d / 6
        cx += d / 24 * (a[0] + b[0] + c[0])
        cy += d / 24 * (a[1] + b[1] + c[1])
        for k in (0, 1):
            second += d / 60 * (a[k] * a[k] + b[k] * b[k] + c[k] * c[k] + a[k] * b[k] + a[k] * c[k] + b[k] * c[k])
    cx, cy = cx / vol, cy / vol
    return vol * density, (second - vol * (cx * cx + cy * cy)) * density


def wheel():
    """The flywheel as it runs, if the model says it has one: printed parts solid, plus any steel weights."""
    path = os.path.join(BUILD, "model.json")
    spec = json.load(open(path)).get("wheel") if os.path.exists(path) else None
    if not spec:
        return None
    mass = inertia = 0.0
    for part in spec["parts"]:
        m, i = stl_mass(part)
        mass, inertia = mass + m, inertia + i
    n, g, r = spec.get("weights", 0), spec.get("weight_g", 0.0), spec.get("weight_r", 0.0)
    mass += n * g
    inertia += n * g * r ** 2
    return mass, inertia * 1e-9, n


def main():
    rows, bad = [], 0
    for line in open(os.path.join(BUILD, "parts.txt")):
        name, title, kind, note = line.rstrip("\n").split("\t")
        if kind != "print":
            continue
        bodies = measure(name)
        vol = sum(b.get("volume_mm3", b.get("volume", 0.0)) for b in bodies)
        size, open_edges = stl_size(name)
        rows.append((name, title, len(bodies), vol / 1000.0, size, note, open_edges))
        bad += len(bodies) != 1 or open_edges > 0
    print("%-16s %-18s %6s  %-24s %s" % ("part", "name", "cm3", "on the bed: x, y, height", "print"))
    for name, title, n, vol, size, note, open_edges in rows:
        flag = "" if n == 1 else "   <-- %d bodies" % n
        if open_edges:
            flag += "   <-- %d open edges in the STL" % open_edges
        print("%-16s %-18s %6.2f  %-24s %s%s" % (name, title, vol, "%.1f x %.1f x %.1f" % tuple(size), note, flag))
    print("\n%d printed parts, %.1f cm3 of plastic if solid" % (len(rows), sum(r[3] for r in rows)))
    if wheel():
        mass, inertia, nuts = wheel()
        print("flywheel as it runs: %.0f g, moment of inertia %.2e kg m2 (printed solid%s)"
              % (mass, inertia, ", with %d steel weights" % nuts if nuts else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
