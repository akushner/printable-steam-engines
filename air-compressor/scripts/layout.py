"""The plan of the air compressor: datums, fits, and the sizes that several parts share.

A single-acting piston pump to run the engine: a 37 mm gearmotor (12 V, 1000 rpm, its shaft off-centre)
turns a crank disc on its own shaft, a connecting rod with a ball bearing at each end works a piston in
a clear 30/26 mm acrylic tube, and two reed valves cut in a TPU sheet let air in and out of the head.
Everything else is printed: no plywood, no acrylic plates.

Every part is modelled where it sits in the assembled pump, with the crank at PHI0 (the crank pin level
with the shaft, to the right), so the assembly needs no placement transforms.

World axes: X across the front (the viewer stands at -Y), Y front to back, Z up from the table. The
motor's shaft runs along Y at height ZA, and the frame plate's front face is Y = 0.

The part modules start with `from layout import *`, which also brings in math, geo and the SolidCraft
builder (Part, param, fastener, ...).
"""
import math

import geo
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4  # noqa: F401

# ------------------------------------------------------------------ fits (FDM, 0.4 nozzle)
TAP = param("tap_d", 2.6, "hole an M3 screw cuts its own thread in")
CLR = param("clr_d", 3.4, "hole an M3 screw passes through")
BRG_FIT = param("bearing_fit", 0.1, "how much larger a bearing pocket is than its bearing")

# ------------------------------------------------------------------ the motor
# A 37 mm spur gearmotor with its output shaft off the gearbox's centre, as the maker draws it: six M3
# holes on a 31 mm circle round the gearbox's centre, a 12 mm boss round the shaft, a 6 mm shaft with
# a flat (5.5 mm across it). The shaft sits MOTOR_OFFSET above the gearbox's centre.
MOTOR_OFFSET = 7.0
MOTOR_PCD = 31.0
GEAR_D, GEAR_L = 37.0, 23.0     # gearbox: diameter, length (23 for the fast ratios)
BODY_D, BODY_L = 36.0, 33.3     # the motor behind it
BOSS_D, BOSS_H = 12.0, 4.5      # boss round the shaft, standing out of the gearbox's face
SHAFT_D, SHAFT_FLAT, SHAFT_L = 6.0, 5.5, 19.5     # shaft: diameter, across its flat, length past the face
SHAFT_BORE = param("shaft_bore_d", 6.15, "the crank disc's bore on the motor's 6 mm shaft")
SHAFT_KEY = param("shaft_key", 5.6, "the crank disc's bore across its flat: the shaft's is 5.5")

# ------------------------------------------------------------------ datums
ZB = 7.5                        # top of the base
ZA = 42.0                       # the motor's shaft
PHI0 = 90.0                     # crank angle the parts are modelled at, from top dead centre
R = 16.0                        # crank radius: a 32 mm stroke
L = 60.0                        # connecting rod, centre to centre

FRAME_T = param("frame_t", 5.0, "thickness of the frame plate")
Y_FRAME = (0.0, 5.0)            # its front and back faces; the gearbox's face is on the back
Y_MOTOR = Y_FRAME[1]

# Depth (Y) in front of the plate: the crank disc, a washer, the connecting rod, a second washer and the
# crank pin's screw head. The rod is as thick as its bearings. Each washer is stepped: its narrow side
# touches only the bearing's inner ring, so the rod runs clear of the disc and of the screw head.
RING_H = param("ring_h", 0.8, "height of the step that touches a bearing's inner ring: the rod's gap to its neighbours")
RING_D = 5.0                    # the step's diameter: no wider than a 623's inner ring
FLANGE_D, FLANGE_T = 8.0, 1.2   # the washer's wide side
DISC_FRONT = -16.0              # front face of the crank disc
DISC_WEB = -10.0                # back of its web, the plate that carries the crank pin
DISC_RIM = -3.0                 # back of its rim and of the counterweight
DISC_HUB = -2.2                 # back of its hub, clear of the motor screws' heads
BRG = (3.0, 10.0, 4.0)          # 623ZZ: bore, outside diameter, width; one at each end of the rod
ROD_T = param("rod_t", BRG[2], "thickness of the connecting rod: its bearings' width")
YC = DISC_FRONT - FLANGE_T - float(RING_H) - BRG[2] / 2      # the rod's mid plane, which is the cylinder's axis
Y_ROD = (YC - BRG[2] / 2, YC + BRG[2] / 2)

# ------------------------------------------------------------------ the cylinder
# The tube jig (jigs/scripts/tube_jig.py) reads TUBE_OD, TUBE_ID and TUBE_LEN from this file: after a change
# to the tube, run the build in jigs/ too.
TUBE_OD, TUBE_ID = 30.0, 26.0   # clear acrylic tube, bought
TUBE_FIT = param("tube_socket_d", TUBE_OD + 0.4, "the sockets the tube stands in")
PISTON_D = param("piston_d", TUBE_ID - 0.4, "the piston: 0.2 mm clear of the tube all round")
PISTON_LEN = 22.0
PIN_DOWN = 15.0                 # wrist pin below the piston's crown
# One O-ring round the piston, in a groove wider than it, so it floats and friction stays low. The
# head seals on the outside of the tube with a second O-ring. Both squeeze ORING_SQUEEZE of their section.
ORING_CS = 2.0
ORING_SQUEEZE = 0.1
GROOVE_DEPTH = ORING_CS * (1 - ORING_SQUEEZE)
PISTON_GROOVE = TUBE_ID - 2 * GROOVE_DEPTH      # bottom of the piston's groove: a 22 x 2 O-ring
GROOVE_W = 2.7                  # piston groove width: 1.35 x the section
LAND = 2.2                      # crown to the groove
CROWN_SOLID = 7.2               # crown to the inside of the skirt
SKIRT = 1.6                     # skirt wall
HEAD_GROOVE = TUBE_OD + 2 * GROOVE_DEPTH        # bottom of the head's groove round the tube: a 30 x 2 O-ring

PIN_TDC = ZA + R + L            # wrist pin at top dead centre
PIN_BDC = ZA + L - R
CROWN_TDC = PIN_TDC + PIN_DOWN
TDC_GAP = 1.5                   # crown to the head at top dead centre
Z_CEIL = CROWN_TDC + TDC_GAP    # the head's inside face
TUBE_GAP = 1.0                  # tube's top below the head's inside face: room for a hand-cut length
Z_TUBE = (PIN_BDC + PIN_DOWN - LAND - GROOVE_W - 4.5, Z_CEIL - TUBE_GAP)     # tube: bottom, top
TUBE_LEN = Z_TUBE[1] - Z_TUBE[0]
FOOT = (Z_TUBE[0] - 6.0, Z_TUBE[0] + 7.0)        # the foot the tube stands in: bottom, top
HEAD = (Z_CEIL - 12.0, Z_CEIL + 4.0)             # the head: bottom, top (its valve face)
HEAD_GROOVE_Z = Z_CEIL - 4.0                     # the groove's flat wall, the side toward the valves
VALVE_T = param("valve_t", 0.6, "thickness of the TPU valve sheet: three layers of 0.2")
COVER_T = 17.0                  # deep enough for 8.5 mm M8 x 1.25 brass barb sockets above the enlarged outlet chamber
COVER = (HEAD[1] + float(VALVE_T), HEAD[1] + float(VALVE_T) + COVER_T)
BLOCK_X = 21.0                  # the head and the foot: half their width
BLOCK_Y = (Y_FRAME[0], YC - 21.0)                # their back (on the plate) and front faces

# The reed valves. Each is a tongue cut in the sheet on three sides, over a port 6 x 8 mm. The inlet's
# tongue bends down into a pocket in the head, the outlet's up into the cover's chamber. Both pockets
# start with straight vertical walls (INLET_STRAIGHT, CHAMBER_STRAIGHT) before tapering at 45 degrees, so
# the tongue's tip and sides keep full clearance at full lift instead of pinching against a sloping wall.
PORT = (3.0, 4.0)               # half width (x), half length (y) of a port
PORT_X = 7.0                    # ports' centres either side of the axis: inlet at -x, outlet at +x
TONGUE = (5.0, -10.0, 6.5)      # half width, root and tip (y from the axis)
SLIT = 0.6                      # the cut round a tongue
LIFT = 1.5                      # horizontal margin around each tongue inside its pocket
INLET_STRAIGHT = 1.5            # straight vertical entry of the inlet pocket in the head before 45 deg taper
CHAMBER_STRAIGHT = 2.0          # straight vertical entry of the outlet chamber in the cover before 45 deg gable
CHAMBER_DEPTH = TONGUE[0] + LIFT - 0.4   # 45 degree gable height above the straight entry (stops 0.8 mm wide)
COVER_SCREWS = [(sx * 16.5, YC + sy * 14.0) for sx in (-1, 1) for sy in (-1, 1)]
BLOCK_SCREW_X = 17.5            # the head's and the foot's screws from the plate, either side

# Stick-on 1/8 oz steel wheel weight segments (same bought strips as the steam engines in this repo)
WEIGHT_W, WEIGHT_L, WEIGHT_T = 10.55, 13.24, 4.5    # along strip, across strip, thickness on tape (mm)
WEIGHT_G = 28.35 / 8.0                              # 3.544 g per 1/8 oz segment

# Hose barbs use the repo-standard M8 x 1.25 thread so machined brass M8 x 1.25 barbs (6 mm or 8 mm hose)
# and printed barbs both fit. Sockets are 8.5 mm deep (THREAD_LEN = 8.0) for bought brass barbs; printed
# barbs use a 6.0 mm threaded stub with a 4.0 mm bore (3.2x lower backpressure than the old 3.0 mm bore).
THREAD_IN, THREAD_OUT, THREAD_LEN = "M8x1.25", (7.6, "M7.6x1.25"), 8.0
BARB_THREAD_LEN = 6.0           # printed barb's male thread length
BARB_TAP = 6.8                  # tap bore diameter for M8 x 1.25
BARB_HEX = 10.0
BARB_BORE = 4.0                 # printed hose barb through-bore (1.03 mm wall at M7.6 x 1.25 thread root)
OUTLET_BORE = 5.0               # head cover throat from the outlet chamber into the barb socket
BARB_RIDGES = ((0.0, 2.9), (1.4, 2.9), (1.4, 3.6), (5.4, 2.9), (5.4, 3.6), (9.4, 2.9), (9.4, 3.6),
               (13.4, 2.9), (14.9, 2.5), (14.9, BARB_BORE / 2))
# the small one, for the pressure sensor's 2.5 to 3 mm silicone tube
SENSOR_RIDGES = ((0.0, 1.6), (1.2, 1.6), (1.2, 2.0), (4.2, 1.45), (4.2, 2.0), (7.2, 1.45), (8.2, 1.2),
                 (8.2, 0.75))
OUTLET = (PORT_X, YC)           # the outlet barb, over the chamber

COLOURS = {
    "iron": "#5f666c",       # frame and base: PETG
    "clear": "#cfe8f3",      # head, cover, foot: clear PETG, to watch the valves
    "red": "#c2261c",        # crank disc
    "steel": "#d5d9dc",      # rod, piston, bright hardware
    "brass": "#c9a227",      # barbs
    "tpu": "#2b2d30",        # valve sheet, gasket, feet: TPU
    "glass": "#e8f4fa",      # the acrylic tube
    "motor": "#9aa3a8",
}


def crank_pin(phi=PHI0):
    """Crank pin (x, z) at a crank angle from top dead centre, turning from +Z toward +X."""
    a = math.radians(phi)
    return (R * math.sin(a), ZA + R * math.cos(a))


def wrist_z(phi=PHI0):
    x, z = crank_pin(phi)
    return z + math.sqrt(L * L - x * x)


def revolve_cut(p, plane, offset, profile, axis, name):
    """Turn a closed profile about an axis in its sketch plane and cut what it sweeps."""
    name = p._name(name)
    p._sketch(plane, offset, name)
    p._loop(profile)
    p.raw("sketch.finish")
    p.raw("solid.revolve", axis=axis, operation="cut", name=name)


AXIS_Z = {"origin": [0.0, r4(YC), 0.0], "dir": [0.0, 0.0, 1.0]}      # the cylinder's axis
AXIS_SHAFT = {"origin": [0.0, 0.0, ZA], "dir": [0.0, 1.0, 0.0]}     # the motor's shaft
