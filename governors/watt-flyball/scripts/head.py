"""Watt flyball rotating head (100% support-free, ZERO superglue, captive M3 nut on 5 mm brass
spindle, integrated 0.4 mm proud stepped pivot bosses -> zero loose washers!):
  - gov_cap: clamps onto top of 5 mm brass spindle (captive M3 nut + M3 x 8), carries twin arm pivots
    and built-in rest stops.
  - gov_sleeve: ONE-PIECE sliding brass sleeve with integral 45-deg upper-cone fork groove (eliminates
    v2's superglued collar!) and twin stepped link lugs.
  - gov_arm (x2), gov_link (x2), gov_ball / gov_ball_cap (x2) clamping standard 16 mm stainless steel balls.
"""
from layout import *  # noqa: F401,F403

EYE_R = 4.4
ARM_W = 5.0
HOLDER_T = 5.2
TAB_BACK = 13.5
CLAMP_BACK = 11.6
ARM_END = 8.4

TH0 = math.radians(kin.REST)
ZS0 = kin.ZS0
ZS1 = kin.ZS1
SLEEVE_H = 5.0
Z_CAP = (ZS1 + SLEEVE_H + 0.6, ZP + 14.0)              # clamp head sits ABOVE arm pivots -> 1.4+ mm clear!

GROOVE_R_IN = 5.0                                      # 10.0 mm groove root (2.34 mm wall around 5.32 bore!)
GROOVE_R_OUT = 8.0                                     # 16.0 mm outer flange -> Y_max = 67.0 (0.5 mm clear of lever!)
GROOVE_H = 4.6                                         # clean slot for Ø 4.0 mm lever guide pin (0.3 mm top/bot gap!)
Z_GR0 = kin.Z_GROOVE0 - GROOVE_H / 2.0                 # 115.90
Z_GR1 = kin.Z_GROOVE0 + GROOVE_H / 2.0                 # 120.50
Z_SLV_BOT = Z_GR0 - 1.6                                # 114.30 (15.3 mm above Upper 685ZZ!)


def _unit(th):
    return (math.sin(th), -math.cos(th))


def _arm_pts(th=TH0):
    u = _unit(th)
    pv = (XG + kin.PIVOT_R, ZP)
    return pv, (pv[0] + kin.LINK_AT * u[0], pv[1] + kin.LINK_AT * u[1]), (pv[0] + kin.ARM * u[0], pv[1] + kin.ARM * u[1])


def _sleeve_pin():
    return (XG + kin.SLEEVE_R, ZS0)


def _second(p, title):
    p.raw("solid.move", bodies=[title], angle=180.0, axis=[0.0, 0.0, 1.0], origin=[XG, YS, 0.0], name="Turned half round")


def _arm_stop():
    pv, _, _ = _arm_pts()
    u, d, off = _unit(TH0), 9.5, ARM_W / 2 + 0.15 + 1.5
    inward = (-math.cos(TH0), -math.sin(TH0))
    return (pv[0] + d * u[0] + off * inward[0], pv[1] + d * u[1] + off * inward[1])


def cap():
    """Top spindle hub clamped onto 5 mm brass spindle by a captive M3 nut + M3 x 8 set screw.
    Prints upside down on its flat top face (Z_CAP[1] = 167.0) with arm plates & stops standing UP!"""
    p = Part("gov_cap", "Governor cap", "steel")
    z0, z1 = Z_CAP                                     # 141.9 .. 167.0
    # Slim stop-tube (Ø 10.0 mm -> 1.4 mm clear of arm eyes!) + sturdy upper clamp head ABOVE arm pivots (ZP+5..ZP+14)!
    p.disc("XY", z1, (XG, YS), 10.0, z1 - z0, "Stop tube", "negative")
    p.disc("XY", z1, (XG, YS), 16.5, 9.0, "Clamp head", "negative")
    z_set = ZP + 9.5                                   # centered in upper clamp head (above arm eyes!)
    p.cut("XY", z1 + 0.1, geo.rect((XG - NUT_AF / 2, YS + 4.6), (XG + NUT_AF / 2, YS + 4.6 + NUT_T), 0.0),
          7.6, "Captive M3 nut slot", "negative")
    p.cut("XY", z1 - 9.0, geo.rect((XG - 5.5, YS + 8.0), (XG + 5.5, YS + 12.0), 0.0), 9.5, "Set screw flat")
    p.hole("XZ", YS + 8.1, (XG, z_set), CLR, 7.0, "Set screw bore", "negative")
    fastener("gov_cap", "governor cap clamp on 5 mm spindle", "M3 x 8", (XG, YS + 8.0, z_set), (0, 1, 0), washer=False)

    # Twin symmetric arm pivot plates + stepped proud arm pins + rest stops!
    pv = (XG + kin.PIVOT_R, ZP)
    for side, (ya, pin_to) in ((1, (YS + 2.0, YS - 1.9)), (-1, (YS - 5.0, YS + 1.9))):
        c = pv if side > 0 else turn(pv)
        stop = _arm_stop() if side > 0 else turn(_arm_stop())
        # Sloped bottom on arm plate so it prints 100% support-free top-down (Z = 167 on bed)!
        plate = {
            "Arm plate": geo.rect((XG, stop[1] - 2.5), (stop[0] + side * 2.5, z1),
                                  [0.0, 2.0, 0.0, 0.0] if side > 0 else [2.0, 0.0, 0.0, 0.0]),
            "Arm plate end": geo.circle_segs(c, 4.6),
            "Arm plate corner": geo.rect((c[0], ZP), (c[0] + side * 4.6, z1), 0.0),
        }
        p.prism("XZ", ya, plate, 3.0, "Arm plate")
        start = ya if side > 0 else ya + 3.0
        # Stepped Ø 5.5 mm arm pin (3.9 mm long -> 0.4 mm proud of 3.5 mm arm -> CANNOT pinch!)
        p.disc("XZ", start, c, PIN, abs(start - pin_to), "Arm pin", "negative" if side > 0 else "positive")
        p.hole("XZ", pin_to, c, TAP, 7.2, "Arm pin screw", "positive" if side > 0 else "negative")
        p.disc("XZ", start, stop, 3.0, abs(start - pin_to), "Arm stop", "negative" if side > 0 else "positive")
        fastener("gov_cap", "governor arm pivot", "M3 x 8", (c[0], pin_to, c[1]), (0, -side, 0), washer=False)

    p.hole("XY", z1 + 0.1, (XG, YS), CLAMP5, (z1 - z0) + 0.2, "5 mm spindle bore", "negative")
    p.write((XG + 5.0, YS - 5.0, z1), "upside down on top face Z=167; 100% support-free")


def sleeve():
    """ONE-PIECE sliding brass sleeve on 5 mm brass spindle — ZERO superglue!
    Prints upright on its flat bottom flange (Z_SLV_BOT = 114.30):
    - Flat lower groove flange + 45-deg upper groove cone (prints with ZERO support!).
    - Twin link lugs with smooth EYE bores (links carry the stepped proud pins!)."""
    p = Part("gov_sleeve", "Governor sleeve", "brass")
    z_top = ZS0 + SLEEVE_H                             # 131.70
    # 45-deg upper cone from (GROOVE_R_IN, Z_GR1) out to (GROOVE_R_OUT, Z_GR1 + (GROOVE_R_OUT - GROOVE_R_IN))
    z_cone_top = Z_GR1 + (GROOVE_R_OUT - GROOVE_R_IN)  # 120.50 + 3.60 = 124.10 (< ZS0 - 2.6!)
    prof = [
        (2.66, Z_SLV_BOT), (GROOVE_R_OUT, Z_SLV_BOT), (GROOVE_R_OUT, Z_GR0),
        (GROOVE_R_IN, Z_GR0), (GROOVE_R_IN, Z_GR1),
        (GROOVE_R_OUT, z_cone_top), (GROOVE_R_OUT, z_cone_top + 1.2),
        (5.5, z_cone_top + 1.2), (5.5, z_top), (2.66, z_top),
    ]
    p.revolve("XZ", YS, geo.rounded([(XG + r, z) for r, z in prof], 0.0), SPINDLE_AXIS, "One-piece sleeve")

    # Twin link lugs at Z = ZS0 (142.70), 50-deg sloped underside -> 100% support-free upright print!
    s = _sleeve_pin()
    z_lug0, z_lug1 = ZS0 - 4.4, z_top
    for side in (1, -1):
        c = s if side > 0 else turn(s)
        ya = YS - 9.3 if side > 0 else YS + 5.8
        # Steep >48 deg ramp straight out to outer edge of lug (eliminates semicircular bottom overhang!)
        x_out = c[0] + side * 4.4
        lug_pts = [
            (XG, z_lug0 - 16.0), (x_out, ZS0), (x_out, z_lug1), (XG, z_lug1),
        ]
        p.prism("XZ", ya, geo.rounded(lug_pts, [0.0, 2.0, 2.5, 0.0]), LINK_T, "Link lug %d" % side)
        # 45-deg sloped bottom on Lug web (connects back to spindle tube at XG +/- 3.8 -> zero overhang!)
        yb_in = YS - 2.0 if side > 0 else YS + 2.0
        yb_out = YS - 5.8 if side > 0 else YS + 5.8
        web_yz = [
            (yb_in, z_lug0 - 16.0), (yb_out, z_lug0 - 12.0),
            (yb_out, z_lug1), (yb_in, z_lug1),
        ]
        p.prism("YZ", XG - 3.8, geo.rounded(web_yz, 0.0), 7.6, "Lug web %d" % side)
        p.hole("XZ", ya - 0.1, c, EYE, LINK_T + 0.2, "Link eye %d" % side)

    p.hole("XY", Z_SLV_BOT - 0.1, (XG, YS), RUN5, (z_top - Z_SLV_BOT) + 0.2, "5 mm running bore")
    p.write((XG + 6.0, YS, Z_SLV_BOT), "standing upright on bottom flange (zero glue!); 100% support-free")


def arm(two=False):
    name, title = ("gov_arm_2", "Governor arm, back") if two else ("gov_arm", "Governor arm")
    p = Part(name, title, "steel")
    pv, lk, bc = _arm_pts()
    u = _unit(TH0)
    back = lambda d: (bc[0] - d * u[0], bc[1] - d * u[1])   # noqa: E731
    y0 = YS - LINK_T / 2.0                             # 57.25 .. 60.75 (3.5 mm thick!)
    end = back(ARM_END + ARM_W / 2)
    p.prism("XZ", y0, {"Arm": geo.bar([pv, end], ARM_W, 0.0), "Pivot end": geo.circle_segs(pv, 4.6)},
            LINK_T, "Arm")
    p.hole("XZ", y0 - 0.1, pv, EYE, LINK_T + 0.2, "Pivot eye")
    p.hole("XZ", y0 - 0.1, back(CLAMP_BACK), CLR, LINK_T + 0.2, "Clamp screw hole")
    # Stepped proud link pin (3.9 mm long -> 0.4 mm proud of 3.5 mm gov_link -> cannot pinch!)
    pin_len = LINK_T + BOSS_PROUD
    p.disc("XZ", y0, lk, PIN, pin_len, "Link pin", "negative")
    p.hole("XZ", y0 - pin_len, lk, TAP, 7.2, "Link pin screw")
    put = turn if two else (lambda q: q)
    fastener(name, "governor link on arm", "M3 x 8", put((lk[0], y0 - pin_len, lk[1])),
             (0, 1 if two else -1, 0), washer=False)
    if two:
        _second(p, title)
    mid = (0.5 * (pv[0] + bc[0]), 0.5 * (pv[1] + bc[1]))
    p.write((mid[0], y0 + LINK_T, mid[1]), "flat on back face (link pin up); 100% support-free",
            copy_of="gov_arm" if two else None)


def ball(two=False):
    """Two-half brass clamp gripping a 16 mm stainless steel ball onto the end of each arm (1 x M3 x 12)."""
    put = turn if two else (lambda q: q)
    _, _, bc = _arm_pts()
    u = _unit(TH0)
    n = (-u[1], u[0])
    back = lambda d: (bc[0] - d * u[0], bc[1] - d * u[1])   # noqa: E731
    sc = back(CLAMP_BACK)
    plan = {"Ring": geo.circle_segs(bc, kin.HOLDER_R), "Tab": geo.bar([back(TAB_BACK - 3.5), bc], 7.0)}
    for half, (name, title) in enumerate((
        (("gov_ball_2", "Governor ball clamp, back") if two else ("gov_ball", "Governor ball clamp")),
        (("gov_ball_cap_2", "Governor ball clamp cap, back") if two else ("gov_ball_cap", "Governor ball clamp cap")),
    )):
        p = Part(name, title, "brass")
        side = -1 if half == 0 else 1
        p.prism("XZ", YS, plan, HOLDER_T, "Half", "negative" if side < 0 else "positive")
        p.raw("solid.sphere", diameter=r4(float(BALL) + 0.2), center=[r4(bc[0]), YS, r4(bc[1])], operation="cut",
              name=p._name("Ball seat"))
        p.cut("XZ", YS, geo.bar([back(TAB_BACK + 1.0), back(ARM_END - 1.0)], ARM_W + 0.3, 0.0, ("flat", "flat")),
              LINK_T / 2.0 + 0.1, "Arm seat", "negative" if side < 0 else "positive")
        if half == 0:
            p.hole("XZ", YS - (LINK_T / 2.0 + 0.1), sc, TAP, HOLDER_T - (LINK_T / 2.0 + 0.1), "Clamp thread", "negative")
        else:
            p.hole("XZ", YS, sc, CLR, None, "Clamp screw hole")
            fastener(name, "governor ball clamp", "M3 x 12", put((sc[0], YS + HOLDER_T, sc[1])),
                     (0, -1 if two else 1, 0), washer=False)
        if two:
            _second(p, title)
        face = (bc[0] + 9.0 * n[0], bc[1] + 9.0 * n[1])
        p.write((face[0], YS + side * HOLDER_T, face[1]), "on its outer face (ball bowl up); 100% support-free",
                copy_of=("gov_ball" if half == 0 else "gov_ball_cap") if two else None)

    name = "gov_steel_ball_2" if two else "gov_steel_ball"
    b = Part(name, "Governor steel ball" + (", back" if two else ""), "steel", hardware=True)
    b.raw("solid.sphere", diameter=r4(float(BALL)), center=[r4(bc[0]), YS, r4(bc[1])], operation=b._op(),
          name=b._name("Ball"), body_name=b.title)
    if two:
        _second(b, b.title)
    b.write(None, "%g mm stainless steel ball" % float(BALL))


def link(two=False):
    name, title = ("gov_link_2", "Governor link, back") if two else ("gov_link", "Governor link")
    p = Part(name, title, "steel")
    _, lk, _ = _arm_pts()
    s = _sleeve_pin()
    y0 = YS - LINK_T / 2.0 - LINK_T - 0.3              # 53.45 .. 56.95 (0.3 mm clear of arm at 57.25!)
    p.prism("XZ", y0, geo.tapered(lk, EYE_R, s, EYE_R), LINK_T, "Link")
    p.hole("XZ", y0 - 0.1, lk, EYE, LINK_T + 0.2, "Arm eye")
    # Stepped proud sleeve pin extending toward -Y through sleeve lug (YS - 9.3 .. YS - 5.8)!
    pin_len = (y0 - (YS - 9.3)) + BOSS_PROUD           # reaches YS - 9.7 (0.4 mm proud -> cannot pinch!)
    p.disc("XZ", y0, s, PIN, pin_len, "Sleeve pin", "negative")
    p.hole("XZ", y0 - pin_len, s, TAP, 7.2, "Sleeve pin screw")
    put = turn if two else (lambda q: q)
    fastener(name, "governor link on sleeve", "M3 x 8", put((s[0], y0 - pin_len, s[1])),
             (0, 1 if two else -1, 0), washer=False)
    if two:
        _second(p, title)
    mid = (0.5 * (lk[0] + s[0]), 0.5 * (lk[1] + s[1]))
    p.write((mid[0], y0 + LINK_T, mid[1]), "flat on back face (pin up); 100% support-free",
            copy_of="gov_link" if two else None)


def build():
    cap()
    sleeve()
    for two in (False, True):
        arm(two)
        ball(two)
        link(two)
