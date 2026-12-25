"""Three experimental support-free / built-in-support M8 x 1.25 (4.0 mm bore) hose barb variants so you can
print them side-by-side without multi-material PETG support and see which prints and cleans up best:

  barb_cradle : horizontal on a hex flat, with built-in tear-away cradle fins (0.24 mm air gap) under the
                thread and barb ridges, tied to the hex on the bed by a thin 3-layer breakaway runner.
  barb_flat   : horizontal "D-belly" barb with a single flat cut at y = -3.25 mm so the thread, hex and
                all three barb crests sit straight on the build plate (zero supports, zero cleanup).
  barb_45     : tilted 45 degrees upward on a built-in breakaway pedestal under the hex + cradle fin under
                the thread; the entire ridged barb shank prints in free air at 45 degrees with zero marks.
"""
from layout import *  # noqa: F401,F403


def _base_barb(p, hex_start_deg=0.0):
    """Build an M7.6 x 1.25 (4.0 mm bore) hose barb centred on the Z axis, hex from z = 0 to 4."""
    zh = 4.0
    r_t = THREAD_OUT[0] / 2
    r_hex_core = BARB_HEX / 2 - 0.5
    prof = [(BARB_BORE / 2, -BARB_THREAD_LEN), (r_t - 0.5, -BARB_THREAD_LEN),
            (r_t, -BARB_THREAD_LEN + 0.5), (r_t, 0.0), (r_hex_core, 0.0), (r_hex_core, zh)]
    prof += [(r, zh + d) for d, r in BARB_RIDGES]
    p.revolve("XZ", 0.0, geo.rounded(prof, 0.0), {"origin": [0.0, 0.0, 0.0], "dir": [0.0, 0.0, 1.0]}, "Barb")
    corner = BARB_HEX / math.sqrt(3.0)
    p.prism("XY", 0.0, geo.rounded([geo.polar((0.0, 0.0), corner, hex_start_deg + 60.0 * k) for k in range(6)], 0.0),
            zh, "Hexagon", holes=[((0.0, 0.0), BARB_BORE)])
    p.thread((r_t, 0.0, -BARB_THREAD_LEN / 2), THREAD_OUT[1], "Thread")


def barb_cradle():
    """Variant 1: horizontal barb with built-in tear-away cradle fins (0.24 mm Z-gap) under thread & shank."""
    p = Part("barb_cradle", "Barb test 1: cradle", "brass")
    _base_barb(p, 0.0)          # flat sits at y = -BARB_HEX / 2 = -5.0 (+Y is up during printing)
    bed = -BARB_HEX / 2         # -5.0
    pad_top = bed + 0.6         # -4.4
    gap = 0.24                  # 2 layers at 0.12 mm: clean breakaway with zero fusion
    # Bed-adhesion feet under thread and shank (separated 0.6 mm from the hex), tied on the bed by a thin
    # 3-layer runner so the STL stays one solid body and snaps off cleanly with pliers.
    p.prism("XZ", bed, geo.rect((-2.2, -BARB_THREAD_LEN + 0.2), (2.2, -0.6), 0.4), 0.6, "Thread cradle foot")
    p.prism("XZ", bed, geo.rect((-2.2, 4.6), (2.2, 18.7), 0.4), 0.6, "Shank cradle foot")
    p.prism("XZ", bed, geo.rect((-0.5, -BARB_THREAD_LEN + 0.4), (0.5, 18.5), 0.0), 0.36, "Breakaway runner")
    # Narrow 0.6 mm knife-edge fin kissing the underside crests of the horizontal M7.6 x 1.25 thread along
    # its full length (every helical crest is anchored with zero floating islands; thin 0.6 mm rib snaps off
    # cleanly with pliers).
    p.prism("YZ", -0.3, geo.rect((pad_top - 0.02, -BARB_THREAD_LEN + 0.4), (-(THREAD_OUT[0] / 2) + 0.20, -0.6), 0.0),
            0.6, "Thread fin")
    # Stepped shank cradle fin (0.8 mm wide, 0.24 mm below valleys) with 0.6 mm knife-edge breakaway teeth
    # kissing each of the three ridge crests + the tip so Bambu Studio sees zero floating regions.
    y_c, y_v, y_tip = -3.6 - gap, -2.9 - gap, -2.6 - gap
    fin_pts = [
        (pad_top - 0.02, 4.6), (y_c, 4.6), (y_c, 6.2), (y_v, 6.2), (y_v, 8.6),
        (y_c, 8.6), (y_c, 10.2), (y_v, 10.2), (y_v, 12.6), (y_c, 12.6),
        (y_c, 14.2), (y_v, 14.2), (y_v, 17.0), (y_tip, 17.6), (y_tip, 18.7),
        (pad_top - 0.02, 18.7),
    ]
    p.prism("YZ", -0.4, geo.rounded(fin_pts, 0.0), 0.8, "Shank fin")
    for zc, yc_top in ((5.4, -3.40), (9.4, -3.40), (13.4, -3.40), (18.3, -2.35)):
        p.prism("YZ", -0.3, geo.rect((y_c - 0.02, zc - 0.45), (yc_top, zc + 0.45), 0.0), 0.6, "Shank tack")
    p.write((0.0, bed, 2.0), "horizontal, built-in breakaway cradle; 0.12 mm, no slicer supports")


def barb_flat():
    """Variant 2: horizontal D-belly barb sliced flat at y = -3.25 mm (zero supports, zero cleanup)."""
    p = Part("barb_flat", "Barb test 2: flat-bottom", "brass")
    _base_barb(p, 0.0)
    flat_y = -3.25              # trims 0.55 mm off thread, 0.35 mm off barb crests, 1.75 mm off bottom hex flat
    p.cut("XZ", flat_y, geo.rect((-8.0, -8.0), (8.0, 22.0), 0.0), 4.0, "Flat bottom", "negative")
    p.write((0.0, flat_y, 2.0), "horizontal on flat belly; 0.12 mm, zero supports")


def barb_45():
    """Variant 3: tilted barb (60 deg above the bed, barb tip down on a hollow breakaway ring + one thin hex prop).
    Layers run diagonally across the neck for strength; barb ridges step inward going up and threads slope
    upward, so neither the ridges nor the threads touch any support. The hollow outer skirt touches only the
    tip's outer rim (ID 4.3 mm > 4.0 mm bore) so the mouth stays 100% open and breaks away cleanly."""
    p = Part("barb_45", "Barb test 3: tilted", "brass")
    _base_barb(p, 0.0)          # hex vertex at +X; initially thread is z = -6..0, hex 0..4, tip at +18.9
    # Add a thin hollow breakaway collar extending 3.5 mm past the barb tip (z = 18.9..22.4) BEFORE tilting:
    # ID = 4.3 mm (> 4.0 mm bore -> never touches or clogs the mouth!), OD = 5.2 mm (0.45 mm single-wall ring).
    # A 0.05 mm overlap at the outer rim (r = 2.15..2.50) anchors cleanly and twists off with pliers.
    p.disc("XY", 18.85, (0.0, 0.0), 5.2, 3.55, "Tip hollow skirt", hole=4.3)
    # Flip upside-down (tip down at z=0, hex at z=14.9..18.9, thread up at z=18.9..24.9), then tilt 30 deg
    # from vertical (60 deg above horizontal) about Y.
    p.raw("solid.move", bodies=[p.title], angle=180.0, axis=[0.0, 1.0, 0.0], origin=[0.0, 0.0, 0.0], name="Flip tip down")
    p.raw("solid.move", bodies=[p.title], translate=[0.0, 0.0, 18.9], name="Lift tip to origin")
    p.raw("solid.move", bodies=[p.title], angle=30.0, axis=[0.0, 1.0, 0.0], origin=[0.0, 0.0, 0.0], name="Tilt 60 deg")
    # Slice the tilted hollow skirt flat at bed = -2.0 so it stands cleanly on the build plate with an open bore!
    bed = -2.0
    pad_top = bed + 0.8         # -1.2
    p.cut("XY", bed, geo.rect((-10.0, -10.0), (10.0, 10.0), 0.0), 6.0, "Flush bottom", "negative")
    # Flat bed pad anchoring the hollow skirt and the hex prop post, with an open hole centred under the tilted bore
    p.prism("XY", bed, geo.rect((-4.8, -4.5), (14.5, 4.5), 1.0), 0.8, "Pedestal pad",
            holes=[((-1.15, 0.0), 4.3)])
    # Clean vertical prop post supporting the single lowest vertex of the hex at (12.45, 0, 10.02)
    hex_post = geo.rounded([(11.6, pad_top - 0.02), (13.3, pad_top - 0.02), (12.8, 10.35), (12.0, 10.35)], 0.0)
    p.prism("XZ", -0.6, hex_post, 1.2, "Hex breakaway post")
    p.write((5.0, 0.0, bed), "tilted 60 deg on hollow tip skirt + hex post; 0.12 mm, no slicer supports")


def build():
    barb_cradle()
    barb_flat()
    barb_45()
