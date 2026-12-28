"""The flywheel, on the shaft's rear end behind the chest cover: the first engine's wheel made smaller.

A printed wheel carries a closed ring of stick-on steel wheel weights (cut from the strip, still on its
tape) in a channel round its rim. The channel's floor is a ring of flats, one for each segment, so the
segments lie flat and the ring closes; with the ring closed the wheel is balanced. A printed sleeve, the
tyre, slides over the weights from the front until its lip meets the rim: the lip hides the weights'
front and holds them in, and ribs on the wall behind the channel grip the tyre.

The engine makes about 10 N.mm at 3 kPa, with one power stroke a turn, so the wheel has to carry it
round the other half turn: all the weight it can, as far out as it can. With 18 segments the steel sits
1.7 mm further out than with 17 and the tyre is still 2.4 mm thick (19 would leave it 0.7 mm). There is
no belt groove: nothing here needs driving, and a groove would need the thicker tyre of 17 segments.

The book's wheel has a heavy rim, a thin web and a hub. This one has six thin straight spokes at the back: the
wheel is mostly hidden behind the chest cover, a 76 mm wheel is too small for curved spokes to read as
curves, and the gaps between the spokes are the way in to the set screw.

The hub's front carries a land the size of the rear bearing's inner ring, STEP proud: it bears on that
ring and stops the shaft moving forward (the crank hub stops it moving back). An M3 screw, straight out
from the hub between two spokes, holds the wheel on a flat filed on the shaft. It is tightened with a
2 mm L key whose short leg reaches in front of the spokes and whose long leg comes out at the back
through the gap between them. The screw stands straight up when the pistons are together, like the
crank hub's, so both flats are on the same side of the shaft and are filed with it held once."""
from layout import *  # noqa: F401,F403

C = (0.0, ZS)
FLY_AXIS = AXIS_SHAFT
SPOKES = param("spokes", 6, "number of spokes", unit="")
SPOKE_T = param("spoke_t", 3.5, "thickness of the spokes, measured from the back of the wheel")
HUB_D = param("fly_hub_d", 19.0, "diameter of the flywheel's hub (room for captive M3 hex nut!)")
SPOKE_W = (5.2, 3.6)            # each spoke's width at the hub and at the rim
TYRE_GAP = 0.15                 # radial clearance under the tyre; the ribs take it up
TYRE_T = 2.4                    # the tyre: clear of the weights' corners by WEIGHT_CLEAR, six lines of the nozzle
LIP = 0.8                       # the tyre's lip across the front of the weights: four layers
WEIGHT_CLEAR = 0.3              # from the corners of the weights to the tyre's bore
RIM_T = 1.6                     # the rim under the middle of each flat (as on the first engine)
LIP_DROP = 0.8                  # the lip reaches this far below the flats: it covers the segments' front edge
RIB_W = 1.0                     # the ribs the tyre presses over
RIB_PROUD = 0.1                 # ... and standing this far into the tyre's bore
CHANNEL = WEIGHT_L + 0.26       # across the rim: the segments' width and a little room
FACET = STRIP_PITCH + 0.05      # each flat of the channel floor
Y0, Y1 = Y_FLY                  # front of the tyre's lip (and of the hub), back of the wheel
Y_RIM = Y0 + LIP                # the rim's front face, behind the lip
Y_CHANNEL = (Y_RIM, Y_RIM + CHANNEL)
WEIGHT_Y = 0.5 * (Y_CHANNEL[0] + Y_CHANNEL[1])   # middle of the weights across the rim
SET_Y = FLY_SET_Y               # shaft flat center (46.0 mm)
SET_SCREW = "M3 x 12"           # 32 deg rear-angled captive-nut clamp (straight 2 mm hex key from rear!)
FLAT_DEPTH, FLAT_LEN = SHAFT_FLAT
SET_PAD_Z = ZS + 9.4
HEAD_ROOM = 6.4
SCREW_A = 90.0
FIRST_SPOKE = SCREW_A + 180.0 / float(SPOKES)

assert Y1 - Y_CHANNEL[1] >= 1.0, "the wall behind the strip is too thin: the wheel needs widening"


def fly_radii():
    """The tyre's bore, the rim under it, the floor under the weights (from the axis to the middle of each
    flat) and the rim's inside radius. Checks that the segments' corners clear the tyre and that the lip
    covers the weights' front and still bears on the rim."""
    n = float(WEIGHTS)
    r_s = FLY_R - TYRE_T
    floor = FACET / 2.0 / math.tan(math.pi / n)
    corner = math.hypot(floor + WEIGHT_T, WEIGHT_W / 2.0)
    assert corner + WEIGHT_CLEAR <= r_s + 0.05, "the strip stands too tall for the tyre: fewer segments or a thinner tyre"
    assert TYRE_T >= 2.0, "the tyre is too thin to print well"
    return r_s, r_s - TYRE_GAP, floor, floor - RIM_T


R_S, R_C, FLOOR, RI = fly_radii()
LIP_R = FLOOR - LIP_DROP        # the lip's inside radius: below the flats, so it covers the segments, and on the rim


def radial_bar(ang, r0, r1, half):
    """A small rectangle lying along a radius at ang degrees, from r0 to r1, 2 * half wide."""
    u, t = geo.polar((0.0, 0.0), 1.0, ang), geo.polar((0.0, 0.0), 1.0, ang + 90.0)
    return geo.rounded([(C[0] + u[0] * r + t[0] * w, C[1] + u[1] * r + t[1] * w)
                        for r, w in ((r0, -half), (r1, -half), (r1, half), (r0, half))], 0.0)


def flywheel():
    p = Part("flywheel", "Flywheel", "red")
    rim = [(RI, Y_RIM + 0.8), (RI + 0.8, Y_RIM), (R_C - 0.6, Y_RIM), (R_C, Y_RIM + 0.6), (R_C, Y1),
           (RI + 0.8, Y1), (RI, Y1 - 0.8)]
    p.revolve("XY", ZS, geo.rounded(rim, 0.0), FLY_AXIS, "Rim")
    p.disc("XZ", Y1, C, HUB_D, Y1 - Y0, "Hub", "negative")
    # one spoke, repeated round the shaft: change the parameter `spokes` and the wheel follows
    p.prism("XZ", Y1, geo.tapered(geo.polar(C, float(HUB_D) / 2 - 1.0, FIRST_SPOKE), SPOKE_W[0] / 2,
                                  geo.polar(C, RI + 0.8, FIRST_SPOKE), SPOKE_W[1] / 2), SPOKE_T, "Spoke", "negative")
    p.pattern("Spoke", SPOKES, FLY_AXIS, "Spokes")
    # ribs that the tyre presses over, on the wall behind the strip, between the segments
    between = 180.0 / float(WEIGHTS)
    p.prism("XZ", Y1, radial_bar(between, R_C - 0.5, R_S + RIB_PROUD, RIB_W / 2), Y1 - Y_CHANNEL[1], "Tyre rib", "negative")
    p.pattern("Tyre rib", WEIGHTS, FLY_AXIS, "Tyre ribs")
    # One flat of the channel's floor: a cut from outside toward the axis, open through the front and wide
    # enough that its neighbours meet it at the corners; repeated, they leave a polygon.
    out = R_C + 1.0
    p.cut("YZ", out, geo.rect((Y0 - 1.0, ZS - 12.0), (Y_CHANNEL[1], ZS + 12.0), 0.0), out - FLOOR, "Strip flat", "negative")
    p.pattern("Strip flat", WEIGHTS, FLY_AXIS, "Strip channel")
    # the land on the rear bearing's inner ring, then the printed 4.15 mm slip-and-clamp bore!
    p.disc("XZ", Y0, C, RING624, STEP, "Bearing land", "negative")
    # 32 deg rear-angled hub clamp boss (aimed straight out the open 60 deg rear bay between spokes ->
    # 12+ mm clear of the rim for a straight 2 mm hex driver; max overhang 32 deg -> 100% support-free!)
    th_deg = 32.0
    th = math.radians(th_deg)
    cs, sn = math.cos(th), math.sin(th)
    y_c, L_head = 42.5, 14.7                           # M3 x 12 seats cleanly on shaft flat & clears spokes!
    def bpt(sv, uv):
        return (y_c + sv * sn - uv * cs, ZS + sv * cs + uv * sn)
    p_sr, p_sf = bpt(L_head, -3.6), bpt(L_head, +3.6)
    boss_yz = [(Y0, ZS), (Y1, ZS), (Y1, p_sr[1]), p_sr, p_sf, (Y0, p_sf[1])]
    p.prism("YZ", -5.5, geo.rounded(boss_yz, 0.0), 11.0, "Clamp boss")
    p.hole("XZ", Y0 - STEP - 0.1, C, CLAMP4, (Y1 - (Y0 - STEP)) + 0.2, "Shaft bore")
    # Captive M3 hex nut chute entering from open front-top (0 deg stop, 32 deg inner wall -> 0 overhangs!)
    s_in, s_out = 7.0, 7.0 + NUT_T
    slot_yz = [bpt(s_in, -3.3), bpt(s_out, -3.3), bpt(s_out, 14.0), bpt(s_in, 14.0)]
    p.cut("YZ", -NUT_AF / 2, geo.rounded(slot_yz, 0.0), NUT_AF, "Captive M3 nut slot")
    # Angled M3 x 12 clearance bore along (0, +sin 32, +cos 32) straight into 4 mm shaft flat!
    p._sketch("XY", ZS + 1.0, "Flywheel set screw tool")
    p._circle((0.0, y_c), CLR)
    p._extrude(18.0, "new", "Flywheel set screw tool", "positive", {"body_name": "FlySetScrew"})
    p.raw("solid.move", bodies=["FlySetScrew"], angle=-th_deg, axis=[1.0, 0.0, 0.0],
          origin=[0.0, y_c, ZS], name="Align flywheel set screw")
    p.raw("solid.combine", target=p.title, tools=["FlySetScrew"], operation="cut", name="Set screw bore")
    head_yz = bpt(L_head, 0.0)
    fastener("flywheel", "set screw on the shaft's flat", SET_SCREW,
             (0.0, head_yz[0], head_yz[1]), (0.0, sn, cs), washer=False)
    p.write((RI + 2.0, Y1, ZS), "on its back, hub & captive nut slot up; no supports. 97 mm / 24-weight flywheel (2.4x "
            "higher inertia!) with 32 deg rear-angled clamp for straight 2 mm hex-key access (%s)" % SET_SCREW)


def tyre():
    """The sleeve over the weights. It slides on from the front until its lip meets the rim's front face,
    and grips the ribs behind the channel. Printed lip down, nothing overhangs."""
    t = Part("tyre", "Flywheel tyre", "red")
    ring = [(LIP_R, Y0), (FLY_R - 1.2, Y0), (FLY_R, Y0 + 1.2), (FLY_R, Y1 - 0.8), (FLY_R - 0.8, Y1), (R_S + 0.5, Y1),
            (R_S, Y1 - 0.5), (R_S, Y_RIM), (LIP_R + 0.4, Y_RIM), (LIP_R, Y_RIM - 0.4)]
    t.revolve("XY", ZS, geo.rounded(ring, 0.0), FLY_AXIS, "Tyre")
    t.write((0.5 * (LIP_R + FLY_R - 1.2), Y0, ZS), "lip down; no supports. Lay the weights in the wheel's channel, "
            "then press the tyre on from the front until its lip meets the rim")


def weights():
    """The segments, as bought: one body each, steel facing out, the tape on the channel's floor."""
    what = "Wheel weight"
    n = Part("flywheel_weights", what, "steel", hardware=True)
    seg = geo.rect((WEIGHT_Y - WEIGHT_L / 2, ZS - WEIGHT_W / 2), (WEIGHT_Y + WEIGHT_L / 2, ZS + WEIGHT_W / 2), 0.0)
    n.prism("YZ", FLOOR, seg, WEIGHT_T, "Weight")
    n.raw("solid.pattern.circular", bodies=[what], axis=FLY_AXIS, count=WEIGHTS, body_name_template=what + " {i}",
          name="Weights")
    names = [what] + ["%s %d" % (what, i) for i in range(1, int(WEIGHTS))]
    n.raw("appearance.assign", bodies=names, color=COLOURS["steel"], name="steel")
    n.save()
    PARTS.append((n.name, "Flywheel weights", "%d segments cut from a strip of stick-on steel wheel weights (1/8 oz), "
                  "%g x %g mm, %g thick on the tape: leave them joined by the tape" % (int(WEIGHTS), WEIGHT_L, WEIGHT_W,
                                                                                       WEIGHT_T), True))
    OWNER.update({nm: n.name for nm in names})


def build():
    flywheel()
    tyre()
    weights()
