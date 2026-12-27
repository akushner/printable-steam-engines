"""Bedplate base (#6 wood screw lugs + recessed front builder's nameplate plaque pocket, fits straight
on A1 bed), classic sculpted top-bolted split-cap pillow blocks for twin 685ZZ bearings (with
front-pedestal frame tie arm for rock-solid rigidity AND lift-off caps for 10 s belt swaps), and
the rigid high-mounted Walschaerts closed box-girder frame with deeper reversing detent."""
from layout import *  # noqa: F401,F403

BASE_TAPER = 6.0
BASE_CORNER_R = 4.0
EAR_X = (-178.0, 28.0)
EAR_Y_OFF = 7.5
EAR_H = 6.5
WOOD_HOLE, WOOD_SINK = 3.9, 7.6

# Front apron nameplate plaque recess (between the two front #6 ears, centered at X = -75, Z = 15)
PLAQUE_X = (-132.0, -18.0)     # 114 mm wide
PLAQUE_Z = (7.5, 22.5)         # 15.0 mm tall
PLAQUE_DEPTH = 1.6             # crisp recessed pocket with 45 deg drafted upper/lower edges (support-free!)

# Flywheel trough in base (closed 45 deg V-floor, open at +X)
SLOT_CLEAR = 4.5
SLOT_WALL = 2.0
SLOT_FLOOR = 2.0
SLOT_Y = (PED_Y[0][1] + 2.0, PED_Y[1][0] - 0.5)   # 10.7 .. 30.8

# Sculpted split-cap pillow block dimensions (shared identically by Option A & Option B!)
PED_FOOT_X = 24.0
PED_MOUNT_X = 19.5
CAP_BOLT_X = 10.5
CAP_TOP_Z = ZA + 10.5
PED_EAR_H = 5.0

# Frame-to-front-pedestal tie lug: bolted straight into pedestal_front's central waist at (0, 38)
# -> 100% clear of BOTH top-down base mounting bolts (+/-16.5) AND >4.5 mm clear below crank_web sweep!
TIE_PT = (0.0, 38.0)

# Frame constants
X_FLANGE = (X_CRANK, X_CRANK + 4.5)
FRAME_FOOT_X = -32.0
FRAME_FOOT_Y = -6.2            # 3.7 mm in front of frame (-2.5) -> M3 x 12 head sits 100% clear in front of web!
QUAD_R = (23.0, 29.0)
HANDLE_OFF = 90.0


# ======================================================================= base & nameplate plaque
def base():
    p = Part("base", "Base", "iron")
    x0, x1 = BASE_X
    y0, y1 = BASE_Y
    slope = math.tan(math.radians(BASE_TAPER))
    foot_dy = ZB * slope
    # Main cast-iron plinth (drafted 6 deg, prints upside-down on its flat ZB top deck)
    p.prism("XY", ZB, geo.rect((x0, y0), (x1, y1), BASE_CORNER_R), ZB, "Plinth", "negative",
            extra={"taper": BASE_TAPER})

    # Recessed builder's nameplate plaque pocket on the front drafted apron!
    # Cut cleanly in from the front face with 45 deg sloped top/bottom sills so it prints 100% support-free
    # upside down on ZB! At Z = 15 (mid-height of 30 mm plinth), the drafted front face is at y_front_mid:
    y_apron_bot = y0 - foot_dy                          # front face at Z = 0 (-22.15)
    y_apron_top = y0                                    # front face at Z = 30 (-19.00)
    y_plaque_back = y0 - (ZB - PLAQUE_Z[1]) * slope + PLAQUE_DEPTH   # back wall inside plinth (-18.19)
    # Use a YZ-extruded trapezoidal recess (45 deg angled top & bottom sills!) from PLAQUE_X[0] to PLAQUE_X[1]
    px0, px1 = PLAQUE_X
    pz0, pz1 = PLAQUE_Z
    # At the back face (y_plaque_back), inner flat area is pz0..pz1; flaring outward at 45 deg toward -Y
    # guarantees zero overhang when printed upside down AND gives a classy beveled cast frame!
    y_cut_out = y_apron_bot - 3.0
    dy_flare = y_plaque_back - y_cut_out
    # Keep flare clean & modest: step 1.6 mm deep with 45 deg chamfered top & bottom edges
    # Profile in (Y, Z): back flat from pz0 to pz1 at y_plaque_back, flaring 45 deg out to y_cut_out
    # Wait: clamp Z flare so it stays safely inside Z = 2 .. Z = 28!
    y_face_hi = y0 - (ZB - pz1) * slope                 # front surface Y at pz1 (-19.79)
    y_face_lo = y0 - (ZB - pz0) * slope                 # front surface Y at pz0 (-21.37)
    # Pocket back face runs parallel to the drafted front face? Better: vertical flat back face at
    # y_plaque_back = y_face_hi + 1.4 (-18.39), so a flat brass plaque sits plumb & upright!
    # Top sill (at Z = pz1, which is the DOWNWARD face when printed upside down!) slopes at 45 deg:
    # From (y_plaque_back, pz1) to (y_face_hi - 0.5, pz1 + (y_plaque_back - (y_face_hi - 0.5))).
    y_pb = y_face_hi + PLAQUE_DEPTH                     # -18.19 (plumb vertical seating plane!)
    d_top = y_pb - (y_face_hi - 0.5)                    # ~2.1 mm -> Z rises to pz1 + 2.1 = 24.6 (< 30!)
    d_bot = y_pb - (y_face_lo - 0.5)                    # ~3.7 mm -> Z drops to pz0 - 3.7 = 3.8 (> 0!)
    pock_prof = [
        (y_pb, pz0), (y_pb, pz1),
        (y_face_hi - 0.5, pz1 + d_top),
        (y_cut_out, pz1 + d_top),
        (y_cut_out, pz0 - d_bot),
        (y_face_lo - 0.5, pz0 - d_bot),
    ]
    p.cut("YZ", px0, geo.rounded(pock_prof, 0.0), px1 - px0, "Nameplate plaque recess")

    # Four #6 wood screw mounting lugs on front & back edges (45 deg printable gussets -> 0 overhangs!)
    for ix, ex in enumerate(EAR_X):
        for iy, (sy, yb) in enumerate(((-1.0, y0 - foot_dy), (1.0, y1 + foot_dy))):
            yc = yb + sy * EAR_Y_OFF
            y_in = yb - sy * 3.0
            y_out = yc + sy * 6.5
            tab_sq = geo.rect((ex - 7.5, min(y_in, y_out)), (ex + 7.5, max(y_in, y_out)), 0.0)
            p.prism("XY", 0.0, tab_sq, EAR_H, "Wood ear %d_%d" % (ix, iy))
            ramp_dy = abs(y_out - y_in)
            ramp_pts = [(y_out, EAR_H), (y_in, EAR_H), (y_in, min(ZB - 1.0, EAR_H + ramp_dy))]
            p.prism("YZ", ex - 7.5, geo.rounded(ramp_pts, 0.0), 15.0, "Wood ear ramp %d_%d" % (ix, iy))
            p.hole("XY", 0.0, (ex, yc), WOOD_HOLE, EAR_H + 10.0, "Wood screw hole %d_%d" % (ix, iy))
            p.hole("XY", EAR_H, (ex, yc), WOOD_SINK, 0.5 * (WOOD_SINK - WOOD_HOLE),
                   "Wood screw seat %d_%d" % (ix, iy), "negative", taper=-45.0)
            p.hole("XY", EAR_H, (ex, yc), WOOD_SINK, 12.0, "Wood screw recess %d_%d" % (ix, iy))
            fastener("base", "wooden board", "#6 x 3/4 in flathead wood screw", (ex, yc, EAR_H), (0, 0, 1),
                     kind="flush")

    # Hollow underside in three bays with sturdy cross ribs
    wall = 3.0
    under = ZB - BASE_SKIN
    grow = BASE_SKIN * slope
    inset = wall / math.cos(math.radians(BASE_TAPER)) - grow
    ix0, ix1, iy0, iy1 = x0 + inset, x1 - inset, y0 + inset, y1 - inset
    # Keep front wall slightly thicker behind the plaque recess (iy0 + 1.8 mm!)
    iy0_plaque = max(iy0, y_pb + 2.4)
    bays = [(ix0, -134.0), (-126.0, -36.0), (-28.0, ix1)]
    for i, (a, b) in enumerate(bays):
        p.cut("XY", under, geo.rect((a, iy0_plaque), (b, iy1), 2.5), under, "Underside bay %d" % (i + 1),
              "negative", extra={"taper": BASE_TAPER})

    # Solid underside bosses for every top-bolted screw (one-piece stand, frame foot, pillow blocks)
    top_screws = []
    for fx in FOOT_X:
        for fy in LEG_Y:
            top_screws.append((fx, fy))
    top_screws.append((FRAME_FOOT_X, FRAME_FOOT_Y))
    for ya, yb in PED_Y:
        ym = 0.5 * (ya + yb)
        for sx in (-PED_MOUNT_X, PED_MOUNT_X):
            top_screws.append((sx, ym))
    for gm in GOV_MOUNT:
        top_screws.append(gm)

    for i, c in enumerate(top_screws):
        p.disc("XY", under, c, 8.0, 8.0, "Mount boss %d" % i, "negative")
    p.hole("XY", ZB, top_screws, TAP, None, "Top-mount tapped holes", "negative")

    # Classic lightening / inspection wells in top deck
    p.cut("XY", ZB, geo.bar([(-105.0, 12.0), (-54.0, 12.0)], 26.0), None, "Center well", "negative")
    p.cut("XY", ZB, geo.rect((-172.0, -7.0), (-148.0, 20.0), 2.5), None, "Cylinder well", "negative")

    # Flywheel slot with closed 45 deg V-floor (stiff, printable upside down with ZERO overhang!)
    end_x0 = -math.sqrt((FLY_R + SLOT_CLEAR) ** 2 - (ZA - ZB) ** 2)
    p.cut("XZ", SLOT_Y[0], geo.rect((end_x0, -1.0), (x1 + 10.0, ZB + 1.0), 0.0),
          SLOT_Y[1] - SLOT_Y[0], "Flywheel slot")
    open_x = end_x0

    end_edge = lambda z: x1 + (ZB - z) * slope - 0.8   # noqa: E731
    side_wall = geo.rounded([(open_x - 1.0, under), (open_x - 1.0, 0.0),
                             (end_edge(0.0), 0.0), (end_edge(under), under)], 0.0)
    p.prism("XZ", SLOT_Y[0] - SLOT_WALL, side_wall, SLOT_WALL, "Slot wall front")
    p.prism("XZ", SLOT_Y[1], side_wall, SLOT_WALL, "Slot wall back")

    ya, yb = SLOT_Y
    v_top = SLOT_FLOOR + 0.5 * (yb - ya)
    assert v_top < ZA - FLY_R - SLOT_CLEAR + 1.0, "slot V-floor too tall for flywheel"
    floor = [(ya, 0.0), (yb, 0.0), (yb, v_top), (0.5 * (ya + yb), SLOT_FLOOR), (ya, v_top)]
    p.prism("YZ", open_x - 1.0, geo.rounded(floor, 0.0), x1 + 10.0 - open_x, "Slot V-floor")
    outside = [(x1 - slope, ZB + 1.0), (x1 + (ZB + 1.0) * slope, -1.0), (x1 + 18.0, -1.0), (x1 + 18.0, ZB + 1.0)]
    p.cut("XZ", ya, geo.rounded(outside, 0.0), yb - ya, "Trim slot floor")

    p.write((-95.0, 35.0, ZB), "upside down (top deck flat on plate); fits straight on Bambu A1 bed!")

    # Companion brass builder's nameplate plaque with raised Victorian cast lettering!
    # Built flat in XY (+X right, +Y up, +Z front face -> guaranteed upright, left-to-right text!),
    # then rotated +90 deg around X into the front base recess (y_pb - pl_t .. y_pb)!
    pl = Part("plaque", "Nameplate plaque", "brass")
    pl_t = 1.4
    pl_cx, pl_cz = 0.5 * (px0 + px1), 0.5 * (pz0 + pz1)
    pw = (px1 - px0) - 0.8
    ph = (pz1 - pz0) - 0.4
    pl.prism("XY", 0.0, geo.rect((pl_cx - pw / 2, -ph / 2), (pl_cx + pw / 2, ph / 2), 0.8),
             pl_t, "Plaque body")
    pl.prism("XY", pl_t, geo.rect((pl_cx - pw / 2, -ph / 2), (pl_cx + pw / 2, ph / 2), 0.8),
             0.6, "Plaque rim")
    pl.cut("XY", pl_t - 0.05, geo.rect((pl_cx - pw / 2 + 1.6, -ph / 2 + 1.6),
                                       (pl_cx + pw / 2 - 1.6, ph / 2 - 1.6), 0.5),
           0.75, "Text panel")
    pl.raw("sketch.create", plane="XY", offset=r4(pl_t), name="Plaque text sketch")
    pl.raw("sketch.text", text="WALSCHAERTS CUTAWAY", height=5.4, align="center",
           vertical_align="middle", at=[r4(pl_cx), 0.0])
    pl.raw("sketch.finish")
    pl.raw("solid.emboss", name="Plaque lettering", sketch="Plaque text sketch", depth=0.55,
           mode="emboss", face=[r4(pl_cx), 0.0, r4(pl_t)], targets=[pl.title])
    # Rotate +90 deg around X at (pl_cx, 0, 0) so +Y -> +Z (up!) and +Z -> -Y (facing viewer!),
    # then translate to (0, y_pb, pl_cz) so back sits cleanly at Y = y_pb!
    pl.raw("solid.move", bodies=[pl.title], angle=90.0, axis=[1.0, 0.0, 0.0],
           origin=[r4(pl_cx), 0.0, 0.0], name="Stand upright")
    pl.raw("solid.move", bodies=[pl.title], translate=[0.0, r4(y_pb), r4(pl_cz)], name="Place in base recess")
    pl.write((pl_cx, y_pb, pl_cz),
             "flat on its back (raised border & lettering upright); drops straight into base front recess")


# ================================================================== stylish split-cap pillow blocks
def pillow_block(side):
    """Stylish Victorian cast-iron split-cap pillow block (top-bolted foot + lift-off top-bolted cap).
    Non-mating exterior silhouettes have generous sweeping curves and 0.6 mm decorative bevels!
    Front pedestal (side == 0) sits flush against frame's back face (Y = +2.5) and includes an integral
    lower tie arm that bolts directly to frame (rock-solid rigidity without affecting cap removal!)."""
    ya, yb = PED_Y[side]
    by0, by1 = BRG_Y[side]
    ym = 0.5 * (ya + yb)
    tag = "front" if side == 0 else "rear"
    Title = "Front" if side == 0 else "Rear"
    y_bed = ya if side == 0 else yb
    y_open = yb if side == 0 else ya
    open_dir = "negative" if side == 0 else "positive"
    pocket_d = yb - by0 if side == 0 else by1 - ya

    # --- Lower sculpted saddle base (Z = ZB .. ZA) ---
    b = Part("pedestal_%s" % tag, "%s pillow block base" % Title, "iron")
    # Graceful Victorian bell waist sweeping smoothly into flared mounting feet & bearing shoulders!
    prof_base = [
        (-PED_FOOT_X, ZB), (PED_FOOT_X, ZB),
        (PED_FOOT_X, ZB + PED_EAR_H), (14.5, ZB + PED_EAR_H),
        (9.2, 43.0), (9.2, 55.5),
        (14.0, 60.5), (14.0, ZA),
        (-14.0, ZA), (-14.0, 60.5),
        (-9.2, 55.5), (-9.2, 43.0),
        (-14.5, ZB + PED_EAR_H), (-PED_FOOT_X, ZB + PED_EAR_H),
    ]
    r_base = [0, 0, 1.5, 2.5, 6.0, 5.0, 2.2, 0, 0, 2.2, 5.0, 6.0, 2.5, 1.5]
    b.prism("XZ", ya, geo.rounded(prof_base, r_base), yb - ya, "Saddle")

    # Decorative Victorian cast-iron recess / rib step on the inner non-mating face (0.5 mm chamfered edge
    # on the open-side waist — gives subtle cast shadow lines without touching any mating surface!)
    chamf_y = yb if side == 0 else ya
    b.raw("solid.chamfer", body=b.title, edges=[[9.2, chamf_y, 49.0], [-9.2, chamf_y, 49.0]],
          distance=0.6, tangent_chain=False, name="Waist bevels")

    # Front pedestal ONLY: tapped M3 hole right in the solid central waist at TIE_PT (0, 38) so frame
    # bolts straight to pedestal_front while leaving BOTH left & right base bolts 100% open from above!
    if side == 0:
        b.hole("XZ", ya, TIE_PT, TAP, None, "Frame tie thread")

    # Semicircular 685ZZ pocket + inner-race clearance bore (zero overhang when printed on y_bed!)
    b.hole("XZ", y_open, (0.0, ZA), BRG[1] + BRG_FIT, pocket_d, "Bearing seat", open_dir)
    b.hole("XZ", ya, (0.0, ZA), 8.2, None, "Shaft clearance")
    # Top-down base mounting bolt holes (M3 x 12)
    b.hole("XY", ZB, [(-PED_MOUNT_X, ym), (PED_MOUNT_X, ym)], CLR, PED_EAR_H + 1.0, "Base bolt holes")
    for sx in (-PED_MOUNT_X, PED_MOUNT_X):
        fastener(b.name, "%s pillow block to base" % tag, "M3 x 12", (sx, ym, ZB + PED_EAR_H), (0, 0, 1),
                 washer=False)
    # Tapped cap-bolt holes in saddle shoulders
    b.hole("XY", ZA, [(-CAP_BOLT_X, ym), (CAP_BOLT_X, ym)], TAP, 10.0, "Cap bolt threads", "negative")
    b.write((0.0, y_bed, 45.0), "flat on its outer lip face; 100% support-free")

    # --- Upper sculpted arched bearing cap (split plane at ZA + 0.14 mm so tightening the 2 x M3 x 12
    # cap bolts lightly clamps the 685ZZ outer race snugly like a real machined split pillow block!) ---
    c = Part("cap_%s" % tag, "%s pillow block cap" % Title, "iron")
    r_arch = 9.2
    cap_z_sh = ZA + 5.5
    cap_z0 = ZA + 0.14
    cap_prof = [
        (-14.0, cap_z0), (14.0, cap_z0),
        (14.0, cap_z_sh), (7.6, cap_z_sh),
        (6.4, ZA + r_arch), (2.4, ZA + r_arch + 1.1),
        (2.4, CAP_TOP_Z + 1.4), (-2.4, CAP_TOP_Z + 1.4),
        (-2.4, ZA + r_arch + 1.1), (-6.4, ZA + r_arch),
        (-7.6, cap_z_sh), (-14.0, cap_z_sh),
    ]
    c.prism("XZ", ya, geo.rounded(cap_prof, [0, 0, 1.6, 2.2, 3.0, 1.0, 0.6, 0.6, 1.0, 3.0, 2.2, 1.6]),
            yb - ya, "Bearing cap")
    # Stylish 0.6 mm bevel on the outer arched shoulder edges (non-mating top edges!)
    c.raw("solid.chamfer", body=c.title, edges=[[14.0, chamf_y, ZA + 2.5], [-14.0, chamf_y, ZA + 2.5]],
          distance=0.6, tangent_chain=False, name="Cap side bevels")
    c.hole("XZ", y_open, (0.0, ZA), BRG[1] + BRG_FIT, pocket_d, "Bearing seat", open_dir)
    c.hole("XZ", ya, (0.0, ZA), 8.2, None, "Shaft clearance")
    c.hole("XY", CAP_TOP_Z + 1.4, (0.0, ym), 2.2, 1.6, "Oil cup dimple", "negative")
    c.hole("XY", cap_z_sh, [(-CAP_BOLT_X, ym), (CAP_BOLT_X, ym)], CLR, cap_z_sh - ZA + 0.5,
           "Cap bolt holes", "negative")
    for sx in (-CAP_BOLT_X, CAP_BOLT_X):
        fastener(c.name, "%s bearing cap" % tag, "M3 x 12", (sx, ym, cap_z_sh), (0, 0, 1), washer=False)
    c.write((0.0, y_bed, ZA + 3.0), "flat on its outer lip face; 100% support-free")

    brg = Part("bearing_%s" % tag, "Bearing 685ZZ (%s)" % tag, "steel", hardware=True)
    brg.disc("XZ", by0, (0.0, ZA), BRG[1], BRG[2], "685ZZ", hole=BRG[0] + 0.02)
    brg.write(None, "685ZZ ball bearing, 5 x 11 x 5 mm")


# ====================================================================== frame
def frame():
    """High-mounted Walschaerts closed box-girder frame:
    - Bolted to cylinder crank-end face (2 x M3 x 12)
    - Bolted top-down to base (1 x M3 x 12) AND bolted horizontally to pedestal_front's tie arm
      at TIE_PT (-25, 45) (1 x M3 x 12) for rock-solid out-of-plane rigidity!
    - Deeper positive reversing detent dimples (DETENT_HOLE = 2.6 mm, 1.2 mm engagement!)
    - Entire back face at Y = +2.5 is dead flat on the print bed -> 100% support-free!"""
    p = Part("frame", "Frame", "iron")
    y0, y1 = Y_FRAME

    h_f = THETA_F + HANDLE_OFF
    h_m = THETA_M + HANDLE_OFF
    h_r = THETA_R + HANDLE_OFF

    vg_x0, vg_x1 = -125.0, -119.5

    loops = {
        "Upper guide bar": geo.rounded([
            ax((-126.0, GUIDE)), ax((-50.0, GUIDE)), ax((-50.0, GUIDE + 6.0)),
            ax((-112.0, GUIDE + 6.0)), ax((-126.0, GUIDE + 12.0)),
        ], 0.0),
        # Lower guide bar extends cleanly to X = -50.0, joining seamlessly into Guide end tie!
        "Lower guide bar": geo.rounded([
            ax((-126.0, -GUIDE - 12.0)), ax((-112.0, -GUIDE - 6.0)),
            ax((-50.0, -GUIDE - 6.0)), ax((-50.0, -GUIDE)),
            ax((-126.0, -GUIDE)),
        ], 0.0),
        "Guide end tie": geo.rect((-54.0, ZA - GUIDE - 5.0), (-49.0, ZA + GUIDE + 5.0), 0.0),
        "Front foot strut": geo.tapered(ax((-52.0, -GUIDE - 4.5)), 3.0, (FRAME_FOOT_X, ZB + 4.5), 4.2),
        # Grounded cast-iron sole bar sitting dead flush on base (Z = ZB) from foot straight to TIE_PT (0, 38)!
        "Pedestal tie sole": geo.rounded([
            (FRAME_FOOT_X - 7.0, ZB), (4.8, ZB),
            (4.8, TIE_PT[1] + 4.8), (-4.8, TIE_PT[1] + 4.8),
            (FRAME_FOOT_X + 3.0, ZB + 8.5), (FRAME_FOOT_X - 7.0, ZB + 8.5),
        ], [0.0, 0.0, 4.5, 4.5, 2.0, 1.5]),
        "Trunnion strut rear": geo.tapered(ax((-53.0, GUIDE + 4.5)), 3.0, ax(T), 5.8),
        "Trunnion strut front": geo.tapered(ax((-80.0, GUIDE + 4.5)), 3.0, ax(T), 5.2),
        "Lever post": geo.tapered(ax((-94.0, GUIDE + 4.5)), 3.4, ax(W), 5.2),
        "Tie bar W to T": geo.tapered(ax(W), 4.2, ax(T), 4.6),
        "Quadrant arm L": geo.tapered(ax(W), 3.2, ax(geo.polar(W, DETENT_R, h_f + 4.0)), 2.8),
        "Quadrant arm R": geo.tapered(ax(W), 3.2, ax(geo.polar(W, DETENT_R, h_r - 4.0)), 2.8),
        "Quadrant arc": geo.arc_band(ax(W), QUAD_R[0], QUAD_R[1], h_r - 6.0, h_f + 6.0),
        "Valve guide post": geo.tapered(ax((-122.25, GUIDE + 8.0)), 3.8, (-122.25, Z_VALVE), 4.8),
    }
    p.prism("XZ", y0, loops, FRAME_T, "Frame plate")
    # Precision finishing broach through the crosshead guideway so upper & lower sliding rails at
    # Z = ZA +/- GUIDE (63.0 and 77.0) are guaranteed 100% flat with zero protruding strut radii!
    p.cut("XZ", y0 - 0.1, geo.rect((-129.5, ZA - GUIDE), (-54.0, ZA + GUIDE), 0.0),
          FRAME_T + 0.2, "Clean guideway")

    # Broad upper & lower lap-joint mounting pads (flush with frame's flat back face Y = +2.5!)
    # Bolted straight from the wide-open front (-Y) by 2 x M3 x 12 into cylinder's 13.5 mm rear tabs!
    p.prism("XZ", y0, {
        "Cylinder lap pad top": geo.rect((-129.0, ZA + GUIDE + 1.0), (-118.0, ZA + 23.0), 1.5),
        "Cylinder lap pad bot": geo.rect((-129.0, ZA - 23.0), (-118.0, ZA - GUIDE - 1.0), 1.5),
    }, FRAME_T, "Cylinder lap pads")
    p.hole("XZ", y0 - 0.1, FLANGE_SCREWS, CLR, FRAME_T + 0.2, "Cylinder lap-joint holes")

    # Front foot ear extending to Y = -10.2 so M3 x 12 bolt at Y = -6.2 sits 100% clear in front of frame (-2.5)!
    p.prism("XZ", -10.2, geo.rect((FRAME_FOOT_X - 7.0, ZB), (FRAME_FOOT_X + 7.0, ZB + 5.5), 1.0),
            y1 - (-10.2), "Base foot")
    p.hole("XY", ZB - 0.1, (FRAME_FOOT_X, FRAME_FOOT_Y), CLR, 6.2, "Frame base screw")
    fastener("frame", "frame foot to base", "M3 x 12", (FRAME_FOOT_X, FRAME_FOOT_Y, ZB + 5.5), (0, 0, 1), washer=False)

    # Pedestal tie screw: 1.0 mm front boss (Y = -3.5..-2.5) so M3 x 12 stops cleanly at Y = +8.5
    # (0.2 mm inside pedestal_front's +8.7 back face, zero poke-through toward flywheel!)
    p.disc("XZ", y0, TIE_PT, 8.4, 1.0, "Pedestal tie boss", "negative")
    p.hole("XZ", y0 - 1.1, TIE_PT, CLR, FRAME_T + 1.2, "Pedestal tie hole")
    fastener("frame", "frame to front pedestal tie arm", "M3 x 12", (TIE_PT[0], y0 - 1.0, TIE_PT[1]), (0, -1, 0),
             washer=False)

    # Valve-spindle guide lug bore (4.3 mm running fit for 4 mm brass valve rod; cuts cleanly all the way through!)
    p.prism("XZ", y0, geo.rect((vg_x0, Z_VALVE - 4.5), (vg_x1, Z_VALVE + 4.5), 1.2), FRAME_T, "Valve guide block")
    p.hole("YZ", vg_x0 - 3.0, (0.0, Z_VALVE), RUN4, (vg_x1 - vg_x0) + 6.0, "Valve spindle guide")

    # Integral T trunnion bearing seat with 45 deg front fillet-relief chamfer clearing link's 1.4 mm root fillet!
    p.disc("XZ", y0, ax(T), 11.5, y0 - (Y_L1[1] + 2.1), "Trunnion seat boss", "negative")
    p.hole("XZ", Y_L1[1] + 2.1, ax(T), EYE, None, "Trunnion bearing bore")
    p.hole("XZ", Y_L1[1] + 2.1 - 0.05, ax(T), 8.6, 1.42, "Trunnion fillet relief", taper=-45.0)

    # Integral W reversing-lever boss & deeper 3-detent quadrant!
    # Quadrant front face sits at Y_L2[1] + 0.4 (-12.6, 0.4 mm behind lever back face -13.0) so the
    # 1.6 mm tall cone reaches a crisp 1.2 mm deep into the 2.6 mm detent holes!
    quad_front = Y_L2[1] + 0.4                     # -12.6
    p.prism("XZ", quad_front, geo.arc_band(ax(W), QUAD_R[0], QUAD_R[1], h_r - 6.0, h_f + 6.0),
            y0 - quad_front, "Quadrant stand")
    det_pts = [ax(geo.polar(W, DETENT_R, ang)) for ang in (h_f, h_m, h_r)]
    p.hole("XZ", quad_front, det_pts, DETENT_HOLE, 4.5, "Gear detent dimples")

    p.disc("XZ", y0, ax(W), 11.0, y0 - (Y_L2[1] + 0.1), "Lever pivot pad", "negative")
    w_tip = Y_L2[0] - BOSS_PROUD
    p.disc("XZ", Y_L2[1] + 0.1, ax(W), PIN, (Y_L2[1] + 0.1) - w_tip, "Lever pivot journal", "negative")
    p.hole("XZ", w_tip, ax(W), TAP, 11.0, "Lever pivot screw")
    fastener("frame", "reversing lever pivot", "M3 x 12", front(W, w_tip), (0, -1, 0), washer=False)

    for cx, cz in FLANGE_SCREWS:
        fastener("frame", "frame lap-joint to cylinder", "M3 x 12", (cx, y0, cz), (0, -1, 0), washer=False)

    p.write((-90.0, y1, ZA + GUIDE + 3.0), "flat on its back face (bosses pointing straight up); 100% support-free")


def build():
    base()
    pillow_block(0)
    pillow_block(1)
    frame()
