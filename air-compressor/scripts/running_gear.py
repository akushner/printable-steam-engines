"""What turns and slides: the crank disc on the motor's shaft (flywheel and counterweight in one), the
stepped washers either side of the big end, the connecting rod with a 623 bearing at each end, and the
piston with its one floating O-ring."""
from layout import *  # noqa: F401,F403
from solidcraft import HEAD     # an M3 button head: across, height

DISC_D = 64.0
RIM_IN = 26.0                   # inner radius of the rim
HUB_D = 20.0                    # wide enough for a wall right round the set screw's nut
SET_Y = -6.0                    # the set screw's depth: behind the web, on the shaft's flat
SET_HEAD = 10.5                 # the end of the set screw's channel, from the shaft's axis: its head cannot pass it
SET_CHANNEL = 6.2               # the channel's width: an M3 button head and room
assert SET_CHANNEL >= HEAD[0] + 0.4, "the set screw's head needs room in its channel"
# The set screw has to stop on the shaft's flat while its head is still short of the channel's end. As
# modelled, an M3 x 8 only just touches the flat with its head right down; in the first printed disc it
# stopped about 1 mm short. So the model wants SET_SPARE in hand, which an M3 x 12 gives.
SET_SCREW = 12.0
SET_SPARE = 3.0
SET_FLAT = SHAFT_FLAT - SHAFT_D / 2         # the shaft's flat, from its axis
assert SET_SCREW >= SET_HEAD - SET_FLAT + SET_SPARE, \
    "the set screw must stop on the shaft's flat, with %g mm to spare before its head meets the channel's end" % SET_SPARE
assert SET_FLAT + SET_SCREW + HEAD[1] < RIM_IN, "the set screw's head must lie inside the rim"
NUT = (5.6, 2.6)                # an M3 nut's pocket: across the flats, thickness
NUT_CORNER = NUT[0] / math.sqrt(3.0)        # ... and from its middle to a corner
NUT_SLOT_X = -7.0               # the set screw's nut: where its slot starts, from the shaft's axis
# what the nut's slot leaves: toward the screw's channel (the nut pulls on this wall), toward the shaft's hole,
# and of the hub outside the slot's corners
assert min(SET_HEAD, HUB_D / 2) + NUT_SLOT_X >= 3.0, "the wall between the set screw's channel and its nut is thin"
assert -(NUT_SLOT_X + NUT[1]) - (float(SHAFT_KEY) - float(SHAFT_BORE) / 2) >= 1.2, "the nut's slot is too near the shaft's hole"
assert HUB_D / 2 - math.hypot(NUT_SLOT_X, NUT[0] / 2) >= 1.2, "the hub has no wall left outside the nut's slot"
assert SET_Y - NUT_CORNER > DISC_WEB, "the nut's slot would go deeper than the counterweight: is that meant?"
PIN_NUT_DEPTH = 2.5             # the crank pin's nut: how deep its pocket is in the back of the web
EYES = (8.0, 7.0)               # the rod's eyes: outside radius at the big end, at the small end
CHEEK = 3.0                     # thickness of each of the piston's two cheeks, which hold the wrist pin


def crank_disc():
    """Front face flat, so it prints on it. Behind the web, the half away from the crank pin is solid to
    the rim's back: that is the counterweight. The set screw comes in through it, onto the shaft's flat."""
    p = Part("crank_disc", "Crank disc", "red")
    c = (0.0, ZA)
    pin = crank_pin()
    span = -DISC_FRONT
    p.disc("XZ", DISC_RIM, c, DISC_D, span + DISC_RIM, "Rim", "negative", hole=2 * RIM_IN)
    p.disc("XZ", DISC_WEB, c, 2 * RIM_IN + 0.2, DISC_WEB - DISC_FRONT, "Web", "negative")
    p.disc("XZ", DISC_HUB, c, HUB_D, DISC_HUB - DISC_FRONT, "Hub", "negative")
    away = math.degrees(math.atan2(pin[1] - ZA, pin[0])) + 180.0
    p.prism("XZ", DISC_RIM, geo.arc_band(c, HUB_D / 2 - 0.1, RIM_IN + 0.1, away - 90.0, away + 90.0, False),
            DISC_RIM - DISC_WEB + 0.01, "Counterweight", "negative")
    # the bore: round, then a key across it that fits the shaft's flat
    p.hole("XZ", DISC_HUB + 0.01, c, SHAFT_BORE, None, "Shaft bore", "negative")
    key = float(SHAFT_KEY) - float(SHAFT_BORE) / 2
    p.prism("XZ", DISC_HUB, geo.rect((-key, ZA - 3.3), (-3.3, ZA + 3.3), 0.0), DISC_HUB - DISC_FRONT, "Shaft key",
            "negative")
    # The set screw comes in through the counterweight, along a channel open at the back: the disc prints
    # front face down, so a round hole this near the back would have a roof too thin to print.
    r, top = SET_CHANNEL / 2, DISC_RIM + 1.0
    channel = [geo.arc((SET_Y, ZA), r, 270.0, 90.0), ("L", (SET_Y, ZA + r), (top, ZA + r)),
               ("L", (top, ZA + r), (top, ZA - r)), ("L", (top, ZA - r), (SET_Y, ZA - r))]
    p.cut("YZ", -DISC_D / 2 - 1.0, channel, DISC_D / 2 + 1.0 - SET_HEAD, "Set screw channel")
    p.hole("YZ", -SET_HEAD, (SET_Y, ZA), CLR, SET_HEAD - 2.0, "Set screw")
    # Its nut drops into a slot open at the back, flats against the slot's sides. The slot's floor is a V
    # that fits the nut's two lower flats, which puts the nut's hole on the screw's line.
    half = NUT[0] / 2
    slot = geo.rounded([(DISC_HUB + 1.0, ZA - half), (SET_Y - NUT_CORNER / 2, ZA - half), (SET_Y - NUT_CORNER, ZA),
                        (SET_Y - NUT_CORNER / 2, ZA + half), (DISC_HUB + 1.0, ZA + half)], 0.0)
    p.cut("YZ", NUT_SLOT_X, slot, NUT[1], "Set screw nut")
    # crank pin: an M3 screw from the front, its nut in a pocket in the back of the web
    p.hole("XZ", DISC_FRONT, pin, CLR, None, "Crank pin")
    hexagon = geo.rounded([geo.polar(pin, NUT[0] / math.sqrt(3.0), 30.0 + 60.0 * k) for k in range(6)], 0.0)
    p.cut("XZ", DISC_WEB, hexagon, PIN_NUT_DEPTH, "Crank pin nut", "negative")
    # the screw is drawn stopped on the shaft's flat
    fastener("crank_disc", "set screw on the shaft's flat", "M3 x %g" % SET_SCREW, (-SET_FLAT - SET_SCREW, SET_Y, ZA),
             (-1, 0, 0), washer=False)
    head = Y_ROD[0] - float(RING_H) - FLANGE_T
    fastener("crank_disc", "crank pin", "M3 x 16", (pin[0], head, pin[1]), (0, -1, 0), washer=False)
    p.write((-20.0, DISC_FRONT, ZA), "on its front face, solid infill; no supports")


def washers():
    """Stepped: the narrow side against the bearing's inner ring, the wide side against the disc or the
    screw head. One print, used twice."""
    pin = crank_pin()
    for k, (y, sgn) in enumerate(((Y_ROD[0], -1.0), (Y_ROD[1], 1.0))):
        name = "pin_washer" if k == 0 else "pin_washer_2"
        p = Part(name, "Pin washer" if k == 0 else "Pin washer 2", "steel")
        d = "negative" if sgn < 0 else "positive"
        p.disc("XZ", y, pin, RING_D, RING_H, "Step", d, hole=CLR)
        p.disc("XZ", y + sgn * float(RING_H), pin, FLANGE_D, FLANGE_T, "Flange", d, hole=CLR)
        if k == 0:
            p.write((pin[0] + 3.0, y - float(RING_H) - FLANGE_T, pin[1]), "wide side down")
        else:
            p.write(None, copy_of="pin_washer")


def conrod():
    p = Part("conrod", "Connecting rod", "steel")
    pin, w = crank_pin(), (0.0, wrist_z())
    pocket = BRG_FIT + BRG[1]
    p.prism("XZ", Y_ROD[0], geo.dogbone(pin, EYES[0], w, EYES[1], 7.0, 6.0, 4.0), ROD_T, "Rod",
            holes=[(pin, pocket), (w, pocket)])
    p.write((0.5 * (pin[0] + w[0]), Y_ROD[0], 0.5 * (pin[1] + w[1])), "flat; press a 623ZZ into each eye")
    for nm, title, c in (("bearing_big", "Bearing 623ZZ, big end", pin), ("bearing_small", "Bearing 623ZZ, small end", w)):
        b = Part(nm, title, "steel", hardware=True)
        b.disc("XZ", Y_ROD[0], c, BRG[1], BRG[2], "Bearing", hole=BRG[0])
        b.write(None, "623ZZ, 3 x 10 x 4")


def piston():
    """A cup: a solid crown with the O-ring groove, a thin skirt, and two cheeks inside that hold the
    wrist pin (an M3 screw put in through a hole in the front of the skirt)."""
    p = Part("piston", "Piston", "steel")
    # The piston prints crown down, so the groove's wall toward the skirt is a roof: it slopes at 45
    # degrees, as the head's groove does, and needs no support.
    zp = wrist_z()
    top = zp + PIN_DOWN
    r, rg, ri = float(PISTON_D) / 2, PISTON_GROOVE / 2, float(PISTON_D) / 2 - SKIRT
    prof = [(0.0, top), (r - 0.4, top), (r, top - 0.4), (r, top - LAND), (rg, top - LAND), (rg, top - LAND - GROOVE_W),
            (r, top - LAND - GROOVE_W - (r - rg)), (r, top - PISTON_LEN + 0.4), (r - 0.4, top - PISTON_LEN),
            (ri, top - PISTON_LEN), (ri, top - CROWN_SOLID), (0.0, top - CROWN_SOLID)]
    p.revolve("XZ", YC, geo.rounded(prof, 0.0), AXIS_Z, "Crown and skirt")
    gap = BRG[2] / 2 + float(RING_H)            # the cheeks' inner faces, either side of the rod's mid plane
    cheek = geo.rect((-ri + 0.1, zp - 6.0), (ri - 0.1, top - CROWN_SOLID + 0.01), 0.0)
    p.prism("XZ", YC - gap, cheek, CHEEK, "Front cheek", "negative")
    p.prism("XZ", YC + gap, cheek, CHEEK, "Back cheek")
    p.disc("XZ", YC - gap, (0.0, zp), RING_D, RING_H, "Front step", "positive")
    p.disc("XZ", YC + gap, (0.0, zp), RING_D, RING_H, "Back step", "negative")
    p.hole("XZ", YC - gap - CHEEK, (0.0, zp), CLR, gap + CHEEK, "Wrist pin")
    p.hole("XZ", YC, (0.0, zp), TAP, gap + CHEEK, "Wrist pin thread")
    p.hole("XZ", YC - r - 1.0, (0.0, zp), 6.5, r + 1.0 - gap - CHEEK, "Wrist pin access")
    fastener("piston", "wrist pin", "M3 x 12", (0.0, YC - gap - CHEEK, zp), (0, -1, 0), washer=False)
    p.write((0.0, YC, top), "crown down, fine layers; no supports")


def build():
    crank_disc()
    washers()
    conrod()
    piston()
