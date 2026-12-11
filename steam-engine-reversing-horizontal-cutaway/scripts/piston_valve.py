"""What moves inside the cylinder: the piston on its rod, the D slide valve, the glands, the air inlet."""
from layout import *  # noqa: F401,F403

GLAND_END = -160.5          # outer end of the valve rod gland


def piston():
    xc = wrist() - kin.ROD
    x0 = xc - PISTON_LEN / 2
    p = Part("piston", "Piston", "steel")
    p.disc("YZ", x0, (0.0, ZA), BORE - 2 * PISTON_GAP, PISTON_LEN, "Piston")
    p.cut("XZ", Y_FACE + PISTON_GAP, geo.rect((x0 - 1.0, ZA - BORE), (x0 + PISTON_LEN + 1.0, ZA + BORE)), BORE,
          "Flat toward the glass", "negative")
    # The rod bottoms in a blind socket: that sets the piston on the rod with nothing to measure.
    p.hole("YZ", x0 + PISTON_LEN, (0.0, ZA), PRESS, xc + PISTON_LEN / 2 - (xc - 4.0), "Rod socket", "negative")
    p.write((x0, 5.0, ZA + 6.0), "on its head end, rod socket upward")

    rod = Part("piston_rod", "Piston rod", "steel", hardware=True)
    rod.disc("YZ", xc - 4.0, (0.0, ZA), 4.0, kin.ROD, "Rod 4 mm steel")
    rod.write(None, "4 mm steel rod, 82 mm long")


def glands():
    p = Part("gland_piston", "Piston rod gland", "brass")
    prof = geo.segment((0.0, ZA), 3.9, abs(Y_FACE), 180.0)
    p.prism("YZ", BORE_X1 + 1.6, prof, 3.4, "Gland", holes=[((0.0, ZA), 4.2)])
    p.write((BORE_X1 + 1.6, 1.0, ZA + 3.0), "on its end face")

    # The valve spindle has no other guide, so its gland is a bush 12 mm long: the spindle cannot
    # tilt more than a degree in it, and the long, close passage leaks very little.
    v = Part("gland_valve", "Valve rod gland", "brass")
    c = (0.0, Z_VALVE)
    v.disc("YZ", -172.4, c, 6.8, 2.4, "Spigot")
    v.disc("YZ", -170.0, c, 9.2, 1.5, "Flange")
    v.disc("YZ", -168.5, c, 9.2, 1.7, "Shoulder", taper=-45.0)
    v.disc("YZ", -166.8, c, 5.6, GLAND_END - (-166.8), "Neck")
    v.cut("XZ", Y_FACE, geo.rect((-173.0, Z_VALVE - 6.0), (GLAND_END + 1.0, Z_VALVE + 6.0)), 6.0,
          "Flat toward the glass", "negative")
    v.hole("YZ", -172.4, c, 3.2, None, "Spindle bore")
    v.write((GLAND_END, 0.0, Z_VALVE + 2.2), "on the end of its neck, with a brim")


def valve():
    xv = XV0 + POSE["xv"]
    half = EXH_HALF + BRIDGE_W + PORT_W          # valve half length
    cav = EXH_HALF + BRIDGE_W                    # exhaust cavity half length
    top = Z_VALVE + 3.5
    p = Part("valve", "Slide valve", "brass")
    pts = [(xv - half, Z_PORT), (xv + half, Z_PORT), (xv + half, top), (xv + 2.6, top), (xv + 2.6, Z_PORT + 4.0),
           (xv - 2.6, Z_PORT + 4.0), (xv - 2.6, top), (xv - half, top)]
    p.prism("XZ", Y_FACE + 0.2, geo.rounded(pts, 0.0), 11.6, "D valve")
    # The exhaust cavity shows in section at the front but stops 1.2 mm short of the back, so chest
    # pressure cannot blow round the back of the valve straight into the exhaust.
    p.cut("XZ", Y_FACE + 0.2, geo.rect((xv - cav, Z_PORT - 0.5), (xv + cav, Z_PORT + 2.5)), 10.4, "Exhaust cavity")
    # The spindle lies in a step that is open to the front and to the top. It pushes the valve along
    # through the driver but cannot carry it: however the spindle sits in its gland, the valve stays
    # down on the port face. The step is deep enough that the valve can also settle against the glass,
    # where chest pressure pushes it (its cavity is open at the front and closed at the back).
    p.cut("XZ", Y_FACE + 0.2, geo.rect((xv - half - 1, Z_VALVE - 1.7), (xv + half + 1, top + 1.0)), 5.0,
          "Spindle saddle")
    p.write((xv, Y_FACE + 11.8, Z_PORT + 3.3), "flat on its back")

    d = Part("valve_driver", "Valve driver", "brass")
    d.prism("XZ", Y_FACE + 0.4, geo.rect((xv - 2.5, Z_PORT + 4.2), (xv + 2.5, top - 0.7)), 9.0, "Driver block")
    d.hole("YZ", xv - 2.5, (0.0, Z_VALVE), PRESS3, None, "Spindle hole")
    d.write((xv, Y_FACE + 9.4, Z_VALVE + 2.0), "flat")

    kx = POSE["K"][0]
    sp = Part("valve_spindle", "Valve spindle", "steel", hardware=True)
    sp.disc("YZ", xv - 4.0, (0.0, Z_VALVE), 3.0, (kx + 4.0) - (xv - 4.0), "Spindle 3 mm steel")
    sp.write(None, "3 mm steel rod, %.0f mm long" % ((kx + 4.0) - (xv - 4.0)))

    k = Part("valve_knuckle", "Valve knuckle", "steel")
    top = Z_VALVE + 7.2          # tall enough for a clamp screw down onto the spindle
    k.prism("XZ", 3.0, geo.rect((kx - 4.0, Z_VALVE - 3.5), (kx + 4.0, top), 1.0), 6.0, "Block", "negative")
    k.disc("XZ", -3.0, (kx, Z_VALVE), 8.0, -3.0 - Y_L3[1], "Standoff", "negative")
    k.disc("XZ", Y_L3[1], (kx, Z_VALVE), PIN, 3.2, "Rod pin", "negative")
    k.hole("XZ", Y_L3[1] - 3.2, (kx, Z_VALVE), TAP, 10.0, "Pin screw")
    k.hole("YZ", kx - 4.0, (0.0, Z_VALVE), 3.1, None, "Spindle hole")       # slides: this is the valve adjustment
    k.hole("XY", top, (kx, 0.0), TAP, 6.0, "Clamp screw", "negative")
    fastener("valve_knuckle", "valve spindle clamp", "M3 x 6", (kx, 0.0, top), (0, 0, 1), washer=False)
    fastener("valve_knuckle", "radius rod", "M3 x 8", (kx, Y_L3[1] - 3.2, Z_VALVE), (0, -1, 0))
    k.write((kx, 3.0, Z_VALVE), "block down, pin upright")


INLET_TURN = -57.0           # the barb turned so its thread meets the socket's as a screwed-in one does
                            # (found by trying each turn against the socket)


def barb():
    """The air inlet: a hose barb that screws into the boss on the cylinder's head end, the same as the
    spill valve's. It prints on its side, on a flat of the hexagon, so that its layers run along it and a
    knock cannot split them apart; PETG supports under it."""
    p = Part("barb", "Inlet barb", "brass")
    zc, yc, x0 = Z_VALVE, 3.0, INLET_FACE
    xh = x0 - 4.0                           # the hexagon, outside the boss
    r_t = THREAD_OUT[0] / 2
    prof = [(x0 + THREAD_LEN, 1.5), (x0 + THREAD_LEN, r_t - 0.5), (x0 + THREAD_LEN - 0.5, r_t), (x0, r_t),
            (x0, 4.5), (xh, 4.5)] + [(xh - d, r) for d, r in BARB_RIDGES]
    p.revolve("XZ", yc, geo.rounded([(x, zc + r) for x, r in prof], 0.0),
              {"origin": [0.0, yc, zc], "dir": [1.0, 0.0, 0.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("YZ", xh, geo.rounded([geo.polar((yc, zc), corner, 60.0 * k) for k in range(6)], 0.0), x0 - xh, "Hexagon",
             holes=[((yc, zc), 3.0)])
    p.thread((x0 + THREAD_LEN / 2, yc, zc + r_t), THREAD_OUT[1], "Thread")
    p.raw("solid.move", bodies=[p.title], angle=INLET_TURN, axis=[1.0, 0.0, 0.0], origin=[0.0, yc, zc],
          name="Screwed home")
    flat = geo.polar((yc, zc), BARB_HEX / 2 - 0.01, 90.0 + INLET_TURN)
    p.write((xh + 2.0, flat[0], flat[1]), "on its side, on a flat of the hexagon, PETG supports under it")


def thread_test():
    """A slice of a threaded socket, to try a barb in before printing the cylinder or the spill valve.
    It is not part of the engine."""
    p = Part("thread_test", "Thread test", "brass")
    c, h = (200.0, 0.0), THREAD_LEN + 1.0
    p.prism("XY", 0.0, geo.rect((c[0] - 8.0, c[1] - 8.0), (c[0] + 8.0, c[1] + 8.0), 2.0), h, "Block")
    p.hole("XY", 0.0, c, 6.8, None, "Socket")
    p.thread((c[0] + 3.4, c[1], h / 2), THREAD_IN, "Socket thread")
    p.write((c[0] + 6.0, c[1] + 6.0, 0.0), "flat")


def build():
    piston()
    glands()
    valve()
    barb()
    thread_test()
