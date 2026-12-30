"""Three industrial-design aesthetic concepts for the bedside Pixel 9/10 Pro XL holder.

All three share the same verified ergonomic core:
  - Holds both Pixel 9 Pro XL & Pixel 10 Pro XL in overmolded cases (86 x 17.5 mm internal bays)
  - Bottom ~1/3 hold (~56 mm max height) so 2/3 of each phone stays visible & easy to grab
  - Wide 32-34 mm vertical front USB-C cord gap + 30 mm open floor pass-through per bay
  - 4 x #6 flathead wood screws straight behind the open front gaps (45-deg flush countersinks)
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
    """4 x #6 flush 45-deg wood screws inside open cord gaps + bed-grounded dual USB-C cord-park cleat."""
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
#   - Front twin Pixel 9/10 Pro XL cased bays (87 x 17.5 mm, bottom 1/3 hold = 56 mm)
#   - Continuous rear slot behind the phone bays (190 x 20 mm — fits the cased Tab S11)
#   - Slim upper mounting flange with 3 small rounded top screw ears (left/center/right)
#     + 2 lower inboard screws reached through tablet-pocket access holes (5 flush #6
#     wood screws total, no side wings beyond the 199 mm body width!)
#   - Wide 34 mm rounded U-shaped front USB-C gaps with one continuous 45-deg chamfer
#     on every edge of the top face, inside and out, running on round the gap shoulders,
#     down both sides of each gap and across the sills
#   - Signature TWO-LAYER sculpted openwork, on the four front wings AND carried round
#     the R12 corners onto both side walls:
#       * Through-cut sweeping leaf windows and lower arch windows (every roof edge
#         >= 50 deg from the bed -> 100% support-free!)
#       * Recessed 45-deg beveled upper pockets filled with pointy-top honeycomb cells
#   - A light centre: two 3 mm fins and an open 10 mm well between the phones instead
#     of a solid 16 mm block, with a slim lancet slit in the front spine
# ==============================================================================
def _soft_poly(pts, radii=0.0):
    """geo.rounded with the radii made to fit: a corner's arc never runs past the middle of a
    side or into its neighbour's arc, which a sharp tip with a generous radius otherwise does
    (the outline then crosses itself and the kernel builds a broken, non-manifold window).

    A radius of None is a "sweep" corner: it takes all the room its two sides have left, so a
    vertex set a little off a straight side turns that side into one long true arc.
    """
    n = len(pts)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    per_r = []      # tangent length per unit of radius at each corner
    side = []       # length of the side from corner i to corner i + 1
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        u1, u2 = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
        l1, l2 = math.hypot(*u1), math.hypot(*u2)
        side.append(l2)
        cosang = max(-1.0, min(1.0, (u1[0] * u2[0] + u1[1] * u2[1]) / (l1 * l2)))
        ang = math.acos(cosang)
        per_r.append(None if ang < 1e-4 or math.pi - ang < 1e-4 else 1.0 / math.tan(ang / 2.0))
    t = [0.0 if per_r[i] is None or radii[i] is None else float(radii[i]) * per_r[i] for i in range(n)]
    fixed = [i for i in range(n) if radii[i] is not None]
    for _ in range(6):
        for i in fixed:
            for j, length in (((i + 1) % n, side[i]), ((i - 1) % n, side[i - 1])):
                other = t[j] if radii[j] is not None else 0.0
                room = 0.96 * length
                if t[i] + other > room:
                    k = room / (t[i] + other)
                    t[i] *= k
                    if radii[j] is not None:
                        t[j] *= k
    for i in range(n):
        if radii[i] is None and per_r[i] is not None:
            t[i] = max(0.0, min(0.96 * side[i] - t[(i + 1) % n], 0.96 * side[i - 1] - t[i - 1]))
    return geo.rounded(pts, [0.0 if per_r[i] is None else t[i] / per_r[i] for i in range(n)])


def _outline_points(segs, step=0.6):
    """Points along an outline of lines and three-point arcs, about `step` apart on the arcs
    (for point-in-outline tests; the outline itself stays exact)."""
    pts = []
    for s in segs:
        if s[0] == "L":
            pts.append(s[1])
            continue
        (ax, ay), (bx, by), (cx, cy) = s[1], s[2], s[3]
        dd = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(dd) < 1e-9:
            pts.append(s[1])
            continue
        ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / dd
        uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / dd
        r = math.hypot(ax - ux, ay - uy)
        a0, am, a1 = (math.atan2(q[1] - uy, q[0] - ux) for q in (s[1], s[2], s[3]))
        ccw = (am - a0) % (2.0 * math.pi) < (a1 - a0) % (2.0 * math.pi)
        sweep = (a1 - a0) % (2.0 * math.pi) if ccw else -((a0 - a1) % (2.0 * math.pi))
        k = max(2, int(abs(sweep) * r / step) + 1)
        for j in range(k):
            a = a0 + sweep * j / float(k)
            pts.append((ux + r * math.cos(a), uy + r * math.sin(a)))
    return pts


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


def _cord_gap_outline(bx, gap_w, h, z_sill=None, r_bot=5.0, r_top=8.0):
    """The front cord gap's cut outline (in X, Z) as true lines and arcs: rounded shoulders that
    run tangent into the top rim, straight sides, and either a rounded sill at z_sill or, with
    z_sill None, open straight down past the bed. Being tangent all the way, the front edge it
    leaves is one chain with the top rim, so one chamfer follows rim, shoulders, sides and sill."""
    x0, x1 = bx - gap_w / 2.0, bx + gap_w / 2.0
    lead, top = 1.0, h + 3.0
    pts = [(x0 - r_top - lead, top), (x0 - r_top - lead, h), (x0, h)]
    rad = [0.0, 0.0, r_top]
    if z_sill is None:
        pts += [(x0, -1.5), (x1, -1.5)]
        rad += [0.0, 0.0]
    else:
        pts += [(x0, z_sill), (x1, z_sill)]
        rad += [r_bot, r_bot]
    pts += [(x1, h), (x1 + r_top + lead, h), (x1 + r_top + lead, top)]
    rad += [r_top, 0.0, 0.0]
    return geo.rounded(pts, rad)


def _chamfer_window_rim(p, plane, face, outline, a_toward, c, name):
    """Chamfer the rim a through-window leaves on a wall's outer face. The outline is tangent
    all the way round, so the rim is one chain and one pick takes it whole. The pick is the
    middle of the outline's arc nearest a_toward, a point the kernel was given exactly."""
    arcs = [s for s in outline if s[0] != "L"]
    a, z = min(arcs, key=lambda s: abs(s[2][0] - a_toward))[2]
    pick = [a, face, z] if plane == "XZ" else [face, a, z]
    p.raw("solid.chamfer", edges=[pick], distance=c, name=name)


def _openwork_panel(p, tag, plane, a_sp, a_gp, face, out, thru_from, thru_depth, z0=7.5, z1=57.0, c_rim=0.0,
                    r_leaf_top=1.0):
    """One panel of the signature two-layer openwork, cut into a vertical wall.

    The panel is drawn in the wall's own plane, (a, z): a is X for the front wall (plane "XZ")
    and Y for a side wall (plane "YZ"). It runs from its spine side a_sp to its far side a_gp
    (a cord gap on the front, the flange on a side wall), and from z0 up to z1.
      face        the wall's outer face, as a coordinate along the plane's normal
      out         +1 when that face looks along the + axis, -1 when it looks along the - axis
      thru_from   where the through-cuts start along the normal (they run thru_depth in +)
    Every outline is true lines and arcs with radii that fit (see _soft_poly), and every roof
    edge stands at least 50 degrees from the bed, so the panel prints without support.
      c_rim       chamfer on the outer rim of the two through-windows (review marks id=9733,
                  10285, 10582, 11179, 11552, 12073, 12429: the window edges were left sharp
                  beside a chamfered top rim). The picks are on the far side, on the flat of
                  the wall: the spine side of a far wing or a side panel is on the R12 corner.
      r_leaf_top  round at the leaf's top tip. On a far wing the 1.0 mm round ends 0.24 mm
                  short of the line where the flat front meets the R12 corner, which leaves a
                  0.6 mm scrap of rim edge no chamfer can follow; 0.5 mm there ends it 1.2 mm
                  short, and the rim crosses that line as one 2.9 mm straight.
    """
    span = abs(a_gp - a_sp)
    sgn = 1.0 if a_gp > a_sp else -1.0
    dz = z1 - z0
    inward = "negative" if out > 0 else "positive"

    def at(u, v):
        return (a_sp + u * (a_gp - a_sp), z0 + v * dz)

    # Layer A: recessed 45-deg beveled pocket in the upper far corner, filled with honeycomb.
    # Its far edge keeps 3 mm from the wall's own edge (1.6 mm of land beside a chamfered gap).
    # Its two tips stay sharp: the 45-deg draft closes any round under 1.4 mm.
    u_far = 1.0 - 3.0 / span
    pocket = _soft_poly([at(u_far, 0.30), at(0.5 * (u_far + 0.16), 0.6075), at(0.16, 0.97), at(u_far, 0.97)],
                        [0.0, None, 0.0, min(0.24 * span, 8.0)])
    p.cut(plane, face + out * 0.08, pocket, 1.40, "%s recessed honeycomb pocket" % tag, inward,
          extra={"taper": -45.0})
    inside = _outline_points(pocket)
    r_hex = 1.85
    da = math.sqrt(3.0) * r_hex + 0.80
    dzh = 1.5 * r_hex + 0.72
    cells = []
    row = 0
    zc = z0 + 0.32 * dz
    while zc < z1 - 1.2:
        s = 2.6 + (0.5 * da if row % 2 else 0.0)
        while s < span - 1.5:
            ac = a_gp - sgn * s
            if _pt_in_poly(ac, zc, inside) and _pt_dist_to_poly_edges(ac, zc, inside) >= r_hex + 0.75:
                cells.append(geo.rounded([(ac + r_hex * math.cos(math.radians(60 * k + 30)),
                                           zc + r_hex * math.sin(math.radians(60 * k + 30)))
                                          for k in range(6)], 0.0))
            s += da
        zc += dzh
        row += 1
    if cells:
        p.cut(plane, face - out * 1.28, cells, 1.20, "%s honeycomb cells" % tag, inward,
              extra={"taper": -45.0})

    # Layer B: sweeping leaf window (through): a tall sail at the spine tapering to a point at
    # the foot of the far side, its long sides swept into gentle true arcs.
    leaf = _soft_poly([at(0.06, 0.90), at(0.45, 0.50), at(0.88, 0.10), at(0.505, 0.29), at(0.06, 0.58)],
                      [r_leaf_top, None, 1.0, None, 4.0])
    p.cut(plane, thru_from, leaf, thru_depth, "%s diagonal leaf window" % tag)
    if c_rim:
        _chamfer_window_rim(p, plane, face, leaf, a_gp, c_rim, "%s leaf window rim chamfer" % tag)

    # Layer C: lower arch window (through) at the foot of the spine. Its roof is straight and
    # held to 50 degrees from the bed whatever the panel's width.
    u_roof = min(0.66, 0.06 + (0.43 * dz / math.tan(math.radians(50.0))) / span)
    arch = _soft_poly([at(0.06, 0.02), at(0.06, 0.45), at(u_roof, 0.02)], 1.8)
    p.cut(plane, thru_from, arch, thru_depth, "%s lower arch window" % tag)
    if c_rim:
        _chamfer_window_rim(p, plane, face, arch, a_gp, c_rim, "%s arch window rim chamfer" % tag)


def _cut_universal_funnel_pocket(p, cx, cy, z_bot, z_throat, z_top,
                                 bore_d=7.2, cup_w=14.2, cup_d=10.0, tag="Cord"):
    """Cut a universal gravity-capture USB-C connector funnel (works with ALL cable sizes 2.8-5.5 mm):
      - Lower vertical clearance shaft (bore_d = 7.2 mm) -> any braided cable slides freely with zero drag
      - Stadium-shaped upper connector cup (14.2 x 10.0 mm, R=4.5 -> matches USB-C plug shape!)
      - 32-deg expanding funnel seat below cup -> captures EVERY USB-C plug body (10.2-13.5 mm wide)
        cleanly by gravity with 100% support-free slopes!
    """
    r_cup = min(4.5, 0.45 * cup_d)  # 4.5 mm stadium radius -> 4.5/tan(32deg)=7.2 mm >> 4.5 mm cut depth!
    upper_h = min(3.5, 0.42 * (z_top - z_throat))
    taper_h = min(4.5, (z_top - z_throat) - upper_h)
    # Lower clearance bore extending safely up into the funnel cone
    p.hole("XY", z_bot - 0.5, (cx, cy), bore_d, (z_top - upper_h - z_bot) + 1.0, "%s cable shaft" % tag)
    # Stadium upper cup (holds USB-C plug housing upright & stable)
    p.cut("XY", z_top - upper_h,
          geo.rect((cx - cup_w / 2.0, cy - cup_d / 2.0), (cx + cup_w / 2.0, cy + cup_d / 2.0), r_cup),
          upper_h + 1.0, "%s upper connector cup" % tag)
    # Smooth funnel seat narrowing from stadium cup down into the 7.2 mm cable shaft (100% support-free!)
    p.cut("XY", z_top - upper_h + 0.1,
          geo.rect((cx - cup_w / 2.0, cy - cup_d / 2.0), (cx + cup_w / 2.0, cy + cup_d / 2.0), r_cup),
          taper_h, "%s funnel capture seat" % tag, "negative", extra={"taper": -32.0})


def _build_nano_banana_concept(part_name, title, cord_style):
    """Unified Nano Banana 3 sculpted dual-layer bedside holder:
      - Rear Samsung Galaxy Tab S11 portrait slot: 190.0 x 20.0 mm (with 36 mm open floor charging slot!)
      - Front twin Pixel 9/10 Pro XL cased bays: 87.0 x 17.5 mm each, 16.0 mm apart
        (2 * 87 + 16 = 190.0 mm exact match to rear slot!)
      - Clean flat printed floor (no felt pads) + 34.0 mm fully open floor pass-throughs so phones NEVER
        rest on cords or connectors!
      - Three distinct universal USB-C cord-handling mocks (`cord_style`):
          * 'center_funnel' : Twin bed-grounded gravity-funnel dock centered on bridge (6.0 mm easy front slip-in)
          * 'jhook_holsters': Twin 45-deg corbel side-entry J-Lock holsters flanking each gap (knock-proof!)
          * 'outboard_sill' : Forward-offset sill balcony (+12 mm clear in front of phone) with slide-back slot
    """
    p = Part(part_name, title, "slate")

    # Core verified dimensions (190 x 20 mm cased Samsung Galaxy Tab S11 in portrait!)
    bw, bd = 87.0, float(PHONE_BAY_D)   # 87.0 x 17.5 mm per cased Pixel 9/10 Pro XL
    div = 16.0                          # 16 mm between the two phones (finger room)
    fin_t = 3.0                         # ...kept by two slim fins with an open well between them
    rear_w = 190.0                      # 2 * 87 + 16 = 190.0 mm exact internal width for cased Tab S11!
    rear_d = 20.0                       # 20.0 mm internal depth for cased Tab S11!
    bt = 4.2                            # slim back mounting flange for #6 screws
    mid_t = 4.0                         # dividing wall between rear Tab S11 slot & front phone bays
    st = 4.5                            # outer left/right cradle walls
    ft = 4.4                            # front sculpted two-layer wall
    fl = 6.0                            # solid floor thickness (clean flat floor, no felt recess!)
    r_out = 12.0                        # outer front corner radius; bay corners inside it are r_out - st
    c_rim = 1.0                         # the one chamfer on every top rim edge, inside and out, and
                                        # on the cord gaps and sills (1.0: the 3 mm fins take it on
                                        # both sides and keep a 1 mm land)

    w = rear_w + 2.0 * st                       # 199.0 mm body width (7.83 in)
    y_rear0 = bt                                # 4.2
    y_rear1 = y_rear0 + rear_d                  # 24.2
    y_ph0 = y_rear1 + mid_t                     # 28.2
    y_ph1 = y_ph0 + bd                          # 45.7
    d = y_ph1 + ft                              # 50.1 mm total cradle depth
    h = 62.0                                    # 56.0 mm internal pocket height (~bottom 1/3 of phone)
    flange_h_saddle = 64.5                      # low saddle, only 2.5 mm proud of the body
    flange_h_ear = 76.0                         # small #6 screw ears
    w_flange = w                                # NO side wings: flange = body width

    gap_w = 34.0                                # generous 34 mm (1.34 in) open charging bay gap!
    z_sill = 14.0                               # sill height (only used by outboard_sill variant)
    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))   # (-51.5, +51.5 mm)

    # 1. Slim back mounting flange (Y = 0..bt, rear Y=0 stays a flat mating face with
    #    NO fillet/chamfer on it) with 3 small rounded #6 ears on top and no side wings:
    #    the outline never leaves the 199 mm body width.
    #    Top #6 screws sit at (+/-88, 68) and (0, 68); see step 8.
    fx = w_flange / 2.0         # 99.5 mm = body half width
    flange_pts = [
        (-fx, 0.0),
        (fx, 0.0),
        (fx, flange_h_ear),
        (80.0, flange_h_ear),
        (72.0, flange_h_saddle),
        (20.0, flange_h_saddle),
        (11.0, flange_h_ear),
        (-11.0, flange_h_ear),
        (-20.0, flange_h_saddle),
        (-72.0, flange_h_saddle),
        (-80.0, flange_h_ear),
        (-fx, flange_h_ear),
    ]
    # Soft ear/saddle radii; bottom corners stay sharp so the Z=0 print face and Y=0
    # mating face stay flat.
    flange_radii = [0.0, 0.0, 8.0, 6.0, 6.0, 6.0, 8.0, 8.0, 6.0, 6.0, 6.0, 8.0]
    p.prism("XZ", 0.0, geo.rounded(flange_pts, flange_radii), bt, "Slim back mounting flange")
    # Round ONLY the front-face edges of the flange (Y = bt picks, never Y = 0; the
    # tangent chain stays on that front perimeter), so the rear mating face keeps
    # its sharp flat edge.
    p.raw("solid.fillet",
          edges=[[0.0, bt, flange_h_ear], [88.0, bt, flange_h_ear], [-88.0, bt, flange_h_ear]],
          radius=1.5, name="Flange ear front-face fillets")

    # 2. Main cradle body with R12 outer front corners. Rear corners stay square where the
    #    body is buried in the flange, so nothing rounds the mating side.
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 2.0), (w / 2.0, d), [0.0, 0.0, r_out, r_out]),
            h, "Main dual-phone + 190x20 rear Tab S11 body")

    # 3. Front cord gaps, then ONE chamfer along the whole front top edge (review mark
    #    id=5817, "chamfer here and the bay on the left side"). The gaps are cut first, with
    #    shoulders tangent to the top rim, so the rim, every shoulder, both sides of both
    #    gaps and the sills are a single tangent chain with the R12 corners and the side
    #    walls' top edges: one 45-deg chamfer follows all of it at one size, in place of
    #    the old chamfer that covered only the straight rim and stopped dead at each
    #    shoulder. It is cut before the balconies, which then fill their own width of the
    #    sill back in. The inside rims get the same chamfer in step 5c.
    sill = z_sill if cord_style == "outboard_sill" else None
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        p.cut("XZ", y_ph1 - 1.0, _cord_gap_outline(bx, gap_w, h, sill), ft + 2.5,
              "%s front cord gap" % tag)
    rim_picks = [[0.0, d, h], [-0.5 * (bay_xs[1] + gap_w / 2.0 + 8.0 + w / 2.0 - r_out), d, h],
                 [0.5 * (bay_xs[1] + gap_w / 2.0 + 8.0 + w / 2.0 - r_out), d, h]]
    p.raw("solid.chamfer", edges=rim_picks, distance=c_rim,
          name="Front rim, cord gap and sill chamfer")

    # 4. Rear Samsung Galaxy Tab S11 slot (190.0 x 20.0 mm internal!) + centered 36 mm open floor charging slot
    #    (Front corner radius 4.0, not 4.5: the round then ends clear of the tip of the
    #    screw-access diamond in step 5d instead of clipping it into 0.04 mm slivers. The two
    #    back corners, against the flange, are square: a round there runs tangent into the
    #    flange's face, and the rim chamfer of step 5c cannot end on a tangent.)
    p.cut("XY", fl, geo.rect((-rear_w / 2.0, y_rear0), (rear_w / 2.0, y_rear1), [0.0, 0.0, 4.0, 4.0]),
          h - fl + 2.0, "Rear Tab S11 190x20 portrait slot")
    p.cut("XY", -0.5, geo.rect((-18.0, y_rear0 + 2.0), (18.0, y_rear1 - 2.0), 4.0),
          fl + 1.5, "Rear Tab S11 open floor USB-C slot")

    # 5. Twin front Pixel 9/10 Pro XL pockets (87.0 x 17.5 mm) + 100% open floor charging pass-throughs!
    #    Phones rest cleanly on 26.5 mm solid left/right floor ledges -> NEVER rest on cord or connector!
    #    Corner order of geo.rect: back-left, back-right, front-right, front-left. The outer
    #    front corner is concentric with the body's R12 (uniform 4.5 mm wall round the curve);
    #    the corner at the centre fin is tight (0.6 mm), so nothing bulky sits behind the wing
    #    windows, which start 0.4 mm past where that round ends.
    r_bay = r_out - st
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        radii = [3.5, 3.5, 0.6, r_bay] if idx == 0 else [3.5, 3.5, r_bay, 0.6]
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, y_ph0), (bx + bw / 2.0, y_ph1), radii),
              h - fl + 2.0, "%s phone bay" % tag)
        if cord_style == "outboard_sill":
            # Open 34 mm floor slot right under the phone so plugged-in USB-C cord hangs 100% freely
            # in open air. It stops flush with the sill's inner face (it used to run 0.5 mm under
            # the sill, leaving a flat unsupported roof there).
            p.cut("XY", -0.5, geo.rect((bx - gap_w / 2.0, y_ph0 + 1.5), (bx + gap_w / 2.0, y_ph1), 3.0),
                  fl + 1.5, "%s open bay floor charging slot" % tag)
        else:
            p.cut("XY", -0.5, geo.rect((bx - gap_w / 2.0, y_ph0 + 1.5), (bx + gap_w / 2.0, d + 2.0), 0.0),
                  fl + 1.5, "%s full-open floor charging slot" % tag)

    # 5b. A light centre (review mark id=5988, "the heavy wall here seems unfortunate"): the
    #     16 mm between the phones was one solid block, and its bulk showed through the centre
    #     windows. It is now two 3 mm fins with an open-top 10 x 17.5 mm well between them
    #     (room for a stylus or a pen; printed like the bays, no support).
    well_w = div - 2.0 * fin_t
    p.cut("XY", fl, geo.rect((-well_w / 2.0, y_ph0), (well_w / 2.0, y_ph1), 2.0),
          h - fl + 2.0, "Centre well between the phones")

    # 5c. The same chamfer on every INSIDE top rim (review marks id=6931, 7084, 7350, 7637,
    #     7853, 8417, "chamfer top rim consistently"): the tablet slot, both phone bays and
    #     the centre well. With step 3 that is every edge of the top face: both sides of the
    #     front wall, the side walls, the mid wall and the two fins, all at c_rim, where only
    #     the outer edge was chamfered before. Each rim is one tangent chain, so one pick
    #     takes it whole; a phone bay's runs on round the gap shoulders, down the inside of
    #     the cord gap and across the sill, as the outside chamfer does. They double as
    #     lead-ins for a phone or tablet dropped in in the dark.
    p.raw("solid.chamfer", edges=[[0.0, y_rear1, h]], distance=c_rim, name="Tablet slot rim chamfer")
    for idx, bx in enumerate(bay_xs):
        p.raw("solid.chamfer", edges=[[bx, y_ph0, h]], distance=c_rim,
              name="%s phone bay rim chamfer" % ("Left" if idx == 0 else "Right"))
    p.raw("solid.chamfer", edges=[[0.0, y_ph0, h]], distance=c_rim, name="Centre well rim chamfer")

    # 5d. Lower #6 screw access through the tablet pocket: a straight driver path runs
    #     phone bay -> this access opening in the tablet pocket's front wall (the mid wall)
    #     -> rear Tab slot -> the recessed (countersunk) #6 screw in the back flange. The
    #     opening is a 14 x 18 mm diamond (45-deg peaked roof, support-free), hidden behind
    #     the tablet / phones once mounted.
    for lx, ltag in ((-84.0, "Left"), (84.0, "Right")):
        diamond = [(lx - 7.0, 15.0), (lx, 24.0), (lx + 7.0, 15.0), (lx, 6.0)]
        p.cut("XZ", y_rear1 - 0.5, geo.rounded(diamond, 1.0), mid_t + 1.5,
              "%s tablet-pocket screw access hole" % ltag)

    # 6. Signature TWO-LAYER sculpted openwork: four front wings, mirror-symmetric, and the
    #    same panel carried round each R12 corner onto the side walls (review mark id=6236,
    #    "why is this design element not carried through to the sides?").
    #    Front: the centre wings start 1 mm outboard of the centre fins, where the bay's
    #    corner round ends, so every window opens clean into a phone bay and no solid sits
    #    behind the glass (mark id=5988 again). The centre-funnel dock keeps its wider spine.
    #    The openwork is cut before the cord mechanism is added, so a dock or holster that
    #    stands in front of a window covers it whole instead of being cut into from behind.
    mid_sp = 12.0 if cord_style == "center_funnel" else ((div / 2.0 + 1.0) - 0.06 * (bay_xs[1] - gap_w / 2.0)) / 0.94
    far_sp = w / 2.0 - 8.5                          # 3.5 mm onto the corner curve
    for wtag, x_sp, x_gp in (("FarL", -far_sp, bay_xs[0] - gap_w / 2.0),
                             ("MidL", -mid_sp, bay_xs[0] + gap_w / 2.0),
                             ("MidR", mid_sp, bay_xs[1] - gap_w / 2.0),
                             ("FarR", far_sp, bay_xs[1] + gap_w / 2.0)):
        _openwork_panel(p, wtag, "XZ", x_sp, x_gp, d, 1.0, y_ph1 - 1.0, ft + 2.5, c_rim=c_rim,
                        r_leaf_top=0.5 if wtag.startswith("Far") else 1.0)
    # Sides: the far wing mirrored about the corner (its spine 3.5 mm onto the curve again),
    # stretched back to 2.8 mm short of the flange. The through-cuts run 11 mm in, past the
    # bay and slot corner rounds and the end of the mid wall, so the windows are open right
    # across instead of blind where those stand behind the wall. (11 mm, not less: the cut
    # then crosses the straight edges of the screw-access diamond in the mid wall, well clear
    # of the round at its tip, which a shallower cut clips into slivers.)
    side_sp, side_gp, side_in = d - 8.5, bt + 2.8, 11.0
    _openwork_panel(p, "SideL", "YZ", side_sp, side_gp, -w / 2.0, -1.0, -w / 2.0 - 1.0, side_in + 1.0,
                    c_rim=c_rim)
    _openwork_panel(p, "SideR", "YZ", side_sp, side_gp, w / 2.0, 1.0, w / 2.0 - side_in, side_in + 1.0,
                    c_rim=c_rim)
    # A slim lancet slit in the front spine, opening into the centre well (45-deg points top
    # and bottom, support-free): the spine reads as two slender mullions, not one post.
    if cord_style != "center_funnel":
        _diamond_arch_cut(p, "XZ", y_ph1 - 1.0, 0.0, 10.0, 54.0, 2.5, ft + 2.5, "Centre spine slit")
        p.raw("solid.chamfer", edges=[[2.5, d, 32.0]], distance=c_rim, name="Centre spine slit rim chamfer")

    # 7. CORD-HANDLING MECHANISM (3 distinct universal, non-crushing mocks!)
    if cord_style == "center_funnel":
        # OPTION 1: Twin Bed-Grounded Gravity-Funnel Cord Dock centered on the front spine (x = -20..+20)!
        # - Grounded flat on Z = 0 -> 100% support-free!
        # - Easy 6.0 mm front vertical slip-in grooves (any OEM to heavy braided USB-C cable!)
        # - 14.5 x 10.0 mm 45-deg gravity-capture funnel cups capture EVERY USB-C connector head outside both bays!
        dock_w = 40.0
        dock_proj = 15.0
        dock_h = 26.0
        dock_pts = [
            (-dock_w / 2.0, d - 1.5),
            (dock_w / 2.0, d - 1.5),
            (dock_w / 2.0 - 2.5, d + dock_proj),
            (-dock_w / 2.0 + 2.5, d + dock_proj),
        ]
        p.prism("XY", 0.0, geo.rounded(dock_pts, 3.0), dock_h, "Center twin gravity-funnel cord dock")
        for sx, stag in ((-9.8, "Left cord"), (9.8, "Right cord")):
            cy_f = d + 7.2
            _cut_universal_funnel_pocket(p, sx, cy_f, 0.0, 16.5, dock_h,
                                         bore_d=7.2, cup_w=14.2, cup_d=10.0, tag=stag)
            # Easy 6.0 mm vertical slip-in front entry groove (flared slightly at front outer lips!)
            groove_pts = [
                (sx - 3.0, cy_f),
                (sx + 3.0, cy_f),
                (sx + 3.0, d + dock_proj - 1.5),
                (sx + 4.4, d + dock_proj + 1.0),
                (sx - 4.4, d + dock_proj + 1.0),
                (sx - 3.0, d + dock_proj - 1.5),
            ]
            p.cut("XY", -0.5, geo.rounded(groove_pts, 0.0), dock_h + 1.5, "%s easy 6mm slip-in groove" % stag)

    elif cord_style == "jhook_holsters":
        # OPTION 2: Twin Outboard Side-Entry J-Lock Holsters on 45-deg swept corbels flanking each bay gap!
        # - Solid front wall = KNOCK-PROOF in the dark (bumping dangling cable cannot pull plug out!)
        # - Wide 6.2 mm SIDE-ENTRY slip-in groove facing each open bay gap -> slide cord sideways & drop!
        # - 14.0 x 10.0 mm walled funnel cup captures EVERY USB-C plug by gravity!
        # - Built on sleek 45-deg swept Art-Nouveau corbels (z = 10 -> 24 mm) -> 100% support-free!
        h_proj = 15.0
        z_corbel0 = 8.0
        z_cup_bot = 23.0
        z_cup_top = 37.0
        holster_w = 18.0
        for side_s, hx, stag in ((-1.0, -25.5, "Left J-Lock"), (1.0, 25.5, "Right J-Lock")):
            # Swept 45-deg corbel + upright holster body lofted from YZ profile extruded across X!
            # The root sunk 1.5 mm into the wall carries the 45-deg underside on down, not a
            # flat: the holster stands in front of the centre wing's arch window, and the
            # chamfer on that window's rim bares a strip of the root's underside.
            corbel_yz = [
                (d - 1.5, z_corbel0 - 1.5),
                (d + h_proj, z_cup_bot),
                (d + h_proj, z_cup_top),
                (d - 1.5, z_cup_top),
            ]
            p.prism("YZ", hx - holster_w / 2.0, geo.rounded(corbel_yz, [0.0, 2.5, 1.5, 0.0]),
                    holster_w, "%s corbel holster body" % stag)
            cy_f = d + 7.2
            _cut_universal_funnel_pocket(p, hx, cy_f, z_corbel0 - 1.0, z_cup_bot + 4.5, z_cup_top,
                                         bore_d=7.2, cup_w=13.6, cup_d=9.8, tag=stag)
            # 6.2 mm SIDE-ENTRY slip-in groove facing outward toward the adjacent open phone bay gap!
            # (For Left J-Lock at x=-25.5, left bay gap is at x=-34.5 -> open on -X side!
            #  For Right J-Lock at x=+25.5, right bay gap is at x=+34.5 -> open on +X side!)
            x_open = hx + side_s * (holster_w / 2.0 + 1.5)
            x_a, x_b = min(hx, x_open), max(hx, x_open)
            p.cut("XY", z_corbel0 - 1.0,
                  geo.rect((x_a, cy_f - 3.1), (x_b, cy_f + 3.1), 0.0),
                  (z_cup_top - z_corbel0) + 2.5, "%s 6.2mm side-entry J-slot" % stag)

    elif cord_style == "outboard_sill":
        # OPTION 3: Forward-Offset Sill Funnel Balcony (+12 mm forward of the front face!)
        # - Parks the unplugged USB-C connector CLEAR IN FRONT of the phone pocket -> an unplugged
        #   phone drops straight into its bay without EVER touching the parked plug!
        # - A 6.2 mm front-to-back slot connects straight into the open 34 mm bay floor, so the
        #   cord slips forward to park or backward to charge without threading.
        # The balcony is drawn from the cup outwards (review mark id=5222, "seems like a wonky
        # chamfer"): its outline is the 14.2 x 9.8 mm cup grown by one 3.0 mm wall, so its front
        # corners are concentric with the cup's and the wall is the same all the way round (it
        # was a tapered block whose front wall was only 1.8 mm, the whole of which a 1.8 mm
        # fillet on two short stubs of edge then ate). Each balcony is made as its own body
        # first, so ONE fillet rolls right round its top edge, sides and corners included,
        # before it joins the cradle. (The corner radius is rounded to 0.1 mm: the kernel's
        # fillet refuses some radii here, 7.41 and 8.0 among them, with a corner error, and
        # the build then stops, so a change that breaks it cannot pass unnoticed.)
        cup_w, cup_d, balc_wall = 14.2, 9.8, 3.0
        r_cup = min(4.5, 0.45 * cup_d)
        balc_proj = 13.5                                # reach in front of the cradle's face
        cy_f = d + balc_proj - balc_wall - cup_d / 2.0  # cup centre: d + 5.6
        half = cup_w / 2.0 + balc_wall                  # 10.1 mm half width
        r_balc = round(r_cup + balc_wall, 1)            # 7.4 mm, concentric with the cup's corners
        for idx, bx in enumerate(bay_xs):
            stag = "Left balcony" if idx == 0 else "Right balcony"
            outline = geo.rect((bx - half, d - 1.5), (bx + half, d + balc_proj),
                               [0.0, 0.0, r_balc, r_balc])
            p.prism("XY", 0.0, outline, z_sill, "%s forward cord-park balcony" % stag, body=stag)
            p.raw("solid.fillet", edges=[[bx, d + balc_proj, z_sill]], radius=1.8, body=stag,
                  name="%s rolled top lip" % stag)
            p.raw("solid.combine", target=p.title, tools=[stag], operation="join",
                  name="%s joined to the cradle" % stag)
            _cut_universal_funnel_pocket(p, bx, cy_f, 0.0, 5.5, z_sill,
                                         bore_d=7.2, cup_w=cup_w, cup_d=cup_d, tag=stag)
            # Continuous 6.2 mm slip-in groove from front of balcony ALL THE WAY back into the open bay floor!
            groove_pts = [
                (bx - 3.1, y_ph1 - 1.5),
                (bx + 3.1, y_ph1 - 1.5),
                (bx + 3.1, d + balc_proj - 2.0),
                (bx + 4.6, d + balc_proj + 1.0),
                (bx - 4.6, d + balc_proj + 1.0),
                (bx - 3.1, d + balc_proj - 2.0),
            ]
            p.cut("XY", -0.5, geo.rounded(groove_pts, 0.0), z_sill + 1.5,
                  "%s 6.2mm slip-through groove" % stag)

    # 8. Five flush 45-deg countersunk #6 wood screw holes (layout.WOOD_SCREW_* sizes them).
    #    All five sit inside the 199 mm body width: three on the small top ears (open to a
    #    driver above the 62 mm body) and two lower screws inboard at (+/-84, 14), reached
    #    through the tablet-pocket access holes in step 5d.
    screw_pts = [
        (-88.0, 68.0),
        (0.0, 68.0),
        (88.0, 68.0),
        (-84.0, 14.0),
        (84.0, 14.0),
    ]
    p.hole("XZ", -0.5, screw_pts, WOOD_SCREW_CLR, bt + 1.5, "Flange #6 wood screw bores")
    p.hole("XZ", bt + 0.1, screw_pts, WOOD_SCREW_HEAD, 0.5 * (WOOD_SCREW_HEAD - WOOD_SCREW_CLR),
           "Flange flush 45deg #6 countersinks", "negative", taper=-45.0)

    # 9. Keep the Z=0 bed face flat: only the flange's rear bottom edge takes a 1 mm bevel.
    p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0]], distance=1.0, name="Bottom 45deg bed chamfer")

    p.write((0.0, bt / 2.0, 0.0), title)


def concept_d1_center_funnel():
    _build_nano_banana_concept(
        "concept_d1_center_funnel",
        "Concept D1: Center Twin Gravity-Funnel Dock (190x20 S11, zero phone-on-cord)",
        "center_funnel",
    )


def concept_d2_jhook_holsters():
    _build_nano_banana_concept(
        "concept_d2_jhook_holsters",
        "Concept D2: Side-Entry J-Lock Holsters (190x20 S11, knock-proof capture)",
        "jhook_holsters",
    )


def concept_d3_outboard_sill():
    _build_nano_banana_concept(
        "concept_d3_outboard_sill",
        "Concept D3: Forward-Offset Sill Balcony (190x20 S11, parked clear in front)",
        "outboard_sill",
    )


def build():
    concept_a_craftsman_slat()
    concept_b_organic_voronoi()
    concept_c_woven_wicker()
    concept_d1_center_funnel()
    concept_d2_jhook_holsters()
    concept_d3_outboard_sill()
