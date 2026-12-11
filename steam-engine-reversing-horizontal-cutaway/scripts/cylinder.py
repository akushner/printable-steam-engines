"""The cylinder block, cut open 3 mm in front of its axis, the window over the cut, and its two leg frames."""
from layout import *  # noqa: F401,F403

GLASS_SCREWS = [(-209.5, 113.5), (-174.5, 113.5), (-209.0, 53.5), (-175.0, 53.5)]
# the window's outline on the cut face (x, z), and the radius of each corner
GLASS_OUTLINE = [(-224, 45.5), (-159, 45.5), (-159, 113.5), (-167, 121.5), (-216, 121.5), (-224, 113.5)]
GLASS_CORNERS = [2, 2, 1, 1, 1, 1]
LEG_TOP_X = (-204.0, -180.0)    # where the legs meet the top bar
LEG_X = (-196.0, -188.0)        # trestle-to-cylinder screws
FOOT_H = 5.0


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


def trestle(name, title, y_bed, y_far):
    """Leg frame: thin splayed legs with a thick top bar and thick feet."""
    p = Part(name, title, "iron")
    sgn = 1.0 if y_far > y_bed else -1.0
    direction = "positive" if sgn > 0 else "negative"
    thin, thick = 3.0, abs(y_far - y_bed)
    top = geo.rect((-207.5, 45.0), (-176.5, 49.0), 0.0)
    feet = [geo.rect((fx - 4.5, ZB), (fx + 4.5, ZB + FOOT_H), 0.0) for fx in FOOT_X]
    legs = [geo.bar([(LEG_TOP_X[i], 47.0), (FOOT_X[i], ZB + 0.5 * FOOT_H)], 4.6, caps=("flat", "flat"))
            for i in (0, 1)]
    ends = ("Head-end", "Crank-end")
    p.prism("XZ", y_bed, top, thick, "Top bar", direction)
    p.prism("XZ", y_bed, {"%s foot" % e: f for e, f in zip(ends, feet)}, thick, "Feet", direction)
    p.prism("XZ", y_bed, {"%s leg" % e: g for e, g in zip(ends, legs)}, thin, "Legs", direction)
    ymid = y_bed + sgn * 6.0          # screw line, clear of the thin legs
    p.hole("XY", 49.0, [(x, ymid) for x in LEG_X], CLR, 4.0, "Cylinder screws", "negative")
    p.hole("XY", ZB, [(x, ymid) for x in FOOT_X], TAP, FOOT_H, "Foot screws")
    for x in LEG_X:
        fastener(name, "%s to cylinder" % title.lower(), "M3 x 10", (x, ymid, 45.0), (0, 0, -1), washer=False)
    for x in FOOT_X:
        fastener(name, "%s to base" % title.lower(), "M3 x 8", (x, ymid, ZB - BASE_SKIN), (0, 0, -1))
    p.write((XV0, y_bed, 47.0), "flat on its face")


def build():
    cylinder()
    glass()
    trestle("legs_front", "Front legs", Y_FACE, Y_FACE + 9.0)
    trestle("legs_rear", "Rear legs", Y_BACK, Y_BACK - 9.0)
