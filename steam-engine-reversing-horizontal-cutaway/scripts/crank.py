"""Turning push and pull into spin: crosshead, connecting rod, crank web, return crank, and the flywheel
with its shaft, its weights, the belt groove and a pulley for the other end of the belt."""
import gov_kin
from layout import *  # noqa: F401,F403

XHEAD = (14.0, 8.0)         # crosshead length toward the cylinder and toward the crank, from the wrist pin
FLY_Y = (14.0, 29.5)        # front of the sleeve's lip, back of the rim and hub
FLY_R = 50.0                # 100 mm across: its lower part turns in a slot through the base
SPOKES = param("spokes", 6, "number of spokes", unit="")
SPOKE_T = param("spoke_t", 4.0, "thickness of the spokes, measured from the back of the wheel")
HUB_D = param("hub_d", 16.0, "diameter of the hub")
SHAFT_KEY = 5.6             # across the two flats on the end of the shaft
GROOVE = (2.2, 0.2)         # belt groove, a 90 degree V: depth, and half the flat left at its bottom
BELT = 2.0                  # the thickest round belt that rides level with the rim
MOTOR_SHAFT = param("motor_shaft_d", 2.0, "shaft of the motor or dynamo the belt drives")
TYRE_GAP = 0.15             # radial clearance under the sleeve; ribs take it up
LIP = 0.8                   # the sleeve's lip, across the front of the weights: four layers
MARK_W, MARK_H = 1.6, 0.6    # the strobe mark on a spoke's front: four lines wide, three layers high
Y_RIM = FLY_Y[0] + LIP      # front face of the wheel's rim, behind the lip
POCKET = (WEIGHT_W + 0.2, WEIGHT_L + 0.2)   # a weight's pocket: round the rim, and across it (a nut's: across flats)
# The strip lies in a channel open at the front, so the wheel prints on its back without supports; its
# floor has a flat for each segment, a little longer than the strip's pitch so that a long strip still
# closes into a ring, and a wall behind it carries the ribs the sleeve presses over.
CHANNEL = WEIGHT_L + 0.26   # across the rim
Y_CHANNEL = (Y_RIM, Y_RIM + CHANNEL)
POCKET_Y = 0.5 * (Y_CHANNEL[0] + Y_CHANNEL[1])   # middle of the weights across the rim
if WEIGHT_KIND == "strip":
    FACET = STRIP_PITCH + 0.05
    assert FLY_Y[1] - Y_CHANNEL[1] >= 1.0, "the wall behind the strip is too thin: the wheel needs widening"
WEIGHT_CLEAR = 0.3          # from the corners of the weights to the sleeve's bore
TYRE_T = 4.1                # the sleeve: over the strip's corners, and thick enough for the belt groove
LIP_R = 39.9                # inside radius of the sleeve's lip; one sleeve fits both the strip and the nuts
WHEEL_AXIS = {"origin": [0.0, 0.0, ZA], "dir": [0.0, 1.0, 0.0]}
PULLEY_R = 5.0              # driven pulley, outside radius


def crosshead():
    w = wrist()
    p = Part("crosshead", "Crosshead", "black")
    a, b, g, f = 5.2, 2.7, GUIDE - 0.15, 9.2
    prof = [(-a, -f), (-b, -f), (-b, -g), (b, -g), (b, -f), (a, -f), (a, f), (b, f), (b, g), (-b, g), (-b, f), (-a, f)]
    p.prism("YZ", w - XHEAD[0], geo.rounded([(y, ZA + z) for y, z in prof], 0.0), XHEAD[0] + XHEAD[1], "Slipper")
    p.hole("XZ", -a, (w, ZA), EYE, None, "Wrist pin bore")
    p.hole("YZ", w - XHEAD[0], (0.0, ZA), PRESS, XHEAD[0] - 4.0, "Piston rod socket")
    p.write((w + XHEAD[1], 4.0, ZA), "on its crank-end face, rod socket upright")


def conrod():
    w, c = (wrist(), 0.0), POSE["crank"]
    p = Part("conrod", "Connecting rod", "red")
    y0, y1 = Y_CON
    p.prism("XZ", y0, geo.dogbone(ax(w), 5.0, ax(c), 5.75, 5.0, 7.0, 6.0), LINK_T, "Rod")
    p.hole("XZ", y0, ax(c), 6.3, None, "Big end")
    p.disc("XZ", y1, ax(w), 8.0, -5.4 - y1, "Wrist shoulder")
    p.disc("XZ", -5.4, ax(w), PIN, 10.8, "Wrist pin")
    # The screw passes freely down the middle of the pin and cuts its thread in the rod's eye behind it, so
    # that screwing it in twists the eye and not the slender pin (a printed pin broke off that way), and the
    # steel screw then stiffens the pin from inside. Its tip stops 0.9 short of the rod's front (the hole 0.4).
    p.hole("XZ", 5.4, ax(w), CLR, 10.8, "Wrist pin core", "negative")
    p.hole("XZ", -5.4, ax(w), TAP, -5.4 - y0 - 0.4, "Wrist pin screw", "negative")
    fastener("conrod", "wrist pin", "M3 x 16", front(w, 5.4), (0, 1, 0))
    p.write((0.5 * (w[0] + c[0]), y0, ZA + 0.5 * c[1]), "flat, wrist pin upright")


def web():
    c = POSE["crank"]
    p = Part("crank_web", "Crank web", "steel")
    y0, y1 = Y_WEB
    p.prism("XZ", y0, geo.tapered(ax((0, 0)), 8.0, ax(c), 5.0), WEB_T, "Web")
    p.cut("XZ", y1, geo.double_d(ax((0, 0)), SHAFT / 2 + 0.08, SHAFT_KEY + 0.15, crank_ang()), 2.6,
          "Shaft socket", "negative")
    p.disc("XZ", y0, ax(c), 6.0, y0 - Y_L3[0], "Crank pin", "negative")
    p.flats(Y_L3[1], ax(c), 3.0, 4.6, crank_ang(), Y_L3[1] - Y_L3[0], "Return crank key")
    p.hole("XZ", Y_L3[0], ax(c), TAP, 9.0, "Crank pin screw")
    p.raw("solid.hole", position=[0.0, y0, ZA], diameter=CLR, type="countersink", cs_diameter=6.6,
          cs_angle=90, depth=2.2, name="Shaft screw")
    fastener("crank_web", "return crank on crank pin", "M3 x 8", front(c, Y_L3[0]), (0, -1, 0))
    fastener("crank_web", "web on shaft", "M3 x 10 countersunk", (0.0, y0, ZA), (0, -1, 0), kind="flush")
    p.write((0.5 * c[0], y1, ZA + 0.5 * c[1]), "flat, crank pin upright")


def return_crank():
    c, e = POSE["crank"], POSE["ecc"]
    p = Part("return_crank", "Return crank", "steel")
    y0, y1 = Y_L3
    p.prism("XZ", y0, geo.dogbone(ax(c), 5.0, ax(e), 4.6, 6.0, 5.0, 3.0), LINK_T, "Arm")
    p.cut("XZ", y0, geo.double_d(ax(c), 3.08, 4.75, crank_ang()), None, "Key hole")
    p.disc("XZ", y0, ax(e), 8.0, y0 - Y_L5[1], "Standoff", "negative")
    p.disc("XZ", Y_L5[1], ax(e), PIN, 3.2, "Eccentric pin", "negative")
    p.hole("XZ", Y_L5[1] - 3.2, ax(e), TAP, 9.0, "Pin screw")
    fastener("return_crank", "eccentric rod on return crank", "M3 x 8", front(e, Y_L5[1] - 3.2), (0, -1, 0))
    p.write((0.5 * (c[0] + e[0]), y1, ZA + 0.5 * (c[1] + e[1])), "flat, pin upright")


def fly_radii():
    """Sleeve bore, rim surface under it, floor under the weights (for a strip, the distance from the axis
    to the middle of each flat) and the rim's inside radius."""
    r_s = FLY_R - TYRE_T
    if WEIGHT_KIND == "strip":
        floor = FACET / 2.0 / math.tan(math.pi / float(WEIGHTS))
        corner = math.hypot(floor + WEIGHT_T, WEIGHT_W / 2.0)
        assert corner + WEIGHT_CLEAR <= r_s + 0.05, "the strip stands too tall for the sleeve"
    else:
        # a nut's pocket has two flats level, so its corners point round the rim
        half = POCKET[0] / math.sqrt(3.0)
        floor = math.floor((math.sqrt(r_s * r_s - half * half) - 0.15 - WEIGHT_T) * 10.0) / 10.0
    # the lip must bear on the rim's front face, and in front of a strip it must cover the segments
    top = floor - 0.5 if WEIGHT_KIND == "strip" else r_s - 1.0
    assert floor - 1.6 + 0.5 <= LIP_R <= top, "the sleeve's lip no longer meets the rim's front"
    return r_s, r_s - TYRE_GAP, floor, floor - 1.6


def groove(r, y):
    """The belt groove as profile points (radius, y), entered from the low-y side at radius r."""
    d, f = GROOVE
    return [(r, y - d - f), (r - d, y - f), (r - d, y + f), (r, y + d + f)]


def belt_pitch(r):
    """Radius of the centre line of a BELT mm round belt lying in the groove of a wheel of radius r."""
    apex = r - GROOVE[0] - GROOVE[1]           # where the two walls would meet
    return apex + BELT / 2 * math.sqrt(2.0)


def pocket(cy, cz, size=POCKET):
    """A weight's outline in (y, z). A strip weight: its width across the rim along y, its length round
    the rim along z. A nut: a hexagon with two flats square to y, which lie level when the wheel prints
    on its back. Either way the pocket's roof is a bridge."""
    if WEIGHT_KIND == "nuts":
        a, s = size[1] / 2.0, size[1] / math.sqrt(3.0)
        return geo.rounded([(cy - a, cz - s / 2), (cy - a, cz + s / 2), (cy, cz + s), (cy + a, cz + s / 2),
                            (cy + a, cz - s / 2), (cy, cz - s)], 0.0)
    return geo.rect((cy - size[1] / 2, cz - size[0] / 2), (cy + size[1] / 2, cz + size[0] / 2), 0.0)


def radial_bar(c, ang, r0, r1, half):
    """Small rectangle lying along a radius at ang degrees, from r0 to r1, 2 * half wide."""
    u, t = geo.polar((0.0, 0.0), 1.0, ang), geo.polar((0.0, 0.0), 1.0, ang + 90.0)
    return geo.rounded([(c[0] + u[0] * r + t[0] * w, c[1] + u[1] * r + t[1] * w)
                        for r, w in ((r0, -half), (r1, -half), (r1, half), (r0, half))], 0.0)


def bearing_grip(p, offset, c, d, axis, direction="positive", sfx=""):
    """Three ribs round the shaft that the 687's inner ring presses over: a disc d across (a parameter,
    so the design follows it), with the three wide gaps between the ribs cut away. The gaps reach 0.05
    into the shaft so that no skin of the disc is left over it."""
    n = "Bearing grip" + sfx
    length = BRG_FRONT[2] + 0.4
    p.disc("XZ", offset, c, d, length, n, direction)
    half = math.degrees(math.asin(GRIP_RIB_W / 2 / (float(SHAFT_GRIP) / 2)))
    gap = geo.arc_band(c, SHAFT / 2 - 0.05, float(SHAFT_GRIP) / 2 + 1.0, 90.0 + half, 210.0 - half, False)
    p.cut("XZ", offset, gap, length, "Grip gap" + sfx, direction)
    p.pattern("Grip gap" + sfx, 3, axis, "Grip gaps" + sfx)


def flywheel():
    """Wheel, hub and shaft in one print; steel weights round the rim, a whole strip in a channel or nuts
    in pockets; a sleeve over them, with a lip across their front."""
    strip = WEIGHT_KIND == "strip"
    p = Part("flywheel", "Flywheel", "red")
    y0, y1 = FLY_Y
    c = (0.0, ZA)
    r_s, r_c, floor, ri = fly_radii()
    rim = [(ri, Y_RIM + 0.8), (ri + 0.8, Y_RIM), (r_c - 0.6, Y_RIM), (r_c, Y_RIM + 0.6), (r_c, y1),
           (ri + 0.8, y1), (ri, y1 - 0.8)]
    p.revolve("XY", ZA, geo.rounded(rim, 0.0), WHEEL_AXIS, "Rim")
    p.disc("XZ", y1, c, HUB_D, y1 - 12.5, "Hub", "negative")
    # one spoke, repeated round the shaft: change the parameter `spokes` and the wheel follows
    first = 180.0 / float(WEIGHTS)      # the spokes and the sleeve ribs fall between the weights
    p.prism("XZ", y1, geo.tapered(geo.polar(c, 5.0, first), 2.9, geo.polar(c, ri + 1.2, first), 2.0), SPOKE_T,
            "Spoke", "negative")
    p.pattern("Spoke", SPOKES, WHEEL_AXIS, "Spokes")
    # a raised line along the front of one spoke, seen through the wheel, for timing it with a strobe;
    # paint its top white
    p.prism("XZ", y1 - SPOKE_T, radial_bar(c, first, HUB_D / 2 + 0.5, ri, MARK_W / 2), MARK_H, "Strobe mark",
            "negative")
    # ribs that the sleeve presses over: on the wall behind the strip, or between the nuts' pockets
    rib_len = y1 - Y_CHANNEL[1] if strip else y1 - Y_RIM - 2.5
    p.prism("XZ", y1, radial_bar(c, first, r_c - 0.5, r_s + 0.1, 0.4), rib_len, "Sleeve rib", "negative")
    p.pattern("Sleeve rib", WEIGHTS, WHEEL_AXIS, "Sleeve ribs")
    # crankshaft: a shoulder for the bearing's inner ring, three ribs that grip it, flats for the crank web
    seat = PED_Y[0][1] + 0.2
    p.disc("XZ", 12.5, c, BRG_FRONT[0] + 1.8, 12.5 - seat, "Bearing shoulder", "negative")
    p.disc("XZ", 12.5, c, SHAFT, 12.5 - Y_WEB[1] + 2.4, "Shaft", "negative")
    bearing_grip(p, seat, c, SHAFT_GRIP, WHEEL_AXIS, "negative")
    p.flats(Y_WEB[1], c, SHAFT / 2, SHAFT_KEY, crank_ang(), 2.4, "Web key")
    p.hole("XZ", Y_WEB[1] - 2.4, c, TAP, 11.0, "Web screw")
    # back of the hub: a socket for the steel tail pin, and a groove so that only the pad round the pin
    # touches the rear bearing (its inner ring)
    p.hole("XZ", y1, c, PRESS, y1 - TAIL_PIN[0], "Tail pin socket", "negative")
    p.cut("XZ", y1, [geo.circle_segs(c, BRG_REAR[1] / 2 + 0.7), geo.circle_segs(c, BRG_REAR[0] / 2 + 1.1)], 0.6,
          "Hub groove", "negative")
    if strip:
        # One flat of the channel's floor: a cut from outside toward the axis, open through the front and
        # wide enough that its neighbours meet it at the corners; repeated, they leave a polygon.
        out = r_c + 1.0
        p.cut("YZ", out, geo.rect((y0 - 1.0, ZA - 12.0), (Y_CHANNEL[1], ZA + 12.0), 0.0), out - floor,
              "Strip flat", "negative")
        p.pattern("Strip flat", WEIGHTS, WHEEL_AXIS, "Strip channel")
        p.write((ri + 2.0, y1, ZA), "on its back, shaft upright; no supports")
    else:
        # nut pockets: one cut from outside toward the axis, repeated round the rim
        p.cut("YZ", r_c + 1.0, pocket(POCKET_Y, ZA), r_c + 1.0 - floor, "Weight pocket", "negative")
        p.pattern("Weight pocket", WEIGHTS, WHEEL_AXIS, "Weight pockets")
        p.write((ri + 2.0, y1, ZA), "on its back, shaft upright; PETG supports in the pockets")

    # The sleeve (the tyre) slides on from the front until its lip meets the rim; the lip covers the
    # weights' front. The tyre is also the power take-off: a V groove takes a round belt or a rubber band,
    # in the plane of the governor's pulley. The belt lies level with the rim, so it clears the base as
    # the wheel does.
    t = Part("flywheel_tyre", "Flywheel tyre", "red")
    r_lip = LIP_R
    ring = [(r_lip, y0), (FLY_R - 1.2, y0), (FLY_R, y0 + 1.2)] + groove(FLY_R, gov_kin.Y_BELT) + \
           [(FLY_R, y1 - 0.8), (FLY_R - 0.8, y1), (r_s + 0.5, y1), (r_s, y1 - 0.5), (r_s, Y_RIM),
            (r_lip + 0.4, Y_RIM), (r_lip, Y_RIM - 0.4)]
    t.revolve("XY", ZA, geo.rounded(ring, 0.0), WHEEL_AXIS, "Tyre with belt groove")
    t.write((0.5 * (r_lip + FLY_R - 1.2), y0, ZA), "lip down")   # the lip on the bed: nothing overhangs

    # The other end of the belt: a small pulley with the same groove, pressed on the driven shaft.
    m = Part("pto_pulley", "Belt pulley for a motor shaft", "brass")
    r, w = PULLEY_R, GROOVE[0] + GROOVE[1] + 0.8
    prof = [(0.5, 0.0), (r - 0.4, 0.0), (r, 0.4)] + groove(r, w) + [(r, 2 * w - 0.4), (r - 0.4, 2 * w), (0.5, 2 * w)]
    m.revolve("XY", 0.0, geo.rounded(prof, 0.0), {"origin": [0.0, 0.0, 0.0], "dir": [0.0, 1.0, 0.0]}, "Pulley")
    m.hole("XZ", 0.0, (0.0, 0.0), MOTOR_SHAFT - 0.1, None, "Shaft bore")
    m.write((r - 1.5, 0.0, 0.0), "flat")

    pin = Part("tail_pin", "Tail pin", "steel", hardware=True)
    pin.disc("XZ", TAIL_PIN[0], c, BRG_REAR[0], TAIL_PIN[1] - TAIL_PIN[0], "Pin 4 mm rod")
    pin.write(None, "4 mm steel or brass rod, %.0f mm long" % (TAIL_PIN[1] - TAIL_PIN[0]))

    nuts = not strip
    what = "M6 nut" if nuts else "Wheel weight"
    n = Part("flywheel_weights", what, "steel", hardware=True)
    n.prism("YZ", floor, pocket(POCKET_Y, ZA, (WEIGHT_W, WEIGHT_L)), WEIGHT_T, "Weight",
            holes=[((POCKET_Y, ZA), 5.0)] if nuts else ())
    n.raw("solid.pattern.circular", bodies=[what], axis=WHEEL_AXIS, count=WEIGHTS,
          body_name_template=what + " {i}", name="Weights")
    names = [what] + ["%s %d" % (what, i) for i in range(1, int(WEIGHTS))]
    n.raw("appearance.assign", bodies=names, color=COLOURS["steel"], name="steel")
    n.save()
    PARTS.append((n.name, "Flywheel weights", "%d M6 nuts" % int(WEIGHTS) if nuts else
                  "a strip of %d stick-on steel wheel weights (1/8 oz), %g x %g mm, %g thick on the tape"
                  % (int(WEIGHTS), WEIGHT_L, WEIGHT_W, WEIGHT_T),
                  True))
    OWNER.update({nm: n.name for nm in names})


def build():
    crosshead()
    conrod()
    web()
    return_crank()
    flywheel()
