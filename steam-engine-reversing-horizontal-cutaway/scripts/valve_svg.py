#!/usr/bin/env python3
"""Draw docs/spill_valve.svg: how the governor's spill valve works, from the numbers in gov_kin.py.

    python3 valve_svg.py

Three panels: the valve shut (engine slow), the valve open (engine fast), and why it throttles rather
than snapping open. The first two are a section through the valve seen from behind the engine, drawn
to scale except the gap under the lever's pad, which the close-ups enlarge."""
import math
import os

import gov_kin as gk

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "spill_valve.svg")

K = 6.0                              # px per mm in the section panels
X0, X1 = -26.0, 66.0                 # mm out from the spindle shown (the valve's side to the right)
Z0, Z1 = 44.0, 124.0                 # heights shown
PW, PH = (X1 - X0) * K, (Z1 - Z0) * K
PAD = 26

# the valve, from governor.py's numbers (distances out from the spindle)
BODY = (30.0, 56.5)
BODY_Z = (gk.Z_LEVER - 27.0, gk.Z_LEVER - 2.0)
NOZ = abs(gk.X_NOZZLE - gk.XG)
PIV = abs(gk.X_PIVOT - gk.XG)
BARBS = (37.5, 50.5)
Z_AIR = gk.Z_LEVER - 18.5
COLLAR = (gk.Z_LEVER - 1.7, gk.Z_LEVER + 12.9)

BLUE, BRASS, STEEL, IRON = "#2f7bd6", "#c9a227", "#b9c0c7", "#5b6066"
FONT = 'font-family="Helvetica, Arial, sans-serif"'


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Panel:
    def __init__(self, ox, oy):
        self.ox, self.oy, self.out = ox, oy, []

    def p(self, x, z):
        return self.ox + (x - X0) * K, self.oy + (Z1 - z) * K

    def poly(self, pts, fill, stroke="#333", sw=1.2, op=1.0, extra=""):
        self.out.append('<polygon points="%s" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="%.1f" %s/>' % (
            " ".join("%.1f,%.1f" % self.p(*q) for q in pts), fill, op, stroke, sw, extra))

    def rect(self, x0, z0, x1, z1, fill, stroke="#333", sw=1.2, op=1.0):
        self.poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], fill, stroke, sw, op)

    def circle(self, c, r, fill, stroke="#333", sw=1.2):
        x, y = self.p(*c)
        self.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (
            x, y, r * K, fill, stroke, sw))

    def path(self, pts, stroke, sw=2.5, arrow=True, dash=None):
        d = "M " + " L ".join("%.1f %.1f" % self.p(*q) for q in pts)
        self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" '
                        'stroke-linejoin="round"%s%s/>' % (d, stroke, sw, ' marker-end="url(#arrow)"' if arrow else "",
                                                             ' stroke-dasharray="%s"' % dash if dash else ""))

    def text(self, at, t, size=13, anchor="middle", fill="#222", weight="normal", italic=False):
        x, y = self.p(*at)
        self.out.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s" font-weight="%s"%s %s>%s</text>'
                        % (x, y, size, anchor, fill, weight, ' font-style="italic"' if italic else "", FONT, esc(t)))


def rot(pt, c, a):
    s, co = math.sin(a), math.cos(a)
    x, z = pt[0] - c[0], pt[1] - c[1]
    return c[0] + x * co - z * s, c[1] + x * s + z * co


def section(P, rise, title, sub):
    """The valve with the sleeve risen `rise` mm from rest."""
    phi = gk.lever_angle(rise) - gk.lever_angle(0.0)
    lift = gk.pad_lift(gk.lever_angle(rise)) - gk.pad_lift(gk.lever_angle(0.0))
    piv = (PIV, gk.Z_LEVER + gk.PIVOT_UP)
    # the lever turns about its pivot; seen from behind, the valve is to the right, so the fork end rising
    # is a clockwise turn
    turn = lambda q: rot(q, piv, -phi)      # noqa: E731

    # stand's side plate behind it, the spindle, the collar and sleeve
    P.rect(26.0, Z0, 30.0, gk.ZL + 16.5, IRON, op=0.35, stroke="#777")
    P.rect(-2.0, Z0, 2.0, Z1, STEEL, stroke="#888")
    zc = (COLLAR[0] + rise, COLLAR[1] + rise)
    groove = (gk.Z_LEVER - 0.2 + rise, gk.Z_LEVER + gk.LEVER_T + 0.2 + rise)
    for x0, x1 in ((-7.5, -4.75), (4.75, 7.5)):
        P.poly([(x0, zc[0]), (x1, zc[0]), (x1, zc[0] + 1.5), (x0, zc[0] + 1.5)], BRASS)            # lower flange
        P.poly([(x0, groove[1]), (x1, groove[1]), (x1, zc[1]), (x0, zc[1])], BRASS)                  # upper part
    P.rect(-4.75, zc[0], 4.75, zc[1], BRASS, stroke="#8a6d10")
    P.rect(-4.0, zc[1], 4.0, zc[1] + 10.0, BRASS, stroke="#8a6d10")                                 # sleeve
    for side in (-1, 1):                                                                           # links up to the arms
        P.path([(side * 9.0, zc[1] + 5.0), (side * 17.0, Z1 + 2.0)], "#9aa0a6", sw=5, arrow=False)
        P.circle((side * 9.0, zc[1] + 5.0), 1.6, "#ddd")
    P.text((-14.0, Z1 - 4.0), "links to the arms", 12, "end", "#555")
    P.text((-14.0, Z1 - 7.0), "and balls", 12, "end", "#555")
    # the valve body in section: passage, nozzle bore, barb bores
    (b0, b1), (z0, z1) = BODY, BODY_Z
    P.rect(b0, z0, b1, z1, BRASS, stroke="#7a5c0a", sw=1.5)
    P.rect(NOZ - 2.5, z1, NOZ + 2.5, gk.Z_LEVER - gk.NOZZLE_GAP, BRASS, stroke="#7a5c0a", sw=1.5)
    air = "#e9f2fb"
    P.rect(min(BARBS[0], NOZ) - 1.5, Z_AIR - 1.6, max(BARBS[1], NOZ) + 1.5, Z_AIR + 1.6, air, stroke="none")
    P.rect(NOZ - 1.5, Z_AIR, NOZ + 1.5, gk.Z_LEVER - gk.NOZZLE_GAP + 0.01, air, stroke="none")
    for bx in BARBS:
        P.rect(bx - 1.5, z0 - 15.0, bx + 1.5, Z_AIR, air, stroke="none")
        P.poly([(bx - 3.6, z0 - 4.0), (bx + 3.6, z0 - 4.0), (bx + 3.6, z0), (bx - 3.6, z0)], BRASS, "#7a5c0a")
        for k in range(3):
            zt = z0 - 4.0 - 4.0 * k
            P.poly([(bx - 3.6, zt), (bx + 3.6, zt), (bx + 2.75, zt - 4.0), (bx - 2.75, zt - 4.0)], BRASS, "#7a5c0a")
        P.rect(bx - 1.5, z0 - 16.0, bx + 1.5, Z_AIR - 1.6, air, stroke="none")
    P.text((BARBS[0], z0 + 9.0), "I", 22, weight="bold", fill="#5a4300")
    P.text((BARBS[1], z0 + 9.0), "O", 22, weight="bold", fill="#5a4300")
    # the cheeks and the pivot rod
    P.circle(piv, 4.5, BRASS, "#7a5c0a")
    # the lever: a bar from its fork to the knuckle on the pivot, turned by phi
    zl, t = gk.Z_LEVER, gk.LEVER_T
    bar = [(-3.0, zl), (PIV, zl), (PIV, zl + t), (-3.0, zl + t)]
    P.poly([turn(q) for q in bar], STEEL, "#555", 1.4)
    P.circle(piv, gk.PIVOT_UP, STEEL, "#555")
    P.circle(piv, 2.0, "#888", "#444")
    P.circle(turn((0.0, zl + t / 2)), t / 2, "#d9dde1", "#555")          # the pin in the groove
    # air
    P.path([(BARBS[0], Z0 + 1.0), (BARBS[0], Z_AIR - 0.5), (BARBS[1] - 3.0, Z_AIR)], BLUE, 3)
    P.path([(BARBS[1], Z_AIR - 1.0), (BARBS[1], Z0 + 1.0)], BLUE, 3)
    P.text((BARBS[0] - 3.0, Z0 + 3.0), "from the pump", 12, "end", BLUE)
    P.text((BARBS[1] + 3.0, Z0 + 3.0), "to the engine", 12, "start", BLUE)
    if lift > 0.01:
        P.path([(NOZ, Z_AIR + 2.0), (NOZ, z1 + 4.0)], BLUE, 3)
        for side in (-1, 1):
            P.path([(NOZ + side * 1.0, gk.Z_LEVER + 0.3), (NOZ + side * 7.0, gk.Z_LEVER + 3.5), (NOZ + side * 9.0, gk.Z_LEVER + 9.0)],
                   BLUE, 2.4, dash="5,4")
        P.text((NOZ - 9.5, gk.Z_LEVER + 11.0), "some air", 12, "end", BLUE, italic=True)
        P.text((NOZ - 9.5, gk.Z_LEVER + 8.5), "escapes", 12, "end", BLUE, italic=True)
    # labels
    P.text((PIV + 6.0, piv[1] + 1.0), "pivot", 12, "start", "#333")
    P.text((19.0, gk.Z_LEVER + 4.6 + (rise * 0.55)), "lever", 12, "middle", "#333")
    P.text((NOZ + 4.5, z1 + 3.0), "nozzle", 12, "start", "#333")
    P.text((-8.0, zc[0] + 4.0), "collar", 12, "end", "#5a4300")
    P.text((-8.0, zc[0] + 1.5), "on the sleeve", 11, "end", "#5a4300")
    P.text((44.0, (z0 + z1) / 2 + 1.0), "valve body", 12, "middle", "#5a4300")
    P.text((28.0, Z0 + 12.0), "stand", 11, "middle", "#666")
    # a close-up of the nozzle's rim, the gap enlarged 15 times
    cx, cz, m = -14.0, 60.0, 15.0
    ox, oy = P.p(cx, cz)
    g = lift * m * K
    w = 2.5 * m * K / 4.0
    b = 1.5 * m * K / 4.0
    P.out.append('<g>')
    P.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="#bbb" rx="6"/>' % (
        ox - 64, oy - 62, 128, 112))
    P.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#7a5c0a"/>' % (ox - w, oy - 4, 2 * w, 44, BRASS))
    P.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (ox - b, oy - 4, 2 * b, 44, air))
    P.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#555"/>' % (ox - 58, oy - 4 - g - 18, 116, 18, STEEL))
    if g > 1:
        for side in (-1, 1):
            P.out.append('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="2.4" marker-end="url(#arrow)"/>' % (
                ox + side * b, oy - 4 - g / 2, ox + side * (w + 22), oy - 4 - g / 2, BLUE))
    P.out.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" fill="#444" %s>%s</text>' % (
        ox, oy + 58 - 60 + 60, FONT, esc("gap %.2f mm (shown 15x)" % lift)))
    P.out.append('</g>')
    # title
    P.out.append('<text x="%.1f" y="%.1f" font-size="18" font-weight="bold" fill="#222" %s>%s</text>' % (P.ox, P.oy - 30, FONT, esc(title)))
    P.out.append('<text x="%.1f" y="%.1f" font-size="13" fill="#444" %s>%s</text>' % (P.ox, P.oy - 12, FONT, esc(sub)))
    return lift


def throttle_chart(ox, oy, w, h):
    """Escape area against the pad's lift, with the sleeve's rise and the engine's speed under it."""
    out = []
    d = gk.NOZZLE_D
    hmax = 1.2
    amax = math.pi * d * d / 4.0
    px = lambda v: ox + v / hmax * w             # noqa: E731
    py = lambda a: oy + h - a / (amax * 1.15) * h  # noqa: E731
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="#ccc"/>' % (ox, oy, w, h))
    # gridlines and axes
    for v in (0.25, 0.5, 0.75, 1.0):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#eee"/>' % (px(v), oy, px(v), oy + h))
    for a in (2, 4, 6):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#eee"/>' % (ox, py(a), ox + w, py(a)))
        out.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="end" fill="#555" %s>%d</text>' % (ox - 6, py(a) + 4, FONT, a))
    # the ring of gap, and the bore that limits it
    pts = [(v / 100.0 * hmax, min(math.pi * d * v / 100.0 * hmax, amax)) for v in range(0, 101)]
    out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3"/>' % (
        " ".join("%.1f,%.1f" % (px(v), py(a)) for v, a in pts), BLUE))
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#999" stroke-dasharray="4,3"/>' % (
        px(0.0), py(amax), px(hmax), py(amax)))
    out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#555" %s>the bore itself: %.1f mm²</text>' % (
        px(0.03), py(amax) - 8, FONT, amax))
    out.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" %s>ring of gap round the rim: π × %g mm × lift</text>' % (
        px(0.05), py(amax * 0.42) - 34, BLUE, FONT, d))
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c33" stroke-dasharray="4,3"/>' % (
        px(d / 4), oy, px(d / 4), oy + h))
    out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#c33" %s>fully open at %.2f mm</text>' % (
        px(d / 4) + 6, oy + h * 0.55, FONT, d / 4))
    out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#c33" %s>(a quarter of the bore)</text>' % (
        px(d / 4) + 6, oy + h * 0.55 + 15, FONT))
    # x axis: pad lift, then sleeve rise and engine speed (middle groove)
    ratio = gk.ratio()
    th0 = math.radians(gk.REST)

    def speed_at_lift(v):
        lo, hi = 0.0, gk.lift(math.radians(gk.TOP))
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if gk.pad_lift(gk.lever_angle(mid)) - gk.pad_lift(gk.lever_angle(0.0)) < v else (lo, mid)
        s = 0.5 * (lo + hi)
        a0, a1 = th0, math.radians(gk.TOP)
        for _ in range(60):
            m = 0.5 * (a0 + a1)
            a0, a1 = (m, a1) if gk.lift(m) < s else (a0, m)
        return s, gk.rpm(0.5 * (a0 + a1)) / ratio

    rows = [("pad lift", lambda v: "%.2f" % v), ("sleeve rise", lambda v: "%.1f" % speed_at_lift(v)[0]),
            ("engine rpm", lambda v: "%.0f" % speed_at_lift(v)[1])]
    for k, (name, f) in enumerate(rows):
        y = oy + h + 18 + 17 * k
        out.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="end" fill="#555" %s>%s</text>' % (ox - 24, y, FONT, name))
        for v in (0.0, 0.25, 0.5, 0.75, 1.0):
            if k > 0 and v > 1.0:
                continue
            out.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" fill="%s" %s>%s</text>' % (
                px(v), y, "#222" if k == 0 else "#666", FONT, f(v) if (k == 0 or v <= gk.pad_lift(gk.lever_angle(gk.lift(math.radians(gk.TOP)))) ) else "-"))
    out.append('<text x="%.1f" y="%.1f" font-size="11" fill="#555" %s>mm²</text>' % (ox - 30, oy + 12, FONT))
    return out


def main():
    W = 2 * PW + 3 * PAD + 20
    top = 64
    chart_y = top + PH + 120
    H = chart_y + 350
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
           '<path d="M 0 0 L 10 5 L 0 10 z" fill="%s"/></marker></defs>' % BLUE,
           '<rect width="100%" height="100%" fill="#f7f8f9"/>']
    a = Panel(PAD, top + 40)
    section(a, 0.0, "Engine slow: the valve is shut",
            "The balls hang on their stops; their weight holds the lever's pad down on the nozzle.")
    full = gk.lift(math.radians(gk.TOP))
    s_open = 0.0
    while gk.pad_lift(gk.lever_angle(s_open)) - gk.pad_lift(gk.lever_angle(0.0)) < 0.375:
        s_open += 0.01
    b = Panel(2 * PAD + PW + 20, top + 40)
    lift = section(b, s_open, "Engine a little faster: the valve is half open",
                   "The sleeve rises %.1f mm; the lever lifts its pad %.2f mm off the nozzle and some air spills."
                   % (s_open, gk.pad_lift(gk.lever_angle(s_open)) - gk.pad_lift(gk.lever_angle(0.0))))
    for P in (a, b):
        svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="#ccc"/>' % (P.ox, P.oy, PW, PH))
        svg.extend(P.out)
    svg.append('<text x="%d" y="%d" font-size="22" font-weight="bold" fill="#222" %s>How the governor\'s spill valve works</text>'
               % (PAD, 34, FONT))
    svg.append('<text x="%d" y="%d" font-size="13" fill="#444" %s>%s</text>' % (PAD, 54, FONT, esc(
        "A section through the valve, seen from behind the engine. The pump pushes a fixed flow; whatever escapes "
        "at the nozzle does not reach the engine, so the engine slows.")))
    # the chart, and the lever's arithmetic beside it
    cx, cw, chh = PAD + 70, PW - 70, 230
    svg.append('<text x="%d" y="%d" font-size="18" font-weight="bold" fill="#222" %s>Why it throttles instead of snapping open</text>'
               % (PAD, chart_y - 34, FONT))
    svg.append('<text x="%d" y="%d" font-size="13" fill="#444" %s>%s</text>' % (PAD, chart_y - 14, FONT, esc(
        "The air escapes through the ring of gap between the pad and the nozzle's rim, which grows with the lift.")))
    svg.extend(throttle_chart(cx, chart_y, cw, chh))
    tx, ty = 2 * PAD + PW + 20, chart_y
    ratio = (PIV - NOZ) / PIV
    lines = [("The lever", True),
             ("The sleeve lifts the lever's fork end, %.0f mm from the pivot." % PIV, False),
             ("The nozzle is %.0f mm from the pivot, so the pad rises" % (PIV - NOZ), False),
             ("%.0f / %.0f = %.2f mm for every millimetre the sleeve rises." % (PIV - NOZ, PIV, ratio), False),
             ("", False),
             ("So the valve opens over a band of speed", True),
             ("Fully open needs %.2f mm at the pad: %.1f mm at the sleeve, a third" % (gk.NOZZLE_D / 4, gk.NOZZLE_D / 4 / ratio), False),
             ("of its %.1f mm travel. On the middle groove that spans the engine" % full, False),
             ("going from about 98 to 111 rpm. Above that the lever keeps rising,", False),
             ("but the bore already limits the flow.", False),
             ("", False),
             ("Where it settles", True),
             ("The engine runs where the pump's flow equals what the engine", False),
             ("uses, plus what leaks, plus what the nozzle spills. The sums put", False),
             ("the pad between 0.01 mm (heavy load) and 0.8 mm (light load):", False),
             ("always in the band where the flow follows the lift.", False),
             ("", False),
             ("Why a pad on a nozzle", True),
             ("Shut, it has no gap to leak through, and the air's push on it (21 mN)", False),
             ("is tiny next to the balls' weight at the sleeve (610 mN).", False),
             ("These are sums, not yet tested on a running engine.", False)]
    y = ty - 4
    for t, bold in lines:
        if t:
            svg.append('<text x="%d" y="%d" font-size="%d" fill="%s" font-weight="%s" %s>%s</text>' % (
                tx, y, 14 if bold else 13, "#222" if bold else "#444", "bold" if bold else "normal", FONT, esc(t)))
        y += 18 if t else 8
    svg.append("</svg>")
    with open(OUT, "w") as f:
        f.write("\n".join(svg))
    print("wrote %s (%.0f x %.0f px)" % (os.path.relpath(OUT), W, H))


if __name__ == "__main__":
    main()
