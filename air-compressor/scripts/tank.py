"""The tank: a soda bottle. Its own cap, drilled 12.5 mm, takes a printed manifold with three barbs
(the pump in, the engine out, and a small one for the pressure sensor), a TPU gasket under it and a
nut inside the cap. Not part of the pump's assembly: modelled off to its right."""
from layout import *  # noqa: F401,F403
from cylinder import barb

T = (110.0, -20.0)              # where the manifold is modelled (x, y); its underside is z = 0
PUCK_D, PUCK_H = 32.0, 20.0
STEM = (11.6, "M11.6x1.5", 14.0)        # printed stem: diameter, thread, length below the puck
NUT_THREAD, NUT_AF, NUT_H = "M12x1.5", 17.0, 6.0
SOCKET_R = 9.0                  # the three M8 x 1.25 barb sockets, round the middle
CAVITY_R = SOCKET_R + BARB_TAP / 2 + 0.4   # the sockets open wholly into the cavity: no ledge of socket floor hangs over it
CAP_HOLE = 12.5                 # drill the bottle's cap this size


def sockets():
    return [geo.polar(T, SOCKET_R, 90.0 + 120.0 * k) for k in range(3)]


def manifold():
    """Printed upside down, on its top: the cavity under the sockets narrows at 45 degrees to the stem's
    bore, so it needs no support."""
    p = Part("tank_manifold", "Tank manifold", "clear")
    p.disc("XY", 0.0, T, PUCK_D, PUCK_H, "Puck")
    p.disc("XY", 0.0, T, STEM[0], STEM[2], "Stem", "negative")
    p.thread((T[0] + STEM[0] / 2, T[1], -STEM[2] / 2), STEM[1], "Stem thread")
    z_floor = PUCK_H - THREAD_LEN - 0.5
    cone_top = z_floor - 1.0
    cav = [(0.0, z_floor), (CAVITY_R, z_floor), (CAVITY_R, cone_top), (3.0, cone_top - (CAVITY_R - 3.0)),
           (0.0, cone_top - (CAVITY_R - 3.0))]
    revolve_cut(p, "XZ", T[1], geo.rounded([(T[0] + r, z) for r, z in cav], 0.0),
                {"origin": [T[0], T[1], 0.0], "dir": [0.0, 0.0, 1.0]}, "Cavity")
    p.hole("XY", -STEM[2], T, 6.0, STEM[2] + cone_top - (CAVITY_R - 3.0) + 0.5, "Bore")
    for k, s in enumerate(sockets()):
        p.hole("XY", PUCK_H, s, BARB_TAP, THREAD_LEN + 0.5, "Barb socket %d" % (k + 1), "negative")
        p.thread((s[0] + BARB_TAP / 2, s[1], PUCK_H - THREAD_LEN / 2), THREAD_IN, "Barb socket thread %d" % (k + 1))
    p.write((T[0], T[1], PUCK_H), "upside down, on its top; no supports")


def gasket():
    p = Part("tank_gasket", "Tank gasket", "tpu")
    p.disc("XY", 0.0, T, 30.0, 1.5, "Gasket", "negative", hole=CAP_HOLE)
    p.write((T[0] + 10.0, T[1], -1.5), "TPU, flat")


def nut():
    p = Part("tank_nut", "Tank nut", "clear")
    z = -STEM[2]
    corner = NUT_AF / math.sqrt(3.0)
    p.prism("XY", z, geo.rounded([geo.polar(T, corner, 30.0 + 60.0 * k) for k in range(6)], 0.0), NUT_H, "Nut",
            holes=[(T, 10.4)])
    p.thread((T[0] + 5.2, T[1], z + NUT_H / 2), NUT_THREAD, "Thread")
    p.write((T[0] + 7.0, T[1], z), "flat")


def build():
    manifold()
    gasket()
    nut()
    s = sockets()
    barb("sensor_barb", "Sensor barb", s[0], PUCK_H, SENSOR_RIDGES, 1.5, 0.0)
    barb("tank_barb_in", "Tank barb, from the pump", s[1], PUCK_H, BARB_RIDGES, BARB_BORE, 0.0, copy_of="barb")
    barb("tank_barb_out", "Tank barb, to the engine", s[2], PUCK_H, BARB_RIDGES, BARB_BORE, 0.0, copy_of="barb")
