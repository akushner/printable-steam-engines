"""The build guide's steps: what each one adds, where it comes from, and what to do.

The steps and their numbers are those of "Putting it together" in the README. If one changes, change
the other.

Each step names the parts it adds, by their name in the assembly (a part, such as "crank_disc") or by a
body's name (a single screw, such as "M3 x 16, crank pin"), with the way each has to travel to go in:
the picture draws it pulled out that far, with an arrow showing the way. lib/guide_pictures.py says what
else a step can hold.

Directions are the model's: x runs across the pump from left to right as you face the crank disc, -y is
toward you (the front), z is up.
"""
import solidcraft as sc
from frame import GEAR_C, PEG_D, PEG_OVER
from layout import *  # noqa: F401,F403
from running_gear import CHEEK, EYES, NUT, NUT_SLOT_X, PIN_NUT_DEPTH, SET_SCREW, SET_Y
from tank import CAP_HOLE, NUT_H, STEM, T

# The tank's fitting: printed, but not part of the pump's assembly. The guide's pictures add it.
TANK = ["tank_manifold", "tank_gasket", "tank_nut", "sensor_barb", "tank_barb_in", "tank_barb_out"]

# --- sizes the words use: each worked out from the model, or checked against it --------------------------
PISTON_RING = "%g × %g" % (round(PISTON_GROOVE), ORING_CS)     # the piston's O-ring: inside diameter × thickness
HEAD_RING = "%g × %g" % (round(TUBE_OD), ORING_CS)             # the cylinder head's, round the tube
EYE_BIG, EYE_SMALL = 2 * EYES[0], 2 * EYES[1]                  # the rod's two eyes, across
# The wrist pin's thread in the plastic: the piston's far cheek and the raised ring on it. The screw goes
# right through both.
WRIST_THREAD = float(RING_H) + CHEEK

CAP_DRILL = "1/2 in"            # 12.7 mm: the hole in the bottle's cap, for the manifold's stem
assert STEM[0] < 12.7 <= CAP_HOLE + 0.5, "is 1/2 in still the drill for the manifold's stem?"
PEG_DRILL = "13/64 in"          # 5.16 mm: the holes in a board for the foot pads' pegs, a little under the pegs
assert 0.05 <= float(PEG_D) + PEG_OVER - 13 / 64 * 25.4 <= 0.4, "is 13/64 in still the drill for the foot pads' pegs?"

# How far the disc goes onto the shaft is set with a drill's shank between its hub and the frame. The
# 2 mm hex key would do, but it is needed for the set screw at the same moment.
GAUGE = ("5/64 in", 5 / 64 * 25.4)              # the drill, and its shank's diameter: 1.98 mm
GAUGE_MM = "%.0f mm" % GAUGE[1]                 # ... as the words give it
assert abs(GAUGE[1] - round(GAUGE[1])) < 0.05, "the words give the gauge's thickness as a whole number of mm"
BUTTON_R, BUTTON_H = sc.HEAD[0] / 2, sc.HEAD[1]         # an M3 button head: radius, height
assert BUTTON_H + 0.2 < GAUGE[1], "the gauge must hold the hub off the heads of the motor's screws"
assert -DISC_HUB - 0.3 <= GAUGE[1] <= -DISC_HUB, "the gauge no longer sets the disc where the model has it"
# Level with the shaft, the shank lies flat on the frame between the heads of the motor's screws
assert all(abs(z - ZA) > BUTTON_R + GAUGE[1] / 2 + 1.0
           for x, z in (geo.polar(GEAR_C, MOTOR_PCD / 2, 60.0 * k) for k in range(6))), \
    "a motor screw's head is in the gauge's way"


def v(*moves):
    """v("F", 30, "U", 10) -> the sum of 30 mm toward the front and 10 mm up."""
    d = {"F": (0, -1, 0), "B": (0, 1, 0), "U": (0, 0, 1), "D": (0, 0, -1), "L": (-1, 0, 0), "R": (1, 0, 0)}
    out = [0.0, 0.0, 0.0]
    for k, n in zip(moves[::2], moves[1::2]):
        out = [o + n * c for o, c in zip(out, d[k])]
    return out


STILL = [0.0, 0.0, 0.0]


def twin(name):
    """A part that is a second print of another, or a second one of a bought part, shares the first
    one's picture and name."""
    for first in ("foot_pad", "pin_washer"):
        if name.startswith(first + "_"):
            return first
    return {"tank_barb_in": "barb", "tank_barb_out": "barb", "bearing_small": "bearing_big"}.get(name, name)


# --- what the model does not hold: the O-rings, the nuts, the bottle's cap and the gauge ------------------
# They are drawn for the step that fits them, as shapes made on the spot. The later pictures leave them
# out: the nuts are inside the disc by then, and the O-rings inside the tube and the head.
RUBBER, METAL = "#2b2d30", "#8d98a3"
M3_NUT = (5.5, 2.4)             # an M3 nut: across its flats, thickness


def drawn(name, draw, box, **more):
    """A shape for a step's picture: draw(p) makes it with the part builder, where it belongs; box is
    the room it takes there."""
    p = Part("drawn", name, "steel")
    draw(p)
    return dict(name=name, commands=p.cmds, box=box, **more)


def o_ring(name, inside, z, **more):
    """An O-ring of the model's thickness (ORING_CS) round the cylinder's axis, its middle at height z,
    stretched or squeezed to an inside diameter."""
    r = inside / 2 + ORING_CS / 2
    return dict(name=name, color=RUBBER, box=([-r - 1, YC - r - 1, z - 1], [r + 1, YC + r + 1, z + 1]),
                commands=[{"command": "solid.torus", "params": {
                    "major": r4(r), "minor": ORING_CS / 2, "center": [0.0, r4(YC), r4(z)], "body_name": name,
                    "operation": "new_body"}}], **more)


def hexagon(c, turn=0.0):
    return geo.rounded([geo.polar(c, M3_NUT[0] / math.sqrt(3.0), turn + 60.0 * k) for k in range(6)], 0.0)


def pin_nut(**more):
    """The nut in the pocket in the back of the crank disc's web, behind the crank pin."""
    x, z = crank_pin()
    y = DISC_WEB - PIN_NUT_DEPTH + 0.05
    return drawn("Crank pin nut", lambda p: p.prism("XZ", y, hexagon((x, z), 30.0), M3_NUT[1], "Crank pin nut",
                                                    holes=[((x, z), 3.0)]),
                 ([x - 3.2, y, z - 3.2], [x + 3.2, y + M3_NUT[1], z + 3.2]), color=METAL, **more)


def set_nut(**more):
    """The nut in the slot in the crank disc's hub: its flats lie against the slot's sides, and its two
    lower flats rest on the slot's V-shaped floor, which is made for a nut as wide as the slot."""
    x = NUT_SLOT_X + 0.1
    y = SET_Y - (NUT[0] - M3_NUT[0]) / math.sqrt(3.0)
    return drawn("Set screw nut", lambda p: p.prism("YZ", x, hexagon((y, ZA)), M3_NUT[1], "Set screw nut",
                                                    holes=[((y, ZA), 3.0)]),
                 ([x, y - 3.2, ZA - 3.2], [x + M3_NUT[1], y + 3.2, ZA + 3.2]), color=METAL, **more)


# The bottle's own cap, with the hole drilled in its top: drawn cut in half, so that the nut inside it
# shows. A cap of about this size; it is not a part of the model.
CAP_R, CAP_H, CAP_WALL, CAP_TOP = 15.5, 15.0, 1.5, -1.5
# The model has the tank's nut at the end of the stem. Tightened, it sits up against the cap's underside:
# the guide's pictures draw it that much higher (guide_render.py moves it in the guide's own assembly).
NUT_UP = (CAP_TOP - CAP_WALL) - (NUT_H - STEM[2])


def cap(**more):
    x, y = T
    prof = [(CAP_HOLE / 2, CAP_TOP), (CAP_R, CAP_TOP), (CAP_R, CAP_TOP - CAP_H), (CAP_R - CAP_WALL, CAP_TOP - CAP_H),
            (CAP_R - CAP_WALL, CAP_TOP - CAP_WALL), (CAP_HOLE / 2, CAP_TOP - CAP_WALL)]
    return drawn("Bottle cap", lambda p: p.revolve("XZ", y, geo.rounded([(x + r, z) for r, z in prof], 0.0),
                                                   {"origin": [x, y, 0.0], "dir": [0.0, 0.0, 1.0]}, "Bottle cap",
                                                   angle=180.0),
                 ([x - CAP_R, y, CAP_TOP - CAP_H], [x + CAP_R, y + CAP_R, CAP_TOP]), **more)


PISTON_RING_Z = wrist_z() + PIN_DOWN - LAND - GROOVE_W / 2         # the middle of the piston's groove
HEAD_RING_Z = HEAD_GROOVE_Z - GROOVE_W / 2                         # ... and of the head's


def gauge(**more):
    """The drill's shank, flat on the frame's front face and level with the shaft, its end against the
    shaft's round side. It comes in from the right, as seen from the front: the crank pin's side, where the
    hub is whole. On the left the hub has the slot for the set screw's nut in it, and the hex key is at
    work there."""
    r = GAUGE[1] / 2
    return dict(name="Drill shank", base=[SHAFT_D / 2, -r - 0.02, ZA], axis=[1.0, 0.0, 0.0], radius=r,
                height=50.0, **more)


# --- the parts that go on together ----------------------------------------------------------------------
MOTOR_SCREWS = ["M3 x 8, motor"] + ["M3 x 8, motor %d" % k for k in range(2, 7)]
BASE_SCREWS = ["M3 x 8, frame", "M3 x 8, frame 2", "M3 x 8, frame 3"]
FOOT_SCREWS = ["M3 x 12, foot", "M3 x 12, foot 2"]
HEAD_SCREWS = ["M3 x 12, head", "M3 x 12, head 2"]
BOARD_SCREWS = ["#4 x 3/4 in flathead wood screw, board"] + ["#4 x 3/4 in flathead wood screw, board %d" % k
                                                              for k in range(2, 5)]
FEET = ["foot_pad", "foot_pad_2", "foot_pad_3", "foot_pad_4"]
COVER_SCREW_BODIES = ["M3 x 16, cover to head"] + ["M3 x 16, cover to head %d" % k for k in range(2, 5)]
SET_SCREW_BODY = "M3 x %g, set screw on the shaft's flat" % SET_SCREW
WRIST_PIN, CRANK_PIN = "M3 x 12, wrist pin", "M3 x 16, crank pin"
ROD = ["conrod", "bearing_big", "bearing_small"]
# what turns and slides, put together on the bench and then pushed onto the motor's shaft in one piece
GEAR = ROD + ["piston", WRIST_PIN, "crank_disc", SET_SCREW_BODY, "pin_washer", "pin_washer_2", CRANK_PIN]
PIN_X, PIN_Z = crank_pin()      # the crank pin's line, as the parts are modelled

# How far some parts are drawn pulled out, where an arrow given by hand has to follow
DISC_OUT, WASHER_OUT = 34, 13   # the crank pin's step: the disc, and the washer behind the rod
FOOT_UP = 58                    # the cylinder foot, above the piston

NUMBER = ["no", "one", "two", "three", "four", "five", "six"]


def size(bodies):
    """"M3 x 8, frame", or a list of such names -> "M3 × 8": the screws' size, as the words give it. The
    names are the model's, so the words follow a screw that changes there."""
    sizes = {b.split(",")[0].replace(" x ", " × ") for b in ([bodies] if isinstance(bodies, str) else bodies)}
    assert len(sizes) == 1, "screws of more than one size in one list: %s" % sorted(sizes)
    return sizes.pop()


def screws(bodies):
    """-> ("three", "M3 × 8"): how many, as a word, and their size."""
    return NUMBER[len(bodies)], size(bodies)


assert size(BOARD_SCREWS).startswith("#4 × 3/4 in"), "the board step's words give the wood screws as #4 × ¾ in"

BEHIND = "This picture looks at the pump from behind: the motor is nearest you."

STEPS = [
    # ---- the frame ----
    dict(id="base", title="Frame onto the base",
         new={"base": STILL, "frame": v("U", 36), **{s: v("D", 44) for s in BASE_SCREWS}, **{f: v("D", 13) for f in FEET}},
         # beside the frame's right edge, where the base does not hide it from below
         arrows=[([31, 2.5, ZB + 36], [31, 2.5, ZB + 6])],
         # from far enough round to the side for no foot pad to lie behind a screw or its arrow
         cam=dict(target=[0, 12, 28], yaw=-1.0, pitch=-0.3, distance=395),
         text=["This picture looks up at the <b>base</b> from below. Its top is the other side: the one with a "
               "cone-shaped hole near each corner.",
               "Stand the <b>frame</b> on the top, over the three small holes near the middle. They line up only one "
               "way round: with the frame's ledge, the thick strip along its bottom, toward the back of the pump, "
               "where the motor will go.",
               "Put in %s <b>%s</b> from below." % screws(BASE_SCREWS),
               "Press the %s <b>foot pads</b> into the holes nearest the base's corners, underneath: the ones that "
               "do not go through. Leave them off if the pump goes on a board." % NUMBER[len(FEET)]]),
    dict(id="board", title="Onto a board, if you like",
         new={s: v("U", 44) for s in BOARD_SCREWS},
         hide=FEET,
         cam=dict(target=[0, 12, 14], yaw=-1.25, pitch=0.7, distance=330),
         text=["To fix the pump to a board, do it now, while nothing is in the way. Drill a 1/16 in pilot hole "
               "(5/64 in for oak) through each of the base's %s cone-shaped holes, and drive in a "
               "<b>#4 × ¾ in</b> flathead wood screw." % NUMBER[len(BOARD_SCREWS)],
               "Under the board, stick-on rubber bumpers will do. To use the printed foot pads instead, drill %s "
               "%s holes, 3 mm deep, in the board's underside near its corners, for their pegs."
               % (NUMBER[len(FEET)], PEG_DRILL),
               "Later, with the pump built, a long thin screwdriver still reaches every screw straight down. For the "
               "front two its shank must be 6 in or longer, to keep the handle above the cylinder head."]),
    dict(id="motor", title="Motor onto the frame",
         new={"motor": v("B", 44), "motor_shaft": v("B", 44), **{s: v("F", 34) for s in MOTOR_SCREWS}},
         # beside the frame's right edge, level with the shaft: behind the frame the plate would hide it
         arrows=[([32, 47, ZA], [32, 8, ZA])],
         # from high enough for the six screws' arrows not to lie one on another
         cam=dict(target=[0, 14, 42], yaw=-1.0, pitch=0.42, distance=330),
         text=["Hold the motor with its body below its shaft, between the two side walls on the back of the frame. "
               "From behind, push the raised ring round its shaft into the big hole. The shaft comes through to "
               "the front.",
               "Turn the motor a little, until the %s threaded holes in its face line up with the %s holes round "
               "the big one." % (NUMBER[len(MOTOR_SCREWS)], NUMBER[len(MOTOR_SCREWS)]),
               "Put in %s <b>%s</b> from the front and tighten them well: the crank disc will cover them. The "
               "disc's hub, the thick middle round its hole for the shaft, turns close in front of the top two "
               "heads, so use button heads here and nothing taller." % screws(MOTOR_SCREWS)]),
    # ---- on the bench: what turns and slides ----
    dict(id="rod", title="A bearing into each eye of the rod", at="gear",
         new={"conrod": STILL, "bearing_big": v("F", 22), "bearing_small": v("F", 22)},
         cam=dict(target=[8, -26, 70], yaw=-0.75, pitch=0.2, distance=170),
         text=["Press a <b>623</b> bearing into each eye of the <b>connecting rod</b>, until it is level with the rod "
               "on both sides.",
               "The larger eye, %g mm across, is the big end: it goes on the crank pin. The smaller eye, %g mm "
               "across, goes into the piston." % (EYE_BIG, EYE_SMALL)]),
    dict(id="piston", title="Piston onto the rod", at="gear",
         new={"piston": v("U", 44), WRIST_PIN: v("U", 44, "F", 42)},
         via={WRIST_PIN: v("U", 44)},
         cam=dict(target=[4, -24, 100], yaw=-0.6, pitch=-0.45, distance=230),
         text=["This picture looks up into the <b>piston</b> from below. The two flat walls across it are its "
               "cheeks.",
               "Lower the piston over the rod's small end, so that the end goes up between the cheeks. It is a "
               "close fit there, between two small raised rings, one on each cheek round its hole: slide it on "
               "squarely.",
               "Put an <b>%s</b> in through the hole in the piston's side and through the bearing, and screw it "
               "into the far cheek. This screw is the wrist pin." % size(WRIST_PIN),
               "Turn it only until its head touches down, and stop: it has less than %d mm of thread in the plastic. "
               "Once the tube is on, this screw cannot be reached." % (math.floor(WRIST_THREAD) + 1)]),
    dict(id="setscrew", title="Set screw and its nut into the crank disc", at="disc",
         new={"crank_disc": STILL, SET_SCREW_BODY: v("L", 46)},
         via={SET_SCREW_BODY: v("L", 22)},
         tools=[set_nut(move=v("B", 26))],
         # from far enough round for the nut's arrow, which runs straight into the disc's back, to show
         cam=dict(target=[-8, 0, 42], yaw=2.35, pitch=0.55, distance=150),
         extra=[("M3 nut", 1)],
         text=["Turn the <b>crank disc</b> so that its hollow back faces you. Drop an <b>M3 nut</b> into the slot in "
               "the hub, beside the D-shaped hole for the shaft, and push it to the bottom. Not into the six-sided "
               "pocket: that one is for the crank pin's nut, in the next step.",
               "Lay an <b>M3 × %g</b> in the groove that runs across the disc's back from a notch in the rim to the hub, and "
               "turn it through the nut. Stop before its tip comes out into the D-shaped hole. The screw now keeps "
               "the nut in." % SET_SCREW,
               "If the screw will not catch the nut's thread, check that the nut is right at the bottom of its slot, "
               "with a flat against each side.",
               "Use this length: in a printed disc an M3 × 8 stopped about 1 mm short of the shaft's flat."]),
    dict(id="pin", title="The crank pin", at="gear",
         new={"crank_disc": v("B", DISC_OUT), SET_SCREW_BODY: v("B", DISC_OUT), "pin_washer_2": v("B", WASHER_OUT),
              "pin_washer": v("F", 15), CRANK_PIN: v("F", 58)},
         tools=[pin_nut(move=v("B", DISC_OUT + 32), via=v("B", DISC_OUT))],
         # the disc's own arrow would run from its middle, the hole for the shaft. What matters is that its
         # small hole goes onto the crank pin: an arrow along the pin's line says that
         no_arrow=["crank_disc", SET_SCREW_BODY],
         arrows=[([PIN_X, DISC_FRONT + DISC_OUT - 2, PIN_Z],
                  [PIN_X, Y_ROD[1] + float(RING_H) + FLANGE_T + WASHER_OUT + 2, PIN_Z])],
         cam=dict(target=[14, -10, 52], yaw=-1.15, pitch=0.2, distance=250),
         extra=[("M3 nut", 1)],
         text=["Onto an <b>%s</b> put a <b>pin washer</b>, its flat, wide side against the screw's head. Then "
               "the rod's big end. Then the second pin washer the other way round, so that the small raised collar "
               "of each washer faces the bearing." % size(CRANK_PIN),
               "Put the screw through the small hole in the disc's flat front, the one away from the middle.",
               "Press the second <b>M3 nut</b> into the six-sided pocket behind that hole and hold it there with a "
               "finger. Tighten the screw until its head touches down firmly, and stop. The two collars now grip "
               "the bearing's middle ring, the one round its hole, and the rod must still swing freely."]),
    # ---- onto the frame ----
    dict(id="gear_on", title="Crank disc onto the motor's shaft",
         new={p: v("F", 46) for p in GEAR},
         tools=[gauge()],
         # beside the disc's rim, on the drill's side, from in front of the disc to the frame: the disc slides
         # this way. On the shaft's line the disc itself would hide it
         arrows=[([42, -80, ZA], [42, -22, ZA])],
         cam=dict(target=[0, -18, 66], yaw=-0.6, pitch=0.4, distance=380),
         text=["Line up the flat in the disc's D-shaped hole with the flat on the motor's shaft, and push the disc a "
               "little way on. Turn it until the crank pin is to the right of the shaft, as in the picture.",
               "Lay the shank of a %s drill (drawn blue) flat against the frame and slide it in from the right, "
               "level with the shaft, until it touches the shaft. Push the disc on until its hub touches the drill, "
               "and no further: the drill, %s thick, keeps the hub clear of the heads of the motor's screws."
               % (GAUGE[0], GAUGE_MM),
               "Hold the disc against the drill with one hand, which holds the drill too. With the other, turn the "
               "set screw in through the notch in the rim, with the long arm of the hex key, until it touches the "
               "shaft's flat. Do not tighten it yet. Then pull the drill out."]),
    dict(id="foot", title="Cylinder foot onto the frame",
         new={"foot": v("U", FOOT_UP), **{s: v("B", 30) for s in FOOT_SCREWS}},
         # the foot's own arrow would run on down inside the piston, which stands in its way: this one stops
         # at the piston's top. The camera is far enough round for the frame not to hide it
         no_arrow=["foot"],
         arrows=[([0, YC, FOOT[0] + FOOT_UP - 3], [0, YC, wrist_z() + PIN_DOWN + 2])],
         cam=dict(target=[0, 0, 108], yaw=2.1, pitch=0.3, distance=320),
         text=[BEHIND,
               "Hold the <b>cylinder foot</b> with its wide round socket up and the two small holes in its back "
               "toward the frame. Lower it over the piston until its two holes meet the lower pair of small holes in "
               "the frame, below the window.",
               "Put in %s <b>%s</b> from behind." % screws(FOOT_SCREWS),
               "The foot has to go on now: once the tube is on the piston, it cannot pass."]),
    dict(id="tube", title="Tube over the piston",
         # the tube is drawn high enough for its arrow, which stops at the O-ring drawn in its way, to show
         new={"tube": v("U", 82)},
         tools=[o_ring("O-ring " + PISTON_RING.replace("×", "x"), PISTON_GROOVE, PISTON_RING_Z, move=v("U", 28))],
         cam=dict(target=[0, -14, 132], yaw=-0.55, pitch=0.25, distance=380),
         extra=[("O-ring " + PISTON_RING, 1), ("Silicone grease", "a smear")],
         text=["Turn the disc until the piston is as high as it goes (the picture shows it half-way up). Stretch "
               "the <b>%s O-ring</b> over the top of the piston into its groove, and grease it. Grease the inside "
               "of the <b>tube</b> too." % PISTON_RING,
               "Lower the tube over the piston, its bevelled end up. Ease the O-ring into the tube's end with a "
               "fingernail and a little twist, and push the tube down into the cylinder foot's socket until it stops."]),
    # ---- the head and its valves ----
    dict(id="head", title="Cylinder head onto the tube",
         new={"head": v("U", 50), **{s: v("B", 30) for s in HEAD_SCREWS}},
         tools=[o_ring("O-ring " + HEAD_RING.replace("×", "x"), TUBE_OD, HEAD_RING_Z, move=v("U", 24), via=v("U", 50))],
         # the head's own arrow would meet the O-ring's head on, on the cylinder's line: the one beside it stays
         no_arrow=["head"],
         arrows=[([27, YC, HEAD[0] + 46], [27, YC, HEAD[0] + 8])],
         cam=dict(target=[0, 2, 140], yaw=2.5, pitch=0.3, distance=300),
         extra=[("O-ring " + HEAD_RING, 1), ("Silicone grease", "a smear")],
         text=[BEHIND,
               "Press the <b>%s O-ring</b> into the groove inside the round socket of the <b>cylinder head</b>, and "
               "grease it." % HEAD_RING,
               "Hold the cylinder head with the socket down and the two small holes in its back toward the frame. "
               "Push it down over the top of the tube, with a firm push, until its holes meet the frame's upper "
               "pair.",
               "Put in %s <b>%s</b> from behind." % screws(HEAD_SCREWS)]),
    dict(id="sheet", title="Valve sheet onto the cylinder head",
         # drawn high, and seen from low enough, for the arrow under its middle to show
         new={"valve_sheet": v("U", 42)},
         cam=dict(target=[0, -16, 152], yaw=-0.5, pitch=0.7, distance=250),
         text=["Each of the <b>valve sheet</b>'s two tongues is cut free on three sides. The side left uncut is its "
               "root. Lay the sheet on the cylinder head with both roots toward the front of the pump.",
               "The four holes fit either way round, so go by the tongues and not by the holes."]),
    dict(id="head_cover", title="Head cover onto the valve sheet",
         # the cover is drawn high enough for the arrow under its middle to show
         new={"head_cover": v("U", 36), **{s: v("U", 80) for s in COVER_SCREW_BODIES}},
         cam=dict(target=[0, -16, 172], yaw=-0.2, pitch=0.45, distance=310),
         text=["Set the <b>head cover</b> on the sheet with its four screw recesses up and its threaded hole on the "
               "right, as you face the front of the pump.",
               "It fits the other way round too, but then the pump does not work. The right way round, its front "
               "and back edges are level with the cylinder head's.",
               "Put in %s <b>%s</b>, one in each corner recess. Tighten them evenly, a little at a time, and not "
               "hard: the sheet is the gasket." % screws(COVER_SCREW_BODIES)]),
    dict(id="barb", title="Hose barb into the head cover",
         new={"barb": v("U", 46)},
         cam=dict(target=[0, -16, 164], yaw=-0.5, pitch=0.4, distance=250),
         extra=[("PTFE tape", "a turn")],
         text=["Wrap a turn of <b>PTFE tape</b> round the thread of a <b>hose barb</b> and screw it into the head "
               "cover: by hand, or gently with a %g mm spanner on its hexagon. Stop when it is firm: the thread is "
               "plastic." % BARB_HEX]),
    dict(id="turn", title="Turn it by hand, and tighten the set screw", pale=False,
         new={},
         cam=dict(target=[0, 8, 82], yaw=0.75, pitch=0.25, distance=400),
         text=["Turn the disc by hand through a few turns. The piston should slide the whole way up and down with "
               "no tight place, and you should feel air come out of the barb as it rises.",
               "If it is stiff, loosen the set screw a turn and turn the disc a few times more. The disc can then "
               "slide along the shaft to where the rod runs straight.",
               "Try the drill from step {step_gear_on} once more: its shank should still slide in between the hub "
               "and the frame. If it does not, set the disc again as in that step.",
               "If setting it with the drill makes the disc stiff again, loosen the set screw and turn the disc until "
               "it runs freely, as before. Then turn it once round slowly: it must not touch the heads of the "
               "motor's screws behind it.",
               "Now tighten the set screw through the notch in the rim: firmly, not hard."]),
    # ---- the tank ----
    dict(id="tank", title="The fitting into the bottle's cap", at="tank",
         new={"tank_manifold": v("U", 52), "tank_gasket": v("U", 14), "tank_nut": v("D", 28)},
         tools=[cap()],
         cam=dict(target=[T[0], T[1], 6], yaw=-0.5, pitch=0.25, distance=220),
         text=["Drill a %s hole in the middle of the bottle's cap. Start with a small drill and work up to it: "
               "the cap is thin." % CAP_DRILL,
               "Lay the <b>tank gasket</b> on the cap. Push the threaded stem of the <b>tank manifold</b> down "
               "through the gasket and the cap.",
               "Screw the <b>tank nut</b> onto the stem from inside the cap, and tighten it by hand."]),
    dict(id="tank_barbs", title="Three barbs into the tank manifold", at="tank",
         new={"tank_barb_in": v("U", 44), "tank_barb_out": v("U", 44), "sensor_barb": v("U", 44)},
         tools=[cap()],
         cam=dict(target=[T[0], T[1], 18], yaw=-1.0, pitch=0.7, distance=210),
         extra=[("PTFE tape", "a turn each")],
         text=["Screw the two <b>hose barbs</b> and the small <b>sensor barb</b> into the tank manifold, each with a "
               "turn of PTFE tape. The three holes are the same: any barb goes in any of them. Do it by hand: "
               "there is no room between the barbs for a spanner. If one needs more, the tips of needle-nose pliers "
               "may reach its hexagon (not tried). Stop when it is firm: the thread is plastic.",
               "Screw the cap onto the bottle."]),
]

_ids = [_step["id"] for _step in STEPS]
assert _ids.index("pin") == _ids.index("setscrew") + 1, "the set screw's step calls the crank pin's the next step"

# The screws down into a board are for step 2 only. The later pictures leave them out: the pump may
# just as well stand on its feet.
for _step in STEPS[2:]:
    if _step.get("at", "engine") == "engine":
        _step["hide"] = list(_step.get("hide", ())) + BOARD_SCREWS
