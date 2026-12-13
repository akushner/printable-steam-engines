"""Crankshaft (10), coupling (12), flywheel shaft, and arched flywheel bearing (13) with twin 685ZZ bearings.

All three main shafts (crankshaft, piston axle, flywheel shaft) are solid 5 mm brass rod running in
press-fit 685ZZ (5 x 11 x 5 mm) shielded ball bearings — zero printed shafts, zero glued cores.
"""
import kin
from layout import *  # noqa: F401,F403

S0 = kin.solve(0.0)
C = (0.0, float(Z_CRANK))
LONG_PIN = S0["pins"]["shaft2"]     # (0.750, 1.400) at THETA0


def crankshaft():
    # Solid 5 mm brass rod (hardware=True): runs in 685ZZ bearings in bearing_front, bearing_back & arms!
    r = Part("crankshaft", "Crankshaft", "brass", hardware=True)
    r.disc("XZ", mm(CRANK_SHAFT_Y0), (mm(C[0]), mm(C[1])), SHAFT_ROD_D, mm(CRANK_SHAFT_L), "Rod")
    r.write(None, "5 mm brass rod, %.1f mm long (cut 86 mm; runs in 685ZZ bearings)" % mm(CRANK_SHAFT_L))


def coupling():
    p = Part("coupling", "Coupling", "iron")
    # 2.500 dia x 1.500 long (Y = 2.875..4.375), clamped onto the 5 mm brass flywheel shaft via a recessed
    # M3 x 20 setscrew. Driven by the 4 mm brass long crank pin in a 4.5 mm loose-fit blind socket.
    zc = mm(C[1])
    ym = mm(0.5 * (Y_COUPLING[0] + Y_COUPLING[1]))
    p.disc("XZ", mm(Y_COUPLING[0]), (mm(C[0]), zc), mm(COUPLING_D), mm(COUPLING_L), "Body")
    p.hole("XZ", mm(Y_COUPLING[0]), (mm(C[0]), zc), SHAFT_ROD_D + ROD_PRESS_FIT, mm(COUPLING_L), "5 mm shaft bore")
    # Loose fit on 4 mm brass long crank pin (+0.5 mm clearance, per Hedin: "loose fit for misalignment")
    p.hole("XZ", mm(Y_COUPLING[0]), (mm(LONG_PIN[0]), mm(LONG_PIN[1])),
           float(CRANK_PIN_ROD_D) + 0.50, mm(0.500), "4 mm pin socket", "positive")
    # Recessed radial M3 x 20 setscrew from +Z onto the 5 mm flywheel shaft (9.0 mm counterbore -> 20.25 mm wall)
    r_cpl = mm(COUPLING_D / 2)
    p.hole("XY", zc + r_cpl + 1.0, (0.0, ym), M3_CBORE, 10.0, "Set screw counterbore", "negative")
    p.hole("XY", zc + r_cpl - 9.0, (0.0, ym), M3_TAP, 21.0, "Set screw tap", "negative")
    fastener("coupling", "coupling set screw", "M3 x 20", (0.0, ym, zc + r_cpl - 9.0), (0, 0, 1), washer=False)
    # Classic lathe-turned 45 deg bevels on both front and back outer rims
    p.raw("solid.chamfer",
          edges=[[mm(C[0] + COUPLING_D / 2), mm(Y_COUPLING[0]), zc],
                 [mm(C[0] + COUPLING_D / 2), mm(Y_COUPLING[1]), zc]],
          distance=1.5, name="Turned rim bevels")
    # Print BACK face DOWN (Y = 4.375) so the blind pin socket prints open UP -> zero overhangs!
    p.write((mm(C[0] + 0.60), mm(Y_COUPLING[1]), zc),
            "black-iron PLA, back face down (pin socket up); no supports")


def flywheel_shaft():
    # Solid 5 mm brass rod (hardware=True): runs in twin 685ZZ bearings inside flywheel_bearing!
    r = Part("flywheel_shaft", "Flywheel shaft", "brass", hardware=True)
    r.disc("XZ", mm(FLY_SHAFT_Y0), (mm(C[0]), mm(C[1])), SHAFT_ROD_D, mm(FLY_SHAFT_L), "Rod")
    r.write(None, "5 mm brass rod, %.1f mm long (cut 104 mm; runs in twin 685ZZ bearings)" % mm(FLY_SHAFT_L))


def flywheel_bearing():
    p = Part("flywheel_bearing", "Flywheel bearing", "iron")
    # Classic 1800s cast-iron pillow-block silhouette carrying TWIN 685ZZ (5 x 11 x 5 mm) bearings
    # ~29 mm apart (front face + rear boss) to eliminate cantilever wobble from the 245 g flywheel.
    blk_l = Y_FLYWHEEL_BRG[1] - Y_FLYWHEEL_BRG[0]
    boss_l = Y_FLYWHEEL_BRG_BOSS[1] - Y_FLYWHEEL_BRG_BOSS[0]
    y_front = mm(Y_FLYWHEEL_BRG[0])
    y_rear = mm(Y_FLYWHEEL_BRG_BOSS[1])
    hw = mm(FLYWHEEL_BRG_W / 2)          # 15.875 mm
    zc = mm(float(Z_CRANK))              # 35.56 mm
    pocket_d = B685[1] + BRG_FIT         # 11.1 mm press-fit pocket
    clr_bore = float(SHAFT_ROD_D) + 1.8  # 6.8 mm clearance through-bore between the two bearings

    arch = geo.rounded([
        (-hw, 0.0), (hw, 0.0), (hw, zc + 15.5), (-hw, zc + 15.5),
    ], hw - 0.5)
    p.prism("XZ", y_front, geo.rect((-hw, 0.0), (hw, 14.0), 0.0), mm(blk_l), "Base foot")
    p.prism("XZ", y_front, arch, mm(blk_l), "Arch body")
    p.disc("XZ", mm(Y_FLYWHEEL_BRG_BOSS[0]), (0.0, zc), mm(FLYWHEEL_BRG_BOSS_D), mm(boss_l), "Rear boss")
    p.hole("XZ", y_front, (0.0, zc), clr_bore, mm(blk_l + boss_l), "Shaft clearance bore")
    # Front 685ZZ pocket (opens down on print bed -> 45 deg conical roof above 5 mm seat for zero overhang!)
    p.hole("XZ", y_front, (0.0, zc), pocket_d, B685[2], "Front 685ZZ pocket", "positive")
    p.hole("XZ", y_front + B685[2], (0.0, zc), pocket_d, 2.2, "Front pocket 45 deg roof", "positive", taper=-45.0)
    # Rear 685ZZ pocket (opens straight UP on print bed -> zero overhang!)
    p.hole("XZ", y_rear, (0.0, zc), pocket_d, B685[2], "Rear 685ZZ pocket", "negative")
    # Soften exposed rear & arch perimeter edges (prints front face down -> rear chamfers print UP!)
    p.raw("solid.chamfer", edges=[[0.0, mm(Y_FLYWHEEL_BRG[1]), zc + 15.5]],
          distance=1.0, tangent_chain=True, name="Arch edge break")
    p.raw("solid.chamfer", edges=[[mm(FLYWHEEL_BRG_BOSS_D / 2), y_rear, zc]],
          distance=0.8, name="Boss rim bevel")
    # Two M3 tap holes on the underside for baseplate mounting
    y_scr = 0.5 * (Y_FLYWHEEL_BRG[0] + Y_FLYWHEEL_BRG[1])
    p.hole("XY", 0.0, [(mm(-0.3125), mm(y_scr)), (mm(0.3125), mm(y_scr))],
           M3_TAP, 12.0, "Baseplate tap holes", "positive")
    p.write((mm(-0.40), y_front, mm(0.40)),
            "black-iron PLA, front face down (rear boss up); press 2x 685ZZ (front & rear)")
    bearing_part("brg_fly_front", "Flywheel 685ZZ, front", y_front, (0.0, zc), B685, "685ZZ")
    bearing_part("brg_fly_rear", "Flywheel 685ZZ, rear", y_rear - B685[2], (0.0, zc), B685, "685ZZ")


def build():
    crankshaft()
    coupling()
    flywheel_shaft()
    flywheel_bearing()
