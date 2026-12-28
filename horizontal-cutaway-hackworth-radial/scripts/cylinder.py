"""Cylinder block (open head-end unbroken bore + port-face bridging lintels so the D-valve can never
drop into a port), bolt-on head-end cap with vertical M8x1.25 inlet, TPU gaskets, plain uncut
rectangular acrylic window, cast-iron clamping bezel, and one-piece swept arched cylinder stand."""
from layout import *  # noqa: F401,F403

# 1/16 in (1.6 mm) deep x 1.2 mm tall lintel across the window-side mouth of each port so the slide
# valve legs ride smoothly across all three ports without ever wedging down (lesson from v1 build!)
LINTEL = (1.6, 1.2)
LEG_CYL_X = (-168.0, -152.0)    # stand-to-cylinder screw X coords
FOOT_H = 5.0
CAP_Z0, CAP_Z1 = 47.0, 120.5

# One-piece arched cylinder stand (replaces fragile two-piece trestles; prints flat on front face
# so every layer runs continuously along the sweeping curves — 100% support-free!)
STAND_TOP, STAND_CROWN = 46.0, 4.0
STAND_SPLAY = 0.35
STAND_FOOT = (15.6, 30.2)       # inside & outside foot edges from cylinder center XV0 (-160)
STAND_LEG_W = 5.2               # sturdy 5.2 mm wide swept leg (leaves flat pads for all 8 screw heads!)
STAND_LEG_T = 4.6               # front & rear leg depth either side of the diamond lightening window
STAND_WINDOW = (35.5, 41.2)     # pointed 45 deg diamond window (prints with zero bridge!)
STAND_ROUNDS = {"heel": 2.5, "shoulder": 2.5, "ankle": 2.2, "top": 2.0}


def passage(side):
    """Centerline of a steam passage from port face down into bore end (plunges 3 mm deep into bore!)."""
    xp = XV0 + side * PORT_C
    xe = (BORE_X1 - PORT_W / 2) if side > 0 else (BORE_X0 + PORT_W / 2)
    return [(xp, Z_PORT + 1.0), (xp, 93.0), (xe, 86.5), (xe, ZA + BORE / 2 - 3.0)]


def cylinder():
    p = Part("cylinder", "Cylinder", "cylinder")
    body = [
        (BORE_X0, 46.0), (X_CRANK, 46.0),
        (X_CRANK, 94.0), (-136.0, 94.0),
        (-136.0, 118.0), (-139.0, 121.0),
        (-139.0, 126.5), (-181.0, 126.5),
        (-181.0, 121.0), (BORE_X0, 121.0),
    ]
    p.prism("XZ", Y_FACE, geo.rounded(body, 0.0), Y_BACK - Y_FACE, "Section casting")
    # Unbroken 24 mm bore open straight through the head end (X = BORE_X0) -> zero entry-lip leak slivers!
    p.hole("YZ", BORE_X0, (0.0, ZA), BORE, BORE_X1 - BORE_X0, "Bore")
    # Clean rectangular steam chest (zero internal screw bosses!)
    p.cut("XZ", Y_FACE, geo.rect((-178.0, Z_PORT), (-142.0, 115.0), 1.5), 12.0, "Steam chest")
    # Steam & exhaust passages
    for side, nm in ((-1, "Head-end passage"), (1, "Crank-end passage")):
        p.cut("XZ", Y_FACE, geo.bar(passage(side), PORT_W, 5.0, ("flat", "flat")), 10.0, nm)
    p.cut("XZ", Y_FACE, geo.rect((XV0 - EXH_HALF, 92.0), (XV0 + EXH_HALF, Z_PORT + 1.0), 0.0), 10.0, "Exhaust port")
    p.hole("XZ", Y_FACE, (XV0, 91.0), 8.0, 10.0, "Exhaust pocket")
    p.hole("XZ", Y_FACE, (XV0, 91.0), 5.0, None, "Exhaust outlet")
    # Port-face bridging lintels (1/16" deep against window, flush with Z_PORT): prevents the slide valve's
    # 2.2 mm legs from dropping into any port while leaving 84% of port depth wide open for airflow and
    # keeping the passages clearly visible below the thin bars!
    lintels = {
        "%s lintel" % nm: geo.rect((xc - hw - 0.6, Z_PORT - LINTEL[1]), (xc + hw + 0.6, Z_PORT), 0.0)
        for nm, xc, hw in (
            ("Head-end port", XV0 - PORT_C, PORT_W / 2),
            ("Exhaust port", XV0, EXH_HALF),
            ("Crank-end port", XV0 + PORT_C, PORT_W / 2),
        )
    }
    p.prism("XZ", Y_FACE, lintels, LINTEL[0], "Port lintels")
    # Straight 5.5 mm air inlet passage from head-end cap into steam chest (zero choke!)
    p.hole("YZ", BORE_X0, (INLET_Y, INLET_Z), 5.5, 7.5, "Inlet passage")
    # Piston rod & valve spindle passages + gland seats (both 4 mm brass rods!)
    p.hole("YZ", BORE_X1, (0.0, ZA), 5.0, X_CRANK - BORE_X1, "Piston rod passage")
    p.hole("YZ", BORE_X1 + 1.5, (0.0, ZA), 8.0, X_CRANK - (BORE_X1 + 1.5), "Piston rod gland seat")
    p.hole("YZ", -142.0, (0.0, Z_VALVE), 5.0, 6.0, "Valve rod passage")
    p.hole("YZ", -139.0, (0.0, Z_VALVE), 8.0, 3.0, "Valve rod gland seat")
    # Rock-solid lap-joint frame-mounting tabs on crank end (flush with Y_BACK = +16.0 -> 100% support-free!
    # Their front faces sit at Y_FRAME[1] = +2.5 directly behind frame's flat back face so two front-facing
    # M3 x 12 bolts clamp frame squarely to cylinder with 7 mm of thread engagement and full hex-key access!)
    p.prism("XZ", Y_FRAME[1], {
        "Frame mount tab top": geo.rect((X_CRANK - 2.0, ZA + 11.5), (-118.0, ZA + 23.5), 1.5),
        "Frame mount tab bot": geo.rect((X_CRANK - 2.0, ZA - 23.5), (-118.0, ZA - 11.5), 1.5),
    }, Y_BACK - Y_FRAME[1], "Frame mount tabs")
    # Tapped mounting holes
    p.hole("XZ", Y_FACE, WIN_SCREWS, TAP, 9.0, "Window frame screws")
    p.hole("YZ", BORE_X0, CAP_SCREWS, TAP, 8.0, "Head cap screws")
    p.hole("XZ", Y_FRAME[1], FLANGE_SCREWS, TAP, 9.5, "Frame lap-joint screws")
    p.hole("XY", 46.0, [(x, y) for x in LEG_CYL_X for y in LEG_Y], TAP, 9.0, "Stand screws")
    p.write((XV0, Y_BACK, 60.0), "flat on its back (section face up); 100% support-free")


def cylinder_cap():
    """Bolt-on 10 mm head-end cylinder cap carrying the deep 8.5 mm M8 x 1.25 inlet port.
    Prints flat on its inner gasket face (X = X_CAP1) so counterbores & M8 threads open upward."""
    p = Part("cylinder_cap", "Cylinder head cap", "iron")
    prof = geo.rect((Y_FACE, CAP_Z0), (Y_BACK, CAP_Z1), 1.2)
    p.prism("YZ", X_CAP0, prof, X_CAP1 - X_CAP0, "Cap plate")
    p.hole("YZ", X_CAP0, (INLET_Y, INLET_Z), 6.8, THREAD_LEN, "Inlet socket")
    p.thread((X_CAP0 + THREAD_LEN / 2, INLET_Y, INLET_Z + 3.4), THREAD_IN, "Inlet thread")
    p.hole("YZ", X_CAP0 + THREAD_LEN, (INLET_Y, INLET_Z), 5.5, (X_CAP1 - X_CAP0) - THREAD_LEN + 0.1, "Inlet throat")
    p.hole("YZ", X_CAP0, CAP_SCREWS, CLR, None, "Cap bolt holes")
    p.hole("YZ", X_CAP0, CAP_SCREWS, 6.0, 4.5, "Cap bolt counterbores")
    for y, z in CAP_SCREWS:
        fastener("cylinder_cap", "head cap to cylinder", "M3 x 12", (X_CAP0 + 4.5, y, z), (-1, 0, 0), washer=False)
    p.write((X_CAP1, 6.0, 70.0), "flat on inner gasket face (counterbores & M8 thread open upward); 100% support-free")


def head_gasket():
    """0.6 mm TPU sealing gasket between cylinder_cap and cylinder (seals bore + air inlet).
    Front edge reaches Y_FACE + 0.05 so there is zero blow-by channel along the window seam."""
    p = Part("head_gasket", "Head gasket", "black")
    prof = geo.rect((Y_FACE + 0.05, CAP_Z0 + 0.5), (Y_BACK - 0.3, CAP_Z1 - 0.5), 1.0)
    holes = [((INLET_Y, INLET_Z), 5.8)] + [(c, CLR) for c in CAP_SCREWS]
    p.prism("YZ", X_CAP1, prof, GASKET_T, "Head gasket", holes=holes)
    p.write((X_CAP1, 6.0, 70.0), "flat in TPU (0.6 mm, 3 layers)")


def window_gasket():
    """0.60 mm (3-layer) TPU compliant cushion ring sitting IN FRONT of the 2 mm acrylic pane inside
    window_frame's 2.35 mm pocket! Compresses 0.25 mm (and still compresses 0.10 mm on undersized
    1.85 mm acrylic!) to press the acrylic DEAD FLUSH onto cylinder's greased Y_FACE = -3.00."""
    p = Part("window_gasket", "Window gasket", "black")
    outer = geo.rect((WIN_X[0], WIN_Z[0]), (WIN_X[1], WIN_Z[1]), 0.5)
    inner = geo.rounded([
        (-184.5, 57.5), (-135.5, 57.5), (-135.5, 83.0),
        (-141.5, 88.0), (-141.5, 115.5), (-178.5, 115.5),
        (-178.5, 88.0), (-184.5, 83.0),
    ], 1.5)
    y_g = Y_FACE - GLASS_T - GASKET_COMP
    p.prism("XZ", y_g, outer, GASKET_T, "Window gasket")
    p.cut("XZ", y_g - 0.1, inner, GASKET_T + 0.2, "Viewing cutout")
    p.write((XV0, y_g, 55.0), "flat in TPU (0.60 mm, 3 layers); sits IN FRONT of acrylic inside bezel to press glass flush on cylinder")


def glass():
    """Plain uncut 56 x 65 x 2 mm clear acrylic rectangle — seats DEAD FLUSH on Y_FACE = -3.00!"""
    p = Part("glass", "Window acrylic", "glass", opacity=0.32, hardware=True)
    p.prism("XZ", Y_FACE - GLASS_T, geo.rect((WIN_X[0], WIN_Z[0]), (WIN_X[1], WIN_Z[1]), 0.0),
            GLASS_T, "Acrylic pane")
    p.write(None, "2 mm clear acrylic, plain 56 x 65 mm rectangle (straight cuts only, zero holes)")


def window_frame():
    """Positive-stop cast-iron clamping bezel:
    - Back face seats DEAD FLUSH on cylinder & cylinder_cap at Y_FACE = -3.00 (zero air gap at the
      4 bolt ears -> tightening the 4 M3 x 12 screws hits a solid positive stop and can NEVER bow
      the bezel or crack the acrylic!).
    - Internal 2.40 mm deep recessed pocket (Y = -5.40..-3.00, 56.8 x 65.8 mm) with 4 hidden Ø 2.4 mm
      dogbone corner reliefs lets a sharp 90 deg table-saw acrylic pane + TPU gasket drop right in.
    - Solid 2.40 mm thick front retaining lip (Y = -7.80..-5.40) overlaps 3.5 mm onto all 4 edges
      of the 2 mm acrylic pane for rock-solid capture!"""
    p = Part("window_frame", "Window frame", "iron")
    y_back = Y_FACE                                     # -3.00: seats dead flush on cylinder & cap!
    pocket_d = GASKET_COMP + GLASS_T                    # 2.40 mm: holds 2.0 mm acrylic + 0.4 mm squeezed TPU
    lip_t = 2.4                                         # 2.40 mm thick solid front retaining frame
    y_front = y_back - pocket_d - lip_t                 # -7.80 (4.80 mm total bezel thickness)
    outer = geo.rect((WIN_X[0] - 3.5, 46.5), (WIN_X[1] + 3.5, 126.0), 2.5)
    p.prism("XZ", y_front, outer, y_back - y_front, "Bezel")
    # 2.40 mm deep back pocket capturing both the TPU gasket and the 56 x 65 x 2 mm acrylic rectangle!
    px0, px1 = WIN_X[0] - 0.4, WIN_X[1] + 0.4
    pz0, pz1 = WIN_Z[0] - 0.4, WIN_Z[1] + 0.4
    p.cut("XZ", y_back + 0.1, geo.rect((px0, pz0), (px1, pz1), 0.0),
          pocket_d + 0.1, "Acrylic & gasket pocket", "negative")
    # 4 hidden Ø 2.4 mm dogbone corner reliefs (behind the 3.5 mm lip!) so sharp 90 deg cut acrylic corners never bind
    corners = [(px0 + 0.4, pz0 + 0.4), (px1 - 0.4, pz0 + 0.4), (px1 - 0.4, pz1 - 0.4), (px0 + 0.4, pz1 - 0.4)]
    p.hole("XZ", y_back + 0.1, corners, 2.4, pocket_d + 0.1, "Pocket corner reliefs", "negative")
    # Clear viewing aperture leaving a beefy 3.5 mm retaining lip overlapping the acrylic on all 4 sides!
    p.cut("XZ", y_front - 0.1, geo.rect((WIN_X[0] + 3.5, WIN_Z[0] + 3.5), (WIN_X[1] - 3.5, WIN_Z[1] - 3.5), 2.0),
          (y_back - y_front) + 0.2, "Viewing window")
    # 4 external M3 x 12 clamp screws (4.8 mm bezel -> 7.2 mm thread engagement into cylinder!)
    p.hole("XZ", y_front - 0.1, WIN_SCREWS, CLR, (y_back - y_front) + 0.2, "Clamp screws")
    for cx, cz in WIN_SCREWS:
        fastener("window_frame", "window bezel to cylinder", "M3 x 12", (cx, y_front, cz), (0, -1, 0),
                 washer=False)
    p.write((XV0, y_front, 48.0), "flat on its front face (2.4 mm acrylic pocket facing up); 100% support-free")


def stand():
    """One-piece swept arched cast-iron cylinder stand (adapted from v2's commit 444aa07!).
    Full 19 mm cylinder depth, sweeping shoulder/heel/ankle curves (zero sharp crack corners!),
    pointed 45 deg side windows leaving 4 sturdy legs, prints flat on front face with ZERO support."""
    p = Part("legs", "Cylinder stand", "iron")
    xc = XV0                                            # -160.0
    s = STAND_SPLAY
    fi, fo = STAND_FOOT                                 # 16.5, 27.5
    zf, zc, zt = ZB + FOOT_H, STAND_TOP - STAND_CROWN, STAND_TOP
    # Foot toes extend cleanly outward so top-down M3 x 12 base bolts at FOOT_X = (-186, -134)
    # sit on dead-flat 5 mm foot pads completely clear of the ankle fillets (and underside cylinder
    # bolts at LEG_CYL_X = (-168, -152) sit dead-flat clear of the inner shoulder fillets!).
    leg_out = 20.8                                      # outer leg start (ankle tangent ends at 22.36!)
    xo = leg_out - STAND_LEG_W
    lean = lambda x0, z0, z: x0 - (z - z0) * s          # noqa: E731
    z_in = zf + max(0.5, (xo - fi) / s)
    top_x = lean(leg_out, zf, zt)
    half = [(-fo, ZB), (-fi, ZB), (-fi, z_in), (-lean(xo, zf, zc), zc)]
    pts = (half + [(-x, z) for x, z in reversed(half)] +
           [(fo, zf), (leg_out, zf), (top_x, zt), (-top_x, zt), (-leg_out, zf), (-fo, zf)])
    r = STAND_ROUNDS
    radii = [0.0, 0.0, r["heel"], r["shoulder"]]
    radii = radii + list(reversed(radii)) + [0.8, r["ankle"], r["top"], r["top"], r["ankle"], 0.8]
    p.prism("XZ", Y_FACE, geo.rounded([(xc + x, z) for x, z in pts], radii), Y_BACK - Y_FACE, "Stand")
    # Pointed 45 deg diamond windows through both ends -> 4 robust legs, zero bridges!
    y0, y1 = Y_FACE + STAND_LEG_T, Y_BACK - STAND_LEG_T
    w0, w1 = STAND_WINDOW
    h = 0.5 * (w1 - w0)
    win = [(y0, w0 + h), (y0 + h, w0), (y1 - h, w0), (y1, w0 + h), (y1 - h, w1), (y0 + h, w1)]
    p.cut("YZ", xc - fo - 1.0, geo.rounded(win, 0.6), None, "Leg windows")
    # 4 M3 x 12 bolts up through 4 mm crown into cylinder (8.0 mm rock-solid thread, 3.1 mm below bore!)
    p.hole("XY", zc - 0.1, [(x, y) for x in LEG_CYL_X for y in LEG_Y], CLR, STAND_CROWN + 0.2, "Cylinder screws")
    for x in LEG_CYL_X:
        for y in LEG_Y:
            fastener("legs", "stand to cylinder", "M3 x 12", (x, y, zc), (0, 0, -1), washer=False)
    # 4 M3 x 12 bolts top-down through flat outer foot toes into base (through-all upward -> zero roof!)
    p.hole("XY", ZB - 0.1, [(x, y) for x in FOOT_X for y in LEG_Y], CLR, None, "Foot screws")
    for x in FOOT_X:
        for y in LEG_Y:
            fastener("legs", "stand to base", "M3 x 12", (x, y, ZB + FOOT_H), (0, 0, 1), washer=False)
    p.write((xc, Y_FACE, zt - 1.5), "flat on its front face (layers run along the swept legs); 100% support-free")


def build():
    cylinder()
    cylinder_cap()
    head_gasket()
    window_gasket()
    glass()
    window_frame()
    stand()
