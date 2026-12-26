"""Cranktrain & modular 100 mm weighted flywheel (shared identically by Option A and Option B!):
  - crosshead & connecting rod (L = 85 mm, stepped proud wrist pin -> cannot pinch)
  - crank_web clamped onto continuous 5 mm brass crankshaft (captive M3 nut + M3 x 12 set screw),
    with a D-keyed stepped crank pin reinforced all the way through by M3 x 12!
  - return_crank (Walschaerts 73.53 deg phase-compensated eccentric pin)
  - continuous 5 mm brass crankshaft (50 mm rod)
  - modular 100 mm weighted flywheel (24 x 1/8 oz wheel weights, captive M3 nut hub clamp on 5 mm
    brass rod, inner-race standoff collar, 90 deg V-groove tyre for 2 mm uxcell PU round belt)
"""
from layout import *  # noqa: F401,F403

XHEAD = (11.5, 9.5)         # crosshead slipper length (21 mm total -> 7.5 mm rod socket + 0.83 mm wall to wrist bore!)
SPOKES = param("spokes", 6, "number of flywheel spokes", unit="")
SPOKE_T = param("spoke_t", 4.2, "spoke thickness from the wheel's back face")
HUB_D = param("hub_d", 17.0, "flywheel hub diameter")
GROOVE = (2.2, 0.2)         # 90 deg V-groove for 2 mm uxcell PU round belt
BELT = 2.0
MOTOR_SHAFT = param("motor_shaft_d", 2.0, "driven PTO pulley shaft diameter")
TYRE_GAP = 0.15
LIP = 0.8
MARK_W, MARK_H = 1.6, 0.6
Y_RIM = FLY_Y[0] + LIP      # 13.8: front face of wheel rim behind tyre lip
POCKET = (WEIGHT_W + 0.2, WEIGHT_L + 0.2)
CHANNEL = WEIGHT_L + 0.26   # 13.50 mm (fits both standard 13.24 mm and Motion Pro 13.1 mm strips!)
Y_CHANNEL = (Y_RIM, Y_RIM + CHANNEL)             # 13.80 .. 27.30 (leaves 3.2 mm solid back wall to 30.5!)
POCKET_Y = 0.5 * (Y_CHANNEL[0] + Y_CHANNEL[1])
if WEIGHT_KIND == "strip":
    FACET = STRIP_PITCH + 0.05
    assert FLY_Y[1] - Y_CHANNEL[1] >= 1.5, "wall behind weight strip too thin"
WEIGHT_CLEAR = 0.3
TYRE_T = 4.1
LIP_R = 39.9
WHEEL_AXIS = {"origin": [0.0, 0.0, ZA], "dir": [0.0, 1.0, 0.0]}
PULLEY_R = 5.5


WRIST_PIN = 6.0             # beefy 6 mm wrist pin reinforced full-length by M3 x 16 steel core!
WRIST_EYE = 6.35            # smooth running bore in crosshead for 6 mm wrist pin
XHEAD_HALF_Y = 4.4          # crosshead slipper half-width (8.8 mm total -> lets M3 x 16 thread deep into eye!)


def crosshead():
    w = wrist()
    p = Part("crosshead", "Crosshead", "black")
    a, b, g, f = XHEAD_HALF_Y, 2.7, GUIDE - 0.15, 9.2
    prof = [(-a, -f), (-b, -f), (-b, -g), (b, -g), (b, -f), (a, -f),
            (a, f), (b, f), (b, g), (-b, g), (-b, f), (-a, f)]
    p.prism("YZ", w - XHEAD[0], geo.rounded([(y, ZA + z) for y, z in prof], 0.0),
            XHEAD[0] + XHEAD[1], "Slipper")
    p.hole("XZ", -a, (w, ZA), WRIST_EYE, None, "Wrist pin bore")
    # 4 mm brass piston rod blind press-fit socket (depth = 7.5 mm, stops at wrist - 4.0 -> 0.83 mm wall to wrist bore!)
    p.hole("YZ", w - XHEAD[0], (0.0, ZA), PRESS4, XHEAD[0] - 4.0, "Piston rod socket")
    p.write((w + XHEAD[1], 3.8, ZA), "on its crank-end face (rod socket upright); 100% support-free")


def conrod():
    """Connecting rod (L = 85 mm) with reinforced 6 mm wrist pin: M3 x 16 glides freely through the
    entire printed wrist pin (CLR = 3.4 mm -> ZERO twist on horizontal layers!) and self-taps 6.7 mm
    deep into the thick Ø 8.6 mm shoulder + solid flat rod eye (exact fix for v1's snapped pin!)."""
    w, c = (wrist(), 0.0), POSE["crank"]
    p = Part("conrod", "Connecting rod", "red")
    y0, y1 = Y_L1
    p.prism("XZ", y0, geo.dogbone(ax(w), 5.4, ax(c), 5.8, 5.2, 7.0, 6.0), LINK_T, "Rod")
    p.hole("XZ", y0, ax(c), 6.65, None, "Big end eye")
    sh_end = -XHEAD_HALF_Y - 0.1                       # -4.5 (0.1 mm clear of crosshead front face!)
    pin_tip = XHEAD_HALF_Y + BOSS_PROUD                # +4.8 (0.4 mm proud -> cannot pinch crosshead!)
    p.disc("XZ", y1, ax(w), 8.6, sh_end - y1, "Wrist shoulder")
    p.disc("XZ", sh_end, ax(w), WRIST_PIN, pin_tip - sh_end, "Wrist pin")
    # Through-clearance down the entire slender pin; threads ONLY in thick shoulder + flat eye!
    p.hole("XZ", pin_tip, ax(w), CLR, pin_tip - sh_end, "Wrist pin core", "negative")
    p.hole("XZ", sh_end, ax(w), TAP, sh_end - (y0 + 0.6), "Wrist pin thread", "negative")
    fastener("conrod", "wrist pin", "M3 x 16", front(w, pin_tip), (0, 1, 0), washer=False)
    p.write((0.5 * (w[0] + c[0]), y0, ZA + 0.5 * c[1]), "flat on front face (wrist pin upright); 100% support-free")


def web_clean():
    """Crank web (7.0 mm thick, flat back at Y = -1.5, front at Y = -8.5) with counterweight clamp
    lobe (captive M3 nut + M3 x 12 set screw on 5 mm brass shaft) and stepped D-keyed crank pin."""
    c = POSE["crank"]
    ang = crank_ang()
    opp = geo.polar((0.0, 0.0), 12.0, ang + 180.0)
    p = Part("crank_web", "Crank web", "steel")
    y0, y1 = Y_WEB[0], -1.5                            # -8.5 .. -1.5 (7.0 mm flat uniform web!)
    loops = {
        "Main web": geo.tapered(ax((0.0, 0.0)), 8.8, ax(c), 5.6),
        "Clamp lobe": geo.tapered(ax((0.0, 0.0)), 8.8, ax(opp), 6.4),
    }
    p.prism("XZ", y0, loops, y1 - y0, "Web")
    p.hole("XZ", y0, (0.0, ZA), CLAMP5, None, "5 mm shaft bore")

    # Captive M3 nut pocket open on the flat back face (y1 = -1.5), 6.2 mm deep (leaves 0.8 mm front skin!)
    u = geo.polar((0.0, 0.0), 1.0, ang + 180.0)
    t = geo.polar((0.0, 0.0), 1.0, ang + 270.0)
    r_n0, r_n1 = 5.2, 5.2 + NUT_T
    w_n = NUT_AF / 2
    nut_pts = [
        (u[0] * r_n0 - t[0] * w_n, ZA + u[1] * r_n0 - t[1] * w_n),
        (u[0] * r_n1 - t[0] * w_n, ZA + u[1] * r_n1 - t[1] * w_n),
        (u[0] * r_n1 + t[0] * w_n, ZA + u[1] * r_n1 + t[1] * w_n),
        (u[0] * r_n0 + t[0] * w_n, ZA + u[1] * r_n0 + t[1] * w_n),
    ]
    p.cut("XZ", y1, geo.rounded(nut_pts, 0.0), 6.2, "Captive M3 nut pocket", "negative")
    # Flatten outer tip of clamp lobe at r = 12.6 so M3 x 12 reaches r = 0.60 (1.9 mm bite past 5 mm shaft!)
    ym = 0.5 * (y0 + y1)                               # -5.0
    p._sketch("YZ", 2.0, "Set screw tool")
    p._circle((ym, ZA), CLR)
    p._extrude(18.0, "new", "Set screw tool", "positive", {"body_name": "WebSetScrew"})
    p.raw("solid.move", bodies=["WebSetScrew"], angle=-(ang + 180.0), axis=[0.0, 1.0, 0.0],
          origin=[0.0, ym, ZA], name="Align set screw")
    p.raw("solid.combine", target=p.title, tools=["WebSetScrew"], operation="cut", name="Set screw bore")
    # Flat seat at r = 12.6
    flat_pts = [
        (u[0] * 12.6 - t[0] * 8.0, ZA + u[1] * 12.6 - t[1] * 8.0),
        (u[0] * 22.0 - t[0] * 8.0, ZA + u[1] * 22.0 - t[1] * 8.0),
        (u[0] * 22.0 + t[0] * 8.0, ZA + u[1] * 22.0 + t[1] * 8.0),
        (u[0] * 12.6 + t[0] * 8.0, ZA + u[1] * 12.6 + t[1] * 8.0),
    ]
    p.cut("XZ", y0 - 0.5, geo.rounded(flat_pts, 0.0), (y1 - y0) + 1.0, "Set screw flat")
    fastener("crank_web", "crank web clamp on 5 mm shaft", "M3 x 12",
             (u[0] * 12.6, ym, ZA + u[1] * 12.6), (u[0], 0.0, u[1]), washer=False)

    # Stepped D-keyed crank pin (conrod rides on Ø 6.3 mm journal -12.9..-8.5; return_crank keys onto
    # -16.2..-12.9 and bottoms cleanly on the -12.9 shoulder -> CANNOT pinch conrod!)
    sh_y = Y_L1[0] - BOSS_PROUD                        # -12.9
    key_y = Y_L2[0] + 0.3                              # -16.2
    p.disc("XZ", y0, ax(c), 6.3, y0 - sh_y, "Crank pin journal", "negative")
    p.disc("XZ", sh_y, ax(c), 5.0, sh_y - key_y, "Return crank key", "negative")
    p.flats(sh_y, ax(c), 2.5, 3.8, ang, sh_y - key_y, "Key flats")
    p.hole("XZ", key_y, ax(c), TAP, 11.0, "Crank pin screw")
    fastener("crank_web", "return crank on crank pin", "M3 x 12", front(c, Y_L2[0]), (0, -1, 0), washer=False)
    p.write((0.5 * c[0], y1, ZA + 0.5 * c[1]), "flat on back face (crank pin upright); 100% support-free")

    # Simple printed spacer sleeve between crank_web (-1.5) and front 685ZZ inner race (+5.5)
    sp = Part("front_spacer", "Front bearing spacer", "steel")
    sp.disc("XZ", y1, (0.0, ZA), 7.8, BRG_Y[0][0] - y1, "Spacer sleeve", hole=CLAMP5)
    sp.write((3.2, y1, ZA), "standing on end; 100% support-free")


def return_crank():
    c, e = POSE["crank"], POSE["ecc"]
    p = Part("return_crank", "Return crank", "steel")
    y0, y1 = Y_L2                                      # -16.5 .. -13.0
    p.prism("XZ", y0, geo.dogbone(ax(c), 5.2, ax(e), 4.8, 6.0, 5.0, 3.0), LINK_T, "Arm")
    # Keyed hole matching crank_web's D-key (clears crank_web's -12.9 shoulder!)
    p.cut("XZ", y0, geo.double_d(ax(c), 2.6, 3.95, crank_ang()), None, "Crank pin key")
    # Stepped eccentric pin reaching into ecc_rod (Y_L3 = -20.5..-17.0), tip at -21.2 so M3 x 8 stops at -13.2
    # (0.2 mm inside return_crank's -13.0 back face -> zero poke-through & cannot pinch ecc_rod!)
    e_pad = Y_L3[1] + 0.1                              # -16.9
    e_tip = Y_L3[0] - 0.7                              # -21.2
    p.disc("XZ", y0, ax(e), 8.2, y0 - e_pad, "Eccentric pad", "negative")
    p.disc("XZ", e_pad, ax(e), PIN, e_pad - e_tip, "Eccentric pin", "negative")
    p.hole("XZ", e_tip, ax(e), TAP, 8.0, "Eccentric pin screw")
    fastener("return_crank", "eccentric rod on return crank", "M3 x 8", front(e, e_tip), (0, -1, 0), washer=False)
    p.write((0.5 * (c[0] + e[0]), y1, ZA + 0.5 * (c[1] + e[1])), "flat on back face (pin upright); 100% support-free")


def fly_radii():
    r_s = FLY_R - TYRE_T
    if WEIGHT_KIND == "strip":
        floor = FACET / 2.0 / math.tan(math.pi / float(WEIGHTS))
        corner = math.hypot(floor + WEIGHT_T, WEIGHT_W / 2.0)
        assert corner + WEIGHT_CLEAR <= r_s + 0.05, "wheel weight strip stands too tall for sleeve"
    else:
        half = POCKET[0] / math.sqrt(3.0)
        floor = math.floor((math.sqrt(r_s * r_s - half * half) - 0.15 - WEIGHT_T) * 10.0) / 10.0
    top = floor - 0.5 if WEIGHT_KIND == "strip" else r_s - 1.0
    assert floor - 1.6 + 0.5 <= LIP_R <= top, "sleeve lip does not meet rim front"
    return r_s, r_s - TYRE_GAP, floor, floor - 1.6


def groove(r, y):
    d, f = GROOVE
    return [(r, y - d - f), (r - d, y - f), (r - d, y + f), (r, y + d + f)]


def pocket(cy, cz, size=POCKET):
    if WEIGHT_KIND == "nuts":
        a, s = size[1] / 2.0, size[1] / math.sqrt(3.0)
        return geo.rounded([(cy - a, cz - s / 2), (cy - a, cz + s / 2), (cy, cz + s), (cy + a, cz + s / 2),
                            (cy + a, cz - s / 2), (cy, cz - s)], 0.0)
    return geo.rect((cy - size[1] / 2, cz - size[0] / 2), (cy + size[1] / 2, cz + size[0] / 2), 0.0)


def radial_bar(c, ang, r0, r1, half):
    u, t = geo.polar((0.0, 0.0), 1.0, ang), geo.polar((0.0, 0.0), 1.0, ang + 90.0)
    return geo.rounded([(c[0] + u[0] * r + t[0] * w, c[1] + u[1] * r + t[1] * w)
                        for r, w in ((r0, -half), (r1, -half), (r1, half), (r0, half))], 0.0)


def flywheel():
    """Modular 100 mm weighted flywheel (shared identically by Option A & Option B!):
    - Continuous 5 mm brass crankshaft bore (5.15 mm) with captive M3 hex nut + M3 x 12 set screw.
    - Flat back face (Y = 30.5) meets rear 685ZZ inner race directly (zero outer-race rub!).
    - Front inner-race standoff collar (Y = 10.5..13.5, Ø 7.8 mm) meets front 685ZZ inner race directly!
    - 100% support-free flat-on-back print."""
    strip = WEIGHT_KIND == "strip"
    p = Part("flywheel", "Flywheel", "red")
    y0, y1 = FLY_Y                                     # 13.0 .. 30.5
    c = (0.0, ZA)
    r_s, r_c, floor, ri = fly_radii()
    rim = [(ri, Y_RIM + 0.8), (ri + 0.8, Y_RIM), (r_c - 0.6, Y_RIM), (r_c, Y_RIM + 0.6), (r_c, y1),
           (ri + 0.8, y1), (ri, y1 - 0.8)]
    p.revolve("XY", ZA, geo.rounded(rim, 0.0), WHEEL_AXIS, "Rim")
    # Hub flush at y1 (30.5) extending forward to 13.5, plus Ø 7.8 mm inner-race collar to front 685ZZ (10.5)!
    p.disc("XZ", y1, c, HUB_D, y1 - 13.5, "Hub", "negative")
    p.disc("XZ", 13.5, c, 7.8, 13.5 - BRG_Y[0][1], "Front inner-race collar", "negative")
    # 6 tapered spokes centered symmetrically around +Z (0, 60, 120, 180, 240, 300 deg) so the
    # angled hub clamp boss sits dead-center in a 60 deg open bay, plus strobe mark on spoke 1
    first = 180.0 / float(WEIGHTS)
    spoke0 = 0.0
    p.prism("XZ", y1, geo.tapered(geo.polar(c, 5.5, spoke0), 3.0, geo.polar(c, ri + 1.2, spoke0), 2.1),
            SPOKE_T, "Spoke", "negative")
    p.pattern("Spoke", SPOKES, WHEEL_AXIS, "Spokes")
    p.prism("XZ", y1 - SPOKE_T, radial_bar(c, spoke0, HUB_D / 2 + 0.6, ri, MARK_W / 2),
            MARK_H, "Strobe mark", "negative")
    # Sleeve retention ribs on back wall behind weight channel
    rib_len = y1 - Y_CHANNEL[1] if strip else y1 - Y_RIM - 2.5
    p.prism("XZ", y1, radial_bar(c, first, r_c - 0.5, r_s + 0.1, 0.4), rib_len, "Sleeve rib", "negative")
    p.pattern("Sleeve rib", WEIGHTS, WHEEL_AXIS, "Sleeve ribs")

    # Forward-angled hub clamp boss (32 deg forward from +Z toward -Y) so a straight 2 mm hex driver
    # clears BOTH the flywheel rim (11.0 mm clear) AND cap_front (7.8 mm clear) with zero ball-end needed!
    # All boss & captive-nut faces stay <= 42 deg overhang when printed flat on Y = y1 (100% support-free!).
    th_deg = 32.0
    th = math.radians(th_deg)
    cs, sn = math.cos(th), math.sin(th)
    y_c, L_head = 24.5, 13.4                           # M3 x 12 reaches 1.55 mm past 5 mm brass shaft surface!
    def bpt(sv, uv):
        return (y_c - sv * sn + uv * cs, ZA + sv * cs + uv * sn)
    p_sf, p_sr = bpt(L_head, -3.9), bpt(L_head, +3.9)  # 7.8 mm flat seat perpendicular to angled screw
    boss_yz = [(p_sf[0], ZA), (y1, ZA), (y1, p_sr[1]), p_sr, p_sf]
    p.prism("YZ", -5.5, geo.rounded(boss_yz, 0.0), 11.0, "Clamp boss")
    # Bore for continuous 5 mm brass crankshaft
    p.hole("XZ", y1, c, CLAMP5, None, "5 mm shaft bore", "negative")
    # Captive M3 nut chute entering from the open back-top between spokes (32 deg outer wall, 42 deg front stop!)
    s_in, s_out = 6.5, 6.5 + NUT_T
    p_ni = bpt(s_in, -3.25)
    ang_stop = math.radians(42.0)
    k_stop = (s_out - s_in) / (sn * math.cos(ang_stop) + cs * math.sin(ang_stop))
    p_no = (p_ni[0] - k_stop * math.cos(ang_stop), p_ni[1] + k_stop * math.sin(ang_stop))
    u_top_out = (p_sr[1] - ZA - s_out * cs) / sn
    u_top_in = (p_sr[1] - ZA - s_in * cs) / sn
    slot_yz = [p_ni, bpt(s_in, u_top_in + 2.0), bpt(s_out, u_top_out + 2.0), p_no]
    p.cut("YZ", -NUT_AF / 2, geo.rounded(slot_yz, 0.0), NUT_AF, "Captive M3 nut slot")
    # Angled M3 x 12 clearance bore along (0, -sin 32, +cos 32) straight into 5 mm shaft!
    p._sketch("XY", ZA + 1.0, "Flywheel set screw tool")
    p._circle((0.0, y_c), CLR)
    p._extrude(18.0, "new", "Flywheel set screw tool", "positive", {"body_name": "FlySetScrew"})
    p.raw("solid.move", bodies=["FlySetScrew"], angle=th_deg, axis=[1.0, 0.0, 0.0],
          origin=[0.0, y_c, ZA], name="Align flywheel set screw")
    p.raw("solid.combine", target=p.title, tools=["FlySetScrew"], operation="cut", name="Hub set screw hole")
    head_yz = bpt(L_head, 0.0)
    fastener("flywheel", "flywheel clamp on 5 mm shaft", "M3 x 12",
             (0.0, head_yz[0], head_yz[1]), (0.0, -sn, cs), washer=False)

    if strip:
        out = r_c + 1.0
        p.cut("YZ", out, geo.rect((y0 - 1.0, ZA - 12.0), (Y_CHANNEL[1], ZA + 12.0), 0.0),
              out - floor, "Strip flat", "negative")
        p.pattern("Strip flat", WEIGHTS, WHEEL_AXIS, "Strip channel")
        p.write((ri + 2.0, y1, ZA), "flat on its back (collar upright); 100% support-free")
    else:
        p.cut("YZ", r_c + 1.0, pocket(POCKET_Y, ZA), r_c + 1.0 - floor, "Weight pocket", "negative")
        p.pattern("Weight pocket", WEIGHTS, WHEEL_AXIS, "Weight pockets")
        p.write((ri + 2.0, y1, ZA), "flat on its back")

    # Snap/press-on flywheel tyre with 90 deg V-groove for 2 mm uxcell polyurethane round belt
    t = Part("flywheel_tyre", "Flywheel tyre", "red")
    r_lip = LIP_R
    ring = [(r_lip, y0), (FLY_R - 1.2, y0), (FLY_R, y0 + 1.2)] + groove(FLY_R, BELT_Y) + \
           [(FLY_R, y1 - 0.8), (FLY_R - 0.8, y1), (r_s + 0.5, y1), (r_s, y1 - 0.5), (r_s, Y_RIM),
            (r_lip + 0.4, Y_RIM), (r_lip, Y_RIM - 0.4)]
    t.revolve("XY", ZA, geo.rounded(ring, 0.0), WHEEL_AXIS, "Tyre with 2 mm belt V-groove")
    t.write((0.5 * (r_lip + FLY_R - 1.2), y0, ZA), "lip down on bed; 100% support-free")

    # Continuous 5 mm brass crankshaft hardware
    sh = Part("crankshaft", "Crankshaft", "brass", hardware=True)
    sh.disc("XZ", SHAFT_Y[0], c, ROD5, SHAFT_Y[1] - SHAFT_Y[0], "5 mm brass shaft")
    sh.write(None, "5 mm brass rod, %.0f mm long" % (SHAFT_Y[1] - SHAFT_Y[0]))

    # Companion PTO pulley for 2 mm belt
    m = Part("pto_pulley", "Belt pulley (2 mm PU belt)", "brass")
    r, w = PULLEY_R, GROOVE[0] + GROOVE[1] + 0.8
    prof = [(0.5, 0.0), (r - 0.4, 0.0), (r, 0.4)] + groove(r, w) + [(r, 2 * w - 0.4), (r - 0.4, 2 * w), (0.5, 2 * w)]
    m.revolve("XY", 0.0, geo.rounded(prof, 0.0), {"origin": [0.0, 0.0, 0.0], "dir": [0.0, 1.0, 0.0]}, "Pulley")
    m.hole("XZ", 0.0, (0.0, 0.0), MOTOR_SHAFT - 0.1, None, "Shaft bore")
    m.write((r - 1.5, 0.0, 0.0), "flat; 100% support-free")

    # Wheel weights hardware visualization
    nuts = not strip
    what = "M6 nut" if nuts else "Wheel weight"
    n = Part("flywheel_weights", what, "steel", hardware=True)
    n.prism("YZ", floor, pocket(POCKET_Y, ZA, (WEIGHT_W, WEIGHT_L)), WEIGHT_T, "Weight",
            holes=[((POCKET_Y, ZA), 5.0)] if nuts else ())
    n.raw("solid.pattern.circular", bodies=[what], axis=WHEEL_AXIS, count=WEIGHTS,
          body_name_template=what + " {i}", name="Weights")
    names = [what] + ["%s %d" % (what, i) for i in range(1, int(WEIGHTS))]
    n.raw("appearance.assign", bodies=names, color=COLOURS["steel"], name="steel")
    n.save()
    PARTS.append((n.name, "Flywheel weights",
                  "%d M6 nuts" % int(WEIGHTS) if nuts else
                  "1 strip of %d stick-on 1/8 oz wheel weights (fits Motion Pro 08-0552 & standard 10.55x13.24 mm)"
                  % int(WEIGHTS), True))
    OWNER.update({nm: n.name for nm in names})


def build():
    crosshead()
    conrod()
    web_clean()
    return_crank()
    flywheel()
