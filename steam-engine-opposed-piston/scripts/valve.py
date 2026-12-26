"""The valve, behind the column: a disc that turns on the column's back face, the driver that turns it, the
clear chest cover over them with the air's way in, the rear bearing in the cover's back, and the washer
that keeps the chest's air from leaking out round the shaft.

The column's back face is the valve's seat. In it are the port (a kidney straight above the shaft, which
leads up to the cylinder), the hole round the shaft (the exhaust's way out, forward to the front of the
column) and two small holes for a timing rod, one for each way of running. The chest cover is full of air
at supply pressure, and that air holds the disc flat on its seat while the shaft turns it clockwise (seen
from the front):
- the notch, a gap right through the disc's rim, lets the chest's air down the port: admission;
- the recess, a pocket in the disc's face, joins the port to the middle round the shaft: exhaust.
The book's engine has its valve in the shaft (two flats in the bearing). A disc on a lapped face leaks far
less, which matters at a few kPa, and it can be watched through the clear cover.

The disc is not fixed to the shaft: it is a loose fit on it, and the driver, which is clamped to the shaft
by a set screw, turns it by two pegs in two holes in its back. So the disc can lie flat on its seat even
if the shaft is not quite square to it. The valve is timed by turning the driver on the round shaft (see
the driver's docstring for how)."""
from layout import *  # noqa: F401,F403

C = (0.0, ZS)                   # the shaft's axis, seen from the front
ZT = ZS + COVER_TOP             # chest cover top face (+3.5 mm taller boss for deep 8.5 mm M8x1.25 barb socket!)

# the disc
DISC_CHAMFER = 0.4              # breaks the back edge of its rim (it prints on its back); the sealing face's edges stay sharp
DRIVE_DEPTH = 2.0               # the straight part of the blind holes for the driver's pegs; then a 45 degree cone
DRIVE_TIP = 0.4                 # the flat left at the cone's tip: a point would print as a blob

# the driver (captive M3 hex nut + M3 x 8 screw on round 4 mm shaft — zero PLA stripping!)
DRV_HUB_D = 12.0                # stays clear of the timing rod in the port face!
SET_A = 0.0                     # set screw points straight +X (opposite timing pin, easy side access!)
SET_SCREW = "M3 x 8"
SET_BOSS_W = 8.0                # 8.0 mm tall boss around 5.65 mm captive M3 nut (1.18 mm solid walls above/below!)
SET_R = 9.5                     # flat outer pad at X = 9.5 (9.5 - 8.0 = 1.5 < 2.0 shaft radius -> solid bite; head clears chest by 1.85 mm!)
SET_Y = 0.5 * (Y_DRIVER[0] + Y_DRIVER[1]) - 0.4     # centered in captive nut slot (Y_DRIVER[0]..Y_DRIVER[1]-1.0)
DRV_ARM_W = 3.8
DRV_ARM_T = 3.0
PEG_REACH = 1.5
PEG_TIP = 0.3
PEG_Y = (Y_DISC[1] - PEG_REACH, Y_DRIVER[1] - DRV_ARM_T)

# the chest cover (bolted FROM THE REAR with 4 x M3 x 20 into column -> 10-second valve timing access!)
COVER_CORNER = 5.0
COVER_SINK = 10.5               # rear counterbore depth from Y_COVER[1]=37.2 -> screw head at 26.7, 7.6 mm thread in column!
MOUTH_CHAMFER = 0.4
SOCKET_D = 6.8
SOCKET_FLOOR = 0.5
INLET_HOLE = 5.5                # wide 5.5 mm throat from deep 8.5 mm M8x1.25 socket into chest
SEAL_D = 12.0
ORING_SQUASHED = (2.5, 0.7)

# support-free flat-bottomed hose barb (prints flat on bed — zero dual-filament PETG tree-support plate!)
BARB_WALL = 0.85
BARB_TURN = 0.0


def sector(c, r, a0, a1):
    """A pie slice about c, from angle a0 to a1 (degrees)."""
    p0, pm, p1 = geo.polar(c, r, a0), geo.polar(c, r, 0.5 * (a0 + a1)), geo.polar(c, r, a1)
    return [("L", c, p0), ("A", p0, pm, p1), ("L", p1, c)]


def disc():
    """The valve disc. It prints on its back, the sealing face up, so its notch, recess and relief are open
    upward and the blind holes for the driver's pegs, which open on the bed, end in 45 degree cones. Lap
    the sealing face flat on fine wet paper on glass, with figure-of-eight strokes, until it is dull all over."""
    p = Part("valve_disc", "Valve disc", "brass")
    y0, y1 = Y_DISC
    ch = DISC_CHAMFER
    prof = [(0.0, y0), (VALVE_R, y0), (VALVE_R, y1 - ch), (VALVE_R - ch, y1), (0.0, y1)]
    p.revolve("XY", ZS, geo.rounded(prof, 0.0), AXIS_SHAFT, "Disc")
    # The notch: right through, from NOTCH_R out through the rim. While it is over the port, air goes in.
    p.cut("XZ", y0, geo.arc_band(C, NOTCH_R, VALVE_R + 1.0, NOTCH[0], NOTCH[1], False), None, "Notch")
    # The recess and the relief: one pocket RECESS_DEPTH deep in the sealing face. The relief runs all round
    # the bore, over the column's shaft hole; the recess reaches out from it to just past the port's outer edge.
    p.hole("XZ", y0, C, 2 * RELIEF_R, RECESS_DEPTH, "Relief")
    p.cut("XZ", y0, sector(C, RECESS_R, RECESS[0], RECESS[1]), RECESS_DEPTH, "Recess")
    # The bore is only the 2 mm behind the relief, so that the disc can tilt to lie on its seat.
    p.hole("XZ", y1, C, PILOT4, None, "Bore", "negative")
    pegs = [geo.polar(C, DRIVE_R, a) for a in DRIVE_A]
    p.hole("XZ", y1, pegs, DRIVE_HOLE, DRIVE_DEPTH, "Drive holes", "negative")
    p.hole("XZ", y1 - DRIVE_DEPTH, pegs, DRIVE_HOLE, (DRIVE_HOLE - DRIVE_TIP) / 2, "Drive hole ends", "negative", taper=-45.0)
    back = geo.polar(C, 6.0, 0.0)
    p.write((back[0], y1, back[1]), "on its back, the sealing face up; no supports. Drill the bore #21 (4.04 mm) so it turns "
            "freely on the shaft; lap the sealing face flat on fine paper on glass")


def driver():
    """The valve driver: a hub clamped to the shaft by a set screw, with two arms whose pegs reach forward
    into the disc's back. The pegs are loose in their holes, so the disc can lift a little off its seat and
    tilt to lie flat on it; the front end of the hub, and of the set screw's boss level with it, is the only
    part that can touch the disc, if the disc lifts FLOAT. The arms are beside the notch, never over it, and
    so is the screw.

    It prints on its back, the pegs standing up.

    Setting the valve, with the cover off: a 3 mm rod through the three crank discs into the column holds
    the crank with the pistons together. A second 3 mm rod, 20 mm long, stands in the timing hole in the
    port face. Turn the disc clockwise (seen from the front; counter-clockwise seen from behind) until the
    trailing edge of its notch stops against that rod, and slide the driver on with its pegs in the disc's
    holes. The pegs are loose in their holes; turn the driver the same way, clockwise seen from the front,
    until its pegs press the disc against the rod, as they will push it when the engine runs, and tighten
    the set screw from the right (seen from the front). Take both rods out.

    To run the engine the other way, use the timing hole on the other side of the port face and turn the
    disc and the driver the other way against the rod: the disc is its own mirror image."""
    p = Part("valve_driver", "Valve driver", "brass")
    y0, y1 = Y_DRIVER
    p.disc("XZ", y1, C, DRV_HUB_D, DRIVER_T, "Hub", "negative")
    # the set screw's boss: square to the screw, so that the screw's top is flush with it when it bites the shaft
    a = math.radians(SET_A)
    u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    corners = [(C[0] + u[0] * r + n[0] * s * SET_BOSS_W / 2, C[1] + u[1] * r + n[1] * s * SET_BOSS_W / 2)
               for r, s in ((0.0, -1), (SET_R, -1), (SET_R, 1), (0.0, 1))]
    p.prism("XZ", y1, geo.rounded(corners, [0.0, 1.0, 1.0, 0.0]), DRIVER_T, "Set screw boss", "negative")
    for k, ang in enumerate(DRIVE_A):
        peg = geo.polar(C, DRIVE_R, ang)
        p.prism("XZ", y1, geo.bar([C, peg], DRV_ARM_W), DRV_ARM_T, "Arm %d" % (k + 1), "negative")
        p.disc("XZ", PEG_Y[1], peg, DRIVE_PEG, PEG_Y[1] - PEG_Y[0] - PEG_TIP, "Peg %d" % (k + 1), "negative")
        p.disc("XZ", PEG_Y[0] + PEG_TIP, peg, DRIVE_PEG, PEG_TIP, "Peg %d tip" % (k + 1), "negative", taper=-45.0)
    p.hole("XZ", y1, C, CLAMP4, None, "Bore", "negative")
    # Captive M3 hex nut slot opening straight UP from front face (Y = y0 = 19.5 -> 25.1, 1.0 mm solid floor on bed -> 0 overhang!)
    p.cut("XZ", y0 - 0.1, geo.rect((C[0] + 4.2, C[1] - NUT_AF / 2), (C[0] + 4.2 + NUT_T, C[1] + NUT_AF / 2), 0.0),
          (y1 - 1.0) - (y0 - 0.1), "Captive M3 nut slot")
    assert SET_A == 0.0, "the set screw's hole is drawn along +X"
    p.hole("YZ", C[0] + SET_R + 0.1, (SET_Y, C[1]), CLR, SET_R + 0.1, "Set screw bore", "negative")
    fastener("valve_driver", "set screw on the shaft", SET_SCREW, (C[0] + SET_R, SET_Y, C[1]), (1, 0, 0), washer=False)
    corner = geo.polar(C, DRV_HUB_D / 2 - 1.0, 270.0 + 10.0)
    p.write((corner[0], y1, corner[1]), "on its back, the pegs & captive nut slot up; no supports. Drop in an M3 hex nut "
            "(zero #21 drilling, zero PLA stripping!)")


def chest_cover():
    """Clear PETG chest cover printing on its back face at 0.12 mm layers (matching fit_test_tube!):
    - Bolted FROM THE REAR with 4 x M3 x 20 screws into column -> remove cover in 10 seconds to tune valve timing!
    - Deep 8.5 mm M8 x 1.25 barb socket in the raised top boss fits bought brass barbs OR the support-free printed barb!"""
    p = Part("chest_cover", "Chest cover", "clear", opacity=0.35)
    y0, y1 = Y_COVER
    h = COVER_HALF
    p.prism("XZ", y0, geo.rect((-h, ZS - h), (h, ZT), COVER_CORNER), y1 - y0, "Cover")
    p.hole("XZ", y0, C, 2 * CHEST_R, Y_CHEST - y0, "Chest")
    p.cut("XZ", y0, [geo.circle_segs(C, SEAL30[1] / 2), geo.circle_segs(C, SEAL30[0] / 2)], SEAL30[2], "O-ring groove")
    # Rear-bolted clearance holes + 45-deg self-supporting rear counterbores (prints on y1 = bed!)
    p.hole("XZ", y0 - 0.1, COVER_SCREWS, CLR, (y1 - y0) + 0.2, "Cover bolt holes")
    cb_d = 6.4
    p.hole("XZ", y1 + 0.1, COVER_SCREWS, cb_d, COVER_SINK + 0.1, "Cover screw counterbores", "negative")
    p.hole("XZ", y1 - COVER_SINK, COVER_SCREWS, cb_d, 0.5 * (cb_d - float(CLR)), "Counterbore roofs", "negative", taper=-45.0)
    for x, z in COVER_SCREWS:
        fastener("chest_cover", "chest cover to column", "M3 x 20", (x, y1 - COVER_SINK, z), (0, 1, 0), washer=False)
    # Rear 624ZZ bearing pocket
    pocket = BRG_FIT + B624[1]
    p.hole("XZ", y1, C, pocket, y1 - Y_BRG_R[0], "Bearing pocket", "negative")
    end = float(pocket) - 2 * BRG_LEDGE
    p.hole("XZ", Y_BRG_R[0], C, end, 0.5 * (end - EXH_HOLE), "Bearing pocket end", "negative", taper=-45.0)
    p.hole("XZ", Y_CHEST, C, EXH_HOLE, None, "Shaft and push-out hole")
    p.hole("XZ", y1, C, pocket + 2 * MOUTH_CHAMFER, MOUTH_CHAMFER, "Bearing pocket mouth", "negative", taper=-45.0)
    # Deep 8.5 mm M8 x 1.25 barb socket in raised top boss
    p.hole("XY", ZT, (0.0, Y_BARB), SOCKET_D, THREAD_LEN + SOCKET_FLOOR, "Barb socket", "negative")
    p.thread((SOCKET_D / 2, Y_BARB, ZT - THREAD_LEN / 2), THREAD_IN, "Barb socket thread")
    z_inlet = ZT - THREAD_LEN - SOCKET_FLOOR
    p.hole("XY", z_inlet, (0.0, Y_BARB), INLET_HOLE, z_inlet - (ZS + CHEST_R - 1.0), "Inlet", "negative")
    p.write((h - 6.0, y1, ZS), "clear PETG, on its back at 0.12 mm layers (matches fit_test_tube!); no supports. Press the "
            "624ZZ in from behind; bolts from the rear with 4 x M3 x 20 for 10-second valve access")


def seal_washer():
    """The seal washer floats on the shaft. The chest's air presses it on the chest's floor."""
    p = Part("seal_washer", "Seal washer", "brass")
    p.disc("XZ", Y_SEAL[1], C, SEAL_D, SEAL_T, "Washer", "negative", hole=PILOT4)
    p.write((SEAL_D / 2 - 1.5, Y_SEAL[1], ZS), "flat, on the face that seals; no supports. Put a smear of grease on it")

    # Printed 0.24 mm valve timing spacer shim (replaces folded notebook paper when setting valve_driver!)
    sh = Part("valve_shim", "Valve float shim (0.24 mm)", "brass")
    sx, sy = 45.0, 110.0
    sh.prism("XY", 0.0, geo.rect((sx - 7.0, sy - 11.0), (sx + 7.0, sy + 11.0), 2.0), 0.24, "Shim")
    sh.cut("XY", -0.1, geo.bar([(sx, sy - 12.0), (sx, sy)], 4.8), 0.5, "Shaft U-slot")
    sh.write((sx, sy + 7.0, 0.0), "flat (2 layers at 0.12 mm); slip over shaft behind valve_disc when clamping valve_driver")


def barb(name, title, at, z0, ridges, bore, turn):
    """100% support-free flat-bottomed M8 x 1.25 hose barb (zero dual-filament PETG tree-support plate!
    Or swap directly for any bought brass M8 x 1.25 barb — chest_cover's 8.5 mm socket fits both!)."""
    p = Part(name, title, "brass")
    bx, by = at
    zh = z0 + 4.5                           # top of the hexagon
    r_t = THREAD_OUT[0] / 2
    prof = [(bore / 2, z0 - THREAD_LEN), (r_t - 0.5, z0 - THREAD_LEN), (r_t, z0 - THREAD_LEN + 0.5), (r_t, z0),
            (4.8, z0), (4.8, zh)]
    prof += [(max(r, bore / 2 + BARB_WALL) if r > bore / 2 else r, zh + d) for d, r in ridges]
    p.revolve("XZ", by, geo.rounded([(bx + r, z) for r, z in prof], 0.0),
              {"origin": [bx, by, 0.0], "dir": [0.0, 0.0, 1.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("XY", z0, geo.rounded([geo.polar((bx, by), corner, 60.0 * k) for k in range(6)], 0.0), zh - z0, "Hexagon",
            holes=[((bx, by), bore)])
    p.thread((bx + r_t, by, z0 - THREAD_LEN / 2), THREAD_OUT[1], "Thread")
    # Flat print-bed facet sliced 2.8 mm from axis on the -Y side (leaves full 4.5 mm bore + crisp ridges + 0 supports!)
    y_flat = by - 3.35
    p.cut("XZ", y_flat - 6.0, geo.rect((bx - 8.0, z0 - THREAD_LEN - 1.0), (bx + 8.0, zh + 16.0), 0.0),
          6.0, "Support-free bed flat")
    p.write((bx, y_flat, z0 + 2.2), "flat on shaved side facet; 100% support-free! (Or use a bought brass M8 x 1.25 barb)")


def hardware():
    b = Part("bearing_rear", "Bearing 624ZZ, rear", "steel", hardware=True)
    b.disc("XZ", Y_BRG_R[0], C, B624[1], B624[2], "Bearing", hole=B624[0])
    b.write(None, "624ZZ, 4 x 13 x 5")
    # The O-ring as it lies squeezed in its groove, flattened to its depth (less a hair each side, so the clash check
    # sees it touch nothing): a round 2 mm section would overlap the groove and the column by half a millimetre.
    o = Part("oring_cover", "O-ring 30 x 2, chest cover", "rubber", hardware=True)
    hair = 0.02
    r0 = SEAL30[0] / 2 + hair
    o.revolve("XY", ZS, geo.rect((r0, Y_PORT + hair), (r0 + ORING_SQUASHED[0], Y_PORT + SEAL30[2] - hair), ORING_SQUASHED[1]),
              AXIS_SHAFT, "O-ring")
    o.write(None, "O-ring 30 x 2 (30 mm inside, 2 mm thick), greased, in the cover's groove")


def build():
    disc()
    driver()
    chest_cover()
    seal_washer()
    barb("barb", "Hose barb", (0.0, Y_BARB), ZT, BARB_RIDGES, BARB_BORE, BARB_TURN)
    hardware()
