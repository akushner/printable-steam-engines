"""The frame plate the motor bolts behind and the cylinder in front of, the base it stands on, its TPU
feet, and the gearmotor itself (bought: modelled so the clash check sees it)."""
from layout import *  # noqa: F401,F403

PLATE_X = 32.0                  # half the plate's width (wider for full-height side ribs outside the motor and screws)
FLANGE = (Y_FRAME[1], 38.0)     # the foot along the plate's bottom, behind it: y from, to
FLANGE_H = 7.0                  # thick enough for M3 x 12 engagement, still 2 mm clear below the motor gearbox
SIDE_WALL_T = 6.0               # full-height side ribs along the back outer edges of the plate
RIB_T = 6.0                     # horizontal cross-ribs and center spine on the back
RIB_BACK = 22.0                 # back face of the top of the side walls, the cross-ribs and the center spine
TOP_RIB_H = 5.0                 # top horizontal cap rib height (flush with HEAD[1], clear of head screws)
GEAR_C = (0.0, ZA - MOTOR_OFFSET)       # the gearbox's centre (x, z)
BASE_SCREWS = [(sx * 20.5, y) for y in (10.0, 32.0) for sx in (-1, 1)]     # (x, y) up into the flange (4 x M3 x 12)
BASE = ((-46.0, -52.0), (46.0, 76.0))   # the base's corners (x, y): 92 x 128 mm
BASE_CHAMFER = 2.0              # 45 degree chamfer around the top perimeter of the base
# Four countersunk holes at the corners to screw the base down to a wooden board, with #8 flathead wood
# screws. Each sits 10 mm inside the base's edges with clear vertical screwdriver access past the head,
# crank disc and motor.
BOARD_SCREWS = [(sx * 36.0, y) for y in (-42.0, 66.0) for sx in (-1, 1)]
BOARD_HOLE = 4.6                # #8 screw major diameter is 4.17 mm
BOARD_SINK = 9.2                # 90 degree countersink mouth: a #8 head (max 8.43 mm) sits flush
FEET = [(sx * 36.0, y) for y in (-28.0, 52.0) for sx in (-1, 1)]           # TPU foot pads inboard of the #8 corners
PEG_D = param("foot_peg_d", 5.0, "the holes the TPU feet's pegs press into")
PEG_OVER = 0.3                  # a foot's peg is this much wider than its hole: soft TPU, pressed in
HEAD_SCREW_Z = HEAD[0] + 3.0
FOOT_SCREW_Z = 0.5 * (FOOT[0] + Z_TUBE[0])
LOWER_RIB_Z = (58.0, 58.0 + RIB_T)     # horizontal cross-rib above the motor gearbox (top is 53.5)
MID_RIB_Z = (104.0, 104.0 + RIB_T)     # horizontal cross-rib between foot screws (88.6) and head screws (125.5)


def gearbox_axis():
    return {"origin": [GEAR_C[0], 0.0, GEAR_C[1]], "dir": [0.0, 1.0, 0.0]}


def frame():
    p = Part("frame", "Frame", "iron")
    y0, y1 = Y_FRAME
    outline = geo.rounded([(-PLATE_X, ZB), (PLATE_X, ZB), (PLATE_X, HEAD[1]), (-PLATE_X, HEAD[1])], 0.0)
    p.prism("XZ", y0, outline, FRAME_T, "Plate")
    p.prism("XY", ZB, geo.rect((-PLATE_X, FLANGE[0] - 0.01), (PLATE_X, FLANGE[1]), 0.0), FLANGE_H, "Flange")
    # Full-height tapered side walls on the back: deep at the base flange, tapering to RIB_BACK at the top.
    side_wall = geo.rounded([(FLANGE[0] - 0.01, ZB + FLANGE_H - 0.01), (FLANGE[1], ZB + FLANGE_H - 0.01),
                             (RIB_BACK, HEAD[1]), (FLANGE[0] - 0.01, HEAD[1])], 0.0)
    p.prism("YZ", PLATE_X - SIDE_WALL_T, side_wall, SIDE_WALL_T, "Right side wall")
    p.prism("YZ", -PLATE_X, side_wall, SIDE_WALL_T, "Left side wall")
    # Horizontal cross-ribs and a center vertical spine above the motor tie the side walls into a rigid
    # ribbed U-channel; everything extrudes in +Y from the flat front face, so it prints with zero supports.
    span_x = PLATE_X - SIDE_WALL_T + 0.01
    rib_depth = RIB_BACK - (y1 - 0.01)
    p.prism("XZ", y1 - 0.01, geo.rect((-span_x, LOWER_RIB_Z[0]), (span_x, LOWER_RIB_Z[1]), 0.0), rib_depth,
            "Lower cross rib")
    p.prism("XZ", y1 - 0.01, geo.rect((-span_x, MID_RIB_Z[0]), (span_x, MID_RIB_Z[1]), 0.0), rib_depth,
            "Middle cross rib")
    p.prism("XZ", y1 - 0.01, geo.rect((-span_x, HEAD[1] - TOP_RIB_H), (span_x, HEAD[1]), 0.0), rib_depth,
            "Top rib")
    p.prism("XZ", y1 - 0.01, geo.rect((-RIB_T / 2, LOWER_RIB_Z[0]), (RIB_T / 2, HEAD[1]), 0.0), rib_depth,
            "Center spine")
    # the motor: its boss through the plate, six screws round the gearbox's centre from the front
    p.hole("XZ", y0, (0.0, ZA), BOSS_D + 0.6, None, "Motor boss")
    p.hole("XZ", y0, geo.polar(GEAR_C, MOTOR_PCD / 2, 0.0), CLR, None, "Motor screw")
    p.pattern("Motor screw", 6, gearbox_axis(), "Motor screws")
    # The gearbox's own two screws, below its middle, may stand proud of its face: room for their heads.
    for a, nm in ((200.0, "Left"), (340.0, "Right")):
        p.cut("XZ", y1, geo.arc_band(GEAR_C, 13.0, 20.0, a - 12.0, a + 12.0), 1.2, "%s gearbox screw relief" % nm,
              "negative")
    p.hole("XZ", y0, [(sx * BLOCK_SCREW_X, z) for z in (HEAD_SCREW_Z, FOOT_SCREW_Z) for sx in (-1, 1)], CLR, None,
           "Head and foot screws")
    p.hole("XY", ZB, BASE_SCREWS, TAP, FLANGE_H, "Base screws")
    for k in range(6):
        x, z = geo.polar(GEAR_C, MOTOR_PCD / 2, 60.0 * k)
        fastener("frame", "motor", "M3 x 8", (x, y0, z), (0, -1, 0), washer=False)
    for z, what in ((HEAD_SCREW_Z, "head"), (FOOT_SCREW_Z, "foot")):
        for sx in (-1, 1):
            fastener("frame", what, "M3 x 12", (sx * BLOCK_SCREW_X, y1, z), (0, 1, 0), washer=False)
    p.write((-PLATE_X + 3.0, y0, 70.0), "on its front face; no supports")


def base():
    p = Part("base", "Base", "iron")
    p.prism("XY", 0.0, geo.rect(*BASE, 6.0), ZB, "Base")
    # Chamfer the exposed top perimeter at 45 degrees: prints upside-down on the bed with no supports.
    p.raw("solid.chamfer", edges=[[0.0, BASE[0][1], ZB]], distance=BASE_CHAMFER, tangent_chain=True,
          name="Top edge chamfer")
    p.hole("XY", 0.0, BASE_SCREWS, CLR, ZB, "Screws")
    p.hole("XY", 0.0, BASE_SCREWS, 6.5, 2.5, "Screw heads")
    p.hole("XY", 0.0, FEET, PEG_D, 3.0, "Feet")
    p.hole("XY", 0.0, BOARD_SCREWS, BOARD_HOLE, ZB, "Board screws")
    # 90 degrees, not the screw's 82: the base prints on its top, and a 45 degree cone needs no support
    p.hole("XY", ZB, BOARD_SCREWS, BOARD_SINK, 0.5 * (BOARD_SINK - BOARD_HOLE), "Board screw countersinks", "negative",
           taper=-45.0)
    for x, y in BASE_SCREWS:
        fastener("base", "frame", "M3 x 12", (x, y, 2.5), (0, 0, -1), washer=False)
    for x, y in BOARD_SCREWS:
        fastener("base", "board", "#8 x 1 in flathead wood screw", (x, y, ZB), (0, 0, 1), kind="flush")
    p.write((0.0, 0.0, ZB), "upside down, on its top; no supports")


def feet():
    for k, (x, y) in enumerate(FEET):
        name = "foot_pad" if k == 0 else "foot_pad_%d" % (k + 1)
        p = Part(name, "Foot" if k == 0 else "Foot %d" % (k + 1), "tpu")
        p.disc("XY", 0.0, (x, y), 12.0, 2.0, "Pad", "negative")
        p.disc("XY", 0.0, (x, y), PEG_D + PEG_OVER, 2.8, "Peg")
        if k == 0:
            p.write((x + 4.0, y, -2.0), "TPU, pad down")
        else:
            p.write(None, copy_of="foot_pad")


def motor():
    p = Part("motor", "Gearmotor", "motor", hardware=True)
    y1 = Y_MOTOR
    p.disc("XZ", y1, GEAR_C, GEAR_D, GEAR_L, "Gearbox")
    p.disc("XZ", y1 + GEAR_L, GEAR_C, BODY_D, BODY_L, "Motor")
    p.disc("XZ", y1, (0.0, ZA), BOSS_D, BOSS_H, "Boss", "negative")
    p.hole("XZ", y1, geo.polar(GEAR_C, MOTOR_PCD / 2, 0.0), 2.6, 5.0, "Screw hole")
    p.pattern("Screw hole", 6, gearbox_axis(), "Screw holes")
    p.write(None, "12 V 1000 rpm 37 mm gearmotor, eccentric 6 mm D shaft")
    # The shaft turns with the crank disc. Its flat faces the disc's set screw, at -X.
    s = Part("motor_shaft", "Motor shaft", "steel", hardware=True)
    tip = y1 - SHAFT_L
    s.prism("XZ", y1 - BOSS_H, geo.segment((0.0, ZA), SHAFT_D / 2, SHAFT_FLAT - SHAFT_D / 2, 180.0),
            SHAFT_L - BOSS_H, "Shaft", "negative")
    s.write(None, "")
    return tip


def build():
    frame()
    base()
    feet()
    motor()
