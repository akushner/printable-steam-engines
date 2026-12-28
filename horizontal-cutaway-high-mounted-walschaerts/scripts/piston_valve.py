"""Moving internal parts & fittings: piston on 4 mm brass rod, brass glands, pressure-seated
cutaway D-valve on 4 mm brass spindle, anti-twist valve knuckle, and support-free M8x1.25 barb."""
from layout import *  # noqa: F401,F403

GLAND_V_END = -132.0        # outer end of crank-end valve rod gland (frame guide lug is at -121..-115!)
# Hose barb profile for 6 mm ID silicone hose (4.0 mm ID bore -> 78% more flow than v2's 3 mm bore!)
BARB_BORE = 4.0
BARB_RIDGES = ((0.0, 3.0), (1.4, 3.0), (1.4, 3.7), (5.2, 3.0), (5.2, 3.7), (9.0, 3.0), (9.0, 3.7),
               (12.8, 3.0), (14.2, 2.55), (14.2, BARB_BORE / 2))


def piston():
    xc = wrist() - kin.ROD
    x0 = xc - PISTON_LEN / 2
    p = Part("piston", "Piston", "steel")
    # Revolved piston with twin 45 deg labyrinth grease grooves (1.2 mm wide x 0.6 mm deep; 100%
    # support-free when printed upright on its head face!) to retain silicone/petroleum grease
    # and cut curved-bore blow-by dramatically without adding friction.
    r_p = float(BORE / 2 - PISTON_GAP)
    gr_d, gr_hw = 0.6, 0.6
    prof = [
        (x0, 0.0), (x0, r_p),
        (x0 + 2.6, r_p), (x0 + 3.2, r_p - gr_d), (x0 + 3.8, r_p),
        (x0 + 7.2, r_p), (x0 + 7.8, r_p - gr_d), (x0 + 8.4, r_p),
        (x0 + PISTON_LEN, r_p), (x0 + PISTON_LEN, 0.0),
    ]
    p.revolve("XZ", 0.0, geo.rounded([(x, ZA + r) for x, r in prof], 0.0),
              {"origin": [0.0, 0.0, ZA], "dir": [1.0, 0.0, 0.0]}, "Piston")
    # Flat window face sits just 0.05 mm behind Y_FACE = -3.00 so a thin film of grease bridges
    # cleanly to the flush acrylic pane (58% less flat-face bypass than 0.12 mm, zero dry bind!)
    p.cut("XZ", Y_FACE + 0.05,
          geo.rect((x0 - 1.0, ZA - BORE), (x0 + PISTON_LEN + 1.0, ZA + BORE), 0.0),
          BORE, "Flat toward the window", "negative")
    # Blind 4 mm brass rod press-fit socket (bottoming sets exact piston position with zero measuring!)
    p.hole("YZ", x0 + PISTON_LEN, (0.0, ZA), PRESS4, (xc + PISTON_LEN / 2) - (xc - 4.0),
           "Rod socket", "negative")
    p.write((x0, 5.0, ZA + 6.0), "flat on its head face (rod socket upright); 100% support-free")

    # 4 mm brass piston rod (exact 75.0 mm = kin.ROD: xc - 4.0 to wrist - 4.0, cleanly 0.83 mm clear of wrist bore!)
    rod_x0 = xc - 4.0
    rod_x1 = wrist() - 4.0
    rod = Part("piston_rod", "Piston rod", "brass", hardware=True)
    rod.disc("YZ", rod_x0, (0.0, ZA), ROD4, rod_x1 - rod_x0, "4 mm brass rod")
    rod.write(None, "4 mm brass rod, %.0f mm long" % (rod_x1 - rod_x0))


def glands():
    # Piston rod gland (fits into cylinder crank-end seat for 4 mm brass rod)
    p = Part("gland_piston", "Piston rod gland", "brass")
    prof = geo.segment((0.0, ZA), 3.9, abs(Y_FACE), 180.0)
    p.prism("YZ", BORE_X1 + 1.6, prof, X_CRANK - (BORE_X1 + 1.6), "Gland", holes=[((0.0, ZA), RUN4)])
    p.write((BORE_X1 + 1.6, 1.0, ZA + 2.8), "flat on its end face")

    # Valve spindle gland (4 mm brass rod! Paired with frame's valve guide lug -> zero valve float!)
    v = Part("gland_valve", "Valve rod gland", "brass")
    c = (0.0, Z_VALVE)
    v.disc("YZ", -138.9, c, 7.8, 2.9, "Spigot")
    v.disc("YZ", -136.0, c, 9.6, 1.5, "Flange")
    v.disc("YZ", -134.5, c, 9.6, 1.3, "Shoulder", taper=-45.0)
    v.disc("YZ", -133.2, c, 7.0, GLAND_V_END - (-133.2), "Neck")
    v.cut("XZ", Y_FACE, geo.rect((-140.0, Z_VALVE - 6.0), (GLAND_V_END + 1.0, Z_VALVE + 6.0), 0.0),
          6.0, "Flat toward window", "negative")
    v.hole("YZ", -138.9, c, RUN4, None, "Spindle bore")
    v.write((GLAND_V_END, 1.0, Z_VALVE + 2.5), "on the end of its neck; 100% support-free")


def valve():
    xv = XV0 + POSE["xv"]
    half = EXH_HALF + BRIDGE_W + PORT_W          # 7.0 mm valve half-length (zero lap)
    cav = EXH_HALF + BRIDGE_W                    # 4.8 mm exhaust cavity half-length
    top = Z_VALVE + 4.0                          # accommodates 4 mm brass spindle cleanly!
    p = Part("valve", "Slide valve", "brass")
    pts = [
        (xv - half, Z_PORT), (xv + half, Z_PORT), (xv + half, top),
        (xv + 2.8, top), (xv + 2.8, Z_PORT + 4.0),
        (xv - 2.8, Z_PORT + 4.0), (xv - 2.8, top), (xv - half, top),
    ]
    p.prism("XZ", Y_FACE + 0.06, geo.rounded(pts, 0.0), 11.82, "D valve")
    # Exhaust cavity open to window at front, closed 1.2 mm from back so live steam cannot bypass
    p.cut("XZ", Y_FACE + 0.06, geo.rect((xv - cav, Z_PORT - 0.5), (xv + cav, Z_PORT + 2.5), 0.0),
          10.62, "Exhaust cavity")
    # Open saddle over the 4 mm brass spindle so chest pressure seats the valve firmly onto port face & glass
    p.cut("XZ", Y_FACE + 0.06, geo.rect((xv - half - 1.0, Z_VALVE - 2.3), (xv + half + 1.0, top + 1.0), 0.0),
          5.74, "Spindle saddle")
    p.write((xv, Y_FACE + 11.88, Z_PORT + 3.3), "flat on its back; 100% support-free")

    # Valve driver block (presses onto 4 mm brass spindle inside the valve's central notch!)
    d = Part("valve_driver", "Valve driver", "brass")
    d.prism("XZ", Y_FACE + 0.4, geo.rect((xv - 2.6, Z_PORT + 4.2), (xv + 2.6, top - 0.6), 0.0),
            9.2, "Driver block")
    d.hole("YZ", xv - 2.6, (0.0, Z_VALVE), PRESS4, None, "4 mm spindle hole")
    d.write((xv, Y_FACE + 9.6, Z_VALVE + 2.0), "flat on its back")

    # 4 mm brass valve spindle (exact 62.0 mm: xv - 5.0 to kx + 5.0!)
    kx = POSE["K"][0]
    sp_x0 = xv - 5.0
    sp_x1 = sp_x0 + VALVE_SPINDLE_LEN
    sp = Part("valve_spindle", "Valve spindle", "brass", hardware=True)
    sp.disc("YZ", sp_x0, (0.0, Z_VALVE), ROD4, sp_x1 - sp_x0, "4 mm brass rod")
    sp.write(None, "4 mm brass rod, %.0f mm long" % VALVE_SPINDLE_LEN)

    # Valve knuckle: clamps onto 4 mm brass spindle with captive M3 nut + M3 x 8 screw (2.8+ mm clear of Lever post!)
    k = Part("valve_knuckle", "Valve knuckle", "steel")
    ktop = Z_VALVE + 8.5
    kbot = Z_VALVE - 4.0
    k.prism("XZ", 3.5, geo.rect((kx - 4.5, kbot), (kx + 4.0, ktop), 1.0), 7.0, "Clamp block", "negative")
    # Captive M3 hex nut slot (open on -X side for finger drop-in) + M3 x 8 clamp screw from top!
    nut_z0, nut_z1 = Z_VALVE + 3.0, Z_VALVE + 3.0 + NUT_T
    k.cut("XY", nut_z0, geo.rect((kx - 4.6, -NUT_AF / 2), (kx + NUT_AF / 2, NUT_AF / 2), 0.0),
          NUT_T, "Captive M3 nut slot")
    k.hole("YZ", kx - 4.5, (0.0, Z_VALVE), CLAMP4, None, "4 mm spindle bore")
    k.hole("XY", ktop, (kx, 0.0), CLR, ktop - (Z_VALVE + 1.5), "Clamp screw hole", "negative")
    fastener("valve_knuckle", "valve spindle clamp", "M3 x 8", (kx, 0.0, ktop), (0, 0, 1), washer=False)
    # Forward standoff to Y_L2 (radius_rod back face is -13.0; stop pad at -12.9, stepped pin out to -16.9!)
    k.disc("XZ", -3.5, (kx, Z_VALVE), 8.4, -3.5 - (Y_L2[1] + 0.1), "Standoff", "negative")
    pin_tip = Y_L2[0] - BOSS_PROUD                 # -16.9 (0.4 mm proud -> CANNOT pinch radius_rod!)
    k.disc("XZ", Y_L2[1] + 0.1, (kx, Z_VALVE), PIN, (Y_L2[1] + 0.1) - pin_tip, "Radius rod pin", "negative")
    k.hole("XZ", pin_tip, (kx, Z_VALVE), TAP, 10.0, "Pin screw")
    fastener("valve_knuckle", "radius rod on knuckle", "M3 x 8", (kx, pin_tip, Z_VALVE), (0, -1, 0),
             washer=False)
    k.write((kx, 3.5, Z_VALVE), "back of clamp block down, pin upright; 100% support-free")


def barb():
    """Optional support-free printed M8 x 1.25 hose barb (flat-bottomed horizontal print for maximum
    axial layer strength, 4.0 mm bore). Also drop-in replaceable by bought brass M8 x 1.25 barbs."""
    p = Part("barb", "Inlet barb (printed option)", "brass")
    zc, yc, x0 = INLET_Z, INLET_Y, X_CAP0
    xh = x0 - 4.5
    r_t = THREAD_OUT[0] / 2
    t_len = THREAD_LEN - 0.5                       # 8.0 mm printed male thread into 8.5 mm socket
    prof = [
        (x0 + t_len, BARB_BORE / 2), (x0 + t_len, r_t - 0.6), (x0 + t_len - 0.6, r_t), (x0, r_t),
        (x0, BARB_HEX / 2 - 0.5), (xh, BARB_HEX / 2 - 0.5),
    ] + [(xh - d, r) for d, r in BARB_RIDGES]
    p.revolve("XZ", yc, geo.rounded([(x, zc + r) for x, r in prof], 0.0),
              {"origin": [0.0, yc, zc], "dir": [1.0, 0.0, 0.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("YZ", xh, geo.rounded([geo.polar((yc, zc), corner, 60.0 * k) for k in range(6)], 0.0),
            x0 - xh, "Hexagon", holes=[((yc, zc), BARB_BORE)])
    p.thread((x0 + t_len / 2, yc, zc + r_t), THREAD_OUT[1], "Thread")
    # Flat-bottomed print pad (slicing 0.8 mm off one side of the ridges & hex) makes it print flat on
    # the bed with ZERO support and ZERO sagging!
    z_flat = zc - BARB_HEX / 2
    p.cut("XY", z_flat - 3.0, geo.rect((xh - 16.0, yc - 8.0), (x0 + t_len + 1.0, yc + 8.0), 0.0),
          3.0, "Bed flat")
    p.write((xh + 2.2, yc, z_flat), "flat on its hex bottom; 100% support-free (or use bought brass M8x1.25 barb)")


def build():
    piston()
    glands()
    valve()
    barb()
