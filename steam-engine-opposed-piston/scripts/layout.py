"""The plan of the opposed piston engine: datums, fits, the linkage, and the sizes that several parts share.

Two pistons face each other in one clear cylinder across the top of a column. Air let in between them
pushes them apart; each pushes the top of a rocker arm that stands on the foot, and each arm, through a
rod from its middle, turns one throw of a two-throw crank. The linkage is Elmer Verburg's "Opposed
Piston Steam Engine" (in "Steam and Stirling Engines You Can Build"), one and a half times the
size of his drawings: S millimetres to each of his inches. What had to change to print it and to run it
on a few kPa of air is in docs/DESIGN.md.

Every part is modelled where it sits in the assembled engine with the pistons together (inner dead
centre): the arms upright, all four rods level. So the assembly needs no placement transforms, and a
part's outline here is the outline on the book's front view.

World axes: X across the front (the viewer stands at -Y), Y front to back, Z up from the board. The shaft
runs along Y at height ZS. The column's front face is Y = 0; everything that moves is in front of it,
the valve and the flywheel are behind.

The part modules start with `from layout import *`, which also brings in math, geo and the SolidCraft
builder (Part, param, fastener, ...).
"""
import math

import geo
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4, spec_length  # noqa: F401

S = 38.1                        # millimetres to one inch of the book's drawings: one and a half times

# ------------------------------------------------------------------ fits (FDM, 0.4 nozzle)
TAP = param("tap_d", 2.6, "hole an M3 screw cuts its own thread in (or tap it M3)")
CLR = param("clr_d", 3.4, "hole an M3 screw passes through")
BRG_FIT = param("bearing_fit", 0.1, "how much larger a pressed bearing's pocket is than the bearing")
PIN = param("pin_d", 5.5, "the bushings the rocker arms turn on")
EYE = param("eye_d", 5.9, "the arms' eyes that turn on them")
PRESS3 = param("rod3_press_d", 2.9, "hole a 3 mm pin presses into")
RUN3 = param("rod3_pilot_d", 2.8, "hole a 3 mm pin turns in, as printed: drill it #31 (3.05 mm)")
PILOT4 = param("rod4_pilot_d", 3.8, "hole for the 4 mm shaft, as printed: drill #22 (3.99) to grip it, #21 (4.04) to turn on it")
GRIP = param("spigot_grip_d", 7.15, "across the three ribs on a crank spigot that grip a 687's inner ring")
GRIP_RIB_W = 1.0                # each rib's width: wider than the nozzle, so it prints as a bump
SPIGOT_D = 6.8                  # the spigot between its ribs: clear of the bearing's 7 mm bore
KEY_SLOT = param("key_slot_w", 3.3, "the slot in the crank web and in the cap that a spigot's two lugs push into, without shake")
KEY_W = 3.2                     # across those two lugs

B624 = (4.0, 13.0, 5.0)         # 624ZZ: bore, outside diameter, width. Two carry the shaft
B687 = (7.0, 14.0, 5.0)         # 687ZZ: one in each eccentric rod's big end
RING624 = B624[0] + 2.2         # the largest circle that touches only a 624's inner ring
RING687 = B687[0] + 1.8         # ... and a 687's
STEP = 0.6                      # how far a face that touches an inner ring stands proud of what is round it
BRG_LEDGE = 0.5                 # A pocket that opens on the bed cannot end in a flat roof: it narrows by a 45 degree
                                # cone, after a flat ring this wide that the bearing's outer ring sits on

# ------------------------------------------------------------------ the linkage (the book's, times S)
FOOT_T = 0.375 * S              # 14.29: the foot's thickness, so its top
ZP = 0.1875 * S                 # 7.14: the arms' pivots, half way up the foot's front edge
PIVOT_X = 1.0625 * S            # 40.48: the pivots, either side of the middle
ARM_HALF = 1.375 * S            # 52.39: pivot to the middle pin, and middle pin to the top pin
ZS = ZP + ARM_HALF              # 59.53: the shaft, level with the arms' middle pins when they stand upright
ZC = ZP + 2 * ARM_HALF          # 111.92: the cylinder's axis, level with their top pins
THROW = 0.125 * S               # 4.76: each crank throw; a piston moves four times this
ECC_ROD = 1.1875 * S            # 45.24: crank to arm, centre to centre. PIVOT_X + THROW: the arms never lean inward
PISTON_ROD = 49.0 / 64.0 * S    # 29.17: arm to piston
TURN = 1                        # which way it runs: 1 is clockwise seen from the front
PHI0 = 0.0                      # crank angle the parts are modelled at: inner dead centre


def linkage(theta, side):
    """One side of the linkage at crank angle theta (degrees after inner dead centre).

    side is 1 for the right-hand arm and piston, -1 for the left. Returns the points (x, z) E (that
    side's crank throw), M (the arm's middle pin), T (its top pin), W (the wrist pin), and the arm's lean
    outward from upright in degrees. The right arm is worked by the rear throw, which is to the left of
    the shaft at inner dead centre; the left arm by the front throw, opposite it."""
    th = math.radians(theta)
    e = (-side * THROW * math.cos(th), ZS + side * TURN * THROW * math.sin(th))
    px = side * PIVOT_X

    def miss(a):
        return math.hypot(px + side * ARM_HALF * math.sin(a) - e[0], ZP + ARM_HALF * math.cos(a) - e[1]) - ECC_ROD

    lo, hi = math.radians(-8.0), math.radians(25.0)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if miss(lo) * miss(mid) <= 0:
            hi = mid
        else:
            lo = mid
    a = 0.5 * (lo + hi)
    m = (px + side * ARM_HALF * math.sin(a), ZP + ARM_HALF * math.cos(a))
    t = (px + side * 2 * ARM_HALF * math.sin(a), ZP + 2 * ARM_HALF * math.cos(a))
    w = (t[0] - side * math.sqrt(PISTON_ROD ** 2 - (t[1] - ZC) ** 2), ZC)
    return {"E": e, "M": m, "T": t, "W": w, "lean": math.degrees(a)}


def crown(theta, side):
    """How far a piston's crown is from the middle of the cylinder."""
    return side * linkage(theta, side)["W"][0] - PIN_BACK


# ------------------------------------------------------------------ the cylinder
# A clear acrylic tube, cut in two. Each half pushes into a socket in the printed cylinder block, up to a stop, and
# is sealed there by an O-ring. Between the two stops the block is bored a little wider than the tube: that is where
# the crowns meet and where the air comes in, through a row of holes from the column. Nothing is drilled in the tube.
# The tube jig (jigs/scripts/tube_jig.py) reads TUBE_OD, TUBE_ID and TUBE_HALF from this file: after a change
# to the tube, run the build in jigs/ too.
TUBE_OD, TUBE_ID = 30.0, 26.0   # clear acrylic tube, bought (the compressor's)
TUBE_HALF = 35.0                # each half's length
WEB_X = 2.5                     # the stops: the tubes' inner ends, either side of the middle
WEB_D = 27.0                    # the block's bore between them
TUBE_FIT = param("tube_socket_d", TUBE_OD + 0.4, "the sockets in the cylinder block that the tube halves push into")
PISTON_D = param("piston_d", TUBE_ID - 0.1, "the pistons: 0.05 mm clear of the tube all round")
PISTON_L = 0.5625 * S           # 21.43
CROWN_GAP = 2 * WEB_X           # between the crowns at inner dead centre: each is then level with its tube's end
                                # (the book's gap would be 1.2; this leaves room for rods a little short)
PIN_BACK = PIVOT_X - PISTON_ROD - CROWN_GAP / 2     # 8.81: wrist pin behind the crown (the book's is at mid length,
                                # 10.7: the wider gap between the crowns comes off this)
ARM_W = 0.3125 * S              # 11.9: the rocker arms' width, and the diameter of their round ends
LINK_W = 0.1875 * S             # 7.14: the piston rods, seen from the front
FORK_SLOT = 0.21875 * S         # 8.33: a fork's slot, from its pin to its bottom (the arm's round end is ARM_W / 2)
GROOVE_D = param("tube_groove_d", TUBE_OD + 3.2, "bottom of the block's grooves for the 30 x 2 O-rings round the tube")
GROOVE_W = 2.6                  # their flat width; then a 45 degree roof, so they print without support
GROOVE_X = 5.8                  # each groove's flat part begins this far from the middle
BLOCK_R = 20.0                  # the cylinder block: its round front, about the cylinder's axis
BLOCK_X = 11.0                  # half its length
BLOCK_SCREWS = [(sx * 8.0, ZC + sz * 16.5) for sx in (-1, 1) for sz in (-1, 1)]       # (x, z): M3 x 20 from behind the
                                # column into the block's back
PORT_HOLE = 3.2                 # the air's way through the block: a row of holes from its back into the middle bore,
PORT_HOLES = (-10.0, -5.0, 0.0, 5.0, 10.0)      # at these heights from the cylinder's axis (40 mm2 in all)
MANIFOLD = (3.6, 24.0)          # the slot in the column's face that feeds them: width, height
SEAL22 = (22.0, 2.0)            # the O-ring between column and block, round that slot: inside diameter, thickness
SEAL_GROOVE = (2.6, 1.5)        # its groove in the column's face: width, depth (the ring fills four fifths of it)
SEAL_ACROSS = 15.5              # The groove is a stadium, narrow enough to lie behind the short block: the width
SEAL_TALL = SEAL_ACROSS + 0.5 * math.pi * (1.02 * (SEAL22[0] + SEAL22[1]) - SEAL_ACROSS)     # between its centre lines, and
                                # the height (29.6), which stretches the ring 2 %

# ------------------------------------------------------------------ depth (Y); the front is negative
COL_W = 1.25 * S                # 47.6: the column's width
COL_T = 0.375 * S               # 14.29: its thickness. Its back face is the valve's port face
COL_TOP = ZC + BLOCK_R          # level with the top of the cylinder block, as in the book (5.7 higher than the book's
                                # column times S, because the block round a 30 mm tube is taller than the book's)
Y_PORT = COL_T
BOSS_D, BOSS_H = 0.5625 * S, 4.7        # the front bearing's boss on the column (the book's bearing flange)
EXH_HOLE = 8.0                  # round the shaft, through the column: the exhaust's way forward, and wide enough
                                # to push the front bearing out from behind
PLENUM = (10.8, 1.8)            # under the front bearing, sunk in the column's face: diameter, depth
VENT_W = 7.0                    # the two slots, left and right, by which the exhaust leaves under the bearing
Y_BRG_F = (-B624[2], 0.0)       # the front bearing: it stands 0.3 proud of its boss
HUB_D = 19.0                    # the crank hub's end, toward the bearing
HUB_CYL = 2.2                   # its straight part, then a 45 degree cone out to the disc: prints hub down
DISC_D = 32.0                   # the three crank discs (the book's are 33.3)
DISC_A_T, DISC_B_T, DISC_C_T = 2.5, 4.4, 2.0
Y_HUB = Y_BRG_F[0]                                      # -5.0: the hub's end, on the bearing's inner ring
Y_A = (Y_HUB - HUB_CYL - (DISC_D - HUB_D) / 2 - DISC_A_T, Y_HUB - HUB_CYL - (DISC_D - HUB_D) / 2)    # disc A: front, back
Y_BRG1 = (Y_A[0] - STEP - B687[2], Y_A[0] - STEP)       # the rear rod's bearing
Y_B = (Y_BRG1[0] - DISC_B_T, Y_BRG1[0])                 # disc B: front, back (its back is on that bearing's inner ring)
Y_BRG2 = (Y_B[0] - STEP - B687[2], Y_B[0] - STEP)       # the front rod's bearing
Y_C = (Y_BRG2[0] - STEP - DISC_C_T, Y_BRG2[0] - STEP)   # disc C: front, back
Y_ARM = 0.5 * (Y_BRG1[0] + Y_BRG2[1])                   # the arms' mid plane, half way between the two rods' bearings,
YC = Y_ARM                                              # which is the cylinder's axis
ARM_T = param("arm_t", 4.8, "thickness of the rocker arms")
ROD_T = param("rod_t", 4.0, "thickness of the eccentric rods")
# A rod is thinner than its bearing is wide, so something has to say where the bearing sits in it: it is pressed in
# until it is level with the face the rod was printed on, which is the face away from the rod's arm. Each rod's two
# faces: (away from its arm, toward it)
Y_ROD1 = (Y_BRG1[1], Y_BRG1[1] - float(ROD_T))          # the rear rod: it goes to the right arm
Y_ROD2 = (Y_BRG2[0], Y_BRG2[0] + float(ROD_T))          # the front rod: to the left arm
CHEEK_T = 3.0                   # the loose cheek that makes each eccentric rod's end a fork round its arm
FORK_GAP = 0.5                  # Between an arm and a fork's side: each side of a piston rod's eye, and the cheek's
                                # side of an eccentric rod's fork (the rod's own side is 1.1 away). The arms stand on
                                # the foot and the rods hang from the column, so the gap takes up how those two sit
EYE_CHEEK = 2.3                 # each side of a piston rod's eye round its arm (the book's 0.060 in, times S)
FLANGE_T = 0.4                  # the bushing's flange, between arm and foot
Y_ARMS = (Y_ARM - float(ARM_T) / 2, Y_ARM + float(ARM_T) / 2)
Y_FOOT = (Y_ARMS[1] + FLANGE_T, Y_ARMS[1] + FLANGE_T + 1.25 * S)    # the foot: front edge, back edge. Its front edge is
                                # 21.5 in front of the column (the book's, times S, would be 11.9): the crank's stack of
                                # discs and ball bearings is deeper than the book's eccentrics, and the arms stand in it
FOOT_W = 2.5 * S                # 95.25
TIMING_R = 12.6                 # a 3 mm rod through the three discs here, into the column, holds inner dead centre

# Behind the column: the valve disc on the port face, its driver, the chest cover, the rear bearing in the cover's
# back (from outside), and the flywheel, whose hub bears on that bearing's inner ring. So the crank hub in front of
# the front bearing and the flywheel behind the rear one hold the shaft endways.
DISC_T = 5.0                    # the valve disc
FLOAT = 0.2                     # how far it can lift off its seat before the driver stops it
DRIVER_T = 6.0                  # the driver's hub: as long as its set screw's head is wide
Y_DISC = (Y_PORT, Y_PORT + DISC_T)
Y_DRIVER = (Y_DISC[1] + FLOAT, Y_DISC[1] + FLOAT + DRIVER_T)
CHEST_R = 13.0                  # the chest's inside radius
SEAL_T = 2.0                    # the seal washer: it floats on the shaft, and the air presses it on the chest's floor
Y_CHEST = 28.0                  # the chest's floor: the inside of the cover's back wall
Y_SEAL = (Y_CHEST - SEAL_T, Y_CHEST)
Y_BRG_R = (31.5, 31.5 + B624[2])                        # the rear bearing, pressed into the cover from behind
Y_COVER = (Y_PORT, Y_BRG_R[1] - 0.3)                    # the chest cover: its rim on the column, its back (the bearing
                                                        # stands 0.3 proud of it)
COVER_HALF = 22.0               # the cover is square, this much each way from the shaft
COVER_SCREWS = [(sx * 17.0, ZS + sz * 17.0) for sx in (-1, 1) for sz in (-1, 1)]     # (x, z): M3 x 30 from the column's front
SEAL30 = (30.6, 36.0, 1.5)      # the groove in the cover's rim for a 30 x 2 O-ring: inside and outside diameter, depth.
                                # Its inside wall stretches the ring 2 %, so the ring stays put while the cover goes on
FLY_R = 38.0                    # 76 mm: the book's "about 2 inches"
FLY_W = 16.0
Y_FLY = (Y_BRG_R[1] + STEP, Y_BRG_R[1] + STEP + FLY_W)  # the flywheel: a land STEP long in front of it meets the bearing
SHAFT = (Y_A[0], Y_FLY[1])      # the 4 mm shaft: from disc A's front face to the back of the flywheel
SHAFT_L = SHAFT[1] - SHAFT[0]
SHAFT_FLAT = (0.4, 7.0)         # the flats filed on the shaft under the two set screws: depth, length
HUB_SET_Y = Y_HUB - 4.5         # where those screws are: the crank hub's, between the column's boss and the disc,
FLY_SET_Y = Y_FLY[0] + 7.9      # and the flywheel's, in front of its spokes. Both point straight up when the
                                # pistons are together, so the two flats are on the same side of the shaft
SET_SINK = 1.0                  # A set screw's seat is cut this much lower than its head would need: screws vary in
                                # length and filed flats in depth, and the tip has to reach the shaft before the head lands


def set_screw(spec, flat=True):
    """A set screw onto the shaft: how far from the shaft's axis the underside of its head is as drawn, and how far
    its seat is. On a flat the screw is drawn 0.1 short of touching (the model's shaft has its flats); on the round
    shaft it is drawn touching."""
    head = B624[0] / 2 - (SHAFT_FLAT[0] - 0.1 if flat else 0.0) + spec_length(spec)
    return head, head - SET_SINK

# ------------------------------------------------------------------ the valve (angles in degrees, seen from the front,
# from +X toward +Z; the disc turns clockwise, so what is at angle a at inner dead centre is at a - theta later)
PORT_R = (5.9, 9.9)             # the port in the column's back face, straight above the shaft: from, to (radius)
PORT_W = 50.0                   # the angle it spans
ADMIT = (5.0, 165.0)            # crank angles between which air is let in
EXHAUST = (175.0, 355.0)        # ... and let out
PORT = (90.0 - PORT_W / 2, 90.0 + PORT_W / 2)
NOTCH = (PORT[1] + ADMIT[0], PORT[0] + ADMIT[1])        # the gap in the disc that uncovers the port: 120 to 230
RECESS = (PORT[1] + EXHAUST[0], PORT[0] + EXHAUST[1])   # the pocket in its face that joins the port to the middle: 290 to 420
VALVE_R = 11.8                  # the disc's radius
NOTCH_R = 5.6                   # the notch's inner radius: what is left inside it seals the chest from the exhaust
RELIEF_R = 4.2                  # the disc's face is cut back to this radius all round the shaft: the exhaust's way in
RECESS_R = 10.3                 # the pocket's outer radius
RECESS_DEPTH = 3.0
DRIVE_R = 8.0                   # The driver turns the disc by two pegs in blind holes in the disc's back, at this radius,
DRIVE_A = (0.5 * (RECESS[1] - 360.0 + NOTCH[0]), 0.5 * (NOTCH[1] + RECESS[0]))      # in the two solid parts of the disc: 90, 260
DRIVE_PEG, DRIVE_HOLE = 2.8, 3.3
VALVE_PIN_R = 8.0               # To set the valve, a 3 mm rod stands in a hole in the port face at this radius, and the
VALVE_PIN_A = NOTCH[1] - math.degrees(math.asin(1.5 / VALVE_PIN_R))     # notch's trailing edge is turned up against it: 219.2
TIMING_PIN = 3.3                # holes a 3 mm rod drops into
PASSAGE = ((-4.0, 4.0), (11.3, 7.5, 3.5))   # the air's way up the column: x from, to; y of its floor, of its eaves and of
                                # its ridge (a gable, because the column prints on its back)

# Hose barbs screw in, as on the other models: an M8 x 1.25 thread in the part, a smaller one on the barb.
THREAD_IN, THREAD_OUT, THREAD_LEN = "M8x1.25", (7.6, "M7.6x1.25"), 5.0
BARB_HEX = 10.0
BARB_BORE = 4.0                 # wider than the other models' 3 mm: this engine takes its air in gulps
BARB_RIDGES = ((0.0, 2.75), (1.4, 2.75), (1.4, 3.6), (5.4, 2.75), (5.4, 3.6), (9.4, 2.75), (9.4, 3.6),
               (13.4, 2.75), (14.9, 2.4), (14.9, 2.0))
Y_BARB = 21.5                   # the inlet barb stands on top of the chest cover, behind the column

# ------------------------------------------------------------------ flywheel weights (as on the first engine)
WEIGHT_W, WEIGHT_L, WEIGHT_T = 10.55, 13.24, 4.5    # a stick-on wheel weight segment: along the strip, across it, thickness on its tape
STRIP_PITCH = 256.0 / 24.0
WEIGHTS = param("weights", 18, "segments of wheel weight strip round the flywheel's rim", unit="")
WEIGHT_G = 28.35 / 8.0          # what the strip says each segment weighs: 1/8 oz

COLOURS = {
    "iron": "#5f666c",       # foot and column
    "steel": "#d5d9dc",      # arms, rods, and the bright hardware
    "brass": "#c9a227",      # pistons, crank discs, valve, bushings, barb
    "red": "#c2261c",        # flywheel
    "clear": "#cfe8f3",      # cylinder block and chest cover: clear PETG, to see the pistons meet and the valve turn
    "glass": "#e8f4fa",      # the acrylic tube halves
    "rubber": "#2b2d30",     # O-rings
}

AXIS_SHAFT = {"origin": [0.0, 0.0, r4(ZS)], "dir": [0.0, 1.0, 0.0]}
AXIS_CYL = {"origin": [0.0, r4(YC), r4(ZC)], "dir": [1.0, 0.0, 0.0]}


def throw(k):
    """Centre (x, z) of crank throw k at the modelled pose: 1 is the rear one (right arm), 2 the front one."""
    return linkage(PHI0, 1 if k == 1 else -1)["E"]


def revolve_cut(p, plane, offset, profile, axis, name):
    """Turn a closed profile about an axis in its sketch plane and cut what it sweeps."""
    name = p._name(name)
    p._sketch(plane, offset, name)
    p._loop(profile)
    p.raw("sketch.finish")
    p.raw("solid.revolve", axis=axis, operation="cut", name=name)


def mirror(segs):
    """A profile mirrored left to right (x to -x), still a closed loop in the same order of segments."""
    out = []
    for s in reversed(segs):
        pts = [(-p[0], p[1]) for p in s[1:]]
        out.append((s[0],) + tuple(reversed(pts)))
    return out


def turned(segs, c, deg):
    """A profile turned by deg degrees (from +X toward +Z) about the point c."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)

    def tp(p):
        dx, dy = p[0] - c[0], p[1] - c[1]
        return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)

    return [(s[0],) + tuple(tp(p) for p in s[1:]) for s in segs]


if __name__ == "__main__":
    print("shaft z %.2f, cylinder z %.2f, column top %.2f" % (ZS, ZC, COL_TOP))
    for nm in ("Y_HUB", "Y_A", "Y_BRG1", "Y_B", "Y_BRG2", "Y_C", "Y_ROD1", "Y_ROD2", "Y_ARM", "Y_ARMS", "Y_FOOT",
               "Y_DISC", "Y_DRIVER", "Y_SEAL", "Y_BRG_R", "Y_COVER", "Y_FLY", "SHAFT", "SHAFT_L", "PIN_BACK",
               "NOTCH", "RECESS"):
        v = globals()[nm]
        print("%-8s %s" % (nm, ", ".join("%.2f" % x for x in v) if isinstance(v, tuple) else "%.2f" % v))
    lo = min(crown(t, 1) for t in range(360))
    hi = max(crown(t, 1) for t in range(360))
    area = math.pi / 4 * TUBE_ID ** 2
    print("crowns %.2f to %.2f from the middle: stroke %.2f, %.1f cm3 a turn; piston %.2f out of the tube at most"
          % (lo, hi, hi - lo, 2 * area * (hi - lo) / 1000, hi + PISTON_L - WEB_X - TUBE_HALF))
