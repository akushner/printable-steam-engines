"""Templates for cutting the air compressor's valve sheet and tank gasket from rubber sheet: printed stand-ins
for the paper templates in its build guide.

The valve sheet's template is the sheet itself, 2 mm thick. The knife runs round its edge for the outline,
and down a slot for each tongue's U. The slots follow the middle of the printed sheet's slits, as the paper
template's red lines do, and each ends in a small round hole where the paper template has a stop hole: mark
them through it, and punch them if you can. The four screw holes are marked through it as well. The tank
gasket's template is a ring: the knife goes round its outside, and round its hole with the point.

All the sizes are read from the air compressor's own plan, so the templates follow it. Each is engraved with
what it cuts, and the valve sheet's with the edge that goes to the front of the pump: the tongues' roots."""
import geo
from solidcraft import Part, param, r4
from tube_jig import plan

BLOCK_X, BLOCK_Y, YC, CLR, COVER_SCREWS = plan("air-compressor", "BLOCK_X", "BLOCK_Y", "YC", "CLR", "COVER_SCREWS")
PORT_X, (HALF, ROOT, TIP), SLIT = plan("air-compressor", "PORT_X", "TONGUE", "SLIT")
STOP_HOLE, GASKET_D = plan("air-compressor", "STOP_HOLE", "GASKET_D", module="guide")
(CAP_HOLE,) = plan("air-compressor", "CAP_HOLE", module="tank")

T = 2.0                         # thick enough to stay flat under a hand, thin enough for a knife's point to reach through
KNIFE = param("jig_knife_slot", 1.0, "the gasket templates' slots: a craft knife's blade runs down them")
CORNER = 3.0                    # the sheet's corners, as the head's and the cover's
# The engraving: capital height, how deep
WORDS_H, RING_WORDS_H, ENGRAVE = 3.5, 2.5, 0.6
RING_AT = (BLOCK_X + 30.0, YC)  # where the ring is modelled, off to the side

BACK, FRONT = BLOCK_Y
# the knife's lines down the middle of the printed sheet's slits: the U's two sides, its tip, its root
SIDES = [(xc - HALF - SLIT / 2, xc + HALF + SLIT / 2) for xc in (-PORT_X, PORT_X)]
TIP_Y, ROOT_Y = YC + TIP + SLIT / 2, YC + ROOT
assert STOP_HOLE >= float(KNIFE) + 0.3, "a stop hole no wider than the slot it ends: a smaller jig_knife_slot"
assert SIDES[1][0] - SIDES[0][1] >= float(KNIFE) + 2.0, "the two slots are too close for the strip between them"

# The built-in font's capitals, as wide as they are tall times these (a capital is 0.688 of the font's size)
WIDE = {"A": 0.667, "E": 0.667, "F": 0.611, "G": 0.778, "H": 0.722, "K": 0.667, "L": 0.556, "N": 0.722,
        "O": 0.778, "R": 0.722, "S": 0.667, "T": 0.611, "V": 0.667}


def words_width(words, height):
    return sum(WIDE.get(c, 0.75) for c in words) * height / 0.688


def clear_of_screws(cx, cy, words, height):
    """True when engraved words centred here stay 1 mm clear of the screw holes."""
    w = words_width(words, height) / 2
    return all(abs(sx - cx) > w + CLR / 2 + 1.0 or abs(sy - cy) > height / 2 + CLR / 2 + 1.0 for sx, sy in COVER_SCREWS)


def engrave(p, top, lines, face):
    """Words centred on (x, y), each (words, height, x, y), sunk into the top face."""
    p.raw("sketch.create", plane="XY", offset=top, name="Engraving sketch")
    for words, h, x, y in lines:
        p.raw("sketch.text", text=words, height=h, align="center", at=[r4(x), r4(y - h / 2)])
    p.raw("sketch.finish")
    p.raw("solid.emboss", name="Engraving", sketch="Engraving sketch", depth=ENGRAVE, mode="deboss",
          face=list(face) + [top], targets=[p.title])


def u_slot(a, b):
    """The slot round one tongue, KNIFE wide, open at the root."""
    k = float(KNIFE) / 2
    return geo.rounded([(a - k, ROOT_Y), (a - k, TIP_Y + k), (b + k, TIP_Y + k), (b + k, ROOT_Y),
                        (b - k, ROOT_Y), (b - k, TIP_Y - k), (a + k, TIP_Y - k), (a + k, ROOT_Y)], 0.0)


def valve_sheet_template():
    p = Part("valve_sheet_template", "Valve sheet template", "grey")
    p.prism("XY", 0.0, geo.rect((-BLOCK_X, FRONT), (BLOCK_X, BACK), CORNER), T, "Sheet",
            holes=[(s, CLR) for s in COVER_SCREWS])
    # The words go in while the top is still one plain face: what it cuts in the strip behind the tongues' tips,
    # and FRONT in the strip in front of their roots.
    behind = (BACK + TIP_Y + float(KNIFE) / 2) / 2
    gap = WORDS_H * 1.4
    front = (FRONT + ROOT_Y - STOP_HOLE / 2) / 2
    lines = [("VALVE", WORDS_H, 0.0, behind + gap / 2), ("SHEET", WORDS_H, 0.0, behind - gap / 2),
             ("FRONT", WORDS_H, 0.0, front)]
    assert BACK - (behind + gap / 2 + WORDS_H / 2) >= 1.5, "the words run off the back edge: a smaller WORDS_H"
    assert behind - gap / 2 - WORDS_H / 2 - (TIP_Y + float(KNIFE) / 2) >= 1.0, "the words reach the slots: a smaller WORDS_H"
    assert ROOT_Y - STOP_HOLE / 2 - (front + WORDS_H / 2) >= 1.0, "FRONT reaches the stop holes: a smaller WORDS_H"
    assert all(clear_of_screws(x, y, w, h) for w, h, x, y in lines), "the words reach a screw hole: a smaller WORDS_H"
    engrave(p, T, lines, (0.0, front - WORDS_H))
    p.cut("XY", 0.0, [u_slot(a, b) for a, b in SIDES], T, "Tongue slots")
    p.hole("XY", 0.0, [(x, ROOT_Y) for ab in SIDES for x in ab], STOP_HOLE, T, "Stop holes")
    p.write((0.0, front - WORDS_H, 0.0), "flat, engraving up; no supports")


def tank_gasket_template():
    p = Part("tank_gasket_template", "Tank gasket template", "grey")
    cx, cy = RING_AT
    p.disc("XY", 0.0, RING_AT, GASKET_D, T, "Ring", hole=CAP_HOLE)
    mid = (GASKET_D + CAP_HOLE) / 4             # the middle of the ring's band
    lines = [("TANK", RING_WORDS_H, cx, cy + mid), ("GASKET", RING_WORDS_H, cx, cy - mid)]
    for words, h, x, y in lines:
        far = abs(y - cy) + h / 2               # the words' corners furthest out
        assert (words_width(words, h) / 2) ** 2 + far ** 2 <= (GASKET_D / 2 - 0.8) ** 2, \
            "%s runs off the ring: a smaller RING_WORDS_H" % words
        assert abs(y - cy) - h / 2 >= CAP_HOLE / 2 + 0.8, "%s reaches the hole: a smaller RING_WORDS_H" % words
    engrave(p, T, lines, (cx + mid, cy))
    p.write((cx + mid, cy, 0.0), "flat, engraving up; no supports")


def build():
    valve_sheet_template()
    tank_gasket_template()
