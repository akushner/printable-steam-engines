"""The cylinder and what moves in it. A clear acrylic tube, cut in two, lies across the front of the
column: each half pushes into the printed cylinder block in the middle, where the two pistons meet and
the air comes in. Each piston pushes a short rod that ends in an eye round the top of its rocker arm.

The book's cylinder is one aluminium block reamed 1/2 inch, with a port in the middle of its back. A printed
bore that size would leak too much and rub too hard for the few kPa this engine runs on, so the bore is
a bought tube with twice the area, and the pistons can be watched. Cutting the tube in two means nothing
has to be drilled in it: acrylic cracks easily under a drill."""
from layout import *  # noqa: F401,F403

SOCKET_R = float(TUBE_FIT) / 2
GROOVE_R = float(GROOVE_D) / 2
PISTON_R = float(PISTON_D) / 2
MOUTH = 0.5                     # the chamfer at each socket's mouth: it leads the tube in
SCREW_DEPTH = 8.0               # the block's four blind holes for the screws from behind the column
LAP = 0.2                       # how far a cut reaches past the face it starts from, so that it leaves no skin
CROWN_T = 3.0                   # a piston's crown
SLOT = (float(ARM_T) + 0.4, 15.0)       # the slot in a piston for its rod's end: across (it keeps the rod in the middle),
                                        # and up and down: room for the rod to tilt 15 degrees, which it has to while
                                        # its arm is swung out to let the piston into the tube (3.4 when running)
V_GROOVE = (0.5, (2.7, 5.9))    # four V grooves round each piston, as in the book: depth, and how far each pair is
                                # from its end. They hold oil, and break up the air that leaks past. (The book's are
                                # at 2.7 and 6.5. Its wrist pin is at mid length; this one is nearer the crown,
                                # because of the wider gap between the crowns, and a groove at 6.5 would leave only
                                # 0.2 mm between itself and the pin's hole. At 5.9 it leaves 0.8)
EDGE = (0.5, 0.3)               # the chamfers on a piston's two ends: crown, back
WRIST_PIN_L = 22.0              # shorter than the piston is wide by 3.9: pushed in until both ends are below the
                                # piston's surface, it cannot reach the tube
ROD_TONGUE = float(ARM_T)       # the piston rod's end in the piston: thickness
EYE_ROOT = 2.0                  # solid, behind the slot's bottom
END_CUT = 0.3                   # the corners of the rod's end beyond the arm, seen from the front: one sloped, on the
                                # bed, and one rounded
TIE = (ARM_W / 2 + 1.0, 1.0 + END_CUT)  # The book's rod ends in an open fork. A printed fork's sides pull together as
                                # they cool, so a tie joins them beyond the arm's round end: from the pin, and its
                                # thickness (those corners come off it, and 1 mm is left on the bed and at the top)
SLOT_CORNER = 0.3               # the corners of the window that leaves, seen from above: small, so that the arm's
                                # round end clears them even when it lies against one side
RING = (2.4, 1.56)              # an O-ring squeezed in its groove, as drawn: along the tube, and radially


def tubes():
    # The left half stops on the cone that roofs its socket (the block prints with that socket down).
    for side, nm, x0 in ((1, "r", WEB_X), (-1, "l", -(WEB_X - (SOCKET_R - TUBE_OD / 2)))):
        p = Part("tube_" + nm, "Cylinder tube, %s" % ("right" if side > 0 else "left"), "glass", opacity=0.25, hardware=True)
        p.disc("YZ", x0, (YC, ZC), TUBE_OD, TUBE_HALF, "Tube", "positive" if side > 0 else "negative", hole=TUBE_ID)
        p.write(None, "clear acrylic tube %g mm outside, %g inside, cut %g mm long: ends square, inside edges deburred, the "
                "outside edge of one end eased so the O-ring passes" % (TUBE_OD, TUBE_ID, TUBE_HALF))


def block():
    """Prints standing on one end, the bore upright, so the sockets and grooves come out round. What
    would be a flat roof is a 45 degree cone: over each groove, and over the lower socket (the left
    tube stops on that cone, the right one on a flat). Nothing shows on the block from the front: four
    screws come through the column from behind, and an O-ring in the column's face seals the joint."""
    p = Part("cyl_block", "Cylinder block", "clear", opacity=0.35)
    top, bot = ZC + BLOCK_R, ZC - BLOCK_R
    d = [("L", (0.0, bot), (0.0, top)), ("L", (0.0, top), (YC, top)), ("A", (YC, top), (YC - BLOCK_R, ZC), (YC, bot)),
         ("L", (YC, bot), (0.0, bot))]
    p.prism("YZ", -BLOCK_X, d, 2 * BLOCK_X, "Block")
    p.hole("YZ", -BLOCK_X, (YC, ZC), WEB_D, None, "Middle bore")
    r0 = WEB_D / 2 - LAP
    out = BLOCK_X + LAP

    def turn(prof, name):
        revolve_cut(p, "XZ", YC, geo.rounded([(x, ZC + r) for x, r in prof], 0.0), AXIS_CYL, name)

    turn([(-out, r0), (-out, SOCKET_R + MOUTH + LAP), (-BLOCK_X + MOUTH, SOCKET_R), (-WEB_X, SOCKET_R),
          (-WEB_X + SOCKET_R - r0, r0)], "Left socket")
    turn([(WEB_X, r0), (WEB_X, SOCKET_R), (BLOCK_X - MOUTH, SOCKET_R), (out, SOCKET_R + MOUTH + LAP), (out, r0)], "Right socket")
    for x0, name in ((-GROOVE_X - GROOVE_W, "Left O-ring groove"), (GROOVE_X, "Right O-ring groove")):
        x1, ri = x0 + GROOVE_W, SOCKET_R - LAP
        turn([(x0, ri), (x0, GROOVE_R), (x1, GROOVE_R), (x1 + GROOVE_R - ri, ri)], name)
    # the air's way in and out: a row of holes from the back, where the slot in the column feeds them
    p.hole("XZ", 0.0, [(0.0, ZC + dz) for dz in PORT_HOLES], PORT_HOLE, -YC, "Ports", "negative")
    p.hole("XZ", 0.0, BLOCK_SCREWS, TAP, SCREW_DEPTH, "Screw holes", "negative")
    p.write((-BLOCK_X, -3.0, ZC), "clear PETG, standing on its left end, bore upright, 5 walls; no supports. Tap the four "
            "holes M3")


def o_rings():
    for sx, nm in ((-1, "l"), (1, "r")):
        p = Part("oring_tube_" + nm, "O-ring 30 x 2, %s tube" % ("left" if sx < 0 else "right"), "rubber", hardware=True)
        x0 = sx * (GROOVE_X + GROOVE_W / 2)
        r0 = TUBE_OD / 2 + 0.02
        p.revolve("XZ", YC, geo.rect((x0 - RING[0] / 2, ZC + r0), (x0 + RING[0] / 2, ZC + r0 + RING[1]), 0.6), AXIS_CYL, "O-ring")
        p.write(None, "O-ring 30 x 2 (30 mm inside, 2 mm thick), greased")
    p = Part("oring_block", "O-ring 22 x 2, cylinder block", "rubber", hardware=True)
    w = SEAL_GROOVE[0] - 0.2

    def stadium(grow):
        hx, hz = SEAL_ACROSS / 2 + grow, SEAL_TALL / 2 + grow
        return geo.rect((-hx, ZC - hz), (hx, ZC + hz), hx - 0.001)

    p.prism("XZ", 0.0, stadium(w / 2), SEAL_GROOVE[1] - 0.05, "O-ring")
    p.cut("XZ", 0.0, stadium(-w / 2), None, "Inside")
    p.write(None, "O-ring 22 x 2, pressed into the long groove in the column's face")


def piston(side):
    """A piston: plain, a close sliding fit in the tube, with the book's four grooves. It prints crown
    down. The slot in its back takes the rod's end and keeps the wrist pin in the middle."""
    nm = "r" if side > 0 else "l"
    p = Part("piston_" + nm, "Piston, %s" % ("right" if side > 0 else "left"), "brass")
    x0 = side * CROWN_GAP / 2
    out, back = ("positive", "negative") if side > 0 else ("negative", "positive")
    xw = linkage(PHI0, side)["W"][0]
    p.disc("YZ", x0, (YC, ZC), PISTON_D, PISTON_L, "Piston", out)
    x1 = x0 + side * PISTON_L
    sy, sz = SLOT[0] / 2, SLOT[1] / 2
    p.cut("YZ", x1, geo.rect((YC - sy, ZC - sz), (YC + sy, ZC + sz), 1.0), PISTON_L - CROWN_T, "Rod slot", back)
    p.hole("XZ", YC - PISTON_R - 1.0, (xw, ZC), RUN3, None, "Wrist pin hole")
    depth, places = V_GROOVE
    for k, dx in enumerate((places[0], places[1], PISTON_L - places[1], PISTON_L - places[0])):
        xg = x0 + side * dx
        prof = [(xg - depth - 0.05, ZC + PISTON_R + 0.05), (xg + depth + 0.05, ZC + PISTON_R + 0.05), (xg, ZC + PISTON_R - depth)]
        revolve_cut(p, "XZ", YC, geo.rounded(prof, 0.0), AXIS_CYL, "Groove %d" % (k + 1))
    # Both ends' edges are broken: the crown's because the first layers on the bed spread a little (and
    # would then be the widest part of the piston), the back's so that it enters the tube easily.
    for xe, c, name in ((x0, EDGE[0], "Crown edge"), (x1, EDGE[1], "Back edge")):
        sg = side if xe == x0 else -side
        prof = [(xe - sg * 0.05, ZC + PISTON_R - c), (xe - sg * 0.05, ZC + PISTON_R + 0.05), (xe + sg * (c + 0.05), ZC + PISTON_R + 0.05)]
        revolve_cut(p, "XZ", YC, geo.rounded(prof, 0.0), AXIS_CYL, name)
    if side > 0:
        p.write((x0, YC, ZC + 9.5), "crown down, 4 walls; no supports. Print two. Pick the piston's diameter (piston_d) with "
                "the fit test first. Drill the pin hole #31")
    else:
        p.write(None, copy_of="piston_r")


def piston_rod(side):
    """A piston rod: the book's flat bar, its end an eye round the top of the rocker arm. It prints on
    edge, so the eye's two sides stand up from the bed; underneath, the round end is cut to a 45 degree
    slope so that it needs no support."""
    nm = "r" if side > 0 else "l"
    p = Part("piston_rod_" + nm, "Piston rod, %s" % ("right" if side > 0 else "left"), "steel")
    pt = linkage(PHI0, side)
    w, t = pt["W"], pt["T"]
    r = LINK_W / 2
    half, slot, tongue = float(ARM_T) / 2 + FORK_GAP + EYE_CHEEK, float(ARM_T) / 2 + FORK_GAP, ROD_TONGUE / 2
    x_end, x_tie, x_slot = t[0] + side * (TIE[0] + TIE[1]), t[0] + side * TIE[0], t[0] - side * FORK_SLOT
    x_root = x_slot - side * EYE_ROOT
    x_neck = x_root - side * (half - tongue)
    over = 1.0                      # how far the bar is drawn past its piston end, which the cut below then rounds
    x_tail = w[0] - side * (r + over)
    pts = [(x_tail, -tongue), (x_neck, -tongue), (x_root, -half), (x_end, -half), (x_end, half), (x_root, half),
           (x_neck, tongue), (x_tail, tongue)]
    p.prism("XY", ZC - r, geo.rounded([(x, Y_ARM + y) for x, y in pts], 0.0), LINK_W, "Rod")
    p.cut("XY", ZC - r, geo.rect((min(x_slot, x_tie), Y_ARM - slot), (max(x_slot, x_tie), Y_ARM + slot), SLOT_CORNER), None,
          "Arm slot")
    # Seen from the front: the piston end is round above and sloped at 45 degrees below, up from the bed;
    # the other end is square, with one corner sloped and one rounded. What is drawn is the outline to keep.
    # Along the rod's flat faces it runs `over` outside them, so that the cut never ends on a face the rod
    # already has, and the two arcs meet the top face at its height as built (the generator rounds the bed
    # face's height and the rod's thickness to four places each). (An outline drawn on the faces themselves,
    # a ten-thousandth off the top one, built or failed by luck.)
    s2 = r / math.sqrt(2.0)
    c = END_CUT
    b = -side                       # the way the piston end points
    zb = r4(ZC - r)                 # the bed face ...
    zt = zb + r4(LINK_W)            # ... and the top face, as built
    slope = (w[0] + b * s2, ZC - s2)                        # where the round end turns into the 45 degree slope
    under = (slope[0] - b * (slope[1] - zb + over), zb - over)      # that slope, carried on below the bed
    b2, b3 = (x_end, zt - c), (x_end - side * c, zt)        # the rounded corner: where it leaves the end, and the top
    q = c * (1.0 - 1.0 / math.sqrt(2.0))
    out = x_end + side * over
    keep = [("L", under, (x_end - side * (c + over), zb - over)), ("L", (x_end - side * (c + over), zb - over), (out, zb + c + over)),
            ("L", (out, zb + c + over), (out, zt - c)), ("L", (out, zt - c), b2),
            ("A", b2, (x_end - side * q, zt - q), b3), ("L", b3, (b3[0], zt + over)), ("L", (b3[0], zt + over), (w[0], zt + over)),
            ("L", (w[0], zt + over), (w[0], zt)), ("A", (w[0], zt), (w[0] + b * r, ZC), slope), ("L", slope, under)]
    big = geo.rect((min(x_end, x_tail) - 2.0, zb - 2.0), (max(x_end, x_tail) + 2.0, zt + 2.0), 0.0)
    p.cut("XZ", Y_ARM - half - 1.0, [big, keep], None, "Ends")
    p.hole("XZ", Y_ARM - half - 1.0, t, RUN3, None, "Top pin hole")
    p.hole("XZ", Y_ARM - half - 1.0, w, PRESS3, None, "Wrist pin hole")
    if side > 0:
        p.write((0.5 * (w[0] + t[0]), Y_ARM, ZC - r), "on edge, the eye's two sides upright; no supports. Print two. Drill "
                "the eye's two holes #31, and the wrist pin's hole at the other end #32 (2.95 mm): the pin presses into it")
    else:
        p.write(None, copy_of="piston_rod_r")
    pin = Part("pin_wrist_" + nm, "Wrist pin, %s" % ("right" if side > 0 else "left"), "steel", hardware=True)
    pin.disc("XZ", YC - WRIST_PIN_L / 2, w, 3.0, WRIST_PIN_L, "Pin 3 mm rod")
    pin.write(None, "3 mm steel rod, %.0f mm long, ends rounded: pressed through the piston into the piston rod's end, then "
              "pushed on with a nail until both its ends are equally far below the piston's surface (about 2 mm)" % WRIST_PIN_L)


def build():
    tubes()
    block()
    o_rings()
    for side in (1, -1):
        piston(side)
        piston_rod(side)
