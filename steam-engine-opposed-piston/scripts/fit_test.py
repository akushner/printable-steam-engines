"""Print these first: small pieces, a few minutes each, that carry nearly every fit in the engine, so that a size
that is wrong for your printer and filament shows up before the real parts are printed. (Not the crank's lug
slots, key_slot_w: they are eased to fit with a needle file.)

- Four piston slugs (fit_test_piston_1 to _4): short cups at four diameters, 0.05 mm apart, each marked
  with its diameter and one to four dots. They print standing, crown down, as the pistons do. The largest
  that slides through the tube under its own weight gives `piston_d`.
- The tube coupon (fit_test_tube), in clear PETG like the cylinder block and the chest cover: three rings with
  the block's bore and one O-ring groove each, the groove's bottom at three diameters 0.2 mm apart (one to
  three dots); beside them a 624's pocket as the chest cover has one, and the M8 socket for the hose barb,
  lying on its side as it does in the cover. The ring that holds the tube firmly in its greased O-ring
  gives `tube_groove_d`.
- The bearing plate (fit_test_bearings): the 624's pocket of the column's boss, the 687's pocket of an
  eccentric rod's big end, each with its push-out hole, and three spigots like the crank's, their ribs at
  three sizes 0.1 mm apart (one to three dots), to press a 687 over: `bearing_fit` and `spigot_grip_d`.
- The pins bar (fit_test_pins), as thick as a rocker arm and printed flat as the arms are: four eyes
  for the pivot bushing, 0.1 mm apart (one to four dots), and the holes for the steel pins, the shaft and
  the M3 screws, each lettered. With it, a pivot bushing (fit_test_bushing) to try in the eyes.

On every row of dots two dots is the size the parts are drawn with; one dot is a step smaller, three and
four dots a step or two larger. Each print note says how to choose. If the one that works is not two dots,
write its size into fits.json in the model's folder (for example {"piston_d": 25.95, "eye_d": 6.0}) and make
everything again: the coupons are then centred on your sizes, and two dots should be the one."""
from layout import *  # noqa: F401,F403
from crank import ROD_EYE
from valve import MOUTH_CHAMFER, SOCKET_D

AT = (0.0, 150.0)               # where the coupons are modelled (x, y), on the board well behind the engine
COUPONS = ("fit_test_piston_1", "fit_test_piston_2", "fit_test_piston_3", "fit_test_piston_4", "fit_test_tube",
           "fit_test_bearings", "fit_test_pins", "fit_test_bushing")
# A coupon only tells the truth if it is sliced as the part it stands for: layer height, walls and infill all
# move a printed size. So each takes that part's slicer settings (printing.py's SLICE).
PRINTS_AS = {"fit_test_piston_1": "piston_r", "fit_test_piston_2": "piston_r", "fit_test_piston_3": "piston_r",
             "fit_test_piston_4": "piston_r", "fit_test_tube": "cyl_block", "fit_test_bearings": "crank_hub",
             "fit_test_pins": "arm_r", "fit_test_bushing": "bushing_r"}

# marks: dimples for the grades, letters for the rest, cut into faces that print facing up
DOT_D, DOT_PITCH = 1.0, 1.6     # a dimple, and the spacing of a row of them
MARK_DEEP = 0.6                 # dimples and letters: three layers deep
LETTER_H = 6.0                  # capital height of the letters on the pins bar: the font's strokes are a tenth of it,
                                # 0.6 to 0.8 here, so an engraved stroke stays wider than the nozzle's line
DIGIT_H = 5.0                   # the diameter inside a piston slug: "25.85" is all the floor has room for (strokes 0.5)

# 1. piston slugs
SLUG_L = 16.0                   # A slug cocked in the tube is held there by friction alone if friction > length /
                                # diameter (a drawer that jams). PLA on acrylic is about 0.4: a 10 mm slug (0.39) could
                                # stick and read as too tight; at 16 (0.62) it can't, and the piston (0.83) never does
PISTON_PITCH = 30.0             # the slugs, side by side ...
PISTON_ROW = 110.0              # ... this far behind AT, behind the pins bar
SLUG_WALL, SLUG_CROWN = 2.0, 1.6
FOOT_CHAMFER = 0.5              # the crown's edge, broken as on the pistons: the first layers spread outward

# 2. the tube coupon
RING_R = 18.2                   # outside radius of a ring: 1.5 mm of wall round the widest groove
RING_H = 8.2
GROOVE_Z = 2.0                  # the groove's flat floor, above the ring's underside
LEAD = 0.6                      # 45 degree lead-in at each end of a bore, for the tube
GAP = 2.0                       # between the coupon's pieces, which bridges join
BRIDGE_W, BRIDGE_H = 4.0, 6.0
FLOOR = 2.4                     # under a bearing's pocket, and the bearing plate's thickness
COVER_DEEP = Y_COVER[1] - Y_BRG_R[0]    # 4.7: the chest cover's pocket, from its back to the bearing's inner face
COVER_WALL = Y_COVER[1] - Y_CHEST       # 8.2: the cover's back wall, that the pocket and its push-out hole are in
PUSH_OUT_687 = 10.0             # wider than a 687's inner ring, narrower than its outer ring (a 624's is EXH_HOLE, 8,
                                # as in the column and the cover)
SOCKET_W = 14.0                 # the barb socket's wall: across, and its arched top's diameter
SOCKET_Z = 7.0                  # the thread's axis, above the bed

# 3 and 4. the bearing plate
PLATE_Y = 45.0                  # the plate's middle, behind AT
ROW = 10.5                      # the pockets' row behind that, the spigots' row in front
POCKET_X = 12.0                 # the two pockets, either side of x = 0
SPIGOT_L = B687[2] - 0.1        # as on the crank: a spigot ends 0.1 short of its bearing's front face
SPIGOT_PITCH = 17.0             # 687s side by side, with room for fingers
DOTS_OUT = 2.0                  # a spigot's dots, this far out from its bearing's edge

# 5 and 6. the pins bar and the bushing
BAR_Y = 69.0                    # the bar's front edge, behind AT
BAR = (67.0, 26.0, 3.0)         # its length, its width, its corners' radius
ROWS = (4.3, 10.6, 19.0)        # from its front edge: the letters, the holes, the eyes
EYE_PITCH, HOLE_PITCH = 12.0, 11.0   # the holes far enough apart that their two-figure marks stay apart
EYE_DOTS = 4.7                  # an eye's dots, behind its centre: clear of the largest eye and of the bar's edge
BUSH_X = 43.0                   # the bushing, beside the bar's right end
BUSH_BASE = (9.0, 1.0)          # the test bushing stands on a base: diameter, thickness
BUSH_PROUD = 0.5                # its shank stands this far above an arm sitting on the base


def sizes(base, step, n):
    """n sizes a step apart, the second of them base; the k-th is marked with k dots."""
    return [base + step * (k - 1) for k in range(n)]


def dots(p, z, centre, n, name):
    """n dimples in a row along X, centred on centre, in a face at height z that faces up."""
    pts = [(centre[0] + DOT_PITCH * (i - 0.5 * (n - 1)), centre[1]) for i in range(n)]
    p.hole("XY", z, pts, DOT_D, MARK_DEEP, name, "negative")


def letters(p, z, at, height, name, text=None, expr=None):
    """Letters cut into a face at height z that faces up, centred on at. expr: words that follow the design's
    parameters, as sketch.text's text_expression, so the mark stays true when the size is changed."""
    name = p._name(name)
    p._sketch("XY", z, name)
    t = {"at": [r4(at[0]), r4(at[1])], "height": height, "align": "center", "vertical_align": "middle"}
    if expr is not None:
        t["text_expression"] = expr
    else:
        t["text"] = text
    p.cmds.append({"command": "sketch.text", "params": t})
    p._extrude(MARK_DEEP, "cut", name, "negative")


def piston(k, d):
    """A slug of piston: a cup, crown down, so that its outside is printed as the piston's is."""
    c = (AT[0] + PISTON_PITCH * (k - 2.5), AT[1] + PISTON_ROW)
    p = Part(COUPONS[k - 1], "Fit test, piston %d" % k, "brass")
    p.disc("XY", 0.0, c, d, SLUG_L, "Slug")
    p.hole("XY", SLUG_L, c, d - 2 * SLUG_WALL, SLUG_L - SLUG_CROWN, "Inside", "negative")
    p.raw("solid.chamfer", edges=[[r4(c[0] + float(d) / 2), r4(c[1]), 0.0]], distance=FOOT_CHAMFER,
          name=p._name("Bed edge"))
    letters(p, SLUG_CROWN, (c[0], c[1] + 1.5), DIGIT_H, "Diameter", expr="number(%s, 2)" % p.X(d))
    dots(p, SLUG_CROWN, (c[0], c[1] - 5.5), k, "Dots")
    p.write((c[0], c[1], 0.0),
            "crown down, open side up; no supports. Brass PLA, sliced as the pistons (0.12 mm layers, 4 walls). Marked "
            "inside with its diameter and %d dot%s. Wipe the tube clean and hold it upright; drop each slug in square: "
            "the largest that slides right through under its own weight, from either end, gives piston_d; put its "
            "number in fits.json as \"piston_d\" if it isn't the two dot one. If none slides, set piston_d 0.2 smaller "
            "in fits.json and print the four again (they then carry on below the one dot size); if even the four dot "
            "one slides, 0.2 larger"
            % (k, "" if k == 1 else "s"))


def tube_coupon(grooves):
    """Three rings with the cylinder block's bore and one groove each, the groove printed as the block's are, axis
    upright: a flat floor, the bottom, then a 45 degree roof. A 624 pocket and the barb's socket ride with them,
    because the chest cover that has those is clear PETG too."""
    p = Part(COUPONS[4], "Fit test, tube", "clear", opacity=0.6)
    x0, y = AT
    rings = [x0 + (2 * RING_R + GAP) * (k - 1) for k in range(3)]
    boss_x = rings[0] - RING_R - GAP - BOSS_D / 2
    wall_x = rings[-1] + RING_R + GAP + SOCKET_W / 2
    for k, x in enumerate(rings):
        p.disc("XY", 0.0, (x, y), 2 * RING_R, RING_H, "Ring %d" % (k + 1))
    # bridges tie the pieces in one row, so that a ring can't be mixed up with another
    ends = [boss_x + BOSS_D / 2] + [e for x in rings for e in (x - RING_R, x + RING_R)] + [wall_x - SOCKET_W / 2]
    for i in range(0, len(ends), 2):
        p.prism("XY", 0.0, geo.rect((ends[i] - 1.0, y - BRIDGE_W / 2), (ends[i + 1] + 1.0, y + BRIDGE_W / 2), 0.0),
                BRIDGE_H, "Bridge %d" % (i // 2 + 1))
    for k, (x, gd) in enumerate(zip(rings, grooves)):
        sfx = " %d" % (k + 1)
        p.hole("XY", 0.0, (x, y), TUBE_FIT, None, "Bore" + sfx)
        p.hole("XY", GROOVE_Z, (x, y), gd, GROOVE_W, "Groove" + sfx)
        # the roof runs on 0.2 into the bore, so it meets the bore in a clean edge
        p.hole("XY", GROOVE_Z + GROOVE_W, (x, y), gd, (gd - TUBE_FIT) / 2 + 0.2, "Groove roof" + sfx,
               taper=-45.0)
        dots(p, RING_H, (x, y - (RING_R + float(TUBE_FIT) / 2 + LEAD) / 2), k + 1, "Dots" + sfx)
    r = float(TUBE_FIT) / 2
    p.raw("solid.chamfer", edges=[[r4(x + r), y, z] for x in rings for z in (0.0, RING_H)], distance=LEAD,
          name=p._name("Lead-ins"))
    # The chest cover's 624 pocket, as the cover has it (valve.py): the cover prints on its back, so the pocket
    # opens onto the bed, with a 45 degree mouth for the first layers' spread, and ends in a narrow ledge and a 45 degree cone
    # down to the push-out hole, in a boss as thick as the cover's back wall.
    pocket = BRG_FIT + B624[1]
    p.disc("XY", 0.0, (boss_x, y), BOSS_D, COVER_WALL, "Pocket boss")
    p.hole("XY", 0.0, (boss_x, y), pocket, COVER_DEEP, "Pocket for the 624")
    end = float(pocket) - 2 * BRG_LEDGE
    p.hole("XY", COVER_DEEP, (boss_x, y), end, (end - EXH_HOLE) / 2, "Pocket end", taper=-45.0)
    p.hole("XY", 0.0, (boss_x, y), EXH_HOLE, None, "Push-out hole for the 624")
    p.hole("XY", 0.0, (boss_x, y), pocket + 2 * MOUTH_CHAMFER, MOUTH_CHAMFER, "Pocket mouth", taper=-45.0)
    # the barb's socket, its axis level with the bed as in the cover; an arch over it
    h = SOCKET_W / 2
    arch = [("L", (wall_x + h, SOCKET_Z), (wall_x + h, 0.0)), ("L", (wall_x + h, 0.0), (wall_x - h, 0.0)),
            ("L", (wall_x - h, 0.0), (wall_x - h, SOCKET_Z)), geo.arc((wall_x, SOCKET_Z), h, 180.0, 0.0)]
    p.prism("XZ", y - THREAD_LEN / 2, geo._chain(arch), THREAD_LEN, "Socket wall")
    p.hole("XZ", y - THREAD_LEN / 2, (wall_x, SOCKET_Z), SOCKET_D, THREAD_LEN, "Barb socket")
    p.thread((wall_x + SOCKET_D / 2, y, SOCKET_Z), THREAD_IN, "Barb socket thread")
    p.write((rings[1], y - RING_R + 1.5, 0.0),
            "on its underside, the rings' axes upright as the block prints; no supports. Clear PETG, sliced as the "
            "cylinder block (0.12 mm layers, 5 walls). From the left: a 624 pocket, rings of one, two and three dots, "
            "the barb socket. Grease an O-ring 30 x 2 and lay it in a groove: the right ring lets the tube be pushed "
            "through it by hand, firmly, and then holds it; one to three dots are tube_groove_d 0.2 smaller, as drawn, 0.2 "
            "larger. Too loose: fewer dots; too hard to push: more. Put the size in fits.json as \"tube_groove_d\" if "
            "it isn't two dots. The pocket is the chest cover's, upside down as it prints: press a 624ZZ in from "
            "underneath (bearing_fit, in PETG) and push it out again from above: it should go in with firm thumb "
            "pressure or a vice and not fall out. Screw a barb into the socket: it should turn in by hand with PTFE tape")


def grip(p, z, c, d, sfx):
    """A spigot as on the crank (crank.py grip()): a core clear of the 687's bore and three ribs, d across,
    that its inner ring presses over, standing on the land that meets the inner ring."""
    p.disc("XY", z, c, RING687, STEP, "Inner ring seat" + sfx)
    top = z + STEP + SPIGOT_L
    p.disc("XY", z + STEP, c, d, SPIGOT_L, "Spigot" + sfx)
    half = math.degrees(math.asin(GRIP_RIB_W / float(d)))
    gap = geo.arc_band(c, SPIGOT_D / 2, float(d) / 2 + 1.0, 90.0 + half, 210.0 - half, False)
    p.cut("XY", top, gap, SPIGOT_L, "Grip gap" + sfx, "negative")
    p.pattern("Grip gap" + sfx, 3, {"origin": [r4(c[0]), r4(c[1]), 0.0], "dir": [0.0, 0.0, 1.0]}, "Grip gaps" + sfx)
    p.hole("XY", 0.0, c, CLR, None, "Screw hole" + sfx)


def bearing_plate(grips):
    """Two bearing pockets in the back row, three spigots in the front, on a plate."""
    p = Part(COUPONS[5], "Fit test, bearings", "brass")
    x0, y = AT[0], AT[1] + PLATE_Y
    ya, yb = y + ROW, y - ROW                      # the pockets' row and the spigots' row
    spigots = [x0 + SPIGOT_PITCH * (k - 1) for k in range(3)]
    col_x, rod_x = x0 - POCKET_X, x0 + POCKET_X   # the column's 624 pocket and the rod's 687 pocket
    dots_y = yb - B687[1] / 2 - DOTS_OUT
    lo = (spigots[0] - B687[1] / 2 - 1.5, dots_y - 2.5)
    hi = (spigots[-1] + B687[1] / 2 + 1.5, ya + BOSS_D / 2 + 1.0)
    p.prism("XY", 0.0, geo.rect(lo, hi, 3.0), FLOOR, "Plate")
    # the column's: a pocket as deep as the column's boss, in a boss as wide
    p.disc("XY", FLOOR, (col_x, ya), BOSS_D, BOSS_H, "Column boss")
    p.hole("XY", FLOOR + BOSS_H, (col_x, ya), BRG_FIT + B624[1], BOSS_H, "Pocket for the 624", "negative")
    p.hole("XY", 0.0, (col_x, ya), EXH_HOLE, None, "Push-out hole for the 624")
    # the rod's: a pocket as deep as the rod is thick, in a ring as wide as its big end
    p.disc("XY", FLOOR, (rod_x, ya), 2 * ROD_EYE, ROD_T, "Big end")
    p.hole("XY", FLOOR + ROD_T, (rod_x, ya), BRG_FIT + B687[1], ROD_T, "Pocket for the 687", "negative")
    p.hole("XY", 0.0, (rod_x, ya), PUSH_OUT_687, None, "Push-out hole for the 687")
    for k, (x, d) in enumerate(zip(spigots, grips)):
        grip(p, FLOOR, (x, yb), d, " %d" % (k + 1))
        dots(p, FLOOR, (x, dots_y), k + 1, "Dots %d" % (k + 1))
    p.write((x0, yb - 9.0, 0.0),
            "plate down; no supports. Brass PLA, sliced as the crank (0.12 mm layers, 100% infill). Press a 687ZZ over "
            "each spigot until its inner ring meets the land: the right one takes firm thumb pressure, or a gentle "
            "squeeze in a vice, and then the bearing can't be twisted on it; one to three dots are spigot_grip_d 0.1 "
            "smaller, as drawn, 0.1 larger. Press a 624ZZ and a 687ZZ into the two pockets (bearing_fit): firm, they "
            "don't fall out, and they push out from behind. Too hard to press: bearing_fit 0.05 larger in fits.json; "
            "loose: 0.05 smaller. (The two pockets stand for the column's and the rods', which print in coarser layers: "
            "theirs may come out a little tighter than these)")


def pins_bar(eyes):
    """Eyes for the pivot bushing and holes for the pins, the shaft and the screws, in a bar as thick as an arm."""
    p = Part(COUPONS[6], "Fit test, pins", "steel")
    x0, y0 = AT[0], AT[1] + BAR_Y
    p.prism("XY", 0.0, geo.rect((x0 - BAR[0] / 2, y0), (x0 + BAR[0] / 2, y0 + BAR[1]), BAR[2]), ARM_T, "Bar")
    yl, yh, ye = (y0 + r for r in ROWS)
    for k, d in enumerate(eyes):
        x = x0 + EYE_PITCH * (k - 1.5)
        p.hole("XY", 0.0, (x, ye), d, None, "Eye %d" % (k + 1))
        dots(p, ARM_T, (x, ye + EYE_DOTS), k + 1, "Eye dots %d" % (k + 1))
    holes = [(PRESS3, "P", "Press pin"), (RUN3, "3", "Running pin"), (CLAMP4, "4C", "Shaft clamp"),
             (PILOT4, "4R", "Shaft running"), (TAP, "T", "Screw thread"), (CLR, "C", "Screw clearance")]
    for k, (d, mark, name) in enumerate(holes):
        x = x0 + HOLE_PITCH * (k - 2.5)
        p.hole("XY", 0.0, (x, yh), d, None, name + " hole")
        letters(p, ARM_T, (x, yl), LETTER_H, name + " mark", text=mark)
    p.write((x0, y0 + BAR[1] - 2.0, 0.0),
            "flat, as the rocker arms print; no supports. Light grey PLA, sliced as the arms (5 walls). Eyes: put the "
            "bushing in each; the right one turns freely with no shake you can feel; one to four dots are eye_d 0.1 "
            "smaller, as drawn, 0.1 and 0.2 larger. Holes: P, press a 3 mm pin in (rod3_press_d); 31, drill #31 and a "
            "3 mm pin turns in it (rod3_pilot_d); 22, drill #22 and the 4 mm shaft is gripped; 21, drill #21 and the "
            "shaft turns (rod4_pilot_d); T, an M3 screw cuts its thread (tap_d); C, an M3 screw slides through "
            "(clr_d). A hole that is wrong: change its size in fits.json by about what it is off (0.05 to 0.1 at a time)")


def bushing():
    """A pivot bushing to try in the eyes: its shank PIN across, hollow for the M3 screw that holds it."""
    p = Part(COUPONS[7], "Fit test, bushing", "brass")
    c = (AT[0] + BUSH_X, AT[1] + BAR_Y + BAR[1] / 2)
    p.disc("XY", 0.0, c, BUSH_BASE[0], BUSH_BASE[1], "Base")
    p.disc("XY", BUSH_BASE[1], c, PIN, ARM_T + BUSH_PROUD, "Shank")
    p.hole("XY", 0.0, c, CLR, None, "Screw hole")
    p.write((c[0] + 3.5, c[1], 0.0), "standing on its base; no supports. Brass PLA, sliced as the bushings (100% infill)")


def build():
    for k, d in enumerate(sizes(PISTON_D, 0.05, 4)):
        piston(k + 1, d)
    tube_coupon(sizes(GROOVE_D, 0.2, 3))
    bearing_plate(sizes(GRIP, 0.1, 3))
    pins_bar(sizes(EYE, 0.1, 4))
    bushing()
