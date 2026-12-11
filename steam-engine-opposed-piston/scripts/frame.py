"""What stands still: the foot, with a lug each side to screw it down to a board, and the column, which
carries everything else. The column holds the front bearing in a boss, the valve's port face on its
back, the air's way up to the cylinder inside it and the exhaust's way out round the shaft."""
from layout import *  # noqa: F401,F403

COL_SCREWS = [(sx * 0.4375 * S, COL_T / 2) for sx in (-1, 1)]     # (x, y): up through the foot into the column
COL_SCREW_SINK = 6.0            # how deep their heads are let into the foot's underside
LUG_Y = COL_T / 2               # the lugs flank the column
LUG_IN = 4.0                    # a lug is part of a low cone whose axis stands this far inside the foot's side ...
LUG_R = 12.0                    # ... and whose foot has this radius: it swells 8 mm out of the side, 22 mm wide
LUG_EDGE = 0.1875 * 25.4        # 4.76: its upright edge, and the height of the wood screw's seat (3/16 inch)
LUG_SCREW = 7.8                 # the screw, from the cone's axis
LUG_HOLE, LUG_SINK = 3.4, 6.4   # a #4 wood screw's shank passes; its head is 5.7 across
PASSAGE_Z = (ZS + PORT_R[0] - 0.7, ZC + 3.0)                # the passage in the column: bottom, top

def lug(p, side):
    """A lug to screw the foot down by: the part of a low cone that stands out of the foot's side, with
    an upright edge and a 45 degree flank. The foot prints upside down, so nothing on it is flatter than
    that. The screw's head sits in a recess in the flank."""
    xa = side * (FOOT_W / 2 - LUG_IN)
    top = FOOT_T - 0.5              # the cone's flat top, hidden inside the foot
    prof = [(0.0, 0.0), (LUG_R, 0.0), (LUG_R, LUG_EDGE), (LUG_R - (top - LUG_EDGE), top), (0.0, top)]
    loop = geo.rounded([(xa + side * r, z) for r, z in prof], [0, 0, 1.0, 0, 0])
    name = "Right lug" if side > 0 else "Left lug"
    p.revolve("XZ", LUG_Y, loop, {"origin": [r4(xa), r4(LUG_Y), 0.0], "dir": [0.0, 0.0, 1.0]}, name, angle=95.0, angle2=95.0)
    c = (xa + side * LUG_SCREW, LUG_Y)
    p.hole("XY", FOOT_T, c, LUG_SINK, FOOT_T - LUG_EDGE, name + " screw recess", "negative")
    p.hole("XY", LUG_EDGE, c, LUG_SINK, 0.5 * (LUG_SINK - LUG_HOLE), name + " screw seat", "negative", taper=-45.0)
    p.hole("XY", 0.0, c, LUG_HOLE, LUG_EDGE, name + " screw")
    fastener("foot", "board", "#4 x 3/4 in flathead wood screw", (c[0], c[1], LUG_EDGE), (0, 0, 1), kind="flush")


def foot():
    p = Part("foot", "Foot", "iron")
    p.prism("XY", 0.0, geo.rect((-FOOT_W / 2, Y_FOOT[0]), (FOOT_W / 2, Y_FOOT[1]), 2.5), FOOT_T, "Foot")
    lug(p, 1)
    lug(p, -1)
    p.hole("XY", 0.0, COL_SCREWS, CLR, FOOT_T, "Column screws")
    p.hole("XY", 0.0, COL_SCREWS, 6.5, COL_SCREW_SINK, "Column screw heads")
    for x, y in COL_SCREWS:
        fastener("foot", "column", "M3 x 16", (x, y, COL_SCREW_SINK), (0, 0, -1), washer=False)
    # the rocker arms' pivots: a screw into the front edge through each bushing
    p.hole("XZ", Y_FOOT[0], [(sx * PIVOT_X, ZP) for sx in (-1, 1)], TAP, 12.0, "Pivot screws")
    p.write((0.0, 0.0, FOOT_T), "upside down, on its top; no supports")


def column():
    p = Part("column", "Column", "iron")
    c = (0.0, ZS)
    w = COL_W / 2
    p.prism("XZ", 0.0, geo.rounded([(-w, FOOT_T), (w, FOOT_T), (w, COL_TOP), (-w, COL_TOP)], [0.0, 0.0, 3.0, 3.0]), COL_T, "Column")
    # the front bearing: a boss like the book's bearing flange, the bearing in it standing a little proud
    p.disc("XZ", 0.0, c, BOSS_D, BOSS_H, "Bearing boss", "negative")
    p.hole("XZ", -BOSS_H, c, BRG_FIT + B624[1], BOSS_H, "Front bearing pocket")
    p.hole("XZ", 0.0, c, EXH_HOLE, None, "Exhaust and push-out hole")
    # The exhaust comes forward round the shaft, spreads under the bearing and leaves by a slot each side.
    p.hole("XZ", 0.0, c, PLENUM[0], PLENUM[1], "Plenum under the bearing")
    vents = [geo.rect((sx * 3.0, ZS - VENT_W / 2), (sx * (BOSS_D / 2 + 2.0), ZS + VENT_W / 2), 0.0) for sx in (-1, 1)]
    p.cut("XZ", -BOSS_H, vents, BOSS_H + PLENUM[1], "Exhaust vents")
    # The valve's port, in the back face, and the air's way from it up to the cylinder: a gabled tunnel,
    # because the column prints on its back.
    (x0, x1), (yf, ye, yr) = PASSAGE
    p.cut("XZ", Y_PORT, geo.arc_band(c, PORT_R[0], PORT_R[1], PORT[0], PORT[1], False), Y_PORT - ye, "Valve port", "negative")
    p.cut("XY", PASSAGE_Z[0], geo.rounded([(x0, yf), (x1, yf), (x1, ye), (0.5 * (x0 + x1), yr), (x0, ye)], 0.0),
          PASSAGE_Z[1] - PASSAGE_Z[0], "Passage")
    # Out of the front face, a tall narrow slot at the cylinder's height: it feeds the row of holes in the block.
    mw, mh = MANIFOLD
    p.cut("XZ", 0.0, geo.rect((-mw / 2, ZC - mh / 2), (mw / 2, ZC + mh / 2), mw / 2 - 0.001), ye, "Manifold slot")
    # Round the slot, a groove for the O-ring that seals the block to the column: a stadium, so that it fits
    # behind the block, which is only as long as its two sockets need.
    def stadium(grow):
        hx, hz = SEAL_ACROSS / 2 + grow, SEAL_TALL / 2 + grow
        return geo.rect((-hx, ZC - hz), (hx, ZC + hz), hx - 0.001)
    p.cut("XZ", 0.0, [stadium(SEAL_GROOVE[0] / 2), stadium(-SEAL_GROOVE[0] / 2)], SEAL_GROOVE[1], "Block seal groove")
    # the block is held from behind, so that nothing shows on it from the front
    p.hole("XZ", 0.0, BLOCK_SCREWS, CLR, None, "Cylinder block screws")
    for x, z in BLOCK_SCREWS:
        fastener("column", "cylinder block", "M3 x 20", (x, COL_T, z), (0, 1, 0))
    p.hole("XZ", 0.0, COVER_SCREWS, CLR, None, "Chest cover screws")
    for x, z in COVER_SCREWS:
        fastener("column", "chest cover", "M3 x 30", (x, 0.0, z), (0, -1, 0))
    p.hole("XY", FOOT_T, COL_SCREWS, TAP, 9.0, "Foot screws")
    # Holes for a 3 mm rod, to set the valve. One, in the front, takes the rod through the three crank discs
    # when the pistons are together. Two in the port face stop an edge of the valve disc's notch: the first
    # for running clockwise (seen from the front), the other, its mirror image, for running the other way.
    p.hole("XZ", 0.0, (0.0, ZS - TIMING_R), TIMING_PIN, 4.0, "Crank timing pin hole")
    vps = [geo.polar(c, VALVE_PIN_R, a) for a in (VALVE_PIN_A, 180.0 - VALVE_PIN_A)]
    p.hole("XZ", Y_PORT, vps, TIMING_PIN, 3.0, "Valve timing pin holes", "negative")
    p.hole("XZ", Y_PORT - 3.0, vps, TIMING_PIN, TIMING_PIN / 2 - 0.2, "Valve timing pin hole ends", "negative", taper=-45.0)
    p.write((-w + 3.0, Y_PORT, FOOT_T + 5.0), "on its back, the valve's port face down; no supports. Lap that face flat")


def build():
    foot()
    column()
