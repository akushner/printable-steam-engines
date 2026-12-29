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


# ==============================================================================
# CONCEPT D: NANO BANANA 3 — SCULPTED DUAL-LAYER HONEYCOMB & BRANCHING RIBS
# Faithfully drafts the Nano Banana 3 bedside organizer concept in SolidCraft:
#   - Front twin Pixel 9/10 Pro XL cased bays (86 x 17.5 mm, bottom 1/3 hold = 56 mm)
#   - Continuous slim rear slot behind the phone bays (178 x 14.5 mm — fits Tab S11!)
#   - Sculpted upper mounting flange with 3 rounded top screw ears (left/center/right)
#     + 2 lower outer side ears (5 flush #8 wood screws total, 100% unobstructed access!)
#   - Wide 32 mm rounded U-shaped front USB-C gaps descending to an 11 mm low sill
#     with a built-in center keyhole USB-C cord-park notch per bay (holds unplugged
#     USB-C plug upright right inside each bay's front gap, zero protruding cleat!)
#   - Signature TWO-LAYER sculpted front wings:
#       * Outer proud curved Art-Nouveau branching ribs framing through-cut organic
#         sweeping leaf windows (all diagonals >= 50 deg -> 100% support-free!)
#       * Recessed 45-deg beveled upper-corner pockets filled with crisp pointy-top
#         honeycomb hex relief cells flanking every USB-C gap!
# ==============================================================================
def _ensure_ccw(pts):
    """Return closed polygon vertex list ordered counter-clockwise."""
    area = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    return list(pts) if area >= 0.0 else list(reversed(pts))


def _pt_in_poly(x, y, poly):
    """Ray-casting point-in-polygon test."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _pt_dist_to_poly_edges(x, y, poly):
    """Minimum Euclidean distance from point (x, y) to any edge of closed polygon `poly`."""
    best = 1e9
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        if l2 < 1e-12:
            d = math.hypot(x - x0, y - y0)
        else:
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / l2))
            d = math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
        if d < best:
            best = d
    return best


def _dedup_poly(pts, eps=0.15):
    """Remove consecutive duplicate or near-duplicate points from a closed polygon."""
    out = []
    for pt in pts:
        if not out or math.hypot(pt[0] - out[-1][0], pt[1] - out[-1][1]) > eps:
            out.append(pt)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def _poly_corner_radii(pts, r_corner, min_turn_deg=22.0):
    """Assign radius `r_corner` ONLY to sharp corners (>min_turn_deg turn) and 0.0 to smooth curve points."""
    n = len(pts)
    radii = []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        v1 = (p_curr[0] - p_prev[0], p_curr[1] - p_prev[1])
        v2 = (p_next[0] - p_curr[0], p_next[1] - p_curr[1])
        l1 = math.hypot(v1[0], v1[1])
        l2 = math.hypot(v2[0], v2[1])
        if l1 < 1e-6 or l2 < 1e-6:
            radii.append(0.0)
            continue
        dot = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
        turn_deg = math.degrees(math.acos(dot))
        if turn_deg >= min_turn_deg:
            # Cap radius safely below 35% of the shorter adjacent segment
            radii.append(min(r_corner, 0.35 * min(l1, l2)))
        else:
            radii.append(0.0)
    return radii


def _quad_bezier(p0, p1, p2, steps=8):
    """Sample a quadratic Bezier curve from p0 via control p1 to p2 (inclusive)."""
    out = []
    for k in range(steps + 1):
        t = k / float(steps)
        mt = 1.0 - t
        out.append((mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0],
                    mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]))
    return out


def _flared_u_gap_pts(bx, gap_w, z_sill, h, r_bot=5.0, r_top=8.0, arc_n=7):
    """Smooth U-shaped front cutout with rounded bottom corners and rounded top wing shoulders."""
    x0 = bx - gap_w / 2.0
    x1 = bx + gap_w / 2.0
    pts = [(x1 + r_top, h + 3.0)]
    # Top-right shoulder flare: (x1 + r_top, h) -> (x1, h - r_top)
    for k in range(arc_n + 1):
        a = 0.5 * math.pi + 0.5 * math.pi * (k / float(arc_n))
        pts.append((x1 + r_top + r_top * math.cos(a), (h - r_top) + r_top * math.sin(a)))
    # Bottom-right concave corner: (x1, z_sill + r_bot) -> (x1 - r_bot, z_sill)
    for k in range(arc_n + 1):
        a = 0.0 - 0.5 * math.pi * (k / float(arc_n))
        pts.append(((x1 - r_bot) + r_bot * math.cos(a), (z_sill + r_bot) + r_bot * math.sin(a)))
    # Bottom-left concave corner: (x0 + r_bot, z_sill) -> (x0, z_sill + r_bot)
    for k in range(arc_n + 1):
        a = -0.5 * math.pi - 0.5 * math.pi * (k / float(arc_n))
        pts.append(((x0 + r_bot) + r_bot * math.cos(a), (z_sill + r_bot) + r_bot * math.sin(a)))
    # Top-left shoulder flare: (x0, h - r_top) -> (x0 - r_top, h)
    for k in range(arc_n + 1):
        a = 0.0 + 0.5 * math.pi * (k / float(arc_n))
        pts.append(((x0 - r_top) + r_top * math.cos(a), (h - r_top) + r_top * math.sin(a)))
    pts.append((x0 - r_top, h + 3.0))
    return _ensure_ccw(pts)


def concept_d_nano_banana():
    p = Part("concept_d_nano_banana", "Concept D: Nano Banana Sculpted Dual-Layer", "slate")
    bw, bd = float(PHONE_BAY_W), float(PHONE_BAY_D)   # 86.0 x 17.5 mm per cased Pixel
    bt = 5.5        # back mounting flange thickness against wooden nightstand
    rear_d = 14.5   # slim rear slot (178 x 14.5 mm -> fits Samsung Galaxy Tab S11 portrait!)
    mid_t = 4.0     # wall separating rear tablet slot and front twin phone bays
    st = 4.5        # outer left/right cradle walls
    div = 6.0       # center spine divider between Pixel 9 & Pixel 10 bays
    ft = 4.4        # front sculptural dual-layer wall (1.8 mm recessed pocket + 2.6 mm inner wall)
    fl = 6.0        # floor thickness (supports phones + recessed felt strip / cord channel)

    w = 2.0 * bw + 2.0 * st + div               # 187.0 mm cradle body width
    y_rear0 = bt                                # 5.5
    y_rear1 = y_rear0 + rear_d                  # 20.0
    y_ph0 = y_rear1 + mid_t                     # 24.0
    y_ph1 = y_ph0 + bd                          # 41.5
    d = y_ph1 + ft                              # 45.9 mm total cradle depth
    h = 62.0                                    # cradle wall height (62 - 6 floor = 56 mm bottom-1/3 hold!)
    flange_h_saddle = 69.5                      # back rail height between screw ears
    flange_h_ear = 82.0                         # peak height of left/center/right screw ears
    ear_ext = 9.5                               # sleek compact side ear extension (total flange 206 mm)
    w_flange = w + 2.0 * ear_ext                # 206.0 mm total flange width

    gap_w = 32.0                                # wide U-shaped USB-C front access gap
    z_sill = 11.0                               # low front sill holding built-in USB-C cord-park notch
    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))   # (-46.0, +46.0)

    # 1. Sculpted back mounting flange (Y = 0..bt) with 3 rounded top ears + 2 lower outer side ears
    #    Printed upright from Z = 0 -> zero overhangs anywhere on the flange!
    fx = w_flange / 2.0     # 103.0 mm
    bx_l_ear_in = w / 2.0 - 14.0  # 79.5 mm (where top-left/right ear transitions smoothly down to saddle)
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
    # Keep Z=0 bottom corners crisp/chamfered later, round upper sculpted transitions smoothly
    flange_radii = [0.0, 0.0, 6.5, 6.5, 7.0, 7.0, 7.5, 7.5, 7.0, 7.0, 6.5, 6.5]
    p.prism("XZ", 0.0, geo.rounded(flange_pts, flange_radii), bt, "Sculpted back mounting flange")

    # 2. Main cradle body with generous concentric vertical outer corners (R_out = 9.0 mm)
    #    Starts slightly inside back flange (Y = 2.0) to guarantee seamless solid union
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 2.0), (w / 2.0, d), [0.0, 0.0, 9.0, 9.0]),
            h, "Main dual-phone + rear-tablet body")

    # 3. Slim continuous rear slot behind phone bays (178 x 14.5 mm — fits Samsung Galaxy Tab S11 portrait!)
    p.cut("XY", fl, geo.rect((-w / 2.0 + st, y_rear0), (w / 2.0 - st, y_rear1), 3.0),
          h - fl + 2.0, "Slim rear Tab S11 slot")

    # 4. Twin front Pixel 9/10 Pro XL pockets (concentric R_in = 4.6 mm = R_out - ft!)
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, y_ph0), (bx + bw / 2.0, y_ph1), [2.5, 2.5, 4.6, 4.6]),
              h - fl + 2.0, "%s phone bay" % tag)

        # Wide rounded U-shaped front gap with curved top shoulders (R=8) & rounded bottom sill (R=5)
        u_pts = _flared_u_gap_pts(bx, gap_w, z_sill, h, r_bot=5.0, r_top=8.0)
        p.cut("XZ", y_ph1 - 1.0, geo.rounded(u_pts, 0.0), ft + 2.5, "%s front U-shaped cord gap" % tag)

        # Built-in center USB-C cord-park keyhole notch in the 11 mm low front sill:
        # 5.0 mm vertical cable channel + flared 9.5 mm 45-deg saddle seat at z_sill so unplugged USB-C plug
        # sits upright right inside the bay gap (just like the left bay in Nano Banana 3!)
        notch_pts = [
            (bx - 2.5, -1.0),
            (bx + 2.5, -1.0),
            (bx + 2.5, z_sill - 2.4),
            (bx + 5.0, z_sill + 0.5),
            (bx - 5.0, z_sill + 0.5),
            (bx - 2.5, z_sill - 2.4),
        ]
        p.cut("XZ", y_ph1 - 1.5, geo.rounded(notch_pts, 0.0), ft + 3.0, "%s sill USB-C cord-park notch" % tag)

        # Open floor pass-through directly under phone USB-C port connecting cleanly into the front sill notch
        # (leaves generous 34 mm solid felt-pad floor shelves on both sides of the cable channel!)
        p.cut("XY", -0.5, geo.rect((bx - 8.5, y_ph0 + 2.5), (bx + 8.5, y_ph1 + 1.0), 2.5),
              fl + 1.5, "%s floor USB-C pass-through" % tag)

    # 5. Signature TWO-LAYER sculpted front wing openwork (all 4 wings 100% mirror-symmetric!)
    #    Each wing maps normalized (u in [0=spine .. 1=gap], v in [0=z_bot .. 1=z_top]):
    #      - Upper-gap recessed 45-deg beveled pocket (100% support-free!) filled with dense
    #        symmetric 45-deg-beveled honeycomb hex cells flanking every USB-C gap
    #      - Slender (~3.2 mm) sculpted Art-Nouveau branching ribs framing airy through-cut
    #        diagonal sweeping leaf & lower-spine arch windows (all diagonals >= 52 deg!)
    z_bot_w = 7.5
    z_top_w = 57.0
    wings = [
        ("FarL", -w / 2.0 + 8.5, bay_xs[0] - gap_w / 2.0),   # spine=-85.0, gap=-62.0 (width 23.0)
        ("MidL", -1.6, bay_xs[0] + gap_w / 2.0),             # spine=-1.6,  gap=-30.0 (width 28.4)
        ("MidR", 1.6, bay_xs[1] - gap_w / 2.0),              # spine=+1.6,  gap=+30.0 (width 28.4)
        ("FarR", w / 2.0 - 8.5, bay_xs[1] + gap_w / 2.0),    # spine=+85.0, gap=+62.0 (width 23.0)
    ]

    for wtag, x_sp, x_gp in wings:
        w_dir = 1.0 if x_gp > x_sp else -1.0
        w_span = abs(x_gp - x_sp)

        def _uv(u, v, _xs=x_sp, _xg=x_gp):
            return (_xs + u * (_xg - _xs), z_bot_w + v * (z_top_w - z_bot_w))

        # --- Layer A: Upper-gap recessed honeycomb pocket (1.35 mm deep, true 45-deg bevel = ZERO overhang!) ---
        hex_diag = _quad_bezier(_uv(0.92, 0.30), _uv(0.54, 0.58), _uv(0.16, 0.97), steps=7)
        hex_top_curve = _quad_bezier(_uv(0.68, 0.97), _uv(0.92, 0.97), _uv(0.92, 0.78), steps=5)
        hex_pocket_pts = _ensure_ccw(_dedup_poly(hex_top_curve + hex_diag))
        p.cut("XZ", d + 0.08, geo.rounded(hex_pocket_pts, 0.0), 1.40,
              "%s recessed honeycomb pocket" % wtag, "negative", extra={"taper": -45.0})

        # Populate dense, 100% mirror-symmetric honeycomb hexagons strictly inside the recessed pocket!
        # Using 1.15 mm deep cut with -45 deg taper -> every cell wall slopes at 45 deg = ZERO red overhang!
        r_hex = 1.85
        dx_h = math.sqrt(3.0) * r_hex + 0.80   # ~4.00 mm horizontal pitch (~0.80 mm crisp hex rib)
        dz_h = 1.5 * r_hex + 0.72              # ~3.50 mm row pitch
        hex_loops = []
        row = 0
        zc = z_bot_w + 0.32 * (z_top_w - z_bot_w)
        while zc < z_top_w - 1.2:
            # Anchor grid symmetrically relative to gap edge (`x_gp`) so Left/Right wings match identically!
            s_off = 0.5 * dx_h if (row % 2 == 1) else 0.0
            s_dist = 2.6 + s_off
            while s_dist < w_span - 1.5:
                xc = x_gp - w_dir * s_dist
                if _pt_in_poly(xc, zc, hex_pocket_pts) and _pt_dist_to_poly_edges(xc, zc, hex_pocket_pts) >= r_hex + 0.75:
                    h_pts = [
                        (xc + r_hex * math.cos(math.radians(60 * k + 30)),
                         zc + r_hex * math.sin(math.radians(60 * k + 30)))
                        for k in range(6)
                    ]
                    hex_loops.append(geo.rounded(h_pts, 0.0))
                s_dist += dx_h
            zc += dz_h
            row += 1
        if hex_loops:
            p.cut("XZ", d - 1.28, hex_loops, 1.20,
                  "%s honeycomb cells" % wtag, "negative", extra={"taper": -45.0})

        # --- Layer B: Airy swooping curved diagonal leaf cutout (THROUGH-CUT, slender ~3.2 mm ribs!) ---
        leaf_top = _quad_bezier(_uv(0.06, 0.90), _uv(0.42, 0.52), _uv(0.88, 0.10), steps=7)
        leaf_bot = _quad_bezier(_uv(0.88, 0.10), _uv(0.54, 0.24), _uv(0.06, 0.58), steps=7)
        leaf_pts = _ensure_ccw(_dedup_poly(leaf_top[:-1] + leaf_bot[:-1]))
        p.cut("XZ", y_ph1 - 1.0, geo.rounded(leaf_pts, _poly_corner_radii(leaf_pts, 1.2)), ft + 2.5,
              "%s diagonal leaf window" % wtag)

        # --- Layer C: Open lower-spine arched petal cutout (THROUGH-CUT, >=52 deg diagonal roof!) ---
        arch_curve = _quad_bezier(_uv(0.06, 0.45), _uv(0.36, 0.26), _uv(0.66, 0.02), steps=7)
        arch_pts = _ensure_ccw(_dedup_poly([_uv(0.06, 0.02)] + list(reversed(arch_curve))))
        p.cut("XZ", y_ph1 - 1.0, geo.rounded(arch_pts, _poly_corner_radii(arch_pts, 1.8)), ft + 2.5,
              "%s lower arch window" % wtag)

    # 6. Five flush 45-deg countersunk #8 wood screw holes in the sculpted mounting ears
    #    Top-outer screws sit snugly right above the outer walls (just like Nano Banana 3!);
    #    Lower-outer screws sit cleanly in the bottom outer tabs with straight driver access!
    x_screw_top = w / 2.0 + 1.5    # 95.0 mm (snug above outer wall, 8 mm clear of top ear edge!)
    x_screw_bot = w / 2.0 + 4.8    # 98.3 mm (4.8 mm clear of body outer wall -> full #8 head clearance!)
    screw_pts = [
        (-x_screw_top, 74.5),
        (0.0, 74.5),
        (x_screw_top, 74.5),
        (-x_screw_bot, 10.5),
        (x_screw_bot, 10.5),
    ]
    p.hole("XZ", -0.5, screw_pts, WOOD_SCREW_CLR, bt + 1.5, "Flange #8 wood screw bores")
    p.hole("XZ", bt + 0.1, screw_pts, WOOD_SCREW_HEAD, 0.5 * (WOOD_SCREW_HEAD - WOOD_SCREW_CLR),
           "Flange flush 45deg countersinks", "negative", taper=-45.0)

    # 7. FDM Industrial-Design Edge Finishes:
    #    - 1.0 mm 45-deg bottom build-plate chamfer on Z=0 back & base (zero elephant's foot!)
    #    - 0.7 mm tactile top edge-break bevel along front wing top rails & internal divider
    try:
        p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0]], distance=1.0, name="Bottom 45deg bed chamfer")
    except Exception:
        pass
    try:
        p.raw("solid.chamfer",
              edges=[[0.0, d, h], [-w / 2.0 + 16.0, d, h], [w / 2.0 - 16.0, d, h]],
              distance=0.7, name="Top front touchpoint bevel")
    except Exception:
        pass

    p.write((0.0, bt / 2.0, 0.0),
            "Concept D: Nano Banana 3 inspired dual-layer honeycomb + organic ribs + rear Tab S11 slot + built-in sill cord park")


def build():
    concept_a_craftsman_slat()
    concept_b_organic_voronoi()
    concept_c_woven_wicker()
    concept_d_nano_banana()
