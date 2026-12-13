"""Baseplate (1), Victorian cast-iron stand legs, lower flat PLA sub-base, Frame left & right plates (2),
Part A cylinder caps, Cylinder covers (3), and Crankshaft bearings (11).

All mating and sealing faces stay dead flat; exposed exterior edges are broken with chamfers/fillets
for a refined 1800s machined & sand-cast finish while keeping every part 100% support-free for FDM.
"""
import kin
from layout import *  # noqa: F401,F403

C_XZ = (0.0, float(Z_CRANK))

Z_SCR_TOP = float(FRAME_H) - 0.300          # 8.200 (into Part A top crown)
Z_SCR_UP = Z_SCR_TOP - 0.600                # 7.600 (into side plates)
Z_SCR_DN = Z_SCR_UP - 2.320                 # 5.280 (into side plates)
Z_SCR_BOT = Z_SCR_DN - 0.600                # 4.680 (into Part A bot crown)
X_LEG_C = (float(BORE_D) + float(SIDE_T)) / 2.0   # 1.125 (centre of 0.250 frame side plates)
Y_LEG_SCR = (0.250, 1.250)                  # front & back baseplate screws into frame legs
Y_FLY_BRG_SCR = 0.5 * (Y_FLYWHEEL_BRG[0] + Y_FLYWHEEL_BRG[1])   # 4.930


def baseplate():
    p = Part("baseplate", "Baseplate", "brass")
    # 3.000 wide (X) x 6.000 long (Y = -0.500..5.500) x 0.250 thick (Z = -0.250..0.000), rounded corners
    hw = mm(float(BASE_W) / 2)
    y0, y1 = mm(BASE_Y0), mm(BASE_Y0 + float(BASE_L))
    p.prism("XY", mm(-float(BASE_T)), geo.rect((-hw, y0), (hw, y1), 3.0), BASE_T, "Slab")
    # Four corner M4 clearance holes bolting down into the Victorian cast-iron stand legs
    wx, wy0, wy1 = float(BASE_W) / 2 - 0.375, STAND_Y_FRONT, STAND_Y_REAR
    corner_pts = [(mm(-wx), mm(wy0)), (mm(wx), mm(wy0)), (mm(-wx), mm(wy1)), (mm(wx), mm(wy1))]
    p.hole("XY", mm(-float(BASE_T)), corner_pts, M4_CLR, BASE_T, "Stand mounting holes")
    # Six M3 counterbored holes from underside: 4 for the frame legs, 2 for the flywheel bearing
    m3_pts = [(mm(-X_LEG_C), mm(y)) for y in Y_LEG_SCR] + \
             [(mm(X_LEG_C), mm(y)) for y in Y_LEG_SCR] + \
             [(mm(-0.3125), mm(Y_FLY_BRG_SCR)), (mm(0.3125), mm(Y_FLY_BRG_SCR))]
    p.hole("XY", mm(-float(BASE_T)), m3_pts, M3_CLR, BASE_T, "M3 mounting holes")
    p.hole("XY", mm(-float(BASE_T)), m3_pts, M3_CBORE, M3_CBORE_D, "M3 counterbores")
    # Break the exposed top perimeter edges (45 deg chamfer; prints top-face down so 1.0 mm bed chamfer is clean)
    p.raw("solid.chamfer", edges=[[0.0, y0, 0.0], [0.0, y1, 0.0], [-hw, mm(2.5), 0.0], [hw, mm(2.5), 0.0]],
          distance=1.0, tangent_chain=True, name="Top edge break")
    # Four M4 x 12 cap screws holding the brass baseplate to the Victorian stand legs
    for sx, sy in corner_pts:
        fastener("baseplate", "baseplate to stand screw", "M4 x 12", (sx, sy, 0.0), (0, 0, 1), washer=False)
    p.write((mm(0.0), mm(2.5), mm(0.0)), "brass, top face down (counterbores up); no supports")


def stand_legs():
    """1800s Victorian sand-cast iron curved stand legs (front & rear) supporting the brass baseplate
    1.750 in above the flat PLA sub-base so the 6.000 in flywheel clears with 0.400 in (10.2 mm) to spare.
    Printed flat on one face with zero overhangs."""
    zt = mm(STAND_Z_TOP)       # -6.35 mm (flat mating top against baseplate)
    zb = mm(STAND_Z_BOT)       # -50.80 mm (flat mating bottom against sub-base)
    h = zt - zb                # 44.45 mm
    # Classic 1800s splayed pedestal silhouette: flat 3.00 in top pad (12 mm solid beam), sweeping
    # concave waist flaring out to broad 3.80 in cast feet on the sub-base, with an open Victorian arch.
    outer = geo.rounded([
        (mm(-1.90), zb),
        (mm(-1.90), zb + 8.0),
        (mm(-1.42), zb + 22.0),
        (mm(-1.50), zt),
        (mm(1.50), zt),
        (mm(1.42), zb + 22.0),
        (mm(1.90), zb + 8.0),
        (mm(1.90), zb),
        (mm(1.08), zb),
        (mm(0.86), zb + 16.0),
        (mm(0.62), zt - 12.0),
        (mm(-0.62), zt - 12.0),
        (mm(-0.86), zb + 16.0),
        (mm(-1.08), zb),
    ], 3.5)
    # Decorative cast-iron lightening holes in the upper haunches (left & right, clear of arch & taps)
    haunch_pts = [(mm(-1.06), zt - 17.5), (mm(1.06), zt - 17.5)]
    wx_top = float(BASE_W) / 2 - 0.375    # 1.125 (matches baseplate corner M4 holes)
    wx_bot = 1.500                        # centres of the splayed bottom feet (bolts into sub-base)

    for side, yc in (("front", STAND_Y_FRONT), ("rear", STAND_Y_REAR)):
        name = "stand_front" if side == "front" else "stand_rear"
        title = "Cast-iron stand leg, front" if side == "front" else "Cast-iron stand leg, rear"
        y0 = yc - STAND_T / 2
        y1 = yc + STAND_T / 2
        p = Part(name, title, "iron")
        p.prism("XZ", mm(y0), outer, mm(STAND_T), "Pedestal")
        p.hole("XZ", mm(y0), haunch_pts, 6.5, mm(STAND_T), "Haunch openings")
        p.hole("XY", zt, [(mm(-wx_top), mm(yc)), (mm(wx_top), mm(yc))], M4_TAP, 11.0, "Top M4 taps", "negative")
        p.hole("XY", zb, [(mm(-wx_bot), mm(yc)), (mm(wx_bot), mm(yc))], M4_TAP, 13.0, "Bottom M4 taps", "positive")
        # Soften exposed front outer perimeter (prints back face y1 down -> front face y0 UP, zero overhangs!)
        p.raw("solid.chamfer", edges=[[0.0, mm(y0), zt]], distance=1.2, tangent_chain=True,
              name="Cast edge chamfer")
        if side == "front":
            p.write((mm(0.0), mm(y1), zt - 5.0),
                    "dark-grey PLA/PETG, flat on back face; no supports")
        else:
            p.write(None, copy_of="stand_front")


def sub_base():
    """Lower flat PLA sub-base under the Victorian cast-iron legs (4.25 x 9.375 x 0.375 in).
    Extends beneath the 6.00 in flywheel with 10.2 mm (0.400 in) vertical clearance and carries a
    recessed pocket on the front apron for the engraved brass nameplate plaque."""
    p = Part("sub_base", "Flat PLA sub-base", "wood")
    hw = mm(float(SUBBASE_W) / 2)
    y0, y1 = mm(SUBBASE_Y0), mm(SUBBASE_Y0 + float(SUBBASE_L))
    z_top = mm(STAND_Z_BOT)
    z_bot = mm(STAND_Z_BOT - float(SUBBASE_T))
    p.prism("XY", z_bot, geo.rect((-hw, y0), (hw, y1), 6.0), SUBBASE_T, "Sub-base slab")
    # Recessed pocket on front apron for the informational plaque (3.50 x 1.00 x 0.060 deep)
    pkt = geo.rect((mm(-1.750), mm(-1.925)), (mm(1.750), mm(-0.925)), 3.0)
    p.cut("XY", z_top, [pkt], mm(0.060), "Plaque recess", "negative")
    # Four M4 clearance + 45 deg countersunk holes from underside up into the Victorian legs
    # (45 deg countersinks print bottom-down with zero 90 deg overhangs!)
    wx_bot = 1.500
    pts = [
        (mm(-wx_bot), mm(STAND_Y_FRONT)), (mm(wx_bot), mm(STAND_Y_FRONT)),
        (mm(-wx_bot), mm(STAND_Y_REAR)), (mm(wx_bot), mm(STAND_Y_REAR)),
    ]
    p.hole("XY", z_bot, pts, M4_CLR, SUBBASE_T, "Leg M4 holes")
    p.hole("XY", z_bot, pts, 8.2, 2.2, "Leg M4 countersinks", "positive", taper=-45.0)
    # Classic beveled plinth top edge (2.0 mm 45 deg chamfer around entire top perimeter)
    p.raw("solid.chamfer", edges=[[0.0, y0, z_top], [0.0, y1, z_top], [-hw, mm(3.0), z_top], [hw, mm(3.0), z_top]],
          distance=2.0, tangent_chain=True, name="Plinth bevel")
    for sx, sy in pts:
        fastener("sub_base", "sub-base to stand screw", "M4 x 16",
                 (sx, sy, z_bot), (0, 0, -1), washer=False, kind="flush")
    # Print BOTTOM DOWN, TOP UP -> recessed plaque pocket & plinth bevel print UP with zero overhangs!
    p.write((0.0, mm(3.0), z_bot),
            "walnut/dark PLA, bottom face down (plaque recess up); no supports")


def plaque():
    """Brass-coloured museum nameplate dropping into the front recess of the flat PLA sub-base."""
    p = Part("plaque", "Nameplate plaque", "brass")
    z0 = mm(STAND_Z_BOT - 0.060)          # sits flat on the floor of the 0.060 recess
    t = mm(0.080)                         # 2.03 mm thick (stands 0.5 mm proud of sub-base)
    zt = z0 + t
    p.prism("XY", z0, geo.rect((mm(-1.730), mm(-1.905)), (mm(1.730), mm(-0.945)), 2.5), t, "Plate")
    # Subtle 0.6 mm bevel around the top rim of the brass plaque
    p.raw("solid.chamfer", edges=[[0.0, mm(-1.905), zt]], distance=0.6, tangent_chain=True, name="Rim bevel")
    # Engraved 0.5 mm deep lettering on the top face (readable from the front of the engine)
    for nm, y_in, h_mm, txt in (
        ("Title text", -1.255, 4.6, "UNUSUAL STEAM ENGINE"),
        ("Credit text", -1.615, 3.0, "R. S. BURN 1854  -  R. S. HEDIN 1980"),
    ):
        p._sketch("XY", zt, nm)
        p.cmds.append({"command": "sketch.text", "params": {
            "at": [0.0, r4(mm(y_in))], "height": h_mm, "align": "center", "vertical_align": "middle", "text": txt,
        }})
        p._extrude(0.5, "cut", nm, "negative")
    p.write((0.0, mm(-1.425), z0), "brass PLA (0.12 mm, solid), flat on back (text up); no supports")


def _side_plate_clean(side):
    """Left/right frame side plate with flat inner cylinder wall & mating faces, and broken outer edges."""
    is_right = (side == "right")
    x0 = float(BORE_D) / 2 if is_right else -FRAME_W / 2
    name = "frame_right" if is_right else "frame_left"
    title = "Frame plate, right" if is_right else "Frame plate, left"
    p = Part(name, title, "brass")
    p.prism("YZ", mm(x0),
            geo.rect((mm(0.0), mm(0.0)), (mm(float(FRAME_D)), mm(float(FRAME_H))), 0.0),
            SIDE_T, "Plate")
    parta_pts = [(mm(0.375), mm(Z_SCR_TOP)), (mm(1.125), mm(Z_SCR_TOP)),
                 (mm(0.375), mm(Z_SCR_BOT)), (mm(1.125), mm(Z_SCR_BOT))]
    p.hole("YZ", mm(x0), parta_pts, M3_CLR, SIDE_T, "Part A bolt holes")
    cb_x = x0 + float(SIDE_T) if is_right else x0
    cb_dir = "negative" if is_right else "positive"
    p.hole("YZ", mm(cb_x), parta_pts, M3_CBORE, M3_CBORE_D, "Part A counterbores", cb_dir)
    xc = X_LEG_C if is_right else -X_LEG_C
    edge_pts = [(mm(xc), mm(Z_SCR_UP)), (mm(xc), mm(Z_SCR_DN)), (mm(xc), mm(float(Z_CRANK)))]
    p.hole("XZ", mm(0.0), edge_pts, M3_TAP, 12.0, "Front tap holes", "positive")
    p.hole("XZ", mm(float(FRAME_D)), edge_pts, M3_TAP, 12.0, "Back tap holes", "negative")
    dz = float(Z_CRANK) - 0.280 if is_right else float(Z_CRANK) + 0.280
    p.hole("XZ", mm(0.0), (mm(xc), mm(dz)), DOWEL_D, 8.0, "Front dowel hole", "positive")
    p.hole("XZ", mm(float(FRAME_D)), (mm(xc), mm(dz)), DOWEL_D, 8.0, "Back dowel hole", "negative")
    p.hole("XY", mm(0.0), [(mm(xc), mm(y)) for y in Y_LEG_SCR], M3_TAP, 12.0, "Baseplate tap holes", "positive")
    if is_right:
        slot = geo.rect((mm(Y_MID - STRAP_SLOT_W / 2), mm(STRAP_SLOT_Z0)),
                        (mm(Y_MID + STRAP_SLOT_W / 2), mm(STRAP_SLOT_Z1)),
                        mm(STRAP_SLOT_W / 2))
        p.cut("YZ", mm(x0), [slot], SIDE_T, "Eccentric strap slot")
        p.hole("YZ", mm(x0), [(mm(Y_MID), mm(CYL_PORT_Z_UP)), (mm(Y_MID), mm(CYL_PORT_Z_DN))],
               CYL_PORT_D, SIDE_T, "Steam ports")
        vb_pts = [(mm(0.3125), mm(Z_CHAMBER_MID)), (mm(1.1875), mm(Z_CHAMBER_MID))]
        p.hole("YZ", mm(x0), vb_pts, M3_CLR, SIDE_T, "Valve block bolt holes")
        p.hole("YZ", mm(x0), vb_pts, 6.2, 1.8, "Valve block countersinks", "positive", taper=-45.0)
    # Break the exposed outer vertical & top edges (1.0 mm 45 deg chamfer on outer face -> prints face UP!)
    # On frame_right, keep the middle valve-block mating zone flat by breaking only the top & front/back edges
    ox = mm(cb_x)
    p.raw("solid.chamfer", edges=[[ox, mm(Y_MID), mm(float(FRAME_H))],
                                  [ox, 0.0, mm(2.5)],
                                  [ox, mm(float(FRAME_D)), mm(2.5)]],
          distance=0.9, name="Outer edge break")
    px = x0 if is_right else x0 + float(SIDE_T)
    p.write((mm(px), mm(0.75), mm(0.5)), "brass, inner face down; no supports")


def part_a():
    specs = [
        ("part_a_top", "Part A, top cap", PARTA_Z_TOP_C, float(FRAME_H), PARTA_Z_TOP_C, Z_SCR_TOP, CYL_PORT_Z_UP),
        ("part_a_bot", "Part A, bottom cap", float(FRAME_H) - CYL_SEC_H, PARTA_Z_BOT_C, PARTA_Z_BOT_C, Z_SCR_BOT, CYL_PORT_Z_DN),
    ]
    for name, title, z0, z1, zc, z_scr, z_port in specs:
        p = Part(name, title, "brass")
        p.prism("XZ", mm(0.0),
                geo.rect((mm(-float(BORE_D) / 2), mm(z0)), (mm(float(BORE_D) / 2), mm(z1)), 0.0),
                FRAME_D, "Block")
        p.hole("XZ", mm(0.0), (mm(0.0), mm(zc)), BORE_D, FRAME_D, "Cylinder bore")
        p.hole("YZ", mm(float(BORE_D) / 2), (mm(Y_MID), mm(z_port)), CYL_PORT_D, mm(0.450),
               "Steam port", "negative")
        p.hole("XZ", mm(0.0), (mm(0.0), mm(z_scr)), M3_TAP, FRAME_D, "Cover tap through", "positive")
        side_pts = [(mm(0.375), mm(z_scr)), (mm(1.125), mm(z_scr))]
        p.hole("YZ", mm(-float(BORE_D) / 2), side_pts, M3_TAP, 12.0, "Left plate taps", "positive")
        p.hole("YZ", mm(float(BORE_D) / 2), side_pts, M3_TAP, 12.0, "Right plate taps", "negative")
        # Break the exposed crown edges (top of part_a_top, bottom of part_a_bot) on front & back
        z_ext = mm(z1) if name == "part_a_top" else mm(z0)
        p.raw("solid.chamfer", edges=[[0.0, 0.0, z_ext], [0.0, mm(float(FRAME_D)), z_ext]],
              distance=0.9, name="Exposed crown edge break")
        p.write((mm(0.50), mm(0.0), mm(z_scr)), "brass, front face down; no supports")


def covers():
    z_lo, z_hi = Z_CHAMBER_MID - COVER_H / 2, Z_CHAMBER_MID + COVER_H / 2
    hw = COVER_W / 2
    ch_x, ch_z = 0.280, 0.580
    outline = geo.rounded([
        (mm(-ch_x), mm(z_lo)), (mm(ch_x), mm(z_lo)),
        (mm(hw), mm(z_lo + ch_z)), (mm(hw), mm(z_hi - ch_z)),
        (mm(ch_x), mm(z_hi)), (mm(-ch_x), mm(z_hi)),
        (mm(-hw), mm(z_hi - ch_z)), (mm(-hw), mm(z_lo + ch_z)),
    ], 2.0)
    half = 8.80
    r_in, r_out = float(ROD_L) - float(SLOT_W) / 2, float(ROD_L) + float(SLOT_W) / 2
    slot = geo.arc_band((mm(C_XZ[0]), mm(C_XZ[1])), mm(r_in), mm(r_out), 90.0 - half, 90.0 + half)
    scr_pts = [
        (mm(0.0), mm(Z_SCR_TOP)), (mm(0.0), mm(Z_SCR_BOT)),
        (mm(-X_LEG_C), mm(Z_SCR_UP)), (mm(X_LEG_C), mm(Z_SCR_UP)),
        (mm(-X_LEG_C), mm(Z_SCR_DN)), (mm(X_LEG_C), mm(Z_SCR_DN)),
    ]
    for side, y_pair in (("front", Y_COVER), ("back", mirror_y(Y_COVER))):
        name = "cover_front" if side == "front" else "cover_back"
        title = "Cylinder cover, front" if side == "front" else "Cylinder cover, back"
        colour = "clear" if side == "front" else "brass"
        opacity = 0.45 if side == "front" else None
        p = Part(name, title, colour, opacity=opacity)
        p.prism("XZ", mm(y_pair[0]), outline, PLATE_T, "Cover")
        p.cut("XZ", mm(y_pair[0]), [slot], PLATE_T, "Curved slot")
        p.hole("XZ", mm(y_pair[0]), scr_pts, M3_CLR, PLATE_T, "Mounting holes")
        cb_y = y_pair[0] if side == "front" else y_pair[1]
        cb_dir = "positive" if side == "front" else "negative"
        p.hole("XZ", mm(cb_y), scr_pts, M3_CBORE, M3_CBORE_D, "Counterbores", cb_dir)
        # Break the outer octagonal perimeter edge (prints outer face UP -> zero overhangs; inner mating face dead flat!)
        p.raw("solid.chamfer", edges=[[0.0, mm(cb_y), mm(z_hi)]], distance=1.0, tangent_chain=True,
              name="Outer perimeter chamfer")
        for sx, sz in scr_pts:
            if side == "front":
                fastener(name, "cover screw", "M3 x 12", (sx, mm(y_pair[0]) + float(M3_CBORE_D), sz),
                         (0, -1, 0), washer=False)
            else:
                fastener(name, "cover screw", "M3 x 12", (sx, mm(y_pair[1]) - float(M3_CBORE_D), sz),
                         (0, 1, 0), washer=False)
        if side == "front":
            p.write((mm(0.0), mm(y_pair[1]), mm(Z_SCR_TOP - 0.3)),
                    "clear PETG/PLA (or brass), inner face down (counterbores up); no supports")
        else:
            p.write((mm(0.0), mm(y_pair[0]), mm(Z_SCR_TOP - 0.3)),
                    "brass, inner face down (counterbores up); no supports")


def bearings():
    z0, z1 = float(Z_CRANK) - BRG_H / 2, float(Z_CRANK) + BRG_H / 2
    zc = mm(float(Z_CRANK))
    clr_bore = float(SHAFT_ROD_D) + 1.2              # 6.2 mm clearance around 5 mm brass shaft; supports 7.0 mm spacer
    pocket_d = B685[1] + BRG_FIT                     # 11.1 mm press-fit pocket for 685ZZ
    scr_pts = [(mm(-X_LEG_C), zc), (mm(X_LEG_C), zc)]
    dowel_pts = [(mm(-X_LEG_C), mm(float(Z_CRANK) + 0.280)), (mm(X_LEG_C), mm(float(Z_CRANK) - 0.280))]
    for side, y_out, y_in in (("front", Y_BRG_OUT, Y_BRG_IN),
                              ("back", mirror_y(Y_BRG_OUT), mirror_y(Y_BRG_IN))):
        name = "bearing_front" if side == "front" else "bearing_back"
        title = "Crankshaft bearing, front" if side == "front" else "Crankshaft bearing, back"
        p = Part(name, title, "brass")
        p.prism("XZ", mm(y_out[0]),
                geo.rect((mm(-BRG_W / 2), mm(z0)), (mm(BRG_W / 2), mm(z1)), 2.0),
                PLATE_T, "Outer flange")
        p.prism("XZ", mm(y_in[0]),
                geo.rect((mm(-BRG_INNER_D / 2 + 0.004), mm(z0)),
                         (mm(BRG_INNER_D / 2 - 0.004), mm(z1)), mm(0.125)),
                mm(BRG_INNER_T), "Inner boss")
        y_lo = min(y_out[0], y_in[0])
        p.hole("XZ", mm(y_lo), (0.0, zc), clr_bore, mm(float(PLATE_T) + BRG_INNER_T), "Shaft clearance bore")
        # 685ZZ press-fit pocket opens UP from the inner boss face (prints outer flange down -> zero overhangs!)
        if side == "front":
            p.hole("XZ", mm(y_in[1]), (0.0, zc), pocket_d, B685[2], "685ZZ bearing pocket", "negative")
            brg_y0 = mm(y_in[1]) - B685[2]
        else:
            p.hole("XZ", mm(y_in[0]), (0.0, zc), pocket_d, B685[2], "685ZZ bearing pocket", "positive")
            brg_y0 = mm(y_in[0])
        p.hole("XZ", mm(y_out[0]), scr_pts, M3_CLR, PLATE_T, "Mounting holes")
        p.hole("XZ", mm(y_out[0]), dowel_pts, DOWEL_D, PLATE_T, "Dowel holes")
        # Break the outer flange face perimeter (0.8 mm 45 deg bed chamfer -> prints cleanly!)
        oy = mm(y_out[0] if side == "front" else y_out[1])
        p.raw("solid.chamfer", edges=[[mm(-0.7), oy, mm(z1)]], distance=0.8, tangent_chain=True,
              name="Outer edge break")
        for sx, sz in scr_pts:
            if side == "front":
                fastener(name, "bearing screw", "M3 x 12", (sx, mm(y_out[0]), sz), (0, -1, 0), washer=False)
            else:
                fastener(name, "bearing screw", "M3 x 12", (sx, mm(y_out[1]), sz), (0, 1, 0), washer=False)
        if side == "front":
            p.write((mm(-0.6), mm(y_out[0]), zc),
                    "brass, outer flange down (685ZZ pocket up); no supports")
        else:
            p.write(None, copy_of="bearing_front")
        bearing_part("brg_crank_" + side, "Crankshaft 685ZZ, " + side, brg_y0, (0.0, zc), B685, "685ZZ")


def build():
    baseplate()
    stand_legs()
    sub_base()
    plaque()
    _side_plate_clean("left")
    _side_plate_clean("right")
    part_a()
    covers()
    bearings()
