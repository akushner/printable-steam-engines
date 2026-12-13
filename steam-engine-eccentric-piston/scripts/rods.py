"""Connecting rods (8) and guide arms (9): 5.000 in centres, 0.375 bar, 0.375 end radius (0.750 OD),
5.0 mm thick (exact width of 685ZZ and 624ZZ bearings -> bearings press in dead flush on a flat bench!).
  - Connecting rods carry 4x 624ZZ (4 x 13 x 5 mm) press-fit bearings on 4 mm brass crank pins
  - Guide arms carry 4x 685ZZ (5 x 11 x 5 mm) press-fit bearings on 5 mm brass crankshaft & piston axle
"""
import kin
from layout import *  # noqa: F401,F403

S0 = kin.solve(0.0)
C = (0.0, float(Z_CRANK))
A = S0["axle"]
PINS = S0["pins"]


def _bar(c0, c1):
    return geo.dogbone((mm(c0[0]), mm(c0[1])), mm(ROD_END_R),
                       (mm(c1[0]), mm(c1[1])), mm(ROD_END_R),
                       mm(ROD_W), fillet=2.0)


def rods():
    pocket_d = B624[1] + BRG_FIT
    for k, (p0, p1, yp) in enumerate((
        (PINS["shaft1"], PINS["axle1"], Y_ROD),
        (PINS["shaft2"], PINS["axle2"], mirror_y(Y_ROD)),
    )):
        side = "front" if k == 0 else "back"
        name = "rod_" + side
        title = "Connecting rod, " + side
        p = Part(name, title, "steel")
        p.prism("XZ", mm(yp[0]), _bar(p0, p1), mm(ROD_T), "Bar")
        p.hole("XZ", mm(yp[0]), [(mm(p0[0]), mm(p0[1])), (mm(p1[0]), mm(p1[1]))],
               pocket_d, mm(ROD_T), "624ZZ pockets")
        # Break the outer exposed perimeter edge (prints inner face down -> outer chamfer UP!)
        oy = yp[0] if k == 0 else yp[1]
        iy = yp[1] if k == 0 else yp[0]
        p.raw("solid.chamfer", edges=[[mm(p0[0] + ROD_END_R), mm(oy), mm(p0[1])]],
              distance=0.7, tangent_chain=True, name="Outer edge break")
        if k == 0:
            mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            p.write((mm(mid[0]), mm(iy), mm(mid[1])),
                    "light-grey PLA, inner face down (bevel up); press 2x 624ZZ flush on bench")
        else:
            p.write(None, copy_of="rod_front")
        tag = "f" if k == 0 else "b"
        bearing_part("brg_rod_%s_bot" % tag, "Rod 624ZZ, %s bottom" % side,
                     mm(yp[0]), (mm(p0[0]), mm(p0[1])), B624, "624ZZ")
        bearing_part("brg_rod_%s_top" % tag, "Rod 624ZZ, %s top" % side,
                     mm(yp[0]), (mm(p1[0]), mm(p1[1])), B624, "624ZZ")


def arms():
    pocket_d = B685[1] + BRG_FIT
    for k, yp in enumerate((Y_ARM, mirror_y(Y_ARM))):
        side = "front" if k == 0 else "back"
        name = "arm_" + side
        title = "Arm, " + side
        p = Part(name, title, "steel")
        p.prism("XZ", mm(yp[0]), _bar(C, A), mm(ROD_T), "Bar")
        p.hole("XZ", mm(yp[0]), [(mm(C[0]), mm(C[1])), (mm(A[0]), mm(A[1]))],
               pocket_d, mm(ROD_T), "685ZZ pockets")
        oy = yp[0] if k == 0 else yp[1]
        iy = yp[1] if k == 0 else yp[0]
        p.raw("solid.chamfer", edges=[[mm(C[0] + ROD_END_R), mm(oy), mm(C[1])]],
              distance=0.7, tangent_chain=True, name="Outer edge break")
        if k == 0:
            mid = ((C[0] + A[0]) / 2, (C[1] + A[1]) / 2)
            p.write((mm(mid[0]), mm(iy), mm(mid[1])),
                    "light-grey PLA, inner face down (bevel up); press 2x 685ZZ flush on bench")
        else:
            p.write(None, copy_of="arm_front")
        tag = "f" if k == 0 else "b"
        bearing_part("brg_arm_%s_bot" % tag, "Arm 685ZZ, %s bottom" % side,
                     mm(yp[0]), (mm(C[0]), mm(C[1])), B685, "685ZZ")
        bearing_part("brg_arm_%s_top" % tag, "Arm 685ZZ, %s top" % side,
                     mm(yp[0]), (mm(A[0]), mm(A[1])), B685, "685ZZ")


def build():
    rods()
    arms()
