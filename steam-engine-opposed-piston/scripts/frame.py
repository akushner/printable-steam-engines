"""What stands still: the foot (with 4 corner #6 x 3/4" countersunk wood-screw holes and twin tall
sculpted cast-iron rear A-frame buttresses cradling the column!) and the column (flat on its back
for effortless glass lapping of the valve seat, bolted to the foot via 4 top/side-accessible M3 x 12
screws — zero underside screws, zero fore-aft flex!)."""
from layout import *  # noqa: F401,F403

FRONT_COL_SCREWS = [(sx * 17.5, -5.5) for sx in (-1, 1)]    # 2 x M3 x 12 top-down through column front pads into foot!
BUTTRESS_X = (COL_W / 2, COL_W / 2 + 6.0)                   # 23.0 .. 29.0 (1.0 mm clear outside chest_cover +/-22!)
BUTTRESS_Z_TOP = 76.0                                        # tall triangulated A-frame gusset (53% of column height!)
BUTTRESS_SCREW_Z = 48.0                                      # 2 x M3 x 12 horizontally through buttresses into column!
WOOD_SCREWS = [(sx * 45.0, y) for sx in (-1, 1) for y in (Y_FOOT[0] + 6.5, Y_FOOT[1] - 6.5)]
WOOD_HOLE, WOOD_SINK = 3.9, 7.6                              # #6 x 3/4" flathead wood screws (matches Options A & B!)
PASSAGE_Z = (ZS + PORT_R[0] - 0.7, ZC + 3.0)                # the passage in the column: bottom, top


def foot():
    """Heavy cast-iron foot printing UPRIGHT on Z = 0 (100% support-free!):
    - 4 corner #6 x 3/4" countersunk wood-screw holes (accessible with the engine assembled!).
    - Twin swept A-frame rear buttresses (X = +/-23..+/-29, Z = 14.3..76.0, Y = 0..34.5) cradle
      the column on both flanks, killing fore-aft flex completely!"""
    p = Part("foot", "Foot", "iron")
    p.prism("XY", 0.0, geo.rect((-FOOT_W / 2, Y_FOOT[0]), (FOOT_W / 2, Y_FOOT[1]), 3.5), FOOT_T, "Foot")
    # 4 corner #6 x 3/4" countersunk wood-screw holes
    p.hole("XY", FOOT_T, WOOD_SCREWS, WOOD_SINK, 0.5 * (WOOD_SINK - WOOD_HOLE), "Wood screw seats", "negative", taper=-45.0)
    p.hole("XY", 0.0, WOOD_SCREWS, WOOD_HOLE, FOOT_T, "Wood screw holes")
    for x, y in WOOD_SCREWS:
        fastener("foot", "board", "#6 x 3/4 in flathead wood screw", (x, y, FOOT_T), (0, 0, 1), kind="flush")

    # Twin sculpted A-frame rear buttresses hugging column flanks (X = +/-23.0..+/-29.0, 100% support-free!)
    but_yz = [
        (0.0, FOOT_T - 0.5), (Y_FOOT[1] - 1.0, FOOT_T - 0.5),
        (Y_FOOT[1] - 1.0, FOOT_T + 5.0),
        (COL_T + 1.5, BUTTRESS_Z_TOP),
        (0.0, BUTTRESS_Z_TOP),
    ]
    for side, tag in ((1, "Right"), (-1, "Left")):
        x0 = BUTTRESS_X[0] if side > 0 else -BUTTRESS_X[1]
        p.prism("YZ", x0, geo.rounded(but_yz, [0.0, 0.0, 2.0, 3.0, 2.0]), BUTTRESS_X[1] - BUTTRESS_X[0],
                "%s buttress" % tag)
        p.hole("YZ", x0 - 0.1, (COL_T / 2, BUTTRESS_SCREW_Z), CLR, (BUTTRESS_X[1] - BUTTRESS_X[0]) + 0.2,
               "%s buttress screw" % tag)
        fastener("foot", "column %s buttress" % tag.lower(), "M3 x 12",
                 (side * BUTTRESS_X[1], COL_T / 2, BUTTRESS_SCREW_Z), (side, 0, 0), washer=False)

    # Front column bolt threads (2 x M3 x 12 top-down from column's front ears!)
    p.hole("XY", FOOT_T + 0.1, FRONT_COL_SCREWS, TAP, 9.0, "Column front threads", "negative")
    # Rocker arms' pivots: 2 x M3 x 20 straight into the foot's front edge through each bushing
    p.hole("XZ", Y_FOOT[0], [(sx * PIVOT_X, ZP) for sx in (-1, 1)], TAP, 16.0, "Pivot screws")
    p.write((0.0, 5.0, 0.0), "standing upright on Z=0 (twin A-frame rear buttresses upright); no supports")


def column():
    p = Part("column", "Column", "iron")
    c = (0.0, ZS)
    w = COL_W / 2
    p.prism("XZ", 0.0, geo.rounded([(-w, FOOT_T), (w, FOOT_T), (w, COL_TOP), (-w, COL_TOP)], [0.0, 0.0, 3.0, 3.0]), COL_T, "Column")
    # Front base mounting pads (Y = -10.5 .. 0.0, Z = FOOT_T .. FOOT_T + 5.0): print straight UP when column
    # lies on its back face Y = COL_T -> zero overhang, 100% top-accessible M3 x 12 bolts!
    for side, tag in ((1, "Right"), (-1, "Left")):
        xa, xb = (11.5, w) if side > 0 else (-w, -11.5)
        p.prism("XZ", -10.5, geo.rect((xa, FOOT_T), (xb, FOOT_T + 5.0), 1.0), 10.7, "%s front foot pad" % tag)
    p.hole("XY", FOOT_T - 0.1, FRONT_COL_SCREWS, CLR, 5.2, "Front foot bolt holes")
    for x, y in FRONT_COL_SCREWS:
        fastener("column", "column front to foot", "M3 x 12", (x, y, FOOT_T + 5.0), (0, 0, 1), washer=False)
    # Side buttress tapped holes (2 x M3 x 12 from foot's twin A-frame buttresses!)
    for side, tag in ((1, "Right"), (-1, "Left")):
        p.hole("YZ", side * w, (COL_T / 2, BUTTRESS_SCREW_Z), TAP, 7.5, "%s buttress thread" % tag,
               "negative" if side > 0 else "positive")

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
    # Round the slot, a groove for the O-ring that seals the block to the column
    def stadium(grow):
        hx, hz = SEAL_ACROSS / 2 + grow, SEAL_TALL / 2 + grow
        return geo.rect((-hx, ZC - hz), (hx, ZC + hz), hx - 0.001)
    p.cut("XZ", 0.0, [stadium(SEAL_GROOVE[0] / 2), stadium(-SEAL_GROOVE[0] / 2)], SEAL_GROOVE[1], "Block seal groove")
    # Cylinder block held from behind (4 x M3 x 20, zero washers!)
    p.hole("XZ", 0.0, BLOCK_SCREWS, CLR, None, "Cylinder block screws")
    for x, z in BLOCK_SCREWS:
        fastener("column", "cylinder block", "M3 x 20", (x, COL_T, z), (0, 1, 0), washer=False)
    # Chest cover bolted FROM THE REAR (4 x M3 x 20 into tapped holes with 45° cone tips -> 0 overhang, clean front face!)
    p.hole("XZ", Y_PORT + 0.1, COVER_SCREWS, TAP, 9.5, "Chest cover threads", "negative")
    p.hole("XZ", Y_PORT - 9.4, COVER_SCREWS, TAP, float(TAP) / 2.0 - 0.1, "Chest cover thread tips", "negative", taper=-45.0)
    # Holes for a 3 mm rod, to set the valve.
    p.hole("XZ", 0.0, (0.0, ZS - TIMING_R), TIMING_PIN, 4.0, "Crank timing pin hole")
    vps = [geo.polar(c, VALVE_PIN_R, a) for a in (VALVE_PIN_A, 180.0 - VALVE_PIN_A)]
    p.hole("XZ", Y_PORT, vps, TIMING_PIN, 3.0, "Valve timing pin holes", "negative")
    p.hole("XZ", Y_PORT - 3.0, vps, TIMING_PIN, TIMING_PIN / 2 - 0.2, "Valve timing pin hole ends", "negative", taper=-45.0)
    p.write((-18.0, Y_PORT, ZC - 15.0), "on its back, the valve's port face down; no supports. Lap that face flat")


def build():
    foot()
    column()
