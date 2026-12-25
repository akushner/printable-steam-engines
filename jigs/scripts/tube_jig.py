"""A jig for cutting clear tube to length with a razor saw: the 30 mm tube that the air compressor and the
opposed piston engine both use.

The tube lies in a channel with a V floor, its end against a stop. A saw slot crosses the channel for each
length, so that the cut is square and the piece the right length. A screw in an arch beyond the slots keeps
the tube from turning. It presses on the tube through a small printed pad, because the tube under it is
not waste: pushed up to the stop for the next cut, it becomes part of the next piece. The saw's back comes
down on the top of the channel's sides, which stops the blade before it reaches the far wall of the tube,
and the tube is turned for the next cut.

The tube's size and the two lengths are read from the two models' own plans, so the jig follows them. Each
length is engraved beside its slot, and the tube's outside diameter on the other side of the channel."""
import json
import math
import os
import subprocess
import sys

import geo
from solidcraft import Part, param, r4

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def plan(model, *names, module="layout"):
    """Numbers from a model's plan, its scripts/layout.py, or from another of its modules. Each plan is read
    by a Python of its own: two cannot be loaded side by side, because both are called layout and both name
    their own fits. That Python runs in the model's scripts folder, which is how the model's own fits.json,
    if it has one, is found; the jigs' fits are kept from it."""
    scripts = os.path.join(ROOT, model, "scripts")
    # whatever the plan prints goes to the error stream, so that the answer is all there is to read
    # a number comes back as a float, and a tuple or list of them as a list
    code = ("import json, sys; out = sys.stdout; sys.stdout = sys.stderr; import %s as m\n"
            "def num(v): return [num(x) for x in v] if isinstance(v, (list, tuple)) else float(v)\n"
            "out.write(json.dumps([num(getattr(m, n)) for n in %r]))" % (module, list(names)))
    env = {k: v for k, v in os.environ.items() if k != "FITS"}
    env["PYTHONPATH"] = os.pathsep.join([os.path.join(ROOT, "lib"), scripts])
    r = subprocess.run([sys.executable, "-B", "-c", code], cwd=scripts, env=env, capture_output=True, text=True)
    try:
        if r.returncode != 0:
            raise ValueError(r.stderr[-800:])
        return json.loads(r.stdout)
    except ValueError as e:
        raise SystemExit("could not read %s from %s/scripts/%s.py:\n%s" % (", ".join(names), model, module, e))


TUBE_OD, TUBE_ID, PUMP_LEN = plan("air-compressor", "TUBE_OD", "TUBE_ID", "TUBE_LEN")
_OD, _ID, HALF_LEN = plan("steam-engine-opposed-piston", "TUBE_OD", "TUBE_ID", "TUBE_HALF")
assert (TUBE_OD, TUBE_ID) == (_OD, _ID), "the two models no longer use the same tube: one jig cannot hold both"
# The two cuts, from the stop: the opposed piston engine's two tube halves, and the air compressor's
# cylinder. The pump's documents give its tube's length to the whole millimetre, and so does the engraving.
SHORT, LONG = HALF_LEN, PUMP_LEN
SHORT_WORDS, LONG_WORDS, TUBE_WORDS = "%g mm" % SHORT, "%d" % round(LONG), "%g mm OD" % TUBE_OD
assert abs(round(LONG) - LONG) < 0.25, \
    "the whole number engraved at the longer slot is too far from the cut it marks: engrave the length itself"

J = (0.0, 0.0)                  # where it is modelled: the stop's face (x) and the tube's axis (y); underside z = 0
SLOT = param("jig_slot", 0.5, "the jig's saw slots: a razor saw's blade and a little")
TAP_M4 = param("jig_tap_d", 3.3, "hole for the jig's M4 screw: tap it, or let the screw cut its own thread")
BASE_T = 5.0                    # under the channel's floor
FLOOR_GAP = 1.5                 # the floor, below the tube's underside: the tube rests on the V's two faces only
WALL = 10.0                     # each side of the channel: the saw's guide, and room for the engraving
CLEAR = 0.6                     # the channel's sides, clear of the tube
ROOF_CLEAR = 1.0                # the arch's roof, clear of the tube
STOP_T = 4.0
ARCH = (14.5, 26.5)             # the arch that carries the screw: from, to (beyond the longer slot)
WASTE = ARCH[1] + 2.0           # length beyond the longer slot: holds the stock
TOP = 20.0                      # top of the channel's sides above the tube's axis: where the saw's back stops
ARCH_TOP = 31.0                 # top of the arch above the axis: an M4 x 20 through it reaches the tube
SLOT_FLOOR = -2.0               # bottom of the slots, from the axis: below where the deepest blade stops
BLADE_DEEP = 0.75 * 25.4        # the deepest razor saw it is made for: 3/4 in of blade below its back
BLADE_T = 0.010 * 25.4          # ... and its blade's thickness
FLANGE = (10.0, 5.0)            # each side, for wood screws: width, thickness
BOARD_HOLE, BOARD_SINK = 3.4, 6.2   # #4 flathead wood screws, as under the air compressor's base
SCREW = 20.0                    # the clamp screw's length, M4
# an M4 cap screw: its chamfered end, about as wide as the thread's core; one turn; and how far the README has
# it loosened to let the tube turn, which is half a turn
SCREW_TIP, SCREW_PITCH = 3.2, 0.7
LOOSEN = 0.5 * SCREW_PITCH
SQUARED = 5.0                   # the most that squaring the stock's end is taken to cut off
# The pad under the screw, a saddle on the tube: length along the tube, half its width, thickness over the
# tube's top, half the width of its flat top, and the mouth of the cone the screw's tip sits in. The cone
# comes to a point: printed flat top down, a flat floor in it would be a small roof.
PAD_L, PAD_HALF, PAD_T, PAD_FLAT, PAD_SEAT = 10.0, 7.0, 3.2, 3.5, 5.0
# The engraving, on top of the channel's sides: capital height of the lengths and of the tube's size, how deep,
# and how far the words stay from a slot (the saw's back comes down there).
WORDS_H, TUBE_H, ENGRAVE, WORDS_CLEAR = 6.0, 4.8, 0.6, 3.0

R_TUBE = TUBE_OD / 2
AXIS_Z = BASE_T + FLOOR_GAP + R_TUBE        # the tube's axis above the jig's underside
CUT_X = J[0] + LONG                         # the longer slot's face on the stop's side: where the pump's tube is cut
SCREW_X = CUT_X + float(SLOT) + (ARCH[0] + ARCH[1]) / 2
SEAT_DEPTH = 0.5 * PAD_SEAT                         # the cone in the pad's top, at 45 degrees
TIP_DOWN = 0.5 * (PAD_SEAT - SCREW_TIP)             # how far down in the cone the screw's end comes to rest
assert PAD_T - SEAT_DEPTH >= 0.6, "the cone leaves too little of the pad under its point: a thicker PAD_T"
assert PAD_FLAT - PAD_SEAT / 2 >= 0.8, "the cone's mouth is too wide for the pad's flat top: a wider PAD_FLAT"
# loosened to let the tube turn, the screw's end must still be well into the cone: it keeps the pad in its place
assert TIP_DOWN - LOOSEN >= 0.4, \
    "half a turn lifts the screw's end nearly out of the pad's cone: a wider PAD_SEAT (with a thicker PAD_T)"
ROOF = (R_TUBE + ROOF_CLEAR) * math.sqrt(2.0)       # the ridge of the arch's roof, above the axis
assert SCREW >= ARCH_TOP - (R_TUBE + PAD_T - TIP_DOWN) + 2.0, \
    "the clamp screw is too short to reach the pad through the arch: a longer SCREW, or a lower ARCH_TOP"
# the roof slopes at 45 degrees, and so do the pad's shoulders: the corner of the pad's flat top comes nearest
assert R_TUBE + PAD_T + PAD_FLAT + 0.5 < ROOF, "the pad does not fit under the arch's roof: a thinner PAD_T"
assert AXIS_Z + SLOT_FLOOR > BASE_T + 8.0, "the slots leave too little of the block under them: a higher SLOT_FLOOR"
assert LONG - SHORT - float(SLOT) >= 5.0, \
    "the two slots are too close for the wall between them to stand: this jig cannot cut both lengths"
# the saw's back, on the top of the channel's sides, stops the deepest blade above the slots' floor (and so
# short of the tube's far wall), and low enough to cut at least 0.5 mm through the near wall
assert SLOT_FLOOR < TOP - BLADE_DEEP < TUBE_ID / 2 - 0.5, "the deepest blade is not stopped where it should be: change TOP"
# with the blade against the side of its slot away from the stop, a piece comes out longer than the slot's
# distance from the stop by the slot's width less the blade's: the models allow half a millimetre
assert float(SLOT) - BLADE_T <= 0.5, \
    "the slots are so wide that a piece can come out more than 0.5 mm too long: a narrower jig_slot in fits.json"


def stock(pieces, length):
    """The length of tube to start with, to the next 5 mm, for so many pieces of one length. Squaring the
    end takes a little and a slot's width; each piece but the last takes its length and a slot's width; and
    for the last cut the tube still has to run right under the pad."""
    need = SQUARED + float(SLOT) + (pieces - 1) * (length + float(SLOT)) + SCREW_X + PAD_L / 2
    return 5 * math.ceil(need / 5.0)


STOCK_LONG, STOCK_SHORT = stock(1, LONG), stock(2, SHORT)   # for the pump's one piece, and for the engine's two halves

# The built-in font's letters, as wide as they are tall times these (a capital is 0.688 of the font's size)
WIDE = dict({c: 0.556 for c in "0123456789"}, **{" ": 0.278, ".": 0.278, "m": 0.833, "O": 0.778, "D": 0.722})


def words_width(words, height):
    """About how long engraved words are: enough to check that they fit where they are put."""
    return sum(WIDE.get(c, 0.7) for c in words) * height / 0.688


def tube_jig():
    p = Part("tube_jig", "Tube cutting jig", "grey")
    x0, yc = J
    zc = AXIS_Z
    apex = zc - R_TUBE * math.sqrt(2.0)         # where the V's two faces would meet, under the floor
    half = R_TUBE + CLEAR
    end = CUT_X + float(SLOT) + WASTE
    top = zc + TOP
    a0, a1 = CUT_X + float(SLOT) + ARCH[0], CUT_X + float(SLOT) + ARCH[1]      # the arch: from, to
    p.prism("XY", 0.0, geo.rect((x0 - STOP_T, yc - half - WALL), (end, yc + half + WALL), 0.0), top, "Block")
    # The engraving goes in first, while the block's top is still one plain face: the lengths on the near
    # side (-y), each beside its own slot, and the tube's size on the far side. All read from the near side.
    near, far = yc - half - WALL / 2, yc + half + WALL / 2
    edge = x0 - STOP_T + 1.0                    # the words stay this far from the block's end
    assert edge + words_width(TUBE_WORDS, TUBE_H) <= x0 + SHORT - WORDS_CLEAR, "the tube's size does not fit: a smaller TUBE_H"
    assert x0 + SHORT - WORDS_CLEAR - words_width(SHORT_WORDS, WORDS_H) >= edge, "the shorter length does not fit: a smaller WORDS_H"
    assert x0 + LONG + float(SLOT) + WORDS_CLEAR + words_width(LONG_WORDS, WORDS_H) <= a0 - 1.0, \
        "the longer length does not fit before the arch: a smaller WORDS_H, or the arch further off"
    p.raw("sketch.create", plane="XY", offset=top, name="Engraving sketch")
    p.raw("sketch.text", text=SHORT_WORDS, height=WORDS_H, align="right",
          at=[r4(x0 + SHORT - WORDS_CLEAR), r4(near - WORDS_H / 2)])
    p.raw("sketch.text", text=LONG_WORDS, height=WORDS_H, align="left",
          at=[r4(x0 + LONG + float(SLOT) + WORDS_CLEAR), r4(near - WORDS_H / 2)])
    p.raw("sketch.text", text=TUBE_WORDS, height=TUBE_H, align="left", at=[r4(edge), r4(far - TUBE_H / 2)])
    p.raw("sketch.finish")
    p.raw("solid.emboss", name="Engraving", sketch="Engraving sketch", depth=ENGRAVE, mode="deboss",
          face=[x0 + 5.0, near, top], targets=[p.title])
    p.prism("XY", 0.0, geo.rect((x0 - STOP_T, yc - half - WALL - FLANGE[0]), (end, yc + half + WALL + FLANGE[0]), 4.0),
            FLANGE[1], "Flange")
    # the channel: a V with a flat floor under it, straight sides, open above
    flat = BASE_T - apex                        # half the floor's width
    chan = geo.rounded([(yc - flat, BASE_T), (yc + flat, BASE_T), (yc + half, apex + half), (yc + half, top + 1.0),
                        (yc - half, top + 1.0), (yc - half, apex + half)], 0.0)
    p.cut("YZ", x0, chan, end - x0 + 1.0, "Channel")
    # the arch over the stock. Its roof inside slopes at 45 degrees, so that it prints without support
    roof = ROOF
    eaves = roof - half                         # where the roof meets the channel's sides
    p.prism("XY", zc + eaves, geo.rect((a0, yc - half - WALL), (a1, yc + half + WALL), 0.0), ARCH_TOP - eaves, "Arch")
    p.cut("YZ", a0 - 0.5, geo.rounded([(yc - half, zc + eaves - 0.01), (yc + half, zc + eaves - 0.01), (yc, zc + roof)], 0.0),
          a1 - a0 + 1.0, "Arch roof")
    p.hole("XY", zc + ARCH_TOP, (SCREW_X, yc), TAP_M4, ARCH_TOP - eaves, "Clamp screw", "negative")
    # the saw's slots, right across, each with a small bevel at its mouth
    across = 2 * (half + WALL + 1.0)
    for length, words in ((SHORT, SHORT_WORDS), (LONG, LONG_WORDS)):
        x = x0 + length
        p.cut("XZ", yc - across / 2, geo.rect((x, zc + SLOT_FLOOR), (x + float(SLOT), zc + ARCH_TOP + 1.0), 0.0),
              across, "Saw slot, %s" % words)
        p.cut("XZ", yc - across / 2,
              geo.rounded([(x - 0.4, top + 0.01), (x + float(SLOT) + 0.4, top + 0.01), (x + float(SLOT), top - 0.4),
                           (x, top - 0.4)], 0.0), across, "Slot mouth, %s" % words)
    holes = [(x, yc + s * (half + WALL + FLANGE[0] / 2)) for x in (x0 + 8.0, end - 12.0) for s in (-1, 1)]
    p.hole("XY", 0.0, holes, BOARD_HOLE, FLANGE[1], "Board screws")
    # 90 degrees, as under the air compressor's base: a 45 degree cone needs no support
    p.hole("XY", FLANGE[1], holes, BOARD_SINK, 0.5 * (BOARD_SINK - BOARD_HOLE), "Board screw countersinks", "negative",
           taper=-45.0)
    p.write((x0 + 10.0, yc, 0.0), "on its underside; no supports")


def pad():
    """The pad the screw presses on: a saddle that sits on the tube under the arch. Modelled where it works;
    printed with its flat top down, so that the curve that fits the tube faces up."""
    p = Part("tube_jig_pad", "Tube jig pad", "grey")
    x0, yc = J
    zc = AXIS_Z
    flat = zc + R_TUBE + PAD_T                  # its flat top
    low = zc + math.sqrt(R_TUBE ** 2 - PAD_HALF ** 2) - 0.5     # below where its edges meet the tube
    shoulder = flat - (PAD_HALF - PAD_FLAT)     # the top slopes at 45 degrees, as the arch's roof does
    outline = geo.rounded([(yc - PAD_HALF, low), (yc + PAD_HALF, low), (yc + PAD_HALF, shoulder), (yc + PAD_FLAT, flat),
                           (yc - PAD_FLAT, flat), (yc - PAD_HALF, shoulder)], 0.0)
    p.prism("YZ", SCREW_X - PAD_L / 2, outline, PAD_L, "Pad")
    p.hole("YZ", SCREW_X - PAD_L / 2, (yc, zc), TUBE_OD, PAD_L, "Saddle")
    p.hole("XY", flat, (SCREW_X, yc), PAD_SEAT, SEAT_DEPTH, "Screw seat", "negative", taper=-45.0)
    p.write((SCREW_X + PAD_L / 2 - 1.0, yc + PAD_FLAT - 0.5, flat), "flat top down; no supports")


def build():
    tube_jig()
    pad()
