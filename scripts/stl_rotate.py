#!/usr/bin/env python3
"""Turn a binary STL about the vertical axis and set it back on the bed's corner.

For a part that only fits the bed across its diagonal. The reversing engine's base
is 266 mm long and the A1's plate is 256 mm square: turned 45 degrees it fits
(242 x 242 mm). That model's build.sh does this right after the base is exported,
so its stl/base.stl opens in the slicer already lying the right way. It also turns
two round parts by 1 degree, so Bambu Studio's check for reversed faces does not
misfire on them.

    python3 stl_rotate.py file.stl degrees
"""
import math
import struct
import sys


def rotate(path, degrees):
    with open(path, "rb") as f:
        head = f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        data = bytearray(f.read(50 * n))
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    lo = [1e18, 1e18]
    for i in range(n):
        v = list(struct.unpack_from("<12f", data, 50 * i))
        for k in range(0, 12, 3):
            v[k], v[k + 1] = c * v[k] - s * v[k + 1], s * v[k] + c * v[k + 1]
        struct.pack_into("<12f", data, 50 * i, *v)
        for k in range(3, 12, 3):
            lo[0], lo[1] = min(lo[0], v[k]), min(lo[1], v[k + 1])
    for i in range(n):
        v = list(struct.unpack_from("<12f", data, 50 * i))
        for k in range(3, 12, 3):
            v[k] -= lo[0]
            v[k + 1] -= lo[1]
        struct.pack_into("<12f", data, 50 * i, *v)
    with open(path, "wb") as f:
        f.write(head)
        f.write(struct.pack("<I", n))
        f.write(data)


if __name__ == "__main__":
    rotate(sys.argv[1], float(sys.argv[2]))
