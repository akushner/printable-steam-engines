"""Straight bevel gears, as outlines a CAD loft can turn into teeth.

A straight bevel gear's teeth are cones: every line along a tooth runs to the apex, the point where the
two gears' axes cross. So a tooth is fixed by its outline at one end. Loft that outline to a copy of
itself scaled toward the apex and every surface between them is one of those cones.

The outline at the wide end (the heel) is the classic one (Tredgold's): lay the gear's back cone out
flat and it is a spur gear with more teeth, the "virtual" gear, whose involute teeth are easy to draw.
Each point of that drawing goes back onto the back cone, and is then carried along its line to the
apex onto the flat plane through the pitch circle. That flat outline is what the loft starts from.

Everything here is about a gear's own axis: z along the axis, measured from the apex; (x, y) across it.
"""
import math


def involute(rb, r):
    """Angle of the involute of base radius rb at radius r (its polar angle measured from where it starts)."""
    if r <= rb:
        return 0.0
    t = math.sqrt(r * r - rb * rb) / rb
    return t - math.atan(t)


class Bevel:
    """One gear of a straight bevel pair.

    teeth, mate: tooth counts of this gear and the one it meshes with (axes at right angles)
    module: at the heel; face: tooth length along the cone; backlash: taken off each tooth, mm at the heel
    """

    def __init__(self, teeth, mate, module, face, pressure=20.0, backlash=0.15, clearance=0.25):
        self.n, self.mate, self.m, self.face = teeth, mate, module, face
        self.alpha = math.radians(pressure)
        self.backlash, self.c = backlash, clearance
        self.delta = math.atan2(teeth, mate)            # pitch cone half-angle
        self.r = module * teeth / 2.0                    # pitch radius at the heel
        self.cone = self.r / math.sin(self.delta)        # apex to the heel pitch circle, along the cone
        self.z_heel = self.cone * math.cos(self.delta)  # heel pitch plane, from the apex
        self.k_toe = (self.cone - face) / self.cone      # the toe is the heel scaled by this about the apex
        self.z_toe = self.z_heel * self.k_toe
        self.rv = self.r / math.cos(self.delta)          # radius of the virtual spur gear
        self.nv = teeth / math.cos(self.delta)

    def _to_plane(self, rho, phi):
        """A point of the virtual gear (radius rho, angle phi) -> (x, y) on the heel pitch plane."""
        d = self.delta
        z_q = self.z_heel + self.rv * math.sin(d)        # the back cone's apex, on the axis
        R, z = rho * math.cos(d), z_q - rho * math.sin(d)
        s = self.z_heel / z                              # along the line to the apex, onto the pitch plane
        psi = phi / math.cos(d)
        return (R * s * math.cos(psi), R * s * math.sin(psi))

    def tooth(self, steps=6):
        """One tooth at the heel, centred on +x, as an open polyline from root to tip to root.

        The root ends sit a little inside the root circle so that the loft overlaps the gear's body."""
        m, rv = self.m, self.rv
        rb = rv * math.cos(self.alpha)
        ra, rf = rv + m, rv - (m + self.c * m)
        # half the tooth's angular thickness at the pitch circle of the virtual gear
        half = (math.pi * m / 2.0 - self.backlash) / (2.0 * rv)
        inv_p = involute(rb, rv)
        r0 = max(rb, rf)
        side = []
        for i in range(steps + 1):
            rr = r0 + (ra - r0) * i / steps
            side.append((rr, half + inv_p - involute(rb, rr)))
        if rf < r0:                                      # a radial stub from the root up to the base circle
            side.insert(0, (rf, side[0][1]))
        sink = (rf - 0.6 * m, side[0][1])                # into the body
        up = [sink] + side
        pts = [(r, -a) for r, a in up] + [(r, a) for r, a in reversed(up)]
        return [self._to_plane(r, a) for r, a in pts]

    def outline(self, steps=6, phase=0.0):
        """All the teeth at the heel as one closed polygon: list of (x, y). phase: turn, degrees."""
        one = self.tooth(steps)[1:-1]          # without the ends that sink into a separate body
        out = []
        for k in range(self.n):
            a = math.radians(phase) + 2 * math.pi * k / self.n
            c, s = math.cos(a), math.sin(a)
            out += [(c * x - s * y, s * x + c * y) for x, y in one]
        return out

    def radii(self):
        """Heel radii on the pitch plane: tip, pitch, root (outer edge of the body under the teeth)."""
        tip = math.hypot(*self._to_plane(self.rv + self.m, 0.0))
        root = math.hypot(*self._to_plane(self.rv - self.m - self.c * self.m, 0.0))
        return tip, self.r, root
