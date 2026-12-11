#!/usr/bin/env python3
"""The flyball governor: where its parts go, how high the balls fly at each speed, and how it is driven.

Run it to print the numbers:   python3 gov_kin.py

The head is a Watt governor. Two arms hang from pins on a cap at the top of a turning spindle, each
with a ball on its end. A link from the middle of each arm runs down to a sleeve that slides on the
spindle. Spun faster, the balls swing out and up, the links lift the sleeve, and the sleeve's height
is the governor's answer: how fast the engine is going.

Positions are in the engine's axes (X along the engine, Y away from the viewer, Z up). Each arm swings
in the plane through the spindle that lies along X, so from the front the governor is seen side on.
Inside the head, distances are measured from the spindle's axis (r) and heights from the arm pins.
"""
import math

G = 9.81

# ------------------------------------------------------------------ where it stands
# Behind the frame, between the flywheel and the cylinder. Along the engine it stands midway between the
# cylinder's end (x -162) and the weigh shaft (x -76.5), the two tall things the balls must clear. The
# belt runs straight back from the flywheel's groove to a pulley on the lay shaft; the lay shaft runs
# away from the engine, through a bearing block on the base's back edge, to the bevel gears, and they
# put the spindle over the table just behind the base.
XG = -119.0          # spindle, along the engine
YS = 58.2            # spindle, depth: behind the pinion, where the bevel gears put it (see governor.py)
ZL = 75.0            # the lay shaft that the belt turns, height of its axis
Y_BELT = 20.2        # the flywheel's belt groove: the plane the belt runs in

# The stand's foot lies on the base's top behind the oblong well and is screwed down into two bosses
# under it, beside the bearing block on the side away from the valve. Behind the base the stand also
# rests on the table.
VALVE_SIDE = -1      # the spill valve, its lever and the stand's side plate are on the cylinder's side (-X)
                     # of the spindle, where the engine's inlet is: the hoses stay short
STAND_SCREWS = ((XG - VALVE_SIDE * 12.0, 33.2), (XG - VALVE_SIDE * 21.0, 33.2))

# ------------------------------------------------------------------ the head
PIVOT_R = 10.0       # arm pins, out from the spindle's axis
ARM = 40.0           # arm pin to ball centre
LINK_AT = 16.0       # link pin on the arm, from the arm pin
SLEEVE_R = 9.0       # link pins on the sleeve, out from the axis
LINK = 22.0          # link, pin to pin
BALL_D = 16.0        # stainless steel balls, held in a printed clamp of two halves
HOLDER_R = 10.0      # the clamp, round the ball's centre
REST, TOP = 25.0, 55.0        # arm angles from the vertical: sleeve on its collar, and against the cap
Z_PIVOT = 150.0      # height of the arm pins: the balls stay clear above the pulley and the belt

# What turns with the head, for the speed sums (grams). A ball is 16.7 g of steel; with its printed clamp,
# printed solid, and the clamp's screw it is 20.5 g. The printed parts are so thin that three walls make
# them nearly solid. The sleeve's figure includes the collar glued under it. The valve's lever rests on
# the collar, and the sleeve lifts its share: it pivots at X_PIVOT and its centre of mass is at X_LEVER_COM.
BALL_G, ARM_G, LINK_G, SLEEVE_G, LEVER_G = 20.5, 0.7, 0.8, 3.2, 1.6
X_LEVER_COM = XG + VALVE_SIDE * 26.4

# ------------------------------------------------------------------ the drive
WHEEL_PITCH = 98.0                 # the belt's circle in the flywheel's groove
STEPS = (44.0, 37.0, 31.0)         # the belt's circle in each groove of the stepped pulley, front to back
STEP_USED = 1                      # the groove that lines up with the flywheel's (the middle one)
PINION, GEAR = 16, 32              # bevel teeth: on the lay shaft, on the spindle
MODULE, FACE = 1.25, 6.0


# ------------------------------------------------------------------ the spill valve
# The pump pushes a fixed flow, so the way to slow the engine is to let some of that flow escape before
# it gets there. The air goes through a valve body on its way to the engine; on top of the body is a
# nozzle, and a lever lies on the nozzle and closes it. The lever pivots out past the stand, and its
# forked end has a pin either side of the sleeve in a groove round it. As the sleeve rises it lifts the
# lever, the lever's underside comes off the nozzle, and air spills.
Z_LEVER = ZL + 22.0  # the lever's underside at rest: it is also the pad that closes the nozzle
LEVER_T = 2.4        # the lever's thickness, and the diameter of the pins in the groove
X_PIVOT = XG + VALVE_SIDE * 47.0  # the lever's pivot, a 4 mm rod along Y: far enough out that the balls never come down to it
PIVOT_UP = 4.0       # the pivot's height above the lever's underside
X_NOZZLE = XG + VALVE_SIDE * 36.0
NOZZLE_D = 3.0       # the nozzle's bore
NOZZLE_GAP = 0.1     # as drawn, the pad stands this far off the nozzle at rest; sliding the valve body up closes it

# How the engine behaves on the pump, from DESIGN.md: 19 cm3 of air a turn, 60 mJ of work a turn at
# 3 kPa, and 0.13 l/s of leakage at 3 kPa (it goes as the pressure: the gaps are thin).
PUMP = 0.2e-3        # m3/s
SWEPT = 19e-6        # m3 a turn
WORK_3K = 0.060      # J a turn at 3 kPa
LEAK_3K = 0.13e-3    # m3/s at 3 kPa
CD, RHO = 0.6, 1.2   # the nozzle's discharge coefficient, and air


def lever_angle(s):
    """The lever's turn (radians, fork end up) when the sleeve has risen s mm from rest. The point that
    follows the groove is midway between the two pins."""
    dx, dz = abs(X_PIVOT - XG), PIVOT_UP - LEVER_T / 2
    r, a = math.hypot(dx, dz), math.atan2(dz, dx)
    return a + math.asin((s - dz) / r)


def pad_lift(phi):
    """How far the lever's underside rises at the nozzle when the lever has turned phi."""
    d = abs(X_PIVOT - X_NOZZLE)
    return d * math.sin(phi) - PIVOT_UP * math.cos(phi) + PIVOT_UP


def arm_angle(spindle_rpm):
    """The arms' angle (radians) at a speed of the spindle: on their stops below the speed that lifts them,
    against the cap above the speed that takes them right out."""
    lo, hi = math.radians(REST), math.radians(TOP)
    if spindle_rpm <= rpm(lo):
        return lo
    if spindle_rpm >= rpm(hi):
        return hi
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if rpm(mid) < spindle_rpm else (lo, mid)
    return 0.5 * (lo + hi)


def running(load, step=STEP_USED, set_up=0.0, governed=True):
    """The engine's steady speed (rpm) on the pump against a load (N m), and the pad's lift there (mm).

    set_up: how far the valve body has been slid up past where it just closes with the arms at rest."""
    p = load * 2.0 * math.pi / WORK_3K * 3000.0          # Pa: the pressure that turns that load

    def pad(n):
        s = lift(arm_angle(n * ratio(step))) - set_up
        return pad_lift(lever_angle(s)) if governed and s > 0 else 0.0

    def surplus(n):         # the pump's flow less what goes through the engine, leaks and spills
        area = min(math.pi * NOZZLE_D * pad(n), math.pi * NOZZLE_D ** 2 / 4.0) * 1e-6
        return PUMP - SWEPT * n / 60.0 - LEAK_3K * p / 3000.0 - CD * area * math.sqrt(2.0 * p / RHO)

    lo, hi = 0.0, 3000.0
    if surplus(lo) <= 0:
        return 0.0, 0.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if surplus(mid) > 0 else (lo, mid)
    return lo, pad(lo)


def ratio(step=STEP_USED):
    """Turns of the spindle for one turn of the engine."""
    return WHEEL_PITCH / STEPS[step] * PINION / GEAR


def arm_point(theta, d):
    """(r, z) of the point d along an arm at angle theta (radians from hanging straight down)."""
    return PIVOT_R + d * math.sin(theta), -d * math.cos(theta)


def sleeve_z(theta):
    """Height of the sleeve's link pins, from the arm pins (negative: below them)."""
    r, z = arm_point(theta, LINK_AT)
    return z - math.sqrt(LINK * LINK - (r - SLEEVE_R) ** 2)


def lift(theta):
    return sleeve_z(theta) - sleeve_z(math.radians(REST))


def _energy(theta, w2):
    """Gravity less the spin's share, for the whole head (J), at angle theta and spin w2 (rad/s squared).

    Where the head is at rest for a given spin, this is flat: that is how the speeds below are found,
    with every part that moves counted, not only the balls."""
    u = 0.0
    sz = sleeve_z(theta)
    lr, lz = arm_point(theta, LINK_AT)
    for grams, (r, z) in ((BALL_G, arm_point(theta, ARM)), (ARM_G, arm_point(theta, 0.45 * ARM)),
                          (LINK_G, (0.5 * (lr + SLEEVE_R), 0.5 * (lz + sz)))):
        m = grams / 1000.0
        u += 2 * (m * G * z / 1000.0 - 0.5 * w2 * m * (r / 1000.0) ** 2)
    share = (X_PIVOT - X_LEVER_COM) / (X_PIVOT - XG)          # how far the lever's mass rises per mm of sleeve
    return u + (SLEEVE_G + LEVER_G * share) / 1000.0 * G * sz / 1000.0


def rpm(theta):
    """Speed of the spindle at which the arms hang at theta."""
    h = 1e-5
    grav = (_energy(theta + h, 0.0) - _energy(theta - h, 0.0)) / (2 * h)
    spin = -((_energy(theta + h, 1.0) - _energy(theta + h, 0.0)) - (_energy(theta - h, 1.0) - _energy(theta - h, 0.0))) / (2 * h)
    return math.sqrt(grav / spin) * 60.0 / (2.0 * math.pi)


def rpm_balls_only(theta):
    """The textbook answer with the balls alone: tan(theta) = w^2 r / g."""
    r = (PIVOT_R + ARM * math.sin(theta)) / 1000.0
    return math.sqrt(G * math.tan(theta) / r) * 60.0 / (2.0 * math.pi)


def belt(step=STEP_USED):
    """Pitch length of an open belt from the flywheel's groove to one groove of the governor's pulley."""
    R, r = WHEEL_PITCH / 2.0, STEPS[step] / 2.0
    c = math.hypot(XG, ZL - 70.0)
    a = math.asin((R - r) / c)
    return 2.0 * c * math.cos(a) + math.pi * (R + r) + 2.0 * a * (R - r), c


if __name__ == "__main__":
    t0, t1 = math.radians(REST), math.radians(TOP)
    print("Head: arms %.0f mm on pins %.0f mm out, links %.0f mm, balls %.0f mm (%.1f g with the clamp)"
          % (ARM, PIVOT_R, LINK, BALL_D, BALL_G))
    print("the balls' clamps sweep %.1f mm from the spindle at full speed, %.1f mm at rest"
          % (PIVOT_R + ARM * math.sin(math.radians(TOP)) + HOLDER_R, PIVOT_R + ARM * math.sin(math.radians(REST)) + HOLDER_R))
    print("\narm angle   spindle rpm   balls alone   sleeve lift")
    for d in range(int(REST), int(TOP) + 1, 5):
        t = math.radians(d)
        print("   %2d deg     %5.0f         %5.0f        %5.2f mm" % (d, rpm(t), rpm_balls_only(t), lift(t)))
    print("\nsleeve travel %.2f mm, from %.0f to %.0f deg" % (lift(t1), REST, TOP))
    print("\nbelt groove  pitch   engine : spindle   balls start to rise  and are fully out   belt")
    for i, d in enumerate(STEPS):
        k = ratio(i)
        print("   %s       %4.0f mm     1 : %.2f        at %3.0f rpm           at %3.0f rpm      %3.0f mm%s" % (
            "front middle back".split()[i], d, k, rpm(t0) / k, rpm(t1) / k, belt(i)[0],
            "   (drawn)" if i == STEP_USED else ""))
    print("\nlever: pad rises %.3f mm for each mm the sleeve rises; %.2f mm with the sleeve at the top"
          % (pad_lift(lever_angle(1.0)), pad_lift(lever_angle(lift(t1)))))
    print("\non the pump (%.1f l/s), belt in the %s groove, valve closing with the arms at rest:"
          % (PUMP * 1000, "front middle back".split()[STEP_USED]))
    print("load mN m   pressure kPa   ungoverned rpm   governed rpm   arm angle   pad lift")
    for mnm in (2, 3, 4, 6, 8, 10, 12):
        load = mnm / 1000.0
        n0, _ = running(load, governed=False)
        n, x = running(load)
        th = math.degrees(arm_angle(n * ratio()))
        print("   %2d          %4.2f           %4.0f             %4.0f         %4.1f deg    %4.2f mm"
              % (mnm, load * 2 * math.pi / WORK_3K * 3, n0, n, th, x))
