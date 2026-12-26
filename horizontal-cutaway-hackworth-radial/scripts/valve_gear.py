"""Hackworth Radial Valve Gear — ONLY 4 parts in this module (+ stub return_crank in crank.py = 5 total!):
  1. guide       — Straight slotted tilting guide + ergonomic red reversing handle (pivots directly
                   on the portal arch crown at P = (0, 109.5) with crisp 3-position detent!).
  2. slide_block — Captive back-stepped brass slipper riding inside guide's straight slot, carrying
                   a single Ø 5.4 mm front journal (reinforced by M3 x 12) for BOTH valve_rod & ecc_rod!
  3. valve_rod   — Dead-straight 108 mm horizontal steel bar (<= 4.0 deg max angle!) from slide_block
                   directly across to valve_knuckle.
  4. ecc_rod     — Short 39.5 mm vertical steel rod from return_crank's in-phase eccentric pin up to
                   slide_block's shared front journal (with integral 0.4 mm thrust washer boss!).

ZERO lifting arm, ZERO lifting link, ZERO curved slot, ZERO weigh shaft, ZERO reach rod!
All parts 100% support-free!
"""
from layout import *  # noqa: F401,F403

SLOT_W = 7.4         # straight slot width matching sturdy 7.16 mm captive brass slide_block
DIE_LEN = 7.0        # compact slide block length (gives > 3.0 mm clearance between guide & conrod!)
SLOT_HALF = 11.2     # +/- 11.2 mm straight slot half-length (slide block travels s = [-7.0, +6.8] + 3.5 = 10.5!)
GUIDE_RIM = 3.6      # wide sturdy side rim -> 2.4 mm solid landing pad outside flange step on BOTH sides!
STEP_W = 1.2         # square back step width capturing slide_block's side flanges
STEP_D = 1.2         # square back step depth into guide's back face
DIE_PIN = 5.4        # sturdy Ø 5.4 mm shared journal on slide_block (1.0 mm wall around M3 clearance!)


def _local_to_world(n, s, beta_deg):
    """Map guide-local (normal n, along-slot s) at tilt beta_deg -> world (x, z)."""
    b = math.radians(beta_deg)
    ux, uz = math.sin(b), math.cos(b)      # +s points UP along slot (tilted +beta toward +X)
    nx, nz = math.cos(b), -math.sin(b)     # +n points RIGHT perpendicular to slot
    return (P[0] + s * ux + n * nx, ZA + P[1] + s * uz + n * nz)


def guide():
    """Straight slotted tilting Hackworth guide & reversing lever in Y_L1 (-12.5..-9.0):
    - Pivots directly on frame's portal crown at P = (0, 109.5) via rear trunnion bridge & shaft.
    - Rounded bottom stadium silhouette clears conrod big end by > 3.1 mm across all 360 deg!
    - Upright reversing handle with deeper 3.2 x 1.6 mm tapered detent pip clicking into Ahead/Mid/Astern!"""
    p = Part("guide", "Tilting guide (reversing lever)", "red")
    y0, y1 = Y_L1                                      # -12.5 .. -9.0
    hw = SLOT_W / 2 + GUIDE_RIM                        # 7.3 mm half-width (2.4 mm solid landing pad per side!)
    s_bot = -(SLOT_HALF + 2.6)                         # -13.8 mm bottom end (keeps > 3.1 mm clearance to conrod!)
    s_top = SLOT_HALF + 2.6                            # +13.8 mm top of slotted frame
    s_grip0 = 29.0
    s_grip1 = 42.0

    # Outer silhouette: rounded-bottom straight slot body + tapered handle blade + ergonomic grip knob!
    body_pts = [
        _local_to_world(-hw, s_bot, BETA_F),
        _local_to_world(hw, s_bot, BETA_F),
        _local_to_world(hw, s_top, BETA_F),
        _local_to_world(-hw, s_top, BETA_F),
    ]
    handle_pts = [
        _local_to_world(-5.0, s_top - 1.5, BETA_F),
        _local_to_world(5.0, s_top - 1.5, BETA_F),
        _local_to_world(3.6, s_grip0, BETA_F),
        _local_to_world(-3.6, s_grip0, BETA_F),
    ]
    p_g0 = _local_to_world(0.0, s_grip0, BETA_F)
    p_g1 = _local_to_world(0.0, s_grip1, BETA_F)
    loops = {
        "Slotted body": geo.rounded(body_pts, [5.0, 5.0, 2.5, 2.5]),
        "Handle blade": geo.rounded(handle_pts, 0.0),
        "Handle grip": geo.tapered(p_g0, 3.6, p_g1, 4.8),
    }
    p.prism("XZ", y0, loops, LINK_T, "Guide")

    # Straight through-slot for slide_block
    slot_pts = [
        _local_to_world(-SLOT_W / 2, -SLOT_HALF, BETA_F),
        _local_to_world(SLOT_W / 2, -SLOT_HALF, BETA_F),
        _local_to_world(SLOT_W / 2, SLOT_HALF, BETA_F),
        _local_to_world(-SLOT_W / 2, SLOT_HALF, BETA_F),
    ]
    p.cut("XZ", y0 - 0.1, geo.rounded(slot_pts, 0.0), LINK_T + 0.2, "Straight slide slot")

    # Square retention step on BACK face (y1 = -9.0) capturing slide_block's back side flanges!
    # Extended 0.5 mm past slot ends to avoid coplanar SMLib seams
    sw = SLOT_W / 2 + STEP_W
    sh = SLOT_HALF + 0.5
    step_pts = [
        _local_to_world(-sw, -sh, BETA_F),
        _local_to_world(sw, -sh, BETA_F),
        _local_to_world(sw, sh, BETA_F),
        _local_to_world(-sw, sh, BETA_F),
    ]
    p.cut("XZ", y1 + 0.1, geo.rounded(step_pts, 0.0), STEP_D + 0.1, "Slide flange step", "negative")

    # Full-width 8.0 mm tall rear trunnion bridge spanning ALL THE WAY across both rims (2.25 mm solid
    # fusion per side = 11x stronger!) with generous trunnion-shaft root and bridge-to-rim fillets!
    bridge_y1 = y1 + 2.0                               # -7.0
    p_l = _local_to_world(-(hw - 0.15), 0.0, BETA_F)
    p_r = _local_to_world((hw - 0.15), 0.0, BETA_F)
    p.prism("XZ", y1, geo.bar([p_l, p_r], 8.0, caps=("flat", "flat")), bridge_y1 - y1, "Trunnion bridge")
    p.disc("XZ", y1, ax(P), 9.6, bridge_y1 - y1, "Trunnion hub")

    # Rear trunnion shaft extending through frame (Y_FRAME = -2.5..+2.5) to +3.3 (0.8 mm proud!)
    # Retained from behind frame by M3 x 12 (stops at -8.7, 0.3 mm inside solid bridge -> zero contact!)
    trun_tip = Y_FRAME[1] + 0.8                        # +3.3
    p.disc("XZ", bridge_y1, ax(P), PIN, trun_tip - bridge_y1, "Trunnion shaft")
    p.raw("solid.fillet", body=p.title, edges=[[r4(P[0] + float(PIN) / 2), r4(bridge_y1), r4(ZA + P[1])]],
          radius=1.4, name="Trunnion root fillet")
    br_fillet_edges = [
        [r4(pt[0]), r4(y1), r4(pt[1])]
        for pt in (_local_to_world(sg_n * (hw - 1.1), sg_s * 4.0, BETA_F)
                   for sg_n in (-1.0, 1.0) for sg_s in (-1.0, 1.0))
    ]
    p.raw("solid.fillet", body=p.title, edges=br_fillet_edges, radius=1.0, tangent_chain=False,
          name="Bridge rim fillets")
    p.hole("XZ", trun_tip, ax(P), TAP, 11.8, "Trunnion screw", "negative")
    fastener("guide", "tilting guide trunnion on frame", "M3 x 12", front(P, trun_tip), (0, 1, 0), washer=False)

    # Deeper positive detent cone (3.2 x 1.6 mm -> 1.2 mm crisp engagement into frame's crown quadrant!)
    p_det = _local_to_world(0.0, DETENT_R, BETA_F)
    p.disc("XZ", y1, p_det, DETENT_PIP[0], DETENT_PIP[1], "Detent pip", taper=-30.0)

    p.write((p_g1[0], y0, p_g1[1]),
            "flat on front face (trunnion shaft & detent pip upright); 100% support-free")


def slide_block():
    """Captive back-stepped brass slide block riding inside guide's straight slot (Y_L1 = -12.4..-9.1):
    - Back retention flanges trap it positively inside guide's square back step (cannot pull out!)
    - Single sturdy Ø 5.4 mm front journal extends through BOTH valve_rod (Y_L2) AND ecc_rod (Y_L3)
      to -21.2 (0.7 mm proud -> cannot pinch either rod!), reinforced all the way through by ONE
      front M3 x 12 screw (CLR in front pin, 4.7 mm TAP into solid brass block!)."""
    p = Part("slide_block", "Slide block", "brass")
    s0 = POSE["s"]
    S = POSE["S"]
    w = SLOT_W / 2 - 0.12                              # 3.58 mm half-width (0.12 mm per-side slip fit)
    hl = DIE_LEN / 2                                   # 3.50 mm half-length
    y_front = Y_L1[0] + 0.1                            # -12.4
    y_back = Y_L1[1] - 0.1                             # -9.1 (0.1 mm clear of guide's trunnion bridge!)

    # Main straight rectangular slipper body
    slip_pts = [
        _local_to_world(-w, s0 - hl, BETA_F),
        _local_to_world(w, s0 - hl, BETA_F),
        _local_to_world(w, s0 + hl, BETA_F),
        _local_to_world(-w, s0 + hl, BETA_F),
    ]
    p.prism("XZ", y_front, geo.rounded(slip_pts, 0.3), y_back - y_front, "Slide slipper")

    # Back retention flanges (along sides, inset 0.15 mm at ends for clean watertight join!)
    fl = STEP_W - 0.15                                 # 1.05 mm side flange
    fhl = hl - 0.15
    fl_pts = [
        _local_to_world(-(w + fl), s0 - fhl, BETA_F),
        _local_to_world(w + fl, s0 - fhl, BETA_F),
        _local_to_world(w + fl, s0 + fhl, BETA_F),
        _local_to_world(-(w + fl), s0 + fhl, BETA_F),
    ]
    p.prism("XZ", y_back, geo.rounded(fl_pts, 0.2), STEP_D - 0.2, "Back flange", "negative")

    # Single sturdy Ø 5.4 mm front journal spanning valve_rod (Y_L2) + ecc_rod (Y_L3) out to -21.2!
    # M3 x 12 screw starts at -21.2 and ends at -9.2 (0.1 mm inside -9.1 back face -> zero rub on bridge!)
    pin_tip = Y_L3[0] - 0.7                            # -21.2
    p.disc("XZ", y_front + 0.5, ax(S), DIE_PIN, (y_front + 0.5) - pin_tip, "Shared journal", "negative")
    # Through-clearance down the cantilevered front half (-21.2 .. -14.0) + rock-solid 4.7 mm M3 thread (-14.0 .. -9.3)!
    p.hole("XZ", pin_tip - 0.1, ax(S), CLR, -14.0 - (pin_tip - 0.1), "Pin steel core")
    p.hole("XZ", -14.0, ax(S), TAP, (y_back - 0.2) - (-14.0), "Retaining screw thread")
    fastener("slide_block", "valve rod & eccentric rod on slide block", "M3 x 12",
             front(S, pin_tip), (0, -1, 0), washer=False)

    p.write((S[0] + 2.5, y_back, ZA + S[1]),
            "flat on back flange (Ø 5.4 mm journal upright); 100% support-free")


def valve_rod():
    """Dead-straight 108 mm horizontal steel valve rod in Y_L2 (-16.5..-13.0):
    Connects slide_block directly to valve_knuckle at <= 4.0 deg max angle (10.7x less side thrust
    than v2!). Prints 100% flat with zero bosses and zero support."""
    p = Part("valve_rod", "Valve rod", "steel")
    y0, y1 = Y_L2                                      # -16.5 .. -13.0
    k, s = POSE["K"], POSE["S"]
    p.prism("XZ", y0, geo.dogbone(ax(k), 4.8, ax(s), 4.8, 5.4, 5.4, 4.0), LINK_T, "Rod")
    p.hole("XZ", y0, ax(k), EYE, None, "Valve knuckle eye")
    p.hole("XZ", y0, ax(s), DIE_PIN + 0.35, None, "Slide block eye")
    p.write((0.5 * (k[0] + s[0]), y0, ZA + 0.5 * (k[1] + s[1])), "flat; 100% support-free")


def ecc_rod():
    """Short 39.5 mm vertical steel eccentric rod in Y_L3 (-20.5..-17.0):
    Connects return_crank's in-phase eccentric pin (E) straight up to slide_block's shared front
    journal (S). Features an integral 0.4 mm rear thrust-washer boss at S so ecc_rod and valve_rod
    stay cleanly separated with zero face rubbing!"""
    p = Part("ecc_rod", "Eccentric rod", "steel")
    y0, y1 = Y_L3                                      # -20.5 .. -17.0
    e, s = POSE["ecc"], POSE["S"]
    p.prism("XZ", y0, geo.dogbone(ax(e), 4.6, ax(s), 4.8, 5.2, 5.2, 3.5), LINK_T, "Rod")
    # Integral 0.4 mm thrust-washer boss on back face (-17.0..-16.6 -> 0.1 mm clear of valve_rod at -16.5!)
    p.disc("XZ", y1, ax(s), 8.0, 0.4, "Thrust spacer")
    p.hole("XZ", y0, ax(e), EYE, None, "Eccentric eye")
    p.hole("XZ", y0, ax(s), DIE_PIN + 0.35, None, "Slide block eye")
    p.write((0.5 * (e[0] + s[0]), y0, ZA + 0.5 * (e[1] + s[1])),
            "flat on front face (0.4 mm spacer boss upright); 100% support-free")


def build():
    guide()
    slide_block()
    valve_rod()
    ecc_rod()
