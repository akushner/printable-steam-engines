"""Valve gear (17)-(25) — true Hedin architecture at 2x imperial scale:
  17 Valve block (bolted to right face of frame_right, with internal steam grooves)
  18 Spool valve (2.500 rod + 0.500 clevis eye, 0.240/0.620/0.260 lands & exhaust flat, zero overhangs)
  19 Valve bracket (forked bracket bolted below steam connection on right face of valve block)
  20 Link (0.640 hanging fulcrum from bracket to lever middle pivot)
  21 Lever pair (0.750 spool arm, 0.620 strap arm, 1.180 span, straddling link/eye/strap)
  22 Eccentric strap (FLAT, straight 3.320 bar through the right frame plate slot -> zero overhangs!)
  23 Eccentric (inside the frame on the crankshaft, 7/32 in = 0.21875 in offset)
  24 Pivot pins (4x 4 mm brass rod: 1 long in bracket fork, 3 short in lever pair)
  25 Steam connection (bolted to right face of valve block at intake)
"""
import kin
from layout import *  # noqa: F401,F403

S0 = kin.solve(0.0)
C = (0.0, float(Z_CRANK))
O = S0["ecc_hub"]             # eccentric hub centre at THETA0
B = kin.BRACKET_PIVOT         # bracket pivot (2.430, ~4.624)
M = S0["lever_m"]             # link bottom / lever middle hole
S_EYE = S0["spool_eye"]       # spool clevis eye hole (1.750, S0["spool_z"])
R_END = S0["lever_r"]         # strap small end / lever right hole

PIN_HOLE_D = mm(float(PIVOT_PIN_D) / 25.4 + float(PIN_FIT_CLEAR))   # 4.10 mm clearance for 4 mm brass rod


def valve_block():
    p = Part("valve_block", "Valve block", "brass")
    x0, z0 = VALVE_BLOCK_X0, VALVE_BLOCK_Z0
    p.prism("XZ", mm(Y_VALVE[0]),
            geo.rect((mm(x0), mm(z0)), (mm(x0 + VALVE_BLOCK_W), mm(z0 + VALVE_BLOCK_H)), 0.0),
            mm(VALVE_BLOCK_D), "Block")
    # Vertical blind spool bore from bottom (Z = z0) up to z0 + 2.810 (leaving 0.190 solid top cap ->
    # replaces soldered top plug cleanly and prints top-face-down with zero overhangs!)
    bore_h = VALVE_BLOCK_H - 0.190
    p.hole("XY", mm(z0), (mm(SPOOL_X), mm(Y_MID)), VALVE_BORE_D, mm(bore_h), "Valve bore", "positive")
    # Two vertical steam grooves on left mating face (X = x0), 0.125 deep x 0.250 wide, linking the
    # 1.000-spaced valve ports (7.080, 6.080) to the 2.500-spaced frame cylinder ports (7.680, 5.180)!
    gr_w = 0.250
    for name, za, zb in (("Upper steam groove", VALVE_PORT_UP - 0.125, CYL_PORT_Z_UP + 0.150),
                         ("Lower steam groove", CYL_PORT_Z_DN - 0.150, VALVE_PORT_DN + 0.125)):
        gr = geo.rect((mm(Y_MID - gr_w / 2), mm(za)), (mm(Y_MID + gr_w / 2), mm(zb)), mm(gr_w / 2))
        p.cut("YZ", mm(x0), [gr], mm(0.125), name, "positive")
    # Two 3/16 in cylinder ports from left face into the valve bore
    p.hole("YZ", mm(x0), [(mm(Y_MID), mm(VALVE_PORT_UP)), (mm(Y_MID), mm(VALVE_PORT_DN))],
           mm(VALVE_CYL_PORT_D), mm(VALVE_BLOCK_W / 2), "Cylinder ports", "positive")
    # Central 3/8 in intake port on RIGHT face (X = x0 + VALVE_BLOCK_W) into the valve bore
    x1 = x0 + VALVE_BLOCK_W
    p.hole("YZ", mm(x1), (mm(Y_MID), mm(VALVE_PORT_IN)),
           mm(VALVE_IN_PORT_D), mm(VALVE_BLOCK_W / 2), "Intake port", "negative")
    # Two 5/16 in exhaust ports on FRONT face (Y = Y_VALVE[0]) into the valve bore
    p.hole("XZ", mm(Y_VALVE[0]), [(mm(SPOOL_X), mm(VALVE_EXH_UP)), (mm(SPOOL_X), mm(VALVE_EXH_DN))],
           mm(VALVE_EXH_PORT_D), mm(VALVE_BLOCK_D / 2), "Exhaust ports", "positive")
    # M3 tap holes on RIGHT face: 4 for Steam Connection (25), 2 at bottom for Valve Bracket (19)
    dy_s, dz_s = 0.430, 0.250       # 2x Hedin .43/2 and .25/2 -> 0.860 apart in Y, 0.500 apart in Z
    sc_pts = [
        (mm(Y_MID - dy_s), mm(VALVE_PORT_IN - dz_s)), (mm(Y_MID + dy_s), mm(VALVE_PORT_IN - dz_s)),
        (mm(Y_MID - dy_s), mm(VALVE_PORT_IN + dz_s)), (mm(Y_MID + dy_s), mm(VALVE_PORT_IN + dz_s)),
    ]
    p.hole("YZ", mm(x1), sc_pts, M3_TAP, 10.0, "Steam conn taps", "negative")
    brk_z = z0 + 0.240              # 2x Hedin 0.12 above block bottom
    brk_pts = [(mm(Y_MID - dy_s), mm(brk_z)), (mm(Y_MID + dy_s), mm(brk_z))]
    p.hole("YZ", mm(x1), brk_pts, M3_TAP, 10.0, "Bracket taps", "negative")
    # Two M3 tap holes on LEFT face (for bolting to frame_right in FDM)
    p.hole("YZ", mm(x0), [(mm(0.3125), mm(Z_CHAMBER_MID)), (mm(1.1875), mm(Z_CHAMBER_MID))],
           M3_TAP, 10.0, "Frame mount taps", "positive")
    # Break exposed exterior edges of the valve block (keeping left frame-mating face dead flat!)
    p.raw("solid.chamfer",
          edges=[[mm(x1), mm(Y_VALVE[0]), mm(Z_CHAMBER_MID)],
                 [mm(x1), mm(Y_VALVE[1]), mm(Z_CHAMBER_MID)],
                 [mm(SPOOL_X), mm(Y_VALVE[0]), mm(z0)],
                 [mm(SPOOL_X), mm(Y_VALVE[1]), mm(z0)],
                 [mm(x1), mm(Y_MID), mm(z0)],
                 [mm(SPOOL_X), mm(Y_VALVE[0]), mm(z0 + VALVE_BLOCK_H)],
                 [mm(SPOOL_X), mm(Y_VALVE[1]), mm(z0 + VALVE_BLOCK_H)],
                 [mm(x1), mm(Y_MID), mm(z0 + VALVE_BLOCK_H)]],
          distance=1.0, name="Exterior edge breaks")
    # Print TOP face DOWN (Z = z0 + VALVE_BLOCK_H) so the blind vertical bore prints open UP!
    p.write((mm(x0 + 0.25), mm(Y_MID), mm(z0 + VALVE_BLOCK_H)),
            "brass (0.12 mm, solid), top face down (bore open up); no supports")


def spool():
    p = Part("spool", "Spool valve", "steel")
    # Real Hedin spool profile at 2x, printed TOP-END DOWN (Z = z_top) with 45 deg internal transitions
    # so there are ZERO overhangs while preserving the exact sharp metering edges!
    eye_z = S_EYE[1]
    z_top = eye_z + SPOOL_TOTAL_L         # top end of spool at THETA0
    r_od = mm((float(VALVE_BORE_D) - float(SPOOL_CLEAR)) / 2.0)
    r_nk = mm(SPOOL_NECK_D / 2.0)
    dr = r_od - r_nk                      # 45 deg cone height = radial step (~2.0 mm = 0.080 in)

    # Revolve the cylindrical body (from z_top down to z_rod_bot = z_top - 2.500) around vertical axis
    # at (SPOOL_X, Y_MID). In XZ plane at Y = Y_MID: profile X = SPOOL_X + r, Z = z.
    z1_lo = mm(z_top - SPOOL_LAND1[1])    # bottom of upper land (metering edge 1)
    z2_hi = mm(z_top - SPOOL_LAND2[0])    # top of middle land (metering edge 2)
    z_bot = mm(z_top - SPOOL_ROD_L)       # bottom of cylindrical rod (top of clevis eye)
    sx = mm(SPOOL_X)
    axis = {"origin": [sx, mm(Y_MID), mm(z_top)], "dir": [0.0, 0.0, 1.0]}
    # Printed TOP-END DOWN (so +Z in print = -Z in world!):
    # Going from z_top toward z_bot:
    #   1) top land (r_od) -> steps INWARD to r_nk at z1_lo (zero overhang!)
    #   2) neck (r_nk) -> steps OUTWARD to r_od at z2_hi via a 45 deg cone from z2_hi + dr to z2_hi
    #      (keeps the sharp OD metering corner at z2_hi AND has zero overhang when printed top-down!)
    #   3) middle land + lower body (r_od) down to z_bot.
    prof = [
        (sx, mm(z_top)),
        (sx + r_od, mm(z_top)),
        (sx + r_od, z1_lo),
        (sx + r_nk, z1_lo),
        (sx + r_nk, z2_hi + dr),
        (sx + r_od, z2_hi),
        (sx + r_od, z_bot),
        (sx, z_bot),
    ]
    p.revolve("XZ", mm(Y_MID), geo.rounded(prof, 0.0), axis, "Spool body")

    # Exhaust flat ("flat face turned to exhaust port", facing FRONT -Y) spanning SPOOL_FLAT_Z = 1.120..1.740
    # Cut a 0.140 in deep D-flat on the front (-Y) side, ramped at 45 deg at the bottom end (1.740)
    # so printing top-down has zero overhang!
    zf_hi = mm(z_top - SPOOL_FLAT_Z[0])
    zf_lo = mm(z_top - SPOOL_FLAT_Z[1])
    flat_d = mm(0.140)
    y_front = mm(Y_MID) - r_od
    # Cut in YZ plane across the full X width of the spool
    cut_poly = geo.rounded([
        (y_front - 1.0, zf_hi),
        (y_front + flat_d, zf_hi),
        (y_front + flat_d, zf_lo + flat_d),
        (y_front - 1.0, zf_lo - 1.0),
    ], 0.0)
    p.cut("YZ", sx - r_od - 1.0, [cut_poly], 2.0 * r_od + 2.0, "Exhaust flat", "positive")

    # Integral clevis eye at the bottom (0.250 thick in Y, 0.375 wide in X, 4 mm pivot hole at eye_z)
    eye_h = (z_top - SPOOL_ROD_L) - eye_z + 0.05   # slight overlap into spool rod
    eye_bar = geo.bar([(mm(SPOOL_X), mm(eye_z)), (mm(SPOOL_X), mm(eye_z + eye_h))], mm(0.375))
    p.prism("XZ", mm(Y_STRAP[0]), eye_bar, mm(0.250), "Clevis eye")
    p.hole("XZ", mm(Y_STRAP[0]), (mm(SPOOL_X), mm(eye_z)), PIN_HOLE_D, mm(0.250), "Eye pin hole")

    # Print TOP END DOWN (z_top on the bed) -> zero overhangs!
    p.write((sx, mm(Y_MID), mm(z_top)),
            "light-grey PLA (0.12 mm, solid, brim), top end down; no supports")


def bracket():
    p = Part("bracket", "Valve bracket", "brass")
    # Bolted to right face of valve block (X = BRACKET_X0 = 2.250).
    # Top mounting flange: 1.250 deep (Y = 0.125..1.375), Z = 4.940..5.420 (2x Hedin 0.24+0.24),
    # 0.1875 thick in X, with two vertically slotted M3 holes (+-0.060 in adjustment!).
    # Fork cheeks: Y = 0.375..0.615 and 0.885..1.125 (0.270 gap straddling the 0.250 Link),
    # protruding 0.375 in +X (X = 2.250..2.625) down to B[1] - 0.1875.
    x0 = BRACKET_X0
    z_top = VALVE_BLOCK_Z0 + 0.480
    z_flange_lo = VALVE_BLOCK_Z0
    z_fork_lo = B[1] - 0.1875
    # Mounting flange (back face at X = x0)
    p.prism("YZ", mm(x0),
            geo.rect((mm(Y_VALVE[0]), mm(z_flange_lo)), (mm(Y_VALVE[1]), mm(z_top)), 0.0),
            mm(0.1875), "Flange")
    # Two slotted M3 mounting holes (+-0.060 vertical slot centred at z = VALVE_BLOCK_Z0 + 0.240)
    dy_s = 0.430
    brk_z = VALVE_BLOCK_Z0 + 0.240
    slot_r = float(M3_CLR) / 2.0
    slots = [
        geo.rect((mm(Y_MID + sgn * dy_s) - slot_r, mm(brk_z - 0.060) - slot_r),
                 (mm(Y_MID + sgn * dy_s) + slot_r, mm(brk_z + 0.060) + slot_r), slot_r)
        for sgn in (-1, 1)
    ]
    p.cut("YZ", mm(x0), slots, mm(0.1875), "Adjustment slots")
    # Two fork cheeks (0.160 thick each -> clears M3 mounting screw heads at dy = +-0.430 cleanly)
    y_cheeks = ((Y_MID - BRACKET_SLOT_W / 2 - 0.160, Y_MID - BRACKET_SLOT_W / 2),
                (Y_MID + BRACKET_SLOT_W / 2, Y_MID + BRACKET_SLOT_W / 2 + 0.160))
    cheek_poly = geo.rounded([
        (mm(x0), mm(z_fork_lo)),
        (mm(x0 + BRACKET_PROTRUDE), mm(z_fork_lo)),
        (mm(x0 + BRACKET_PROTRUDE), mm(z_top)),
        (mm(x0), mm(z_top)),
    ], 1.5)
    for k, (ya, yb) in enumerate(y_cheeks):
        p.prism("XZ", mm(ya), cheek_poly, mm(yb - ya), "Fork cheek %d" % (k + 1))
        p.hole("XZ", mm(ya), (mm(B[0]), mm(B[1])), PIN_HOLE_D, mm(yb - ya), "Pivot hole %d" % (k + 1))
    # M3 x 10 mounting screws
    for sgn in (-1, 1):
        fastener("bracket", "bracket screw", "M3 x 10",
                 (mm(x0 + 0.1875), mm(Y_MID + sgn * dy_s), mm(brk_z)), (1, 0, 0), washer=False)
    # Print back mounting face (X = x0) DOWN, fork pointing UP -> zero overhangs!
    p.write((mm(x0), mm(Y_MID), mm(z_top - 0.20)),
            "brass, back face down (fork up); no supports")


def link():
    p = Part("link", "Fulcrum link", "steel")
    # 0.640 centres, hanging from bracket pivot B to lever middle hole M, 0.250 thick (Y_STRAP)
    bar = geo.bar([(mm(B[0]), mm(B[1])), (mm(M[0]), mm(M[1]))], mm(LINK_W))
    p.prism("XZ", mm(Y_STRAP[0]), bar, mm(0.250), "Bar")
    p.hole("XZ", mm(Y_STRAP[0]), [(mm(B[0]), mm(B[1])), (mm(M[0]), mm(M[1]))],
           PIN_HOLE_D, mm(0.250), "Pin holes")
    mid = ((B[0] + M[0]) / 2, (B[1] + M[1]) / 2)
    p.write((mm(mid[0]), mm(Y_STRAP[0]), mm(mid[1])), "light-grey PLA, flat on face; no supports")


def levers():
    # Pair of triangular bell-crank lever plates (21), 0.125 thick, straddling Link / Spool eye / Strap
    # Three holes: S_EYE (left, 0.750 from M), M (middle, Link), R_END (right, 0.620 from M).
    # Build as union of two rounded bars (S_EYE-M and M-R_END) + web triangle so each hole has a full
    # 0.1875 in (4.76 mm) radius boss around the 4 mm pin!
    for k, (y0, y1) in enumerate(Y_LEVER):
        name = "lever_front" if k == 0 else "lever_back"
        title = "Lever, front" if k == 0 else "Lever, back"
        p = Part(name, title, "brass")
        t = mm(y1 - y0)
        p.prism("XZ", mm(y0),
                geo.bar([(mm(S_EYE[0]), mm(S_EYE[1])), (mm(M[0]), mm(M[1]))], mm(2 * LEVER_END_R)),
                t, "Spool arm")
        p.prism("XZ", mm(y0),
                geo.bar([(mm(M[0]), mm(M[1])), (mm(R_END[0]), mm(R_END[1]))], mm(2 * LEVER_END_R)),
                t, "Strap arm")
        p.prism("XZ", mm(y0),
                geo.bar([(mm(S_EYE[0]), mm(S_EYE[1])), (mm(R_END[0]), mm(R_END[1]))], mm(0.250)),
                t, "Web")
        p.hole("XZ", mm(y0),
               [(mm(S_EYE[0]), mm(S_EYE[1])), (mm(M[0]), mm(M[1])), (mm(R_END[0]), mm(R_END[1]))],
               PIN_HOLE_D, t, "Pin holes")
        if k == 0:
            cx = (S_EYE[0] + M[0] + R_END[0]) / 3.0
            cz = (S_EYE[1] + M[1] + R_END[1]) / 3.0
            p.write((mm(cx), mm(y0), mm(cz)), "brass, flat on face; no supports")
        else:
            p.write(None, copy_of="lever_front")


def strap():
    p = Part("strap", "Eccentric strap", "steel")
    # FLAT, STRAIGHT Hedin eccentric strap (3.320 centres, 0.250 thick at Y_STRAP = 0.625..0.875)!
    # Passes cleanly through the 0.375 wide vertical slot in frame_right -> zero overhangs!
    ox, oz = O
    rx, rz = R_END
    ux, uz = rx - ox, rz - oz
    ln = math.hypot(ux, uz)
    ux, uz = ux / ln, uz / ln
    # Start bar slightly inside the outer ring (r = 0.60 in from O) so it unions cleanly with ring
    b0 = (ox + 0.58 * ux, oz + 0.58 * uz)
    t = mm(Y_STRAP[1] - Y_STRAP[0])
    p.disc("XZ", mm(Y_STRAP[0]), (mm(ox), mm(oz)), mm(STRAP_RING_OD), t, "Ring")
    p.prism("XZ", mm(Y_STRAP[0]),
            geo.bar([(mm(b0[0]), mm(b0[1])), (mm(rx), mm(rz))], mm(STRAP_W)), t, "Bar")
    p.hole("XZ", mm(Y_STRAP[0]), (mm(ox), mm(oz)), ECC_HUB_D + SHAFT_CLEAR, t, "Eccentric bore")
    p.hole("XZ", mm(Y_STRAP[0]), (mm(rx), mm(rz)), PIN_HOLE_D, t, "Small end hole")
    # Break exposed perimeter on front face (prints back face down -> chamfer UP!)
    p.raw("solid.chamfer", edges=[[mm(ox - STRAP_RING_OD / 2), mm(Y_STRAP[0]), mm(oz)]],
          distance=0.6, tangent_chain=True, name="Outer edge break")
    mid = ((b0[0] + rx) / 2, (b0[1] + rz) / 2)
    p.write((mm(mid[0]), mm(Y_STRAP[1]), mm(mid[1])), "light-grey PLA, back face down (bevel up); no supports")


def eccentric():
    p = Part("eccentric", "Eccentric", "steel")
    # Inside the frame on the 5 mm crankshaft: disc (1.250 dia, Y = 0.875..1.225) + hub (1.000 dia,
    # Y = 0.625..0.875). Shaft bore (5.10 mm) offset 7/32 in (0.21875) from disc/hub centre O!
    ox, oz = O
    disc_t = Y_ECC_DISC[1] - Y_ECC_DISC[0]
    hub_t = Y_ECC_HUB[1] - Y_ECC_HUB[0]
    ym_disc = mm(0.5 * (Y_ECC_DISC[0] + Y_ECC_DISC[1]))
    p.disc("XZ", mm(Y_ECC_DISC[0]), (mm(ox), mm(oz)), ECC_D, mm(disc_t), "Disc")
    p.disc("XZ", mm(Y_ECC_HUB[0]), (mm(ox), mm(oz)), ECC_HUB_D, mm(hub_t + 0.01), "Hub")
    p.hole("XZ", mm(Y_ECC_HUB[0]), (mm(C[0]), mm(C[1])), SHAFT_ROD_D + ROD_PRESS_FIT, mm(hub_t + disc_t), "5 mm shaft bore")
    # Radial M3 x 10 set screw on +X side of eccentric disc (flat spotface at x_rim - 1.0 -> 0.44 mm clear of 5 mm rod!)
    r_disc = float(ECC_D) / 2.0
    x_rim = ox + math.sqrt(max(0.01, r_disc * r_disc - (C[1] - oz) ** 2))
    x_seat = mm(x_rim) - 1.0
    p.hole("YZ", mm(x_rim) + 2.0, (ym_disc, mm(C[1])), M3_CBORE, 3.0, "Set screw spotface", "negative")
    p.hole("YZ", x_seat, (ym_disc, mm(C[1])), M3_TAP, x_seat - 2.0, "Set screw tap", "negative")
    fastener("eccentric", "eccentric set screw", "M3 x 10", (x_seat, ym_disc, mm(C[1])), (1, 0, 0), washer=False)
    # Print BACK face of disc (Y_ECC_DISC[1]) DOWN, hub pointing UP -> zero overhangs!
    dx, dz = ox - C[0], oz - C[1]
    n = math.hypot(dx, dz) or 1.0
    px, pz = ox + 0.35 * dx / n, oz + 0.35 * dz / n
    p.write((mm(px), mm(Y_ECC_DISC[1]), mm(pz)),
            "light-grey PLA (solid), disc back face down (hub up); locks on 5 mm crankshaft with M3 x 10")


def pivot_pins():
    # Four 4 mm brass rod pivot pins (hardware=True):
    #   1 long (22 mm) in Valve Bracket fork (at B)
    #   3 short (16 mm) through Lever pair (at M, S_EYE, R_END)
    spots = [
        ("pivot_pin_brk", "Pivot pin, bracket", B, PIN_LEN_LONG, Y_MID - PIN_LEN_LONG / 2),
        ("pivot_pin_mid", "Pivot pin, lever mid", M, PIN_LEN_SHORT, Y_MID - PIN_LEN_SHORT / 2),
        ("pivot_pin_eye", "Pivot pin, spool eye", S_EYE, PIN_LEN_SHORT, Y_MID - PIN_LEN_SHORT / 2),
        ("pivot_pin_str", "Pivot pin, strap end", R_END, PIN_LEN_SHORT, Y_MID - PIN_LEN_SHORT / 2),
    ]
    for name, title, pt, ln, y0 in spots:
        p = Part(name, title, "brass", hardware=True)
        p.disc("XZ", mm(y0), (mm(pt[0]), mm(pt[1])), PIVOT_PIN_D, mm(ln), "Pin")
        p.write(None, "4 mm brass rod, %.1f mm long" % mm(ln))


def steam_connection():
    p = Part("steam_connection", "Steam connection", "brass")
    # Bolted to RIGHT face of valve block (X = 2.250), centred on intake (Y_MID, VALVE_PORT_IN).
    # Carries the repo-standard M8 x 1.25 threaded socket for the screw-in hose barb (5-6 mm hose).
    x0 = BRACKET_X0
    iz = VALVE_PORT_IN
    x_tip = mm(x0 + STEAM_FLANGE_T + STEAM_BOSS_L)
    p.prism("YZ", mm(x0),
            geo.rect((mm(Y_MID - STEAM_FLANGE_D / 2), mm(iz - STEAM_FLANGE_H / 2)),
                     (mm(Y_MID + STEAM_FLANGE_D / 2), mm(iz + STEAM_FLANGE_H / 2)), 1.5),
            mm(STEAM_FLANGE_T), "Flange")
    p.disc("YZ", mm(x0 + STEAM_FLANGE_T), (mm(Y_MID), mm(iz)),
           mm(STEAM_BOSS_D), mm(STEAM_BOSS_L), "Boss")
    # Air passage from flange back into the threaded socket
    p.hole("YZ", mm(x0), (mm(Y_MID), mm(iz)), mm(STEAM_BORE_D),
           mm(STEAM_FLANGE_T + STEAM_BOSS_L), "Steam bore")
    # Repo-standard M8 x 1.25 threaded socket at the outer end of the boss (+X face)
    p.hole("YZ", x_tip, (mm(Y_MID), mm(iz)), SOCKET_D, THREAD_LEN + SOCKET_FLOOR,
           "Barb socket", "negative")
    p.thread((x_tip - THREAD_LEN / 2.0, mm(Y_MID) + SOCKET_D / 2.0, mm(iz)),
             THREAD_IN, "Barb socket thread")
    dy_s, dz_s = 0.430, 0.250
    pts = [
        (mm(Y_MID - dy_s), mm(iz - dz_s)), (mm(Y_MID + dy_s), mm(iz - dz_s)),
        (mm(Y_MID - dy_s), mm(iz + dz_s)), (mm(Y_MID + dy_s), mm(iz + dz_s)),
    ]
    p.hole("YZ", mm(x0), pts, M3_CLR, mm(STEAM_FLANGE_T), "Mounting holes")
    for sy, sz in pts:
        fastener("steam_connection", "steam connection screw", "M3 x 10",
                 (mm(x0 + STEAM_FLANGE_T), sy, sz), (1, 0, 0), washer=False)
    p.raw("solid.chamfer",
          edges=[[mm(x0 + STEAM_FLANGE_T), mm(Y_MID), mm(iz + STEAM_FLANGE_H / 2)],
                 [mm(x0 + STEAM_FLANGE_T), mm(Y_MID), mm(iz - STEAM_FLANGE_H / 2)],
                 [mm(x0 + STEAM_FLANGE_T), mm(Y_MID - STEAM_FLANGE_D / 2), mm(iz)],
                 [mm(x0 + STEAM_FLANGE_T), mm(Y_MID + STEAM_FLANGE_D / 2), mm(iz)],
                 [x_tip, mm(Y_MID), mm(iz + STEAM_BOSS_D / 2)]],
          distance=0.8, name="Exposed edge breaks")
    # Print flange back face (X = x0) DOWN, boss & M8x1.25 socket UP -> zero overhangs!
    p.write((mm(x0), mm(Y_MID), mm(iz - 0.35)),
            "brass (0.12 mm, solid), flange back face down (threaded socket up); no supports")


def barb():
    """Repo-standard screw-in hose barb (identical thread & 5-6 mm hose ridges to opposed-piston,
    reversing-horizontal, and air-compressor) screwing into Steam connection along +X."""
    p = Part("barb", "Hose barb", "brass")
    x0 = mm(BRACKET_X0 + STEAM_FLANGE_T + STEAM_BOSS_L)    # mating face where hex meets boss
    by, bz = mm(Y_MID), mm(VALVE_PORT_IN)
    xh = x0 + 4.0                                          # outer end of 10 mm hexagon
    r_t = THREAD_OUT[0] / 2.0
    bore = BARB_BORE
    prof = [
        (x0 - THREAD_LEN, bore / 2.0),
        (x0 - THREAD_LEN, r_t - 0.5),
        (x0 - THREAD_LEN + 0.5, r_t),
        (x0, r_t),
        (x0, 4.5),
        (xh, 4.5),
    ]
    prof += [(xh + d, max(r, bore / 2.0 + BARB_WALL) if r > bore / 2.0 else r) for d, r in BARB_RIDGES]
    # Revolve in XY plane at Z = bz about the +X axis through (0, by, bz)
    p.revolve("XY", bz, geo.rounded([(x, by + r) for x, r in prof], 0.0),
              {"origin": [0.0, by, bz], "dir": [1.0, 0.0, 0.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("YZ", x0, geo.rounded([geo.polar((by, bz), corner, 60.0 * k) for k in range(6)], 0.0),
            xh - x0, "Hexagon", holes=[((by, bz), bore)])
    p.thread((x0 - THREAD_LEN / 2.0, by + r_t, bz), THREAD_OUT[1], "Thread")
    if BARB_TURN:
        p.raw("solid.move", bodies=["Hose barb"], angle=BARB_TURN, axis=[1.0, 0.0, 0.0],
              origin=[x0, by, bz], name="Screwed home")
    # Print upright on the outer face of the hex or flat on a hex side (just like opposed-piston:
    # on a flat of the hexagon so layers run lengthwise for shear strength -> needs light support under ridges,
    # listed in overhangs_ok.txt like the other engines, OR stand upright with zero supports — let's match
    # opposed-piston's exact side orientation on a flat of the hexagon!).
    flat = geo.polar((by, bz), BARB_HEX / 2.0 - 0.002, -90.0 + BARB_TURN)
    p.write((x0 + 2.0, flat[0], flat[1]),
            "brass (0.12 mm, solid), on a hex flat (PETG support under ridges, as on the other engines). "
            "Wrap PTFE tape on thread and screw into Steam connection")


def build():
    valve_block()
    spool()
    bracket()
    link()
    levers()
    strap()
    eccentric()
    pivot_pins()
    steam_connection()
    barb()
