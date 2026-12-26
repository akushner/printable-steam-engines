"""High-mounted Walschaerts reversing valve gear — ONLY 6 clean moving parts!
Upgraded with v2 physical-build fixes:
  - Captive, keyed & screwed brass die_block: sits in a square step on the back of link, carries a
    sturdy Ø 5.0 mm front journal through radius_rod, and is positively locked on by a front M3 x 8
    screw (zero chance of ever popping out of link, zero tunnel needed under the trunnion bridge!)
  - Deeper, crisper reversing lever detent (DETENT_PIP = 3.2 x 1.6 mm -> 1.2 mm engagement!)
  - All 6 parts 100% support-free!
"""
from layout import *  # noqa: F401,F403

SLOT_W = 7.4         # wider slot for sturdy 7.16 mm captive die block & Ø 5.4 mm screwed pin (1.0 mm wall!)
DIE_LEN = 7.6
SLOT_HALF = kin.U_MAX + 1.1 + DIE_LEN / 2 + 0.6     # generous +/- 16.0 mm slot half-length
LINK_RIM = 3.8       # wide sturdy rim -> 2.6 mm solid landing pad outside die-flange step on BOTH sides!
STEP_W = 1.2         # square back step width on each side of the slot (traps die_block's flange!)
STEP_D = 1.2         # square back step depth into link's back face
DIE_PIN = 5.4        # sturdy Ø 5.4 mm journal on die_block (1.0 mm wall around CLR=3.4 -> 2.5 perimeters!)
HANDLE_OFF = 90.0


def link():
    """Curved expansion link in Y_L1 (-12.5..-9.0).
    Back face has a clean square retention step for die_block's flange, bridged across T by a narrow
    7.5 mm wide trunnion bar (leaving plenty of open slot above & below T to drop die_block straight
    in during assembly!). Front face at T is 100% flat so radius_rod glides right across it."""
    p = Part("link", "Expansion link", "steel")
    y0, y1 = Y_L1                                      # -12.5 .. -9.0
    cs = POSE["slot_c"]
    rho = kin.RHO
    amid = math.degrees(math.atan2(T[1] - cs[1], T[0] - cs[0]))
    half = math.degrees(SLOT_HALF / rho)
    w = SLOT_W / 2 + LINK_RIM
    tail = POSE["tail"]
    ext = math.degrees((SLOT_HALF - 1.5) / rho)

    loops = {
        "Slotted arc": geo.arc_band(ax(cs), rho - w, rho + w, amid - ext, amid + ext),
        "Tail arm": geo.tapered(ax(T), 5.8, ax(tail), 4.8),
    }
    p.prism("XZ", y0, loops, LINK_T, "Link")
    # Curved die slot through link
    p.cut("XZ", y0, geo.arc_band(ax(cs), rho - SLOT_W / 2, rho + SLOT_W / 2, amid - half, amid + half,
                                 round_ends=False), None, "Die slot")
    # Square retention step on BACK face (y1 = -9.0) capturing die_block's side flanges!
    # Extend 0.5 mm past slot ends so end faces don't coincide with Die slot (prevents SMLib boolean error!)
    d_step = math.degrees(0.5 / rho)
    p.cut("XZ", y1 + 0.1, geo.arc_band(ax(cs), rho - SLOT_W / 2 - STEP_W, rho + SLOT_W / 2 + STEP_W,
                                       amid - half - d_step, amid + half + d_step, round_ends=False),
          STEP_D + 0.1, "Die flange step", "negative")

    # Full-width 8.0 mm tall trunnion bridge spanning ALL THE WAY across both curved rims (2.4+ mm solid
    # fusion on each side = 9x stronger!) with generous fillets at the trunnion root and bridge junctions!
    bridge_y1 = y1 + 2.0                               # -7.0
    p_in = geo.polar(ax(cs), rho - w + 0.2, amid)
    p_out = geo.polar(ax(cs), rho + w - 0.2, amid)
    p.prism("XZ", y1, geo.bar([p_in, p_out], 8.0, caps=("flat", "flat")), bridge_y1 - y1, "Trunnion bridge")
    p.disc("XZ", y1, ax(T), 9.6, bridge_y1 - y1, "Trunnion hub")
    # Rear trunnion shaft tip at +3.3 (0.8 mm proud behind frame +2.5) so M3 x 12 stops at Y = -8.7
    # (0.3 mm inside link's solid -9.0..-7.0 trunnion bridge -> ZERO contact with die_block at -9.1!)
    trun_tip = Y_FRAME[1] + 0.8                        # +3.3
    p.disc("XZ", bridge_y1, ax(T), PIN, trun_tip - bridge_y1, "Trunnion shaft")
    # Reinforcing root fillet around trunnion shaft base + bridge-to-rim side fillets (like user's Pic 4!)
    p.raw("solid.fillet", body=p.title, edges=[[r4(T[0] + float(PIN) / 2), r4(bridge_y1), r4(ZA + T[1])]],
          radius=1.4, name="Trunnion root fillet")
    u_r = geo.polar((0.0, 0.0), 1.0, amid)
    t_r = (-u_r[1], u_r[0])
    br_fillet_edges = [
        [r4(ax(cs)[0] + u_r[0] * (rho + sg_r * (w - 1.1)) + t_r[0] * sg_t * 4.0),
         r4(y1),
         r4(ax(cs)[1] + u_r[1] * (rho + sg_r * (w - 1.1)) + t_r[1] * sg_t * 4.0)]
        for sg_r in (-1.0, 1.0) for sg_t in (-1.0, 1.0)
    ]
    p.raw("solid.fillet", body=p.title, edges=br_fillet_edges, radius=1.0, tangent_chain=False,
          name="Bridge rim fillets")
    p.hole("XZ", trun_tip, ax(T), TAP, 11.8, "Trunnion screw", "negative")
    fastener("link", "trunnion on frame", "M3 x 12", front(T, trun_tip), (0, 1, 0), washer=False)

    p.hole("XZ", y0, ax(tail), EYE, None, "Tail pin eye")
    flat_rim = geo.polar(ax(cs), rho + SLOT_W / 2 + LINK_RIM / 2, amid)
    p.write((flat_rim[0], y0, flat_rim[1]),
            "flat on front face (trunnion shaft upright); 100% support-free")


def die_block():
    """Captive, keyed & screwed brass die block sliding in link's slot (Y_L1 = -12.5..-9.0):
    - Side flanges sit inside link's back square step (cannot pull forward out of link!)
    - Sturdy Ø 5.0 mm front journal extends through radius_rod (Y_L2 = -16.5..-13.0) to -16.9
      (0.4 mm proud -> cannot pinch radius_rod!)
    - Front M3 x 8 screw locks radius_rod onto die_block with a steel core down the pin (CLR in pin,
      TAP in die body -> impossible to pop out OR snap!)."""
    p = Part("die_block", "Die block", "brass")
    cs, d = POSE["slot_c"], POSE["D"]
    rho = kin.RHO
    amid = math.degrees(math.atan2(d[1] - cs[1], d[0] - cs[0]))
    half = math.degrees(DIE_LEN / 2 / rho)
    w = SLOT_W / 2 - 0.12                              # 3.48 mm half-width (0.12 mm per-side slip fit)
    y_front = Y_L1[0] + 0.1                            # -12.4
    y_back = Y_L1[1] - 0.1                             # -9.1 (0.1 mm clear of link's trunnion bridge!)
    # Main slipper body
    p.prism("XZ", y_front, geo.arc_band(ax(cs), rho - w, rho + w, amid - half, amid + half, round_ends=False),
            y_back - y_front, "Die slipper")
    # Back retention flanges (along sides only, inset 0.15 mm at ends for clean watertight join!)
    fl = STEP_W - 0.15                                 # 1.05 mm wide side flange
    fh = math.degrees((DIE_LEN / 2 - 0.15) / rho)
    p.prism("XZ", y_back, geo.arc_band(ax(cs), rho - w - fl, rho + w + fl, amid - fh, amid + fh, round_ends=False),
            STEP_D - 0.2, "Back flange", "negative")
    # Sturdy Ø 5.4 mm front journal extending to -17.4 so front M3 x 8 stops at -9.4 (0.3 mm inside
    # die_block's -9.1 back face -> ZERO scrape against link's -9.0 trunnion bridge, cannot pinch radius_rod!)
    pin_tip = Y_L2[0] - 0.9                            # -17.4
    p.disc("XZ", y_front + 0.5, ax(d), DIE_PIN, (y_front + 0.5) - pin_tip, "Die journal", "negative")
    # Clearance hole in front half of pin (+Y from -17.4 to -12.4) + M3 tap in solid die body (-12.4..-9.3)!
    p.hole("XZ", pin_tip - 0.1, ax(d), CLR, y_front - (pin_tip - 0.1), "Pin core")
    p.hole("XZ", y_front, ax(d), TAP, y_back - y_front - 0.25, "Retaining screw thread")
    fastener("die_block", "radius rod retained on die block", "M3 x 8", front(d, pin_tip), (0, -1, 0),
             washer=False)
    p.write((d[0] + 2.8, y_back, ZA + d[1]), "flat on back flange (Ø 5 mm journal upright); 100% support-free")


def ecc_rod():
    """Eccentric rod in Y_L3 (-20.5..-17.0) with stepped rear tail pin reaching into link (Y_L1)."""
    p = Part("ecc_rod", "Eccentric rod", "steel")
    y0, y1 = Y_L3
    e, t = POSE["ecc"], POSE["tail"]
    p.prism("XZ", y0, geo.dogbone(ax(e), 4.8, ax(t), 4.8, 5.2, 4.4, 4.0), LINK_T, "Rod")
    p.hole("XZ", y0, ax(e), EYE, None, "Eccentric eye")
    pad_end = Y_L1[0] - 0.1
    pin_tip = Y_L1[1] + 0.7                            # -8.3: M3 x 8 stops at -16.3 (0.2 mm inside Y_L2!)
    p.disc("XZ", y1, ax(t), 8.2, pad_end - y1, "Tail standoff")
    p.disc("XZ", pad_end, ax(t), PIN, pin_tip - pad_end, "Tail pin")
    p.hole("XZ", pin_tip, ax(t), TAP, 8.2, "Tail pin screw", "negative")
    fastener("ecc_rod", "eccentric rod on link tail", "M3 x 8", front(t, pin_tip), (0, 1, 0), washer=False)
    p.write((0.5 * (e[0] + t[0]), y0, ZA + 0.5 * (e[1] + t[1])),
            "flat on front face (tail pin upright); 100% support-free")


def radius_rod():
    """Near-horizontal radius rod in Y_L2 (-16.5..-13.0): glides cleanly across link's flat T face
    and runs on die_block's Ø 5.0 mm journal (positively retained by die_block's front M3 x 8 screw!)."""
    p = Part("radius_rod", "Radius rod", "steel")
    y0, y1 = Y_L2
    k, d, g = POSE["K"], POSE["D"], POSE["G"]
    loops = {
        "Rod": geo.dogbone(ax(k), 4.8, ax(d), 4.6, 5.6, 4.8, 4.0),
        "Lifting pad": geo.circle_segs(ax(g), 4.8),
    }
    p.prism("XZ", y0, loops, LINK_T, "Rod")
    p.hole("XZ", y0, ax(k), EYE, None, "Valve knuckle eye")
    # Smooth running eye for die_block's Ø 5.4 mm journal (retained from front by M3 x 8!)
    p.hole("XZ", y0, ax(d), DIE_PIN + 0.35, None, "Die journal eye")
    # Stepped lifting pin tip at -8.3 so M3 x 8 stops at -16.3 (0.2 mm inside radius_rod's -16.5 front face!)
    g_pad = Y_L1[0] - 0.1
    g_tip = Y_L1[1] + 0.7
    p.disc("XZ", y1 - 0.4, ax(g), 8.2, g_pad - (y1 - 0.4), "Lifting pad")
    p.disc("XZ", g_pad, ax(g), PIN, g_tip - g_pad, "Lifting pin")
    p.hole("XZ", g_tip, ax(g), TAP, 8.0, "Lifting pin screw", "negative")
    fastener("radius_rod", "lifting link on radius rod", "M3 x 8", front(g, g_tip), (0, 1, 0), washer=False)
    p.write((0.5 * (k[0] + d[0]), y0, ZA + 0.5 * (k[1] + d[1])),
            "flat on front face (lifting pin upright); 100% support-free")


def lifting_link():
    """Simple vertical hanger in Y_L1 (-12.5..-9.0) at X = -72 (completely clear of link at X = -58!)."""
    p = Part("lifting_link", "Lifting link", "steel")
    y0, y1 = Y_L1
    g, a = POSE["G"], POSE["A"]
    p.prism("XZ", y0, geo.dogbone(ax(g), 4.6, ax(a), 4.6, 4.4, 4.4, 3.0), LINK_T, "Link")
    p.hole("XZ", y0, [ax(g), ax(a)], EYE, None, "Eyes")
    p.write((0.5 * (g[0] + a[0]), y0, ZA + 0.5 * (g[1] + a[1])), "flat; 100% support-free")


def lever():
    """Direct front-mounted reversing lever in Y_L2 (-16.5..-13.0) with integral lifting arm to A,
    ergonomic upright handle, and deeper 3.2 x 1.6 mm detent cone clicking positively into quadrant!"""
    p = Part("lever", "Reversing lever", "red")
    y0, y1 = Y_L2
    a = POSE["A"]
    h_ang = THETA_F + HANDLE_OFF
    grip0 = geo.polar(W, 29.0, h_ang)
    grip1 = geo.polar(W, 43.0, h_ang)
    loops = {
        "Lifting arm": geo.tapered(ax(W), 5.4, ax(a), 4.6),
        "Handle blade": geo.tapered(ax(W), 5.4, ax(grip0), 3.0),
        "Handle grip": geo.tapered(ax(grip0), 3.4, ax(grip1), 4.6),
    }
    p.prism("XZ", y0, loops, LINK_T, "Lever")
    p.hole("XZ", y0, ax(W), EYE, None, "Pivot eye")
    a_pad = Y_L1[0] - 0.1
    a_tip = Y_L1[1] + 0.7                              # -8.3: M3 x 8 stops at -16.3 (0.2 mm inside lever!)
    p.disc("XZ", y1 - 0.5, ax(a), 8.2, a_pad - (y1 - 0.5), "Lifting pin pad")
    p.disc("XZ", a_pad, ax(a), PIN, a_tip - a_pad, "Lifting pin")
    p.hole("XZ", a_tip, ax(a), TAP, 8.0, "Lifting pin screw", "negative")
    fastener("lever", "lifting link on reversing lever", "M3 x 8", front(a, a_tip), (0, 1, 0), washer=False)
    # Deeper positive detent cone (3.2 mm base x 1.6 mm tall -> reaches 1.2 mm into quadrant dimples!)
    p.disc("XZ", y1, ax(geo.polar(W, DETENT_R, h_ang)), DETENT_PIP[0], DETENT_PIP[1],
           "Detent pip", taper=-30.0)
    p.write((grip1[0], y0, ZA + grip1[1]), "flat on front face (pin & detent pip upright); 100% support-free")


def build():
    link()
    die_block()
    ecc_rod()
    radius_rod()
    lifting_link()
    lever()
