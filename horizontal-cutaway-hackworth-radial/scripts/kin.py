"""Hackworth Radial Valve Gear kinematics (Option B — John Wesley Hackworth, 1859).

Coordinates are in the engine's XZ plane relative to the crankshaft axis (0, 0):
  +X toward the crank, -X toward the cylinder, +Z up.

Geometry highlights (only 5 valve-gear parts total, ZERO lifting chain, ZERO curved slot!):
  - Eccentric pin E rotates IN-PHASE (0 deg offset!) with the main crank pin at radius E_R = 6.2 mm,
    carried by a sleek 10.8 mm stub return-crank arm on the main crank pin.
  - A straight slotted guide (which IS the reversing lever itself!) pivots directly on the crown
    of the cast-iron portal arch at P = (0, +39.5) — right above the crankshaft centerline.
  - Tilting the straight guide to +24.5 deg (Ahead), 0 deg vertical (Mid/Stop), or -24.5 deg
    (Astern) converts the eccentric rod's vertical oscillation directly into +/-2.9 mm horizontal
    valve travel at exact +90 deg / 0 / -90 deg phase!
  - A dead-straight 108 mm horizontal valve rod runs from the brass slide block S directly to the
    valve knuckle K at <= 4.0 deg max angle (10.7x less side thrust than v2's 36.9 deg!).
"""
import math

# Main slider-crank (identical to Option A so cylinder, piston, crosshead, conrod & flywheel share!)
R = 17.0                 # crank radius (34 mm piston stroke)
L = 85.0                 # connecting rod length (L/R = 5.0; compact base fits straight on A1 bed)
ROD = 75.0               # piston rod length, wrist pin to piston center (piston mid at X = -160)

# Hackworth radial valve gear
K_Z = 38.0               # valve spindle height above crankshaft axis (world Z = ZA + 38 = 108)
P = (0.0, 39.5)          # tilting straight-guide trunnion pivot directly above crankshaft!
K_X0 = -108.0            # valve knuckle neutral X (identical to Option A -> 62 mm valve spindle!)
L_V = abs(P[0] - K_X0)   # 108.0 mm straight horizontal valve rod
E_R = 6.2                # eccentric pin radius (0 deg in-phase with crank pin!)
L_E = P[1]               # 39.5 mm vertical eccentric rod (centers slide block at P when crank horizontal)
BETA_MAX = 24.5          # full-gear guide tilt from vertical (+24.5 deg Ahead, 0 deg Mid, -24.5 deg Astern)


def crank_pos(phi_deg):
    a = math.radians(phi_deg)
    return (R * math.cos(a), R * math.sin(a))


def wrist_x(phi_deg):
    cx, cz = crank_pos(phi_deg)
    return cx - math.sqrt(L * L - cz * cz)


def ecc_pos(phi_deg):
    a = math.radians(phi_deg)
    return (E_R * math.cos(a), E_R * math.sin(a))


def solve(phi_deg, beta_deg, guess=None):
    """Solve all joint centers in engine XZ coords for crank angle phi_deg and guide tilt beta_deg.

    Sign convention for beta_deg:
      +beta_deg tilts the TOP of the straight slot toward +X (right, CW from front),
      so as the eccentric rises (+Z at phi=+90), the slide block moves +X -> xv ≈ +A sin(phi) (Ahead!).
      0 deg is dead vertical (Mid / Stop).
      -beta_deg tilts the TOP toward -X (CCW from front) -> xv ≈ -A sin(phi) (Astern!).
    """
    crank = crank_pos(phi_deg)
    wrist = (wrist_x(phi_deg), 0.0)
    ecc = ecc_pos(phi_deg)

    b = math.radians(beta_deg)
    ux, uz = math.sin(b), math.cos(b)      # unit vector UP along the straight guide slot
    dx, dz = P[0] - ecc[0], P[1] - ecc[1]
    B = dx * ux + dz * uz
    C = dx * dx + dz * dz - L_E * L_E
    s = -B + math.sqrt(max(0.0, B * B - C))
    S = (P[0] + s * ux, P[1] + s * uz)

    kx = S[0] - math.sqrt(max(0.0, L_V * L_V - (S[1] - K_Z) ** 2))
    K = (kx, K_Z)

    return {
        "crank": crank,
        "wrist": wrist,
        "ecc": ecc,
        "S": S,
        "K": K,
        "s": s,
        "u": s,                            # alias for verify.py table compatibility
        "beta": beta_deg,
        "slot_dir": (ux, uz),
        "xv": K[0] - K_X0,
        "guess": s,
    }


if __name__ == "__main__":
    print(f"P={P}, K_X0={K_X0}, E_R={E_R}, L_E={L_E}, L_V={L_V}, BETA_MAX=+/-{BETA_MAX} deg")
    for label, bdeg in (("Ahead", BETA_MAX), ("Mid", 0.0), ("Astern", -BETA_MAX)):
        ss, xvs, v_angs, er_angs = [], [], [], []
        a1 = b1 = 0.0
        for deg in range(0, 360, 5):
            st = solve(deg, bdeg)
            ss.append(st["s"])
            xvs.append(st["xv"])
            v_angs.append(abs(math.degrees(math.atan2(st["S"][1] - st["K"][1], st["S"][0] - st["K"][0]))))
            rx = (st["S"][0] - st["ecc"][0]) / L_E
            rz = (st["S"][1] - st["ecc"][1]) / L_E
            ux, uz = st["slot_dir"]
            er_angs.append(math.degrees(math.acos(min(1.0, abs(rx * ux + rz * uz)))))
            ar = math.radians(deg)
            a1 += st["xv"] * math.cos(ar)
            b1 += st["xv"] * math.sin(ar)
        amp = math.hypot(a1, b1) * 2 / 72
        ph = math.degrees(math.atan2(b1, a1)) if amp > 0.05 else 0.0
        print(f"  {label:6s}: xv=[{min(xvs):+.2f}, {max(xvs):+.2f}] (stk={max(xvs)-min(xvs):.2f}) "
              f"s=[{min(ss):+.2f}, {max(ss):+.2f}] v_ang={max(v_angs):.1f} deg "
              f"rod_slot={max(er_angs):.1f} deg  phase={ph:+.2f} deg")
