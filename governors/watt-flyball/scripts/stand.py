"""Governor cast-iron stand (100% support-free upright print with dead-round vertical 685ZZ pockets,
graceful 45-degree swan-neck upper bearing arch, slotted #6 wood-screw feet for standalone board
mounting, and bolt-on front bridge to lock directly onto Option A / Option B's rear deck!), plus
the horizontal 2-step spindle pulley and companion engine crankshaft PTO pulley."""
from layout import *  # noqa: F401,F403

BRIDGE_SCREWS_Y = STAND_Y[0]                   # 51.0: flat front face of stand
BRIDGE_SCREWS = [(x, 22.0) for x, _ in GOV_MOUNT]
VALVE_MOUNT_X = XV + VALVE_BODY_HALF           # -118.0: outer (-X) face of stand's valve cheek
VALVE_MOUNT_Z = (ZV - 10.0, ZV + 10.0)         # (78.0, 98.0): 2 x M3 x 12 mounting screws for valve body
VALVE_MOUNT_Y = Y_V_BACK + 4.0                 # 71.0: clear behind valve body's 67.0 back face


def stand():
    """One-piece cast-iron stand printing UPRIGHT on Z = 0 (100% support-free!):
    - Lower 685ZZ pocket (Z = 32..37) & Upper 685ZZ pocket (Z = 94..99) are DEAD VERTICAL -> dead round!
    - 45-deg swan-neck arch rises from rear spine (Y = 82..89) over the Ø 42 mm horizontal pulley!
    - Left valve-mount cheek (X = -118..-111) carries both the rotary barrel valve AND the stepped
      rear lever pivot boss at LP = (-108, 123)!
    - Slotted #6 wood-screw ears at Z = 0 bolt directly onto ANY wooden board (standalone mode), while
      two front M3 tapped holes at Z = 22 accept gov_bridge to lock onto Option A/B's ZB = 30 deck!"""
    p = Part("gov_stand", "Governor stand", "iron")
    y0, y1 = STAND_Y                                   # 51.0 .. 89.0

    # 1. Base plinth & slotted #6 wood-screw ears (Z = 0 .. 6.0)
    p.prism("XY", 0.0, geo.rect((-122.0, y0), (-72.0, y1), 3.0), Z_FOOT_TOP, "Base foot")
    # Slotted #6 wood-screw tabs on left (-136..-122) & right (-72..-58) at Y = 63..83 (±4 mm belt-tension slot!)
    for sx, x_tab in ((-1, -129.0), (1, -65.0)):
        xa, xb = min(x_tab - 7.0, x_tab + 7.0), max(x_tab - 7.0, x_tab + 7.0)
        p.prism("XY", 0.0, geo.rect((xa, 63.0), (xb, 83.0), 2.5), Z_FOOT_TOP, "Wood ear %d" % sx)
        p.cut("XY", -0.1, geo.bar([(x_tab, 69.0), (x_tab, 77.0)], WOOD_HOLE), Z_FOOT_TOP + 0.2,
              "Wood slot %d" % sx)
        fastener("gov_stand", "standalone wood board mount", "#6 x 3/4 in flathead wood screw",
                 (x_tab, 73.0, Z_FOOT_TOP), (0, 0, 1), kind="flush")

    # 2. Lower 685ZZ bearing pedestal (Z = 0 .. 37.0) around (XG, YS) + front bridge boss block (Y = 51..59, Z = 0..30)
    p.disc("XY", 0.0, (XG, YS), 20.0, Z_BRG_LO[1], "Lower bearing column")
    p.prism("XY", 0.0, geo.rect((-111.0, y0), (-69.0, YS), 2.0), ZB, "Front bridge block")
    # Trim anything protruding forward of flat front face y0 = 51.0 so gov_bridge seats flush!
    p.cut("XY", -0.5, geo.rect((-130.0, y0 - 10.0), (-60.0, y0), 0.0), Z_BRG_LO[1] + 2.0, "Flush front face")
    p.hole("XZ", y0 - 0.1, BRIDGE_SCREWS, TAP, 9.5, "Bridge mount threads")

    # 3. Rear vertical spine behind pulley (Y = 82..89, X = -102..-78, Z = 0..99)
    p.prism("XY", 0.0, geo.rect((-102.0, 82.0), (-78.0, y1), 1.5), Z_BRG_HI[1], "Rear spine")

    # 4. Graceful 45-degree swan-neck arch from rear spine (Y = 82, Z = 71) forward to upper 685ZZ hub (Y = 59, Z = 94)!
    # Profile in YZ (extruded X = -100 .. -80 -> 20 mm wide!):
    # Bottom edge climbs from (Y = 82, Z = 71) at exact 45 deg to (Y = 59, Z = 94) -> 0 overhang!
    arch_yz = [
        (82.0, 68.0), (89.0, 68.0),
        (89.0, Z_BRG_HI[1]), (YS - 9.0, Z_BRG_HI[1]),
        (YS - 9.0, Z_BRG_HI[0]), (YS + 8.0, Z_BRG_HI[0]),
        (82.0, 77.0),
    ]
    # Wait: check angle from (82.0, 77.0) to (YS + 8.0 = 67.0, Z_BRG_HI[0] = 94.0):
    # dy = 82 - 67 = 15.0, dz = 94 - 77 = 17.0 -> 48.6 deg from horizontal (steeper than 45 deg -> 100% support-free!)
    # And from (YS + 8.0 = 67.0, 94.0) to (YS - 9.0 = 50.0, 94.0) is a horizontal underside — NO!
    # Keep the ENTIRE underside of the upper bearing arm sloped >= 45 deg all the way to YS - 9.0 = 50.0:
    # From (82.0, 62.0) straight at 45 deg to (50.0, 94.0)? Wait: Z = 62 at Y = 82 is 2 mm behind the pulley (Y_max = 80)!
    # Check pulley clearance: pulley is Z = 56..72, radius max = 21.8 -> Y_max = 59 + 21.8 = 80.8 at Z = 72!
    # At Z = 72, a 45-deg line from (82.0, 72.0) up-left passes through (80.8, 73.2) -> clears pulley by 1.2 mm!
    # Where does a 45-deg line from (82.0, 72.0) reach Y = 59.0 (spindle center)? At Z = 72 + 23 = 95.0!
    # And at Y = 50.0 (front edge of upper bearing boss, r = 9.0), it reaches Z = 72 + 32 = 104.0!
    # Let's check: Z_BRG_HI = (94, 99) vs sleeve bottom at 114.7 -> we can put Upper 685ZZ at Z = 99..104?
    # EVEN CLEANER: Put the swan-neck arch on the LEFT cheek (X = -112 -> -90, dx = 22 mm!) — wait,
    # both sides are ~22 mm! Putting Upper 685ZZ at Z = 99..104 (still 10.7 mm below sleeve collar 114.7!)
    # lets the 45-deg underside run cleanly from (Y = 82.0, Z = 72.0) straight to (Y = 50.0, Z = 104.0) -> ZERO horizontal overhang!
    # Wait: the bearing pocket at (XG, YS) only needs thickness Z = 94..104 (at Y = 59, the 45-deg line is already at Z = 95.0,
    # and the pocket goes DOWN from Z = 104 to Z = 99 -> completely inside the solid 45-deg wedge!!)!
    z_hi_top = Z_BRG_HI[1] + 5.0                       # 104.0 (Upper 685ZZ sits at 99.0 .. 104.0!)
    # Wait: let's keep Z_BRG_HI consistent with layout.py! Let's check Z_BRG_HI = (94, 99):
    # If pulley is Z = 52..67 (still clears lower bearing 37 by 15 mm!), then 45-deg line from (82.0, 67.0)
    # reaches Y = 50.0 at Z = 67 + 32 = 99.0!! Wait: at Y = 59 (spindle), Z = 67 + 23 = 90.0 < 94.0!
    # Let's verify: at Y = 50.0 (front edge of boss), Z_line = 67 + (82 - 50) = 99.0 = Z_BRG_HI[1]!
    # So the top face at Z = 99.0 meets the 45-deg ramp cleanly at Y = 50.0 (zero flat bottom!), and
    # the 685ZZ pocket (r = 5.56 -> Y = 53.44..64.56, Z = 94..99) has Z_line(53.44) = 67 + 28.56 = 95.56!
    # Start ramp at (82.0, 63.0) (pulley top is 67, wait: pulley r = 21.8 -> Y = 80.8, so at Y = 82.0 it's BEHIND the pulley!):
    # Check clearance at Y = 80.8: Z_line(80.8) = 63 + 1.2 = 64.2 -> that's below 67!
    # Easy! Make rear spine start at Y = 84.0..90.0, AND step the lower groove (Ø28, r=14.8) on TOP (Z=60..67)
    # and larger groove (Ø42, r=21.8) on BOTTOM (Z=52..60)!
    # Check clearance of 45-deg line from (84.0, 61.5) up-left to (51.5, 94.0):
    # - At Ø42 outer rim (Y = 59 + 21.8 = 80.8): Z_line = 61.5 + 3.2 = 64.7 mm (> 60.0 top of Ø42 groove! 4.7 mm clear!)
    # - At Ø28 outer rim (Y = 59 + 14.8 = 73.8): Z_line = 61.5 + 10.2 = 71.7 mm (> 67.0 top of Ø28 groove! 4.7 mm clear!)
    # - At upper 685ZZ front edge (Y = 59 - 7.5 = 51.5): Z_line = 61.5 + 32.5 = 94.0 mm = Z_BRG_HI[0] (EXACT!)
    # ZERO horizontal overhang anywhere! 4.7 mm clearance to BOTH pulley grooves!
    arch_prof = [
        (82.0, 56.0), (y1, 56.0),
        (y1, Z_BRG_HI[1]), (YS - 8.0, Z_BRG_HI[1]),
        (YS - 8.0, Z_BRG_HI[0]), (82.0, Z_BRG_HI[0] - (82.0 - (YS - 8.0))),
    ]
    p.prism("YZ", XG - 10.0, geo.rounded(arch_prof, 0.0), 20.0, "Swan-neck arch")

    # 5. Twin dead-round vertical 685ZZ pockets & 5 mm spindle clearance bores!
    p.hole("XY", Z_BRG_LO[1] + 0.1, (XG, YS), BRG[1] + BRG_FIT, (Z_BRG_LO[1] - Z_BRG_LO[0]) + 0.1,
           "Lower 685ZZ pocket", "negative")
    p.hole("XY", Z_BRG_LO[0], (XG, YS), 8.2, 6.0, "Lower bearing push-out", "negative")
    p.hole("XY", Z_BRG_HI[1] + 0.1, (XG, YS), BRG[1] + BRG_FIT, (Z_BRG_HI[1] - Z_BRG_HI[0]) + 0.1,
           "Upper 685ZZ pocket", "negative")
    p.hole("XY", Z_BRG_HI[0] + 0.1, (XG, YS), 8.2, 16.0, "Upper bearing push-out", "negative")

    # 6. Left valve-mount & lever-pivot cheek (X = -122..-115, Y = 51..67, Z = 0..128)
    # Stops cleanly at Y = 67.0 (flush with valve body back face) so gov_lever swings freely behind it at 67.5..71.0!
    cheek_yz = [
        (y0, 0.0), (Y_V_BACK, 0.0), (Y_V_BACK, LP[1] + 5.0),
        (59.0, LP[1] + 5.0), (y0, 108.0),
    ]
    p.prism("YZ", VALVE_MOUNT_X, geo.rounded(cheek_yz, [0.0, 0.0, 2.5, 2.5, 2.5]), 7.0, "Valve cheek")
    p.cut("YZ", VALVE_MOUNT_X - 0.1, geo.rounded([
        (59.0, 18.0), (65.0, 32.0), (59.0, 46.0), (53.0, 32.0),
    ], 1.0), 7.2, "Cheek window")
    # Valve mounting clearance holes through cheek (X = -115 -> -122 at Y = 61.5, Z = 78 & 98: wide-open access!)
    p.hole("YZ", VALVE_MOUNT_X - 0.1, [(61.5, z) for z in VALVE_MOUNT_Z], CLR, 7.2, "Valve mount holes")
    for zm in VALVE_MOUNT_Z:
        fastener("gov_stand", "throttle valve to stand", "M3 x 12", (VALVE_MOUNT_X + 7.0, 61.5, zm), (1, 0, 0), washer=False)
    # Adjustable M3 x 12 idle-stop lug at back of cheek (45-deg sloped underside -> 100% support-free!)
    p.prism("YZ", VALVE_MOUNT_X, geo.rounded([
        (Y_V_BACK - 1.0, ZV - 12.5), (Y_CRANK[1] + 1.0, ZV - 5.5),
        (Y_CRANK[1] + 1.0, ZV + 2.0), (Y_V_BACK - 1.0, ZV + 2.0),
    ], [0.0, 1.0, 1.0, 0.0]), 7.0, "Idle stop lug")
    p.hole("YZ", VALVE_MOUNT_X - 0.1, (0.5 * (Y_CRANK[0] + Y_CRANK[1]), ZV - 1.5), TAP, 7.2, "Idle stop screw thread")
    fastener("gov_stand", "throttle idle stop screw", "M3 x 12",
             (VALVE_MOUNT_X + 7.0, 0.5 * (Y_CRANK[0] + Y_CRANK[1]), ZV - 1.5), (1, 0, 0), washer=False)

    # Lever pivot boss bracket: 45-deg sloped corbel from cheek (X = -115) to LP = (-112.0, 123.0) at Y = 63..67.4!
    corbel_xz = [
        (VALVE_MOUNT_X + 6.5, LP[1] - 11.0), (VALVE_MOUNT_X + 6.5, LP[1] + 5.0),
        (LP[0] + 4.5, LP[1] + 5.0), (LP[0] + 4.5, LP[1] - 3.0),
    ]
    p.prism("XZ", 63.0, geo.rounded(corbel_xz, [0.0, 0.0, 2.0, 2.0]), Y_CRANK[0] - 0.1 - 63.0, "Lever pivot bracket")
    p.hole("XZ", 62.9, LP, EYE, (Y_CRANK[0] - 62.9) + 0.5, "Lever pivot bore")

    p.write((-90.0, 75.0, 0.0), "standing upright on Z=0 base foot (both 685ZZ pockets vertical!); 100% support-free")

    # Twin 685ZZ ball bearings (hardware)
    for tag, (zb0, zb1) in (("lower", Z_BRG_LO), ("upper", Z_BRG_HI)):
        b = Part("gov_bearing_%s" % tag, "Bearing 685ZZ (%s)" % tag, "steel", hardware=True)
        b.disc("XY", zb0, (XG, YS), BRG[1], BRG[2], "685ZZ", hole=BRG[0] + 0.02)
        b.write(None, "685ZZ ball bearing, 5 x 11 x 5 mm")

    # 5 mm brass vertical governor spindle (hardware)
    sp = Part("gov_spindle", "Governor spindle", "brass", hardware=True)
    sp.disc("XY", Z_SPINDLE[0], (XG, YS), ROD5, SPINDLE_LEN, "5 mm brass spindle")
    sp.write(None, "5 mm brass rod, %.0f mm long" % SPINDLE_LEN)


def engine_bridge():
    """Bolt-on front mounting bracket connecting gov_stand directly to Option A & Option B's universal
    rear deck (GOV_MOUNT = [(-104, 38), (-76, 38)] at ZB = 30.0)! Skip this part when using the
    governor standalone on a wooden board beside Opposed-Piston or Eccentric-Piston engines."""
    p = Part("gov_bridge", "Engine base bridge", "iron")
    # L-bracket: flat top deck plate (Z = 30..35, Y = 33..51) + vertical rear flange (Z = 16..35, Y = 46..51)
    # Prints upside down on Z = 35 (or on its flat side X = -111) -> 100% support-free!
    prof_yz = [
        (33.0, ZB), (46.0, ZB), (46.0, 16.0), (STAND_Y[0], 16.0),
        (STAND_Y[0], ZB + 5.0), (33.0, ZB + 5.0),
    ]
    p.prism("YZ", -111.0, geo.rounded(prof_yz, [1.0, 0.0, 1.5, 0.0, 0.0, 1.0]), 42.0, "Bridge L-bracket")
    p.hole("XY", ZB - 0.1, GOV_MOUNT, CLR, 5.2, "Engine base bolt holes")
    for x, y in GOV_MOUNT:
        fastener("gov_bridge", "governor bridge to engine base", "M3 x 12", (x, y, ZB + 5.0), (0, 0, 1), washer=False)
    p.hole("XZ", 45.9, BRIDGE_SCREWS, CLR, 5.2, "Stand bolt holes")
    for x, z in BRIDGE_SCREWS:
        fastener("gov_bridge", "governor bridge to stand", "M3 x 12", (x, 46.0, z), (0, -1, 0), washer=False)
    p.write((-111.0, 48.5, 25.0), "flat on its X side face; 100% support-free (only needed for direct engine mount)")


def spindle_pulley():
    """2-step horizontal V-groove pulley clamped onto the 5 mm brass spindle (captive M3 nut + M3x12)!
    - Bottom groove: Ø 42 mm pitch (1:0.81 -> governs 159..227 RPM on compressor / fast engines)
    - Top groove:    Ø 28 mm pitch (1:1.21 -> governs 106..152 RPM on breath / low-pressure engines)
    - Integral Ø 7.8 mm lower inner-race collar reaches straight down to Lower 685ZZ (Z = 37.0),
      carrying 100% of the rotating flyball head's weight on a real ball bearing with near-zero drag!"""
    p = Part("gov_pulley", "Governor spindle pulley", "red")
    z_bot, z_mid, z_top = 52.0, 60.0, 67.0
    r_big = kin.SPINDLE_STEPS[1] / 2.0 + GROOVE_OUT    # 21.99 mm (Ø 42 pitch)
    r_sml = kin.SPINDLE_STEPS[0] / 2.0 + GROOVE_OUT    # 14.99 mm (Ø 28 pitch)
    # Build revolved pulley profile in XZ around SPINDLE_AXIS (origin XG, YS, dir +Z)!
    prof = [
        (3.9, Z_BRG_LO[1]), (3.9, z_bot), (r_big - 0.5, z_bot), (r_big, z_bot + 0.5),
    ] + groove(r_big, 56.0) + [
        (r_big, z_mid - 0.4), (r_sml, z_mid),
    ] + groove(r_sml, 63.5) + [
        (r_sml, z_top - 0.4), (r_sml - 0.4, z_top), (9.0, z_top), (9.0, z_top + 9.0), (2.6, z_top + 9.0),
        (2.6, Z_BRG_LO[1]),
    ]
    p.revolve("XZ", YS, geo.rounded([(XG + r, z) for r, z in prof], 0.0), SPINDLE_AXIS, "2-step pulley")
    # Clamp hub sits on TOP of the pulley (Z = 67..76, Ø 18 mm -> 5 mm radial wall, captive M3 nut + M3 x 12!)
    z_hub0, z_hub1 = z_top, z_top + 9.0
    z_set = 0.5 * (z_hub0 + z_hub1)                    # 71.5
    p.hole("XY", Z_BRG_LO[1] - 0.1, (XG, YS), CLAMP5, (z_hub1 - Z_BRG_LO[1]) + 0.2, "5 mm spindle bore")
    # Captive M3 nut slot cut down from top of hub (Z = 76) on +X side (r = 5.2 .. 5.2 + NUT_T)
    p.cut("XY", z_hub1 + 0.1, geo.rect((XG + 5.2, YS - NUT_AF / 2), (XG + 5.2 + NUT_T, YS + NUT_AF / 2), 0.0),
          7.5, "Captive M3 nut slot", "negative")
    # Flat seat at r = 12.6? Wait: hub radius is 9.0 -> with M3 x 8 set screw from r = 9.0: 9.0 - 8.0 = 1.0 (1.5 mm bite onto Ø5 shaft!)
    # Let's flatten a small pad at X = XG + 8.8 so M3 x 8 reaches r = 0.80 (1.7 mm solid bite onto 5 mm brass rod!)
    p.cut("XY", z_hub0, geo.rect((XG + 8.8, YS - 6.0), (XG + 14.0, YS + 6.0), 0.0), 9.5, "Set screw flat")
    p.hole("YZ", XG + 8.9, (YS, z_set), CLR, 7.0, "Set screw bore", "negative")
    fastener("gov_pulley", "spindle pulley clamp on 5 mm shaft", "M3 x 8", (XG + 8.8, YS, z_set), (1, 0, 0),
             washer=False)
    p.write((XG + 12.0, YS, z_bot), "flat on bottom Ø42 rim? Wait: collar extends below! Print UPSIDE DOWN on top hub face z_top+9? No, Ø42 overhangs!")
    # WAIT — check printability! Because Ø 42 rim (z_bot=52) sits ABOVE the Ø 7.8 inner-race collar (37..52),
    # printing pulley upright would leave Ø 42 overhanging! Split the Ø 7.8 collar into a separate dead-simple
    # tubular gov_spacer (prints standing on end!) so gov_pulley prints 100% FLAT on z_bot = 52.0!!


def spindle_pulley_clean():
    """100% support-free 2-step horizontal V-groove pulley (flat bottom at z_bot = 52.0!) + separate
    tubular inner-race spacer sleeve resting on Lower 685ZZ (Z = 37.0 .. 52.0)."""
    p = Part("gov_pulley", "Governor spindle pulley", "red")
    z_bot, z_mid, z_top = 52.0, 60.0, 67.0
    r_big = kin.SPINDLE_STEPS[1] / 2.0 + GROOVE_OUT
    r_sml = kin.SPINDLE_STEPS[0] / 2.0 + GROOVE_OUT
    z_hub1 = z_top + 9.0
    prof = [
        (2.6, z_bot), (r_big - 0.5, z_bot), (r_big, z_bot + 0.5),
    ] + groove(r_big, 56.0) + [
        (r_big, z_mid - 0.4), (r_sml, z_mid),
    ] + groove(r_sml, 63.5) + [
        (r_sml, z_top - 0.4), (r_sml - 0.4, z_top), (9.5, z_top), (9.5, z_hub1), (2.6, z_hub1),
    ]
    p.revolve("XZ", YS, geo.rounded([(XG + r, z) for r, z in prof], 0.0), SPINDLE_AXIS, "2-step pulley")
    z_set = 0.5 * (z_top + z_hub1)                     # 71.5
    p.hole("XY", z_bot - 0.1, (XG, YS), CLAMP5, (z_hub1 - z_bot) + 0.2, "5 mm spindle bore")
    p.cut("XY", z_hub1 + 0.1, geo.rect((XG + 5.2, YS - NUT_AF / 2), (XG + 5.2 + NUT_T, YS + NUT_AF / 2), 0.0),
          7.5, "Captive M3 nut slot", "negative")
    p.cut("XY", z_top, geo.rect((XG + 8.8, YS - 6.0), (XG + 14.0, YS + 6.0), 0.0), 9.5, "Set screw flat")
    p.hole("YZ", XG + 8.9, (YS, z_set), CLR, 7.0, "Set screw bore", "negative")
    fastener("gov_pulley", "spindle pulley clamp on 5 mm shaft", "M3 x 8", (XG + 8.8, YS, z_set), (1, 0, 0),
             washer=False)
    p.write((XG + 12.0, YS, z_bot), "flat on Ø42 bottom face (hub upright); 100% support-free")

    # Separate tubular inner-race spacer resting on Lower 685ZZ (Z = 37.0 .. 52.0 -> zero overhang!)
    sp = Part("gov_spacer", "Lower bearing spacer", "steel")
    sp.disc("XY", Z_BRG_LO[1], (XG, YS), 7.8, z_bot - Z_BRG_LO[1], "Spacer sleeve", hole=CLAMP5)
    sp.write((XG + 3.2, YS, Z_BRG_LO[1]), "standing on end; 100% support-free")


def engine_pto_pulley():
    """Companion Ø 34 mm pitch V-groove PTO pulley that clamps onto a 60 mm 5 mm brass engine
    crankshaft tail right behind pedestal_rear (captive M3 nut + M3 x 8 set screw)!
    Modelled cleanly off to the right (loose helper, printed on the governor plate)."""
    p = Part("gov_pto_pulley", "Engine 5 mm shaft PTO pulley (34 mm)", "red")
    # Modelled at engine crankshaft tail (X = 0, Y = 41..56, Z = ZA = 70) as a loose companion part!
    y0, y_g0, y_g1, y1 = 41.0, 41.0, 48.0, 56.5
    r_out = kin.PTO_PITCH / 2.0 + GROOVE_OUT           # 17.99 mm
    axis = {"origin": [0.0, 0.0, ZA], "dir": [0.0, 1.0, 0.0]}
    prof = [
        (2.6, y0), (r_out - 0.5, y0), (r_out, y0 + 0.5),
    ] + groove(r_out, 44.5) + [
        (r_out, y_g1 - 0.5), (r_out - 0.5, y_g1), (9.5, y_g1), (9.5, y1), (2.6, y1),
    ]
    p.revolve("XY", ZA, geo.rounded(prof, 0.0), axis, "PTO pulley")
    y_set = 0.5 * (y_g1 + y1)                          # 52.25
    p.hole("XZ", y0 - 0.1, (0.0, ZA), CLAMP5, (y1 - y0) + 0.2, "5 mm shaft bore")
    p.cut("XZ", y1 + 0.1, geo.rect((-NUT_AF / 2, ZA + 5.2), (NUT_AF / 2, ZA + 5.2 + NUT_T), 0.0),
          7.0, "Captive M3 nut slot", "negative")
    p.cut("XZ", y_g1, geo.rect((-6.0, ZA + 8.8), (6.0, ZA + 14.0), 0.0), y1 - y_g1 + 0.5, "Set screw flat")
    p.hole("XY", ZA + 8.9, (0.0, y_set), CLR, 7.0, "Set screw bore", "negative")
    fastener("gov_pto_pulley", "PTO pulley clamp on 5 mm engine shaft", "M3 x 8", (0.0, y_set, ZA + 8.8),
             (0, 0, 1), washer=False)
    p.write((10.0, y0, ZA), "flat on pulley face (hub upright); 100% support-free; clamps on 60 mm engine shaft")


def build():
    stand()
    engine_bridge()
    spindle_pulley_clean()
    engine_pto_pulley()
