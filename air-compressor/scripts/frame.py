"""The frame plate the motor bolts behind and the cylinder in front of, the base it stands on, its TPU
feet, and the gearmotor itself (bought: modelled so the clash check sees it)."""
from layout import *  # noqa: F401,F403

PLATE_X = 25.0                  # half the plate's width
FLANGE = (Y_FRAME[1], 25.0)     # the foot along the plate's bottom, behind it: y from, to
FLANGE_H = 5.0
GUSSET_T = 4.0
GUSSET_TOP = 62.0               # where the gussets meet the plate
GEAR_C = (0.0, ZA - MOTOR_OFFSET)       # the gearbox's centre (x, z)
BASE_SCREWS = [(-17.0, 15.0), (17.0, 15.0), (0.0, 20.0)]     # (x, y) up into the flange
BASE = ((-40.0, -48.0), (40.0, 72.0))   # the base's corners (x, y)
FEET = [(sx * 32.0, y) for y in (-40.0, 64.0) for sx in (-1, 1)]
# Four countersunk holes to screw the base down to a board, with #4 flathead wood screws. Each has a
# clear way straight up for a long, thin screwdriver: the front pair are outside the crank disc and the
# cylinder, the back pair outside the motor.
BOARD_SCREWS = [(sx * 32.0, y) for y in (-28.0, 50.0) for sx in (-1, 1)]
BOARD_HOLE = 3.4                # the screw's shank, 2.8 mm, passes through
BOARD_SINK = 6.2                # the countersink's mouth: the head is 5.7 mm across
PEG_D = param("foot_peg_d", 5.0, "the holes the TPU feet's pegs press into")
PEG_OVER = 0.3                  # a foot's peg is this much wider than its hole: soft TPU, pressed in
HEAD_SCREW_Z = HEAD[0] + 3.0
FOOT_SCREW_Z = 0.5 * (FOOT[0] + Z_TUBE[0])
WINDOW = ((-10.0, FOOT[1] + 1.5), (10.0, HEAD[0] - 1.5))     # behind the tube, to see the piston from the back


def gearbox_axis():
    return {"origin": [GEAR_C[0], 0.0, GEAR_C[1]], "dir": [0.0, 1.0, 0.0]}


def frame():
    p = Part("frame", "Frame", "iron")
    y0, y1 = Y_FRAME
    outline = geo.rounded([(-PLATE_X, ZB), (PLATE_X, ZB), (PLATE_X, HEAD[1]), (-PLATE_X, HEAD[1])], [0.0, 0.0, 4.0, 4.0])
    p.prism("XZ", y0, outline, FRAME_T, "Plate")
    p.prism("XY", ZB, geo.rect((-PLATE_X, FLANGE[0] - 0.01), (PLATE_X, FLANGE[1]), 0.0), FLANGE_H, "Flange")
    gusset = geo.rounded([(FLANGE[0] - 0.01, ZB + FLANGE_H - 0.01), (FLANGE[1], ZB + FLANGE_H - 0.01),
                          (FLANGE[0] - 0.01, GUSSET_TOP)], 0.0)
    p.prism("YZ", PLATE_X - GUSSET_T, gusset, GUSSET_T, "Right gusset")
    p.prism("YZ", -PLATE_X, gusset, GUSSET_T, "Left gusset")
    # the motor: its boss through the plate, six screws round the gearbox's centre from the front
    p.hole("XZ", y0, (0.0, ZA), BOSS_D + 0.6, None, "Motor boss")
    p.hole("XZ", y0, geo.polar(GEAR_C, MOTOR_PCD / 2, 0.0), CLR, None, "Motor screw")
    p.pattern("Motor screw", 6, gearbox_axis(), "Motor screws")
    # The gearbox's own two screws, below its middle, may stand proud of its face: room for their heads.
    for a, nm in ((200.0, "Left"), (340.0, "Right")):
        p.cut("XZ", y1, geo.arc_band(GEAR_C, 13.0, 20.0, a - 12.0, a + 12.0), 1.2, "%s gearbox screw relief" % nm,
              "negative")
    p.cut("XZ", y0, geo.rect(*WINDOW, 3.0), None, "Window")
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
    p.hole("XY", 0.0, BASE_SCREWS, CLR, ZB, "Screws")
    p.hole("XY", 0.0, BASE_SCREWS, 6.5, 2.0, "Screw heads")
    p.hole("XY", 0.0, FEET, PEG_D, 3.0, "Feet")
    p.hole("XY", 0.0, BOARD_SCREWS, BOARD_HOLE, ZB, "Board screws")
    # 90 degrees, not the screw's 82: the base prints on its top, and a 45 degree cone needs no support
    p.hole("XY", ZB, BOARD_SCREWS, BOARD_SINK, 0.5 * (BOARD_SINK - BOARD_HOLE), "Board screw countersinks", "negative",
           taper=-45.0)
    for x, y in BASE_SCREWS:
        fastener("base", "frame", "M3 x 8", (x, y, 2.0), (0, 0, -1), washer=False)
    for x, y in BOARD_SCREWS:
        fastener("base", "board", "#4 x 3/4 in flathead wood screw", (x, y, ZB), (0, 0, 1), kind="flush")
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
