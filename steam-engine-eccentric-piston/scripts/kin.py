"""Kinematics of the 2x Imperial Hedin Eccentric-Piston Steam Engine.

Plane coordinates (x, z) are in inches relative to the baseplate top: X right, Z up.
Crankshaft centre C = (0, Z_CRANK = 1.400); axle swings on the 5.000 in radius arc about C.

Main motion:
  Crankshaft turns by theta (deg clockwise from +Z toward +X).
  Two cranks on the crankshaft and two on the piston axle (90 deg apart, each 45 deg to the
  piston's eccentricity) form two 5.000 in parallelograms, so the piston turns 1:1 with the
  crankshaft with its eccentricity leading the front crank by 45 deg: phi = theta + 45 deg.
  The axle A rides the cover slot arc A = C + R (sin a, cos a). The vertical walls of the
  rectangular chamber constrain the piston centre Q_x = 0, giving:
      a = asin(-E sin(phi) / R),   Q = A + E (sin(phi), cos(phi)).
  With E = 0.500 in and R = 5.000 in, alpha spans +-5.74 deg and Q_z spans 5.900..6.900 in,
  staying entirely inside the 4.880..8.000 in chamber with >= 0.020 in vertical clearance.

Valve gear (true Hedin architecture):
  Eccentric (offset 7/32 in = 0.21875 in, set at ECC_LEAD = 190 deg ahead of the front crank)
  drives a flat straight eccentric strap (3.320 in) through the right frame plate's vertical
  slot to the right end (R) of the lever pair (21).
  A hanging fulcrum link (20, 0.640 in) suspends the lever's middle pivot (M) from the valve
  bracket pivot B = (2.430, B_z). The lever's left end (S, 0.750 in from M) pins directly to
  the spool valve's clevis eye on X = SPOOL_X = 1.750 in, sliding vertically in the valve block.
  The bracket's +-0.060 in adjustment slot sets B_z so the spool's travel centres on the ports.
"""
import math

import layout as g

R = float(g.ROD_L)               # 5.000 in
E = float(g.PISTON_E)            # 0.500 in
THROW = float(g.THROW)           # 0.750 in
ECC_OFF = float(g.ECC_OFF)       # 0.21875 in (7/32 in)
ECC_LEAD = float(g.ECC_LEAD)     # 190.0 deg
STRAP_L = float(g.STRAP_L)       # 3.320 in
LINK_L = float(g.LINK_L)         # 0.640 in
ARM_SPOOL = float(g.LEVER_ARM_SPOOL)   # 0.750 in (M -> S)
ARM_STRAP = float(g.LEVER_ARM_STRAP)   # 0.620 in (M -> R)
LEVER_SPAN = float(g.LEVER_SPAN)       # 1.180 in (S -> R)
LEVER_ANG = math.acos((ARM_SPOOL ** 2 + ARM_STRAP ** 2 - LEVER_SPAN ** 2) / (2.0 * ARM_SPOOL * ARM_STRAP))

C = (0.0, float(g.Z_CRANK))
SPOOL_X = float(g.SPOOL_X)
PORT_Z = [float(g.VALVE_PORT_UP), float(g.VALVE_PORT_DN)]
INTAKE_Z = float(g.VALVE_PORT_IN)
PORT_R = float(g.VALVE_CYL_PORT_D) / 2.0

# Target top-of-spool midpoint for balanced upper/lower admission across the two lands
# (upper land 0.000..0.240, middle land 0.860..1.120 below top; target mid top = 7.120)
SPOOL_TOP_MID_TARGET = INTAKE_Z + 0.540   # 7.120


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def norm(a):
    return math.hypot(a[0], a[1])


def dir_deg(a):
    """Unit vector at a degrees clockwise from +Z (up) toward +X."""
    r = math.radians(a)
    return (math.sin(r), math.cos(r))


def _solve_valve_raw(o, b_pt, guess=None):
    """Solve (gamma, beta) so:
      M = B + LINK_L * (cos gamma, sin gamma)
      S = M + ARM_SPOOL * (cos beta, sin beta)  lies on x = SPOOL_X
      R = M + ARM_STRAP * (cos(beta + LEVER_ANG), sin(beta + LEVER_ANG))  has |R - o| = STRAP_L.
    Returns (gamma, beta, M, S, R, residual)."""
    gamma, beta = (-math.pi / 2.0 + 0.08, math.pi - 0.2) if guess is None else guess

    def res(ga, be):
        mx = b_pt[0] + LINK_L * math.cos(ga)
        mz = b_pt[1] + LINK_L * math.sin(ga)
        sx = mx + ARM_SPOOL * math.cos(be)
        rx = mx + ARM_STRAP * math.cos(be + LEVER_ANG)
        rz = mz + ARM_STRAP * math.sin(be + LEVER_ANG)
        return (sx - SPOOL_X, math.hypot(rx - o[0], rz - o[1]) - STRAP_L)

    for _ in range(60):
        f0 = res(gamma, beta)
        if abs(f0[0]) + abs(f0[1]) < 1e-12:
            break
        h = 1e-6
        fg = res(gamma + h, beta)
        fb = res(gamma, beta + h)
        j11, j21 = (fg[0] - f0[0]) / h, (fg[1] - f0[1]) / h
        j12, j22 = (fb[0] - f0[0]) / h, (fb[1] - f0[1]) / h
        det = j11 * j22 - j12 * j21
        if det == 0.0:
            break
        gamma -= (f0[0] * j22 - f0[1] * j12) / det
        beta -= (j11 * f0[1] - j21 * f0[0]) / det

    mx = b_pt[0] + LINK_L * math.cos(gamma)
    mz = b_pt[1] + LINK_L * math.sin(gamma)
    sz = mz + ARM_SPOOL * math.sin(beta)
    rx = mx + ARM_STRAP * math.cos(beta + LEVER_ANG)
    rz = mz + ARM_STRAP * math.sin(beta + LEVER_ANG)
    return gamma, beta, (mx, mz), (SPOOL_X, sz), (rx, rz), res(gamma, beta)


# Solve bracket pivot Z (inside Hedin's +-0.060 in slot) so spool travel centres on SPOOL_TOP_MID_TARGET.
_bz = float(g.BRACKET_PIVOT_Z_NOM)
_off = 0.0
for _ in range(12):
    _b_pt = (float(g.BRACKET_PIVOT_X), _bz)
    _guess = None
    _szs = []
    for _th in range(0, 360, 5):
        _o = add(C, mul(dir_deg(_th + ECC_LEAD), ECC_OFF))
        _ga, _be, _m, _s, _r, _res = _solve_valve_raw(_o, _b_pt, _guess)
        _guess = (_ga, _be)
        _szs.append(_s[1])
    _mid_top = 0.5 * (min(_szs) + max(_szs)) + float(g.SPOOL_TOTAL_L)
    _off = _mid_top - SPOOL_TOP_MID_TARGET
    if abs(_off) < 1e-5:
        break
    _bz -= _off

BRACKET_PIVOT = (float(g.BRACKET_PIVOT_X), _bz)
g._set_bracket_pivot(BRACKET_PIVOT)
SPOOL_EYE_MID = 0.5 * (min(_szs) + max(_szs))
TRAVEL_CENTRE_OFF = _off


def spool_lands(eye_z):
    """(upper_land, middle_land) Z intervals when spool clevis eye hole is at eye_z."""
    top = eye_z + float(g.SPOOL_TOTAL_L)
    l1 = (top - g.SPOOL_LAND1[1], top - g.SPOOL_LAND1[0])
    l2 = (top - g.SPOOL_LAND2[1], top - g.SPOOL_LAND2[0])
    return l1, l2


def cyl_port_state(eye_z, port_z):
    """State of a cylinder port ('intake', 'exhaust', or 'closed') at spool eye height eye_z."""
    l1, l2 = spool_lands(eye_z)
    lo, hi = port_z - PORT_R, port_z + PORT_R
    intake_w = max(0.0, min(hi, l1[0]) - max(lo, l2[1]))
    exhaust_w = max(0.0, hi - max(lo, l1[1])) + max(0.0, min(hi, l2[0]) - lo)
    if intake_w > 0.005 and intake_w >= exhaust_w:
        return "intake"
    if exhaust_w > 0.005:
        return "exhaust"
    return "closed"


def solve(theta, guess=None):
    """Whole engine pose at crank angle theta (deg clockwise from +Z toward +X)."""
    phi = theta + float(g.PHI0)
    a = math.asin(-E * math.sin(math.radians(phi)) / R)
    ax = add(C, mul(dir_deg(math.degrees(a)), R))
    q = add(ax, mul(dir_deg(phi), E))
    pins = {}
    for k, ang in enumerate((theta, theta + 90.0)):
        pins["shaft%d" % (k + 1)] = add(C, mul(dir_deg(ang), THROW))
        pins["axle%d" % (k + 1)] = add(ax, mul(dir_deg(ang), THROW))
    rods = [norm(sub(pins["axle%d" % (k + 1)], pins["shaft%d" % (k + 1)])) for k in (0, 1)]

    o = add(C, mul(dir_deg(theta + ECC_LEAD), ECC_OFF))
    gamma, beta, m_pt, s_pt, r_pt, vres = _solve_valve_raw(o, BRACKET_PIVOT, guess)
    strap_ang = math.degrees(math.atan2(r_pt[1] - o[1], r_pt[0] - o[0]))
    return {
        "theta": theta,
        "phi": phi,
        "alpha": math.degrees(a),
        "axle": ax,
        "piston": q,
        "pins": pins,
        "rods": rods,
        "ecc_hub": o,
        "link_gamma": math.degrees(gamma),
        "lever_beta": math.degrees(beta),
        "lever_m": m_pt,
        "spool_eye": s_pt,
        "spool_z": s_pt[1],
        "spool_dz": s_pt[1] - SPOOL_EYE_MID,
        "lever_r": r_pt,
        "strap_ang": strap_ang,
        "valve_res": vres,
        "cyl_ports": [cyl_port_state(s_pt[1], z) for z in PORT_Z],
    }


def cycle(step=5):
    out, guess = [], None
    for theta in range(0, 360, step):
        s = solve(theta, guess)
        guess = (math.radians(s["link_gamma"]), math.radians(s["lever_beta"]))
        out.append(s)
    return out


if __name__ == "__main__":
    print("Bracket pivot B = (%.4f, %.4f) in (nominal %.4f, slot shift %+.4f)"
          % (BRACKET_PIVOT[0], BRACKET_PIVOT[1], g.BRACKET_PIVOT_Z_NOM,
             BRACKET_PIVOT[1] - g.BRACKET_PIVOT_Z_NOM))
    c = cycle(5)
    alphas = [s["alpha"] for s in c]
    qz = [s["piston"][1] for s in c]
    qx = [s["piston"][0] for s in c]
    dzs = [s["spool_dz"] for s in c]
    rods = [r for s in c for r in s["rods"]]
    print("Axle angle %+.2f..%+.2f deg; piston centre x %+.4f..%+.4f" % (min(alphas), max(alphas), min(qx), max(qx)))
    print("Piston Z %.3f..%.3f (spans %.3f..%.3f inside chamber 4.880..8.000)"
          % (min(qz), max(qz), min(qz) - 1.0, max(qz) + 1.0))
    print("Rod lengths %.4f..%.4f (want %.4f)" % (min(rods), max(rods), R))
    print("Spool travel %+.3f..%+.3f in (span %.3f in, centre off %+.5f in); max valve res %.2e in"
          % (min(dzs), max(dzs), max(dzs) - min(dzs), TRAVEL_CENTRE_OFF,
             max(max(abs(v) for v in s["valve_res"]) for s in c)))

    def ranges(thetas):
        if not thetas:
            return []
        out, start, prev = [], thetas[0], thetas[0]
        for t in thetas[1:]:
            if t == prev + 5:
                prev = t
            else:
                out.append((start, prev))
                start = prev = t
        out.append((start, prev))
        return out

    for k, name in enumerate(("Upper (down-stroke 315..135)", "Lower (up-stroke 135..315)")):
        states = {}
        for s in c:
            states.setdefault(s["cyl_ports"][k], []).append(s["theta"])
        print("  Port %d %s: %s" % (k + 1, name,
              ", ".join("%s %s" % (st, ["%d-%d" % r for r in ranges(ts)]) for st, ts in states.items())))
    both_in = [s["theta"] for s in c if s["cyl_ports"] == ["intake", "intake"]]
    print("  Both ports to intake at theta: %s" % both_in)
