"""Master layout for the standalone Modular Watt Flyball Governor (governors/watt-flyball/):
  - Drive Option 1: Zero-gear 90-degree twisted 2 mm PU round belt directly from a clamp-on Ø 34 mm
    PTO pulley on the engine's 5 mm brass crankshaft tail to a 2-step horizontal spindle pulley
    (Ø 28 / Ø 42 mm) riding on twin 685ZZ ball bearings (5 x 11 x 5 mm) and a 5 mm brass spindle.
  - Valve Option A (with Clear Cutaway Window!): 100% pressure-balanced cylindrical rotary barrel
    throttle (Ø 6.0 mm full-flow L-channel = 28.3 mm^2 -> ZERO choke, ZERO blow-open torque from
    3 kPa breath to 100 kPa shop air!) behind a plain 24 x 24 x 2 mm clear acrylic window facing
    straight toward the viewer (-Y), with an adjustable M3 idle-stop screw and deep 8.5 mm M8x1.25
    barb sockets.
  - Universal Dual-Mode Mount: bolts directly to Option A & Option B's rear deck (GOV_MOUNT at
    (-104, 38) and (-76, 38), ZB = 30) via gov_bridge, OR mounts standalone to any wooden display
    board via slotted #6 wood-screw feet for use with ANY engine!
  - 100% support-free, zero superglue, zero loose M3 washers, consolidated M3x8 & M3x12 + captive M3 nuts!
"""
import math

import geo
import kin
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4  # noqa: F401

# ------------------------------------------------------------------ datums (shared with Option A & B!)
ZB = 30.0
ZA = 70.0
XG, YS = kin.XG, kin.YS
ZP = kin.Z_PIVOT
XV, ZV = kin.XV, kin.ZV
LP = kin.LP
POSE = kin.solve(kin.REST)
GOV_MOUNT = [(-104.0, 38.0), (-76.0, 38.0)]    # matches Option A & B base.stl rear bosses!

# ------------------------------------------------------------------ fits (identical SKU/fit standard as Options A & B!)
PIN = param("pin_d", 5.5, "printed stepped pivot boss diameter")
EYE = param("eye_d", 5.85, "running eye diameter on a pivot boss")
TAP = param("tap_d", 2.6, "M3 self-tapping pilot hole")
CLR = param("clr_d", 3.4, "M3 clearance hole")
NUT_AF = 5.65
NUT_T = 2.65
BOSS_PROUD = 0.4

ROD5 = 5.0
CLAMP5 = param("rod5_clamp_d", 5.15, "slip-and-clamp bore for 5 mm brass spindle/shaft")
RUN5 = param("rod5_run_d", 5.32, "smooth sliding bore for 5 mm brass spindle (gov_sleeve)")
BRG = (5.0, 11.0, 5.0)                         # 685ZZ: bore, OD, width (same SKU as Options A & B!)
BRG_FIT = param("bearing_fit", 0.12, "685ZZ press-fit clearance")
BALL = param("gov_ball_d", kin.BALL_D, "16 mm stainless steel governor ball")

# ------------------------------------------------------------------ stand & spindle vertical stack (Z)
Z_FOOT_TOP = 6.0
Z_BRG_LO = (32.0, 37.0)                        # lower 685ZZ bearing (carries vertical spindle weight!)
Z_BRG_HI = (94.0, 99.0)                        # upper 685ZZ bearing (45 deg swan-neck arch!)
Z_PULLEY = (56.0, 72.0)                        # 2-step horizontal spindle pulley (Ø28 bottom, Ø42 top)
Z_SPINDLE = (28.0, ZP + 14.0)                  # 5 mm brass spindle: 164.0 mm long!
SPINDLE_LEN = Z_SPINDLE[1] - Z_SPINDLE[0]

# ------------------------------------------------------------------ valve & linkage Y stack
# Viewer at -Y. Valve window faces STRAIGHT toward viewer (-Y) at Y = 49.0!
Y_V_FRONT = 49.0                               # cutaway front face of gov_valve_body (gasket seats here!)
Y_V_BACK = 67.0                                # flat back face of gov_valve_body (18 mm deep)
Y_V_MID = 57.0                                 # centerline of M8x1.25 air ports
Y_YOKE_FRONT = (46.6, 50.1)                    # front straddle-yoke prong (3.5 mm thick, 0.6 mm clear of flange!)
Y_CRANK = (67.9, 71.4)                         # barrel rear crank arm & gov_lever back prong (3.5 mm thick!)
Y_TIE = (71.9, 75.5)                           # vertical tie link plane (3.6 mm thick!)
LINK_T = 3.5

# Valve window (mini positive-stop flush bezel matching Options A & B!)
GASKET_T = 0.6
GASKET_COMP = 0.4
GLASS_T = 2.0
VALVE_WIN_HALF = 12.0                          # 24 x 24 x 2 mm plain uncut clear acrylic square!
VALVE_BODY_HALF = 16.0                         # 32 x 32 mm valve housing around (XV, ZV)
VALVE_WIN_SCREWS = [
    (XV - 13.0, ZV + 13.0), (XV + 13.0, ZV + 13.0),
    (XV - 13.0, ZV - 13.0), (XV + 13.0, ZV - 13.0),
]

# Deep 8.5 mm M8 x 1.25 sockets (fits bought brass M8x1.25 barbs or support-free printed barb!)
THREAD_IN, THREAD_OUT, THREAD_LEN = "M8x1.25", (7.6, "M7.6x1.25"), 8.5
BARB_HEX = 11.0
BARB_BORE = 4.0

# 2 mm PU round belt 90 deg V-groove
GROOVE = (2.2, 0.2)
GROOVE_OUT = 2.4 - math.sqrt(2.0)

# Stand footprints & wood screws
STAND_Y = (51.0, 89.0)
WOOD_HOLE, WOOD_SINK = 3.9, 7.6                # #6 x 3/4" flathead wood screws (matches Options A & B!)

COLOURS = {
    "iron": "#5b636b",
    "steel": "#d5d9dc",
    "red": "#c2261c",
    "brass": "#c9a227",
    "black": "#2b2d30",
    "glass": "#cfe8f3",
}

SPINDLE_AXIS = {"origin": [XG, YS, 0.0], "dir": [0.0, 0.0, 1.0]}


def groove(r, y):
    d, f = GROOVE
    return [(r, y - d - f), (r - d, y - f), (r - d, y + f), (r, y + d + f)]


def turn(p):
    """Mirror a point 180 deg around vertical spindle (XG, YS)."""
    return (2 * XG - p[0], 2 * YS - p[1], p[2]) if len(p) == 3 else (2 * XG - p[0], p[1])
