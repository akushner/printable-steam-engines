"""Piston (4), 5 mm brass piston axle, identical cranks (5)(6) with 4 mm brass crank pins,
crankpin caps (7), and bearing inner-ring spacers (15)(16).

Modelled at THETA0 = 0 deg (front crank pin up, back crank pin right, piston eccentricity at 45 deg).
Every printed part lies flat with zero overhangs; all shafts & crank pins are solid brass rod running
in press-fit 685ZZ / 624ZZ ball bearings.
"""
import kin
from layout import *  # noqa: F401,F403

S0 = kin.solve(0.0)
Q = S0["piston"]            # piston centre (x, z)
A = S0["axle"]              # axle centre (x, z)
PHI = math.radians(S0["phi"])


def _dir(deg):
    a = math.radians(deg)
    return (math.sin(a), math.cos(a))


def piston():
    p = Part("piston", "Piston", "steel")
    y0 = Y_MID - float(PISTON_L) / 2
    p.disc("XZ", mm(y0), (mm(Q[0]), mm(Q[1])), PISTON_D - BORE_CLEAR, PISTON_L, "Piston")
    ue = (math.sin(PHI), math.cos(PHI))
    up = (math.cos(PHI), -math.sin(PHI))
    port = (Q[0] + PORT_HOLE_OFF * ue[0], Q[1] + PORT_HOLE_OFF * ue[1])
    h1 = (Q[0] - PIN11_OFF * ue[0] + PIN11_X * up[0], Q[1] - PIN11_OFF * ue[1] + PIN11_X * up[1])
    h2 = (Q[0] - PIN11_OFF * ue[0] - PIN11_X * up[0], Q[1] - PIN11_OFF * ue[1] - PIN11_X * up[1])
    p.hole("XZ", mm(y0), (mm(A[0]), mm(A[1])), SHAFT_ROD_D + ROD_PRESS_FIT, PISTON_L, "5 mm axle bore")
    p.hole("XZ", mm(y0), (mm(port[0]), mm(port[1])), PORT_HOLE_D, PISTON_L, "Balance hole")
    p.hole("XZ", mm(y0), [(mm(h1[0]), mm(h1[1])), (mm(h2[0]), mm(h2[1]))],
           mm(PIN11_D), PISTON_L, "Lightening holes")
    pt = (Q[0] + 0.85 * up[0], Q[1] + 0.85 * up[1])
    p.write((mm(pt[0]), mm(y0), mm(pt[1])),
            "light-grey PLA (0.12 mm, solid), front face down; press & bond onto 5 mm brass axle")


def axle():
    # Solid 5 mm brass rod (hardware=True): runs in 685ZZ bearings in arm_front & arm_back!
    r = Part("axle", "Piston axle", "brass", hardware=True)
    r.disc("XZ", mm(AXLE_Y0), (mm(A[0]), mm(A[1])), SHAFT_ROD_D, mm(AXLE_L), "Rod")
    r.write(None, "5 mm brass rod, %.1f mm long (cut 86 mm; runs in arm 685ZZ bearings)" % mm(AXLE_L))


def _crank(name, title, centre, pin_deg, y_pair, pin_dir, note, copy_of=None):
    """Crank bar (5)(6): 0.750 wide x 0.375 thick, 0.750 throw, bored for 5 mm brass shaft
    (locked by an M3 x 8 setscrew from the tail) and 4 mm brass crank pin. All 4 printed cranks
    are 100% identical!"""
    d = _dir(pin_deg)
    back = (centre[0] - (CRANK_BACK - CRANK_W / 2) * d[0],
            centre[1] - (CRANK_BACK - CRANK_W / 2) * d[1])
    far = (centre[0] + (CRANK_FWD - CRANK_W / 2) * d[0],
           centre[1] + (CRANK_FWD - CRANK_W / 2) * d[1])
    pin = (centre[0] + float(THROW) * d[0], centre[1] + float(THROW) * d[1])
    y0, y1 = y_pair
    ym = 0.5 * (y0 + y1)
    p = Part(name, title, "steel")
    p.prism("XZ", mm(y0),
            geo.bar([(mm(back[0]), mm(back[1])), (mm(far[0]), mm(far[1]))], mm(CRANK_W)),
            mm(CRANK_T), "Bar")
    p.hole("XZ", mm(y0), (mm(centre[0]), mm(centre[1])), SHAFT_ROD_D + ROD_PRESS_FIT, mm(CRANK_T), "5 mm shaft bore")
    p.hole("XZ", mm(y0), (mm(pin[0]), mm(pin[1])), CRANK_PIN_ROD_D + ROD_PRESS_FIT, mm(CRANK_T), "4 mm pin bore")
    # Radial M3 x 8 setscrew from tail (-d direction) onto the 5 mm brass shaft!
    # Tail surface is at CRANK_BACK = 10.67 mm from shaft centre; 5 mm rod is at 2.5 mm -> 8.17 mm wall.
    tail = (centre[0] - CRANK_BACK * d[0], centre[1] - CRANK_BACK * d[1])
    if abs(d[1]) > 0.5:
        # Front cranks (pin_deg = 0 -> d = (0, +1), tail is at -Z)
        p.hole("XY", mm(tail[1]) - 0.5, (mm(centre[0]), mm(ym)), M3_TAP, 9.0, "Set screw tap", "positive")
        fastener(name, "crank set screw", "M3 x 8", (mm(centre[0]), mm(ym), mm(tail[1])), (0, 0, -1), washer=False)
    else:
        # Back cranks (pin_deg = 90 -> d = (+1, 0), tail is at -X)
        p.hole("YZ", mm(tail[0]) - 0.5, (mm(ym), mm(centre[1])), M3_TAP, 9.0, "Set screw tap", "positive")
        fastener(name, "crank set screw", "M3 x 8", (mm(tail[0]), mm(ym), mm(centre[1])), (-1, 0, 0), washer=False)
    # Break outer exposed perimeter edge (prints inner face down -> bevel UP!)
    oy = y1 if pin_dir > 0 else y0
    iy = y0 if pin_dir > 0 else y1
    far_edge = (centre[0] + CRANK_FWD * d[0], centre[1] + CRANK_FWD * d[1])
    p.raw("solid.chamfer", edges=[[mm(far_edge[0]), mm(oy), mm(far_edge[1])]],
          distance=0.8, tangent_chain=True, name="Crank outer edge break")
    mid = ((centre[0] + pin[0]) / 2, (centre[1] + pin[1]) / 2)
    p.write((mm(mid[0]), mm(iy), mm(mid[1])), note, copy_of=copy_of)
    return pin


def cranks():
    c = (0.0, float(Z_CRANK))
    note = "light-grey PLA (solid), inner face down (bevel up); 4 identical cranks"
    _crank("crank_shaft_front", "Crank, shaft front", c, 0.0, Y_CRANK, -1, note)
    _crank("crank_shaft_back", "Crank, shaft back", c, 90.0, mirror_y(Y_CRANK), +1, note, copy_of="crank_shaft_front")
    _crank("crank_axle_front", "Crank, axle front", A, 0.0, Y_CRANK, -1, note, copy_of="crank_shaft_front")
    _crank("crank_axle_back", "Crank, axle back", A, 90.0, mirror_y(Y_CRANK), +1, note, copy_of="crank_shaft_front")

    # Four solid 4 mm brass crank pins (hardware=True): 3 short (18 mm) + 1 long rear drive pin (27 mm)
    by = mirror_y(Y_CRANK)
    pin_specs = [
        ("crank_pin_sf", "Crank pin, shaft front", S0["pins"]["shaft1"], mm(Y_CRANK[1]) - PIN_SHORT_L, PIN_SHORT_L,
         "4 mm brass rod, %.0f mm long (short crank pin)" % PIN_SHORT_L),
        ("crank_pin_af", "Crank pin, axle front", S0["pins"]["axle1"], mm(Y_CRANK[1]) - PIN_SHORT_L, PIN_SHORT_L,
         "4 mm brass rod, %.0f mm long (short crank pin)" % PIN_SHORT_L),
        ("crank_pin_ab", "Crank pin, axle back", S0["pins"]["axle2"], mm(by[0]), PIN_SHORT_L,
         "4 mm brass rod, %.0f mm long (short crank pin)" % PIN_SHORT_L),
        ("crank_pin_sb", "Crank pin, shaft back (drive)", S0["pins"]["shaft2"], mm(by[0]), PIN_LONG_L,
         "4 mm brass rod, %.0f mm long (long coupling drive pin)" % PIN_LONG_L),
    ]
    for nm, title, pt, y0_mm, ln_mm, desc in pin_specs:
        r = Part(nm, title, "brass", hardware=True)
        r.disc("XZ", y0_mm, (mm(pt[0]), mm(pt[1])), CRANK_PIN_ROD_D, ln_mm, "Pin")
        r.write(None, desc)


def pin_covers():
    # Three brass-PLA end caps on the 3 short 4 mm brass crank pins:
    # Inner 6.2 mm (RING624) boss bears ONLY on the 624ZZ inner ring; outer 9.5 mm beveled cap retains it.
    boss_t = 0.6
    cap_t = mm(PIN_COVER_T) - boss_t
    spots = [
        ("pin_cover", "Crankpin cap, shaft front", S0["pins"]["shaft1"], Y_PIN_COVER, -1),
        ("pin_cover_2", "Crankpin cap, axle front", S0["pins"]["axle1"], Y_PIN_COVER, -1),
        ("pin_cover_3", "Crankpin cap, axle back", S0["pins"]["axle2"], mirror_y(Y_PIN_COVER), +1),
    ]
    for k, (name, title, pin, y_pair, sgn) in enumerate(spots):
        p = Part(name, title, "brass")
        px, pz = mm(pin[0]), mm(pin[1])
        if sgn < 0:
            # Front: outer cap at y_pair[0]..y_pair[0]+cap_t, inner boss at y_pair[1]-boss_t..y_pair[1]
            p.disc("XZ", mm(y_pair[0]), (px, pz), mm(PIN_COVER_D), cap_t, "Cap")
            p.disc("XZ", mm(y_pair[1]) - boss_t, (px, pz), RING624, boss_t, "Inner ring boss")
            p.hole("XZ", mm(y_pair[1]), (px, pz), CRANK_PIN_ROD_D + ROD_PRESS_FIT, 2.2, "4 mm pin socket", "negative")
            oy = mm(y_pair[0])
        else:
            p.disc("XZ", mm(y_pair[0]), (px, pz), RING624, boss_t, "Inner ring boss")
            p.disc("XZ", mm(y_pair[0]) + boss_t, (px, pz), mm(PIN_COVER_D), cap_t, "Cap")
            p.hole("XZ", mm(y_pair[0]), (px, pz), CRANK_PIN_ROD_D + ROD_PRESS_FIT, 2.2, "4 mm pin socket", "positive")
            oy = mm(y_pair[1])
        p.raw("solid.chamfer", edges=[[px, oy, pz + mm(PIN_COVER_D) / 2]], distance=0.5, name="Rim bevel")
        if k == 0:
            p.write((px + 3.0, oy, pz), "brass, outer face down (boss & socket up); press/CA onto 4 mm crank pin")
        else:
            p.write(None, copy_of="pin_cover")


def spacers():
    # 8 shaft spacers (15): 7.0 mm OD (RING685 -> touches ONLY 685ZZ inner ring) x 1/16 in thick, 5.15 mm bore
    c = (0.0, float(Z_CRANK))
    shaft_hole = float(SHAFT_ROD_D) + 0.15
    y_pairs = [Y_SPACER1, Y_SPACER2, mirror_y(Y_SPACER1), mirror_y(Y_SPACER2)]
    spots = [(yp, c) for yp in y_pairs] + [(yp, A) for yp in y_pairs]
    for k, (yp, ctr) in enumerate(spots):
        name = "spacer_shaft" if k == 0 else "spacer_shaft_%d" % (k + 1)
        title = "Spacer, 5 mm shaft" if k == 0 else "Spacer, 5 mm shaft %d" % (k + 1)
        p = Part(name, title, "brass")
        p.disc("XZ", mm(yp[0]), (mm(ctr[0]), mm(ctr[1])), RING685, mm(SPACER_T),
               "Spacer", hole=shaft_hole)
        if k == 0:
            p.write((mm(ctr[0]) + 3.0, mm(yp[0]), mm(ctr[1])), "brass (solid), flat on face; no supports")
        else:
            p.write(None, copy_of="spacer_shaft")

    # 4 pin spacers (16): 6.2 mm OD (RING624 -> touches ONLY 624ZZ inner ring) x 1/16 in thick, 4.15 mm bore
    pin_hole = float(CRANK_PIN_ROD_D) + 0.15
    pin_spots = [
        (S0["pins"]["shaft1"], Y_PIN_SPACER),
        (S0["pins"]["shaft2"], mirror_y(Y_PIN_SPACER)),
        (S0["pins"]["axle1"], Y_PIN_SPACER),
        (S0["pins"]["axle2"], mirror_y(Y_PIN_SPACER)),
    ]
    for k, (pin, yp) in enumerate(pin_spots):
        name = "spacer_pin" if k == 0 else "spacer_pin_%d" % (k + 1)
        title = "Spacer, 4 mm pin" if k == 0 else "Spacer, 4 mm pin %d" % (k + 1)
        p = Part(name, title, "brass")
        p.disc("XZ", mm(yp[0]), (mm(pin[0]), mm(pin[1])), RING624, mm(SPACER_T),
               "Spacer", hole=pin_hole)
        if k == 0:
            p.write((mm(pin[0]) + 2.6, mm(yp[0]), mm(pin[1])), "brass (solid), flat on face; no supports")
        else:
            p.write(None, copy_of="spacer_pin")


def build():
    piston()
    axle()
    cranks()
    pin_covers()
    spacers()
