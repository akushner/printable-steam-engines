"""The rocker arms. Each stands on a pivot on the foot's front edge; a rod from the crank pushes its
middle, and its top works a piston, which therefore moves twice as far as the crank's throw would give.

The arm is the book's: a flat bar, full width up to the middle hole, then tapering on the inside to half
width, with a round eye at the top that hooks in toward the cylinder. That cut-away neck is what lets
the arm stand upright beside the end of the cylinder. One print serves both sides: the left arm is the
right one turned over."""
from layout import *  # noqa: F401,F403

R = ARM_W / 2                   # the arm's round ends
ZM, ZT = ZP + ARM_HALF, ZP + 2 * ARM_HALF       # the middle and top holes, with the arm upright
HOOK_R = 0.125 * S              # 4.76: the hollow curve under the top eye (the book's "about 1/8")
HOOK_Z = math.sqrt(R * R + 2 * R * HOOK_R)      # 9.6: how far below the top hole that curve meets the neck
NECK_Z = 16.0                   # The inside edge runs on the arm's centre line from there down to this far below the
                                # top hole (the book's taper would reach it at 10; the tube's end is beside 13 to 15)
PIN_PROUD = 0.2                 # a bushing is this much longer than the arm is thick, so its screw clamps it, not the arm
FLANGE_D = 9.0
TOP_PIN_L = 2 * (float(ARM_T) / 2 + FORK_GAP + EYE_CHEEK) - 0.4        # just shorter than the piston rod's eye is wide


def outline(side):
    """The arm's outline, upright. u is measured outward from its centre line."""
    px = side * PIVOT_X

    def at(u, z):
        return (px + side * u, z)

    c = (-HOOK_R, ZT - HOOK_Z)                                  # centre of the hollow curve
    k = R / (R + HOOK_R)
    b = (c[0] * k, ZT + (c[1] - ZT) * k)                        # where it leaves the top eye
    a_b = math.atan2(b[1] - ZT, b[0])                           # that point's angle round the eye (about -116 degrees)
    a_m = 0.5 * (math.pi + (a_b + 2 * math.pi))
    a_f = 0.5 * math.atan2(b[1] - c[1], b[0] - c[0])
    segs = [
        ("A", at(-R, ZP), at(0.0, ZP - R), at(R, ZP)),          # round the pivot
        ("L", at(R, ZP), at(R, ZT)),                            # the outside edge, straight all the way up
        ("A", at(R, ZT), at(0.0, ZT + R), at(-R, ZT)),          # over the top eye
        ("A", at(-R, ZT), at(R * math.cos(a_m), ZT + R * math.sin(a_m)), at(*b)),
        ("A", at(*b), at(c[0] + HOOK_R * math.cos(a_f), c[1] + HOOK_R * math.sin(a_f)), at(0.0, c[1])),   # the hollow
        ("L", at(0.0, c[1]), at(0.0, ZT - NECK_Z)),             # the neck: half width
        ("L", at(0.0, ZT - NECK_Z), at(-R, ZM)),                # the taper, out to full width at the middle hole
        ("L", at(-R, ZM), at(-R, ZP)),
    ]
    return segs


def arm(side):
    nm = "r" if side > 0 else "l"
    px = side * PIVOT_X
    p = Part("arm_" + nm, "Rocker arm, %s" % ("right" if side > 0 else "left"), "steel")
    p.prism("XZ", Y_ARMS[0], outline(side), ARM_T, "Arm", holes=[((px, ZP), EYE), ((px, ZM), PRESS3), ((px, ZT), PRESS3)])
    if side > 0:
        p.write((px + 2.0, Y_ARMS[1], ZP + 20.0), "flat; no supports. Print two: the left arm is this one turned over. "
                "The middle and top pins press into it")
    else:
        p.write(None, copy_of="arm_r")

    # The pivot: a bushing screwed to the foot. Its thin flange keeps the arm off the foot.
    b = Part("bushing_" + nm, "Pivot bushing, %s" % ("right" if side > 0 else "left"), "brass")
    y0 = Y_ARMS[0] - PIN_PROUD
    b.disc("XZ", Y_ARMS[1], (px, ZP), FLANGE_D, FLANGE_T, "Flange")
    b.disc("XZ", y0, (px, ZP), PIN, Y_FOOT[0] - y0, "Bushing")
    b.hole("XZ", y0, (px, ZP), CLR, None, "Screw hole")
    fastener("bushing_" + nm, "arm pivot", "M3 x 20", (px, y0, ZP), (0, -1, 0), washer=False)
    if side > 0:
        b.write((px + 3.5, Y_FOOT[0], ZP), "flange down; no supports. Print two")
    else:
        b.write(None, copy_of="bushing_r")

    pin = Part("pin_top_" + nm, "Top pin, %s" % ("right" if side > 0 else "left"), "steel", hardware=True)
    pin.disc("XZ", Y_ARM - TOP_PIN_L / 2, (px, ZT), 3.0, TOP_PIN_L, "Pin 3 mm rod")
    pin.write(None, "3 mm steel rod, %.1f mm long, pressed into the arm's top hole; the piston rod's eye turns on it" % TOP_PIN_L)


def build():
    arm(1)
    arm(-1)
