"""Print first: the head's socket for the tube with its O-ring groove, the crank disc's bore for the motor's
shaft, and a 623 bearing's pocket, so that a size that needs changing shows before the parts are printed."""
from layout import *  # noqa: F401,F403

F = (-110.0, -20.0)             # where it is modelled (x, y); its underside is z = 0
CEIL = 2.0                      # the floor under the socket: the head's inside face, printed the same way up
DEPTH = 12.0


def fit_test():
    p = Part("fit_test", "Fit test", "clear")
    x, y = F
    p.prism("XY", 0.0, geo.rect((x - 20.0, y - 20.0), (x + 20.0, y + 20.0), 3.0), CEIL + DEPTH, "Block")
    p.prism("XY", 0.0, geo.rect((x + 19.0, y - 20.0), (x + 36.0, y + 20.0), 3.0), 8.0, "Lug")
    p.hole("XY", CEIL, F, TUBE_FIT, DEPTH, "Tube socket")
    p.hole("XY", 0.0, F, 10.0, CEIL, "Vent")
    # the head's groove, the same way up as the head prints: flat wall low, the 45 degree roof above
    rs, rg, gz = float(TUBE_FIT) / 2 - 0.05, HEAD_GROOVE / 2, CEIL + (Z_CEIL - HEAD_GROOVE_Z)
    revolve_cut(p, "XZ", y, geo.rounded([(x + rs, gz), (x + rg, gz), (x + rg, gz + GROOVE_W),
                                         (x + rs, gz + GROOVE_W + (rg - rs))], 0.0),
                {"origin": [x, y, 0.0], "dir": [0.0, 0.0, 1.0]}, "O-ring groove")
    d = (x + 28.0, y + 10.0)
    p.hole("XY", 0.0, d, SHAFT_BORE, 8.0, "Shaft bore")
    key = float(SHAFT_KEY) - float(SHAFT_BORE) / 2
    p.prism("XY", 0.0, geo.rect((d[0] - 3.3, d[1] - 3.3), (d[0] - key, d[1] + 3.3), 0.0), 8.0, "Shaft key")
    p.hole("XY", 0.0, (x + 28.0, y - 10.0), BRG_FIT + BRG[1], 8.0, "Bearing pocket")
    p.write((x - 15.0, y - 15.0, 0.0), "on its underside, as the head prints; no supports")


def build():
    fit_test()
