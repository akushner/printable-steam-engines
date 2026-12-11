"""The flyball governor: a stand behind the engine, between the flywheel and the cylinder, a lay shaft
that a belt from the flywheel's groove turns, a pair of bevel gears, and a spindle carrying the head (two
arms with steel balls, two links, a sliding sleeve). The stand's foot is screwed down onto the base's back
edge, and behind the base it rests on the table. A spill valve on the side of the stand lets air out of
the engine's supply when a lever, lifted by the sleeve, comes off its nozzle. The numbers it is drawn
from are in gov_kin.py.

Every part is drawn where it sits, with the arms at rest and the spindle turned so that they swing
side to side as seen from the front. The second arm, ball and link are the first ones turned half
round the spindle: they print from the same STLs.
"""
import gears
import gov_kin as gk
from layout import *  # noqa: F401,F403

XG, YS, ZL, ZP = gk.XG, gk.YS, gk.ZL, gk.Z_PIVOT

S = gk.VALVE_SIDE


def sx(d):
    """A point d out from the spindle toward the valve's side of the governor."""
    return XG + S * d

RUN = param("gov_run_d", 4.2, "hole a 4 mm steel rod turns or slides in")
BALL = param("gov_ball_d", gk.BALL_D, "diameter of a governor ball (steel)")
EYE_R = 4.4                     # round end of a link, about its pin
ARM_W = 5.0                     # width of an arm

# Each steel ball is held in a clamp of two printed halves, split on the arm's plane: a ring round the
# ball with a tab along the arm, its cavity the ball's shape, so that the ball shows through either face
# and cannot fall out. One screw through the tab and the arm's end holds the halves together.
HOLDER_T = 6.0                  # each half's thickness: the ball stands 2 mm proud of each face
TAB_BACK = 14.7                 # the tab reaches this far back along the arm from the ball's centre
CLAMP_BACK = 12.5               # the screw, back along the arm from the ball's centre
ARM_END = 8.6                   # the arm stops this far short of the ball's centre, clear of the cavity

# The bevel pair: the pinion on the lay shaft, the gear on the spindle. Their apex is where the two
# axes cross, (XG, YS, ZL); the pinion lies in front of it along the lay shaft, the gear above it.
PIN_GEAR = gears.Bevel(gk.PINION, gk.GEAR, gk.MODULE, gk.FACE)
SPIN_GEAR = gears.Bevel(gk.GEAR, gk.PINION, gk.MODULE, gk.FACE)
Z_HEEL = ZL + SPIN_GEAR.z_heel          # the gear's back face (its teeth hang below it)

# Along the lay shaft, from the front: the stepped pulley in the belt's plane, the stand's bearing block,
# the pinion. A raised ring at either end of the block is all that the pulley and the pinion rub on.
STEP_W = 5.6                            # each groove of the stepped pulley, with a land either side
Y_STEPS = [gk.Y_BELT + (i - gk.STEP_USED) * STEP_W for i in range(len(gk.STEPS))]
Y_PULLEY = (Y_STEPS[0] - STEP_W / 2, Y_STEPS[-1] + STEP_W / 2)
RING, END_FLOAT, BLOCK_L = 0.6, 0.2, 8.0
Y_BLOCK = (Y_PULLEY[1] + END_FLOAT + RING, Y_PULLEY[1] + END_FLOAT + RING + BLOCK_L)
Y_HEEL = Y_BLOCK[1] + RING + END_FLOAT  # the pinion's front face
assert abs(Y_HEEL + PIN_GEAR.z_heel - YS) < 1e-6, "gov_kin.YS no longer matches the gears"
Y_HUB_END = YS - 9.5                    # end of the pinion's hub and of the lay shaft, clear of the gear's clamp screw

# Heights up the spindle
Z_FOOT = ZL - 10.0                      # bottom of the spindle, standing in its footstep
Z_SPINDLE_ARM = (ZL + 11.3, ZL + 16.5)  # the stand's arm with the spindle's upper bearing, under the sleeve's collar
TH0, TH1 = math.radians(gk.REST), math.radians(gk.TOP)
ZS0 = ZP + gk.sleeve_z(TH0)             # sleeve's link pins, at rest
ZS1 = ZP + gk.sleeve_z(TH1)             # and with the balls right out
SLEEVE_H = 5.0                          # the sleeve reaches this far above and below its pins
Z_GEAR_HUB = Z_FOOT + 4.0               # bottom of the gear's hub: set 1 mm above the footstep when it is clamped
PRESS_LEN = 8.0                         # the cap grips the spindle over this much of its top; the rest is clear
Z_CAP = (ZS1 + SLEEVE_H + 0.1, ZP + 5.0)    # the cap's tube: the sleeve stops against its lower end
Z_TOP = Z_CAP[1]                        # top of the spindle, flush with the cap

# The sleeve's collar: a groove the lever's two pins run in. The flange below lifts them, and its top is
# flat; the one above only pushes them down when the governor is at rest, and its underside is a 45 degree
# cone, so that the collar prints standing on its lower flange. It is glued on a spigot under the sleeve.
GROOVE_GAP = 0.2                        # the pins' clearance above and below in the groove
FLANGE_T, COLLAR_D, GROOVE_D = 1.5, 15.0, 9.5
SPIGOT_D = 6.6                          # under the sleeve; the collar slides on it up to the sleeve's shoulder
Z_GROOVE = (gk.Z_LEVER - GROOVE_GAP, gk.Z_LEVER + gk.LEVER_T + GROOVE_GAP)
Z_PINS = gk.Z_LEVER + gk.LEVER_T / 2    # the pins' axis at rest: the point that follows the groove
Z_COLLAR = (Z_GROOVE[0] - FLANGE_T, ZS0 - SLEEVE_H)     # bottom of the collar, and the sleeve's shoulder

# The lever, seen from above: a fork either side of the collar, a pin reaching into the groove from each
# arm of the fork, a bar out to the pivot. The pins are round, so the lever can tilt without jamming.
FORK_IN = COLLAR_D / 2 + 0.8            # the fork's arms, inside face, from the spindle's axis
FORK_W = 2.5
PIN_TIP = GROOVE_D / 2 + 0.65           # the pins reach in to here
X_FORK = sx(COLLAR_D / 2 + 1.0)         # the closed end of the fork
BAR_W = 8.0                             # the bar's width, and the knuckle's length on the pivot
KNUCKLE_D = 2 * gk.PIVOT_UP             # the knuckle stands on the lever's underside
PIVOT = (gk.X_PIVOT, gk.Z_LEVER + gk.PIVOT_UP)

# The stand: a side plate on the valve's side of the spindle, standing on the base's back edge and,
# behind the base, on the table; a foot on the base's top that the bearing block stands on and two screws
# hold down; a foot on the table; and two arms from the side plate to the spindle.
PLATE = (26.0, 30.0)                    # the side plate, out from the spindle
FOOT_FAR = 26.0                         # the foot on the base reaches this far the other way, past its screws
BASE_BACK = (38.0, 47.0)                # the base's back edge at its top and at the table (its sides slope)
STAND_Y = (Y_BLOCK[0] - 1.0, YS + 16.0)     # the side plate, front to back
ON_BASE = (STAND_Y[0], BASE_BACK[0] - 0.3)  # the foot on the base's top
ON_TABLE = (BASE_BACK[1] + 0.6, STAND_Y[1])  # the foot on the table
ARM_HALF = 5.0                          # the stand's two arms reach the spindle this wide either side
FOOT_T = 5.0                            # thickness of the feet

# The spill valve's body, on the outside of the side plate. Air comes in through one barb underneath and
# out to the engine through the other; the nozzle is on top, the lever's pivot between two cheeks.
VALVE_X = (sx(30.0), sx(56.5))          # from the side plate outward
VALVE_HALF = BAR_W / 2 + 0.2 + 3.0      # the body's half width: the knuckle, its end float, a cheek
VALVE_Z = (gk.Z_LEVER - 27.0, gk.Z_LEVER - 2.0)
VALVE_BARBS = [(sx(37.5), YS), (sx(50.5), YS)]     # in from the pump, out to the engine: marked I and O
Z_AIR = gk.Z_LEVER - 18.5               # the passage joining the barbs and the nozzle, above their threads
# The barbs screw in: an M8 x 1.25 thread in the body, a smaller one on the barb for a printed fit
BARB_TURN = -50.0                       # the barb turned so its thread meets the socket's as a screwed-in one
                                        # does (found by trying each turn against the socket)
Y_SLOT = YS + VALVE_HALF + 4.0          # the slot the body is screwed on through, in a flange on its back; the
                                        # screws' washers clear the body
VALVE_SCREWS = [gk.Z_LEVER - 20.0, gk.Z_LEVER - 12.0]   # heights of the two screws in the side plate
LABEL_Z, LABEL_STROKE = (gk.Z_LEVER - 16.0, gk.Z_LEVER - 9.0), 1.2   # the I and O on the valve's back face
SLOT = (VALVE_SCREWS[0] - 1.0, VALVE_SCREWS[1] + 5.0)   # the body can go 1 mm down and 5 up on them


def turn(p):
    """A point turned half round the spindle: where the second arm's things are."""
    return (2 * XG - p[0], 2 * YS - p[1], p[2]) if len(p) == 3 else (2 * XG - p[0], p[1])


def unit(th):
    return (math.sin(th), -math.cos(th))


def arm_pts(th=TH0):
    """Pin, link pin and ball centre of the first arm, as (x, z)."""
    u = unit(th)
    pv = (XG + gk.PIVOT_R, ZP)
    return pv, (pv[0] + gk.LINK_AT * u[0], pv[1] + gk.LINK_AT * u[1]), (pv[0] + gk.ARM * u[0], pv[1] + gk.ARM * u[1])


def sleeve_pin(th=TH0):
    return (XG + gk.SLEEVE_R, ZP + gk.sleeve_z(th))


def second(p, title):
    """Turn the finished first one of a pair half round the spindle: that is where the second one goes."""
    p.raw("solid.move", bodies=[title], angle=180.0, axis=[0.0, 0.0, 1.0], origin=[XG, YS, 0.0], name="Turned half round")


# ======================================================================= the stand
def stand():
    p = Part("gov_stand", "Governor stand", "iron")
    (y0, y1), z_top = STAND_Y, ZL + 6.0
    xp, xo = sx(PLATE[0]), sx(PLATE[1])         # the side plate's inner and outer faces
    xs = min(xp, xo)
    # the foot on the base's top, under the bearing block, screwed down beside it
    p.prism("XY", ZB, geo.rect((sx(-FOOT_FAR), ON_BASE[0]), (xo, ON_BASE[1]), 2.0), FOOT_T, "Foot on the base")
    p.hole("XY", ZB + FOOT_T, list(gk.STAND_SCREWS), CLR, None, "Base screw holes", "negative")
    for c in gk.STAND_SCREWS:
        fastener("gov_stand", "governor stand to base", "M3 x 12", (c[0], c[1], ZB + FOOT_T), (0, 0, 1))
    # the foot on the table, behind the base
    p.prism("XY", 0.0, geo.rect((sx(-16.0), ON_TABLE[0]), (xo, ON_TABLE[1]), 2.0), FOOT_T, "Foot on the table")
    # the lay shaft's bearing: a block standing on the foot, with a raised ring at either end
    zf = ZB + FOOT_T
    p.prism("XZ", Y_BLOCK[0], geo.rect((sx(-6.0), zf), (xo, z_top), [0.0, 0.0, 6.0, 0.0] if S < 0 else [0.0, 0.0, 0.0, 6.0]),
            BLOCK_L, "Bearing block")
    p.disc("XZ", Y_BLOCK[0], (XG, ZL), 9.0, RING, "Front ring", "negative")
    p.disc("XZ", Y_BLOCK[1], (XG, ZL), 9.0, RING, "Back ring")
    p.hole("XZ", Y_BLOCK[0] - RING, (XG, ZL), RUN, None, "Lay shaft bearing")
    # a window, its sides at 45 degrees so that it prints without support with the stand on its side
    w0, w1 = zf + 4.0, ZL - 4.0
    p.cut("XZ", Y_BLOCK[0], geo.rounded([(sx(PLATE[0] - 4.0), w0), (sx(PLATE[0] - 4.0), w1),
                                         (sx(PLATE[0] - 4.0 - (w1 - w0) / 2), (w0 + w1) / 2)], 2.0), BLOCK_L, "Window")
    # the side plate: on the base's top, down its sloping back to the table, and up to the spindle's
    # upper bearing; a window through it; and its two arms to the spindle: a footstep the spindle stands
    # in, and a bearing above the gear
    web = [(y0, ZB), (BASE_BACK[0] + 0.3, ZB), (BASE_BACK[1] + 0.3, 0.0), (y1, 0.0), (y1, Z_SPINDLE_ARM[1]),
           (y0, Z_SPINDLE_ARM[1])]
    p.prism("YZ", xs, geo.rounded(web, [0.0, 0.0, 0.0, 2.0, 3.0, 3.0]), PLATE[1] - PLATE[0], "Side plate")
    p.cut("YZ", xs, geo.rect((YS - 9.0, FOOT_T + 5.0), (YS + 11.0, Z_FOOT - 10.0), 4.0), PLATE[1] - PLATE[0],
          "Plate window")
    for nm, (za, zb) in (("Footstep arm", (Z_FOOT - 4.0, Z_FOOT)), ("Spindle arm", Z_SPINDLE_ARM)):
        p.prism("XY", za, geo.bar([(XG, YS), (xo, YS)], 2 * ARM_HALF, 0.0, ("round", "flat")), zb - za, nm)
    p.disc("XY", Z_FOOT - 4.0, (XG, YS), 10.0, 7.0, "Footstep")
    p.hole("XY", Z_FOOT + 3.0, (XG, YS), RUN, 3.0, "Footstep socket", "negative")
    p.hole("XY", Z_SPINDLE_ARM[1], (XG, YS), RUN, Z_SPINDLE_ARM[1] - Z_SPINDLE_ARM[0], "Spindle bearing", "negative")
    p.hole("YZ", xo, [(Y_SLOT, z) for z in VALVE_SCREWS], TAP, None, "Valve screws", "positive" if S < 0 else "negative")
    p.write((xo, y1 - 3.0, 30.0), "on its side plate, everything else standing up from it")


# ================================================================= the lay shaft
def pulley():
    """Three grooves for the belt, largest in front: the belt runs in whichever suits the engine."""
    from crank import groove
    p = Part("gov_pulley", "Governor pulley", "red")
    prof = []
    for i, (pitch, yc) in enumerate(zip(gk.STEPS, Y_STEPS)):
        r = pitch / 2.0 + GROOVE_OUT        # then crank.groove holds a 2 mm belt on this pitch circle
        y0 = yc - STEP_W / 2
        prof += [(1.0, y0), (r - 0.3, y0), (r, y0 + 0.3)] if i == 0 else [(r, y0)]
        prof += groove(r, yc) + [(r, yc + STEP_W / 2)]
    prof += [(1.0, Y_PULLEY[1])]           # the bore is cut below, so that it follows gov_press_d
    p.revolve("XY", ZL, geo.rounded([(XG + r, y) for r, y in prof], 0.0),
              {"origin": [XG, 0.0, ZL], "dir": [0.0, 1.0, 0.0]}, "Stepped pulley")
    p.hole("XZ", Y_PULLEY[0], (XG, ZL), PRESS, None, "Bore")
    p.write((XG + 10.0, Y_PULLEY[0], ZL), "largest groove down")


def pinion():
    p = Part("gov_pinion", "Governor pinion", "brass")
    heel = PIN_GEAR.outline(6)
    # its own axes: x up, y along -X, z (from the apex) along -Y
    flat = lambda k: [(XG - y * k, ZL + x * k) for x, y in heel]      # noqa: E731
    p.loft("XZ", [(Y_HEEL, flat(1.0)), (YS - PIN_GEAR.z_toe, flat(PIN_GEAR.k_toe))], "Teeth")
    p.disc("XZ", YS - PIN_GEAR.z_toe, (XG, ZL), 10.0, Y_HUB_END - (YS - PIN_GEAR.z_toe), "Hub")
    p.hole("XZ", Y_HEEL, (XG, ZL), PRESS, None, "Bore")
    p.write((XG, Y_HEEL, ZL + 5.0), "on its back face, hub up")

    rod = Part("gov_lay_shaft", "Governor lay shaft", "steel", hardware=True)
    rod.disc("XZ", Y_PULLEY[0], (XG, ZL), 4.0, Y_HUB_END - Y_PULLEY[0], "Rod 4 mm steel")
    rod.write(None, "4 mm steel rod, %.0f mm long" % (Y_HUB_END - Y_PULLEY[0]))


# =================================================================== the spindle
def spindle_gear():
    p = Part("gov_gear", "Governor gear", "brass")
    # its own axes: x along -Y (to the pinion), y along +X, z up; turned half a tooth so a gap meets the pinion
    heel = SPIN_GEAR.outline(6, phase=180.0 / gk.GEAR)
    flat = lambda k: [(XG + y * k, YS - x * k) for x, y in heel]      # noqa: E731
    p.loft("XY", [(Z_HEEL, flat(1.0)), (ZL + SPIN_GEAR.z_toe, flat(SPIN_GEAR.k_toe))], "Teeth")
    p.disc("XY", Z_HEEL, (XG, YS), 12.0, Z_HEEL - Z_GEAR_HUB, "Hub", "negative")
    p.hole("XY", Z_HEEL, (XG, YS), RUN, None, "Bore", "negative")
    # It slides on the spindle and a screw clamps it, so its height, and with it how deep the teeth mesh,
    # is set after the spindle is in the stand.
    z_clamp = Z_GEAR_HUB + 4.0
    # the screw is on the open side, away from the stand's side plate
    p.hole("YZ", sx(-6.0), (YS, z_clamp), TAP, 6.0, "Clamp screw", "positive" if S > 0 else "negative")
    fastener("gov_gear", "governor gear clamp", "M3 x 6", (sx(-6.0), YS, z_clamp), (-S, 0, 0), washer=False)
    # It prints on the flat back of its teeth. Nothing can stand behind them: near the back the pinion's
    # tips rise above that plane.
    p.write((XG + 8.0, YS, Z_HEEL), "on the back of its teeth, hub up")

    rod = Part("gov_spindle", "Governor spindle", "steel", hardware=True)
    rod.disc("XY", Z_FOOT, (XG, YS), 4.0, Z_TOP - Z_FOOT, "Rod 4 mm steel")
    rod.write(None, "4 mm steel rod, %.0f mm long" % (Z_TOP - Z_FOOT))



def arm_stop():
    """Where the pin that the first arm rests against sits on the cap: just inside the arm, below its pin."""
    pv, _, _ = arm_pts()
    u, d, off = unit(TH0), 9.0, ARM_W / 2 + 0.1 + 1.5
    inward = (-math.cos(TH0), -math.sin(TH0))              # square to the arm, toward the spindle
    return (pv[0] + d * u[0] + off * inward[0], pv[1] + d * u[1] + off * inward[1])


def cap():
    """A tube on the top of the spindle with a plate at its head for each arm: a pin the arm swings on,
    and a stop it rests against, which sets the angle of the arms at rest."""
    p = Part("gov_cap", "Governor cap", "steel")
    p.disc("XY", Z_CAP[1], (XG, YS), 9.0, Z_CAP[1] - Z_CAP[0], "Tube", "negative")
    pv = (XG + gk.PIVOT_R, ZP)
    for side, (ya, boss_to) in ((1, (YS + 2.0, YS - 1.7)), (-1, (YS - 5.0, YS + 1.7))):
        c = pv if side > 0 else turn(pv)
        stop = arm_stop() if side > 0 else turn(arm_stop())
        plate = {"Arm plate": geo.rect((XG, stop[1] - 2.5), (stop[0] + side * 2.5, Z_TOP),
                                       [0.0, 2.0, 0.0, 0.0] if side > 0 else [2.0, 0.0, 0.0, 0.0]),
                 "Arm plate end": geo.circle_segs(c, 4.5),
                 "Arm plate corner": geo.rect((c[0], ZP), (c[0] + side * 4.5, Z_TOP), 0.0)}
        p.prism("XZ", ya, plate, 3.0, "Arm plate")
        start = ya if side > 0 else ya + 3.0
        p.disc("XZ", start, c, PIN, abs(start - boss_to), "Arm pin", "negative" if side > 0 else "positive")
        p.hole("XZ", boss_to, c, TAP, 8.0, "Arm pin screw", "positive" if side > 0 else "negative")
        p.disc("XZ", start, stop, 3.0, abs(start - boss_to), "Arm stop", "negative" if side > 0 else "positive")
        fastener("gov_cap", "governor arm pin", "M3 x 6", (c[0], boss_to, c[1]), (0, -side, 0))
    p.hole("XY", Z_TOP, (XG, YS), PRESS, None, "Bore", "negative")
    p.hole("XY", Z_CAP[0], (XG, YS), RUN, Z_CAP[1] - Z_CAP[0] - PRESS_LEN, "Clear bore")
    p.write((XG + 5.0, YS + 3.5, Z_TOP), "on its top face, tube up")


def sleeve():
    """Slides on the spindle; a lug either side for the links, its body kept clear of where they swing.
    Below the lugs, a spigot that the collar is glued on."""
    p = Part("gov_sleeve", "Governor sleeve", "brass")
    z0, z1 = ZS0 - SLEEVE_H, ZS0 + SLEEVE_H
    zb = Z_COLLAR[0]
    p.disc("XY", z0, (XG, YS), 8.0, z1 - z0, "Tube")
    p.disc("XY", zb, (XG, YS), SPIGOT_D, z0 - zb + 0.5, "Spigot")
    s = sleeve_pin()
    for side in (1, -1):
        c = s if side > 0 else turn(s)
        ya = YS - 8.5 if side > 0 else YS + 5.5
        p.prism("XZ", ya, {"Lug": geo.rect((XG - side * 4.0, z0), (c[0], z1), 0.0),
                           "Lug end": geo.circle_segs((c[0], c[1]), SLEEVE_H)}, 3.0, "Link lug")
        yb = YS - 5.5 if side > 0 else YS + 2.0
        p.prism("XZ", yb, geo.rect((XG - side * 4.0, z0), (XG + side * 3.5, z1), 0.0), 3.5, "Lug web")
        p.hole("XZ", ya, (c[0], c[1]), EYE, 3.0, "Link eye")
    p.hole("XY", zb, (XG, YS), RUN, None, "Bore")
    p.write((XG - 3.0, YS, z1), "upside down, on its top face, the spigot up")


def collar():
    p = Part("gov_collar", "Governor collar", "brass")
    rb, rf, rg = SPIGOT_D / 2 + 0.05, COLLAR_D / 2, GROOVE_D / 2
    (za, zt), (g0, g1) = Z_COLLAR, Z_GROOVE
    cone = g1 - (PIN_TIP - rg)              # so that the cone is the pins' clearance above them where they end
    prof = [(rb, za), (rf, za), (rf, g0), (rg, g0), (rg, cone), (rf, cone + rf - rg), (rf, zt), (rb, zt)]
    p.revolve("XZ", YS, geo.rounded([(XG + r, z) for r, z in prof], 0.0),
              {"origin": [XG, YS, 0.0], "dir": [0.0, 0.0, 1.0]}, "Collar")
    p.write((XG + 5.0, YS, za), "on its lower flange")


def arm(two=False):
    name, title = ("gov_arm_2", "Governor arm, back") if two else ("gov_arm", "Governor arm")
    p = Part(name, title, "steel")
    pv, lk, bc = arm_pts()
    u = unit(TH0)
    back = lambda d: (bc[0] - d * u[0], bc[1] - d * u[1])     # noqa: E731
    y0 = YS - 1.5
    end = back(ARM_END + ARM_W / 2)
    p.prism("XZ", y0, {"Arm": geo.bar([pv, end], ARM_W, 0.0), "Pivot end": geo.circle_segs(pv, 4.5)}, 3.0, "Arm")
    p.hole("XZ", y0, pv, EYE, None, "Pivot eye")
    p.hole("XZ", y0, back(CLAMP_BACK), CLR, None, "Clamp screw hole")
    p.disc("XZ", y0, lk, PIN, 3.7, "Link pin", "negative")
    p.hole("XZ", y0 - 3.7, lk, TAP, 7.0, "Link pin screw")
    put = turn if two else (lambda q: q)
    fastener(name, "governor link on arm", "M3 x 6", put((lk[0], y0 - 3.7, lk[1])), (0, 1 if two else -1, 0))
    if two:
        second(p, title)
    mid = (0.5 * (pv[0] + bc[0]), 0.5 * (pv[1] + bc[1]))
    p.write((mid[0], YS + 1.5, mid[1]), "flat, link pin up", copy_of="gov_arm" if two else None)


def ball(two=False):
    """The clamp that holds a steel ball on the end of each arm: two halves, split on the arm's plane,
    with the arm's end between them. The front half has the screw's thread, the back half its head."""
    put = turn if two else (lambda q: q)
    _, _, bc = arm_pts()
    u = unit(TH0)
    n = (-u[1], u[0])
    back = lambda d: (bc[0] - d * u[0], bc[1] - d * u[1])     # noqa: E731
    sc = back(CLAMP_BACK)
    plan = {"Ring": geo.circle_segs(bc, gk.HOLDER_R), "Tab": geo.bar([back(TAB_BACK - 3.5), bc], 7.0)}
    for half, (name, title) in enumerate(((("gov_ball_2", "Governor ball clamp, back") if two else
                                           ("gov_ball", "Governor ball clamp")),
                                          (("gov_ball_cap_2", "Governor ball clamp cap, back") if two else
                                           ("gov_ball_cap", "Governor ball clamp cap")))):
        p = Part(name, title, "brass")
        side = -1 if half == 0 else 1           # the front half lies in front of the arm's plane
        p.prism("XZ", YS, plan, HOLDER_T, "Half", "negative" if side < 0 else "positive")
        p.raw("solid.sphere", diameter=r4(float(BALL) + 0.2), center=[r4(bc[0]), YS, r4(bc[1])], operation="cut",
              name=p._name("Ball's seat"))
        p.cut("XZ", YS, geo.bar([back(TAB_BACK + 1.0), back(ARM_END - 1.0)], ARM_W + 0.3, 0.0, ("flat", "flat")),
              1.6, "Arm's seat", "negative" if side < 0 else "positive")
        if half == 0:
            p.hole("XZ", YS - 1.6, sc, TAP, HOLDER_T - 1.6, "Clamp thread", "negative")
        else:
            p.hole("XZ", YS, sc, CLR, None, "Clamp screw hole")
            fastener(name, "governor ball clamp", "M3 x 12", put((sc[0], YS + HOLDER_T, sc[1])),
                     (0, -1 if two else 1, 0), washer=False)
        if two:
            second(p, title)
        # it prints on its outer face, with the ball's seat and the arm's recess open to the top: the seat
        # is a bowl that widens as it rises, so nothing overhangs. The ball breaks through the outer face,
        # so the point is on the ring round that hole.
        face = (bc[0] + 9.0 * n[0], bc[1] + 9.0 * n[1])
        p.write((face[0], YS + side * HOLDER_T, face[1]), "on its outer face, the ball's seat up; solid",
                copy_of=("gov_ball" if half == 0 else "gov_ball_cap") if two else None)

    name = "gov_steel_ball_2" if two else "gov_steel_ball"
    b = Part(name, "Governor steel ball" + (", back" if two else ""), "steel", hardware=True)
    b.raw("solid.sphere", diameter=r4(float(BALL)), center=[r4(bc[0]), YS, r4(bc[1])], operation=b._op(),
          name=b._name("Ball"), body_name=b.title)
    if two:
        second(b, b.title)
    b.write(None, "%g mm stainless steel ball" % float(BALL))


def link(two=False):
    name, title = ("gov_link_2", "Governor link, back") if two else ("gov_link", "Governor link")
    p = Part(name, title, "steel")
    _, lk, _ = arm_pts()
    s = sleeve_pin()
    y0 = YS - 5.0
    p.prism("XZ", y0, geo.tapered(lk, EYE_R, s, EYE_R), 3.0, "Link")
    p.hole("XZ", y0, lk, EYE, None, "Eye")
    p.disc("XZ", y0, s, PIN, 3.7, "Sleeve pin", "negative")
    p.hole("XZ", y0 - 3.7, s, TAP, 7.0, "Sleeve pin screw")
    put = turn if two else (lambda q: q)
    fastener(name, "governor link on sleeve", "M3 x 6", put((s[0], y0 - 3.7, s[1])), (0, 1 if two else -1, 0))
    if two:
        second(p, title)
    mid = (0.5 * (lk[0] + s[0]), 0.5 * (lk[1] + s[1]))
    p.write((mid[0], YS - 2.0, mid[1]), "flat, pin up", copy_of="gov_link" if two else None)


# ================================================================ the spill valve
def lever():
    """Lifted at its fork by the sleeve, it turns on its pivot, and its underside comes off the nozzle."""
    p = Part("gov_lever", "Governor lever", "steel")
    x_tip = sx(-3.0)
    plan = {"Bar": geo.rect((X_FORK, YS - BAR_W / 2), (PIVOT[0], YS + BAR_W / 2), 0.0),
            "Fork": geo.rounded([(X_FORK, YS - FORK_IN - FORK_W), (X_FORK + S * 4.0, YS - FORK_IN - FORK_W),
                                 (X_FORK + S * 4.0, YS + FORK_IN + FORK_W), (X_FORK, YS + FORK_IN + FORK_W)],
                                [0.0, 2.0, 2.0, 0.0])}
    for side in (-1, 1):
        y_in, y_out = YS + side * FORK_IN, YS + side * (FORK_IN + FORK_W)
        plan["Fork arm %s" % ("front" if side < 0 else "back")] = geo.rounded(
            [(x_tip, min(y_in, y_out)), (X_FORK + S, min(y_in, y_out)), (X_FORK + S, max(y_in, y_out)),
             (x_tip, max(y_in, y_out))], [FORK_W / 2 - 0.01, 0.0, 0.0, FORK_W / 2 - 0.01])
    p.prism("XY", gk.Z_LEVER, plan, gk.LEVER_T, "Lever")
    p.disc("XZ", YS - BAR_W / 2, PIVOT, KNUCKLE_D, BAR_W, "Knuckle")
    p.hole("XZ", YS - BAR_W / 2, PIVOT, RUN, None, "Pivot bore")
    for side, nm in ((-1, "front"), (1, "back")):
        y0 = YS - FORK_IN - 0.5 if side < 0 else YS + PIN_TIP
        p.disc("XZ", y0, (XG, Z_PINS), gk.LEVER_T, FORK_IN + 0.5 - PIN_TIP, "Pin, %s" % nm)
    p.write(((X_FORK + PIVOT[0]) / 2, YS, gk.Z_LEVER), "flat, the face that closes the nozzle down")

    rod = Part("gov_pivot_rod", "Governor lever pivot", "steel", hardware=True)
    rod.disc("XZ", YS - 7.0, PIVOT, 4.0, 14.0, "Rod 4 mm steel")
    rod.write(None, "4 mm steel rod, 14 mm long")


def valve():
    """The spill valve: a T in the engine's air line, its third way a nozzle that the lever closes."""
    p = Part("gov_valve", "Spill valve", "brass")
    (x0, x1), (z0, z1), h = VALVE_X, VALVE_Z, VALVE_HALF
    p.prism("XY", z0, geo.rect((x0, YS - h), (x1, YS + h), 0.0), z1 - z0, "Body")
    xf = x0 + S * 4.0                       # the flange's outer face
    p.prism("XY", z0, geo.rect((x0, YS + h - 0.5), (xf, Y_SLOT + 3.5), [0.0, 0.0, 1.5, 0.0] if S > 0 else
                               [0.0, 0.0, 0.0, 1.5]), z1 - z0, "Flange")
    p.cut("YZ", xf, geo.bar([(Y_SLOT, SLOT[0]), (Y_SLOT, SLOT[1])], float(CLR)), None, "Slot",
          "negative" if S > 0 else "positive")
    # the cheeks either side of the lever's knuckle, and the rod it turns on, pressed through both
    cheek = {"Cheek": geo.rect((PIVOT[0] - 4.5, z1 - 1.0), (PIVOT[0] + 4.5, PIVOT[1]), 0.0),
             "Cheek end": geo.circle_segs(PIVOT, 4.5)}
    for y0, nm in ((YS - h, "front"), (YS + BAR_W / 2 + 0.2, "back")):
        p.prism("XZ", y0, cheek, 3.0, "Cheek, %s" % nm)
    p.hole("XZ", YS - h, PIVOT, PRESS, None, "Pivot rod")
    # the nozzle, standing just clear of the lever as drawn, and the air's way through
    top = gk.Z_LEVER - gk.NOZZLE_GAP
    p.disc("XY", z1, (gk.X_NOZZLE, YS), gk.NOZZLE_D + 2.0, top - z1, "Nozzle")
    p.hole("XY", top, (gk.X_NOZZLE, YS), gk.NOZZLE_D, top - Z_AIR, "Nozzle bore", "negative")
    d = 1.8                 # the passage is a diamond: its roof slopes at 45 degrees, so it prints inside the body
    xs = [bx for bx, _ in VALVE_BARBS] + [gk.X_NOZZLE]
    xa, xb = min(xs) - 1.5, max(xs) + 1.5
    p.cut("YZ", xa, geo.rounded([(YS - d, Z_AIR), (YS, Z_AIR - d), (YS + d, Z_AIR), (YS, Z_AIR + d)], 0.0), xb - xa,
          "Air passage")
    # threaded sockets for the barbs, each with a bore up to the passage
    p.hole("XY", z0, VALVE_BARBS, 6.8, THREAD_LEN + 0.5, "Barb sockets")
    for i, (bx, by) in enumerate(VALVE_BARBS):
        p.thread((bx + 3.4, by, z0 + THREAD_LEN / 2), THREAD_IN, "Barb socket thread %d" % (i + 1))
    # each socket's end is a 45 degree cone, not a flat roof, so it prints with no support inside; the
    # cone's point lies inside the bore, so its edge meets the bore cleanly
    p.hole("XY", z0 + THREAD_LEN + 0.5, VALVE_BARBS, 6.8, 2.4, "Barb socket ends", taper=-45.0)
    p.hole("XY", z0 + THREAD_LEN + 0.5, VALVE_BARBS, 3.0, Z_AIR - z0 - THREAD_LEN - 0.5, "Barb bores")
    for z in VALVE_SCREWS:
        fastener("gov_valve", "spill valve to governor stand", "M3 x 10", (xf, Y_SLOT, z), (S, 0, 0))
    # I over the barb the pump's air comes in by, O over the one that goes to the engine: cut 0.6 mm into
    # the back face, which is the face seen from behind the engine
    yb, (zl0, zl1) = YS + h, LABEL_Z
    (xi, _), (xo, _) = VALVE_BARBS
    w = LABEL_STROKE
    p.cut("XZ", yb, geo.rect((xi - w / 2, zl0), (xi + w / 2, zl1), 0.0), 0.6, "Label I", "negative")
    ring = [geo.rect((xo - 2.4, zl0), (xo + 2.4, zl1), 2.39), geo.rect((xo - 2.4 + w, zl0 + w), (xo + 2.4 - w, zl1 - w), 2.39 - w)]
    p.cut("XZ", yb, ring, 0.6, "Label O", "negative")
    p.write((x0 + S * 2.0, YS - 5.0, z0), "standing on its underside, the nozzle up")


def barb(two=False):
    """A hose barb that screws into the valve from below: a threaded stub, a hexagon to turn it by, and
    the engine barb's ridges for a 5 to 6 mm tube. It prints on its side, on a flat of the hexagon, so
    that its layers run along it and a knock cannot split them apart; that needs support under it."""
    name, title = ("gov_barb_2", "Spill valve barb, to the engine") if two else ("gov_barb", "Spill valve barb")
    p = Part(name, title, "brass")
    bx, by = VALVE_BARBS[0]
    z0 = VALVE_Z[0]
    zh = z0 - 4.0                           # the hexagon, under the body
    r_t = THREAD_OUT[0] / 2
    prof = [(1.5, z0 + THREAD_LEN), (r_t - 0.5, z0 + THREAD_LEN), (r_t, z0 + THREAD_LEN - 0.5), (r_t, z0),
            (4.5, z0), (4.5, zh)]
    for d, r in BARB_RIDGES:
        prof.append((r, zh - d))
    p.revolve("XZ", by, geo.rounded([(bx + r, z) for r, z in prof], 0.0),
              {"origin": [bx, by, 0.0], "dir": [0.0, 0.0, 1.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("XY", zh, geo.rounded([geo.polar((bx, by), corner, 60.0 * k) for k in range(6)], 0.0), z0 - zh, "Hexagon",
             holes=[((bx, by), 3.0)])
    p.thread((bx + r_t, by, z0 + THREAD_LEN / 2), THREAD_OUT[1], "Thread")
    p.raw("solid.move", bodies=[title], angle=BARB_TURN, axis=[0.0, 0.0, 1.0], origin=[bx, by, 0.0], name="Screwed home")
    if two:
        p.raw("solid.move", bodies=[title], translate=[VALVE_BARBS[1][0] - bx, 0.0, 0.0], name="Moved to the other socket")
    flat = geo.polar((bx, by), BARB_HEX / 2 - 0.01, -90.0 + BARB_TURN)
    p.write((flat[0], flat[1], zh + 2.0), "on its side, on a flat of the hexagon, PETG supports under it",
            copy_of="gov_barb" if two else None)


GROOVE_OUT = 2.4 - math.sqrt(2.0)       # a groove's outside radius over its pitch radius, for a 2 mm belt


def build():
    stand()
    pulley()
    pinion()
    spindle_gear()
    cap()
    sleeve()
    collar()
    for two in (False, True):
        arm(two)
        ball(two)
        link(two)
    lever()
    valve()
    barb()
    barb(two=True)
