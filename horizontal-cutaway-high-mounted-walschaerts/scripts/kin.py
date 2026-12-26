"""High-mounted Walschaerts reversing gear kinematics (Option A).

Coordinates are in the engine's XZ plane relative to the crankshaft axis (0, 0):
  +X toward the crank, -X toward the cylinder, +Z up.

Geometry highlights (vs. the low-mounted Eisco layout):
  - Expansion link trunnion T sits on the valve centerline (Z = +38 mm) directly on the frame.
  - Curved slot radius RHO = 50 mm equals the radius rod length, so mid-gear gives exact zero travel.
  - Generous slot travel U_MAX = +/- 10.5 mm reduces radius-rod max obliquity from 36.9 deg to 12.5 deg.
  - Link tail is set back by TAIL_OFF = -15 deg (perpendicular to the eccentric rod at mid-gear)
    and return-crank lead ECC_LEAD = 90 - rod_inclination (~73.5 deg), eliminating angularity
    asymmetry and putting Ahead / Astern valve phase dead-on at +90 deg / -90 deg.
  - Front-mounted reversing lever pivots directly on the upper frame at W = (-94, 60) with an
    integral lifting arm (ARM_L = 22 mm) and vertical lifting hanger (HANG = 22 mm) to the radius rod.
"""
import math

# Main slider-crank
R = 17.0                 # crank radius (34 mm piston stroke)
L = 85.0                 # connecting rod length (L/R = 5.0; compact base fits straight on A1 bed)
ROD = 75.0               # piston rod length, wrist pin to piston center (piston mid at X = -160)

# High-mounted Walschaerts link & eccentric
K_Z = 38.0               # valve spindle height above crankshaft axis (world Z = ZA + 38 = 108)
T = (-58.0, 38.0)        # expansion link trunnion on the frame
RHO = 50.0               # radius rod length == slot radius of curvature
K_X0 = T[0] - RHO        # -108.0: valve knuckle neutral X (mid-travel)
U_MAX = 10.5             # full-gear die position along the slot (+/- mm)
E_R = 5.2                # return crank radius (~5.8 mm total valve stroke)
TAIL = 20.0              # trunnion T to eccentric-rod tail pin
TAIL_OFF = -15.0         # deg from straight down (-90 deg), set perpendicular to eccentric rod

TAIL_ANG0 = math.radians(-90.0 + TAIL_OFF)
TAIL0 = (T[0] + TAIL * math.cos(TAIL_ANG0), T[1] + TAIL * math.sin(TAIL_ANG0))
LE = math.hypot(TAIL0[0], TAIL0[1])                         # eccentric rod length (~65.88 mm)
ROD_INC = math.degrees(math.atan2(TAIL0[1], -TAIL0[0]))     # inclination of eccentric rod (~16.47 deg)
ECC_LEAD = 90.0 - ROD_INC                                   # return crank phase lead (~73.53 deg)

# Direct front-mounted reversing lever & lifting hanger
G_FRAC = 0.62            # lifting point G along radius rod from K toward D (X_G0 = -77.0 -> 5+ mm clear of link!)
W = (-94.0, 60.0)        # reversing lever pivot on the upper frame
ARM_L = 17.0             # integral lifting arm length (W to A, X_A0 = -77.0)
HANG = 22.0              # lifting link length (A to G)


def crank_pos(phi_deg):
    a = math.radians(phi_deg)
    return (R * math.cos(a), R * math.sin(a))


def wrist_x(phi_deg):
    cx, cz = crank_pos(phi_deg)
    return cx - math.sqrt(L * L - cz * cz)


def ecc_pos(phi_deg):
    a = math.radians(phi_deg + ECC_LEAD)
    return (E_R * math.cos(a), E_R * math.sin(a))


def link_alpha(phi_deg):
    """Link rock angle alpha (radians, +CCW), tail pin, and eccentric pin."""
    ex, ez = ecc_pos(phi_deg)
    dx, dz = ex - T[0], ez - T[1]
    d = math.hypot(dx, dz)
    a = (TAIL * TAIL - LE * LE + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, TAIL * TAIL - a * a))
    px, pz = T[0] + a * dx / d, T[1] + a * dz / d
    c1 = (px + h * (-dz) / d, pz + h * dx / d)
    c2 = (px - h * (-dz) / d, pz - h * dx / d)
    tail = c1 if c1[1] < c2[1] else c2
    ang = math.atan2(tail[1] - T[1], tail[0] - T[0])
    alpha = (ang - TAIL_ANG0 + math.pi) % (2.0 * math.pi) - math.pi
    return alpha, tail, (ex, ez)


def slot_local(u):
    """Point on the curved slot centerline in link-local coords (origin T, alpha = 0)."""
    p = u / RHO
    return (RHO * (math.cos(p) - 1.0), RHO * math.sin(p))


def lever_for_die(u_target):
    """Reversing-lever arm angle (deg from +X at W) that places die at u_target when alpha = 0."""
    lx, lz = slot_local(u_target)
    dx, dz = T[0] + lx, T[1] + lz
    gx = K_X0 + G_FRAC * (dx - K_X0)
    gz = K_Z + G_FRAC * (dz - K_Z)
    ddx, ddz = gx - W[0], gz - W[1]
    d = math.hypot(ddx, ddz)
    a = (ARM_L * ARM_L - HANG * HANG + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, ARM_L * ARM_L - a * a))
    px, pz = W[0] + a * ddx / d, W[1] + a * ddz / d
    c1 = (px + h * (-ddz) / d, pz + h * ddx / d)
    c2 = (px - h * (-ddz) / d, pz - h * ddx / d)
    A = c1 if c1[1] > c2[1] else c2
    return math.degrees(math.atan2(A[1] - W[1], A[0] - W[0]))


LEVER_MID = lever_for_die(0.0)


def solve(phi_deg, lever_deg, guess=None):
    """Solve all joint centers in engine XZ coords for crank angle phi_deg and lever arm angle lever_deg."""
    crank = crank_pos(phi_deg)
    wrist = (wrist_x(phi_deg), 0.0)
    alpha, tail, ecc = link_alpha(phi_deg)
    ca, sa = math.cos(alpha), math.sin(alpha)
    la = math.radians(lever_deg)
    A = (W[0] + ARM_L * math.cos(la), W[1] + ARM_L * math.sin(la))

    def eval_u(u):
        lx, lz = slot_local(u)
        dx = T[0] + ca * lx - sa * lz
        dz = T[1] + sa * lx + ca * lz
        kx = dx - math.sqrt(max(0.0, RHO * RHO - (dz - K_Z) ** 2))
        kz = K_Z
        gx = kx + G_FRAC * (dx - kx)
        gz = kz + G_FRAC * (dz - kz)
        return math.hypot(gx - A[0], gz - A[1]) - HANG, (dx, dz), (kx, kz), (gx, gz)

    if guess is None:
        # Linear estimate from lever angle relative to mid-gear
        u = U_MAX * (lever_deg - LEVER_MID) / max(1e-6, abs(lever_for_die(U_MAX) - LEVER_MID))
    else:
        u = guess

    for _ in range(30):
        e, D, K, G = eval_u(u)
        if abs(e) < 1e-10:
            break
        e2, _, _, _ = eval_u(u + 1e-5)
        u -= e / ((e2 - e) / 1e-5)
    _, D, K, G = eval_u(u)

    # Center of curvature of the curved slot in world-relative XZ coords (for the SolidCraft revolute joint)
    sc_x = T[0] - ca * RHO
    sc_z = T[1] - sa * RHO

    return {
        "crank": crank,
        "wrist": wrist,
        "ecc": ecc,
        "tail": tail,
        "alpha": alpha,
        "D": D,
        "K": K,
        "G": G,
        "A": A,
        "u": u,
        "xv": K[0] - K_X0,
        "slot_c": (sc_x, sc_z),
        "guess": u,
    }


if __name__ == "__main__":
    tf, tr = lever_for_die(U_MAX), lever_for_die(-U_MAX)
    print(f"T={T}, K_X0={K_X0}, LE={LE:.3f}, ECC_LEAD={ECC_LEAD:.2f} deg, W={W}")
    print(f"Lever angles: Ahead={tf:+.2f}, Mid={LEVER_MID:+.2f}, Astern={tr:+.2f} deg")
    for label, th in (("Ahead", tf), ("Mid", LEVER_MID), ("Astern", tr)):
        g = None
        us, xvs, angs = [], [], []
        a1 = b1 = 0.0
        for deg in range(0, 360, 5):
            s = solve(deg, th, g)
            g = s["guess"]
            us.append(s["u"])
            xvs.append(s["xv"])
            angs.append(abs(math.degrees(math.atan2(s["D"][1] - s["K"][1], s["D"][0] - s["K"][0]))))
            tr_r = math.radians(deg)
            a1 += s["xv"] * math.cos(tr_r)
            b1 += s["xv"] * math.sin(tr_r)
        amp = math.hypot(a1, b1) * 2 / 72
        ph = math.degrees(math.atan2(b1, a1)) if amp > 0.05 else 0.0
        print(f"  {label:6s}: xv=[{min(xvs):+.2f}, {max(xvs):+.2f}] (stk={max(xvs)-min(xvs):.2f}) "
              f"u=[{min(us):+.2f}, {max(us):+.2f}] (slip={max(us)-min(us):.2f}) "
              f"max_ang={max(angs):.1f} deg  phase={ph:+.2f} deg")
