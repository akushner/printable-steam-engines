"""The reversing link motion: motion bracket, expansion link and die block, eccentric rod, radius rod,
lifting link and arm, weigh shaft, reach rod and the reversing lever."""
from layout import *  # noqa: F401,F403
from solidcraft import WASHER

SLOT_W = 7.2         # wide enough for a die block round a 5 mm pin that takes a screw
DIE_LEN = 7.0
SLOT_HALF = kin.U_MAX + 0.9 + DIE_LEN / 2 + 0.9     # slot centre-line half length
# The trunnion pad is a short bar across the link, this long along the slot. At the end of its slot the
# die block is clear of it, so that it can be dropped in from the front there and its screw put in.
PAD_LEN = 7.5
DIE_PIN = 5.0        # the radius rod's pin in the die block, with the screw's thread in it
LINK_RIM = 2.8
# The die block has a flange on its front that sits in a square step round the front of the slot, so it
# cannot come out through the back of the link, and an M3 screw and washer in the end of the radius rod's
# pin hold it on the pin: the link is caught between the die's flange and the radius rod. The step is
# square, not a dovetail: a sloping face would push the die back against the radius rod whenever the link
# pushed it sideways.
STEP = 1.0           # the step's width either side of the slot
STEP_D = 1.2         # and its depth, from the link's front face
JOURNAL = 5.0        # weigh shaft front journal


def bracket():
    p = Part("bracket", "Motion bracket", "iron")
    y0, y1 = Y_L6
    loops = {"Arm to the trunnion": geo.dogbone(ax(T), 5.0, ax(W), 5.0, 5.5, 5.5, 3.0),
             "Bar over the posts": geo.bar([ax(W), ax(BRIDGE), ax(BRIDGE2)], 5.0),
             "Post pad 1": geo.circle_segs(ax(BRIDGE), 4.0), "Post pad 2": geo.circle_segs(ax(BRIDGE2), 4.0)}
    p.prism("XZ", y0, loops, BRACKET_T, "Plate")
    p.hole("XZ", y0, ax(T), EYE, None, "Trunnion bearing")
    p.hole("XZ", y0, ax(W), JOURNAL + 0.3, None, "Weigh shaft bearing")
    # the trunnion's and the weigh shaft's screws and washers sit down in the plate, on their pins' ends
    p.hole("XZ", y0, [ax(T), ax(W)], WASHER[0] + 0.6, Y_L6_SEAT - y0, "Washer counterbores")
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
    # a square step round the front of the slot for the die block's flange: the die cannot come out
    # through the back. The link prints back down, so the step is open upward and prints clean.
    st = math.degrees(STEP / rho)
    p.cut("XZ", y0, geo.arc_band(ax(cs), rho - SLOT_W / 2 - STEP, rho + SLOT_W / 2 + STEP, amid - half - st,
                                 amid + half + st, round_ends=False), STEP_D, "Die step")
    # The pad: a bar across the link, standing on the rims either side of the step, with a tunnel along the
    # slot for the die block's screw head and washer. Its roof carries the trunnion pin.
    seat = Y_L6[1] + 0.2
    pl = math.degrees(PAD_LEN / 2 / rho)
    p.prism("XZ", y0, geo.arc_band(ax(cs), rho - w, rho + w, amid - pl, amid + pl, round_ends=False), y0 - seat,
            "Trunnion pad", "negative")
    tw = SLOT_W / 2 + STEP + 0.25                # a little wider than the step, so their walls don't coincide
    p.cut("XZ", y0, geo.arc_band(ax(cs), rho - tw, rho + tw, amid - pl - 1.0, amid + pl + 1.0, round_ends=False),
          PAD_TUNNEL, "Pad tunnel", "negative")
    p.disc("XZ", seat, ax(T), PIN, LINK_T + 0.4, "Trunnion", "negative")
    p.disc("XZ", y0, ax(tail), 8.0, y0 - Y_L5[1] - 0.2, "Rod pin collar", "negative")
    p.hole("XZ", Y_L6_SEAT - 0.2, ax(T), TAP, LINK_T + 0.4 + PAD_ROOF - 0.2, "Trunnion screw")   # stops 0.2 short of the tunnel
    p.disc("XZ", y0, ax(tail), PIN, y0 - Y_L5[0] + 0.2, "Eccentric rod pin", "negative")
    p.hole("XZ", Y_L5[0] - 0.2, ax(tail), TAP, 6.0, "Rod pin screw")
    fastener("link", "trunnion", "M3 x 6", front(T, Y_L6_SEAT - 0.2), (0, -1, 0))
    fastener("link", "eccentric rod on link", "M3 x 6", front(tail, Y_L5[0] - 0.2), (0, -1, 0))
    p.write((tail[0], y1, ZA + tail[1]), "back down, pins upright; the pad bridges the slot")


def die_block():
    p = Part("die_block", "Die block", "brass")
    cs, d = POSE["slot_c"], POSE["D"]
    rho = kin.RHO
    amid = math.degrees(math.atan2(d[1] - cs[1], d[0] - cs[0]))
    half = math.degrees(DIE_LEN / 2 / rho)
    w = SLOT_W / 2 - 0.1
    # The die runs from just behind the trunnion pad to just in front of the radius rod, standing out of the
    # back of the link, so that the radius rod's pin is in it as deep as it can be.
    face = Y_L4[0] + 0.1
    p.prism("XZ", face, geo.arc_band(ax(cs), rho - w, rho + w, amid - half, amid + half, round_ends=False),
            Y_L3[0] - 0.15 - face, "Die")
    # the flange runs along the die's sides only, no longer than the die, so that it drops in beside the pad
    fl = STEP - 0.1
    fh = math.degrees((DIE_LEN / 2 - 0.15) / rho)    # 0.15 short of each end: faces that coincide won't join
    p.prism("XZ", face, geo.arc_band(ax(cs), rho - w - fl, rho + w + fl, amid - fh, amid + fh, round_ends=False),
            STEP_D - 0.2, "Flange")
    p.hole("XZ", face, ax(d), DIE_PIN + 0.2, None, "Pin hole")
    p.write((d[0] + 2.6, face, ZA + d[1]), "flange down")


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
    loops = {"Rod": geo.dogbone(ax(k), 4.8, ax(d), 4.2, 5.5, 4.6, 4.0),
             "Lifting pin pad": geo.circle_segs(ax(g), 4.6)}
    p.prism("XZ", y0, loops, LINK_T, "Rod")
    p.hole("XZ", y0, ax(k), EYE, None, "Valve pin eye")
    # Through the die to 0.1 proud of the link's front face. An M3 x 6 and a washer in its end hold the die
    # block on: the washer bears on the pin's end, 0.2 clear of the die. The screw's thread runs on into
    # the rod behind the pin, and its head passes under the trunnion pad in the pad's tunnel.
    tip = Y_L4[0] - 0.1
    p.disc("XZ", y0, ax(d), DIE_PIN, y0 - tip, "Die pin", "negative")
    p.hole("XZ", tip, ax(d), TAP, y1 - tip - 0.5, "Die pin screw")
    fastener("radius_rod", "die block on radius rod", "M3 x 6", front(d, tip), (0, -1, 0))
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
    s.disc("XZ", Y_L3[0], ax(W), JOURNAL, Y_L3[0] - Y_L6_SEAT + 0.2, "Front journal", "negative")
    s.hole("XZ", Y_L6_SEAT - 0.2, ax(W), TAP, 12.5, "End screw")      # the screw is the journal's core
    fastener("weigh_shaft", "weigh shaft end", "M3 x 12", front(W, Y_L6_SEAT - 0.2), (0, -1, 0))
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
    p.disc("XZ", y0, ax(geo.polar(H, DETENT_R, th)), DETENT_PIP[0], DETENT_PIP[1], "Detent pip", "negative",
           taper=-30.0)   # a cone: it cams out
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
