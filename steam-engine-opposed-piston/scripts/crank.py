"""The crank: three discs on the shaft's front end, like the book's stack of eccentrics and washers, but
with a ball bearing between each pair. The hub carries the rear spigot, the web is clamped on that
spigot and carries the front one, and the cap closes the front. Each spigot holds a 687 bearing pressed
into an eccentric rod's big end; each rod's small end is a fork round its rocker arm, made of the rod's
own end and a loose cheek.

A plain eccentric in a printed strap would rub at 10 mm radius to turn a 4.76 mm throw, and lose most of
the work. A ball bearing can't go round the shaft at that throw, so the throws stand on spigots, off to
the side of the shaft, and the shaft stops inside the hub."""
from layout import *  # noqa: F401,F403

C = (0.0, ZS)
E1, E2 = throw(1), throw(2)     # the rear spigot (it works the right arm) and the front one, at inner dead centre
RIB = float(GRIP)
KEY_H = 2.4                     # full double-D spigot key height (5x shear area of old 1.4 mm lugs!)
MOUTH = 0.3                     # the chamfer round the mouth of a fit that lies on the bed, where the first layers spread
SET_SCREW = "M3 x 8"            # captive-nut M3 x 8 set screw on shaft flat (consolidated SKU, zero PLA stripping!)
SET_PAD_Z = ZS + 9.4            # flat seat for M3 x 8 screw (9.4 - 8.0 = 1.4 < 1.6 shaft flat -> solid clamp!)
ROD_EYE = 9.75                  # outside radius of a rod's big end, round its bearing
ROD_END = 4.5                   # ... and of its small end, round the pin (the book's, times S, is 4.76)
ROD_W = (8.0, 7.0)              # the rod's width where it leaves the big end and where it reaches the small one
ROD_FILLET = 4.0                # the curves that join it to its two ends
HEAD_SINK = (6.4, 1.5)          # counterbore for M3 x 20 web screw head (zero washer -> tip stops 0.8 mm inside hub!)
PAD = (8.5, 15.5)               # the fork's root on the rod: from, to, measured from the pin toward the crank
CHEEK_SCREW = 12.0              # the screw that holds the cheek to it, from the pin


def grip(p, y, c, length, direction, sfx):
    """A spigot for a 687: a core clear of the bearing's bore, and three ribs the inner ring presses over."""
    name = "Spigot" + sfx
    p.disc("XZ", y, c, GRIP, length, name, direction)
    half = math.degrees(math.asin(GRIP_RIB_W / 2 / (RIB / 2)))
    gap = geo.arc_band(c, SPIGOT_D / 2, RIB / 2 + 1.0, 90.0 + half, 210.0 - half, False)
    p.cut("XZ", y, gap, length, "Grip gap" + sfx, direction)
    p.pattern("Grip gap" + sfx, 3, {"origin": [r4(c[0]), 0.0, r4(c[1])], "dir": [0.0, 1.0, 0.0]}, "Grip gaps" + sfx)


def dd_key(p, y, c, sfx):
    """Full Ø 6.6 mm double-D key (5.0 mm across flats, 2.4 mm tall) on a spigot's end — 5x stronger in
    shear than the old 1.4 mm isolated lugs, printing as one solid continuous ring around the M3 bolt!"""
    p.prism("XZ", y + 0.2, geo.double_d(c, KEY_D / 2, KEY_AF, 0.0), KEY_H + 0.2, "Double-D key" + sfx, "negative")


def dd_pocket(p, y, c, depth, name, conical_roof=False):
    """Blind double-D pocket in crank_web or crank_cap (no through-slot -> zero loose washers needed!).
    When conical_roof=True (pocket opens downward onto the bed in crank_web), adds a self-supporting
    45° cone above the pocket ceiling down to the M3 clearance bore -> 0 overhang, 0 open STL edges!"""
    p.cut("XZ", y + 0.1, geo.double_d(c, (KEY_D + 0.2) / 2, float(KEY_SLOT), 0.0), depth + 0.1, name, "negative")
    if conical_roof:
        # Slightly wider (+0.16 mm) & 0.08 mm overlapped start -> zero coincident B-rep seams, 0 open STL edges!
        d_cone = KEY_D + 0.36
        p.hole("XZ", y - depth + 0.08, c, d_cone, 0.5 * (d_cone - float(CLR)), name + " roof",
               "negative", taper=-45.0)


def disc(p, y_back, t, name, chamfer=0.6):
    """A crank disc: turned about the shaft, its rim's edges broken."""
    r = DISC_D / 2
    prof = [(0.0, y_back), (r - chamfer, y_back), (r, y_back - chamfer), (r, y_back - t + chamfer), (r - chamfer, y_back - t),
            (0.0, y_back - t)]
    p.revolve("XY", ZS, geo.rounded(prof, 0.0), AXIS_SHAFT, name)


def timing_hole(p, y):
    p.hole("XZ", y, (0.0, ZS - TIMING_R), TIMING_PIN, None, "Timing pin hole")


def hub():
    """Prints standing on its hub: a 45 degree cone carries the disc, and the spigot + double-D key stand up!
    Uses a captive M3 hex nut + M3 x 8 set screw on a printed 4.15 mm slip-and-clamp bore (NO #22 drill!)."""
    p = Part("crank_hub", "Crank hub", "brass")
    r, rh = DISC_D / 2, HUB_D / 2
    prof = [(0.0, Y_HUB), (rh, Y_HUB), (rh, Y_HUB - HUB_CYL), (r, Y_A[1]), (r, Y_A[0] + 0.6), (r - 0.6, Y_A[0]), (0.0, Y_A[0])]
    p.revolve("XY", ZS, geo.rounded(prof, 0.0), AXIS_SHAFT, "Hub and disc")
    r0, r1 = RING624 / 2, rh - 2.3
    revolve_cut(p, "XY", ZS, geo.rounded([(r0, Y_HUB + 0.01), (r1, Y_HUB + 0.01), (0.5 * (r0 + r1), Y_HUB - 0.5 * (r1 - r0))], 0.0),
                AXIS_SHAFT, "Bearing relief")
    p.hole("XZ", Y_HUB + 0.1, C, CLAMP4, (Y_HUB - Y_A[0]) + 0.1, "Shaft bore", "negative")
    p.disc("XZ", Y_A[0], E1, RING687, STEP, "Inner ring seat", "negative")
    tip = Y_BRG1[0] + 0.1
    grip(p, Y_BRG1[1], E1, Y_BRG1[1] - tip, "negative", "")
    dd_key(p, tip, E1, "")
    p.hole("XZ", tip - KEY_H - 0.1, E1, CLR, Y_A[1] - (tip - KEY_H - 0.1), "Web screw")
    p.hole("XZ", Y_A[1], E1, TAP, Y_HUB - Y_A[1] - 0.6, "Web screw thread")
    # Captive M3 hex nut slot opening cleanly from the back hub face (Y_HUB = -5.0 -> -12.3, 2.65 mm micro-bridge!)
    p.cut("XZ", Y_HUB + 0.1, geo.rect((-NUT_AF / 2, ZS + 4.3), (NUT_AF / 2, ZS + 4.3 + NUT_T), 0.0),
          7.4, "Captive M3 nut slot", "negative")
    # Circular Ø 6.4 mm head counterbore down to SET_PAD_Z (zero flat overhang ceiling on the cone!)
    p.hole("XY", ZS + r + 1.0, (0.0, HUB_SET_Y), 6.4, (ZS + r + 1.0) - SET_PAD_Z, "Set screw head room", "negative")
    p.hole("XY", SET_PAD_Z + 0.1, (0.0, HUB_SET_Y), CLR, SET_PAD_Z - (ZS + 1.5), "Set screw bore", "negative")
    fastener("crank_hub", "set screw on the shaft's flat", SET_SCREW, (0.0, HUB_SET_Y, SET_PAD_Z), (0, 0, 1), washer=False)
    timing_hole(p, Y_A[0])
    p.write((rh - 1.0, Y_HUB, ZS), "standing on its hub, spigot up; no supports. Slip an M3 hex nut into the rear slot "
            "(zero #22 drilling needed!) and tap the web screw hole M3")


def web():
    p = Part("crank_web", "Crank web", "brass")
    disc(p, Y_B[1], DISC_B_T, "Web")
    r0, r1 = RING687 / 2, B687[1] / 2 + 0.6
    revolve_cut(p, "XY", ZS, geo.rounded([(E1[0] + r0, Y_B[1] + 0.01), (E1[0] + r1, Y_B[1] + 0.01),
                                          (E1[0] + 0.5 * (r0 + r1), Y_B[1] - 0.5 * (r1 - r0))], 0.0),
                {"origin": [r4(E1[0]), 0.0, r4(ZS)], "dir": [0.0, 1.0, 0.0]}, "Bearing relief")
    dd_pocket(p, Y_B[1], E1, KEY_H + 0.2, "Double-D pocket")
    p.hole("XZ", Y_B[0] - 0.1, E1, CLR, DISC_B_T + 0.2, "Web screw hole")
    p.hole("XZ", Y_B[0] - 0.1, E1, HEAD_SINK[0], HEAD_SINK[1] + 0.1, "Web screw head")
    head = Y_B[0] + HEAD_SINK[1]
    fastener("crank_web", "web to hub", "M3 x 20", (E1[0], head, E1[1]), (0, -1, 0), washer=False)
    p.disc("XZ", Y_B[0], E2, RING687, STEP, "Inner ring seat", "negative")
    tip = Y_BRG2[0] + 0.1
    grip(p, Y_BRG2[1], E2, Y_BRG2[1] - tip, "negative", " 2")
    dd_key(p, tip, E2, " 2")
    # 6.0 mm thick web -> M3 x 12 cap screw stops 3.2 mm INSIDE crank_web (32x larger safety margin to ecc_rod_r!)
    seat = Y_B[0] - STEP
    p.hole("XZ", tip - KEY_H - 0.1, E2, CLR, seat - (tip - KEY_H - 0.1), "Cap screw")
    p.hole("XZ", seat, E2, TAP, 4.5, "Cap screw thread")
    timing_hole(p, Y_B[0])
    p.write((10.0, Y_B[1], ZS - 6.0), "back down, spigot up; no supports. Tap the cap screw hole M3; double-D pocket "
            "engages hub key cleanly without shake")


def cap():
    p = Part("crank_cap", "Crank cap", "brass")
    disc(p, Y_C[1], DISC_C_T, "Cap")
    p.disc("XZ", Y_C[1], E2, RING687, STEP, "Inner ring seat")
    dd_pocket(p, Y_C[1] + STEP, E2, KEY_H + 0.2, "Double-D pocket")
    p.hole("XZ", Y_C[0] - 0.1, E2, CLR, DISC_C_T + STEP + 0.2, "Cap screw hole")
    fastener("crank_cap", "cap to web", "M3 x 12", (E2[0], Y_C[0], E2[1]), (0, -1, 0), washer=False)
    timing_hole(p, Y_C[0])
    p.write((-8.0, Y_C[0], ZS), "front down; no supports. Blind double-D pocket needs zero loose washer; M3 x 12 cap screw "
            "stops 3.2 mm clear of the rear eccentric rod")


def rod(side):
    """An eccentric rod, its bearing, the loose cheek of its fork and the pin through the arm. The right
    arm's rod lies behind its arm, the left arm's in front: one print, turned round.

    The rod is thinner than its bearing is wide. The bearing is pressed in until it is level with the face
    the rod was printed on, the one away from its arm, and so stands proud of the other face."""
    right = side > 0
    sfx = "r" if right else "l"
    e = E1 if right else E2
    m = linkage(PHI0, side)["M"]
    far, near = Y_ROD1 if right else Y_ROD2               # the rod's faces: away from its arm (it prints on this one), toward it
    back = max(far, near)
    toward = -1.0 if right else 1.0                       # the way from the rod to its arm, along Y
    arm_far = Y_ARMS[0] if right else Y_ARMS[1]           # the arm's face away from the rod
    cheek0 = arm_far + toward * FORK_GAP                  # the cheek's face toward the arm
    cheek1 = cheek0 + toward * CHEEK_T
    way = "negative" if right else "positive"
    u = -side                                             # from the pin toward the crank, along X

    p = Part("ecc_rod_" + sfx, "Eccentric rod, %s" % ("right" if right else "left"), "steel")
    pocket = BRG_FIT + B687[1]
    p.prism("XZ", back, geo.dogbone(e, ROD_EYE, m, ROD_END, ROD_W[0], ROD_W[1], ROD_FILLET), ROD_T, "Rod", "negative",
            holes=[(e, pocket), (m, RUN3)])
    p.hole("XZ", far, e, pocket + 2 * MOUTH, MOUTH, "Bearing pocket mouth", way, taper=-45.0)
    pad = geo.rect((m[0] + u * PAD[0], ZS - 3.5), (m[0] + u * PAD[1], ZS + 3.5), 0.0)
    p.prism("XZ", near, pad, abs(cheek0 - near), "Fork root", way)
    sc_at = (m[0] + u * CHEEK_SCREW, ZS)
    p.hole("XZ", cheek0, sc_at, TAP, None, "Cheek screw thread", "positive" if right else "negative")
    if right:
        p.write((0.5 * (e[0] + m[0]), far, ZS), "flat, the fork's root up; no supports. Print two. Lay a 687ZZ on the bench "
                "and press the big end down over it, the face that lay on the bed first, until that face meets the bench: "
                "the bearing is then level with it. Drill the pin hole #31; tap the cheek screw's hole M3")
    else:
        p.write(None, copy_of="ecc_rod_r")

    k = Part("rod_cheek_" + sfx, "Fork cheek, %s" % ("right" if right else "left"), "steel")
    k.prism("XZ", cheek0, geo.bar([sc_at, m], 2 * ROD_END - 1.0), CHEEK_T, "Cheek", way, holes=[(m, RUN3), (sc_at, CLR)])
    fastener("rod_cheek_" + sfx, "fork cheek", "M3 x 12", (sc_at[0], cheek1, ZS), (0, toward, 0), washer=False)
    if right:
        k.write((m[0] - 3.0, cheek0, ZS + 2.0), "flat; no supports. Print two. Drill the pin hole #31")
    else:
        k.write(None, copy_of="rod_cheek_r")

    b = Part("bearing_rod_" + sfx, "Bearing 687ZZ, %s rod" % ("right" if right else "left"), "steel", hardware=True)
    y0 = Y_BRG1[1] if right else Y_BRG2[1]
    b.disc("XZ", y0, e, B687[1], B687[2], "Bearing", "negative", hole=B687[0])
    b.write(None, "687ZZ, 7 x 14 x 5")

    lo, hi = min(cheek1, far), max(cheek1, far)
    pin = Part("pin_mid_" + sfx, "Middle pin, %s" % ("right" if right else "left"), "steel", hardware=True)
    pin.disc("XZ", hi - 0.1, m, 3.0, hi - lo - 0.2, "Pin 3 mm rod", "negative")
    pin.write(None, "3 mm steel rod, %.1f mm long, ends eased: pressed into the arm's middle hole through the fork, with "
              "the cheek's screw still loose" % (hi - lo - 0.2))


def shaft():
    s = Part("shaft", "Shaft", "steel", hardware=True)
    s.disc("XZ", SHAFT[0], C, B624[0], SHAFT_L, "Shaft 4 mm rod")
    # the flats for the two set screws, both uppermost when the pistons are together
    depth, length = SHAFT_FLAT
    for y, name in ((HUB_SET_Y, "Flat for the crank hub"), (FLY_SET_Y, "Flat for the flywheel")):
        s.cut("XY", ZS + B624[0] / 2 - depth, geo.rect((-3.0, y - length / 2), (3.0, y + length / 2), 0.0), 1.0, name)
    s.write(None, "4 mm steel or brass rod, %.0f mm long, ends eased. File two flats on the same side of it, each %.0f mm long "
            "and %.1f deep (the rod then measures %.1f across the flat): one with its middle %.1f mm from the front end, for "
            "the crank hub's set screw, the other %.1f mm from the rear end, for the flywheel's"
            % (SHAFT_L, length, depth, B624[0] - depth, HUB_SET_Y - SHAFT[0], SHAFT[1] - FLY_SET_Y))
    b = Part("bearing_front", "Bearing 624ZZ, front", "steel", hardware=True)
    b.disc("XZ", Y_BRG_F[0], C, B624[1], B624[2], "Bearing", hole=B624[0])
    b.write(None, "624ZZ, 4 x 13 x 5")


def build():
    hub()
    web()
    cap()
    rod(1)
    rod(-1)
    shaft()
