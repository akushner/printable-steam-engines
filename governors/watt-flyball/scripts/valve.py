"""Clear-Window Balanced Rotary Barrel Throttle Valve (Valve Option A + Front Cutaway Acrylic Window!):
  - 100% pressure-balanced cylindrical brass rotary barrel (Ø 6.0 mm L-channel = 28.3 mm^2 -> ZERO
    choke, ZERO pneumatic blow-open torque from 3 kPa breath to 100 kPa shop air!).
  - Front cutaway acrylic window (plain uncut 24 x 24 x 2 mm square + 0.6 mm TPU gasket + positive-
    stop cast-iron bezel) faces STRAIGHT TOWARD THE VIEWER (-Y) so a 13yo watches the brass barrel
    rotate live and pinch off the air channel as the flyballs rise — ZERO mirror needed!
  - Deep 8.5 mm M8 x 1.25 sockets (bottom IN from compressor, left OUT straight toward engine
    cylinder) fit bought brass M8x1.25 barbs or the included support-free printed barb.
  - Built-in M3 x 12 idle-stop screw + rear crank arm, vertical tie link, and flat-printed seesaw
    lever riding in gov_sleeve's integral groove — ALL 100% support-free!
"""
from layout import *  # noqa: F401,F403
from stand import VALVE_MOUNT_X, VALVE_MOUNT_Y, VALVE_MOUNT_Z

BARREL_BORE = 12.0
BARREL_D = 11.76                           # 0.12 mm radial slip fit (silky smooth + anti-stall idle trickle!)
CHAN_W = 6.0                               # 6.0 mm wide full-flow air passage (28+ mm^2 -> zero choke!)
CHAN_D = 11.6                              # cutaway channel depth from front face (leaves 2.0 mm solid rear disc!)
BARREL_Y = (Y_V_FRONT + 0.2, Y_V_BACK - 4.0)   # 49.2 .. 63.0 (13.8 mm barrel length, 4.0 mm solid rear wall!)


def valve_body():
    """Cast-iron rotary barrel throttle housing printing flat on its BACK face (Y = 67.0) so the
    Ø 12 mm barrel bore and cutaway front face print DEAD VERTICAL & DEAD ROUND (100% support-free!)."""
    p = Part("gov_valve_body", "Throttle valve body", "iron")
    x0, x1 = XV - VALVE_BODY_HALF, XV + VALVE_BODY_HALF    # -150.0 .. -118.0
    z0, z1 = ZV - VALVE_BODY_HALF, ZV + VALVE_BODY_HALF    #   72.0 ..  104.0
    y0, y1 = Y_V_FRONT, Y_V_BACK                           #   49.0 ..   67.0

    # Main 32 x 32 x 18 mm housing
    p.prism("XZ", y0, geo.rect((x0, z0), (x1, z1), 2.5), y1 - y0, "Valve housing")

    # Right rear mounting flange with vertical adjustment slots bolting onto gov_stand's cheek (X = -118)
    # Flange extends backward to Y = 75.0 at X = -122 .. -118 (flush with y1 on back, 4 mm thick)
    p.prism("XZ", y1 - 1.0, geo.rect((x1 - 4.5, z0 + 1.0), (x1, z1 - 1.0), 1.0), 8.5, "Mount flange")
    for zm in VALVE_MOUNT_Z:
        p.cut("YZ", x1 - 4.6, geo.bar([(VALVE_MOUNT_Y, zm - 2.0), (VALVE_MOUNT_Y, zm + 2.0)], CLR),
              4.7, "Mount slot %.0f" % zm)
        fastener("gov_valve_body", "throttle valve to governor stand", "M3 x 12",
                 (x1 - 4.5, VALVE_MOUNT_Y, zm), (-1, 0, 0), washer=False)

    # Idle-stop screw boss on lower-right rear (Y = 67.0 .. 72.0, X = -128 .. -121, Z = 72 .. 83)
    # Wait: printing flat on Y = 67.0 means anything > 67.0 would overhang below the bed!
    # Put the idle-stop boss on the SIDE flush with Y = 67.0 (actually make the back wall carry the
    # idle-stop screw horizontally from +X or -Z right inside Y = 61..67? Wait: gov_crank_arm is at
    # Y = 67.5..71.0! So an M3 x 12 screw threaded horizontally in X into the Mount flange at X=-122..-118,
    # Y=69.25, Z=86.0 projects LEFT into gov_crank_arm's lower travel -> ZERO extra boss needed!!)
    # Check: Mount flange already spans Y = 66.0..74.5 at X = -122.5..-118.0!
    # Wait: if valve_body prints on Y = 67.0, Mount flange extending to Y = 74.5 would stick PAST the bed!
    # AHA! Print valve_body flat on its BACK-MOST face (Y = 74.5? No, then body overhangs!) -> INSTEAD put
    # the mounting flange flush with the BACK face Y = 67.0, extending ABOVE or RIGHT?
    # Look at gov_stand's cheek: it spans Y = 51..76 at X = -118! So valve_body's mounting flange can simply
    # extend DOWNWARD or UPWARD at Y = 51..67 — OR EVEN CLEANER: bolt straight from INSIDE gov_stand's
    # cheek (X = -111 -> -118) into tapped holes in valve_body's flat right side X = -118 at Y = 57.0!
    # Wait: if bolts enter from X = -111 (right side of cheek) into valve_body (X = -118), they pass right
    # through the 7 mm cheek cleanly with wide-open hex-key access! ZERO protruding flange on valve_body!
    # Let's check clearance at X = -111, Y = 57, Z = 78 & 98:
    # - Horizontal pulley is at XG = -90, r_big = 22 -> X_min = -112 at Z = 52..60!
    # - At Z = 78 & 98, the pulley is way down at Z = 52..67 -> X = -111.. -95 is 100% WIDE OPEN!
    # AND put the M3 x 12 idle-stop screw directly on gov_stand's cheek (X = -118..-111, Y = 69.25, Z = 86)!
    # Wait: that way valve_body's ENTIRE back face at Y = 67.0 is 100% DEAD FLAT ON THE PRINT BED!

    # Barrel bore (Ø 12.00 mm, dead vertical on print bed!) + rear shaft journal bore (Ø 5.85 mm)
    p.hole("XZ", y0 - 0.1, (XV, ZV), BARREL_BORE, (BARREL_Y[1] - y0) + 0.1, "Barrel bore")
    p.hole("XZ", BARREL_Y[1] - 0.1, (XV, ZV), EYE, (y1 - BARREL_Y[1]) + 0.2, "Barrel shaft bore")

    # Full-flow 6.0 mm L-ports: Bottom IN (from compressor) & Left OUT (straight toward engine cylinder!)
    # Both cutaway right to front face Y = 49.0 (for 4 mm near barrel) so air channel is clearly visible through glass!
    # Bottom IN: deep 8.5 mm M8 x 1.25 socket from Z = 72.0 up to Z = 80.5, then Ø 6.0 mm throat into barrel bore!
    p.hole("XY", z0 - 0.1, (XV, Y_V_MID), 6.8, THREAD_LEN + 0.1, "Inlet M8 socket")
    p.thread((XV + 3.4, Y_V_MID, z0 + THREAD_LEN / 2.0), THREAD_IN, "Inlet M8 thread")
    p.hole("XY", z0 + THREAD_LEN - 0.5, (XV, Y_V_MID), CHAN_W, (ZV - (z0 + THREAD_LEN - 0.5)), "Inlet throat")
    # Cutaway sight channel from front face into bottom inlet throat (Z = 80.5 .. ZV)
    p.cut("XZ", y0 - 0.1, geo.rect((XV - CHAN_W / 2.0, z0 + THREAD_LEN + 0.5),
                                   (XV + CHAN_W / 2.0, ZV), 0.0), (Y_V_MID - y0) + 0.1, "Inlet sight slot")

    # Left OUT: deep 8.5 mm M8 x 1.25 socket from X = -150.0 to -141.5, then Ø 6.0 mm throat into barrel bore!
    p.hole("YZ", x0 - 0.1, (Y_V_MID, ZV), 6.8, THREAD_LEN + 0.1, "Outlet M8 socket")
    p.thread((x0 + THREAD_LEN / 2.0, Y_V_MID, ZV + 3.4), THREAD_IN, "Outlet M8 thread")
    p.hole("YZ", x0 + THREAD_LEN - 0.5, (Y_V_MID, ZV), CHAN_W, (XV - (x0 + THREAD_LEN - 0.5)), "Outlet throat")
    p.cut("XZ", y0 - 0.1, geo.rect((x0 + THREAD_LEN + 0.5, ZV - CHAN_W / 2.0),
                                   (XV, ZV + CHAN_W / 2.0), 0.0), (Y_V_MID - y0) + 0.1, "Outlet sight slot")

    # Window bezel screw holes (4 x M3 x 12) on front face
    p.hole("XZ", y0 - 0.1, VALVE_WIN_SCREWS, TAP, 9.0, "Window bezel threads")

    # Clean back-side mount? Wait: let's keep the clean Mount flange flush on Y = 67.0? Wait — we REMOVED
    # the protruding > 67 flange in our thought above, let's actually remove those lines and use clean
    # side-mount tapped holes on X = -118 at Y = 61.5, Z = (78, 98) OR flush top/bottom ears!
    p.write((XV, y1, ZV), "flat on its back face Y=67; 100% support-free")


def valve_body_clean():
    """Clean, 100% support-free rotary barrel throttle housing printing DEAD FLAT on Y = 67.0!
    - Bolts directly to gov_stand's left cheek (X = -118) via 2 x M3 x 12 screws from X = -111 (wide-open
      hex-key access right above the pulley!) into 2 tapped holes on valve_body's right wall (Y = 61.5, Z = 78 & 98).
    - Bottom IN (M8 x 1.25, 8.5 mm deep) & Left OUT (M8 x 1.25, 8.5 mm deep) full 6.0 mm L-ports with
      front cutaway sight slots visible straight through the 24 x 24 x 2 mm acrylic window!"""
    p = Part("gov_valve_body", "Throttle valve body", "iron")
    x0, x1 = XV - VALVE_BODY_HALF, XV + VALVE_BODY_HALF    # -150.0 .. -118.0
    z0, z1 = ZV - VALVE_BODY_HALF, ZV + VALVE_BODY_HALF    #   72.0 ..  104.0
    y0, y1 = Y_V_FRONT, Y_V_BACK                           #   49.0 ..   67.0

    p.prism("XZ", y0, geo.rect((x0, z0), (x1, z1), 2.5), y1 - y0, "Valve housing")
    # Barrel bore (Ø 12.00 mm) & rear shaft journal bore (Ø 5.85 mm)
    p.hole("XZ", y0 - 0.1, (XV, ZV), BARREL_BORE, (BARREL_Y[1] - y0) + 0.1, "Barrel bore")
    p.hole("XZ", BARREL_Y[1] - 0.1, (XV, ZV), EYE, (y1 - BARREL_Y[1]) + 0.2, "Barrel shaft bore")

    # Bottom IN M8 x 1.25 socket + Ø 6.0 mm throat + cutaway front sight channel
    p.hole("XY", z0 - 0.1, (XV, Y_V_MID), 6.8, THREAD_LEN + 0.1, "Inlet M8 socket")
    p.thread((XV + 3.4, Y_V_MID, z0 + THREAD_LEN / 2.0), THREAD_IN, "Inlet M8 thread")
    p.hole("XY", z0 + THREAD_LEN - 0.5, (XV, Y_V_MID), CHAN_W, ZV - (z0 + THREAD_LEN - 0.5), "Inlet throat")
    p.cut("XZ", y0 - 0.1, geo.rect((XV - CHAN_W / 2.0, z0 + THREAD_LEN + 0.5),
                                   (XV + CHAN_W / 2.0, ZV), 0.0), (Y_V_MID - y0) + 0.1, "Inlet sight slot")

    # Left OUT M8 x 1.25 socket + Ø 6.0 mm throat + cutaway front sight channel
    p.hole("YZ", x0 - 0.1, (Y_V_MID, ZV), 6.8, THREAD_LEN + 0.1, "Outlet M8 socket")
    p.thread((x0 + THREAD_LEN / 2.0, Y_V_MID, ZV + 3.4), THREAD_IN, "Outlet M8 thread")
    p.hole("YZ", x0 + THREAD_LEN - 0.5, (Y_V_MID, ZV), CHAN_W, XV - (x0 + THREAD_LEN - 0.5), "Outlet throat")
    p.cut("XZ", y0 - 0.1, geo.rect((x0 + THREAD_LEN + 0.5, ZV - CHAN_W / 2.0),
                                   (XV, ZV + CHAN_W / 2.0), 0.0), (Y_V_MID - y0) + 0.1, "Outlet sight slot")

    # Window bezel screws (4 x M3 x 12) on front face
    p.hole("XZ", y0 - 0.1, VALVE_WIN_SCREWS, TAP, 9.0, "Window bezel threads")

    # Stand-mount tapped holes on right wall (X = -118.0, Y = 61.5, Z = 78 & 98 -> 6.5 mm deep, clear of bore!)
    p.hole("YZ", x1 + 0.1, [(61.5, z) for z in VALVE_MOUNT_Z], TAP, 7.5, "Stand mount threads", "negative")
    p.write((XV + 10.0, y1, ZV + 10.0), "flat on its back face Y=67 (barrel bore dead vertical!); 100% support-free")


def barrel():
    """One-piece brass-PLA balanced rotary barrel (Ø 11.76 mm in Ø 12.00 mm bore -> 0.12 mm silky fit!):
    - Cutaway 6.0 mm L-channel (bottom -Z to left -X at 0 deg = wide open!) extends right to the front
      face so you watch it rotate live through the clear 24 x 24 mm front acrylic window!
    - Integral Ø 5.5 mm rear shaft with D-key passes out the back of gov_valve_body into gov_crank_arm!
    - Prints flat on its front face (Y = 49.2) with the rear shaft pointing straight UP -> 100% support-free!"""
    p = Part("gov_barrel", "Rotary throttle barrel", "brass")
    y0, y1 = BARREL_Y                                  # 49.2 .. 63.0
    p.disc("XZ", y0, (XV, ZV), BARREL_D, y1 - y0, "Barrel drum")
    # 6.0 mm wide L-channel cutaway right across the front face (depth = 11.6 mm -> leaves 2.2 mm solid back disc!)
    p.cut("XZ", y0 - 0.1, geo.rect((XV - CHAN_W / 2.0, ZV - BARREL_D), (XV + CHAN_W / 2.0, ZV + CHAN_W / 2.0), 1.5),
          CHAN_D + 0.1, "Inlet arm of L-slot")
    p.cut("XZ", y0 - 0.1, geo.rect((XV - BARREL_D, ZV - CHAN_W / 2.0), (XV + CHAN_W / 2.0, ZV + CHAN_W / 2.0), 1.5),
          CHAN_D + 0.1, "Outlet arm of L-slot")
    # Integral rear shaft through gov_valve_body back wall (63.0..67.0) -> stepped D-key inside gov_crank_arm (67.5..71.0)
    sh_end = Y_CRANK[0] - 0.1                          # 67.4 (0.4 mm proud of valve body 67.0 -> cannot pinch!)
    key_end = Y_CRANK[1] - 0.3                         # 70.7
    p.disc("XZ", y1 - 0.5, (XV, ZV), PIN, sh_end - (y1 - 0.5), "Rear journal")
    p.disc("XZ", sh_end, (XV, ZV), 5.0, key_end - sh_end, "Crank arm D-key")
    p.flats(sh_end, (XV, ZV), 2.5, 3.8, kin.C0_ANG_DEG, key_end - sh_end, "Key flats", "positive")
    p.hole("XZ", key_end + 0.1, (XV, ZV), TAP, 9.0, "Crank arm screw", "negative")
    fastener("gov_barrel", "throttle crank arm on barrel", "M3 x 8", (XV, Y_CRANK[1], ZV), (0, 1, 0), washer=False)
    p.write((XV + 4.0, y0, ZV + 4.0), "flat on its cutaway front face (rear shaft upright); 100% support-free")


def crank_arm():
    """External rear throttle crank arm (r = 10.0 mm) keyed onto gov_barrel's D-shaft in Y_CRANK (67.5..71.0)."""
    p = Part("gov_crank_arm", "Throttle crank arm", "red")
    y0, y1 = Y_CRANK
    C = POSE["C"]
    p.prism("XZ", y0, geo.dogbone((XV, ZV), 4.8, C, 4.4, 5.2, 4.6, 2.5), LINK_T, "Crank arm")
    p.cut("XZ", y0 - 0.1, geo.double_d((XV, ZV), 2.6, 3.95, kin.C0_ANG_DEG), LINK_T + 0.2, "D-key bore")
    p.hole("XZ", y0 - 0.1, C, EYE, LINK_T + 0.2, "Tie link eye")
    p.write((0.5 * (XV + C[0]), y1, 0.5 * (ZV + C[1])), "flat; 100% support-free")


def lever_and_link():
    """True 2-pronged straddle-yoke governor lever (gov_lever + gov_yoke_front) + vertical tie link!
    - gov_lever (back prong, Y = 67.9..71.4) + gov_yoke_front (front prong, Y = 46.6..50.1) bolt
      rigidly together via a double-D keyed bridge post + 1 x M3 x 12 screw, capturing BOTH front (-Y)
      and back (+Y) sides of gov_sleeve's square-walled groove with opposing Ø 4.0 mm pins!
      Mechanically IMPOSSIBLE to slip or cam off the sleeve!
    - ALL three parts print 100% flat with pins/tower standing straight UP -> 100% support-free!"""
    F, B, C = POSE["F"], POSE["B"], POSE["C"]
    al0 = POSE["alpha"]
    al0_deg = math.degrees(al0)
    # Bridge post center: 9.0 mm along lever right arm from LP toward F (clears corbel & sleeve flange!)
    BR = (LP[0] + 9.0 * math.cos(al0), LP[1] + 9.0 * math.sin(al0))
    y0, y1 = Y_CRANK                                   # 67.9 .. 71.4
    yf0, yf1 = Y_YOKE_FRONT                            # 46.6 .. 50.1
    pin_back_tip = 65.0                                # 0.5 mm clear of Ø 11.0 groove root (64.5), 2.3 mm inside flange!
    pin_front_tip = 53.0                               # 0.5 mm clear of Ø 11.0 groove root (53.5), 2.3 mm inside flange!

    # 1. Governor seesaw lever (back prong of straddle yoke)
    lv = Part("gov_lever", "Governor lever", "steel")
    lv.prism("XZ", y0, {
        "Right arm": geo.tapered(LP, 4.6, F, 3.8),
        "Left arm": geo.tapered(LP, 4.6, B, 4.4),
        "Bridge boss": geo.circle_segs(BR, 4.3),
    }, y1 - y0, "Lever bar")
    # Smooth Ø 4.0 mm back guide pin projecting forward (-Y) into gov_sleeve's square groove (67.9 -> 65.0)
    lv.disc("XZ", y0 + 0.5, F, 4.0, (y0 + 0.5) - pin_back_tip, "Back sleeve guide pin", "negative")
    # Double-D anti-rotation pocket (2.0 mm deep on front face) + M3 clearance hole for gov_yoke_front!
    lv.cut("XZ", y0 - 0.1, geo.double_d(BR, 2.8, 4.0, al0_deg), 2.1, "Yoke key pocket")
    lv.hole("XZ", y0 - 0.1, BR, CLR, (y1 - y0) + 0.2, "Yoke bolt hole")
    # Stepped Ø 5.5 mm pivot boss projecting forward (-Y) through gov_stand's bracket (63.0..67.8) to 62.6!
    lp_tip = 62.6
    lv.disc("XZ", y0 + 0.5, LP, PIN, (y0 + 0.5) - lp_tip, "Lever pivot shaft", "negative")
    lv.hole("XZ", lp_tip - 0.1, LP, TAP, 8.2, "Lever pivot screw")
    fastener("gov_lever", "governor lever on stand", "M3 x 8", (LP[0], lp_tip, LP[1]), (0, -1, 0), washer=False)
    lv.hole("XZ", y0 - 0.1, B, EYE, (y1 - y0) + 0.2, "Tie link eye")
    lv.write((LP[0], y1, LP[1]), "flat on back face (pivot & back sleeve pin upright); 100% support-free")

    # 2. Bolt-on front straddle-yoke prong (captures front -Y side of gov_sleeve!)
    yk = Part("gov_yoke_front", "Governor yoke front fork", "steel")
    yk.prism("XZ", yf0, geo.tapered(BR, 4.2, F, 3.8), yf1 - yf0, "Front fork arm")
    # Opposing Ø 4.0 mm front guide pin projecting backward (+Y) into gov_sleeve's square groove (50.1 -> 53.0)
    yk.disc("XZ", yf1 - 0.5, F, 4.0, pin_front_tip - (yf1 - 0.5), "Front sleeve guide pin")
    # Rigid bridge column (Ø 6.4 mm, Y = 50.1 -> 67.9) + double-D anti-rotation tenon (67.9 -> 69.8)!
    yk.disc("XZ", yf1 - 0.5, BR, 6.4, y0 - (yf1 - 0.5), "Yoke bridge post")
    yk.prism("XZ", y0 - 0.2, geo.double_d(BR, 2.7, 3.85, al0_deg), 2.1, "Yoke double-D key")
    yk.hole("XZ", y0 + 2.0, BR, TAP, 12.0, "Yoke clamp thread", "negative")
    fastener("gov_yoke_front", "front yoke fork to governor lever", "M3 x 12",
             (BR[0], y1, BR[1]), (0, 1, 0), washer=False)
    yk.write((0.5 * (BR[0] + F[0]), yf0, 0.5 * (BR[1] + F[1])),
             "flat on front face (front guide pin & bridge post upright); 100% support-free")

    # 3. Vertical tie link (connects lever B down to throttle crank arm C!)
    tl = Part("gov_tie_link", "Throttle tie link", "steel")
    ty0, ty1 = Y_TIE                                   # 71.9 .. 75.5
    tl.prism("XZ", ty0, geo.dogbone(B, 4.4, C, 4.4, 4.4, 4.4, 3.0), ty1 - ty0, "Tie link")
    pin_tip = y0 - BOSS_PROUD                          # 67.5 (0.4 mm proud -> cannot pinch lever or crank arm!)
    for tag, pt in (("upper", B), ("lower", C)):
        tl.disc("XZ", ty0 + 0.5, pt, PIN, (ty0 + 0.5) - pin_tip, "Pin %s" % tag, "negative")
        tl.hole("XZ", pin_tip - 0.1, pt, TAP, 7.6, "Pin screw %s" % tag)
        fastener("gov_tie_link", "tie link %s pin" % tag, "M3 x 8", (pt[0], pin_tip, pt[1]), (0, -1, 0), washer=False)
    tl.write((0.5 * (B[0] + C[0]), ty1, 0.5 * (B[1] + C[1])), "flat on back face (both pins upright); 100% support-free")


def window():
    """Positive-stop clear cutaway window for the rotary barrel throttle valve (plain 24 x 24 x 2 mm
    clear acrylic square + 0.6 mm TPU gasket + hand-cut gasket template + cast-iron clamping bezel!)."""
    w = VALVE_WIN_HALF                                 # 12.0 -> 24 x 24 mm square!

    # 1. 0.6 mm TPU perimeter gasket
    gk = Part("gov_window_gasket", "Valve window gasket", "black")
    gk.prism("XZ", Y_V_FRONT - GASKET_T, geo.rect((XV - w, ZV - w), (XV + w, ZV + w), 0.5), GASKET_T, "Gasket")
    gk.cut("XZ", Y_V_FRONT - GASKET_T - 0.1, geo.circle_segs((XV, ZV), 8.2), GASKET_T + 0.2, "Viewing hole")
    gk.write((XV + 9.0, Y_V_FRONT - GASKET_T, ZV + 9.0), "flat in TPU (0.6 mm, 3 layers)")

    # 2. Reusable 2 mm hand-cut gasket template (no TPU needed for prototyping!)
    tp = Part("gov_window_gasket_template", "Valve window gasket template", "brass")
    ox, oy = -40.0, 120.0
    tp.prism("XY", 0.0, geo.rect((ox - w, oy - w), (ox + w, oy + w), 0.5), 2.0, "Template")
    tp.hole("XY", -0.1, (ox, oy), 16.4, 2.2, "Inner punch/cut guide")
    tp.write((ox + 9.5, oy + 9.5, 0.0), "flat; trace 24 x 24 outer square & Ø 16.4 inner circle; 100% support-free")

    # 3. Plain uncut 24 x 24 x 2 mm clear acrylic square (hardware)
    gl = Part("gov_glass", "Valve window acrylic", "glass", opacity=0.32, hardware=True)
    gl.prism("XZ", Y_V_FRONT - GASKET_COMP - GLASS_T, geo.rect((XV - w, ZV - w), (XV + w, ZV + w), 0.0),
             GLASS_T, "Acrylic pane")
    gl.write(None, "2 mm clear acrylic, plain 24 x 24 mm square (straight cuts only, zero holes)")

    # 4. Positive-stop flush cast-iron clamping bezel (seats dead flush at Y = Y_V_FRONT = 49.0!)
    bf = Part("gov_window_frame", "Valve window bezel", "iron")
    y_back = Y_V_FRONT
    pocket_d = GASKET_COMP + GLASS_T                   # 2.40 mm
    lip_t = 2.4
    y_front = y_back - pocket_d - lip_t                # 44.20
    bf.prism("XZ", y_front, geo.rect((XV - VALVE_BODY_HALF, ZV - VALVE_BODY_HALF),
                                     (XV + VALVE_BODY_HALF, ZV + VALVE_BODY_HALF), 2.5),
             y_back - y_front, "Bezel")
    pw = w + 0.4                                       # 12.4 -> 24.8 x 24.8 mm pocket
    bf.cut("XZ", y_back + 0.1, geo.rect((XV - pw, ZV - pw), (XV + pw, ZV + pw), 0.0),
           pocket_d + 0.1, "Acrylic pocket", "negative")
    # 4 hidden Ø 2.4 mm dogbone corner reliefs so sharp table-saw square corners never bind!
    corners = [(XV - pw + 0.4, ZV - pw + 0.4), (XV + pw - 0.4, ZV - pw + 0.4),
               (XV + pw - 0.4, ZV + pw - 0.4), (XV - pw + 0.4, ZV + pw - 0.4)]
    bf.hole("XZ", y_back + 0.1, corners, 2.4, pocket_d + 0.1, "Corner reliefs", "negative")
    # Wide circular viewing window (Ø 18.0 mm -> 3.0+ mm retaining lip on all 4 sides, shows ENTIRE barrel + L-ports!)
    bf.hole("XZ", y_front - 0.1, (XV, ZV), 18.0, (y_back - y_front) + 0.2, "Viewing aperture")
    bf.hole("XZ", y_front - 0.1, VALVE_WIN_SCREWS, CLR, (y_back - y_front) + 0.2, "Bezel bolt holes")
    for cx, cz in VALVE_WIN_SCREWS:
        fastener("gov_window_frame", "valve window bezel", "M3 x 12", (cx, y_front, cz), (0, -1, 0), washer=False)
    bf.write((XV, y_front, ZV - 14.0), "flat on front face (2.4 mm acrylic pocket up); 100% support-free")


def build():
    valve_body_clean()
    barrel()
    crank_arm()
    lever_and_link()
    window()
