"""Modular Watt Flyball Governor kinematics (Drive Option 1: 90-deg twisted 2 mm PU belt;
Valve Option A: Clear-window balanced rotary barrel throttle).

World coordinates match Option A & Option B cutaway engines so the governor bolts directly onto
either engine's universal rear deck (GOV_MOUNT = [(-104, 38), (-76, 38)], ZB = 30), OR bolts onto
any wooden display board via its slotted feet for use with any engine in the repo!
"""
import math

G = 9.81

# World placement (aligned with Option A & B engine datums: ZB=30, ZA=70)
XG = -90.0               # vertical 5 mm brass spindle X (centered on GOV_MOUNT)
YS = 59.0                # vertical spindle Y (behind BASE_Y[1]=47, clear of base skirt at 50.15)
Z_PIVOT = 178.0          # flyball arm pivot height (balls orbit 133..168 -> 100% ABOVE stand, lever & valve!)

# Watt flyball head geometry
PIVOT_R = 11.0           # arm pivot pin radius from spindle axis
ARM = 38.0               # arm pivot to ball center
LINK_AT = 16.0           # link pin along arm from pivot
SLEEVE_R = 10.0          # link pin radius on sliding sleeve
LINK = 22.0              # link pin-to-pin length
BALL_D = 16.0            # 16 mm stainless steel balls (16.7 g steel; ~20.5 g with printed clamp)
HOLDER_R = 10.0          # ball clamp outer radius
REST = 24.0              # arm angle from vertical at rest (deg)
TOP = 56.0               # arm angle from vertical at full speed (deg)

BALL_G, ARM_G, LINK_G, SLEEVE_G = 20.5, 0.9, 0.8, 4.0

# 90-deg twisted 2 mm PU belt drive (from 34 mm PTO pulley on 5 mm crankshaft tail -> 2-step spindle pulley!)
PTO_PITCH = 34.0
SPINDLE_STEPS = (28.0, 42.0)   # lower = 1:1.21 (106..152 RPM engine), upper = 1:0.81 (159..227 RPM engine)

# Lever & balanced rotary barrel throttle 4-bar linkage (in XZ plane behind valve body)
GROOVE_DROP = 24.5       # sleeve groove centerline below sleeve link pins (keeps lever & balls 100% separate!)
XV, ZV = -138.0, 88.0    # balanced rotary barrel valve center (3 mm clear of Ø42 pulley; window faces -Y!)
R_CRANK = 10.0           # barrel rear crank arm radius
C0_ANG_DEG = 32.0        # crank arm angle from +X at rest (0 deg barrel rotation = wide open!)


def arm_point(th_rad, d):
    return PIVOT_R + d * math.sin(th_rad), -d * math.cos(th_rad)


def sleeve_z(th_rad):
    """World Z of sleeve link pins at arm angle th_rad."""
    lr, lz = arm_point(th_rad, LINK_AT)
    return Z_PIVOT + lz - math.sqrt(LINK * LINK - (lr - SLEEVE_R) ** 2)


ZS0 = sleeve_z(math.radians(REST))
ZS1 = sleeve_z(math.radians(TOP))
S_MAX = ZS1 - ZS0                      # 9.60 mm sleeve lift
Z_GROOVE0 = ZS0 - GROOVE_DROP          # 118.20 mm at rest
Z_GROOVE1 = ZS1 - GROOVE_DROP          # 127.80 mm at full speed

LP = (-112.0, Z_GROOVE0 + S_MAX / 2.0) # lever pivot on gov_stand (-112.0, 123.00)
L_FORK = abs(XG - LP[0])               # 22.0 mm (pivot to sleeve pin)
L_OUT = 18.0                           # 18.0 mm (pivot to tie-link pin at X ~ -129.5, straight above C0!)


def _lever_B(th_rad):
    z_g = sleeve_z(th_rad) - GROOVE_DROP
    alpha = math.asin(max(-0.99, min(0.99, (z_g - LP[1]) / L_FORK)))
    bx = LP[0] - L_OUT * math.cos(alpha)
    bz = LP[1] - L_OUT * math.sin(alpha)
    fx = LP[0] + L_FORK * math.cos(alpha)
    fz = z_g
    return alpha, (fx, fz), (bx, bz)


_, _F0, _B0 = _lever_B(math.radians(REST))
_C0 = (XV + R_CRANK * math.cos(math.radians(C0_ANG_DEG)),
       ZV + R_CRANK * math.sin(math.radians(C0_ANG_DEG)))
L_TIE = math.hypot(_B0[0] - _C0[0], _B0[1] - _C0[1])   # ~34.1 mm vertical tie link


def solve(th_deg):
    """Solve all governor & throttle valve joint centers for flyball arm angle th_deg (REST..TOP)."""
    th = math.radians(th_deg)
    pv = (XG + PIVOT_R, Z_PIVOT)
    lk = (XG + PIVOT_R + LINK_AT * math.sin(th), Z_PIVOT - LINK_AT * math.cos(th))
    bc = (XG + PIVOT_R + ARM * math.sin(th), Z_PIVOT - ARM * math.cos(th))
    sz = sleeve_z(th)
    sp = (XG + SLEEVE_R, sz)
    zg = sz - GROOVE_DROP
    alpha, F, B = _lever_B(th)

    dx, dz = B[0] - XV, B[1] - ZV
    d = math.hypot(dx, dz)
    aa = (R_CRANK ** 2 - L_TIE ** 2 + d ** 2) / (2.0 * d)
    hh = math.sqrt(max(0.0, R_CRANK ** 2 - aa ** 2))
    px, pz = XV + aa * dx / d, ZV + aa * dz / d
    c1 = (px + hh * (-dz) / d, pz + hh * dx / d)
    c2 = (px - hh * (-dz) / d, pz - hh * dx / d)
    C = c1 if c1[0] > c2[0] else c2
    c_ang = math.degrees(math.atan2(C[1] - ZV, C[0] - XV))
    barrel_rot = C0_ANG_DEG - c_ang    # 0 deg at rest (wide open) -> ~58 deg at full speed (throttled!)

    return {
        "th_deg": th_deg,
        "pv": pv,
        "lk": lk,
        "bc": bc,
        "sp": sp,
        "sz": sz,
        "zg": zg,
        "lift": sz - ZS0,
        "alpha": alpha,
        "F": F,
        "B": B,
        "C": C,
        "c_ang": c_ang,
        "barrel_rot": barrel_rot,
    }


def _energy(th_rad, w2):
    u = 0.0
    sz = sleeve_z(th_rad) - Z_PIVOT
    lr, lz = arm_point(th_rad, LINK_AT)
    for grams, (r, z) in ((BALL_G, arm_point(th_rad, ARM)), (ARM_G, arm_point(th_rad, 0.45 * ARM)),
                          (LINK_G, (0.5 * (lr + SLEEVE_R), 0.5 * (lz + sz)))):
        m = grams / 1000.0
        u += 2.0 * (m * G * z / 1000.0 - 0.5 * w2 * m * (r / 1000.0) ** 2)
    return u + (SLEEVE_G / 1000.0) * G * sz / 1000.0


def spindle_rpm(th_deg):
    th = math.radians(th_deg)
    h = 1e-5
    grav = (_energy(th + h, 0.0) - _energy(th - h, 0.0)) / (2.0 * h)
    spin = -((_energy(th + h, 1.0) - _energy(th + h, 0.0)) -
             (_energy(th - h, 1.0) - _energy(th - h, 0.0))) / (2.0 * h)
    return math.sqrt(grav / spin) * 60.0 / (2.0 * math.pi)


if __name__ == "__main__":
    print(f"Spindle ({XG}, {YS}), Z_PIVOT={Z_PIVOT}, LP={LP}, Valve=({XV}, {ZV}), L_TIE={L_TIE:.3f}")
    for d in (24, 32, 40, 48, 56):
        s = solve(d)
        print(f"  arm={d:2d}°: spindle={spindle_rpm(d):5.0f} RPM  lift={s['lift']:5.2f} mm  "
              f"lever={math.degrees(s['alpha']):+6.2f}°  barrel={s['barrel_rot']:5.1f}°")
