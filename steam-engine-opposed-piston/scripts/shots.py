#!/usr/bin/env python3
"""Four pictures of a design, framed on its bounding box: front, back, from above and from below.

    python3 shots.py DESIGN.solidcraft OUT_PREFIX      writes OUT_PREFIX_front.png and so on
"""
import json
import math
import os
import subprocess
import sys

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
VIEWS = {"front": (-0.6, 0.35), "back": (2.5, 0.35), "above": (-0.3, 1.2), "below": (-0.6, -0.9)}


def box(design):
    out = subprocess.run([CLI, "eval", "--in", design], capture_output=True, text=True, check=True).stdout
    lo, hi = [1e9] * 3, [-1e9] * 3
    for b in json.loads(out).get("bodies", []):
        bb = b.get("bbox") or b.get("bounding_box") or {}
        if "min" in bb:
            lo = [min(lo[i], bb["min"][i]) for i in range(3)]
            hi = [max(hi[i], bb["max"][i]) for i in range(3)]
    return lo, hi


def main(design, prefix, views=VIEWS, width=1100, height=900):
    lo, hi = box(design)
    if lo[0] > hi[0]:
        raise SystemExit("no bounding box for %s" % design)
    target = [0.5 * (lo[i] + hi[i]) for i in range(3)]
    size = math.sqrt(sum((hi[i] - lo[i]) ** 2 for i in range(3)))
    for name, (yaw, pitch) in views.items():
        cam = {"target": target, "yaw": yaw, "pitch": pitch, "distance": max(30.0, 1.25 * size)}
        subprocess.run([CLI, "snapshot", "--in", design, "--out", "%s_%s.png" % (prefix, name), "--camera", json.dumps(cam),
                        "--width", str(width), "--height", str(height), "--no-grid", "--no-axes"],
                       capture_output=True, text=True, check=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
