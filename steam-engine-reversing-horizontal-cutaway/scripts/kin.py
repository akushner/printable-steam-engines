"""Kinematics of the engine: slider-crank + link-motion reversing valve gear.

Plane coordinates (x, z) are relative to the crankshaft axis: x toward the
crank end (+) / cylinder (-), z up. Pure standard library.

Gear: a return crank on the crank pin carries a
small eccentric pin; the eccentric rod rocks an expansion link about a
fixed trunnion; a die on the radius rod rides in the link's curved slot;
the radius rod drives the valve spindle. A hand lever, reach rod, bell
crank and lifting link raise or lower the die: above the trunnion the
engine runs one way, below it the other, and at the trunnion the valve
stands still.
"""
import math

# ---------------------------------------------------------------- main motion
R = 17.0          # crank radius (stroke 34)
L = 110.0         # connecting rod, centre to centre
ROD = 82.0        # wrist pin to piston centre

# ---------------------------------------------------------------- valve gear
E_R = 5.0         # eccentric (return crank pin) radius about the shaft
E_LEAD = 97.3     # eccentric pin angle ahead of the crank pin, deg (90 plus the eccentric rod's 7.3 deg droop)

K_Z = 37.0        # valve spindle height above the shaft axis
K_X0 = -137.0     # valve pin K at mid travel
S0 = (-80.0, 3.0) # middle of the link slot = the trunnion, link upright
TRUN_OFF = 0.0    # trunnion offset behind the slot (0: on the slot centre-line)
TAIL = 13.3       # trunnion to eccentric-rod pin on the link
TAIL_ANG = -77.0  # direction of that arm from the trunnion, deg (link upright)
U_MAX = 6.0       # die travel along the slot, either side of the middle

G_FRAC = 20.0     # lifting-link pin on the radius rod, mm from the die
HANG = 23.5       # lifting link, pin to pin
HANG_LEAN = 15.0  # its lean at mid gear, deg from vertical (+: top toward the crank)
W = (-71.0, 25.0) # weigh shaft (bell crank pivot)
RP = 14.0         # bell crank rear arm (reach rod pin), straight up at mid gear
H = (18.0, 2.0)   # hand lever pivot
RQ = 14.0         # lever pivot to reach rod pin
LEVER_MID = 75.0  # lever angle from +x at mid gear, deg


def rot(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def norm(a):
    return math.hypot(a[0], a[1])


def unit(a):
    n = norm(a)
    return (a[0] / n, a[1] / n)


# ---- derived fixed geometry -------------------------------------------------
K0 = (K_X0, K_Z)
RHO = norm(sub(K0, S0))                 # radius rod length = slot radius
RHAT = unit(sub(K0, S0))                # along the rod, die -> valve pin
THAT = (-RHAT[1], RHAT[0])              # along the slot ...
if THAT[1] < 0:
    THAT = (-THAT[0], -THAT[1])         # ... pointing up
T = sub(S0, mul(RHAT, TRUN_OFF))        # trunnion
TAIL0 = mul((math.cos(math.radians(TAIL_ANG)), math.sin(math.radians(TAIL_ANG))), TAIL)
TAILW0 = add(T, TAIL0)                  # tail pin, link upright
L_ECC = norm(TAILW0)                    # eccentric rod: tail pin to shaft axis


def crank_pin(phi):
    a = math.radians(phi)
    return (R * math.cos(a), R * math.sin(a))


def wrist_x(phi):
    a = math.radians(phi)
    return R * math.cos(a) - math.sqrt(L * L - (R * math.sin(a)) ** 2)


def ecc_pin(phi):
    a = math.radians(phi + E_LEAD)
    return (E_R * math.cos(a), E_R * math.sin(a))


def link_angle(phi, guess=0.0):
    """Link rotation (rad) from upright so the tail pin is L_ECC from the eccentric."""
    e = ecc_pin(phi)

    def f(lam):
        return norm(sub(add(T, rot(TAIL0, lam)), e)) - L_ECC

    lam = guess
    for _ in range(60):
        d = (f(lam + 1e-6) - f(lam - 1e-6)) / 2e-6
        step = f(lam) / d
        lam -= step
        if abs(step) < 1e-12:
            break
    return lam


def slot_point(u, lam):
    """World position of the slot centreline at arc distance u from its middle."""
    a = u / RHO
    # the slot is an arc of radius RHO about K0 (link upright)
    p = add(K0, rot(sub(S0, K0), -a if THAT_SIGN > 0 else a))
    return add(T, rot(sub(p, T), lam))


# sign so that +u moves along +THAT
_p = add(K0, rot(sub(S0, K0), -1e-3))
THAT_SIGN = 1.0 if (sub(_p, S0)[0] * THAT[0] + sub(_p, S0)[1] * THAT[1]) > 0 else -1.0


def slot_centre(lam):
    return add(T, rot(sub(K0, T), lam))


def lever_points(theta):
    """Reach-rod pin Q on the hand lever at lever angle theta (deg from +x)."""
    a = math.radians(theta)
    return add(H, (RQ * math.cos(a), RQ * math.sin(a)))


def gear_setup():
    """Fixed lengths chosen at mid gear: lifting arm, reach rod, bell crank angles."""
    g_mid = add(S0, mul(RHAT, G_FRAC))
    le = math.radians(HANG_LEAN)
    a_mid = add(g_mid, (HANG * math.sin(le), HANG * math.cos(le)))
    ra = norm(sub(a_mid, W))
    alpha0 = math.atan2(a_mid[1] - W[1], a_mid[0] - W[0])
    if alpha0 < 0:
        alpha0 += 2 * math.pi
    beta = math.radians(90.0) - alpha0            # rear arm straight up at mid gear
    p_mid = add(W, (RP * math.cos(alpha0 + beta), RP * math.sin(alpha0 + beta)))
    q_mid = lever_points(LEVER_MID)
    reach = norm(sub(p_mid, q_mid))
    return {"alpha0": alpha0, "beta": beta, "hang": HANG, "reach": reach, "ra": ra,
            "a_mid": a_mid, "g_mid": g_mid, "p_mid": p_mid, "q_mid": q_mid}


SETUP = gear_setup()


def bell_crank(theta):
    """Lifting arm angle alpha (rad) for lever angle theta (deg)."""
    q = lever_points(theta)

    def f(al):
        p = add(W, (RP * math.cos(al + SETUP["beta"]), RP * math.sin(al + SETUP["beta"])))
        return norm(sub(p, q)) - SETUP["reach"]

    al = SETUP["alpha0"]
    for _ in range(60):
        d = (f(al + 1e-6) - f(al - 1e-6)) / 2e-6
        step = f(al) / d
        al -= step
        if abs(step) < 1e-12:
            break
    return al


def solve(phi, theta, guess=None):
    """Whole gear at crank angle phi (deg) and lever angle theta (deg).

    Unknowns: valve pin x and the rod direction psi (K -> die).
    Conditions: the die lies on the slot arc; the lifting pin is one
    lifting-link length from the lifting arm's end.
    """
    lam = link_angle(phi)
    cs = slot_centre(lam)
    al = bell_crank(theta)
    a = add(W, (SETUP['ra'] * math.cos(al), SETUP['ra'] * math.sin(al)))
    p = add(W, (RP * math.cos(al + SETUP["beta"]), RP * math.sin(al + SETUP["beta"])))
    hang = SETUP["hang"]

    def res(xk, psi):
        k = (xk, K_Z)
        d = add(k, (RHO * math.cos(psi), RHO * math.sin(psi)))
        g = add(k, ((RHO - G_FRAC) * math.cos(psi), (RHO - G_FRAC) * math.sin(psi)))
        return (norm(sub(d, cs)) - RHO, norm(sub(g, a)) - hang)

    if guess is None:
        psi0 = math.atan2(S0[1] - K_Z, S0[0] - K_X0)
        guess = (K_X0, psi0)
    xk, psi = guess
    for _ in range(80):
        f0 = res(xk, psi)
        h = 1e-6
        fx = res(xk + h, psi)
        fp = res(xk, psi + h)
        j11, j21 = (fx[0] - f0[0]) / h, (fx[1] - f0[1]) / h
        j12, j22 = (fp[0] - f0[0]) / h, (fp[1] - f0[1]) / h
        det = j11 * j22 - j12 * j21
        dx = (f0[0] * j22 - f0[1] * j12) / det
        dp = (j11 * f0[1] - j21 * f0[0]) / det
        xk -= dx
        psi -= dp
        if abs(dx) + abs(dp) < 1e-12:
            break
    k = (xk, K_Z)
    d = add(k, (RHO * math.cos(psi), RHO * math.sin(psi)))
    g = add(k, ((RHO - G_FRAC) * math.cos(psi), (RHO - G_FRAC) * math.sin(psi)))
    # die position along the slot (signed arc from the slot middle, link frame)
    dl = add(T, rot(sub(d, T), -lam))
    ang = math.atan2(dl[1] - K0[1], dl[0] - K0[0]) - math.atan2(S0[1] - K0[1], S0[0] - K0[0])
    u = -ang * RHO * THAT_SIGN
    return {"phi": phi, "theta": theta, "lam": lam, "alpha": al,
            "crank": crank_pin(phi), "wrist": (wrist_x(phi), 0.0), "ecc": ecc_pin(phi),
            "tail": add(T, rot(TAIL0, lam)), "slot_c": cs,
            "K": k, "D": d, "G": g, "A": a, "P": p, "Q": lever_points(theta),
            "psi": psi, "u": u, "xv": xk - K_X0, "guess": (xk, psi)}


def lever_for_die(u_target):
    """Lever angle (deg) that puts the die at u_target with the link upright."""
    sign = 1.0 if solve_upright(LEVER_MID + 1.0)["u"] > solve_upright(LEVER_MID)["u"] else -1.0
    step = 0.25 * sign * (1.0 if u_target > 0 else -1.0)
    th, prev = LEVER_MID, solve_upright(LEVER_MID)["u"] - u_target
    for _ in range(400):
        cur = solve_upright(th + step)["u"] - u_target
        if (cur > 0) != (prev > 0):
            lo, hi, flo = th, th + step, prev
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                fm = solve_upright(mid)["u"] - u_target
                if (fm > 0) == (flo > 0):
                    lo, flo = mid, fm
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        th, prev = th + step, cur
    raise ValueError("lever cannot reach die position %.2f" % u_target)


def solve_upright(theta):
    """Gear with the link held upright (lam = 0): used to set the lever stops."""
    al = bell_crank(theta)
    a = add(W, (SETUP['ra'] * math.cos(al), SETUP['ra'] * math.sin(al)))
    hang = SETUP["hang"]

    def res(xk, psi):
        k = (xk, K_Z)
        d = add(k, (RHO * math.cos(psi), RHO * math.sin(psi)))
        g = add(k, ((RHO - G_FRAC) * math.cos(psi), (RHO - G_FRAC) * math.sin(psi)))
        return (norm(sub(d, K0)) - RHO, norm(sub(g, a)) - hang)

    psi = math.atan2(S0[1] - K_Z, S0[0] - K_X0)
    xk = K_X0
    for _ in range(80):
        f0 = res(xk, psi)
        h = 1e-6
        fx = res(xk + h, psi)
        fp = res(xk, psi + h)
        j11, j21 = (fx[0] - f0[0]) / h, (fx[1] - f0[1]) / h
        j12, j22 = (fp[0] - f0[0]) / h, (fp[1] - f0[1]) / h
        det = j11 * j22 - j12 * j21
        dx = (f0[0] * j22 - f0[1] * j12) / det
        dp = (j11 * f0[1] - j21 * f0[0]) / det
        xk -= dx
        psi -= dp
        if abs(dx) + abs(dp) < 1e-12:
            break
    d = add((xk, K_Z), (RHO * math.cos(psi), RHO * math.sin(psi)))
    ang = math.atan2(d[1] - K0[1], d[0] - K0[0]) - math.atan2(S0[1] - K0[1], S0[0] - K0[0])
    return {"u": -ang * RHO * THAT_SIGN, "xk": xk, "psi": psi}


def cycle(theta, step=5):
    out, g = [], None
    for phi in range(0, 360, step):
        s = solve(phi, theta, g)
        g = s["guess"]
        out.append(s)
    return out


def harmonic(samples, key="xv"):
    """Mean, amplitude and phase (deg) of the first harmonic of samples[key](phi)."""
    n = len(samples)
    m = sum(s[key] for s in samples) / n
    c = sum((s[key] - m) * math.cos(math.radians(s["phi"])) for s in samples) * 2 / n
    sn = sum((s[key] - m) * math.sin(math.radians(s["phi"])) for s in samples) * 2 / n
    return m, math.hypot(c, sn), math.degrees(math.atan2(sn, c))


if __name__ == "__main__":
    print(f"radius rod / slot radius {RHO:.2f}  trunnion T=({T[0]:.2f},{T[1]:.2f})"
          f"  tail=({TAILW0[0]:.2f},{TAILW0[1]:.2f})  ecc rod {L_ECC:.2f}")
    print(f"lifting link {SETUP['hang']:.2f}  lifting arm {SETUP['ra']:.2f}  reach rod {SETUP['reach']:.2f}"
          f"  A_mid=({SETUP['a_mid'][0]:.1f},{SETUP['a_mid'][1]:.1f})"
          f"  P_mid=({SETUP['p_mid'][0]:.1f},{SETUP['p_mid'][1]:.1f})"
          f"  Q_mid=({SETUP['q_mid'][0]:.1f},{SETUP['q_mid'][1]:.1f})")
    th_f, th_r = lever_for_die(U_MAX), lever_for_die(-U_MAX)
    print(f"lever: die +{U_MAX} at {th_f:.1f} deg, mid {LEVER_MID} deg, die -{U_MAX} at {th_r:.1f} deg")
    # piston displacement first harmonic is cos(phi): x = R cos(phi) + ...
    for name, th in (("die up", th_f), ("mid", LEVER_MID), ("die down", th_r)):
        c = cycle(th, 5)
        m, amp, ph = harmonic(c)
        xs = [s["xv"] for s in c]
        us = [s["u"] for s in c]
        lams = [math.degrees(s["lam"]) for s in c]
        print(f"{name:9s} xv mean {m:+.2f} amp {amp:.2f} phase {ph:+7.1f} deg"
              f"  range {min(xs):+.2f}..{max(xs):+.2f}"
              f"  die u {min(us):+.2f}..{max(us):+.2f}"
              f"  link {min(lams):+.1f}..{max(lams):+.1f} deg")
