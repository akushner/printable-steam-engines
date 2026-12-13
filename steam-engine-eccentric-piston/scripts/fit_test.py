"""Fit-test plate: print FIRST (alongside the hose barb) to calibrate every bearing press-fit,
brass-rod bore, piston, spool, screw, and threaded-barb tolerance before printing the engine.

Tests every critical clearance in one flat, support-free coupon (0.12 mm layers, 100% infill):
  - 2.000 in bore gauge for the eccentric piston + 0.250 in cover slot for the 5 mm brass axle
  - Stepped 685ZZ (11 mm OD) bearing press-fit pockets (-0.05, nominal +0.10, +0.20 mm)
  - Stepped 624ZZ (13 mm OD) bearing press-fit pockets (-0.05, nominal +0.10, +0.20 mm)
  - 5 mm & 4 mm brass rod snug/setscrew bores + 4 mm brass valve-pivot running bores
  - 1/2 in spool-valve bore, 3 mm bearing dowel, M3 & M4 tap/clearance holes
  - Repo-standard M8 x 1.25 threaded socket to test-screw the printed Hose barb!
"""
from layout import *  # noqa: F401,F403

W, D, T = 6.200, 2.600, 0.300   # inches (157.5 x 66.0 x 7.62 mm; thick enough for full 5.5 mm M8x1.25 socket!)


def fit_test():
    p = Part("fit_test", "Fit test", "brass")
    p.prism("XY", 0.0,
            geo.rect((mm(-W / 2), mm(-D / 2)), (mm(W / 2), mm(D / 2)), mm(0.150)),
            mm(T), "Coupon")
    # 2.000 in bore for piston test (left end, X = -1.800)
    p.hole("XY", 0.0, (mm(-1.800), mm(0.0)), BORE_D, mm(T), "Piston bore")
    # 0.250 in wide cover slot for 5 mm brass axle (X = -0.450..0.350, Y = +0.720)
    slot = geo.rect((mm(-0.450), mm(0.720 - float(SLOT_W) / 2)),
                    (mm(0.350), mm(0.720 + float(SLOT_W) / 2)),
                    mm(float(SLOT_W) / 2))
    p.cut("XY", 0.0, [slot], mm(T), "Cover slot")
    # Stepped 685ZZ (11 mm OD) press-fit bearing pockets (-0.05, nominal, +0.10 mm) along middle row
    for k, delta in enumerate((-0.05, 0.0, 0.10)):
        x = -0.350 + k * 0.620
        d = B685[1] + float(BRG_FIT) + delta
        p.hole("XY", 0.0, (mm(x), mm(0.0)), d, mm(T), "685ZZ pocket %d" % (k + 1))
    # Stepped 624ZZ (13 mm OD) press-fit bearing pockets (-0.05, nominal, +0.10 mm) along bottom row
    for k, delta in enumerate((-0.05, 0.0, 0.10)):
        x = -0.350 + k * 0.700
        d = B624[1] + float(BRG_FIT) + delta
        p.hole("XY", 0.0, (mm(x), mm(-0.700)), d, mm(T), "624ZZ pocket %d" % (k + 1))
    # 1/2 in spool-valve bore (upper middle)
    p.hole("XY", 0.0, (mm(1.050), mm(0.680)), VALVE_BORE_D, mm(T), "Valve bore")
    # Brass rod bores: 5 mm snug, 4 mm snug, 4 mm pivot running, 3 mm dowel
    p.hole("XY", 0.0, (mm(1.700), mm(0.680)), SHAFT_ROD_D + ROD_PRESS_FIT, mm(T), "5 mm shaft bore")
    p.hole("XY", 0.0, (mm(1.700), mm(0.050)), CRANK_PIN_ROD_D + ROD_PRESS_FIT, mm(T), "4 mm crank pin bore")
    p.hole("XY", 0.0, (mm(2.050), mm(0.050)), float(PIVOT_PIN_D) + mm(float(PIN_FIT_CLEAR)), mm(T), "4 mm pivot bore")
    p.hole("XY", 0.0, (mm(1.700), mm(-0.700)), DOWEL_D, mm(T), "3 mm dowel")
    # M3 & M4 tap/clearance holes
    p.hole("XY", 0.0, (mm(2.050), mm(-0.700)), M3_TAP, mm(T), "M3 tap")
    p.hole("XY", 0.0, (mm(2.380), mm(-0.700)), M3_CLR, mm(T), "M3 clearance")
    p.hole("XY", 0.0, (mm(2.400), mm(0.050)), M4_TAP, mm(T), "M4 tap")
    p.hole("XY", 0.0, (mm(2.750), mm(0.050)), M4_CLR, mm(T), "M4 clearance")
    # Repo-standard M8 x 1.25 threaded barb socket on the upper-right corner (open upward!)
    bx, by = mm(2.550), mm(0.680)
    p.hole("XY", mm(T), (bx, by), SOCKET_D, THREAD_LEN + SOCKET_FLOOR, "Barb socket", "negative")
    p.thread((bx + SOCKET_D / 2.0, by, mm(T) - THREAD_LEN / 2.0), THREAD_IN, "Barb socket thread")
    p.raw("solid.chamfer", edges=[[0.0, mm(-D / 2), mm(T)]], distance=0.8, tangent_chain=True, name="Top edge break")
    p.write((mm(-W / 2 + 0.15), mm(-D / 2 + 0.15), 0.0),
            "brass (0.12 mm, solid), flat on underside (barb socket up); tests 685ZZ & 624ZZ press fits + rods + barb")


def acrylic_jig():
    """3D-printable cutting & drilling guide for making the front cylinder cover from 2 mm clear acrylic
    (Lucite) sheet. Matches the exact octagonal outline, all 6 M3 holes, and the 5.00 in radius curved
    axle slot of cover_front, with a 2 mm perimeter ledge to hold the acrylic blank square while scribing
    and drilling (clamp the blank to the flat underside, drill the 6 holes, then scribe & file the slot)."""
    p = Part("acrylic_jig", "2 mm acrylic cover drill jig", "brass")
    z_lo, z_hi = Z_CHAMBER_MID - COVER_H / 2, Z_CHAMBER_MID + COVER_H / 2
    hw = COVER_W / 2
    ch_x, ch_z = 0.280, 0.580
    outline = geo.rounded([
        (mm(-ch_x), mm(z_lo)), (mm(ch_x), mm(z_lo)),
        (mm(hw), mm(z_lo + ch_z)), (mm(hw), mm(z_hi - ch_z)),
        (mm(ch_x), mm(z_hi)), (mm(-ch_x), mm(z_hi)),
        (mm(-hw), mm(z_hi - ch_z)), (mm(-hw), mm(z_lo + ch_z)),
    ], 2.0)
    # 6.0 mm thick rigid drill guide bushing block (XZ plane, flat on Y = 0)
    jig_t = 6.0
    p.prism("XZ", 0.0, outline, jig_t, "Drill guide")
    # Exact 5.00 in radius curved axle slot cutout (scribe / file guide)
    half = 8.80
    r_in, r_out = float(ROD_L) - float(SLOT_W) / 2, float(ROD_L) + float(SLOT_W) / 2
    slot = geo.arc_band((0.0, mm(float(Z_CRANK))), mm(r_in), mm(r_out), 90.0 - half, 90.0 + half)
    p.cut("XZ", 0.0, [slot], jig_t, "Curved slot guide")
    # Exact 6 M3 mounting hole drill guides (3.3 mm dia)
    z_top = float(FRAME_H) - 0.300
    z_up = z_top - 0.600
    z_dn = z_up - 2.320
    z_bot = z_dn - 0.600
    x_leg = (float(BORE_D) + float(SIDE_T)) / 2.0
    scr_pts = [
        (0.0, mm(z_top)), (0.0, mm(z_bot)),
        (mm(-x_leg), mm(z_up)), (mm(x_leg), mm(z_up)),
        (mm(-x_leg), mm(z_dn)), (mm(x_leg), mm(z_dn)),
    ]
    p.hole("XZ", 0.0, scr_pts, M3_CLR, jig_t, "M3 drill guides")
    # Also note: a 4.35 mm printed spacer frame lets a 2 mm acrylic cover match the 6.35 mm (1/4 in) Y-stack
    p.write((0.0, 0.0, mm(z_top - 0.30)),
            "brass PLA (solid), flat on face; clamp over 2 mm acrylic sheet to scribe outline, slot & drill 6x M3 holes")


def build():
    fit_test()
    acrylic_jig()
