"""Fit Test & Hardware Measuring Gauge + Reusable Rubber/Paper Gasket Cutting Templates!

All three parts print flat (100% support-free) on the Fit Test plate before printing the engine:
  1. fit_gauge: Every hole, lay-in screw slot, and brass-rod cut-length mark is crisply engraved
     right on the top face so no PDF reference is needed on the workbench!
  2. window_gasket_template: Trace the outer 56 x 65 mm rectangle with an Exacto blade, then run
     the blade straight down the interrupted 1.0 mm inner cut slots (4 tiny 3 mm holding bridges
     keep the template one rigid solid piece; finish the 4 bridges with a quick snip).
  3. head_gasket_template: Trace the outer 18.4 x 72.5 mm rectangle, then mark/punch the 5 M3 bolt
     holes and the Ø 5.8 mm air inlet hole cleanly with a craft/leather hole punch!
"""
from layout import *  # noqa: F401,F403

COUPONS = ("fit_gauge", "window_gasket_template", "head_gasket_template")
ENGRAVE_D = 0.6
TPL_T = 2.0        # rigid enough to stay flat under a hand, thin enough for an Exacto point
KNIFE_SLOT = 1.0   # 1.0 mm craft-knife guide slot width


def engrave(p, top, lines, face_xy, mode="deboss", depth=ENGRAVE_D):
    """Engrave (deboss) or raise (emboss) centered labels [(text, height, x, y), ...] on XY plane at z=top."""
    p.raw("sketch.create", plane="XY", offset=r4(top), name="Labels sketch")
    for words, h, x, y in lines:
        p.raw("sketch.text", text=words, height=h, align="center", at=[r4(x), r4(y - h / 2)])
    p.raw("sketch.finish")
    p.raw("solid.emboss", name="Labels", sketch="Labels sketch", depth=depth, mode=mode,
          face=[r4(face_xy[0]), r4(face_xy[1]), r4(top)], targets=[p.title])


def fit_gauge():
    """Labeled all-in-one fit coupon & screw/rod measuring gauge (108 x 60 x 8.5 mm)."""
    p = Part("fit_gauge", "Fit test & measuring gauge", "brass")
    x0, y0 = 90.0, -30.0
    w, d, h = 108.0, 60.0, 8.5
    p.prism("XY", 0.0, geo.rect((x0, y0), (x0 + w, y0 + d), 3.0), h, "Gauge plate")

    # Feature coordinates (laid out with generous spacing for crisp 3.0 mm engraved labels!)
    # 1. Left column: 685ZZ bearing pocket (top) & M8x1.25 threaded socket (bottom)
    bx, by = x0 + 11.5, y0 + 40.5
    tx, ty = x0 + 11.5, y0 + 15.0

    # 2. Top-middle row: Brass rod fit holes (5C = 5 mm clamp, 4P = 4 mm press, 4C = 4 mm clamp, 4R = 4 mm run)
    rod_y = y0 + 42.5
    rod_holes = [
        ("5C", "5 mm clamp", CLAMP5, x0 + 30.0),
        ("4P", "4 mm press", PRESS4, x0 + 44.0),
        ("4C", "4 mm clamp", CLAMP4, x0 + 58.0),
        ("4R", "4 mm run",   RUN4,   x0 + 72.0),
    ]

    # 3. Middle row: M3 tap (T), M3 clearance (C), link eye (EYE), proud pivot boss (PIN), captive nut (NUT)
    mid_y = y0 + 27.5
    tap_x, clr_x, eye_x, pin_x = x0 + 30.0, x0 + 44.0, x0 + 58.0, x0 + 73.5

    # 4. Bottom rows: Lay-in screw length gauges (M3x8, M3x12, M3x16, #6x3/4)
    sc_y1 = y0 + 16.0
    sc_y2 = y0 + 6.5
    slots = [
        ("M3x8",   x0 + 28.0, sc_y1, 3.4,  8.2, True),
        ("M3x12",  x0 + 47.0, sc_y1, 3.4, 12.2, True),
        ("M3x16",  x0 + 70.0, sc_y1, 3.4, 16.2, True),
        ("#6x3/4", x0 + 28.0, sc_y2, 4.0, 19.2, False),
    ]

    # 5. Back edge: Brass rod cut-length V-trough (50 mm crankshaft, 62 mm valve spindle, 75 mm piston rod!)
    ry = y0 + d - 4.8
    rx0 = x0 + 14.0

    # Engrave ALL labels first while the top face is one clean flat plane!
    labels = [
        ("685ZZ", 2.8, bx, by - 8.2),
        ("M8",    3.0, tx, ty - 6.8),
        ("50",    2.8, rx0 + 50.0, ry - 5.2),
        ("62",    2.8, rx0 + 62.0, ry - 5.2),
        ("75",    2.8, rx0 + 75.0, ry - 5.2),
        ("RODS",  2.6, x0 + 7.2,   ry),
        ("T",     2.8, tap_x, mid_y - 4.6),
        ("C",     2.8, clr_x, mid_y - 4.6),
        ("EYE",   2.6, eye_x, mid_y - 5.4),
        ("PIN",   2.6, pin_x, mid_y - 5.4),
        ("NUT",   2.6, x0 + w - 9.0, mid_y + 5.5),
        ("M3x8",  2.5, x0 + 31.0, sc_y1 - 4.2),
        ("M3x12", 2.5, x0 + 52.0, sc_y1 - 4.2),
        ("M3x16", 2.5, x0 + 77.0, sc_y1 - 4.2),
        ("#6x3/4", 2.6, x0 + 57.5, sc_y2),
    ]
    for lbl, _, _, rx in rod_holes:
        labels.append((lbl, 2.8, rx, rod_y - 5.2))
    engrave(p, h, labels, (x0 + w - 8.0, y0 + 6.0), mode="deboss", depth=ENGRAVE_D)

    # Now cut all holes, thread, pockets, troughs, and add proud pivot pin!
    p.hole("XY", 0.0, (tx, ty), 6.8, h, "M8x1.25 socket")
    p.thread((tx + 3.4, ty, h / 2), THREAD_IN, "M8x1.25 thread")

    p.hole("XY", h, (bx, by), BRG[1] + BRG_FIT, 5.0, "685ZZ pocket", "negative")
    p.hole("XY", 0.0, (bx, by), 8.2, h, "685ZZ push-out")

    for _, nm, dia, rx in rod_holes:
        p.hole("XY", 0.0, (rx, rod_y), dia, h, nm)

    p.hole("XY", 0.0, (tap_x, mid_y), TAP, h, "M3 tap")
    p.hole("XY", 0.0, (clr_x, mid_y), CLR, h, "M3 clearance")
    p.hole("XY", 0.0, (eye_x, mid_y), EYE, h, "Pivot eye")
    p.disc("XY", h, (pin_x, mid_y), PIN, LINK_T + BOSS_PROUD, "Pivot boss test")
    p.hole("XY", h + LINK_T + BOSS_PROUD, (pin_x, mid_y), TAP, 7.0, "Pivot boss tap", "negative")

    # Captive M3 hex nut test slot on right edge
    p.cut("XY", h - NUT_T - 1.5, geo.rect((x0 + w - 8.5, mid_y - NUT_AF / 2),
                                          (x0 + w + 0.5, mid_y + NUT_AF / 2), 0.0),
          NUT_T, "M3 nut slot test")

    # Lay-in screw length slots
    for nm, sx, sy, sw, sl, has_head in slots:
        p.cut("XY", h, geo.rect((sx, sy - sw / 2), (sx + sl, sy + sw / 2), 0.4), 3.6, nm + " slot", "negative")
        if has_head:
            p.cut("XY", h, geo.rect((sx - 3.3, sy - 3.0), (sx + 0.2, sy + 3.0), 0.4),
                  3.6, nm + " head", "negative")
        else:
            p.cut("XY", h, geo.rect((sx - 0.1, sy - 3.8), (sx + 2.5, sy + 3.8), 0.4),
                  3.6, nm + " head", "negative")

    # Brass rod cut-length V-trough (75 mm total, with notches at 50 mm and 62 mm!)
    p.cut("XY", h, geo.rect((rx0, ry - 2.6), (rx0 + PISTON_ROD_LEN, ry + 2.6), 0.4), 2.5,
          "Rod length trough (%.0f mm)" % PISTON_ROD_LEN, "negative")
    for mark_mm in (SHAFT_Y[1] - SHAFT_Y[0], VALVE_SPINDLE_LEN):
        mx = rx0 + mark_mm
        p.cut("XY", h, geo.rect((mx - 0.5, ry - 4.2), (mx + 0.5, ry + 4.2), 0.0), 2.5,
              "Rod mark %d mm" % int(mark_mm), "negative")

    p.write((x0 + 40.0, y0 + 20.0, 0.0),
            "flat on its bottom (all labels engraved upward); 100% support-free")


def window_gasket_template():
    """Reusable 2 mm rigid cutting template for hand-cutting the window gasket from rubber/paper sheet:
    - Trace the exact 56 x 65 mm outer rectangle around the outside edge with an Exacto blade.
    - Slice through the interrupted 1.0 mm inner knife slots (4 tiny 3.5 mm holding bridges keep the
      center island attached as one solid template), then snip the 4 tiny bridge tabs after lifting!"""
    p = Part("window_gasket_template", "Window gasket cutting template", "brass")
    # Place clear of fit_gauge at X = 210..266, Y = -32.5..+32.5 (56 x 65 mm mapped from WIN_X x WIN_Z!)
    cx_orig = 0.5 * (WIN_X[0] + WIN_X[1])
    cz_orig = 0.5 * (WIN_Z[0] + WIN_Z[1])
    ox, oy = 238.0, 0.0
    dx, dy = ox - cx_orig, oy - cz_orig
    w = WIN_X[1] - WIN_X[0]                            # 56.0 mm
    h = WIN_Z[1] - WIN_Z[0]                            # 65.0 mm

    p.prism("XY", 0.0, geo.rect((ox - w / 2, oy - h / 2), (ox + w / 2, oy + h / 2), 0.5), TPL_T, "Template")
    # Engrave clear labels on the center island!
    engrave(p, TPL_T, [
        ("WINDOW", 4.0, ox, oy + 5.0),
        ("GASKET", 4.0, ox, oy - 1.5),
        ("CUT SLOTS", 2.6, ox, oy - 8.5),
    ], (ox, oy - 14.0), mode="deboss", depth=ENGRAVE_D)

    # Exact inner viewing cutout vertices mapped to XY (same inner outline as window_gasket in cylinder.py!):
    # (-184.5, 57.5) -> (-135.5, 57.5) -> (-135.5, 83.0) -> (-141.5, 88.0) -> (-141.5, 115.5)
    # -> (-178.5, 115.5) -> (-178.5, 88.0) -> (-184.5, 83.0)
    def mp(x, z):
        return (x + dx, z + dy)

    # Cut 4 continuous knife-slot arcs/chains separated by 4 narrow 4.0 mm holding bridges:
    # Bridge 1 (bottom center): X = -162..-158 at Z = 57.5
    # Bridge 2 (top center):    X = -162..-158 at Z = 115.5
    # Bridge 3 (left mid):      Z = 69..73 at X = -184.5
    # Bridge 4 (right mid):     Z = 69..73 at X = -135.5
    chains = [
        ("Bottom-left slot",  [mp(-162.0, 57.5), mp(-184.5, 57.5), mp(-184.5, 69.0)]),
        ("Top-left slot",     [mp(-184.5, 73.0), mp(-184.5, 83.0), mp(-178.5, 88.0), mp(-178.5, 115.5), mp(-162.0, 115.5)]),
        ("Top-right slot",    [mp(-158.0, 115.5), mp(-141.5, 115.5), mp(-141.5, 88.0), mp(-135.5, 83.0), mp(-135.5, 73.0)]),
        ("Bottom-right slot", [mp(-135.5, 69.0), mp(-135.5, 57.5), mp(-158.0, 57.5)]),
    ]
    for nm, pts in chains:
        p.cut("XY", -0.1, geo.bar(pts, KNIFE_SLOT, 1.0, ("round", "round")), TPL_T + 0.2, nm)

    p.write((ox, oy - 14.0, 0.0), "flat (engraving up); trace outside & cut through inner knife slots; 100% support-free")


def head_gasket_template():
    """Reusable 2 mm rigid cutting & hole-punch template for the cylinder head gasket (18.4 x 72.5 mm):
    - Trace around the outside with a craft knife.
    - Mark/punch all 5 M3 bolt holes (Ø 3.4 mm) and the Ø 5.8 mm air inlet port with a craft/leather punch!"""
    p = Part("head_gasket_template", "Head gasket cutting template", "brass")
    # Place beside window_gasket_template at X = 278..296.4, Y = -36.25..+36.25
    y_orig_min, y_orig_max = Y_FACE + 0.3, Y_BACK - 0.3        # -2.7 .. +15.7 (18.4 mm)
    z_orig_min, z_orig_max = 47.5, 120.0                       # 72.5 mm (matches head_gasket!)
    w = y_orig_max - y_orig_min
    h = z_orig_max - z_orig_min
    ox, oy = 288.0, 0.0
    dx = ox - 0.5 * (y_orig_min + y_orig_max)
    dy = oy - 0.5 * (z_orig_min + z_orig_max)

    def mp(y, z):
        return (y + dx, z + dy)

    p.prism("XY", 0.0, geo.rect((ox - w / 2, oy - h / 2), (ox + w / 2, oy + h / 2), 1.0), TPL_T, "Template")
    # Engrave clear labels in the solid bore-sealing zone (Z = 60..80 -> clear of all holes!)
    engrave(p, TPL_T, [
        ("HEAD",   3.2, ox, 73.0 + dy),
        ("GASKET", 2.8, ox, 67.5 + dy),
        ("INLET",  2.2, ox + 1.5, 100.5 + dy),
    ], (ox, 62.0 + dy), mode="deboss", depth=ENGRAVE_D)

    # Exact punch-guide holes: 5 x M3 bolt holes + 1 x Ø 5.8 mm air inlet port!
    p.hole("XY", -0.1, [mp(y, z) for y, z in CAP_SCREWS], CLR, TPL_T + 0.2, "Cap screw punch holes")
    p.hole("XY", -0.1, mp(INLET_Y, INLET_Z), 5.8, TPL_T + 0.2, "Air inlet punch hole")

    p.write((ox, 62.0 + dy, 0.0), "flat (engraving up); trace outside & mark/punch 5 bolt holes + inlet; 100% support-free")


def build():
    fit_gauge()
    window_gasket_template()
    head_gasket_template()
