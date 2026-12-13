"""Illustrated build guide steps for the 2x Imperial Eccentric-Piston Steam Engine.

Each step names the parts it adds (by assembly occurrence name or body name) with pull-out vectors
in mm for lib/guide_pictures.py. Directions are world axes:
  X: left (-X) to right (+X, valve side)
  Y: front (-Y) to back (+Y, flywheel side)
  Z: down (-Z) to up (+Z)
"""


def v(*moves):
    """v("F", 30, "U", 10) -> [dx, dy, dz] in mm."""
    d = {"F": (0, -1, 0), "B": (0, 1, 0), "U": (0, 0, 1), "D": (0, 0, -1), "L": (-1, 0, 0), "R": (1, 0, 0)}
    out = [0.0, 0.0, 0.0]
    for k, n in zip(moves[::2], moves[1::2]):
        out = [o + n * c for o, c in zip(out, d[k])]
    return out


STILL = [0.0, 0.0, 0.0]

_COPY_MAP = {
    "stand_rear": "stand_front",
    "bearing_back": "bearing_front",
    "crank_shaft_back": "crank_shaft_front",
    "crank_axle_front": "crank_shaft_front",
    "crank_axle_back": "crank_shaft_front",
    "crank_pin_af": "crank_pin_sf",
    "crank_pin_ab": "crank_pin_sf",
    "pin_cover_2": "pin_cover",
    "pin_cover_3": "pin_cover",
    "rod_back": "rod_front",
    "arm_back": "arm_front",
    "lever_back": "lever_front",
    "pivot_pin_eye": "pivot_pin_mid",
    "pivot_pin_str": "pivot_pin_mid",
    "brg_crank_back": "brg_crank_front",
    "brg_arm_f_bot": "brg_crank_front",
    "brg_arm_f_top": "brg_crank_front",
    "brg_arm_b_bot": "brg_crank_front",
    "brg_arm_b_top": "brg_crank_front",
    "brg_fly_front": "brg_crank_front",
    "brg_fly_rear": "brg_crank_front",
    "brg_rod_f_top": "brg_rod_f_bot",
    "brg_rod_b_bot": "brg_rod_f_bot",
    "brg_rod_b_top": "brg_rod_f_bot",
}


def source(name):
    """Map duplicate placements back to their primary printed/hardware part for thumbnails and counts."""
    if name in _COPY_MAP:
        return _COPY_MAP[name]
    if name.startswith("spacer_shaft_"):
        return "spacer_shaft"
    if name.startswith("spacer_pin_"):
        return "spacer_pin"
    return name


# --- Bench sub-assemblies (steps A to D) --------------------------------------------------------------
BENCH = [
    dict(
        id="b_bearings",
        title="Press 685ZZ & 624ZZ bearings into housings, arms & rods",
        at="bearings_sub",
        new={"bearing_front": STILL, "brg_crank_front": v("B", 26)},
        also=["bearing_back", "brg_crank_back",
              "arm_front", "brg_arm_f_bot", "brg_arm_f_top",
              "arm_back", "brg_arm_b_bot", "brg_arm_b_top",
              "rod_front", "brg_rod_f_bot", "brg_rod_f_top",
              "rod_back", "brg_rod_b_bot", "brg_rod_b_top",
              "flywheel_bearing", "brg_fly_front", "brg_fly_rear"],
        also_at="bearings_others",
        cam=dict(target=[0, 14, 36], yaw=2.35, pitch=0.28, distance=135),
        text=[
            "Press <b>8 × 685ZZ</b> (5 × 11 × 5 mm): two into the inner boss pockets of <b>bearing, front &amp; back</b>, "
            "four flush into both ends of <b>arm, front &amp; back</b> (lay flat on the bench), and two into the front "
            "face and rear boss of <b>flywheel bearing</b>.",
            "Press <b>4 × 624ZZ</b> (4 × 13 × 5 mm) flush into both ends of <b>connecting rod, front &amp; back</b> "
            "(all 12 bearings come from your standard 693/623/624/685/687/627 kit).",
        ],
    ),
    dict(
        id="b_piston",
        title="5 mm brass piston axle into the eccentric piston",
        at="piston_sub",
        new={"piston": STILL, "axle": v("F", 104)},
        cam=dict(target=[-8, -22, 170], yaw=-0.68, pitch=0.24, distance=220),
        extra=[("CA glue", "a drop")],
        text=[
            "Cut two <b>5 mm × 86 mm brass rods</b> (crankshaft and piston axle) and one <b>5 mm × 104 mm</b> "
            "(flywheel shaft). Deburr the ends lightly so they slide cleanly into the 685ZZ bearings.",
            "Press one 86 mm rod through the off-centre 5.1 mm bore of the <b>piston</b>, centred symmetrically "
            "(<b>24.3 mm</b> protruding each side), and lock it with a drop of CA glue.",
        ],
    ),
    dict(
        id="b_valve",
        title="Steam connection, hose barb and bracket onto valve block",
        at="valve_sub",
        new={
            "valve_block": STILL,
            "steam_connection": v("R", 26),
            "steam_connection_screws": v("R", 44),
            "barb": v("R", 62),
            "bracket": v("R", 26),
            "bracket_screws": v("R", 44),
        },
        cam=dict(target=[58, 19, 152], yaw=-0.55, pitch=0.20, distance=205),
        extra=[("PTFE tape", "a turn")],
        text=[
            "Bolt the <b>steam connection</b> to the right face of the <b>valve block</b> over the central intake "
            "port using four <b>M3 × 10</b> cap screws.",
            "Wrap a turn of <b>PTFE tape</b> around the <b>hose barb</b>'s M8 × 1.25 thread and screw it home "
            "into the steam connection's threaded boss by hand (same 5–6 mm fitting as the repo's air compressor).",
            "Bolt the forked <b>valve bracket</b> below it using two <b>M3 × 10</b> screws centred in its "
            "vertical adjustment slots.",
        ],
    ),
    dict(
        id="b_wheel",
        title="Wheel weights and tyre onto the flywheel",
        at="wheel_sub",
        new={"flywheel": STILL, "flywheel_weights": v("F", 46), "tyre": v("F", 96)},
        cam=dict(target=[0, 130, 36], yaw=-0.82, pitch=0.26, distance=340),
        text=[
            "Count out <b>40 segments</b> of 1/8 oz stick-on steel wheel weights (one full strip of 24 plus 16 "
            "segments, 5.0 oz / 142 g). Leave them joined on their adhesive backing tape.",
            "Peel the liner and seat one segment flat on each of the 40 facets around the <b>flywheel</b> channel "
            "so the ring closes evenly for balance.",
            "Press the red <b>flywheel tyre</b> straight on from the front (away from the spokes) until its lip "
            "meets the rim cleanly over the 40 grip ribs.",
        ],
    ),
]


# --- Main assembly (steps 1 to 14) --------------------------------------------------------------------
ENGINE = [
    dict(
        id="frame_valve",
        title="Valve block onto the right frame plate",
        new={
            "frame_right": STILL,
            "valve_block": v("R", 34),
            "steam_connection": v("R", 34),
            "steam_connection_screws": v("R", 34),
            "barb": v("R", 34),
            "bracket": v("R", 34),
            "bracket_screws": v("R", 34),
        },
        cam=dict(target=[48, 19, 125], yaw=-0.55, pitch=0.18, distance=325),
        extra=[("M3 × 12 flat-head screw", 2), ("Silicone grease", "a thin smear")],
        text=[
            "Smear a whisper-thin film of silicone grease around the two vertical steam grooves on the left face "
            "of the <b>valve block</b> to seal the air passages.",
            "Bolt the valve block to the outer face of the <b>right frame plate</b> using two countersunk "
            "<b>M3 × 12</b> flat-head screws from inside the cylinder wall. Confirm both screw heads sit completely "
            "below the inner wall so they cannot scratch the piston.",
        ],
    ),
    dict(
        id="frame_box",
        title="Part A cylinder caps and left frame plate",
        new={
            "part_a_top": v("L", 34),
            "part_a_bot": v("L", 34),
            "frame_left": v("L", 88),
        },
        cam=dict(target=[4, 19, 130], yaw=-0.58, pitch=0.22, distance=355),
        extra=[("M3 × 12 cap screw", 8)],
        text=[
            "Seat <b>Part A, top cap</b> and <b>Part A, bottom cap</b> against the right frame plate with their "
            "1/4 in steam ports facing right (aligned with the right plate's two 1/4 in ports).",
            "Bring the <b>left frame plate</b> into place and fasten both side plates into the top and bottom "
            "Part A caps using eight <b>M3 × 12</b> cap screws recessed into the outer counterbores.",
        ],
    ),
    dict(
        id="base",
        title="Baseplate, Victorian legs & PLA sub-base",
        new={
            "baseplate": v("D", 22),
            "baseplate_screws": v("U", 18),
            "stand_front": v("D", 50),
            "stand_rear": v("D", 50),
            "sub_base": v("D", 85),
            "sub_base_screws": v("D", 112),
            "plaque": v("D", 66),
        },
        cam=dict(target=[10, 58, 30], yaw=-0.68, pitch=0.22, distance=465),
        extra=[("M3 × 12 cap screw", 4)],
        text=[
            "Bolt the frame onto the brass <b>baseplate</b> from underneath with four <b>M3 × 12</b> screws.",
            "Bolt both Victorian <b>cast-iron stand legs</b> under the baseplate with four <b>M4 × 12</b> "
            "screws (the front overhang gives straight-down hex-key access and 10 mm flywheel clearance).",
            "Fasten the <b>flat PLA sub-base</b> underneath with four flush <b>M4 × 16</b> countersunk screws, "
            "and drop the engraved brass <b>plaque</b> into the front recess.",
        ],
    ),
    dict(
        id="crank_ecc",
        title="5 mm crankshaft, eccentric and flat eccentric strap",
        new={
            "eccentric": v("F", 44),
            "eccentric_screws": v("F", 44, "R", 20),
            "strap": v("F", 78),
            "crankshaft": v("F", 168),
        },
        cam=dict(target=[16, -34, 58], yaw=-0.64, pitch=0.24, distance=355),
        text=[
            "Slip the flat <b>eccentric strap</b> ring over the hub of the <b>eccentric</b> and bring the pair "
            "into the open front space between the lower frame legs, feeding the straight strap bar out through "
            "the vertical slot in the right frame plate.",
            "Slide the <b>5 mm × 86 mm brass crankshaft</b> straight through the eccentric from the front. "
            "Start the <b>M3 × 10</b> set screw loosely until valve timing (step 14).",
        ],
    ),
    dict(
        id="bearings",
        title="Front and back crankshaft bearings (with 685ZZ)",
        new={
            "bearing_front": v("F", 38),
            "brg_crank_front": v("F", 38),
            "bearing_front_screws": v("F", 60),
            "bearing_back": v("B", 38),
            "brg_crank_back": v("B", 38),
            "bearing_back_screws": v("B", 60),
        },
        cam=dict(target=[10, 22, 48], yaw=-0.72, pitch=0.22, distance=275),
        extra=[("3 mm × 12 mm brass dowel", 4)],
        text=[
            "Slide <b>crankshaft bearing, front</b> and <b>back</b> (with their pressed <b>685ZZ</b> bearings) "
            "onto the 5 mm crankshaft, nesting their inner bosses snugly between the frame legs.",
            "Fasten both bearings with four <b>M3 × 12</b> cap screws and press four <b>3 mm × 12 mm</b> brass "
            "dowels into the alignment holes. Centre the crankshaft symmetrically.",
        ],
    ),
    dict(
        id="piston_in",
        title="Eccentric piston and front & back cylinder covers",
        new={
            "piston": v("F", 54),
            "axle": v("F", 54),
            "cover_front": v("F", 96),
            "cover_front_screws": v("F", 118),
            "cover_back": v("B", 48),
            "cover_back_screws": v("B", 70),
        },
        cam=dict(target=[4, 8, 155], yaw=-0.62, pitch=0.20, distance=340),
        text=[
            "Lightly oil the cylinder chamber and slip the <b>piston</b> and 5 mm brass axle into place with the "
            "axle pointing lower-left (45° from vertical) so the large 1 in balance hole sits upper-right.",
            "Fit the brass <b>back cylinder cover</b> and clear <b>front cylinder cover</b> over the axle ends "
            "(the slim 0.250 in curved slot hugs the 5 mm axle to minimize air leakage) and fasten with twelve "
            "<b>M3 × 12</b> cap screws.",
        ],
    ),
    dict(
        id="arms",
        title="Inner shaft spacers and ball-bearing guide arms",
        new={
            "spacer_shaft": v("F", 24),
            "spacer_shaft_5": v("F", 24),
            "arm_front": v("F", 54),
            "brg_arm_f_bot": v("F", 54),
            "brg_arm_f_top": v("F", 54),
            "spacer_shaft_3": v("B", 24),
            "spacer_shaft_7": v("B", 24),
            "arm_back": v("B", 54),
            "brg_arm_b_bot": v("B", 54),
            "brg_arm_b_top": v("B", 54),
        },
        cam=dict(target=[4, 20, 108], yaw=-0.65, pitch=0.20, distance=340),
        text=[
            "Slide four <b>7 mm OD inner-ring shaft spacers</b> onto the 5 mm crankshaft and piston axle ends "
            "(these bear only on the 685ZZ inner races so the bearings spin friction-free).",
            "Slide <b>arm, front</b> and <b>arm, back</b> (fitted with four <b>685ZZ</b> bearings) onto the "
            "crankshaft and piston axle.",
        ],
    ),
    dict(
        id="cranks",
        title="Outer spacers, four identical cranks & 4 mm brass pins",
        new={
            "spacer_shaft_2": v("F", 22),
            "spacer_shaft_6": v("F", 22),
            "crank_shaft_front": v("F", 54),
            "crank_shaft_front_screws": v("F", 54),
            "crank_pin_sf": v("F", 72),
            "crank_axle_front": v("F", 54),
            "crank_axle_front_screws": v("F", 54),
            "crank_pin_af": v("F", 72),
            "spacer_shaft_4": v("B", 22),
            "spacer_shaft_8": v("B", 22),
            "crank_shaft_back": v("B", 54),
            "crank_shaft_back_screws": v("B", 54),
            "crank_pin_sb": v("B", 72),
            "crank_axle_back": v("B", 54),
            "crank_axle_back_screws": v("B", 54),
            "crank_pin_ab": v("B", 72),
        },
        cam=dict(target=[4, 20, 108], yaw=-0.68, pitch=0.22, distance=360),
        text=[
            "Slide the remaining four <b>7 mm shaft spacers</b> outboard of the guide arms, then fit all four "
            "identical <b>crank bars</b> and press the three <b>4 × 18 mm</b> brass short crank pins plus the "
            "<b>4 × 27 mm</b> long drive pin (back crankshaft) flush with the cranks' inner faces (a dab of CA holds them).",
            "<b>Phase carefully:</b> point both front cranks straight <b>up (0°)</b>, both back cranks straight "
            "<b>right (90°)</b>, and bisect them with the piston eccentricity at <b>45°</b> (upper-right). "
            "Lock all four cranks onto small filed flats with four <b>M3 × 8</b> tail set screws.",
        ],
    ),
    dict(
        id="rods",
        title="Pin spacers, ball-bearing connecting rods & crankpin caps",
        new={
            "spacer_pin": v("F", 22),
            "spacer_pin_3": v("F", 22),
            "rod_front": v("F", 52),
            "brg_rod_f_bot": v("F", 52),
            "brg_rod_f_top": v("F", 52),
            "pin_cover": v("F", 80),
            "pin_cover_2": v("F", 80),
            "spacer_pin_2": v("B", 22),
            "spacer_pin_4": v("B", 22),
            "rod_back": v("B", 52),
            "brg_rod_b_bot": v("B", 52),
            "brg_rod_b_top": v("B", 52),
            "pin_cover_3": v("B", 80),
        },
        cam=dict(target=[4, 20, 108], yaw=-0.72, pitch=0.20, distance=390),
        text=[
            "Slide a <b>6.2 mm OD pin spacer</b> onto each of the four 4 mm brass crank pins, followed by the "
            "front and back <b>connecting rods</b> (fitted with four <b>624ZZ</b> bearings).",
            "Press the three stepped brass <b>crankpin caps</b> onto the tips of the three short 4 mm pins "
            "(a tiny dab of CA retains each cap; its 6.2 mm inner boss clears the 624ZZ outer ring). "
            "Leave the back crankshaft's long 27 mm pin bare — it drives the coupling.",
        ],
    ),
    dict(
        id="fly_brg",
        title="Arched flywheel bearing (twin 685ZZ) onto baseplate",
        new={
            "flywheel_bearing": v("U", 60),
            "brg_fly_front": v("U", 60),
            "brg_fly_rear": v("U", 60),
        },
        cam=dict(target=[5, 105, 52], yaw=-0.88, pitch=0.24, distance=305),
        extra=[("M3 × 12 cap screw", 2)],
        text=[
            "Place the arched <b>flywheel bearing</b> (fitted with twin <b>685ZZ</b> bearings front and rear) "
            "near the back of the baseplate with its flat face forward and its 3/4 in rear boss facing back.",
            "Fasten it from underneath with two <b>M3 × 12</b> cap screws. Sight through the twin bearings to "
            "confirm collinear alignment with the crankshaft.",
        ],
    ),
    dict(
        id="coupling",
        title="Coupling and 5 mm brass flywheel shaft",
        new={
            "coupling": v("U", 66),
            "coupling_screws": v("U", 92),
            "flywheel_shaft": v("B", 122),
        },
        cam=dict(target=[5, 128, 56], yaw=-0.92, pitch=0.24, distance=355),
        text=[
            "Hold the <b>coupling</b> between the back connecting rod and the flywheel bearing with its offset "
            "4.5 mm drive socket engaging the back crankshaft's long 4 mm brass crank pin.",
            "Slide the <b>5 mm × 104 mm brass flywheel shaft</b> from behind through the twin 685ZZ bearings "
            "into the coupling (flush with its front face), and lock it with the recessed <b>M3 × 20</b> set screw.",
        ],
    ),
    dict(
        id="flywheel",
        title="Weighted flywheel onto the 5 mm flywheel shaft",
        new={
            "flywheel": v("B", 55),
            "tyre": v("B", 55),
            "flywheel_weights": v("B", 55),
            "flywheel_screws": v("B", 55, "U", 24),
        },
        cam=dict(target=[5, 130, 52], yaw=-0.95, pitch=0.24, distance=380),
        text=[
            "Slide the assembled <b>flywheel</b> (with its 40 wheel weights and red tyre) onto the rear of the "
            "5 mm flywheel shaft, hub forward, leaving a 0.5 mm running gap clear of the rear bearing boss.",
            "File a small flat on the brass shaft under the hub's set-screw hole and tighten the <b>M3 × 10</b> set screw.",
        ],
    ),
    dict(
        id="spool",
        title="Spool valve and hanging fulcrum link",
        new={
            "spool": v("D", 24),
            "link": v("D", 14, "R", 18),
            "pivot_pin_brk": v("F", 34),
        },
        no_arrow=["spool", "link"],
        arrows=[
            # Upward insertion arrow showing spool sliding straight up into the valve bore
            ([44.45, 8.0, 92.0], [44.45, 8.0, 123.0]),
            # Arrow from top of fulcrum link up-left into the valve bracket fork slot
            ([77.5, 19.05, 108.5], [64.5, 19.05, 116.5]),
        ],
        cam=dict(target=[58, 16, 114], yaw=-0.38, pitch=0.14, distance=220),
        text=[
            "Oil the <b>spool valve</b> lightly and slide it up into the valve block's bore with its machined "
            "<b>exhaust flat facing forward</b> toward the two front exhaust ports.",
            "Nest the top end of the <b>fulcrum link</b> inside the valve bracket fork and push the long "
            "<b>19 mm × 4 mm brass pivot pin</b> through both cheeks and the link.",
        ],
    ),
    dict(
        id="levers",
        title="Bell-crank lever pair, pivot pins and timing",
        new={
            "lever_front": v("F", 34),
            "lever_back": v("B", 34),
            "pivot_pin_mid": v("F", 58),
            "pivot_pin_eye": v("F", 58),
            "pivot_pin_str": v("F", 58),
        },
        cam=dict(target=[54, 19, 102], yaw=-0.52, pitch=0.18, distance=215),
        text=[
            "Straddle the fulcrum link, spool clevis eye, and eccentric strap small end between <b>lever, front</b> "
            "and <b>lever, back</b>: the longer <b>0.750 in</b> arm goes left to the spool eye, and the shorter "
            "<b>0.620 in</b> arm goes down-right to the eccentric strap.",
            "Push the three <b>16 mm × 4 mm brass pivot pins</b> through all three joints (retain the pins in "
            "the outer lever cheeks with a tiny touch of CA glue, leaving the centre links free to pivot).",
            "<b>Time the valve:</b> turn the flywheel to piston top dead centre (front crank 45° left of top, "
            "θ = 315°). Rotate the eccentric (~190° ahead of the front crank) until the upper port just begins "
            "opening to intake as the piston starts downward, then lock the eccentric to the shaft.",
        ],
    ),
]

STEPS = BENCH + ENGINE
