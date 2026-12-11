"""The reversing link motion: motion bracket, expansion link and die block, eccentric rod, radius rod,
lifting link and arm, weigh shaft, reach rod and the reversing lever."""
from layout import *  # noqa: F401,F403

SLOT_W = 6.2
DIE_LEN = 7.0
SLOT_HALF = kin.U_MAX + 0.9 + DIE_LEN / 2 + 0.4     # slot centre-line half length
LINK_RIM = 2.8
FLARE = 1.3          # dovetail of the slot at the back of the link
JOURNAL = 5.0        # weigh shaft front journal


def bracket():
    p = Part("bracket", "Motion bracket", "iron")
    y0, y1 = Y_L6
    loops = {"Arm to the trunnion": geo.dogbone(ax(T), 5.0, ax(W), 5.0, 5.5, 5.5, 3.0),
             "Bar over the posts": geo.bar([ax(W), ax(BRIDGE), ax(BRIDGE2)], 5.0),
             "Post pad 1": geo.circle_segs(ax(BRIDGE), 4.0), "Post pad 2": geo.circle_segs(ax(BRIDGE2), 4.0)}
    p.prism("XZ", y0, loops, LINK_T, "Plate")
    p.hole("XZ", y0, ax(T), EYE, None, "Trunnion bearing")
    p.hole("XZ", y0, ax(W), JOURNAL + 0.3, None, "Weigh shaft bearing")
    for i, b in enumerate((BRIDGE, BRIDGE2)):
        p.disc("XZ", y1, ax(b), 6.6, Y_FRAME[0] - y1, "Post %d" % (i + 1))
        fastener("bracket", "bracket to frame", "M3 x 30", front(b, y0), (0, -1, 0), washer=False)
    p.hole("XZ", y0, [ax(BRIDGE), ax(BRIDGE2)], CLR, None, "Fixing screws")
    p.write((0.5 * (T[0] + W[0]), y0, ZA + 0.5 * (T[1] + W[1])), "plate down, post upright")


def link():
    p = Part("link", "Expansion link", "steel")
    y0, y1 = Y_L4
    cs = POSE["slot_c"]
    rho = kin.RHO
    amid = math.degrees(math.atan2(T[1] - cs[1], T[0] - cs[0]))
    half = math.degrees(SLOT_HALF / rho)
    w = SLOT_W / 2 + LINK_RIM
    tail = POSE["tail"]
    ext = math.degrees((SLOT_HALF - 2.0) / rho)          # centres of the round ends
    loops = {"Slotted arc": geo.arc_band(ax(cs), rho - w, rho + w, amid - ext, amid + ext),
             "Tail arm": geo.tapered(ax(T), 5.4, ax(tail), 4.8)}
    p.prism("XZ", y0, loops, LINK_T, "Link")
    p.cut("XZ", y0, geo.arc_band(ax(cs), rho - SLOT_W / 2, rho + SLOT_W / 2, amid - half, amid + half,
                                 round_ends=False), None, "Die slot")
    # the slot flares toward the back: the die block's flange cannot come out through the front
    fl = math.degrees(FLARE / rho)
    p.cut("XZ", y1, geo.arc_band(ax(cs), rho - SLOT_W / 2 - FLARE, rho + SLOT_W / 2 + FLARE, amid - half - fl,
                                 amid + half + fl, round_ends=False), FLARE - 0.1, "Slot flare", "negative",
          extra={"taper": -45.0})
    seat = Y_L6[1] + 0.2                         # the pad fills the eccentric rod's layer, up to the bracket
    p.disc("XZ", y0, ax(T), 11.0, y0 - seat, "Trunnion pad", "negative")
    p.disc("XZ", seat, ax(T), PIN, LINK_T + 0.4, "Trunnion", "negative")
    p.disc("XZ", y0, ax(tail), 8.0, y0 - Y_L5[1] - 0.2, "Rod pin collar", "negative")
    p.hole("XZ", Y_L6[0] - 0.2, ax(T), TAP, 6.5, "Trunnion screw")
    p.disc("XZ", y0, ax(tail), PIN, y0 - Y_L5[0] + 0.2, "Eccentric rod pin", "negative")
    p.hole("XZ", Y_L5[0] - 0.2, ax(tail), TAP, 6.0, "Rod pin screw")
    fastener("link", "trunnion", "M3 x 6", front(T, Y_L6[0] - 0.2), (0, -1, 0))
    fastener("link", "eccentric rod on link", "M3 x 6", front(tail, Y_L5[0] - 0.2), (0, -1, 0))
    p.write((tail[0], y1, ZA + tail[1]), "back down, pins upright; the pad bridges the slot")


def die_block():
    p = Part("die_block", "Die block", "brass")
    cs, d = POSE["slot_c"], POSE["D"]
    rho = kin.RHO
    amid = math.degrees(math.atan2(d[1] - cs[1], d[0] - cs[0]))
    half = math.degrees(DIE_LEN / 2 / rho)
    w = SLOT_W / 2 - 0.1
    p.prism("XZ", Y_L4[0] + 0.1, geo.arc_band(ax(cs), rho - w, rho + w, amid - half, amid + half, round_ends=False),
            2.8, "Die")
    fl = 1.05
    p.prism("XZ", Y_L4[1] - 0.1, geo.arc_band(ax(cs), rho - w - fl, rho + w + fl, amid - half - math.degrees(fl / rho),
                                              amid + half + math.degrees(fl / rho), round_ends=False),
            1.0, "Flange", "negative", extra={"taper": -45.0})
    p.hole("XZ", Y_L4[0] + 0.1, ax(d), 4.2, None, "Pin hole")
    p.write((d[0] + 2.6, Y_L4[1] - 0.1, ZA + d[1]), "flange down")


def ecc_rod():
    p = Part("ecc_rod", "Eccentric rod", "steel")
    y0, y1 = Y_L5
    e, t = POSE["ecc"], POSE["tail"]
    p.prism("XZ", y0, geo.dogbone(ax(e), 4.8, ax(t), 4.8, 5.0, 4.0, 4.0), LINK_T, "Rod")
    p.hole("XZ", y0, [ax(e), ax(t)], EYE, None, "Eyes")
    p.write((0.5 * (e[0] + t[0]), y0, ZA + 0.5 * (e[1] + t[1])), "flat")


def radius_rod():
    p = Part("radius_rod", "Radius rod", "steel")
    y0, y1 = Y_L3
    k, d, g = POSE["K"], POSE["D"], POSE["G"]
    loops = {"Rod": geo.dogbone(ax(k), 4.8, ax(d), 3.6, 5.5, 4.6, 4.0),
             "Lifting pin pad": geo.circle_segs(ax(g), 4.6)}
    p.prism("XZ", y0, loops, LINK_T, "Rod")
    p.hole("XZ", y0, ax(k), EYE, None, "Valve pin eye")
    p.disc("XZ", y0, ax(d), 4.0, y0 - Y_L4[0] - 0.7, "Die pin", "negative")     # stops short of the trunnion pad
    p.disc("XZ", y0, ax(g), PIN, y0 - Y_L4[0] + 0.2, "Lifting pin", "negative")
    p.hole("XZ", Y_L4[0] - 0.2, ax(g), TAP, 6.5, "Lifting pin screw")
    fastener("radius_rod", "lifting link on radius rod", "M3 x 6", front(g, Y_L4[0] - 0.2), (0, -1, 0))
    p.write((0.5 * (k[0] + d[0]), y1, ZA + 0.5 * (k[1] + d[1])), "back down, pins upright")


def hanger():
    p = Part("lifting_link", "Lifting link", "steel")
    y0, y1 = Y_L4
    g, a = POSE["G"], POSE["A"]
    p.prism("XZ", y0, geo.dogbone(ax(g), 4.6, ax(a), 4.6, 4.2, 4.2, 3.0), LINK_T, "Link")
    p.hole("XZ", y0, [ax(g), ax(a)], EYE, None, "Eyes")
    p.write((0.5 * (g[0] + a[0]), y0, ZA + 0.5 * (g[1] + a[1])), "flat")


def bell_crank():
    a, pp = POSE["A"], POSE["P"]
    ang = math.degrees(math.atan2(a[1] - W[1], a[0] - W[0]))
    arm = Part("lifting_arm", "Lifting arm", "steel")
    y0, y1 = Y_L3
    arm.prism("XZ", y0, geo.dogbone(ax(W), 5.2, ax(a), 4.6, 5.5, 4.6, 3.0), LINK_T, "Arm")
    arm.cut("XZ", y0, geo.double_d(ax(W), 3.08, 5.35, ang), None, "Key hole")
    arm.disc("XZ", y0, ax(W), 7.6, y0 - Y_L6[1] - 0.2, "Hub", "negative", hole=JOURNAL + 0.3)
    arm.disc("XZ", y0, ax(a), PIN, y0 - Y_L4[0] + 0.2, "Lifting pin", "negative")
    arm.hole("XZ", Y_L4[0] - 0.2, ax(a), TAP, 6.5, "Lifting pin screw")
    fastener("lifting_arm", "lifting link on lifting arm", "M3 x 6", front(a, Y_L4[0] - 0.2), (0, -1, 0))
    arm.write((0.5 * (W[0] + a[0]), y1, ZA + 0.5 * (W[1] + a[1])), "back down, hub upright")

    s = Part("weigh_shaft", "Weigh shaft", "steel")
    b0, b1 = Y_B1
    s.prism("XZ", b0, geo.dogbone(ax(W), 5.5, ax(pp), 4.4, 5.5, 4.6, 3.0), LINK_T, "Rear arm")
    s.hole("XZ", b0, ax(pp), EYE, None, "Reach rod eye")
    s.disc("XZ", b0, ax(W), 6.0, b0 - Y_L3[0], "Shaft", "negative")
    s.flats(Y_L3[1], ax(W), 3.0, 5.2, ang, Y_L3[1] - Y_L3[0], "Arm key")
    s.disc("XZ", Y_L3[0], ax(W), JOURNAL, Y_L3[0] - Y_L6[0] + 0.2, "Front journal", "negative")
    s.hole("XZ", Y_L6[0] - 0.2, ax(W), TAP, 12.5, "End screw")      # the screw is the journal's core
    fastener("weigh_shaft", "weigh shaft end", "M3 x 12", front(W, Y_L6[0] - 0.2), (0, -1, 0))
    s.write((0.5 * (W[0] + pp[0]), b1, ZA + 0.5 * (W[1] + pp[1])), "arm down, shaft upright")


def reach_rod():
    p = Part("reach_rod", "Reach rod", "steel")
    y0, y1 = Y_B2
    a, b = POSE["P"], POSE["Q"]
    p.prism("XZ", y0, geo.dogbone(ax(a), 4.4, ax(b), 4.4, 4.2, 4.2, 4.0), LINK_T, "Rod")
    # The flywheel's rim covers the back of the lever joint, so both ends are pivots like the rest:
    # a boss through the eye, and a screw and washer from the front.
    tip = Y_B1[0] - 0.2
    for pt, use, nm in ((a, "reach rod on weigh shaft arm", "Weigh shaft boss"), (b, "reach rod on lever", "Lever boss")):
        p.disc("XZ", y0, ax(pt), PIN, y0 - tip, nm, "negative")
        fastener("reach_rod", use, "M3 x 6", front(pt, tip), (0, -1, 0))
    p.hole("XZ", tip, [ax(a), ax(b)], TAP, y1 - tip - 0.5, "Boss screws")
    p.write((0.5 * (a[0] + b[0]), y1, ZA + 0.5 * (a[1] + b[1])), "back down, bosses upright")


def lever():
    p = Part("lever", "Reversing lever", "steel")
    y0, y1 = Y_B1
    th = POSE["theta"]
    q = POSE["Q"]
    grip0, grip1 = geo.polar(H, 41.0, th), geo.polar(H, 55.0, th)
    loops = {"Blade": geo.tapered(ax(H), 5.0, ax(grip0), 2.6), "Reach rod pad": geo.circle_segs(ax(q), 4.4),
             "Grip": geo.tapered(ax(grip0), 3.2, ax(grip1), 4.2)}
    p.prism("XZ", y0, loops, LINK_T, "Lever")
    p.hole("XZ", y0, ax(H), EYE, None, "Pivot eye")
    p.hole("XZ", y0, ax(q), EYE, None, "Reach rod eye")
    p.disc("XZ", y0, ax(geo.polar(H, DETENT_R, th)), 2.4, 0.9, "Detent pip", "negative", taper=-30.0)   # a cone: it cams out
    p.write((grip1[0], y1, ZA + grip1[1]), "flat, pip upward")


def build():
    bracket()
    link()
    die_block()
    ecc_rod()
    radius_rod()
    hanger()
    bell_crank()
    reach_rod()
    lever()
