"""Plan of the Eccentric-Piston Steam Engine (Robert S. Hedin, 2x imperial scale).

All base engine dimensions are in INCHES at exact 2x Hedin scale (every dimension is a clean imperial
shop fraction for an American lathe/mill/drill press, authored as SolidCraft parameters with unit="in").
For the first Bambu Lab A1 FDM build, fastener holes and small linkage pins use metric M3/M4 cap head
screws (6-30 mm) and 4 mm / 5 mm / 3 mm brass rod; fits-metal.json overrides clearances and hardware
holes back to tight imperial metal machining specs (#6-32, #8-32, 5/32 in drill rod, .001-.002 in fits).

Rule for SolidCraft inch parameters (see lib/solidcraft.py):
- Bare numbers in sketches and plain-float feature fields are millimetres -> pass inch values through mm().
- Sym values (declared via param(..., unit="in")) are converted by SolidCraft automatically.
- NEVER add/subtract a plain float to/from an inch Sym (the plain float would be interpreted as mm);
  always declare both operands as inch params, or convert to plain mm via mm(float(a) - float(b)).

World axes:
  X: across the front (-X left, +X right toward the valve block)
  Y: front (-Y) to back (+Y toward coupling & flywheel); frame inner depth is Y = 0.000..1.500 (mid 0.750)
  Z: up from the top of the baseplate (Z = 0 = frame bottom)

Modelled at THETA0 = 0 deg (front crank up, back crank right, piston eccentricity at PHI0 = 45 deg),
so the assembly inserts every part at the origin with zero placement transforms.
"""
import math

import geo
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4  # noqa: F401


def mm(x):
    """Inches to millimetres for sketch coordinates and plain-float feature fields."""
    return float(x) * 25.4


# ------------------------------------------------------------------ fits & hardware (overridable via fits.json)
# Default values target Bambu Lab A1 FDM (0.4 mm nozzle) with M3/M4 cap head screws, 3/4/5 mm brass rod,
# and press-fit miniature ball bearings (8x 685ZZ on 5 mm shafts, 4x 624ZZ on 4 mm crank pins).
# See fits-metal.json for 2x imperial metal machining overrides.
BORE_CLEAR = param("bore_clear", 0.008, "piston-to-chamber diametral clearance (0.008 FDM, 0.002 metal)", unit="in")
SHAFT_CLEAR = param("shaft_clear", 0.008, "running clearance on eccentric strap & plain bores", unit="in")
SPOOL_CLEAR = param("spool_clear", 0.008, "spool-to-valve-bore diametral clearance (0.008 FDM, 0.002 metal)", unit="in")
PIN_FIT_CLEAR = param("pin_fit_clear", 0.004, "running clearance on 4 mm brass valve pivot pins", unit="in")
BRG_FIT = param("bearing_fit", 0.10, "diametral oversize for press-fit bearing pockets (mm)", unit="mm")
ROD_PRESS_FIT = param("rod_press_fit", 0.10, "diametral oversize for snug/setscrew bores on 5 mm & 4 mm brass rod (mm)", unit="mm")

# Miniature shielded ball bearings (user's 693/623/624/685/687/627 kit: bore, OD, width in mm)
B685 = (5.0, 11.0, 5.0)                # 685ZZ: 8 pcs (2 crank bearings, 4 guide-arm ends, 2 flywheel bearing)
B624 = (4.0, 13.0, 5.0)                # 624ZZ: 4 pcs (4 connecting-rod crankpin ends)
RING685 = 7.0                          # mm: touches ONLY 685ZZ inner ring (clear of shields & outer ring)
RING624 = 6.2                          # mm: touches ONLY 624ZZ inner ring (clear of shields & outer ring)

# Fasteners (metric cap head screws for FDM; override in fits-metal.json for #6-32 / #8-32)
M3_TAP = param("m3_tap", 2.55, "M3 self-tapping / tap drill hole in plastic (mm)", unit="mm")
M3_CLR = param("m3_clr", 3.3, "M3 screw clearance hole (mm)", unit="mm")
M3_CBORE = param("m3_cbore", 6.0, "M3 socket-head cap screw counterbore diameter (mm)", unit="mm")
M3_CBORE_D = param("m3_cbore_d", 3.2, "M3 socket-head cap screw counterbore depth (mm)", unit="mm")
M4_CLR = param("m4_clr", 4.5, "M4 baseplate mounting clearance hole (mm)", unit="mm")

# Brass rod hardware (metric 3/4/5 mm for FDM; override in fits-metal.json for imperial drill rod)
SHAFT_ROD_D = param("shaft_rod_d", 5.0, "main shafts (crankshaft, piston axle, flywheel shaft), 5 mm brass rod", unit="mm")
CRANK_PIN_ROD_D = param("crank_pin_rod_d", 4.0, "crank pins (3 short + 1 long drive pin), 4 mm brass rod", unit="mm")
PIVOT_PIN_D = param("pivot_pin_d", 4.0, "valve linkage pivot pins, 4 mm brass rod (metal: 5/32 in = 3.97 mm)", unit="mm")
DOWEL_D = param("dowel_d", 3.0, "3 mm brass alignment dowels for crankshaft bearings (mm)", unit="mm")

# ------------------------------------------------------------------ frame, cylinder chamber, covers, bearings
# Frame (2): two 1/4 in thick left/right side plates spanning Y = 0..1.500 (mid Y = 0.750),
# 8.500 tall, spaced 2.000 apart inside (2.500 overall width in X).
Y_MID = 0.750
FRAME_D = param("frame_d", 1.500, "cylinder frame depth along Y (2x 0.75)", unit="in")
FRAME_H = param("frame_h", 8.500, "cylinder frame total height along Z (2x 4.25)", unit="in")
SIDE_T = param("side_t", 0.250, "frame left/right side plate thickness along X (2x 0.125)", unit="in")
BORE_D = param("bore_d", 2.000, "cylinder chamber width / piston nominal diameter (2x 1.00)", unit="in")
FRAME_W = 2.500                        # 2.000 chamber + 2 * 0.250 side plates
PLATE_T = param("plate_t", 0.250, "cylinder cover and bearing outer flange thickness along Y (2x 0.125)", unit="in")

# Baseplate (1): 3.000 wide (X) x 6.375 long (Y = -0.875..5.500) x 0.250 thick (Z = -0.250..0.000)
# Extended 3/8 in forward so front M4 stand cap heads sit completely clear of bearing_front & uprights.
BASE_W = param("base_w", 3.000, "baseplate width along X (2x 1.50)", unit="in")
BASE_L = param("base_l", 6.375, "baseplate length along Y (extended 3/8 in forward for M4 stand-screw access)", unit="in")
BASE_T = param("base_t", 0.250, "baseplate thickness (2x 0.125)", unit="in")
BASE_Y0 = -0.875                       # front edge of baseplate; back edge stays at Y = 5.500

# Victorian sand-cast stand legs + flat PLA sub-base: raises engine 1.750 in so the 6.00 in flywheel
# (bottom Z = -1.600) clears the flat sub-base (top Z = -2.000) by 0.400 in (10.2 mm).
STAND_H = param("stand_h", 1.750, "Victorian cast-iron stand leg height below baseplate", unit="in")
STAND_T = 0.500                        # stand leg thickness along Y (1/2 in)
STAND_Z_TOP = -float(BASE_T)           # -0.250 (mates flat against underside of brass baseplate)
STAND_Z_BOT = STAND_Z_TOP - float(STAND_H)   # -2.000 (mates flat on top of lower PLA sub-base)
STAND_Y_FRONT = BASE_Y0 + 0.375        # -0.500 (clears bearing_front at -0.250 with full vertical Allen-key access!)
STAND_Y_REAR = BASE_Y0 + float(BASE_L) - 0.375   # 5.125 (centred on baseplate's rear M4 corner holes)
SUBBASE_W = param("subbase_w", 4.250, "lower flat PLA sub-base width along X", unit="in")
SUBBASE_L = param("subbase_l", 9.375, "lower flat PLA sub-base length along Y (238.1 mm, fits A1 256 mm bed)", unit="in")
SUBBASE_T = param("subbase_t", 0.375, "lower flat PLA sub-base thickness (3/8 in)", unit="in")
SUBBASE_Y0 = -2.125                    # spans Y = -2.125..7.250 (front plaque apron + under flywheel)
M4_TAP = param("m4_tap", 3.4, "M4 self-tapping / tap drill hole in plastic (mm)", unit="mm")
M4_CBORE = param("m4_cbore", 7.6, "M4 socket-head cap screw counterbore diameter (mm)", unit="mm")
M4_CBORE_D = param("m4_cbore_d", 4.2, "M4 socket-head cap screw counterbore depth (mm)", unit="mm")

# Cylinder chamber: formed by Part A top and bottom semicircular caps between the side plates.
# Hedin: 2.06 from top to bottom of lower Part A -> 2x = 4.120; each cap is 1.500 tall with R = 1.000
# bore (0.500 solid crown), leaving a 1.120 straight vertical wall between semicircle centres.
CYL_SEC_H = 4.120                      # top of frame (8.500) to bottom of lower Part A (4.380)
PARTA_Z_TOP_C = 7.000                  # upper Part A semicircle centre (cap spans 7.000..8.500, bore top 8.000)
PARTA_Z_BOT_C = 5.880                  # lower Part A semicircle centre (cap spans 4.380..5.880, bore bot 4.880)
Z_CHAMBER_MID = 6.440                  # midpoint of chamber (4.880..8.000, height 3.120)

# Crankshaft & axle kinematics
Z_CRANK = param("z_crank", 1.400, "crankshaft centre height above baseplate (2x 0.70)", unit="in")
ROD_L = param("rod_l", 5.000, "connecting rods, arms, and cover slot radius (2x 2.50)", unit="in")
Z_AXLE_NOM = float(Z_CRANK) + float(ROD_L)   # 6.400: axle height when vertical (alpha = 0)

# Cylinder covers (3): octagonal plates on front & back of frame, 2.500 wide x 3.860 tall x 0.250 thick
# With the 5 mm brass piston axle, the curved slot slims down to 0.250 in (6.35 mm), cutting air leakage in half!
COVER_W = 2.500                        # 2x 1.25
COVER_H = 3.860                        # 2x 1.93, centred on Z_CHAMBER_MID (4.510..8.370)
SLOT_W = param("slot_w", 0.250, "curved axle slot width in cylinder covers (clears 5 mm brass axle cleanly)", unit="in")
SLOT_HALF_X = 0.500                    # horizontal half-travel between slot end centres (2x 0.25)

# Strap clearance slot in frame_right: 0.375 wide (Y) x 3.000 tall (Z = 1.000..4.000), centred at Y_MID
STRAP_SLOT_W = 0.375                   # 2x ~0.19 (3/8 in)
STRAP_SLOT_Z0, STRAP_SLOT_Z1 = 1.000, 4.000

# Two 1/4 in steam ports through frame_right into the cylinder chamber (2x Hedin .41 from top, 1.25 apart)
CYL_PORT_D = param("cyl_port_d", 0.250, "steam port holes in right frame plate (2x 1/8 in)", unit="in")
CYL_PORT_Z_UP = float(FRAME_H) - 0.820       # 7.680
CYL_PORT_Z_DN = CYL_PORT_Z_UP - 2.500        # 5.180

# Crankshaft bearings (11): stepped brass blocks bolted front & back of frame legs, flush with covers
BRG_W = 2.500                          # overall width (matches frame width)
BRG_H = 1.000                          # height (2x 0.50), centred on Z_CRANK (0.900..1.900)
BRG_INNER_D = 2.000                    # inner boss width between frame legs (2x 1.00)
BRG_INNER_T = 0.250                    # inner boss projection between legs (total bore length 0.500)
BRG_SCREW_X = 1.125                    # mounting screws centred in the 0.250 frame legs

# ------------------------------------------------------------------ piston, shafts, cranks, rods, spacers
PISTON_D = param("piston_d", 2.000, "piston nominal diameter (2x 1.00)", unit="in")
PISTON_L = param("piston_l", 1.484, "piston axial length along Y (1.500 frame minus 0.016 running clear)", unit="in")
PISTON_E = param("piston_e", 0.500, "piston eccentricity: axle offset from piston centre (2x 0.25)", unit="in")
PORT_HOLE_D = param("port_hole_d", 1.000, "large balance hole in piston (2x 1/2 in)", unit="in")
PORT_HOLE_OFF = 0.380                  # opposite axle (2x 0.19)
PIN11_D = 0.375                        # two balance holes (2x #11 = 0.382 -> 3/8 in)
PIN11_X = 0.560                        # +-X from piston centre (2x 0.28)
PIN11_OFF = 0.380                      # same side as axle (2x 0.19)

THROW = param("throw", 0.750, "crank throw: shaft centre to pin centre (2x 0.375 = 3/4 in)", unit="in")
CRANK_W = 0.750                        # crank bar width (2x 0.375)
CRANK_T = 0.375                        # crank bar thickness along Y (2x 0.1875 ~ 0.19)
CRANK_BACK = 0.420                     # tail behind 5 mm shaft (8.17 mm wall -> M3 x 8 setscrew lands cleanly on rod!)
CRANK_FWD = 1.125                      # ahead of shaft centre (0.750 throw + 0.375 boss radius)
PIN_SHORT_L = 18.0                     # mm: 4 mm brass short crank pin (9.5 crank + 1.6 spacer + 5.0 624ZZ + 1.9 cap)
PIN_LONG_L = 27.0                      # mm: 4 mm brass long drive pin (9.5 crank + 1.6 spacer + 5.0 624ZZ + 4.3 gap + 6.6 socket)

ROD_W = 0.375                          # connecting rod & arm bar width (2x 0.1875 ~ 0.19)
ROD_END_R = 0.375                      # end boss radius (0.750 in = 19.05 mm OD -> 4.0 mm wall around 685ZZ, 3.0 mm around 624ZZ!)
ROD_T = B685[2] / 25.4                 # 5.0 mm (0.19685 in): exact width of 685ZZ and 624ZZ -> bearings press flush both sides!

SPACER_T = 0.0625                      # spacer thickness (1/16 in = 1.588 mm)
PIN_COVER_D = 0.375                    # crankpin cap OD (3/8 in = 9.53 mm, with 6.2 mm inner-ring boss)
PIN_COVER_T = 0.125                    # crankpin cap total thickness (1/8 in = 3.18 mm)

THETA0 = 0.0                           # crank angle modelled at (deg from +Z toward +X)
PHI0 = 45.0                            # piston eccentricity leads front crank by 45 deg

# ------------------------------------------------------------------ exact Y-stack (front; back mirrors about Y_MID = 0.750)
# Every bearing's inner ring is isolated with 1/16 in spacers (7.0 mm OD on 685ZZ, 6.2 mm OD on 624ZZ).
# Frame inner: Y = 0.000..1.500
Y_COVER = (-0.250, 0.000)              # cylinder covers (front); back = (1.500, 1.750)
Y_BRG_OUT = (-0.250, 0.000)            # bearing outer flange (flush with covers); back = (1.500, 1.750)
Y_BRG_IN = (0.000, 0.250)              # bearing inner boss (between legs); back = (1.250, 1.500)
Y_SPACER1 = (-0.3125, -0.250)          # inner 5 mm shaft spacer (cover/bearing to arm 685ZZ inner ring)
Y_ARM = (-0.3125 - ROD_T, -0.3125)     # arms (5.0 mm thick, flush 685ZZ bearings)
Y_SPACER2 = (Y_ARM[0] - SPACER_T, Y_ARM[0])         # outer 5 mm shaft spacer (arm 685ZZ to crank)
Y_CRANK = (Y_SPACER2[0] - CRANK_T, Y_SPACER2[0])    # cranks (0.375 thick) -> total 5 mm shaft span = 86.2 mm!
Y_PIN_SPACER = (Y_CRANK[0] - SPACER_T, Y_CRANK[0])  # 4 mm pin spacer (crank to rod 624ZZ inner ring)
Y_ROD = (Y_PIN_SPACER[0] - ROD_T, Y_PIN_SPACER[0])  # connecting rods (5.0 mm thick, flush 624ZZ bearings)
Y_PIN_COVER = (Y_ROD[0] - PIN_COVER_T, Y_ROD[0])    # brass crankpin caps (3 short 4 mm pins)

AXLE_Y0, AXLE_L = Y_CRANK[0], 2.0 * (Y_MID - Y_CRANK[0])            # 3.394 in (86.2 mm -> cut 86 mm 5 mm brass rod)
CRANK_SHAFT_Y0, CRANK_SHAFT_L = AXLE_Y0, AXLE_L                     # identical 86 mm 5 mm brass rod!

# Inside the frame (Y = 0.250..1.250, between the two crankshaft bearings):
Y_ECC_HUB = (0.625, 0.875)             # eccentric hub (0.250 thick, centred at Y_MID = 0.750)
Y_ECC_DISC = (0.875, 1.225)            # eccentric disc (0.350 thick, clears back bearing at 1.250 by 0.025)
Y_STRAP = (0.625, 0.875)               # flat straight strap (0.250 thick, centred in 0.375 frame slot)

# Behind the back connecting rod (Y = 2.706): coupling, flywheel bearing (2x 685ZZ), weighted flywheel + tyre
COUPLING_D, COUPLING_L = 2.500, 1.500
Y_COUPLING = (2.875, 4.375)            # 0.169 clear of back rod; 4 mm long pin penetrates 0.250 into drive socket
FLYWHEEL_BRG_W, FLYWHEEL_BRG_H = 1.250, 2.000
FLYWHEEL_BRG_BOSS_D = 0.750            # widened to 3/4 in (19.05 mm) for 4.0 mm wall around rear 685ZZ (11 mm OD)
Y_FLYWHEEL_BRG = (4.410, 5.450)        # 0.035 clear of coupling; sits on baseplate (ends at Y = 5.500)
Y_FLYWHEEL_BRG_BOSS = (5.450, 5.950)   # rear boss (0.500 long, houses rear 685ZZ)

# Weighted two-part flywheel (6.00 in OD x 0.750 rim width, 40 x 1/8 oz stick-on steel wheel weights + tyre)
FLYWHEEL_D = param("flywheel_d", 6.000, "flywheel outside diameter over tyre (2x 3.00)", unit="in")
FLYWHEEL_T = param("flywheel_t", 0.750, "flywheel rim width along Y (carries 13.24 mm wheel weight strip)", unit="in")
FLYWHEEL_HUB_D = param("flywheel_hub_d", 1.000, "flywheel hub diameter (2x 0.50)", unit="in")
FLYWHEEL_HUB_FRONT = 0.250             # hub projection in front of rim (matches Hedin)
Y_FLY_HUB0 = 5.975                     # 0.025 clear of bearing rear boss (5.950)
Y_FLY = (6.225, 6.975)                 # rim front (tyre lip front) to wheel back face
FLY_SHAFT_Y0 = Y_COUPLING[0]           # 2.875
FLY_SHAFT_L = Y_FLY[1] - FLY_SHAFT_Y0  # 4.100 (flush with flywheel back face)

# Stick-on 1/8 oz steel wheel weight strips (same bought strips as the other engines in this repo)
WEIGHT_W, WEIGHT_L, WEIGHT_T = 10.55, 13.24, 4.5    # mm: along strip, across strip, thick on tape
STRIP_PITCH = 256.0 / 24.0                          # mm per segment (24 segments per 256 mm strip)
WEIGHTS = param("weights", 40, "segments of 1/8 oz steel wheel weight strip round flywheel rim", unit="")
WEIGHT_G = 28.35 / 8.0                              # g per 1/8 oz segment

# ------------------------------------------------------------------ valve gear (true Hedin architecture at 2x)
ECC_D = param("ecc_d", 1.250, "eccentric disc diameter (2x 0.62)", unit="in")
ECC_HUB_D = param("ecc_hub_d", 1.000, "eccentric hub diameter (2x 0.499)", unit="in")
ECC_OFF = param("ecc_off", 0.21875, "eccentric offset: 7/32 in (exact 2x Hedin 0.109375)", unit="in")
ECC_LEAD = param("ecc_lead", 190.0, "eccentric phase ahead of front crank (deg; set by setscrew on assembly)", unit="")

STRAP_L = param("strap_l", 3.320, "eccentric strap centre distance (2x 1.660)", unit="in")
STRAP_RING_OD = 1.375                  # 2x 0.69
STRAP_W = 0.375                        # 2x 0.19
LINK_L = param("link_l", 0.640, "hanging fulcrum link centre distance (2x 0.320)", unit="in")
LINK_W = 0.375                         # 2x 0.19
LEVER_ARM_SPOOL = 0.750                # middle (link) to left (spool eye): 2x 0.375
LEVER_ARM_STRAP = 0.620                # middle (link) to right (strap): 2x 0.310
LEVER_SPAN = 1.180                     # spool eye to strap: 2x 0.590 (internal angle 118.62 deg)
LEVER_T = 0.125                        # each lever plate thickness (2x 0.06 -> 1/8 in)
LEVER_END_R = 0.1875                   # 3/16 in radius around 4 mm pivot holes

# Valve block (17): mounted on right face of frame_right (X = 1.250..2.250), centred at Y_MID = 0.750
VALVE_BLOCK_X0 = FRAME_W / 2.0         # 1.250
VALVE_BLOCK_W = 1.000                  # X width (2x 0.50)
VALVE_BLOCK_D = 1.250                  # Y depth (2x 0.625)
VALVE_BLOCK_H = 3.000                  # Z height (2x 1.50)
VALVE_BLOCK_Z0 = Z_CHAMBER_MID - VALVE_BLOCK_H / 2.0     # 4.940..7.940
Y_VALVE = (Y_MID - VALVE_BLOCK_D / 2.0, Y_MID + VALVE_BLOCK_D / 2.0)   # (0.125, 1.375)
SPOOL_X = VALVE_BLOCK_X0 + VALVE_BLOCK_W / 2.0           # 1.750
VALVE_BORE_D = param("valve_bore_d", 0.500, "spool valve bore in valve block (2x 0.250)", unit="in")

# Valve block ports (exact 2x Hedin):
# Cylinder ports (#42 -> 3/16 in) 1.000 apart, fed by vertical grooves connecting to frame ports (7.680, 5.180)
VALVE_PORT_UP = VALVE_BLOCK_Z0 + VALVE_BLOCK_H - 0.860   # 7.080 (2x 0.43 below top)
VALVE_PORT_IN = VALVE_PORT_UP - 0.500                    # 6.580 (intake midway between cylinder ports)
VALVE_PORT_DN = VALVE_PORT_UP - 1.000                    # 6.080 (2x 0.50 below upper port)
VALVE_EXH_UP = VALVE_PORT_IN + 0.870                     # 7.450 (2x 0.87 between exhausts)
VALVE_EXH_DN = VALVE_PORT_IN - 0.870                     # 5.710
VALVE_CYL_PORT_D = 0.1875                                # 3/16 in (2x #42)
VALVE_IN_PORT_D = 0.3125                                 # 5/16 in (larger than 1/4 in inlet; prints cleanly without support)
VALVE_EXH_PORT_D = 0.3125                                # 5/16 in (2x #21)

# Spool valve (18): 2.500 steel/printed rod + 0.500 clevis eye = 3.000 from top end to eye hole!
# Real Hedin profile measured from top end down:
#   0.000..0.240 upper land (0.240 = 2x 0.12)
#   0.240..0.860 intake neck (0.620 = 2x 0.31), dia 0.340 (45 deg transition at bottom for zero overhang)
#   0.860..1.120 middle land (0.260 = 2x 0.13)
#   1.120..1.740 exhaust flat (0.620 = 2x 0.31, facing front exhaust port -Y, 45 deg ramp at bottom)
#   1.740..2.500 lower guide skirt (0.760)
#   2.500..3.000 clevis eye (0.250 thick in Y, 0.375 wide in X, 4 mm pivot hole at 3.000 below top)
SPOOL_ROD_L = 2.500
SPOOL_EYE_DROP = 0.500
SPOOL_TOTAL_L = SPOOL_ROD_L + SPOOL_EYE_DROP             # 3.000
SPOOL_NECK_D = 0.340
SPOOL_LAND1 = (0.000, 0.240)
SPOOL_LAND2 = (0.860, 1.120)
SPOOL_FLAT_Z = (1.120, 1.740)

# Valve bracket (19): bolted to right face of valve block (X = 2.250), fork straddling Link (0.250 thick)
BRACKET_X0 = VALVE_BLOCK_X0 + VALVE_BLOCK_W              # 2.250
BRACKET_PROTRUDE = 0.375                                 # 2x 0.19
BRACKET_PIVOT_X = BRACKET_X0 + 0.180                     # 2.430 (2x 0.09 from block face)
BRACKET_PIVOT_Z_NOM = VALVE_BLOCK_Z0 - 0.320             # 4.620 nominal (slotted +-0.060 for adjustment)
BRACKET_SLOT_W = 0.270                                   # fork gap straddling 0.250 Link (0.010 per side)
BRACKET_FORK_W = 0.750                                   # total fork width along Y (2x 0.375)
Y_LEVER = ((Y_MID - 0.125 - 0.010 - LEVER_T, Y_MID - 0.125 - 0.010),
           (Y_MID + 0.125 + 0.010, Y_MID + 0.125 + 0.010 + LEVER_T))  # 0.010 clear each side of 0.250 strap/link/eye

# Pivot pins (24): 4 mm brass rod: 1 long (through bracket fork) + 3 short (through lever pair)
PIN_LEN_LONG = 0.750                   # 19.0 mm (spans 0.590 bracket fork)
PIN_LEN_SHORT = 0.625                  # 15.9 mm (spans 0.520 lever pair)

# Steam connection (25): bolted to right face of valve block at intake (X = 2.250, Z = 6.580)
# Carries the exact same M8 x 1.25 threaded socket and screw-in hose barb as the other models
# in this repo (steam-engine-opposed-piston, steam-engine-reversing-horizontal-cutaway, air-compressor)
# so a 5-6 mm neoprene air hose plugs straight in from the repo's air compressor!
STEAM_FLANGE_D = 1.250                 # along Y (matches valve block depth)
STEAM_FLANGE_H = 1.000                 # along Z
STEAM_FLANGE_T = 0.1875                # 3/16 in flange thickness
STEAM_BOSS_D = 0.625                   # 5/8 in (15.88 mm) boss OD around the M8x1.25 threaded socket
STEAM_BOSS_L = 0.375                   # 3/8 in (9.53 mm) boss projection
STEAM_BORE_D = 0.197                   # 5.0 mm air passage behind the M8x1.25 socket
THREAD_IN, THREAD_OUT, THREAD_LEN = "M8x1.25", (7.6, "M7.6x1.25"), 5.0
SOCKET_D, SOCKET_FLOOR = 6.8, 0.5
BARB_HEX, BARB_BORE, BARB_WALL, BARB_TURN = 10.0, 4.0, 0.8, -15.0
BARB_RIDGES = ((0.0, 2.75), (1.4, 2.75), (1.4, 3.6), (5.4, 2.75), (5.4, 3.6), (9.4, 2.75), (9.4, 3.6),
               (13.4, 2.75), (14.9, 2.4), (14.9, 2.0))

# Filled in by kin.py at import (bracket pivot Z within the +-0.060 slot so spool travel centres on the ports)
BRACKET_PIVOT = None


def _set_bracket_pivot(p):
    global BRACKET_PIVOT
    BRACKET_PIVOT = p


# ------------------------------------------------------------------ helper
def mirror_y(pair):
    """Mirror a front (y0, y1) interval about Y_MID = 0.750 to the back side."""
    return (2.0 * Y_MID - pair[1], 2.0 * Y_MID - pair[0])


COLOURS = {
    "brass": "#c9a227",      # frame, covers, baseplate, valve block, bearings, spacers: brass-coloured PLA
    "steel": "#d5d9dc",      # piston, cranks, rods, arms, strap, link, spool, eccentric: light-grey PLA / steel
    "iron": "#4a5158",       # Victorian cast-iron legs, coupling, flywheel bearing: dark grey PLA/PETG
    "red": "#c2261c",        # flywheel & tyre (matching the other engines in this repo)
    "clear": "#dce8f0",      # clear front cylinder cover to watch the eccentric piston
    "wood": "#7a5838",       # lower flat PLA sub-base (wood/walnut/dark PLA)
    "bearing": "#9aa4ae",    # chrome-steel shielded miniature ball bearings (685ZZ / 624ZZ)
}


def bearing_part(name, title, y0_mm, c_xz_mm, spec, label):
    """Build a hardware=True shielded ball bearing body along Y (at y0_mm .. y0_mm + width)."""
    bore, od, w = spec
    p = Part(name, title, "bearing", hardware=True)
    p.disc("XZ", y0_mm, c_xz_mm, od, w, "Bearing", hole=bore)
    p.write(None, "%s shielded ball bearing (%g x %g x %g mm)" % (label, bore, od, w))
