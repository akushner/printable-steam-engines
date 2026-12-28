"""Graded Printer Calibration Plate, Loose Test Pin & Bore Ring, Open-Edge V-Groove Screw Gauges,
Open-Ended Brass Rod Scoring Trough with Drop-In PLA Stop Block, and Reusable Gasket Templates!

Print Plate 1 ('Fit test & templates') FIRST to dial in your exact printer & PLA clearances with
ZERO tapered reamer needed:
  1. fit_gauge: Graded multi-step calibration holes with actual diameters engraved right on top:
       - EYE (4 steps: -0.10, 0, +0.10, +0.20 around eye_d) -> spin the loose fit_pin inside!
       - 5C  (3 steps: -0.10, 0, +0.10 around rod5_clamp_d) -> test your 5 mm brass crankshaft!
       - 4R  (3 steps: -0.10, 0, +0.10 around rod4_run_d)   -> test your 4 mm brass rod!
       - 685ZZ (3 pockets: -0.08, 0, +0.08 around bearing_fit) -> test your 685ZZ ball bearing!
       - Plus M8x1.25 thread, M3 tap (T), M3 clearance (C), 4P, 4C, captive M3 NUT slot,
         4 separate shallow open-edge V-grooves perpendicular to the front edge (M3x8, M3x12,
         M3x16, #6x3/4) so screws slide straight off with a fingertip (zero tweezers!), AND
         an open-ended 90° brass-rod V-trough exiting straight off the RIGHT edge of the block:
         lay a long 4 mm or 5 mm brass rod in the trough, push it left against either the permanent
         75 mm end wall OR the drop-in `rod_stop` block in the 62 mm / 50 mm recesses, and score
         the rod dead flush against the right face of the gauge!
     If any fit feels nicer at a neighbouring step, drop that number into `fits.json` (e.g.
     {"eye_d": 5.95, "rod4_run_d": 4.40}) and run `./build.sh` — the entire engine regenerates to match!
  2. rod_stop: Drop-in 5.0 mm thick PLA stop block with finger grip for accurate 62 mm & 50 mm scoring!
  3. fit_pin: Separate loose Ø 5.50 mm printed pivot boss on a finger-grip base to spin in the EYE row!
  4. fit_bore: Separate 10 mm tall Ø 24 mm cutaway cylinder bore test ring (sliced at 0.12 mm like
     cylinder) — drop the Plate 1 `piston` straight through it to verify `piston_gap` before printing!
  5. window_gasket_template & head_gasket_template: Rigid 2 mm cutting & hole-punch templates.
"""
from layout import *  # noqa: F401,F403

COUPONS = ("fit_gauge", "rod_stop", "fit_pin", "fit_bore", "window_gasket_template", "head_gasket_template")
ENGRAVE_D = 0.6
TPL_T = 2.0        # rigid enough to stay flat under a hand, thin enough for an Exacto point
KNIFE_SLOT = 1.0   # 1.0 mm craft-knife guide slot width
STOP_T = 5.0       # drop-in rod_stop block thickness along X (mm)
STOP_W = 10.4      # drop-in rod_stop block width across Y (mm)


def engrave(p, top, lines, face_xy, mode="deboss", depth=ENGRAVE_D):
    """Engrave centered labels [(text, height, x, y), ...] into the flat XY plane at z=top (fast planar cut!)."""
    name = p._name("Labels")
    p._sketch("XY", top, name)
    for words, h, x, y in lines:
        p.cmds.append({"command": "sketch.text", "params": {
            "text": words, "height": h, "align": "center", "vertical_align": "middle",
            "at": [r4(x), r4(y)],
        }})
    p._extrude(depth, "cut", name, "negative")


def fit_gauge():
    """Graded calibration plate, open-edge V-groove screw gauges & open-ended bench-stop rod scoring jig
    (132 x 88 x 8.5 mm)."""
    p = Part("fit_gauge", "Fit test & measuring gauge", "brass")
    x0, y0 = 90.0, -30.0
    w, d, h = 132.0, 88.0, 8.5
    x_right = x0 + w                                   # 222.0: flat vertical scoring edge!
    p.prism("XY", 0.0, geo.rect((x0, y0), (x_right, y0 + d), 3.0), h, "Gauge plate")

    # 1. Back edge (ry = y0 + 81.0): Open-ended 90° V-trough exiting straight off the RIGHT edge (x_right)!
    #    - Permanent left end-wall at x_right - 75.0 (75 mm piston rod)
    #    - Drop-in `rod_stop` recesses at 62 mm (valve spindle) & 50 mm (5 mm crankshaft):
    #      slot left wall = x_right - L - STOP_T, right wall = x_right - L + 0.25 (slip fit).
    #      Pushing the brass rod left pins `rod_stop` solid against the left datum wall so its right
    #      stop face lands at EXACTLY x_right - L with zero clearance slop!
    ry = y0 + d - 7.0                                  # y0 + 81.0 (4 mm inside back edge -> square scoring face!)
    rod_75 = float(PISTON_ROD_LEN)                     # 75.0
    rod_62 = float(VALVE_SPINDLE_LEN)                  # 62.0
    rod_50 = float(SHAFT_Y[1] - SHAFT_Y[0])            # 50.0
    x_75 = x_right - rod_75                            # x0 + 57.0

    # 2. Row 1 (y0 + 64.0): M8x1.25 barb socket, 3 graded 685ZZ pockets, T (M3 tap), C (M3 clearance)
    r1_y = y0 + 64.0
    m8_x = x0 + 13.0
    brg_steps = [(-0.08, x0 + 36.0, "-.08"), (0.0, x0 + 56.0, "685ZZ"), (0.08, x0 + 76.0, "+.08")]
    tap_x, clr_x = x0 + 100.0, x0 + 116.0

    # 3. Row 2 (y0 + 46.5): 4 graded EYE holes (spin loose fit_pin!) + 3 graded 5C holes (5 mm shaft!)
    r2_y = y0 + 46.5
    eye_steps = [
        (EYE - 0.10, x0 + 24.0),
        (EYE,        x0 + 38.0),
        (EYE + 0.10, x0 + 52.0),
        (EYE + 0.20, x0 + 66.0),
    ]
    c5_steps = [
        (CLAMP5 - 0.10, x0 + 90.0),
        (CLAMP5,        x0 + 104.0),
        (CLAMP5 + 0.10, x0 + 118.0),
    ]

    # 4. Row 3 (y0 + 30.5): 3 graded 4R holes (4 mm running rod) + 4P + 4C + captive M3 NUT slot on right edge
    r3_y = y0 + 30.5
    r4_steps = [
        (RUN4 - 0.10, x0 + 24.0),
        (RUN4,        x0 + 38.0),
        (RUN4 + 0.10, x0 + 52.0),
    ]
    p4_x, c4_x = x0 + 72.0, x0 + 88.0

    # 5. Front edge (y = y0, perpendicular to edge!): 4 separate shallow open-edge V-grooves (ZERO tweezers!)
    v_grooves = [
        ("M3x8",   x0 + 17.0,  8.0, 1.8, False),
        ("M3x12",  x0 + 47.0, 12.0, 1.8, False),
        ("M3x16",  x0 + 80.0, 16.0, 1.8, False),
        ("#6x3/4", x0 + 113.0, 19.05, 2.0, True),
    ]

    # Engrave ALL crisp labels while top face is one unbroken flat plane!
    labels = [
        ("ROD JIG", 2.8, x0 + 23.0, ry),
        ("75",      2.6, x_75 - 5.2, ry),
        ("62",      2.5, x_right - rod_62 - STOP_T / 2, ry - 7.5),
        ("50",      2.5, x_right - rod_50 - STOP_T / 2, ry - 7.5),
        ("SCORE ->", 2.4, x_right - 16.0, ry - 6.8),
        ("M8",      2.8, m8_x, r1_y - 7.4),
        ("T",       2.8, tap_x, r1_y - 5.0),
        ("C",       2.8, clr_x, r1_y - 5.0),
        ("EYE",     2.6, x0 + 10.5, r2_y),
        ("5C",      2.6, x0 + 78.5, r2_y),
        ("4R",      2.6, x0 + 10.5, r3_y),
        ("4P",      2.6, p4_x, r3_y - 5.2),
        ("4C",      2.6, c4_x, r3_y - 5.2),
        ("NUT",     2.6, x0 + w - 14.5, r3_y),
    ]
    for _, bx, lbl in brg_steps:
        labels.append((lbl, 2.4, bx, r1_y - 8.2))
    for dia, ex in eye_steps:
        labels.append(("%.2f" % float(dia), 2.3, ex, r2_y - 5.6))
    for dia, cx in c5_steps:
        labels.append(("%.2f" % float(dia), 2.3, cx, r2_y - 5.6))
    for dia, rx in r4_steps:
        labels.append(("%.2f" % float(dia), 2.3, rx, r3_y - 5.2))
    for lbl, gx, gl, _, _ in v_grooves:
        labels.append((lbl, 2.5, gx, y0 + gl + 3.2))

    engrave(p, h, labels, (x0 + 6.0, y0 + 6.0), mode="deboss", depth=ENGRAVE_D)

    # Cut Row 1: M8x1.25 socket, 3 graded 685ZZ pockets, T, C
    p.hole("XY", 0.0, (m8_x, r1_y), 6.8, h, "M8x1.25 socket")
    p.thread((m8_x + 3.4, r1_y, h / 2), THREAD_IN, "M8x1.25 thread")
    for k, (delta, bx, _) in enumerate(brg_steps):
        p.hole("XY", h, (bx, r1_y), BRG[1] + BRG_FIT + delta, 5.0, "685ZZ pocket %d" % (k + 1), "negative")
        p.hole("XY", 0.0, (bx, r1_y), 8.2, h, "685ZZ push-out %d" % (k + 1))
    p.hole("XY", 0.0, (tap_x, r1_y), TAP, h, "M3 tap")
    p.hole("XY", 0.0, (clr_x, r1_y), CLR, h, "M3 clearance")

    # Cut Row 2: 4 graded EYE holes & 3 graded 5C holes
    for k, (dia, ex) in enumerate(eye_steps):
        p.hole("XY", 0.0, (ex, r2_y), dia, h, "Graded EYE %d" % (k + 1))
    for k, (dia, cx) in enumerate(c5_steps):
        p.hole("XY", 0.0, (cx, r2_y), dia, h, "Graded 5C %d" % (k + 1))

    # Cut Row 3: 3 graded 4R holes, 4P, 4C & right-edge captive M3 nut slot
    for k, (dia, rx) in enumerate(r4_steps):
        p.hole("XY", 0.0, (rx, r3_y), dia, h, "Graded 4R %d" % (k + 1))
    p.hole("XY", 0.0, (p4_x, r3_y), PRESS4, h, "4 mm press")
    p.hole("XY", 0.0, (c4_x, r3_y), CLAMP4, h, "4 mm clamp")
    p.cut("XY", h - NUT_T - 1.5, geo.rect((x_right - 8.5, r3_y - NUT_AF / 2),
                                          (x_right + 0.5, r3_y + NUT_AF / 2), 0.0),
          NUT_T, "M3 nut slot test")

    # Cut Front Edge: 4 separate shallow open-ended 90° V-grooves perpendicular to y = y0!
    for lbl, gx, gl, gd, is_flathead in v_grooves:
        v_prof = [(gx - gd - 0.1, h + 0.1), (gx + gd + 0.1, h + 0.1), (gx, h - gd)]
        p.cut("XZ", y0 - 0.5, geo.rounded(v_prof, 0.0), gl + 0.5, "Screw V-groove " + lbl)
        if is_flathead:
            cs_prof = [(gx - 3.9, h + 0.1), (gx + 3.9, h + 0.1), (gx, h - 3.8)]
            p.cut("XZ", y0 - 0.5, geo.rounded(cs_prof, 0.0), 2.5, "Flathead notch " + lbl)

    # Cut Back Edge: Open-ended 90° brass-rod V-trough exiting off the RIGHT edge (x_right)!
    # Centers both 4 mm & 5 mm brass rods cleanly; push rod left against 75 mm end wall (or drop-in
    # `rod_stop` in 62 / 50 slot) and score flush against the right face of the gauge!
    vd = 3.8
    rod_v = [(ry - vd - 0.1, h + 0.1), (ry + vd + 0.1, h + 0.1), (ry, h - vd)]
    p.cut("YZ", x_75, geo.rounded(rod_v, 0.0), rod_75 + 1.0, "Rod 90-deg V-trough (75 mm)")

    # Two drop-in square recesses for `rod_stop` at 62 mm & 50 mm (5.0 mm deep -> bridges below V-apex!)
    for mark_mm in (rod_62, rod_50):
        sx0 = x_right - mark_mm - STOP_T
        sx1 = x_right - mark_mm + 0.25
        p.cut("XY", h, geo.rect((sx0, ry - (STOP_W + 0.4) / 2),
                                (sx1, ry + (STOP_W + 0.4) / 2), 0.3),
              5.0, "Rod stop recess %d mm" % int(mark_mm), "negative")

    p.write((x0 + 40.0, y0 + 20.0, 0.0),
            "flat on its bottom (all graded diameters, screw V-grooves & open-ended rod scoring trough up); no supports")


def rod_stop():
    """Drop-in 5.0 mm thick T-shaped PLA stop block for fit_gauge's 62 mm & 50 mm brass-rod scoring slots.
    Prints flat on its 5.0 mm thickness (exact 25 x 0.20 mm layers -> +/-0.05 mm thickness accuracy,
    layers run continuously from plug into handle, 100% support-free!). Drops straight into either
    recess; pushing the brass rod left pins it solid against the left datum wall so you score flush
    against fit_gauge's right edge with zero measurement slop!"""
    p = Part("rod_stop", "Rod length drop-in stop", "brass")
    cx, cy = 236.0, 48.0
    hw_plug = STOP_W / 2.0                             # 5.2 mm (10.4 mm plug fits 10.8 mm recess)
    hw_tab = hw_plug + 2.8                             # 8.0 mm (16.0 mm wide easy finger grip rests on top!)
    t_prof = [
        (cx - hw_plug, cy - 5.0), (cx + hw_plug, cy - 5.0),
        (cx + hw_plug, cy),       (cx + hw_tab,  cy),
        (cx + hw_tab,  cy + 8.0), (cx - hw_tab,  cy + 8.0),
        (cx - hw_tab,  cy),       (cx - hw_plug, cy),
    ]
    p.prism("XY", 0.0, geo.rounded(t_prof, [0.4, 0.4, 0.4, 0.6, 1.5, 1.5, 0.6, 0.4]), STOP_T, "T-stop")
    p.write((cx, cy + 3.0, 0.0), "flat on its 5.0 mm face; drops into fit_gauge 62 & 50 mm slots; no supports")


def fit_pin():
    """Separate loose Ø 5.50 mm printed pivot boss on a finger-grip handle — pick it up and spin it
    directly inside the 4 graded EYE holes on fit_gauge to pick your exact zero-reamer eye_d!"""
    p = Part("fit_pin", "Loose pivot pin tester", "steel")
    cx, cy = 236.0, -18.0
    p.disc("XY", 0.0, (cx, cy), 13.0, 3.2, "Finger grip")
    p.disc("XY", 3.2, (cx, cy), PIN, 9.5, "Pivot boss pin")
    p.hole("XY", 3.2 + 9.5 + 0.1, (cx, cy), TAP, 8.0, "M3 tap test", "negative")
    p.write((cx + 4.0, cy, 0.0), "standing on its finger-grip base; no supports. Spin in fit_gauge EYE row")


def fit_bore():
    """Separate 10 mm tall Ø 24 mm cutaway cylinder bore test ring (sliced at 0.12 mm like cylinder):
    drop the Plate 1 `piston` straight through it to verify `piston_gap` BEFORE printing cylinder!"""
    p = Part("fit_bore", "Cylinder bore fit ring", "steel")
    cx, cy = 242.0, 16.0
    r_bore = BORE / 2.0
    r_out = r_bore + 3.5
    p.disc("XY", 0.0, (cx, cy), 2.0 * r_out, 10.0, "Bore ring")
    p.hole("XY", -0.1, (cx, cy), BORE, 10.2, "24 mm test bore")
    p.cut("XY", -0.1, geo.rect((cx - r_out - 1.0, cy - r_out - 1.0), (cx + r_out + 1.0, cy + Y_FACE), 0.0),
          10.2, "Cutaway flat")
    p.write((cx, cy + r_bore + 1.5, 0.0), "flat on end (0.12 mm layers, matching cylinder); drop piston inside to verify fit")


def window_gasket_template():
    """Reusable 2 mm rigid cutting template for hand-cutting the window gasket from rubber/paper sheet."""
    p = Part("window_gasket_template", "Window gasket cutting template", "brass")
    cx_orig = 0.5 * (WIN_X[0] + WIN_X[1])
    cz_orig = 0.5 * (WIN_Z[0] + WIN_Z[1])
    ox, oy = 300.0, 0.0
    dx, dy = ox - cx_orig, oy - cz_orig
    w = WIN_X[1] - WIN_X[0]
    h = WIN_Z[1] - WIN_Z[0]

    p.prism("XY", 0.0, geo.rect((ox - w / 2, oy - h / 2), (ox + w / 2, oy + h / 2), 0.5), TPL_T, "Template")
    engrave(p, TPL_T, [
        ("WINDOW", 4.0, ox, oy + 5.0),
        ("GASKET", 4.0, ox, oy - 1.5),
        ("CUT SLOTS", 2.6, ox, oy - 8.5),
    ], (ox, oy - 14.0), mode="deboss", depth=ENGRAVE_D)

    def mp(x, z):
        return (x + dx, z + dy)

    chains = [
        ("Bottom-left slot",  [mp(-162.0, 57.5), mp(-184.5, 57.5), mp(-184.5, 69.0)]),
        ("Top-left slot",     [mp(-184.5, 73.0), mp(-184.5, 83.0), mp(-178.5, 88.0), mp(-178.5, 115.5), mp(-162.0, 115.5)]),
        ("Top-right slot",    [mp(-158.0, 115.5), mp(-141.5, 115.5), mp(-141.5, 88.0), mp(-135.5, 83.0), mp(-135.5, 73.0)]),
        ("Bottom-right slot", [mp(-135.5, 69.0), mp(-135.5, 57.5), mp(-158.0, 57.5)]),
    ]
    for nm, pts in chains:
        p.cut("XY", -0.1, geo.bar(pts, KNIFE_SLOT, 1.0, ("round", "round")), TPL_T + 0.2, nm)

    p.write((ox, oy - 14.0, 0.0), "flat (engraving up); trace outside & cut through inner knife slots; no supports")


def head_gasket_template():
    """Reusable 2 mm rigid cutting & hole-punch template for the cylinder head gasket (18.65 x 72.5 mm)."""
    p = Part("head_gasket_template", "Head gasket cutting template", "brass")
    y_orig_min, y_orig_max = Y_FACE + 0.05, Y_BACK - 0.3
    z_orig_min, z_orig_max = 47.5, 120.0
    w = y_orig_max - y_orig_min
    h = z_orig_max - z_orig_min
    ox, oy = 350.0, 0.0
    dx = ox - 0.5 * (y_orig_min + y_orig_max)
    dy = oy - 0.5 * (z_orig_min + z_orig_max)

    def mp(y, z):
        return (y + dx, z + dy)

    p.prism("XY", 0.0, geo.rect((ox - w / 2, oy - h / 2), (ox + w / 2, oy + h / 2), 1.0), TPL_T, "Template")
    engrave(p, TPL_T, [
        ("HEAD",   3.2, ox, 73.0 + dy),
        ("GASKET", 2.8, ox, 67.5 + dy),
        ("INLET",  2.2, ox + 1.5, 100.5 + dy),
    ], (ox, 62.0 + dy), mode="deboss", depth=ENGRAVE_D)

    p.hole("XY", -0.1, [mp(y, z) for y, z in CAP_SCREWS], CLR, TPL_T + 0.2, "Cap screw punch holes")
    p.hole("XY", -0.1, mp(INLET_Y, INLET_Z), 5.8, TPL_T + 0.2, "Air inlet punch hole")

    p.write((ox, 62.0 + dy, 0.0), "flat (engraving up); trace outside & mark/punch 5 bolt holes + inlet; no supports")


def build():
    fit_gauge()
    rod_stop()
    fit_pin()
    fit_bore()
    window_gasket_template()
    head_gasket_template()
