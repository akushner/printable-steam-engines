"""Bedside device holder parts (v1 initial draft for interactive review & hot-reload iteration):
1. dual_phone_cradle   — Pixel 9 Pro XL + Pixel 10 Pro XL (overmolded cases), bottom 1/3 hold, wide front cord gap
2. tablet_cradle_s11   — Modular Samsung Galaxy Tab S11 (11") bedside cradle (parameterized for exact case dimensions)
3. cord_keeper_clip    — Snap-in dual USB-C cord park cleat so cords never drop behind the bedstand
4. drill_template_jig  — 3 mm bedside wood-screw alignment & pilot-drill template
"""
from layout import *  # noqa: F401,F403


def dual_phone_cradle():
    """Twin-bay bedside holder (v2) for Pixel 9 Pro XL + Pixel 10 Pro XL in overmolded cases.
    - 100% support-free upright on Z = 0 (no fillet on bottom bed face for maximum bed adhesion!)
    - Bottom 1/3 cradle (56 mm tall) leaves top 2/3 of each phone visible & easy to grab.
    - Widened 32 mm (1.26 in) front vertical USB-C cord gap + 30 mm floor pass-through per bay.
    - 4 x #8 flathead wood-screw holes aligned straight behind the open 32 mm gaps with 45-deg flush countersinks.
    - Support-free 45-deg swept center dual USB-C cord-park cleat resting on Z = 0 (zero red overhangs!)."""
    p = Part("dual_phone_cradle", "Dual phone cradle (Pixel 9/10 Pro XL)", "slate")
    w = float(DUAL_W)
    d = float(DUAL_D)
    h = float(CRADLE_H)
    bt = float(BACK_WALL_T)
    div = float(DIVIDER_T)
    bw = float(PHONE_BAY_W)
    bd = float(PHONE_BAY_D)
    fl = float(FLOOR_T)
    gap = float(CORD_GAP_W)
    fslot = float(FLOOR_SLOT_W)

    # Outer shell block standing upright on Z = 0 (flat bottom, no bottom fillet!)
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 0.0), (w / 2.0, d), 3.0), h, "Outer body")

    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        # Main phone pocket (open top, phone rests on Z = fl)
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, bt), (bx + bw / 2.0, bt + bd), 2.5),
              h - fl + 1.0, "%s phone bay" % tag)
        # Gentle 45-deg top lead-in bevel on inner pocket mouth so phones guide in smoothly in the dark!
        lead = 1.6
        p.cut("XY", h - lead, geo.rect((bx - bw / 2.0 - lead, bt - lead),
                                       (bx + bw / 2.0 + lead, bt + bd + lead), 2.5),
              lead + 1.0, "%s top entry lead-in" % tag)
        # Widened 32 mm vertical front cord-access gap right through the front retaining wall!
        p.cut("XY", 0.0, geo.rect((bx - gap / 2.0, bt + bd - 1.0), (bx + gap / 2.0, d + 1.0), 0.0),
              h + 1.0, "%s front cord gap" % tag)
        # Open bottom floor slot directly under USB-C port so cord drops straight through
        p.cut("XY", -0.5, geo.rect((bx - fslot / 2.0, bt + 2.0), (bx + fslot / 2.0, d + 1.0), 0.0),
              fl + 1.5, "%s floor cord slot" % tag)

    # 4 x #8 flathead wood-screw holes aligned straight inside the open 32 mm front gaps (zero driver occlusion!)
    # Self-supporting 45-deg countersink cones keep screw heads flush behind the phone cases!
    screw_pts = [(bx, z) for bx in bay_xs for z in (DUAL_SCREW_Z_LO, DUAL_SCREW_Z_HI)]
    p.hole("XZ", -0.5, screw_pts, WOOD_SCREW_CLR, bt + 1.5, "Wood screw bores")
    p.hole("XZ", bt + 0.1, screw_pts, WOOD_SCREW_HEAD, 0.5 * (WOOD_SCREW_HEAD - WOOD_SCREW_CLR),
           "Flush 45deg countersinks", "negative", taper=-45.0)

    # 100% support-free dual USB-C cord-park cleat on the center front face, swept down to Z = 0 on the bed!
    # Built as a tapered front block resting flat on Z = 0..16 mm (0 overhangs!) with twin snap-in cable slots
    cleat_w = 28.0
    cleat_protrusion = 9.5
    p.prism("XY", 0.0, geo.rect((-cleat_w / 2.0, d - 1.0), (cleat_w / 2.0, d + cleat_protrusion), 2.0),
            16.0, "Support-free dual cord park cleat")
    for sx in (-7.5, 7.5):
        p.hole("XY", -0.5, (sx, d + 4.5), 5.6, 17.5, "Cord park bore")
        p.cut("XY", -0.5, geo.rect((sx - 1.85, d + 4.5), (sx + 1.85, d + cleat_protrusion + 1.0), 0.0),
              17.5, "Cord park snap slot")

    p.write((0.0, bt / 2.0, 0.0), "upright on Z=0; 100% support-free v2 (32 mm cord gaps, flush countersinks, dual cord park)")


def tablet_cradle_s11():
    """Modular bedside cradle for Samsung Galaxy Tab S11 (11", parameterized for exact case measurements later).
    Mounts cleanly below or beside the dual phone cradle on the wooden bedstand."""
    p = Part("tablet_cradle_s11", "Tablet cradle (Samsung Galaxy Tab S11)", "accent")
    w = float(TAB_W)
    d = float(TAB_D)
    h = float(TAB_CRADLE_H)
    bt = float(BACK_WALL_T)
    bw = float(TAB_BAY_W)
    bd = float(TAB_BAY_D)
    fl = float(FLOOR_T)
    gap = float(TAB_CORD_GAP_W)

    p.prism("XY", 0.0, geo.rect((-w / 2.0, 0.0), (w / 2.0, d), 3.5), h, "Outer body")
    # Main tablet pocket (bottom 1/3 hold)
    p.cut("XY", fl, geo.rect((-bw / 2.0, bt), (bw / 2.0, bt + bd), 2.5), h - fl + 1.0, "Tablet pocket")
    # Wide front vertical USB-C charging slot + floor pass-through
    p.cut("XY", 0.0, geo.rect((-gap / 2.0, bt + bd - 1.0), (gap / 2.0, d + 1.0), 0.0), h + 1.0, "Front cord gap")
    p.cut("XY", -0.5, geo.rect((-gap / 2.0, bt + 2.0), (gap / 2.0, d + 1.0), 0.0), fl + 1.5, "Floor cord slot")

    # 4 wood-screw mounting holes with 45-deg self-supporting countersinks
    screw_pts = [(-62.0, 38.0), (-22.0, 38.0), (22.0, 38.0), (62.0, 38.0)]
    p.hole("XZ", -0.5, screw_pts, WOOD_SCREW_CLR, bt + 1.5, "Wood screw bores")
    p.hole("XZ", bt + 0.1, screw_pts, WOOD_SCREW_HEAD, 0.5 * (WOOD_SCREW_HEAD - WOOD_SCREW_CLR),
           "Countersink cones", "negative", taper=-45.0)

    p.write((0.0, bt / 2.0, 0.0), "upright on Z=0; 100% support-free; edit tab_bay_w/tab_bay_d once case is measured")


def cord_keeper_clip():
    """Standalone snap-in dual USB-C cord keeper cleat: screws right under the cradle on the bedstand
    so both Pixel charging cables park right at fingertip height when unplugged."""
    p = Part("cord_keeper_clip", "Dual USB-C cord keeper clip", "brass")
    w, d, h = CLIP_W, CLIP_D, CLIP_H
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 0.0), (w / 2.0, d), 2.5), h, "Clip body")
    # Twin vertical USB-C cable capture pockets (5.6 mm bore + 3.6 mm front snap neck)
    for sx in (-12.5, 12.5):
        p.hole("XY", -0.5, (sx, d - 5.5), CABLE_BORE_D, h + 1.0, "Cable bore")
        p.cut("XY", -0.5, geo.rect((sx - CABLE_SLOT_NECK / 2.0, d - 5.5),
                                   (sx + CABLE_SLOT_NECK / 2.0, d + 1.0), 0.0), h + 1.0, "Cable entry slot")
    # Center #8 countersunk wood screw hole
    p.hole("XZ", -0.5, (0.0, h / 2.0), WOOD_SCREW_CLR, d + 1.0, "Mount screw bore")
    p.hole("XZ", d + 0.1, (0.0, h / 2.0), WOOD_SCREW_HEAD, 0.5 * (WOOD_SCREW_HEAD - WOOD_SCREW_CLR),
           "Mount countersink", "negative", taper=-45.0)
    p.write((0.0, 4.0, 0.0), "flat on Z=0; 100% support-free; parks 2 USB-C plugs at fingertip reach")


def drill_template_jig():
    """Bedside pilot-drill & leveling template matching Concept D3's exact 5-screw sculpted back flange!
    - Dimensions: 218.0 x 82.0 x 3.2 mm (flat on Z=0, prints in ~20 min)
    - 5 x 3.2 mm (1/8") pilot-drill guide holes matching Concept D3's 3 upper + 2 lower #8 wood screws:
        * Top row (Y = 74.5 mm): X = -101.0, 0.0, +101.0 mm (202.0 mm outer pitch)
        * Bottom row (Y = 10.5 mm): X = -104.3, +104.3 mm (208.6 mm outer pitch, 64.0 mm vertical spacing)
    - Straight bottom edge for a torpedo level + twin lightening windows for fast printing & pencil alignment."""
    p = Part("drill_template_jig", "Bedstand 5-hole drill template jig (Concept D3)", "warm_grey")
    w = 199.0                   # Concept D3 body width (190 mm rear Tab S11 + 2 * 4.5 mm side walls)
    ear_ext = 9.5
    w_flange = w + 2.0 * ear_ext   # 218.0 mm
    fx = w_flange / 2.0            # 109.0 mm
    flange_h_saddle = 69.5
    flange_h_ear = 82.0
    bx_l_ear_in = w / 2.0 - 14.0
    jig_t = 3.2

    flange_pts = [
        (-fx, 0.0),
        (fx, 0.0),
        (fx, flange_h_ear),
        (bx_l_ear_in + 4.0, flange_h_ear),
        (bx_l_ear_in - 9.0, flange_h_saddle),
        (17.0, flange_h_saddle),
        (9.5, flange_h_ear),
        (-9.5, flange_h_ear),
        (-17.0, flange_h_saddle),
        (-(bx_l_ear_in - 9.0), flange_h_saddle),
        (-(bx_l_ear_in + 4.0), flange_h_ear),
        (-fx, flange_h_ear),
    ]
    flange_radii = [2.0, 2.0, 6.5, 6.5, 7.0, 7.0, 7.5, 7.5, 7.0, 7.0, 6.5, 6.5]
    p.prism("XY", 0.0, geo.rounded(flange_pts, flange_radii), jig_t, "Sculpted D3 template plate")

    # Twin generous lightening windows (saves filament & lets you check pencil/stud marks cleanly!)
    p.cut("XY", -0.5, geo.rect((-82.0, 12.0), (-14.0, 56.0), 5.0), jig_t + 1.0, "Left lightening window")
    p.cut("XY", -0.5, geo.rect((14.0, 12.0), (82.0, 56.0), 5.0), jig_t + 1.0, "Right lightening window")

    # Exact 5 x 3.2 mm (1/8") pilot drill guides matching Concept D3's #8 wood screw flange
    x_screw_top = w / 2.0 + 1.5    # 101.0 mm
    x_screw_bot = w / 2.0 + 4.8    # 104.3 mm
    pts = [
        (-x_screw_top, 74.5),
        (0.0, 74.5),
        (x_screw_top, 74.5),
        (-x_screw_bot, 10.5),
        (x_screw_bot, 10.5),
    ]
    p.hole("XY", -0.5, pts, 3.2, jig_t + 1.0, "5x 3.2mm pilot drill guides")
    p.write((0.0, 4.0, 0.0), "flat on Z=0; 3.2 mm thick 5-hole bedside drill template matching Concept D3")


def build():
    dual_phone_cradle()
    tablet_cradle_s11()
    cord_keeper_clip()
    drill_template_jig()
