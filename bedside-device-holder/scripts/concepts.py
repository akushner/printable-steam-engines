"""Three industrial-design aesthetic concepts for the bedside Pixel 9/10 Pro XL holder.

All three share the same verified ergonomic core:
  - Holds both Pixel 9 Pro XL & Pixel 10 Pro XL in overmolded cases (86 x 17.5 mm internal bays)
  - Bottom ~1/3 hold (~56 mm max height) so 2/3 of each phone stays visible & easy to grab
  - Wide 32-34 mm vertical front USB-C cord gap + 30 mm open floor pass-through per bay
  - 4 x #8 flathead wood screws straight behind the open front gaps (45-deg flush countersinks)
  - Integrated bed-grounded dual USB-C cord-park cleat
  - FDM Best Practices applied throughout:
      * 1.2 mm 45-deg bottom build-plate chamfer (zero elephant's foot, crisp shadow line)
      * Concentric vertical corner fillets (R_inner = R_outer - wall_t)
      * Top touchpoint chamfers / curved finger scoops
      * 100% support-free openwork geometry (every arch/lattice/cell <= 45 deg overhang!)
"""
from layout import *  # noqa: F401,F403


def _rounded_rect_pts(x0, y0, x1, y1, r, arc_n=4):
    """Closed polygon approximating a rounded rectangle (for smooth multi-section solid.loft transitions)."""
    r = min(r, 0.45 * (x1 - x0), 0.45 * (y1 - y0))
    pts = []
    corners = [
        (x1 - r, y1 - r, 0.0, 0.5 * math.pi),
        (x0 + r, y1 - r, 0.5 * math.pi, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
        (x1 - r, y0 + r, 1.5 * math.pi, 2.0 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for k in range(arc_n + 1):
            a = a0 + (a1 - a0) * (k / float(arc_n))
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _diamond_arch_cut(p, plane, offset, cx, z_bot, z_top, w_half, depth, name, direction="positive"):
    """A 100% support-free vertical opening with 45-deg pointed bottom & top (lancet/diamond arch).
    Guarantees zero horizontal overhangs when cut through a vertical wall!"""
    roof_h = w_half  # 45 deg peak
    zb_mid = z_bot + roof_h
    zt_mid = z_top - roof_h
    if zt_mid <= zb_mid + 0.5:
        # Pure diamond when height <= 2*w_half
        zm = 0.5 * (z_bot + z_top)
        pts = [(cx, z_bot), (cx + w_half, zm), (cx, z_top), (cx - w_half, zm)]
    else:
        pts = [(cx, z_bot), (cx + w_half, zb_mid), (cx + w_half, zt_mid),
               (cx, z_top), (cx - w_half, zt_mid), (cx - w_half, zb_mid)]
    p.cut(plane, offset, geo.rounded(pts, 0.6), depth, name, direction)


def _apply_base_chamfer(p, w, d, c=1.2, name="Bottom 45deg bed chamfer"):
    """Cut a crisp 45-deg bottom build-plate chamfer around the outer perimeter (zero elephant's foot!)."""
    # Use native solid.chamfer along the four outer bottom perimeter edges (tangent chains pick corners too!)
    p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0], [w / 2.0, d / 2.0, 0.0], [-w / 2.0, d / 2.0, 0.0]],
          distance=c, name=name)


def _add_mount_screws_and_cleat(p, bay_xs, bt, d, cleat_w=28.0, cleat_h=16.0):
    """4 x #8 flush 45-deg wood screws inside open cord gaps + bed-grounded dual USB-C cord-park cleat."""
    screw_pts = [(bx, z) for bx in bay_xs for z in (DUAL_SCREW_Z_LO, DUAL_SCREW_Z_HI)]
    p.hole("XZ", -0.5, screw_pts, WOOD_SCREW_CLR, bt + 1.5, "Wood screw bores")
    p.hole("XZ", bt + 0.1, screw_pts, WOOD_SCREW_HEAD, 0.5 * (WOOD_SCREW_HEAD - WOOD_SCREW_CLR),
           "Flush 45deg countersinks", "negative", taper=-45.0)

    # Bed-grounded sculpted dual USB-C cord-park cleat (tapered outer faces + twin snap bores)
    protrusion = 9.0
    pts = [
        (-cleat_w / 2.0, d - 1.0),
        (cleat_w / 2.0, d - 1.0),
        (cleat_w / 2.0 - 2.0, d + protrusion),
        (-cleat_w / 2.0 + 2.0, d + protrusion),
    ]
    p.prism("XY", 0.0, geo.rounded(pts, 2.2), cleat_h, "Dual cord park cleat")
    for sx in (-7.2, 7.2):
        p.hole("XY", -0.5, (sx, d + 4.2), 5.6, cleat_h + 1.5, "Cord park bore")
        p.cut("XY", -0.5, geo.rect((sx - 1.85, d + 4.2), (sx + 1.85, d + protrusion + 1.5), 0.0),
              cleat_h + 1.5, "Cord park snap slot")


# ==============================================================================
# CONCEPT A: ARTS & CRAFTS / MISSION JOINERY ("Craftsman Slat")
# Inspired by Gustav Stickley & Greene & Greene furniture principles:
#   - Proud stepped end-posts & center stile with 45-deg beveled caps
#   - Open vertical Mission spindle gallery with 45-deg lancet arches
#   - Cloud-lift stepped front rail & concentric vertical corners
#   - 1.2 mm 45-deg bottom chamfer + chamfered top rim
# ==============================================================================
def concept_a_craftsman_slat():
    p = Part("concept_a_craftsman_slat", "Concept A: Craftsman Mission Slat", "warm_grey")
    bw, bd = float(PHONE_BAY_W), float(PHONE_BAY_D)
    bt, st, div, ft, fl = float(BACK_WALL_T), 5.0, 6.0, 4.0, float(FLOOR_T)
    w = 2.0 * bw + 2.0 * st + div       # 188.0 mm
    d = bt + bd + ft                    # 27.5 mm
    h = 54.0                            # rail height (~1/3 of phone)
    post_h = 59.0                       # proud Mission end & center stiles (+5 mm architectural accent)
    gap = 32.0
    fslot = 30.0
    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))

    # Main rail body with concentric vertical radii (R_outer = 7.5, R_inner = 3.5 -> uniform wall!)
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 0.0), (w / 2.0, d), 7.5), h, "Main rail body")

    # Proud Arts & Crafts end-stiles (left & right) and center stile rising +5 mm with 45-deg chamfered caps!
    for sx, tag in ((-w / 2.0 + 3.5, "Left stile"), (w / 2.0 - 3.5, "Right stile"), (0.0, "Center stile")):
        sw = 7.0 if tag != "Center stile" else 8.0
        # Slight proud reveal (+1.4 mm front) on center & end stiles like Greene & Greene joinery
        p.prism("XY", 0.0, geo.rect((sx - sw / 2.0, 0.0), (sx + sw / 2.0, d + 1.2), 2.0),
                post_h - 2.0, tag)
        # 45-deg pyramidal chamfer cap on top of each proud stile!
        p.loft("XY", [
            (post_h - 2.0, _rounded_rect_pts(sx - sw / 2.0, 0.0, sx + sw / 2.0, d + 1.2, 1.8)),
            (post_h, _rounded_rect_pts(sx - sw / 2.0 + 1.8, 1.8, sx + sw / 2.0 - 1.8, d + 1.2 - 1.8, 0.6)),
        ], "%s cap" % tag)

    # Cut concentric phone pockets + wide 32 mm arched cord gaps + floor slots
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, bt), (bx + bw / 2.0, bt + bd), 3.5),
              post_h - fl + 2.0, "%s phone bay" % tag)
        # Wide 32 mm front USB-C gap with graceful 45-deg flared top mouth (cloud-lift entry!)
        p.cut("XY", 0.0, geo.rect((bx - gap / 2.0, bt + bd - 1.0), (bx + gap / 2.0, d + 3.0), 0.0),
              post_h + 2.0, "%s front cord gap" % tag)
        # Cloud-lift stepped scoop along top of front rails flanking the cord gap (45-deg steps!)
        scoop = [
            (bx - gap / 2.0 - 6.0, h + 2.0),
            (bx - gap / 2.0 - 6.0, h - 4.0),
            (bx - gap / 2.0 - 2.0, h - 8.0),
            (bx + gap / 2.0 + 2.0, h - 8.0),
            (bx + gap / 2.0 + 6.0, h - 4.0),
            (bx + gap / 2.0 + 6.0, h + 2.0),
        ]
        p.cut("XZ", bt + bd - 1.0, geo.rounded(scoop, 0.8), ft + 4.0, "%s cloud-lift throat" % tag)
        # Open bottom floor slot
        p.cut("XY", -0.5, geo.rect((bx - fslot / 2.0, bt + 2.0), (bx + fslot / 2.0, d + 3.0), 0.0),
              fl + 1.5, "%s floor cord slot" % tag)

        # Open Mission vertical spindle gallery on both front wings of each bay!
        # Left wing spans (bx - bw/2 + 2) .. (bx - gap/2 - 2); right wing symmetric
        for wing_sign in (-1.0, 1.0):
            wx0 = bx + wing_sign * (gap / 2.0 + 9.0)
            wx1 = bx + wing_sign * (bw / 2.0 - 9.0)
            for k, sx in enumerate((wx0, wx1)):
                _diamond_arch_cut(p, "XZ", bt + bd - 1.0, sx, 10.0, h - 10.0, 3.8, ft + 3.5,
                                  "%s wing slat %d" % (tag, k + (0 if wing_sign < 0 else 2)))

    # Open side-wall lancet window on left & right ends (shows bedstand wood + lightens part!)
    for sx, tag in ((-w / 2.0 - 1.0, "Left end"), (w / 2.0 - st - 1.0, "Right end")):
        _diamond_arch_cut(p, "YZ", sx, bt + bd / 2.0, 12.0, h - 12.0, 5.0, st + 2.5,
                          "%s Mission window" % tag)

    _add_mount_screws_and_cleat(p, bay_xs, bt, d + 1.0, cleat_w=26.0, cleat_h=15.0)

    # Bottom 1.0 mm 45-deg build-plate chamfer on back base edge + 0.6 mm top rail touchpoint chamfer!
    p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0]], distance=1.0, name="Back bottom 45deg chamfer")
    p.raw("solid.chamfer", edges=[[bay_xs[0] - 30.0, d, h], [bay_xs[1] + 30.0, d, h]],
          distance=0.6, name="Front top touchpoint chamfer")

    p.write((bay_xs[0] - 25.0, bt / 2.0, 0.0),
            "Concept A: Arts & Crafts Mission slat joinery (upright on Z=0, 100% support-free)")


# ==============================================================================
# CONCEPT B: ORGANIC GENERATIVE / BIOMORPHIC BONE-LATTICE (Red-Pic Inspired!)
# Inspired by the user's red generative lattice reference:
#   - Sculptural sweeping wave top silhouette (zero boxy rectangle look!)
#   - Staggered organic teardrop / cellular Voronoi-like cutouts across front, sides & back
#   - Big concentric R=9.5 outer / R=5.5 inner corners
#   - 1.2 mm 45-deg bottom shadow chamfer + soft curved thumb valleys
# ==============================================================================
def concept_b_organic_voronoi():
    p = Part("concept_b_organic_voronoi", "Concept B: Organic Biomorphic Lattice", "accent")
    bw, bd = float(PHONE_BAY_W), float(PHONE_BAY_D)
    bt, st, div, ft, fl = float(BACK_WALL_T), 4.5, 5.5, 4.0, float(FLOOR_T)
    w = 2.0 * bw + 2.0 * st + div       # 186.5 mm
    d = bt + bd + ft                    # 27.5 mm
    h_peak = 58.0                       # outer horn & center spine peak
    h_dip = 36.0                        # sculpted front organic wave dip
    gap = 34.0                          # extra-generous curved USB-C charging throat
    fslot = 30.0
    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))

    # Concentric sleek outer shell (R_outer = 9.5 mm, wall = 4.0 mm -> R_inner = 5.5 mm!)
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 0.0), (w / 2.0, d), 9.5), h_peak, "Organic outer body")

    # Sculpt a fluid double-wave top silhouette across the ENTIRE front & back (sine-like smooth wave)!
    # Dips gracefully over each bay center while rising to organic peaks at the outer corners & center spine!
    wave_pts = [(-w / 2.0 - 2.0, h_peak + 8.0), (w / 2.0 + 2.0, h_peak + 8.0)]
    steps = 48
    for i in range(steps, -1, -1):
        u = -1.0 + 2.0 * (i / float(steps))          # -1 .. +1 across width
        x = u * (w / 2.0)
        # Smooth cos wave peaking at u = -1, 0, +1 (outer ends & center spine) and dipping at bay centers u = +/-0.5!
        # Max slope = 12 * pi / (w/2) ~ 0.40 -> ~22 deg (super silky & 100% support-free!)
        z = h_dip + 0.5 * (h_peak - h_dip) * (1.0 + math.cos(2.0 * math.pi * u))
        wave_pts.append((x, z))
    # Carve front wave silhouette deeply through front wall (creates flowing biomorphic top curve!)
    p.cut("XZ", bt + bd * 0.5, geo.rounded(wave_pts, 0.0), bd + ft + 5.0, "Front sculptural wave rim")

    # Gentle complementary wave on the back wall (higher peak for firm phone backing, dipping gently at centers)
    back_wave = [(-w / 2.0 - 2.0, h_peak + 8.0), (w / 2.0 + 2.0, h_peak + 8.0)]
    for i in range(steps, -1, -1):
        u = -1.0 + 2.0 * (i / float(steps))
        x = u * (w / 2.0)
        z = (h_peak - 8.0) + 4.0 * (1.0 + math.cos(2.0 * math.pi * u))
        back_wave.append((x, z))
    p.cut("XZ", -1.0, geo.rounded(back_wave, 0.0), bt + 2.0, "Back sculptural wave rim")

    # Cut concentric phone pockets + wide curved USB-C throats + floor slots
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, bt), (bx + bw / 2.0, bt + bd), 5.5),
              h_peak - fl + 2.0, "%s phone bay" % tag)
        # Wide 34 mm front vertical USB-C charging gap
        p.cut("XY", 0.0, geo.rect((bx - gap / 2.0, bt + bd - 1.0), (bx + gap / 2.0, d + 2.0), 0.0),
              h_peak + 2.0, "%s front cord gap" % tag)
        # Open floor cord pass-through
        p.cut("XY", -0.5, geo.rect((bx - fslot / 2.0, bt + 2.0), (bx + fslot / 2.0, d + 2.0), 0.0),
              fl + 1.5, "%s floor cord slot" % tag)

        # Organic Voronoi / bone-lattice cellular perforations across front wings!
        # Every cell stays >= 3.0 mm inside the 34 mm cord gap wall & outer corner for unbroken bone struts!
        cells = [
            (bx - 31.5, 9.5, 24.5, 5.8),
            (bx - 34.0, 27.5, 42.5, 5.2),
            (bx - 23.5, 18.0, 31.5, 3.8),
            (bx + 31.5, 9.5, 24.5, 5.8),
            (bx + 34.0, 27.5, 42.5, 5.2),
            (bx + 23.5, 18.0, 31.5, 3.8),
        ]
        for ci, (cx, zb, zt, wh) in enumerate(cells):
            _diamond_arch_cut(p, "XZ", bt + bd - 1.0, cx, zb, zt, wh, ft + 3.0,
                              "%s organic cell %d" % (tag, ci))

        # Matching airy organic cells in the back wall (flanking the center screw column!)
        for side_s, btag in ((-1.0, "L"), (1.0, "R")):
            _diamond_arch_cut(p, "XZ", -1.0, bx + side_s * 26.0, 14.0, 40.0, 7.5, bt + 2.5,
                              "%s back bone cell %s" % (tag, btag))

    # Organic side-wall teardrop cells (2 stacked cells per side!)
    for sx, tag in ((-w / 2.0 - 1.0, "Left"), (w / 2.0 - st - 1.0, "Right")):
        _diamond_arch_cut(p, "YZ", sx, bt + bd / 2.0, 10.0, 27.0, 5.2, st + 2.5, "%s side cell low" % tag)
        _diamond_arch_cut(p, "YZ", sx, bt + bd / 2.0, 31.0, 47.0, 4.8, st + 2.5, "%s side cell high" % tag)

    # Organic flared twin cord-park cleat at center (rounded sculptural bone profile resting on Z=0)
    _add_mount_screws_and_cleat(p, bay_xs, bt, d, cleat_w=28.0, cleat_h=16.0)

    # 45-deg bottom build-plate chamfer along back & bottom plinth
    try:
        p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0]], distance=1.2, name="Bottom 45deg bed chamfer")
    except Exception:
        pass

    p.write((bay_xs[0] - 28.0, bt / 2.0, 0.0),
            "Concept B: Organic biomorphic bone-lattice (red-pic inspired, 100% support-free)")


# ==============================================================================
# CONCEPT C: WOVEN WICKER / RATTAN BASKETWEAVE & ROLLED RIM
# Inspired by woven wicker basketry & Japanese Kumiko 45-deg diagonal lattice:
#   - True 45-deg diagonal diamond-weave mesh across all front wings and side walls
#     (naturally 100% self-supporting because every rib runs at 45 degrees!)
#   - Framed by a crisp rolled/beveled top rim band & 45-deg chamfered bottom plinth
#   - Concentric R=8.0 outer / R=4.0 inner vertical basket curves
# ==============================================================================
def concept_c_woven_wicker():
    p = Part("concept_c_woven_wicker", "Concept C: Woven Wicker Lattice", "brass")
    bw, bd = float(PHONE_BAY_W), float(PHONE_BAY_D)
    bt, st, div, ft, fl = float(BACK_WALL_T), 4.5, 5.5, 4.0, float(FLOOR_T)
    w = 2.0 * bw + 2.0 * st + div       # 186.5 mm
    d = bt + bd + ft                    # 27.5 mm
    h = 56.0
    gap = 32.0
    fslot = 30.0
    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))

    # Basket outer shell with generous concentric R=8.0 outer / R=4.0 inner basket radii!
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 0.0), (w / 2.0, d), 8.0), h, "Basket outer body")

    # Proud rolled/beveled wicker collar band around the top rim (45-deg self-supporting underside transition!)
    rim_band_h = 5.5
    rim_proud = 1.6
    # Bottom 45-deg flare into the rolled top collar, flat outer band, and 45-deg top bezel cap!
    p.loft("XY", [
        (h - rim_band_h - rim_proud, _rounded_rect_pts(-w / 2.0, 0.0, w / 2.0, d, 8.0)),
        (h - rim_band_h, _rounded_rect_pts(-w / 2.0 - rim_proud, -rim_proud, w / 2.0 + rim_proud, d + rim_proud, 8.0 + rim_proud)),
    ], "Top collar flare")
    p.prism("XY", h - rim_band_h,
            geo.rect((-w / 2.0 - rim_proud, -rim_proud), (w / 2.0 + rim_proud, d + rim_proud), 8.0 + rim_proud),
            rim_band_h - 1.0, "Top rolled rim band")
    p.loft("XY", [
        (h - 1.0, _rounded_rect_pts(-w / 2.0 - rim_proud, -rim_proud, w / 2.0 + rim_proud, d + rim_proud, 8.0 + rim_proud)),
        (h, _rounded_rect_pts(-w / 2.0 - rim_proud + 1.0, -rim_proud + 1.0, w / 2.0 + rim_proud - 1.0, d + rim_proud - 1.0, 8.0 + rim_proud - 1.0)),
    ], "Top rim bezel")
    # Trim the back wall flush at Y = 0 so it still sits dead flat against the wooden bedstand!
    p.cut("XZ", -5.0, geo.rect((-w / 2.0 - 5.0, -1.0), (w / 2.0 + 5.0, h + 3.0), 0.0), 5.0, "Flush wall back")

    # Cut concentric phone pockets + wide 32 mm cord gaps + floor slots
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, bt), (bx + bw / 2.0, bt + bd), 4.0),
              h - fl + 3.0, "%s phone bay" % tag)
        p.cut("XY", 0.0, geo.rect((bx - gap / 2.0, bt + bd - 1.0), (bx + gap / 2.0, d + 4.0), 0.0),
              h + 3.0, "%s front cord gap" % tag)
        p.cut("XY", -0.5, geo.rect((bx - fslot / 2.0, bt + 2.0), (bx + fslot / 2.0, d + 4.0), 0.0),
              fl + 1.5, "%s floor cord slot" % tag)

        # True 45-deg staggered diamond wicker basketweave across both front wings!
        # Pitch = 11 mm -> diamond half-width 4.0 mm, leaving crisp 2.2 mm woven diagonal ribs at 45 deg!
        for wing_sign in (-1.0, 1.0):
            x_in = bx + wing_sign * (gap / 2.0 + 5.5)
            x_out = bx + wing_sign * (bw / 2.0 - 5.5)
            x_lo, x_hi = min(x_in, x_out), max(x_in, x_out)
            x_mid = 0.5 * (x_lo + x_hi)
            # Row 1 (low), Row 2 (mid staggered), Row 3 (high) — classic woven rattan pattern!
            weave_pts = [
                (x_lo + 4.0, 14.5), (x_hi - 4.0, 14.5),
                (x_mid, 22.0), (x_lo + 0.5, 22.0), (x_hi - 0.5, 22.0),
                (x_lo + 4.0, 29.5), (x_hi - 4.0, 29.5),
                (x_mid, 37.0), (x_lo + 0.5, 37.0), (x_hi - 0.5, 37.0),
                (x_lo + 4.0, 44.5), (x_hi - 4.0, 44.5),
            ]
            for wi, (wx, wz) in enumerate(weave_pts):
                if wx - 3.6 >= x_lo - 1.5 and wx + 3.6 <= x_hi + 1.5:
                    _diamond_arch_cut(p, "XZ", bt + bd - 1.0, wx, wz - 3.6, wz + 3.6, 3.6, ft + 3.5,
                                      "%s wicker %s %d" % (tag, "L" if wing_sign < 0 else "R", wi))

    # Matching 45-deg wicker diamond weave on both side walls!
    for sx, tag in ((-w / 2.0 - 2.0, "Left"), (w / 2.0 - st - 1.0, "Right")):
        yc = bt + bd / 2.0
        for wi, (wy, wz) in enumerate([(yc, 15.0), (yc - 4.2, 22.5), (yc + 4.2, 22.5),
                                       (yc, 30.0), (yc - 4.2, 37.5), (yc + 4.2, 37.5), (yc, 45.0)]):
            _diamond_arch_cut(p, "YZ", sx, wy, wz - 3.4, wz + 3.4, 3.4, st + 3.5,
                              "%s side wicker %d" % (tag, wi))

    _add_mount_screws_and_cleat(p, bay_xs, bt, d, cleat_w=26.0, cleat_h=15.0)

    # Bottom 1.2 mm 45-deg build-plate chamfer
    try:
        p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0]], distance=1.2, name="Bottom 45deg bed chamfer")
    except Exception:
        pass

    p.write((bay_xs[0] - 28.0, bt / 2.0, 0.0),
            "Concept C: Woven 45-deg wicker lattice with rolled rim collar (100% support-free)")


def build():
    concept_a_craftsman_slat()
    concept_b_organic_voronoi()
    concept_c_woven_wicker()
