"""Four small coupons that carry every fit in the engine. Print them first, and change the fits if they
come out tight or loose, before printing the rest."""
from layout import *  # noqa: F401,F403
from cylinder import ENTRY
from crank import bearing_grip, pocket
from governor import RUN

COUPONS = ("fit_test_pins", "fit_test_link", "fit_test_bore", "fit_test_bearings")
# A fit that differs from printer to printer is tried at several sizes, each marked with dots: two dots is
# always the size the parts are drawn with, one dot is a step smaller, three and four are steps larger.
STEP = 0.1


def sizes(base, n):
    """n sizes a step apart, the second one base; and the dots that mark them: 1, 2, ..."""
    return [base + STEP * (k - 1) for k in range(n)]


def dots(part, plane, face, centre, along, n, name, direction="negative"):
    """n little dimples in a row, centred on `centre`, the row running along axis 0 or 1 of the plane."""
    pts = []
    for i in range(n):
        d = 1.4 * (i - 0.5 * (n - 1))
        pts.append((centre[0] + d, centre[1]) if along == 0 else (centre[0], centre[1] + d))
    part.hole(plane, face, pts, 0.8, 0.6, name, direction)


def pins():
    """The printed pivot boss with its screw, a keyed pin, and sockets for the two steel rods."""
    p = Part(COUPONS[0], "Fit test, pins", "steel")
    p.prism("XZ", 0.0, geo.rect((0.0, 0.0), (77.0, 12.0), 2.0), 3.0, "Plate")
    p.disc("XZ", 3.0, (7.0, 6.0), PIN, 3.2, "Pivot boss")
    p.hole("XZ", 6.2, (7.0, 6.0), TAP, 6.0, "Screw pilot", "negative")
    p.disc("XZ", 3.0, (19.0, 6.0), 6.0, 6.0, "Keyed pin")
    p.flats(9.0, (19.0, 6.0), 3.0, 4.6, 0.0, 3.0, "Key flats")
    p.disc("XZ", 3.0, (31.0, 6.0), 8.5, 9.0, "Socket for the 4 mm rod")
    p.hole("XZ", 12.0, (31.0, 6.0), PRESS, 10.0, "4 mm rod socket", "negative")
    p.disc("XZ", 3.0, (42.0, 6.0), 7.0, 6.0, "Socket for the 3 mm rod")
    p.hole("XZ", 9.0, (42.0, 6.0), PRESS3, 7.0, "3 mm rod socket", "negative")
    # the governor's holes that a 4 mm rod turns in (gov_run_d), at three sizes, marked one to three dots
    for k, d in enumerate(sizes(RUN, 3)):
        x = 54.0 + 9.0 * k
        p.hole("XZ", 0.0, (x, 5.0), d, None, "Rod turning hole %d" % (k + 1))
        dots(p, "XZ", 3.0, (x, 10.2), 0, k + 1, "Rod hole dots %d" % (k + 1))
    p.write((24.0, 0.0, 1.0), "plate down")


EYES = 4


def link():
    """A link as thick as the real ones, printed flat as they are: a keyed hole for the keyed pin, a screw
    clearance hole, and four eyes for the pivot boss, eye_d a step smaller, eye_d, and one and two steps
    larger, marked one to four dots. Every pivot in the engine and the governor is that boss in an eye."""
    q = Part(COUPONS[1], "Fit test, link", "steel")
    pitch, half = 12.5, 6.0
    xs = [0.0, 12.0] + [25.0 + pitch * k for k in range(EYES)]
    q.prism("XZ", 0.0, geo.rect((-half, -half), (xs[-1] + half, half), half - 0.01), 3.0, "Link")
    q.cut("XZ", 0.0, geo.double_d((xs[0], 0.0), 3.08, 4.75, 0.0), None, "Key hole")
    q.hole("XZ", 0.0, (xs[1], 0.0), CLR, None, "Clearance hole")
    for k, d in enumerate(sizes(EYE, EYES)):
        x = xs[2 + k]
        q.hole("XZ", 0.0, (x, 0.0), d, None, "Eye %d" % (k + 1))
        dots(q, "XZ", 3.0, (x, 4.75), 0, k + 1, "Eye dots %d" % (k + 1))     # on the top face
    q.write((12.0, 0.0, 2.0), "flat")


def bore():
    """A slice of the cylinder, printed the way the cylinder is, to try the real piston in: half of it
    has the eased lips the piston drops in through, half the plain bore it has to slide along."""
    b = Part(COUPONS[2], "Fit test, bore", "cylinder")
    n, wall = 2 * (PISTON_LEN + 1.0), 2.5
    b.prism("XZ", Y_FACE, geo.rect((0.0, ZA - BORE / 2 - wall), (n, ZA + BORE / 2 + wall)),
            BORE / 2 + 2.0 - Y_FACE, "Slice of the cylinder")
    b.hole("YZ", 0.0, (0.0, ZA), BORE, None, "Bore")
    b.cut("XZ", Y_FACE, geo.rect((-1.0, ZA - ENTRY[0]), (n / 2, ZA + ENTRY[0])), ENTRY[1], "Piston entry")
    b.write((n / 2, BORE / 2 + 2.0, ZA), "on its back, cut face up, as the cylinder is")


def bearings():
    """Both bearing pockets; three shafts whose ribs grip the 687, 0.1 mm apart, marked with one, two and
    three dots (two is shaft_grip_d, what the flywheel gets); and with nuts for weights, one nut's
    pocket lying on its side as the flywheel's do (a strip's channel needs no test)."""
    nuts = WEIGHT_KIND == "nuts"
    v = Part(COUPONS[3], "Fit test, bearings and nut" if nuts else "Fit test, bearings", "steel")
    t = 6.2
    stubs = (47.0, 64.0, 81.0)          # far enough apart for a 687 (14 mm) on each
    end = stubs[-1] + 9.0
    v.prism("XZ", 0.0, geo.rect((0.0, 0.0), (end + 12.0 if nuts else end, 20.0), 2.0), t, "Plate")
    v.hole("XZ", t, (11.0, 10.0), BRG_FRONT[1] + BRG_FIT, BRG_FRONT[2], "Pocket for the 687", "negative")
    v.hole("XZ", t, (11.0, 10.0), PUSH_OUT[0], None, "Push-out hole for the 687", "negative")
    v.hole("XZ", t, (30.0, 10.0), BRG_REAR[1] + BRG_FIT, BRG_REAR[2] - REAR_STAND, "Pocket for the 624", "negative")
    v.hole("XZ", t, (30.0, 10.0), PUSH_OUT[1], None, "Push-out hole for the 624", "negative")
    for k, x in enumerate(stubs):
        c = (x, 10.0)
        sfx = " %d" % (k + 1)
        v.disc("XZ", t, c, SHAFT, 8.0, "Shaft stub" + sfx)
        bearing_grip(v, t, c, SHAFT_GRIP + 0.1 * (k - 1), {"origin": [x, 0.0, 10.0], "dir": [0.0, 1.0, 0.0]},
                     sfx=sfx)
        dots = [(x + 1.6 * (i - 0.5 * k), 1.5) for i in range(k + 1)]   # below the bearing's edge
        v.hole("XZ", t, dots, 1.0, 0.6, "Dots" + sfx, "negative")
    if nuts:
        w = end + 2.0
        v.prism("XZ", t, geo.rect((w, 2.0), (w + 10.0, 18.0), 0.0), 8.2, "Wall for the weight pocket")
        v.cut("YZ", w + 11.0, pocket(8.4, 10.0), 6.8, "Weight pocket", "negative")
    v.write((20.0, 0.0, 10.0), "plate down")


def build():
    pins()
    link()
    bore()
    bearings()
