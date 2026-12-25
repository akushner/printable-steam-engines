"""The base, the two bearing pedestals that carry the crankshaft, and the frame from cylinder to crank."""
import json
import os
import subprocess
import sys
import tempfile

import gov_kin
from crank import FLY_R
from solidcraft import WASHER
from layout import *  # noqa: F401,F403

BASE_TOP = ((-220.0, -21.0), (28.0, 38.0))     # top face, (x, y) corners
BASE_TAPER = 16.7                               # degrees: 9 mm inset over 30 mm
BASE_CORNER_R = 3.0                             # the top's corners; the sides' taper makes them 12 at the bottom
# A lug at each bottom corner, to screw the base down to a board, as a cast bed is bolted down. It stays
# between the lines where the corner's curve meets the flat sides: the corner sweeps out on a concave
# curve into a 45 degree slope, which runs down to a short upright edge at the foot. The base prints
# upside down, and nothing slopes flatter than 45 degrees, so no support is needed, where a flat lug
# standing out would be a roof. A #4 flathead wood screw's head sits in a short round recess in the
# slope, on a 45 degree seat (the screw's own 82 is too flat to print).
LUG_REACH = 7.0                 # past the base's bottom edge: any more and the base won't lie across the A1's bed
LUG_EDGE = 4.76                 # the upright edge round its foot, 3/16 in: 4.8 mm under the screw's head
LUG_SWEEP_R = 16.0              # the corner sweeping out into the slope
LUG_EDGE_R = 1.5                # the round along the top of the upright edge
LUG_END_R = 1.0                 # the round along each end's outer edge: no more than the one above will allow
LUG_STRIP_TRIES = (0.0, -3.0, -1.0, -2.0, -4.0, -0.5, -1.5, -2.5, -3.5)    # mm, from the base's top skin
LUG_SCREW_R = 14.5              # the screw from the corner curve's centre, 2.5 past the bottom edge
LUG_HOLE, LUG_SINK = 3.4, 6.2   # the screw's shank (2.8) passes through; its head (5.7) sits in the recess
# The flywheel's lower part turns in a slot through the base, between the two pedestals. Under the top,
# a wall each side of the slot runs down to the base's bottom, and a V shaped floor joins them there. A
# slot open underneath was a tuning fork: printed, its sides pulled in by over a millimetre as the
# plastic cooled, and the wheel rubbed. Anything that falls in lies in the V, well below the wheel.
SLOT_CLEAR = 5.0                                # all round the wheel's rim, through the base's top
SLOT_WALL = 1.6                                 # the walls either side of it, under the base's top
SLOT_FLOOR = 1.6                                # the floor's thickness at the bottom of the V
SLOT_Y = (PED_Y[0][1] + 0.85, PED_Y[1][0])      # 1.65 in front of the wheel; the rear pedestal's face, 1.0 behind
# Each pedestal stands on the flat top and is held by two screws from below, this far either side of
# the shaft's line. The screws don't set it straight: they go in loosely, the shaft through both
# bearings lines the pedestals up, and then they are tightened.
PED_SCREW_X = 5.5
X_FLANGE = (-162.0, -158.0)
# The frame is screwed to an arm of the front pedestal here (x, height above the axis), on its spine. Without
# it the frame only hung on the pedestal's boss and was a 160 mm cantilever off the cylinder, free to swing
# toward the viewer, taking the motion bracket and the expansion link with it. The screw is far enough out
# that its head and washer miss the crank web turning in front of the frame.
FRAME_LUG = (-26.5, 5.0)
FRAME_LUG_R = 4.5               # the arm's round end, about the screw
assert math.hypot(*FRAME_LUG) - 3.5 > 22.0 + 1.0, "the frame screw's washer would meet the crank web"
X_GUIDE_END = -81.5             # free end of the lower guide bar
QUAD_R = (31.0, 37.0)


# ======================================================================= base
def base():
    p = Part("base", "Base", "iron")
    (x0, y0), (x1, y1) = BASE_TOP
    p.prism("XY", ZB, geo.rect((x0, y0), (x1, y1), BASE_CORNER_R), ZB, "Plinth", "negative",
            extra={"taper": BASE_TAPER})
    lugs(p)
    # hollow underside in three bays, leaving two cross ribs
    wall = 2.6
    drop = BASE_SKIN
    grow = drop * math.tan(math.radians(BASE_TAPER))
    inset = wall / math.cos(math.radians(BASE_TAPER)) - grow
    ix0, ix1, iy0, iy1 = x0 + inset, x1 - inset, y0 + inset, y1 - inset
    bays = [(ix0, -156.0), (-148.0, -27.0), (-19.0, ix1)]      # 8 mm ribs, drafted to a point
    for i, (a, b) in enumerate(bays):
        p.cut("XY", ZB - drop, geo.rect((a, iy0), (b, iy1), 2.0), ZB - drop, "Underside bay %d" % (i + 1),
              "negative", extra={"taper": BASE_TAPER})
    # bosses under the top for the screws
    under = ZB - drop
    for i, (ya, yb) in enumerate(PED_Y):
        p.prism("XY", under, geo.rect((-10, ya - 2), (10, yb + 2), 2.0), 4.0, "Pedestal pad %d" % i, "negative")
    # bosses on the back edge, behind the oblong well, for the governor stand's two screws
    gov = list(gov_kin.STAND_SCREWS)
    for i, c in enumerate(gov):
        p.disc("XY", under, c, 7.0, 8.0, "Governor stand boss %d" % (i + 1), "negative")
    # openings in the top
    p.cut("XY", ZB, geo.bar([(-113.0, 9.0), (-47.0, 9.0)], 30.0), None, "Oblong well", "negative")
    p.cut("XY", ZB, geo.rect((-205.0, -9.0), (-179.0, 27.0), 2.5), None, "Opening under the cylinder", "negative")
    # The pedestals' screws. There are no pockets for the pedestals to sit in: the base prints upside
    # down, and a pocket's floor would be a roof hanging over the bed. With the wheel in the front
    # bearing, the rear pedestal arrives from behind, sliding along the shaft, over the flat top.
    for i, (ya, yb) in enumerate(PED_Y):
        p.hole("XY", ZB, [(sx, 0.5 * (ya + yb)) for sx in (-PED_SCREW_X, PED_SCREW_X)], CLR, None,
               "Pedestal screws %d" % i, "negative")
    p.hole("XY", ZB, [(fx, fy) for fx in FOOT_X for fy in LEG_Y], CLR, BASE_SKIN, "Leg screws", "negative")
    p.hole("XY", ZB, gov, TAP, BASE_SKIN + 8.0, "Governor stand screws", "negative")
    # Through the top the slot ends square, where the wheel's clearance circle meets the top: a curved end
    # would leave a thin edge of the top hanging over the gap when the base prints upside down.
    end = -math.sqrt((FLY_R + SLOT_CLEAR) ** 2 - (ZA - ZB) ** 2)
    under = ZB - BASE_SKIN
    p.cut("XZ", SLOT_Y[0], geo.rect((end, under - 0.5), (x1 + 12.0, ZB + 1.0), 0.0), SLOT_Y[1] - SLOT_Y[0],
          "Flywheel slot")
    # Under the slot the cross rib and the end wall are cut away, so the slot comes out through the end
    # above the floor: a belt's lower run from the wheel passes out there.
    open_x = -FLY_R - SLOT_CLEAR + 25.0                 # just short of the cross rib between the last two bays
    p.cut("XZ", SLOT_Y[0], geo.rect((open_x, -1.0), (x1 + 12.0, ZB + 1.0), 0.0), SLOT_Y[1] - SLOT_Y[0],
          "Open under the slot")
    # Each wall hangs from the top to the base's bottom and runs into its sloping end. The rear one has a
    # gap, from the bottom up to the top, for the rear pedestal's screws and the key that turns them; it
    # is open at the bottom, so nothing hangs over it when the base prints.
    slope = math.tan(math.radians(BASE_TAPER))
    end_x = lambda z: x1 + (ZB - z) * slope - 1.0         # noqa: E731  just inside the end's outer face

    def wall(x_start, window=None):
        bottom = [(x_start, 0.0)]
        if window:
            bottom += [(-window[0], 0.0), (-window[0], window[1]), (window[0], window[1]), (window[0], 0.0)]
        return geo.rounded([(x_start, under)] + bottom + [(end_x(0.0), 0.0), (end_x(under), under)], 0.0)

    p.prism("XZ", SLOT_Y[0] - SLOT_WALL, wall(open_x - 1.0), SLOT_WALL, "Slot wall, front")
    screw_head = (PED_SCREW_X + WASHER[0] / 2 + 1.0, under)
    p.prism("XZ", SLOT_Y[1], wall(-FLY_R - SLOT_CLEAR + 15.0, screw_head), SLOT_WALL, "Slot wall, back")
    # The floor joins the two walls' bottoms along the slot. Its top is a V, 45 degrees each side: upside
    # down on the bed that is a pointed roof, which prints without support. Its end is cut to the base's
    # sloping end face.
    ya, yb = SLOT_Y
    v_top = SLOT_FLOOR + 0.5 * (yb - ya)
    assert v_top < ZA - FLY_R - SLOT_CLEAR, "the slot's floor reaches the wheel's clearance"
    floor = [(ya, 0.0), (yb, 0.0), (yb, v_top), (0.5 * (ya + yb), SLOT_FLOOR), (ya, v_top)]
    p.prism("YZ", open_x - 1.0, geo.rounded(floor, 0.0), x1 + 12.0 - open_x, "Slot floor")
    outside = [(x1 - slope, ZB + 1.0), (x1 + (ZB + 1.0) * slope, -1.0), (x1 + 20.0, -1.0), (x1 + 20.0, ZB + 1.0)]
    p.cut("XZ", ya, geo.rounded(outside, 0.0), yb - ya, "Slot floor end")
    p.write((-100.0, 30.0, ZB), "upside down, top face on the plate, diagonal on the bed")


def lug_round_builds(make):
    """Whether SolidCraft builds a design that make(part) draws: a quick run on its own, before the base."""
    q = Part("lug_probe", "Lug probe", "iron")
    make(q)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "probe.json")
        with open(path, "w") as f:
            json.dump({"commands": q.parameters() + q.cmds}, f)
        r = subprocess.run([os.environ.get("CLI", "solidcraft-cli"), "run", path, "--quiet"], capture_output=True)
    return r.returncode == 0


def lugs(p):
    """The four corner lugs.

    The rounds on a lug's two ends are the hard part. On the base itself SolidCraft can't make them: the
    end's face thins to a point where the sweep meets the corner. So the lug is made as a body of its own
    first. Its profile carries on up inside the corner's wall, in a strip 2.5 mm thick up to the base's top
    skin, so on its own the end's face has room and the round can run its whole edge. Joined to the base,
    the part of the round inside the wall goes, and the rest fades out as the lug meets the corner.

    Even so the round only builds on some ends (all four lugs are the same shape; the kernel is not), so
    one end is rounded, the lug is cut in half on the corner's diagonal, and that half is mirrored to make
    the other. The lug is then mirrored to the other three corners, which are the same about the base's
    middle, and all four join the base. Whether the round builds at all turns on the hidden strip's height,
    unpredictably, so a few heights are tried first, on the lug alone; if none works the ends stay sharp.
    """
    (x0, y0), (x1, y1) = BASE_TOP
    slope = math.tan(math.radians(BASE_TAPER))
    r_foot = BASE_CORNER_R + ZB * slope                 # the corner's radius at the bottom
    r_out = r_foot + LUG_REACH
    inner = r_foot - 0.15                               # just inside the corner's face: the sweep runs into it
    z_top = (r_out + LUG_EDGE - inner) / (1.0 - slope)  # where the slope would meet it, without the sweep
    strip = 2.5                                         # its thickness: within the wall, clear of the curve's axis
    z_head = r_out + LUG_EDGE - (LUG_SCREW_R + LUG_SINK / 2)       # the slope's lowest point round the recess
    z_seat = z_head - 0.5 * (LUG_SINK - LUG_HOLE)
    assert z_seat > 4.0, "too little under the screw's head"
    assert inner - slope * (ZB - BASE_SKIN + 1.0) - strip > 0.5, "the strip inside the wall reaches the corner curve's axis"
    k = 1.0 / math.sqrt(2.0)

    # the back right lug, out along +x and +y from its corner curve's centre
    cx, cy = x1 - BASE_CORNER_R, y1 - BASE_CORNER_R
    wall = lambda z: cx + inner - slope * z           # noqa: E731
    axis = {"origin": [r4(cx), r4(cy), 0.0], "dir": [0.0, 0.0, 1.0]}
    end = math.radians(91.0)
    end_edge = [r4(cx + r_out * math.cos(end)), r4(cy + r_out * math.sin(end)), 2.0]

    def lug(q, z_strip, rounded):
        prof = [(cx + inner, 0.0), (cx + r_out, 0.0), (cx + r_out, LUG_EDGE), (wall(z_top), z_top),
                (wall(z_strip), z_strip), (wall(z_strip) - strip, z_strip), (cx + inner - strip, 0.0)]
        # SolidCraft turns the profile toward +y, the sketch's normal; a degree past each end of the
        # corner's curve, since ends right on its seams with the flat sides won't join
        q.revolve("XZ", cy, geo.rounded(prof, [0.0, 0.0, LUG_EDGE_R, LUG_SWEEP_R, 0.0, 0.0, 0.0]), axis, "Lug",
                  angle=91.0, angle2=1.0, body="Lug")
        if rounded:
            q.raw("solid.fillet", body="Lug", edges=[end_edge], radius=LUG_END_R, tangent_chain=True,
                  name="Lug end round")

    # The strip's height makes no difference to the lug, but it does to whether the kernel will build the
    # end's round, and in a way nobody could predict: try a few, each on the lug alone.
    z_strip = None
    for dz in LUG_STRIP_TRIES:
        if lug_round_builds(lambda q: lug(q, ZB - BASE_SKIN + 1.0 + dz, True)):
            z_strip = ZB - BASE_SKIN + 1.0 + dz
            break
    if z_strip is None:
        print("frame.py: SolidCraft would not round the lugs' ends at any strip height tried: they are left sharp",
              file=sys.stderr)
    lug(p, z_strip or ZB - BASE_SKIN + 1.0, z_strip is not None)
    diagonal = {"origin": [r4(cx), r4(cy), 0.0], "normal": [r4(k), r4(-k), 0.0]}
    p.raw("solid.split_body", body="Lug", plane=diagonal)            # "Lug (1)" is the rounded end's half
    p.raw("solid.combine", target="Lug (1)", tools=["Lug"], operation="cut")       # throws the other half away
    p.raw("solid.mirror", bodies=["Lug (1)"], plane=diagonal, combine=True)
    p.raw("solid.mirror", bodies=["Lug (1)"], plane={"origin": [r4(0.5 * (x0 + x1)), 0.0, 0.0], "normal": [1.0, 0.0, 0.0]})
    p.raw("solid.mirror", bodies=["Lug (1)", "Lug (1) (2)"],
          plane={"origin": [0.0, r4(0.5 * (y0 + y1)), 0.0], "normal": [0.0, 1.0, 0.0]})
    p.raw("solid.combine", target=p.title, tools=["Lug (1)", "Lug (1) (2)", "Lug (1) (3)", "Lug (1) (2) (2)"],
          operation="join")

    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
        cx = (x1 if sx > 0 else x0) - sx * BASE_CORNER_R
        cy = (y1 if sy > 0 else y0) - sy * BASE_CORNER_R
        c = (cx + sx * k * LUG_SCREW_R, cy + sy * k * LUG_SCREW_R)
        p.hole("XY", 0.0, c, LUG_HOLE, z_seat + 0.01, "Lug %d screw" % (i + 1))
        p.hole("XY", z_head, c, LUG_SINK, z_head - z_seat, "Lug %d seat" % (i + 1), "negative", taper=-45.0)
        p.hole("XY", z_head, c, LUG_SINK, LUG_SINK + 1.0, "Lug %d recess" % (i + 1))     # up through the slope over it
        fastener("base", "board", "#4 x 3/4 in flathead wood screw", (c[0], c[1], z_head), (0, 0, 1), kind="flush")


# ================================================================== pedestals
def bell(head=PED_HEAD):
    """Bearing pedestal outline in (x, z): flared foot, slim waist, round head."""
    foot, waist = 11.0, 3.8
    zf, zw = ZB + 2.0, 52.0
    rad = ((foot - waist) ** 2 + (zw - zf) ** 2) / (2 * (foot - waist))
    cx = waist + rad
    zh = ZA - math.sqrt(head * head - waist * waist)
    a0 = math.degrees(math.atan2(zf - zw, foot - cx))
    mid_r = geo.polar((cx, zw), rad, 0.5 * (a0 + 180.0) if a0 > 0 else 0.5 * (a0 - 180.0))
    mid_l = (-mid_r[0], mid_r[1])
    segs = [
        ("L", (-foot, ZB), (foot, ZB)),
        ("L", (foot, ZB), (foot, zf)),
        ("A", (foot, zf), mid_r, (waist, zw)),
        ("L", (waist, zw), (waist, zh)),
        ("A", (waist, zh), (0.0, ZA + head), (-waist, zh)),
        ("L", (-waist, zh), (-waist, zw)),
        ("A", (-waist, zw), mid_l, (-foot, zf)),
        ("L", (-foot, zf), (-foot, ZB)),
    ]
    return segs


def feet(name, use, p, ya, yb):
    """The two tapped holes in a pedestal's foot, and the M3 x 12 screws up into them through the base. The
    screw's head is under the base's pad, 7 mm below the top, so 5 mm of it is in the pedestal."""
    at = [(sx, 0.5 * (ya + yb)) for sx in (-PED_SCREW_X, PED_SCREW_X)]
    p.hole("XY", ZB, at, TAP, 7.0, "Foot screws")
    for c in at:
        fastener(name, use, "M3 x 12", (c[0], c[1], ZB - 7.0), (0, 0, -1))


def pedestal_front():
    p = Part("pedestal_front", "Front pedestal", "iron")
    ya, yb = PED_Y[0]
    p.prism("XZ", yb, bell(), yb - ya, "Pedestal", "negative")
    # an arm reaching toward the cylinder behind the frame's spine, its face against the frame's back,
    # for the screw that ties the frame to the pedestal
    p.prism("XZ", yb, geo.tapered(ax((0.0, 0.0)), 7.5, ax(FRAME_LUG), FRAME_LUG_R), yb - Y_FRAME[1], "Frame arm",
            "negative")
    p.disc("XZ", ya, (0, ZA), 14.0, ya - Y_FRAME[0], "Frame seat", "negative")
    p.hole("XZ", Y_FRAME[1], ax(FRAME_LUG), TAP, 6.0, "Frame screw")
    # The bearing goes in from the back, which is the face on the bed. Behind it a narrow ledge takes the
    # outer ring and a 45 degree cone runs down to the shaft bore, so the pocket prints without support.
    # The bore is wider than the bearing's inner ring, so a rod pushed in from the front pushes the bearing
    # out again (the fit test's pocket has the same hole).
    d, D, w = BRG_FRONT
    bore = PUSH_OUT[0]
    p.hole("XZ", yb, (0, ZA), D + BRG_FIT, w, "Bearing pocket", "negative")
    p.hole("XZ", yb, (0, ZA), D + BRG_FIT + 1.0, 0.4, "Pocket mouth", "negative", taper=-45.0)
    p.hole("XZ", yb - w, (0, ZA), D - 1.0, 0.5 * (D - 1.0 - bore) - 0.2, "Seat cone", "negative", taper=-45.0)
    p.hole("XZ", yb, (0, ZA), bore, None, "Shaft bore", "negative")
    feet("pedestal_front", "front pedestal to base", p, ya, yb)
    p.write((0.0, yb, 40.0), "flat on its back, bearing pocket down")

    b = Part("bearing_front", "Bearing 687ZZ", "steel", hardware=True)
    b.disc("XZ", yb, (0, ZA), D, w, "687ZZ", "negative", hole=d + 0.02)
    b.write(None, "687ZZ ball bearing, 7 x 14 x 5")


def pedestal_rear():
    p = Part("pedestal_rear", "Rear pedestal", "iron")
    ya, yb = PED_Y[1]
    p.prism("XZ", yb, bell(), yb - ya, "Pedestal", "negative")
    # The bearing stands 0.8 out of the front face, so only its inner ring meets the wheel's hub.
    d, D, w = BRG_REAR
    seat = ya + w - REAR_STAND
    p.hole("XZ", ya, (0, ZA), D + BRG_FIT, w - REAR_STAND, "Bearing pocket")
    p.hole("XZ", seat, (0, ZA), D - 2.4, 0.5, "Relief under the inner ring")
    # through to the back, wider than the inner ring: a rod pushed in from behind pushes the bearing out
    p.hole("XZ", seat, (0, ZA), PUSH_OUT[1], None, "Push-out hole")
    feet("pedestal_rear", "rear pedestal to base", p, ya, yb)
    p.write((0.0, yb, 40.0), "flat on its back, bearing pocket up")

    b = Part("bearing_rear", "Bearing 624ZZ", "steel", hardware=True)
    b.disc("XZ", ya - REAR_STAND, (0, ZA), D, w, "624ZZ", hole=d + 0.04)
    b.write(None, "624ZZ ball bearing, 4 x 13 x 5")


# ====================================================================== frame
def frame():
    p = Part("frame", "Frame", "iron")
    y0, y1 = Y_FRAME
    loops = {
        "Upper guide bar": geo.rounded([ax((-158.5, GUIDE)), ax((-50.0, GUIDE)), ax((-50.0, GUIDE + 6)),
                                        ax((-138.0, GUIDE + 6)), ax((-158.5, GUIDE + 11))], 0.0),
        "Lower guide bar": geo.rounded([ax((-158.5, -GUIDE - 11)), ax((-138.0, -GUIDE - 6)),
                                        ax((X_GUIDE_END, -GUIDE - 6)), ax((X_GUIDE_END, -GUIDE)),
                                        ax((-158.5, -GUIDE))], [0, 0, 2.5, 2.5, 0]),
        "Spine": geo.tapered(ax((-52.0, GUIDE + 3)), 3.0, ax((0.0, 0.0)), 10.5),          # fish-bellied
        "Weigh shaft post": geo.tapered(ax((-78.0, GUIDE + 4)), 3.0, ax(W), 5.5),
        "Bracket post": geo.tapered(ax((-48.5, GUIDE + 4)), 3.0, ax(BRIDGE2), 4.4),
        "Arch over the posts": geo.bar([ax(W), ax(BRIDGE), ax(BRIDGE2)], 5.0),
        "Bracket screw pad": geo.circle_segs(ax(BRIDGE), 4.4),
        "Lever lug": geo.tapered(ax((6.0, 1.0)), 6.0, ax(H), 5.0),
        "Quadrant post": geo.tapered(ax((3.5, 8.5)), 3.4, ax(geo.polar(H, 34.0, 93.0)), 2.4),
        "Quadrant": geo.arc_band(ax(H), QUAD_R[0], QUAD_R[1], 54.0, 97.0),
    }
    p.prism("XZ", y0, loops, FRAME_T, "Frame")
    p.prism("XZ", y0, geo.rect((X_FLANGE[0], ZA - 21), (X_FLANGE[1], ZA + 21), 0.0), 16.5, "Cylinder flange")
    p.hole("XZ", y0, (0, ZA), 14.3, None, "Pedestal seat")
    p.hole("XZ", y0, ax(W), 6.3, None, "Weigh shaft bearing")
    p.hole("XZ", y0, ax(FRAME_LUG), CLR, None, "Pedestal screw")
    fastener("frame", "frame to front pedestal", "M3 x 10", front(FRAME_LUG, y0), (0, -1, 0))
    for i, b in enumerate((BRIDGE, BRIDGE2)):
        p.disc("XZ", y1, ax(b), 6.5, 3.4, "Bracket screw boss %d" % (i + 1))
    p.hole("XZ", y0, [ax(BRIDGE), ax(BRIDGE2)], TAP, y1 + 3.4 - y0, "Bracket screws")
    p.disc("XZ", y1, ax(H), PIN, Y_B1[1] + 0.2 - y1, "Lever pivot")
    p.hole("XZ", Y_B1[1] + 0.2, ax(H), TAP, 8.0, "Lever pivot screw", "negative")
    p.hole("YZ", X_FLANGE[0], FLANGE_SCREWS, CLR, None, "Flange screws")
    p.hole("YZ", X_FLANGE[0], (0, ZA), 5.5, X_FLANGE[1] - X_FLANGE[0], "Piston rod notch")
    # detent holes in the quadrant: a pip on the lever clicks into them
    p.hole("XZ", y0, [ax(geo.polar(H, DETENT_R, th)) for th in (THETA_F, kin.LEVER_MID, THETA_R)], DETENT_HOLE, None,
           "Gear detents")
    fastener("frame", "lever pivot", "M3 x 8", front(H, Y_B1[1] + 0.2), (0, 1, 0))
    for y, z in FLANGE_SCREWS:
        fastener("frame", "frame to cylinder", "M3 x 12", (X_FLANGE[1], y, z), (1, 0, 0), washer=False)
    p.write((-100.0, y0, ZA + GUIDE + 3), "flat, front face down")


def build():
    base()
    pedestal_front()
    pedestal_rear()
    frame()
