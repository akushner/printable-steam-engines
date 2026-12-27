"""Master plan for Option A: High-Mounted Walschaerts Horizontal Cutaway Steam Engine.

Every part is modelled in place at crank angle PHI0 with the reversing lever in Ahead gear (die up),
so the SolidCraft assembly needs zero placement transforms.

Key engineering upgrades over the low-mounted v2 engine:
  - High-mounted Walschaerts gear (T on the valve line, +/-10.5 mm slot, <=12.5 deg rod angle,
    direct front-mounted reversing lever on the upper frame; eliminates motion bracket, tall vertical
    weigh shaft, reach rod, and blind behind-flywheel assembly).
  - Compact 3-layer front depth stack (link directly on frame's T boss, radius rod gliding in front).
  - Continuous 5 mm brass crankshaft on twin 685ZZ (5x11x5 mm) bearings in classic top-bolted
    split-cap pillow blocks (swap a 2 mm polyurethane round belt in 10 seconds without unbolting
    the engine from its wooden base).
  - Modular 100 mm weighted flywheel (24 x 1/8 oz wheel weights, V-groove tyre for 2 mm PU belt,
    captive M3 nut clamp on 5 mm shaft) shared identically with Option B (Hackworth Radial Gear).
  - Bolt-on head-end cylinder cap (unbroken 24 mm bore, zero entry-lip leaks, vertical support-free
    M8 x 1.25 deep inlet socket for brass or printed barbs).
  - Plain uncut 56 x 65 x 2 mm rectangular acrylic window clamped over a 0.6 mm TPU gasket by an
    external cast-iron bezel (zero holes or angled cuts in acrylic).
  - Strictly 4 mm & 5 mm brass rods (no 3 mm or 7 mm SKUs), twin 685ZZ bearings, ONLY two M3 screw
    lengths (M3 x 8 and M3 x 12) + 3 captive M3 nuts + zero loose washers (integrated 0.4 mm proud
    stepped bosses prevent pinching links), and #6 x 3/4" wood screws on base corner lugs.
"""
import math
import os

import geo
import kin
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4  # noqa: F401

# ------------------------------------------------------------------ datums
ZB = 30.0            # top of the base bedplate
ZA = 70.0            # crankshaft and cylinder axis height
PHI0 = 50.0          # crank angle the parts are modelled at
THETA_F = kin.lever_for_die(kin.U_MAX)     # lever angle, Ahead (die up)
THETA_M = kin.LEVER_MID                    # lever angle, Mid / Stop (die at trunnion)
THETA_R = kin.lever_for_die(-kin.U_MAX)    # lever angle, Astern (die down)
POSE = kin.solve(PHI0, THETA_F)

# ------------------------------------------------------------------ fits (FDM, 0.4 mm nozzle)
PIN = param("pin_d", 5.5, "printed pivot boss diameter")
EYE = param("eye_d", 5.85, "running eye diameter on a pivot boss")
TAP = param("tap_d", 2.6, "hole an M3 screw self-taps into")
CLR = param("clr_d", 3.4, "M3 clearance hole")
NUT_AF = 5.65        # captive M3 hex nut slot width across flats (5.5 + 0.15 clearance)
NUT_T = 2.65         # captive M3 hex nut pocket thickness (2.4 + 0.25 clearance)

# 4 mm and 5 mm brass rod fits (NO 3 mm or 7 mm rods!)
ROD4 = 4.0
ROD5 = 5.0
PRESS4 = param("rod4_press_d", 3.92, "press-fit socket for 4 mm brass rod")
RUN4 = param("rod4_run_d", 4.30, "running guide bore for 4 mm brass rod")
CLAMP4 = param("rod4_clamp_d", 4.15, "slip-and-clamp bore for 4 mm brass rod")
CLAMP5 = param("rod5_clamp_d", 5.15, "slip-and-clamp bore for 5 mm brass crankshaft")

# ------------------------------------------------------------------ depth stack (Y)
# Viewer stands at -Y. Y = 0 is the center of the cylinder bore, piston rod, valve spindle, and frame.
FRAME_T = param("frame_t", 5.0, "frame plate thickness")
GAP = param("layer_gap", 0.5, "air gap between neighbouring motion layers")
LINK_T = param("link_t", 3.5, "thickness of rods and links (sturdy 3.5 mm)")
WEB_T = param("web_t", 5.0, "thickness of the crank web")
BOSS_PROUD = 0.4     # how much taller a stepped pivot boss is than its running link (prevents pinching!)


def _layer(name, back, thick, what):
    b = param("y_%s_back" % name, back, "back face of %s" % what)
    return (param("y_%s_front" % name, b - thick, "front face of %s" % what), b)


Y_FRAME = (param("y_frame_front", -(FRAME_T / 2), "front face of the frame"),
           param("y_frame_back", FRAME_T / 2, "back face of the frame"))
Y_WEB = _layer("web", Y_FRAME[0] - 1.0, WEB_T, "crank web (-8.5..-3.5)")
Y_L1 = _layer("l1", Y_WEB[0] - GAP, LINK_T, "layer 1: conrod, expansion link, die block, lifting link (-12.5..-9.0)")
Y_L2 = _layer("l2", Y_L1[0] - GAP, LINK_T, "layer 2: return crank, radius rod, reversing lever (-16.5..-13.0)")
Y_L3 = _layer("l3", Y_L2[0] - GAP, LINK_T, "layer 3: eccentric rod (-20.5..-17.0)")

# ------------------------------------------------------------------ cylinder & window
BORE_X0, BORE_X1 = -185.0, -135.0      # 50 mm unbroken full-wrap bore (open at head end X = -185)
GASKET_T = 0.6                         # TPU window & head-cap gaskets
X_CAP1 = BORE_X0 - GASKET_T            # -185.6: inner face of bolt-on head-end cap (after 0.6 mm head gasket)
X_CAP0 = X_CAP1 - 10.0                 # -195.6: outer face of 10 mm bolt-on head-end cylinder cap
X_CRANK = -130.0                       # crank-end face of cylinder block (5 mm solid wall)
BORE = 24.0
STROKE = 2 * kin.R                     # 34.0 mm
PISTON_GAP = param("piston_gap", 0.12, "radial & front-flat clearance of piston in bore")
PISTON_LEN = 11.0
PISTON_END = (BORE_X1 - BORE_X0 - STROKE - PISTON_LEN) / 2   # 2.5 mm end clearance each side
Y_FACE = -3.0                          # cutaway section face (gasket sits at -3.6..-3.0)
Y_BACK = 16.0                          # flat rear face of cylinder & cap (print bed face for cylinder)
XV0 = -160.0                           # mid-travel position of piston & D-valve
Z_PORT = 100.0                         # valve port face
Z_VALVE = ZA + kin.K_Z                 # 108.0: valve spindle axis

# Clamped gasketed plain rectangular acrylic window (ZERO drilled holes, ZERO corner cuts!)
GASKET_T = 0.6                         # printed 0.6 mm TPU gasket (compresses to 0.4 mm in 2.4 mm bezel pocket!)
GASKET_COMP = 0.4                      # compressed gasket thickness in the assembled positive-stop bezel
GLASS_T = 2.0                          # 2 mm clear acrylic rectangle
WIN_X = (-188.0, -132.0)               # 56.0 mm wide (overlaps cap seam & crank-end bore margin)
WIN_Z = (53.5, 118.5)                  # 65.0 mm tall
WIN_SCREWS = [(-174.5, 122.5), (-145.5, 122.5), (-174.5, 49.5), (-145.5, 49.5)]
CAP_SCREWS = [(2.0, 53.5), (12.0, 53.5), (12.0, 86.0), (12.0, 116.5), (2.0, 116.5)]

# Inlet thread: deep 8.5 mm M8 x 1.25 socket in bolt-on cylinder_cap (fits bought brass M8x1.25 barbs
# as well as the included support-free printed barb).
THREAD_IN, THREAD_OUT, THREAD_LEN = "M8x1.25", (7.6, "M7.6x1.25"), 8.5
BARB_HEX = 11.0                        # 11 mm across flats (gives sturdy wall around M8 thread)
INLET_Y = 4.5                          # Y center of inlet port into steam chest (clear of window & back wall)
INLET_Z = Z_VALVE                      # 108.0

# Steam ports (zero-lap educational cutaway D-valve)
PORT_W, BRIDGE_W, EXH_HALF = 2.2, 2.6, 2.2
PORT_C = EXH_HALF + BRIDGE_W + PORT_W / 2   # 5.9 mm from XV0
# Rock-solid lap-joint frame attachment: two M3 x 12 bolts pass from the open front (-Y) through
# frame's broad upper/lower gussets directly into two 13.5 mm thick cast mounting tabs on cylinder!
FLANGE_SCREWS = [(-123.5, ZA + 17.5), (-123.5, ZA - 17.5)]   # (x, z) front-accessible lap-joint screws!

# Cylinder one-piece arched stand
LEG_Y = (1.5, 11.5)                    # front and rear stand screw Y lines
FOOT_X = (-186.0, -134.0)              # splayed stand foot centers (top-bolted to base, 100% clear of ankle!)
BASE_SKIN = 4.0                        # solid top-deck thickness of bedplate

# ------------------------------------------------------------------ crankshaft, split-cap pillow blocks & modular flywheel
# Twin identical 685ZZ bearings (5 x 11 x 5 mm) on one continuous 5 mm brass rod!
# Front pillow block's outer face sits at Y = +2.5 (flush against frame's flat back face so frame bolts
# directly into pedestal_front's lower tie arm for rock-solid rigidity, while cap_front & cap_rear still
# lift straight off vertically for 10-second belt swaps!).
BRG = (5.0, 11.0, 5.0)                 # 685ZZ: bore, OD, width
BRG_FIT = param("bearing_fit", 0.12, "diametral clearance of split-cap bearing bore")
BRG_PROUD = 0.8                        # bearing stands 0.8 mm proud toward flywheel
PED_T = 6.2                            # pillow block body thickness (2.0 mm lip + 4.2 mm bearing seat)
PED_Y = ((2.5, 2.5 + PED_T), (31.3, 31.3 + PED_T))          # (2.5..8.7) and (31.3..37.5)
BRG_Y = ((4.5, 9.5), (30.5, 35.5))                          # 685ZZ axial spans
SHAFT_Y = (-8.5, 41.5)                 # exact 50.0 mm continuous 5 mm brass crankshaft!
PISTON_ROD_LEN = kin.ROD               # exact 75.0 mm (4 mm brass rod: xc - 4.0 to wrist - 4.0)
VALVE_SPINDLE_LEN = 62.0               # exact 62.0 mm (4 mm brass rod: xv - 5.0 to kx + 5.0)

# Deeper positive reversing lever detent (from v2 physical build feedback: ~1.2 mm engagement, crisp snap!)
DETENT_PIP = (3.2, 1.6)                # base diameter, height (30 deg taper cone; diameter at 0.4 mm gap = 2.74 mm)
DETENT_HOLE = 2.76                     # quadrant detent dimple diameter (0.01 mm CAD clearance, snug printed snap!)

# Modular 100 mm flywheel (shared identically with Option B!)
FLY_Y = (13.0, 30.5)                   # front of tyre lip (13.0) to flat back face (30.5, meets rear 685ZZ)
FLY_R = 50.0                           # 100 mm OD
BELT_Y = 26.0                          # V-groove center for 2 mm uxcell PU round belt
WEIGHT_KIND = os.environ.get("FLY_WEIGHTS", "strip")
if WEIGHT_KIND == "nuts":
    WEIGHT_AF, WEIGHT_T, WEIGHT_G = 10.0, 5.2, 2.5
    WEIGHT_W = WEIGHT_L = WEIGHT_AF
    WEIGHTS = param("weights", 18, "number of M6 nuts round the flywheel rim", unit="")
elif WEIGHT_KIND == "strip":
    # Fits both standard 10.55x13.24x4.5 mm strips and Motion Pro 08-0552 (10.2x13.1 mm, 1/8 oz)
    WEIGHT_W, WEIGHT_L, WEIGHT_T = (float(v) for v in os.environ.get("FLY_WEIGHT_SIZE", "10.55x13.24x4.5").split("x"))
    WEIGHT_G = float(os.environ.get("FLY_WEIGHT_G", 28.35 / 8))
    STRIP_PITCH = float(os.environ.get("FLY_STRIP_PITCH", 256.0 / 24))
    WEIGHTS = param("weights", 24, "1/8 oz stick-on wheel weight segments round the rim", unit="")
else:
    raise SystemExit("FLY_WEIGHTS must be strip or nuts, not %r" % WEIGHT_KIND)

# Base bedplate top footprint: 234 x 66 mm -> bottom with 6 deg draft is 240.3 x 72.3 mm (fits STRAIGHT on A1!)
BASE_X = (-192.0, 42.0)
BASE_Y = (-19.0, 47.0)
# Universal rear deck M3 mounting bosses for modular governors/watt-flyball/ (28 mm apart, flush at ZB = 30!)
GOV_MOUNT = [(-104.0, 38.0), (-76.0, 38.0)]

# Frame fixed datums
T = kin.T
W = kin.W
GUIDE = 7.0                            # crosshead guide bars at +/- 7 mm from ZA
DETENT_R = 26.0                        # radius of the 3 reversing-lever detent dimples on upper frame quadrant

COLOURS = {
    "iron": "#5b636b",       # classic dark cast-iron base, frame, pillow blocks, bezel, cap, legs
    "cylinder": "#b9bec2",   # machined cast cylinder block
    "steel": "#d5d9dc",      # bright steel rods, links, crank web, return crank
    "red": "#c2261c",        # flywheel, connecting rod, reversing lever handle
    "brass": "#c9a227",      # valve, glands, die block, brass rods
    "black": "#2b2d30",      # crosshead, TPU gaskets
    "glass": "#cfe8f3",      # plain rectangular acrylic window
}


def front(pt, y):
    """Engine XZ point (relative to crank) and Y depth -> world (x, y, z)."""
    return (pt[0], y, pt[1] + ZA)


def ax(p):
    """Engine XZ point (relative to crank) -> world (x, z)."""
    return (p[0], p[1] + ZA)


def wrist():
    return POSE["wrist"][0]


def crank_ang():
    return math.degrees(math.atan2(POSE["crank"][1], POSE["crank"][0]))
