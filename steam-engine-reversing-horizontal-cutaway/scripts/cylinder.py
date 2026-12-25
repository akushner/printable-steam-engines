"""The cylinder block, cut open 3 mm in front of its axis, the window over the cut, and the stand it sits on."""
from layout import *  # noqa: F401,F403

GLASS_SCREWS = [(-209.5, 113.5), (-174.5, 113.5), (-209.0, 53.5), (-175.0, 53.5)]
# the window's outline on the cut face (x, z), and the radius of each corner
GLASS_OUTLINE = [(-224, 45.5), (-159, 45.5), (-159, 113.5), (-167, 121.5), (-216, 121.5), (-224, 113.5)]
GLASS_CORNERS = [2, 2, 1, 1, 1, 1]
# The lintel over each port's mouth: its depth from the cut face (1/16 in), and its height under the port face
LINTEL = (1.6, 1.2)
LEG_X = (-196.0, -188.0)        # stand-to-cylinder screws
FOOT_H = 5.0
# The stand: its top under the cylinder, the crown of its arch, how far the legs lean out (mm of x per mm
# of height, as the old legs did), the feet's inside and outside edges from the middle, the depth of the
# front and rear legs either side of the windows, the windows' bottom and top, and the rounds that make
# the outline sweep (r: the inside corners where a leg meets the top bar and its foot carry the load).
STAND_TOP, STAND_CROWN = 49.0, 4.0
STAND_SPLAY = 10.0 / 14.5
STAND_FOOT = (17.5, 26.2)
STAND_LEG_W = 6.2               # a leg's width across the engine, measured level (5.1 mm square to the leg)
STAND_LEG_T = 4.5
STAND_WINDOW = (37.0, 43.5)
STAND_ROUNDS = {"heel": 4.0, "shoulder": 8.0, "ankle": 6.0, "top": 2.0}


def piston_entry():
    """Half width, depth and length of the relief the piston is put in through.

    The section plane leaves the bore a mouth 23.2 mm wide, narrower than the piston. Easing the two
    lips lets the piston drop straight in, but the slivers that opens are a way past it, so they are
    cut only at the head end, where the piston stands at dead centre. Along the rest of the stroke
    the bore wraps the piston completely.
    """
    lip = BORE / 2 - float(PISTON_GAP) + 0.05
    deep = abs(Y_FACE) - math.sqrt((BORE / 2) ** 2 - lip ** 2) + 0.3
    return lip, deep, PISTON_END + PISTON_LEN + 0.3


ENTRY = piston_entry()


def passage(side):
    """Centre line of a steam passage, port face to the end of the bore."""
    xp = XV0 + side * PORT_C
    xe = (BORE_X1 - PORT_W / 2) if side > 0 else (BORE_X0 + PORT_W / 2)
    return [(xp, Z_PORT + 1.0), (xp, 93.0), (xe, 86.5), (xe, 79.0)]


def cylinder():
    p = Part("cylinder", "Cylinder", "cylinder")
    body = [(-221, 47.5), (-217, 47.5), (-217, 49), (-167, 49), (-167, 47.5), (-162, 47.5),
            (-162, 93.5), (-167, 93.5), (-167, 92), (-170, 92), (-170, 114), (-174, 118),
            (-210, 118), (-214, 114), (-214, 92), (-217, 92), (-217, 93.5), (-221, 93.5)]
    p.prism("XZ", Y_FACE, geo.rounded(body, 0.0), Y_BACK - Y_FACE, "Section casting")
    p.hole("YZ", BORE_X0, (0, ZA), BORE, BORE_X1 - BORE_X0, "Bore")
    p.cut("XZ", Y_FACE, geo.rect((BORE_X0, ZA - ENTRY[0]), (BORE_X0 + ENTRY[2], ZA + ENTRY[0])), ENTRY[1],
          "Piston entry")
    # steam chest, with a boss left in each top corner for the glass screws
    bx = 5.0
    dz = math.sqrt(bx * bx - 0.5 * 0.5)
    chest = [
        ("L", (-210, Z_PORT), (-174, Z_PORT)),
        ("L", (-174, Z_PORT), (-174, 113.5 - dz)),
        ("A", (-174, 113.5 - dz), geo.polar((-174.5, 113.5), bx, 225), (-174.5 - dz, 113)),
        ("L", (-174.5 - dz, 113), (-209.5 + dz, 113)),
        ("A", (-209.5 + dz, 113), geo.polar((-209.5, 113.5), bx, 315), (-210, 113.5 - dz)),
        ("L", (-210, 113.5 - dz), (-210, Z_PORT)),
    ]
    p.cut("XZ", Y_FACE, chest, 12.0, "Steam chest")
    for side, nm in ((-1, "Head-end passage"), (1, "Crank-end passage")):
        p.cut("XZ", Y_FACE, geo.bar(passage(side), PORT_W, 5.0, ("flat", "flat")), 10.0, nm)
    p.cut("XZ", Y_FACE, geo.rect((XV0 - EXH_HALF, 92.0), (XV0 + EXH_HALF, Z_PORT + 1.0)), 10.0, "Exhaust port")
    p.hole("XZ", Y_FACE, (XV0, 91.0), 8.0, 10.0, "Exhaust pocket")
    p.hole("XZ", Y_FACE, (XV0, 91.0), 5.0, None, "Exhaust outlet")
    # A lintel across the mouth of each port, against the window. A valve leg is as wide as a steam port,
    # and at the end of its travel it lies wholly over the exhaust: without these the front of a leg had
    # nothing under it and dropped into the port as it crossed. Behind a lintel the port stays open for
    # the air; below it the passage still shows through the window. Each runs into the solid either side.
    lintels = {"%s lintel" % nm: geo.rect((xc - hw - 0.6, Z_PORT - LINTEL[1]), (xc + hw + 0.6, Z_PORT), 0.0)
               for nm, xc, hw in (("Head-end port", XV0 - PORT_C, PORT_W / 2), ("Exhaust port", XV0, EXH_HALF),
                                  ("Crank-end port", XV0 + PORT_C, PORT_W / 2))}
    p.prism("XZ", Y_FACE, lintels, LINTEL[0], "Port lintels")
    # glands and the air inlet
    p.hole("YZ", BORE_X1, (0, ZA), 5.0, 5.0, "Piston rod passage")
    p.hole("YZ", BORE_X1 + 1.5, (0, ZA), 8.0, 3.5, "Piston rod gland seat")
    p.hole("YZ", -174.0, (0, Z_VALVE), 4.0, 4.0, "Valve rod passage")
    p.hole("YZ", -172.5, (0, Z_VALVE), 7.0, 2.5, "Valve rod gland seat")
    # the inlet: a round boss on the head end, just wider than the barb's hexagon across its corners and
    # touching the cut face, with a threaded socket for the barb and a bore on into the steam chest. The
    # cylinder prints on its back, so the boss overhangs the bed and the slicer supports it from there.
    p.disc("YZ", INLET_FACE, (3.0, Z_VALVE), 2 * (3.0 - Y_FACE), -214.0 - INLET_FACE, "Inlet boss")
    p.hole("YZ", INLET_FACE, (3.0, Z_VALVE), 6.8, THREAD_LEN + 0.5, "Inlet socket")
    p.thread((INLET_FACE + THREAD_LEN / 2, 3.0, Z_VALVE + 3.4), THREAD_IN, "Inlet thread")
    p.hole("YZ", INLET_FACE + THREAD_LEN + 0.5, (3.0, Z_VALVE), 4.0, -210.0 - (INLET_FACE + THREAD_LEN + 0.5), "Inlet")
    # screws
    p.hole("XZ", Y_FACE, GLASS_SCREWS, TAP, 9.0, "Glass screws")
    p.hole("YZ", X_CRANK, FLANGE_SCREWS, TAP, 9.0, "Frame screws", "negative")
    p.hole("XY", 49.0, [(x, y) for x in LEG_X for y in LEG_Y], TAP, 6.0, "Leg screws")
    for c in GLASS_SCREWS:
        fastener("cylinder", "glass", "M3 x 10", (c[0], Y_FACE - 3.0, c[1]), (0, -1, 0), washer=False)
    p.write((XV0, Y_BACK, 60.0), "section face up; support from the bed under the inlet boss only")


def glass():
    p = Part("glass", "Glass", "glass", opacity=0.3)
    p.prism("XZ", Y_FACE - 2.0, geo.rounded(GLASS_OUTLINE, GLASS_CORNERS), 2.0, "Plate",
            holes=[(c, CLR) for c in GLASS_SCREWS])
    p.write((XV0, Y_FACE, 60.0), "cut from 2 mm acrylic, or print in clear PETG")


def stand():
    """The cylinder's stand: one arched casting, the cylinder's full depth, standing on two feet.

    It used to be two leg frames, each with thin legs (3 x 4.6 mm) meeting a thick top bar at sharp
    corners, copied from metal practice; printed, one cracked at the top of a leg. This is one piece that
    prints on its front face, so every layer runs along the legs. The legs splay as before but sweep into
    the top bar and the feet on curves, and a window through each end, pointed front and back so that it
    prints without a bridge, leaves a front and a rear leg there, as on the demonstration engines."""
    p = Part("legs", "Legs", "iron")
    xc = 0.5 * (FOOT_X[0] + FOOT_X[1])
    s = STAND_SPLAY
    fi, fo = STAND_FOOT                       # the feet, inside and outside, from the middle
    zf, zc, zt = ZB + FOOT_H, STAND_TOP - STAND_CROWN, STAND_TOP
    # a leg's inside edge comes down at the splay and turns into the foot's upright inside face; its
    # outside edge, a leg's width further out, does the same into the foot's outside face
    xo = fo - STAND_LEG_W                     # the outside edge's lowest point, carried in to the inside edge
    lean = lambda x0, z0, z: x0 - (z - z0) * s       # noqa: E731
    z_in = zf + (xo - fi) / s                 # where the inside edge meets the foot's inside face
    half = [(-fo, ZB), (-fi, ZB), (-fi, z_in), (-lean(xo, zf, zc), zc)]
    top = lean(fo, zf, zt)                    # the outside edge, carried up to the top
    pts = half + [(-x, z) for x, z in reversed(half)] + [(fo, zf), (top, zt), (-top, zt), (-fo, zf)]
    r = STAND_ROUNDS
    radii = [0.0, 0.0, r["heel"], r["shoulder"]]
    radii = radii + list(reversed(radii)) + [r["ankle"], r["top"], r["top"], r["ankle"]]
    p.prism("XZ", Y_FACE, geo.rounded([(xc + x, z) for x, z in pts], radii), Y_BACK - Y_FACE, "Stand")
    # the windows, through both ends at once, along the engine
    y0, y1 = Y_FACE + STAND_LEG_T, Y_BACK - STAND_LEG_T
    w0, w1 = STAND_WINDOW
    h = 0.5 * (w1 - w0)
    win = [(y0, w0 + h), (y0 + h, w0), (y1 - h, w0), (y1, w0 + h), (y1 - h, w1), (y0 + h, w1)]
    p.cut("YZ", xc - fo - 1.0, geo.rounded(win, 0.8), None, "Leg windows")
    p.hole("XY", zc, [(x, y) for x in LEG_X for y in LEG_Y], CLR, STAND_CROWN, "Cylinder screws")
    p.hole("XY", ZB, [(x, y) for x in FOOT_X for y in LEG_Y], TAP, FOOT_H, "Foot screws")
    for x in LEG_X:
        for y in LEG_Y:
            fastener("legs", "legs to cylinder", "M3 x 10", (x, y, zc), (0, 0, -1), washer=False)
    for x in FOOT_X:
        for y in LEG_Y:
            fastener("legs", "legs to base", "M3 x 8", (x, y, ZB - BASE_SKIN), (0, 0, -1))
    p.write((xc, Y_FACE, zt - 1.0), "on its front face; no supports")


def build():
    cylinder()
    glass()
    stand()
