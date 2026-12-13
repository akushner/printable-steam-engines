"""Two-part weighted flywheel (14) + press-on tyre + 40 x 1/8 oz stick-on steel wheel weights.

Follows the same weighted-flywheel construction as the other engines in this repo:
  - A 6.000 in (152.4 mm) OD x 0.750 in (19.05 mm) wide spoked printed flywheel carrying a closed
    ring of 40 segments of 1/8 oz adhesive-backed steel wheel weights (5.0 oz / 142 g) seated on a
    40-flat polygonal channel around the rim.
  - A printed tyre slides over the weights from the front until its lip meets the rim, hiding and
    retaining the weights while gripping ribs behind the channel.
  - Both parts print with zero overhangs (flywheel back-face down, hub up; tyre lip down).
  - For a metal build on the 10 in Seneca Star lathe, turn a solid 6.000 in x 0.500..0.750 in steel
    or cast-iron flywheel with a 1.000 in x 0.500 in hub (no weight channel or tyre needed).
"""
from layout import *  # noqa: F401,F403

ZS = mm(float(Z_CRANK))
C = (0.0, ZS)
FLY_AXIS = {"origin": [0.0, 0.0, ZS], "dir": [0.0, 1.0, 0.0]}

FLY_R = mm(float(FLYWHEEL_D) / 2.0)      # 76.2 mm (3.000 in)
HUB_D_MM = mm(float(FLYWHEEL_HUB_D))     # 25.4 mm (1.000 in)
SPOKES = param("spokes", 6, "number of flywheel spokes", unit="")
SPOKE_T = 5.0                             # mm, from back of wheel
SPOKE_W = (9.0, 6.5)                      # mm, width at hub and rim
TYRE_T = 3.0                              # mm radial wall of tyre
TYRE_GAP = 0.15                           # mm radial clearance under tyre; ribs take it up
LIP = 1.0                                 # mm front lip of tyre (5 layers)
WEIGHT_CLEAR = 0.35                       # mm from weight corners to tyre bore
RIM_T = 2.8                               # mm rim thickness under middle of each flat
LIP_DROP = 1.2                            # mm lip extends below flats onto rim face
RIB_W = 1.2                               # mm press-fit grip rib width
RIB_PROUD = 0.10                          # mm rib interference into tyre bore
CHANNEL = WEIGHT_L + 0.30                 # 13.54 mm channel width across rim
FACET = STRIP_PITCH + 0.05                # 10.717 mm flat length per segment

Y0, Y1 = mm(Y_FLY[0]), mm(Y_FLY[1])      # front of tyre lip (158.115), back of wheel (177.165)
Y_HUB0 = mm(Y_FLY_HUB0)                   # front of hub (151.765)
Y_RIM = Y0 + LIP                          # 159.115
Y_CHANNEL = (Y_RIM, Y_RIM + CHANNEL)      # (159.115, 172.655) -> 4.51 mm rear wall behind channel!
WEIGHT_Y = 0.5 * (Y_CHANNEL[0] + Y_CHANNEL[1])
SET_Y = 0.5 * (Y_HUB0 + Y0)               # middle of front hub extension (clear of spokes & tyre!)

assert Y1 - Y_CHANNEL[1] >= 2.0, "wall behind wheel weights too thin"


def _fly_radii():
    n = float(WEIGHTS)
    r_s = FLY_R - TYRE_T
    floor = FACET / 2.0 / math.tan(math.pi / n)
    corner = math.hypot(floor + WEIGHT_T, WEIGHT_W / 2.0)
    assert corner + WEIGHT_CLEAR <= r_s + 0.05, \
        "wheel weights stand too tall (corner %.2f vs tyre bore %.2f)" % (corner, r_s)
    return r_s, r_s - TYRE_GAP, floor, floor - RIM_T


R_S, R_C, FLOOR, RI = _fly_radii()
LIP_R = FLOOR - LIP_DROP


def _radial_bar(ang, r0, r1, half):
    u, t = geo.polar((0.0, 0.0), 1.0, ang), geo.polar((0.0, 0.0), 1.0, ang + 90.0)
    return geo.rounded([(C[0] + u[0] * r + t[0] * w, C[1] + u[1] * r + t[1] * w)
                        for r, w in ((r0, -half), (r1, -half), (r1, half), (r0, half))], 0.0)


def flywheel():
    p = Part("flywheel", "Flywheel", "red")
    # Revolved rim profile in XY plane at Z = ZS (X = radius, Y = axial Y)
    rim = [
        (RI, Y_RIM + 1.0), (RI + 1.0, Y_RIM), (R_C - 0.8, Y_RIM), (R_C, Y_RIM + 0.8),
        (R_C, Y1), (RI + 1.0, Y1), (RI, Y1 - 1.0),
    ]
    p.revolve("XY", ZS, geo.rounded(rim, 0.0), FLY_AXIS, "Rim")
    # Hub: from back face Y1 forward to Y_HUB0 (1.000 in dia)
    p.disc("XZ", Y1, C, FLYWHEEL_HUB_D, Y1 - Y_HUB0, "Hub", "negative")
    # Six straight spokes flush with back face Y1
    first_spoke = 30.0
    p.prism("XZ", Y1,
            geo.tapered(geo.polar(C, HUB_D_MM / 2.0 - 1.5, first_spoke), SPOKE_W[0] / 2.0,
                        geo.polar(C, RI + 1.2, first_spoke), SPOKE_W[1] / 2.0),
            SPOKE_T, "Spoke", "negative")
    p.pattern("Spoke", SPOKES, FLY_AXIS, "Spokes")
    # Press-fit grip ribs behind the weight channel
    between = 180.0 / float(WEIGHTS)
    p.prism("XZ", Y1, _radial_bar(between, R_C - 0.8, R_S + RIB_PROUD, RIB_W / 2.0),
            Y1 - Y_CHANNEL[1], "Tyre rib", "negative")
    p.pattern("Tyre rib", WEIGHTS, FLY_AXIS, "Tyre ribs")
    # 40 polygonal flats forming the weight channel floor
    out = R_C + 2.0
    p.cut("YZ", out, geo.rect((Y0 - 1.0, ZS - 15.0), (Y_CHANNEL[1], ZS + 15.0), 0.0),
          out - FLOOR, "Strip flat", "negative")
    p.pattern("Strip flat", WEIGHTS, FLY_AXIS, "Strip channel")
    # 5 mm shaft bore through the hub
    p.hole("XZ", Y_HUB0, C, SHAFT_ROD_D + ROD_PRESS_FIT, Y1 - Y_HUB0, "5 mm shaft bore")
    # Radial M3 x 10 set screw on front hub extension (+Z) -> 10.2 mm wall to 5 mm brass shaft!
    p.hole("XY", ZS + HUB_D_MM / 2.0 + 1.0, (0.0, SET_Y), M3_TAP, HUB_D_MM / 2.0, "Set screw", "negative")
    fastener("flywheel", "flywheel set screw", "M3 x 10",
             (0.0, SET_Y, ZS + HUB_D_MM / 2.0), (0, 0, 1), washer=False)
    # Print back face (Y1) DOWN, hub UP -> zero overhangs!
    p.write((RI + 3.0, Y1, ZS),
            "red PLA (solid), back face down (hub up); no supports. Lay 40 x 1/8 oz wheel weights in channel")


def tyre():
    t = Part("tyre", "Flywheel tyre", "red")
    ring = [
        (LIP_R, Y0), (FLY_R - 1.2, Y0), (FLY_R, Y0 + 1.2), (FLY_R, Y1 - 1.0), (FLY_R - 1.0, Y1),
        (R_S + 0.6, Y1), (R_S, Y1 - 0.6), (R_S, Y_RIM), (LIP_R + 0.4, Y_RIM), (LIP_R, Y_RIM - 0.4),
    ]
    t.revolve("XY", ZS, geo.rounded(ring, 0.0), FLY_AXIS, "Tyre")
    t.write((0.5 * (LIP_R + FLY_R - 1.2), Y0, ZS),
            "red PLA, lip down; no supports. Press over the 40 wheel weights from the front until lip meets rim")


def weights():
    what = "Wheel weight"
    n = Part("flywheel_weights", what, "steel", hardware=True)
    seg = geo.rect((WEIGHT_Y - WEIGHT_L / 2.0, ZS - WEIGHT_W / 2.0),
                   (WEIGHT_Y + WEIGHT_L / 2.0, ZS + WEIGHT_W / 2.0), 0.0)
    n.prism("YZ", FLOOR, seg, WEIGHT_T, "Weight")
    n.raw("solid.pattern.circular", bodies=[what], axis=FLY_AXIS, count=WEIGHTS,
          body_name_template=what + " {i}", name="Weights")
    names = [what] + ["%s %d" % (what, i) for i in range(1, int(WEIGHTS))]
    n.raw("appearance.assign", bodies=names, color=COLOURS["steel"], name="steel")
    n.save()
    PARTS.append((n.name, "Flywheel weights",
                  "%d segments of 1/8 oz stick-on steel wheel weights (%.1f oz / %.0f g)"
                  % (int(WEIGHTS), int(WEIGHTS) / 8.0, int(WEIGHTS) * WEIGHT_G), True))
    OWNER.update({nm: n.name for nm in names})


def build():
    flywheel()
    tyre()
    weights()
