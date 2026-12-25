"""The plan of the engine: datums, fits, the depth stack, and the sizes that several parts share.

Every part is modelled where it sits in the assembled engine, at crank angle PHI0 with the lever in
gear, so the assembly needs no placement transforms.

World axes: X along the engine (cylinder at -X, crankshaft at X = 0), Y front to back (the viewer
stands at -Y), Z up from the table.

The part modules start with `from layout import *`, which also brings in math, geo, kin and the
SolidCraft builder (Part, param, fastener, ...).
"""
import math
import os

import geo
import kin
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4  # noqa: F401

# ------------------------------------------------------------------ datums
ZB = 30.0            # top of the base
ZA = 70.0            # crankshaft and cylinder axis height
PHI0 = 50.0          # crank angle the parts are modelled at
THETA_F = kin.lever_for_die(kin.U_MAX)     # lever angle, die up
THETA_R = kin.lever_for_die(-kin.U_MAX)    # lever angle, die down
POSE = kin.solve(PHI0, THETA_F)

# Fits (FDM, 0.4 nozzle)
PIN = param("pin_d", 5.5, "printed pivot boss")
EYE = param("eye_d", 5.8, "eye that turns on a pivot boss")
TAP = param("tap_d", 2.6, "hole an M3 screw cuts its own thread in")
CLR = param("clr_d", 3.4, "hole an M3 screw passes through")

# Depth (Y). The frame is centred on the piston rod; the valve gear stacks toward the viewer in
# layers one link thick, the reversing rods behind the frame. Every face is derived from the one
# behind it, so a design that reaches across layers carries the whole chain as parameters.
FRAME_T = param("frame_t", 5.0, "thickness of the frame plate, centred on the piston rod")
GAP = param("layer_gap", 0.5, "air between neighbouring layers of the valve gear")
LINK_T = param("link_t", 3.0, "thickness of every rod and link")
WEB_T = param("web_t", 4.5, "thickness of the crank web")
PAD_ROOM = param("pad_room", 1.0, "extra depth in front of the expansion link for its trunnion pad")
# The trunnion pad bridges the die slot in front of the link. A tunnel runs through it along the slot, so
# that the screw and washer holding the die block on the radius rod's pin pass under it in mid gear; its
# roof carries the trunnion pin. The motion bracket stands just in front of the roof.
PAD_TUNNEL = param("pad_tunnel", 2.6, "height of the tunnel under the trunnion pad, from the link's front face")
PAD_ROOF = param("pad_roof", 2.8, "thickness of the trunnion pad's roof over the tunnel")
# The motion bracket holds the trunnion out in front of everything, so it is thicker than a link: it must
# not let the expansion link lean forward off the die block. It grows toward the viewer, where nothing
# moves; round the trunnion and the weigh shaft a counterbore takes the screw and washer down to where a
# link's front face would be, so those pins stay short.
BRACKET_T = param("bracket_t", 4.5, "thickness of the motion bracket")


def _layer(name, back, thick, what):
    b = param("y_%s_back" % name, back, "back face of %s" % what)
    return (param("y_%s_front" % name, b - thick, "front face of %s" % what), b)


Y_FRAME = (param("y_frame_front", -(FRAME_T / 2), "front face of the frame"),
           param("y_frame_back", FRAME_T / 2, "back face of the frame"))
Y_WEB = _layer("web", Y_FRAME[0] - GAP, WEB_T, "the crank web")
Y_CON = _layer("con", Y_WEB[0] - GAP, LINK_T, "the connecting rod")
Y_L3 = _layer("l3", Y_CON[0] - GAP, LINK_T, "layer 3: return crank, radius rod, lifting arm")
Y_L4 = _layer("l4", Y_L3[0] - GAP, LINK_T, "layer 4: expansion link, lifting link")
Y_L5 = _layer("l5", Y_L4[0] - GAP - PAD_ROOM, LINK_T, "layer 5: eccentric rod")
Y_L6 = _layer("l6", Y_L4[0] - PAD_TUNNEL - PAD_ROOF - 0.2, BRACKET_T, "layer 6: motion bracket")
Y_L6_SEAT = param("y_l6_seat", Y_L6[1] - LINK_T, "floor of the counterbores in the motion bracket's front")
_b1 = param("y_b1_front", Y_FRAME[1] + GAP, "front face of the first layer behind the frame: lever, weigh shaft arm")
Y_B1 = (_b1, param("y_b1_back", _b1 + LINK_T, "back face of the first layer behind the frame"))
_b2 = param("y_b2_front", Y_B1[1] + GAP, "front face of the reach rod")
Y_B2 = (_b2, param("y_b2_back", _b2 + LINK_T, "back face of the reach rod"))

# Cylinder
X_HEAD, X_CRANK = -221.0, -162.0       # outer faces of the two covers
BORE_X0, BORE_X1 = -217.0, -167.0
BORE = 24.0
STROKE = 2 * kin.R
# What the piston leaks is what a small pump has to make up, and it goes with the cube of this gap.
PISTON_GAP = param("piston_gap", 0.1, "clearance of the piston in the bore, and of its flat from the glass")
PISTON_LEN = 11.0
PISTON_END = (BORE_X1 - BORE_X0 - STROKE - PISTON_LEN) / 2     # bore left clear at each dead centre
Y_FACE = -3.0                           # section face (the glass lies on it)
Y_BACK = 16.0
XV0 = -192.0                            # valve at mid travel
Z_PORT = 100.0                          # port face
Z_VALVE = ZA + kin.K_Z                  # valve spindle
# Hose barbs screw in: an M8 x 1.25 thread in the part, a smaller one on the barb for a printed fit, and
# a hexagon to turn the barb by. The engine's inlet and the governor's spill valve use the same ones.
THREAD_IN, THREAD_OUT, THREAD_LEN = "M8x1.25", (7.6, "M7.6x1.25"), 5.0
BARB_HEX = 10.0                         # across the flats of the barb's hexagon, a 10 mm spanner
# the engine barb's ridges for a 5 to 6 mm tube: (distance from the hexagon, radius)
BARB_RIDGES = ((0.0, 2.75), (1.4, 2.75), (1.4, 3.6), (5.4, 2.75), (5.4, 3.6), (9.4, 2.75), (9.4, 3.6),
               (13.4, 2.75), (14.9, 2.2), (14.9, 1.5))
INLET_FACE = -220.0                     # the inlet boss's face, on the cylinder's head end
PORT_W, BRIDGE_W, EXH_HALF = 2.2, 2.6, 2.2
PORT_C = EXH_HALF + BRIDGE_W + PORT_W / 2   # steam port centre from XV0
FLANGE_SCREWS = [(11.0, ZA + 16.5), (11.0, ZA - 16.5)]   # (y, z) on the crank-end face, where the frame fixes

# Where the cylinder's legs stand on the base
LEG_Y = (3.0, 10.0)             # the stand's screw lines, front and rear (into the cylinder and into the base)
FOOT_X = (-214.0, -170.0)       # the stand's feet
BASE_SKIN = 3.0                 # thickness of the base's top

# The crankshaft runs in two ball bearings, and the flywheel carries steel weights under a sleeve
BRG_FRONT = (7.0, 14.0, 5.0)    # 687ZZ in the front pedestal: bore, outside diameter, width
BRG_REAR = (4.0, 13.0, 5.0)     # 624ZZ in the rear pedestal
# a 4 mm rod pressed into a printed hole: the piston rod in the piston and the crosshead, the flywheel's
# tail pin and the governor's rods (the fit test's tall socket on the pins piece)
PRESS = param("gov_press_d", 3.95, "hole a 4 mm steel rod is pressed into")
# a 3 mm rod pressed into a printed hole: the valve driver on its spindle (the pins piece's short socket)
PRESS3 = param("rod3_press_d", 2.9, "hole a 3 mm steel rod is pressed into")
BRG_FIT = param("bearing_fit", 0.1, "how much larger a bearing pocket is than its bearing")
# Behind each bearing pocket a hole wider than the inner ring and narrower than the outer, for the 687 and
# the 624: a rod through it pushes a bearing out of its pocket.
PUSH_OUT = (10.0, 8.0)
SHAFT = 6.95                    # printed crankshaft: slides through the 687, then three ribs grip its inner ring
SHAFT_GRIP = param("shaft_grip_d", 7.15, "across the three ribs on the flywheel's shaft that grip the 687's inner "
                   "ring: the fit test's stubs are this, 0.1 less (one dot) and 0.1 more (three dots)")
GRIP_RIB_W = 1.0                # each rib's width: wider than the nozzle, so the slicer prints it as a bump
PED_HEAD = 9.6                  # radius of a pedestal's head, round its bearing
PED_Y = ((3.0, 11.5), (30.5, 36.0))     # front and rear pedestal plates
REAR_STAND = 0.8                # the rear bearing stands this far out of its pedestal
TAIL_PIN = (19.6, 34.6)         # 4 mm steel pin in the back of the wheel: from, to (y)
# The flywheel's weights, chosen when it is built (build.sh --nuts, or --weights WxLxT):
#   "strip": stick-on steel wheel weights, the 1/8 oz segments sold in strips of 24 for balancing
#            motorcycle wheels. A whole strip, still on its tape, wraps round the rim in a channel.
#            A segment's size is length round the rim x width across it x thickness with the tape
#            and its paper, in mm; the pitch is the length of a strip divided by its segments.
#   "nuts":  M6 hex nuts, sold everywhere, each in its own pocket
WEIGHT_KIND = os.environ.get("FLY_WEIGHTS", "strip")
if WEIGHT_KIND == "nuts":
    WEIGHT_AF, WEIGHT_T, WEIGHT_G = 10.0, 5.2, 2.5      # M6 hex nut: across flats, thickness (ISO maximum), grams
    WEIGHT_W = WEIGHT_L = WEIGHT_AF
    WEIGHTS = param("weights", 18, "number of nuts round the flywheel's rim", unit="")
elif WEIGHT_KIND == "strip":
    # measured: 13.24 x 10.55 x 3.6 bare, 4.5 on the tape; strips of 24 measured 255 and 256 mm long
    WEIGHT_W, WEIGHT_L, WEIGHT_T = (float(v) for v in os.environ.get("FLY_WEIGHT_SIZE", "10.55x13.24x4.5").split("x"))
    WEIGHT_G = float(os.environ.get("FLY_WEIGHT_G", 28.35 / 8))                        # 1/8 oz
    STRIP_PITCH = float(os.environ.get("FLY_STRIP_PITCH", 256.0 / 24))
    WEIGHTS = param("weights", 24, "segments in the ring round the flywheel's rim: one strip", unit="")
else:
    raise SystemExit("FLY_WEIGHTS must be strip or nuts, not %r" % WEIGHT_KIND)

# Fixed points of the valve gear (from kin.py) and the frame that carries them
W = kin.W                       # weigh shaft
H = kin.H                       # reversing lever pivot
T = kin.T                       # expansion link trunnion
BRIDGE = (-61.0, 23.0)          # motion bracket posts: two, so the bracket cannot swing
BRIDGE2 = (-50.0, 23.0)
GUIDE = 7.0                     # guide bars run at +-GUIDE from the axis
DETENT_R = 34.0                 # radius of the lever's detent holes in the quadrant
# The detent: a cone on the lever's face that drops into a hole in the quadrant: the cone's base and height,
# and the hole. The lever stands 0.5 mm off the frame, so the cone reaches 1.0 mm into the hole and the lever
# has to spring back that far to leave it; at the frame's face the cone is about as wide as the hole, so it
# sits on the hole's edge without rattling (a printed hole comes out a little small: a slight preload).
DETENT_PIP = (3.0, 1.5)
DETENT_HOLE = 2.45

COLOURS = {
    "iron": "#7d848a",       # base, frame, pedestals, legs
    "cylinder": "#b9bec2",   # cylinder block
    "steel": "#d5d9dc",      # bright rods and links
    "red": "#c2261c",        # flywheel, connecting rod
    "brass": "#c9a227",      # valve, glands, die block
    "black": "#2b2d30",      # crosshead
    "glass": "#cfe8f3",
}


def front(pt, y):
    """(x, height above the shaft axis) and a depth -> world point."""
    return (pt[0], y, pt[1] + ZA)


def ax(p):
    """(x, height above the shaft axis) -> world (x, z)."""
    return (p[0], p[1] + ZA)


def wrist():
    """Where the wrist pin is, along the engine, at PHI0."""
    return POSE["wrist"][0]


def crank_ang():
    return PHI0
