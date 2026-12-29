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
#   - Front twin Pixel 9/10 Pro XL cased bays (86 x 17.5 mm, bottom 1/3 hold = 56 mm)
#   - Continuous slim rear slot behind the phone bays (178 x 14.5 mm — fits Tab S11!)
#   - Slim upper mounting flange with 3 small rounded top screw ears (left/center/right)
#     + 2 lower inboard screws reached through tablet-pocket access holes (5 flush #6
#     wood screws total, no side wings beyond the 199 mm body width!)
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


def _flared_open_gap_pts(bx, gap_w, h, r_top=8.0, arc_n=7):
    """Full-height open front U-slot (down to Z = -1, NO sill blocking the phone bay!) with rounded top shoulders."""
    x0 = bx - gap_w / 2.0
    x1 = bx + gap_w / 2.0
    pts = [(x1 + r_top, h + 3.0)]
    for k in range(arc_n + 1):
        a = 0.5 * math.pi + 0.5 * math.pi * (k / float(arc_n))
        pts.append((x1 + r_top + r_top * math.cos(a), (h - r_top) + r_top * math.sin(a)))
    pts.append((x1, -1.5))
    pts.append((x0, -1.5))
    for k in range(arc_n + 1):
        a = 0.0 + 0.5 * math.pi * (k / float(arc_n))
        pts.append(((x0 - r_top) + r_top * math.cos(a), (h - r_top) + r_top * math.sin(a)))
    pts.append((x0 - r_top, h + 3.0))
    return _ensure_ccw(pts)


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
    """Unified Nano Banana 3 sculpted dual-layer bedside holder updated for:
      - Rear Samsung Galaxy Tab S11 portrait slot: 190.0 x 20.0 mm (with 36 mm open floor charging slot!)
      - Front twin Pixel 9/10 Pro XL cased bays: 87.0 x 17.5 mm each + 16.0 mm finger-friendly center divider
        (2 * 87 + 16 = 190.0 mm exact match to rear slot!)
      - Clean flat printed floor (no felt pads) + 34.0 mm fully open floor pass-throughs so phones NEVER
        rest on cords or connectors!
      - Three distinct universal USB-C cord-handling mocks (`cord_style`):
          * 'center_funnel' : Twin bed-grounded gravity-funnel dock centered on bridge (6.0 mm easy front slip-in)
          * 'jhook_holsters': Twin 45-deg corbel side-entry J-Lock holsters flanking each gap (knock-proof!)
          * 'outboard_sill' : Forward-offset sill balcony (+11.5 mm clear in front of phone) with slide-back slot
    """
    p = Part(part_name, title, "slate")

    # Core verified dimensions (updated for 190 x 20 mm cased Samsung Galaxy Tab S11 in portrait!)
    bw, bd = 87.0, float(PHONE_BAY_D)   # 87.0 x 17.5 mm per cased Pixel 9/10 Pro XL
    div = 16.0                          # generous 16 mm finger gap between the two phones!
    rear_w = 190.0                      # 2 * 87 + 16 = 190.0 mm exact internal width for cased Tab S11!
    rear_d = 20.0                       # 20.0 mm internal depth for cased Tab S11!
    bt = 4.2                            # slim back mounting flange for #6 screws (was 5.5 for #8;
                                        # review marks 1/2/4: no side wings, less obtrusive bar)
    mid_t = 4.0                         # dividing wall between rear Tab S11 slot & front phone bays
    st = 4.5                            # outer left/right cradle walls
    ft = 4.4                            # front sculpted two-layer wall
    fl = 6.0                            # solid floor thickness (clean flat floor, no felt recess!)

    w = rear_w + 2.0 * st                       # 199.0 mm body width (7.83 in)
    y_rear0 = bt                                # 5.5
    y_rear1 = y_rear0 + rear_d                  # 25.5
    y_ph0 = y_rear1 + mid_t                     # 29.5
    y_ph1 = y_ph0 + bd                          # 47.0
    d = y_ph1 + ft                              # 51.4 mm total cradle depth (2.02 in)
    h = 62.0                                    # 56.0 mm internal pocket height (~bottom 1/3 of phone)
    flange_h_saddle = 64.5                      # low saddle, only 2.5 mm proud of the body (was 69.5)
    flange_h_ear = 76.0                         # small #6 screw ears (was 82.0 for #8)
    ear_ext = 0.0                               # NO side wings (review marks 1/2): flange = body width
    w_flange = w + 2.0 * ear_ext                # 199.0 mm (7.83 in), down from 218.0 mm

    gap_w = 34.0                                # generous 34 mm (1.34 in) open charging bay gap!
    z_sill = 14.0                               # sill height (only used by outboard_sill variant)
    bay_xs = (-0.5 * (bw + div), 0.5 * (bw + div))   # (-51.5, +51.5 mm)

    # 1. Slim back mounting flange (Y = 0..bt, rear Y=0 stays a flat mating face with
    #    NO fillet/chamfer on it, review mark 6) with 3 small rounded #6 ears on top and
    #    no side wings: the outline never leaves the 199 mm body width (marks 1/2/4).
    #    Top #6 screws sit at (+/-88, 68) and (0, 68); see step 7.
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
    # Larger, softer ear/saddle radii for a more organic front silhouette (marks 5/6);
    # bottom corners stay sharp so the Z=0 print face and Y=0 mating face stay flat.
    flange_radii = [0.0, 0.0, 8.0, 6.0, 6.0, 6.0, 8.0, 8.0, 6.0, 6.0, 6.0, 8.0]
    p.prism("XZ", 0.0, geo.rounded(flange_pts, flange_radii), bt, "Slim back mounting flange")
    # Round ONLY the front-face edges of the flange (Y = bt picks, never Y = 0; the
    # tangent chain stays on that front perimeter), so the rear mating face keeps
    # its sharp flat edge (mark 6).
    try:
        p.raw("solid.fillet",
              edges=[[0.0, bt, flange_h_ear], [88.0, bt, flange_h_ear], [-88.0, bt, flange_h_ear]],
              radius=1.5, name="Flange ear front-face fillets")
    except Exception:
        pass

    # 2. Main cradle body with concentric vertical outer corners (R_out = 12.0 mm, was 9.0;
    #    review marks 5/7/8: larger fillets, more organic. Rear corners stay square where
    #    the body is buried in the flange, so nothing rounds the mating side.)
    p.prism("XY", 0.0, geo.rect((-w / 2.0, 2.0), (w / 2.0, d), [0.0, 0.0, 12.0, 12.0]),
            h, "Main dual-phone + 190x20 rear Tab S11 body")

    # 3. Rear Samsung Galaxy Tab S11 slot (190.0 x 20.0 mm internal!) + centered 36 mm open floor charging slot
    p.cut("XY", fl, geo.rect((-rear_w / 2.0, y_rear0), (rear_w / 2.0, y_rear1), 4.5),
          h - fl + 2.0, "Rear Tab S11 190x20 portrait slot")
    p.cut("XY", -0.5, geo.rect((-18.0, y_rear0 + 2.0), (18.0, y_rear1 - 2.0), 4.0),
          fl + 1.5, "Rear Tab S11 open floor USB-C slot")

    # 4. Twin front Pixel 9/10 Pro XL pockets (87.0 x 17.5 mm) + 100% open floor charging pass-throughs!
    #    Phones rest cleanly on 26.5 mm solid left/right floor ledges -> NEVER rest on cord or connector!
    for idx, bx in enumerate(bay_xs):
        tag = "Left" if idx == 0 else "Right"
        # Concentric with the new R12 outer corners: front inner radius 7.5 = 12 - ft (approx),
        # so the front wall stays a uniform thickness around the curve (marks 5/7/8).
        p.cut("XY", fl, geo.rect((bx - bw / 2.0, y_ph0), (bx + bw / 2.0, y_ph1), [3.5, 3.5, 7.5, 7.5]),
              h - fl + 2.0, "%s phone bay" % tag)

        if cord_style == "outboard_sill":
            # Low rounded sill at z=14 mm (actual cord capture sits +11.5 mm FORWARD of the phone bay!)
            u_pts = _flared_u_gap_pts(bx, gap_w, z_sill, h, r_bot=5.0, r_top=8.0)
            p.cut("XZ", y_ph1 - 1.0, geo.rounded(u_pts, 0.0), ft + 2.5, "%s front U-shaped cord gap" % tag)
            # Open 34 mm floor slot right under the phone so plugged-in USB-C cord hangs 100% freely in open air!
            p.cut("XY", -0.5, geo.rect((bx - gap_w / 2.0, y_ph0 + 1.5), (bx + gap_w / 2.0, y_ph1 + 0.5), 3.0),
                  fl + 1.5, "%s open bay floor charging slot" % tag)
        else:
            # 100% open full-height front + floor U-slot (NO sill bar inside the bay at all!)
            u_pts = _flared_open_gap_pts(bx, gap_w, h, r_top=8.0)
            p.cut("XZ", y_ph1 - 1.0, geo.rounded(u_pts, 0.0), ft + 2.5, "%s full-open front charging gap" % tag)
            p.cut("XY", -0.5, geo.rect((bx - gap_w / 2.0, y_ph0 + 1.5), (bx + gap_w / 2.0, d + 2.0), 0.0),
                  fl + 1.5, "%s full-open floor charging slot" % tag)

    # 4b. Lower #6 screw access through the tablet pocket (review mark 3, id=1318 at
    #     design (-83.6, 45.8, 12.5)): the lower screws moved inboard to (+/-84, 14) when
    #     the side wings came off, so a straight driver path now runs phone bay ->
    #     this access opening in the tablet pocket's front wall (the mid wall) -> rear
    #     Tab slot -> the recessed (countersunk) #6 screw in the back flange. The
    #     opening is a 14 x 18 mm diamond (45-deg peaked roof, the project's own
    #     support-free hole idiom) instead of a round 12 mm hole, whose roof would
    #     sag in print: at the screw axis it still passes an 8.4 mm #6 head and a
    #     driver shaft with room to spare, and it is hidden behind the tablet /
    #     phones once mounted.
    for lx, ltag in ((-84.0, "Left"), (84.0, "Right")):
        diamond = [(lx - 7.0, 15.0), (lx, 24.0), (lx + 7.0, 15.0), (lx, 6.0)]
        p.cut("XZ", y_rear1 - 0.5, geo.rounded(diamond, 1.0), mid_t + 1.5,
              "%s tablet-pocket screw access hole" % ltag)

    # 5. Signature TWO-LAYER sculpted front wing openwork (all 4 wings 100% mirror-symmetric!)
    #    Center bridge is now a generous 69.0 mm wide (x = -34.5 .. +34.5)!
    z_bot_w = 7.5
    z_top_w = 57.0
    # When center_funnel dock sits on center spine (x = -18..+18, z = 0..26), keep center spine clear cleanly!
    mid_spine_x = 12.0 if cord_style == "center_funnel" else 2.2
    wings = [
        ("FarL", -w / 2.0 + 8.5, bay_xs[0] - gap_w / 2.0),   # -91.0 -> -68.5 (width 22.5)
        ("MidL", -mid_spine_x, bay_xs[0] + gap_w / 2.0),     # center spine -> -34.5
        ("MidR", mid_spine_x, bay_xs[1] - gap_w / 2.0),      # center spine -> +34.5
        ("FarR", w / 2.0 - 8.5, bay_xs[1] + gap_w / 2.0),    # +91.0 -> +68.5 (width 22.5)
    ]

    for wtag, x_sp, x_gp in wings:
        w_dir = 1.0 if x_gp > x_sp else -1.0
        w_span = abs(x_gp - x_sp)

        def _uv(u, v, _xs=x_sp, _xg=x_gp):
            return (_xs + u * (_xg - _xs), z_bot_w + v * (z_top_w - z_bot_w))

        # Layer A: Upper-gap recessed 45-deg beveled honeycomb pocket (ZERO red overhang!)
        hex_diag = _quad_bezier(_uv(0.92, 0.30), _uv(0.54, 0.58), _uv(0.16, 0.97), steps=7)
        hex_top_curve = _quad_bezier(_uv(0.68, 0.97), _uv(0.92, 0.97), _uv(0.92, 0.78), steps=5)
        hex_pocket_pts = _ensure_ccw(_dedup_poly(hex_top_curve + hex_diag))
        p.cut("XZ", d + 0.08, geo.rounded(hex_pocket_pts, 0.0), 1.40,
              "%s recessed honeycomb pocket" % wtag, "negative", extra={"taper": -45.0})

        r_hex = 1.85
        dx_h = math.sqrt(3.0) * r_hex + 0.80
        dz_h = 1.5 * r_hex + 0.72
        hex_loops = []
        row = 0
        zc = z_bot_w + 0.32 * (z_top_w - z_bot_w)
        while zc < z_top_w - 1.2:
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

        # Layer B: Airy swooping diagonal leaf cutout (THROUGH-CUT!)
        leaf_top = _quad_bezier(_uv(0.06, 0.90), _uv(0.42, 0.52), _uv(0.88, 0.10), steps=7)
        leaf_bot = _quad_bezier(_uv(0.88, 0.10), _uv(0.54, 0.24), _uv(0.06, 0.58), steps=7)
        leaf_pts = _ensure_ccw(_dedup_poly(leaf_top[:-1] + leaf_bot[:-1]))
        p.cut("XZ", y_ph1 - 1.0, geo.rounded(leaf_pts, _poly_corner_radii(leaf_pts, 1.2)), ft + 2.5,
              "%s diagonal leaf window" % wtag)

        # Layer C: Lower-spine arched petal cutout (THROUGH-CUT!)
        # For jhook_holsters, keep the lower-gap attachment pad solid on MidL/MidR (already near spine, totally clear!)
        arch_curve = _quad_bezier(_uv(0.06, 0.45), _uv(0.36, 0.26), _uv(0.66, 0.02), steps=7)
        arch_pts = _ensure_ccw(_dedup_poly([_uv(0.06, 0.02)] + list(reversed(arch_curve))))
        p.cut("XZ", y_ph1 - 1.0, geo.rounded(arch_pts, _poly_corner_radii(arch_pts, 1.8)), ft + 2.5,
              "%s lower arch window" % wtag)

    # 6. CORD-HANDLING MECHANISM (3 distinct universal, non-crushing mocks!)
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
        # Subtle 45-deg chamfered front top lip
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
            corbel_yz = [
                (d - 1.5, z_corbel0),
                (d, z_corbel0),
                (d + h_proj, z_cup_bot),
                (d + h_proj, z_cup_top),
                (d - 1.5, z_cup_top),
            ]
            p.prism("YZ", hx - holster_w / 2.0, geo.rounded(corbel_yz, [0.0, 0.0, 2.5, 1.5, 0.0]),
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
        # OPTION 3: Forward-Offset Sill Funnel Balcony (+12.0 mm forward of the front face!)
        # - Keeps the iconic Nano Banana 3 silhouette centered right in front of each phone bay
        # - Parks unplugged USB-C connector 12 mm CLEAR IN FRONT of the phone pocket -> unplugged phone
        #   drops straight into bay without EVER touching the parked plug!
        # - Includes a 6.2 mm front-to-back transfer slot connecting directly into the open 34 mm bay floor
        #   so you slip the cord forward to park or backward to charge without threading!
        balc_w = 24.0
        balc_proj = 13.5
        for idx, bx in enumerate(bay_xs):
            stag = "Left balcony" if idx == 0 else "Right balcony"
            balc_pts = [
                (bx - balc_w / 2.0, d - 1.5),
                (bx + balc_w / 2.0, d - 1.5),
                (bx + balc_w / 2.0 - 2.0, d + balc_proj),
                (bx - balc_w / 2.0 + 2.0, d + balc_proj),
            ]
            # Softer balcony plan radius (2.5 -> 4.0) for a more organic feel (marks 7/8).
            p.prism("XY", 0.0, geo.rounded(balc_pts, 4.0), z_sill, "%s forward cord-park balcony" % stag)
            cy_f = d + 6.8
            _cut_universal_funnel_pocket(p, bx, cy_f, 0.0, 5.5, z_sill,
                                         bore_d=7.2, cup_w=14.2, cup_d=9.8, tag=stag)
            # Continuous 6.2 mm slip-in groove from front of balcony ALL THE WAY back into the open bay floor!
            groove_pts = [
                (bx - 3.1, y_ph1 - 1.5),
                (bx + 3.1, y_ph1 - 1.5),
                (bx + 3.1, d + balc_proj - 1.5),
                (bx + 4.5, d + balc_proj + 1.0),
                (bx - 4.5, d + balc_proj + 1.0),
                (bx - 3.1, d + balc_proj - 1.5),
            ]
            p.cut("XY", -0.5, geo.rounded(groove_pts, 0.0), z_sill + 1.5,
                  "%s 6.2mm slip-through groove" % stag)
            # Rounded top lip on the balcony prongs (was a 0.6 mm chamfer): a real
            # 1.8 mm fillet on the front top edge either side of the groove, so the
            # part the fingers touch feels organic (marks 7/8 at the balconies).
            try:
                p.raw("solid.fillet",
                      edges=[[bx - 6.5, d + balc_proj, z_sill],
                             [bx + 6.5, d + balc_proj, z_sill]],
                      radius=1.8, name="%s top lip fillet" % stag, tangent_chain=False)
            except Exception:
                pass

    # 7. Five flush 45-deg countersunk #6 wood screw holes (review mark 4: #6, not
    #    #12+; layout.WOOD_SCREW_* now sizes them). All five sit inside the 199 mm
    #    body width now that the wings are gone (marks 1/2): three on the small top
    #    ears (open to a driver above the 62 mm body) and two lower screws inboard
    #    at (+/-84, 14), reached through the tablet-pocket access holes in step 4b.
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

    # 8. FDM Edge Finishes: keep the Z=0 bed face and the Y=0 mating face flat and
    #    sharp (marks 5/6 + the standing no-bottom-fillet rule), and soften only the
    #    front/top touch edges.
    try:
        p.raw("solid.chamfer", edges=[[0.0, 0.0, 0.0]], distance=1.0, name="Bottom 45deg bed chamfer")
    except Exception:
        pass
    # A native fillet cannot end where the front top edge runs tangentially into the
    # R12 corner arcs, so the top rim gets a larger 1.4 mm 45-deg chamfer instead
    # (support-free, and the real fillets live on the flange, balconies and corners).
    try:
        p.raw("solid.chamfer",
              edges=[[-84.0, d, h], [0.0, d, h], [84.0, d, h]],
              distance=1.4, name="Top front touchpoint chamfer", tangent_chain=False)
    except Exception:
        pass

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
