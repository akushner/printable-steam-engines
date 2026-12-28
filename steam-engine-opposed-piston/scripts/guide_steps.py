"""The build guide's steps (v2): what each one adds, where it comes from, and what to do.

Each step names the parts it adds, by their name in the assembly (a part, such as "crank_web") or by a
body's name (a single screw, such as "M3 x 20, web to hub"), with the way each has to travel to go in:
the picture draws it pulled out that far, with an arrow showing the way. lib/guide_pictures.py says what
else a step can hold.

Directions are the model's: x runs across the engine from left to right as you face the crank, -y is
toward you (the front), z is up.
"""
from layout import (TIMING_R, VALVE_PIN_A, VALVE_PIN_R, Y_DISC, Y_PORT, ZS, math)


def v(*moves):
    """v("F", 30, "U", 10) -> the sum of 30 mm toward the front and 10 mm up."""
    d = {"F": (0, -1, 0), "B": (0, 1, 0), "U": (0, 0, 1), "D": (0, 0, -1), "L": (-1, 0, 0), "R": (1, 0, 0)}
    out = [0.0, 0.0, 0.0]
    for k, n in zip(moves[::2], moves[1::2]):
        out = [o + n * c for o, c in zip(out, d[k])]
    return out


STILL = [0.0, 0.0, 0.0]


def twin(name):
    """The left-hand part of a pair is a second print (or a second piece) of the right-hand one."""
    return name[:-2] + "_r" if name.endswith("_l") else name


# --- the two loose rods, which are not parts of the engine ----------------------------------------------
# The 50 mm rod goes through the three crank discs into the column, straight below the shaft, and holds
# the pistons at inner dead centre. Home is 4 mm into the column. On the bench, and until step 13, its
# back end only just shows behind the hub's disc.
ROD50_HOME = -46.0              # the y of its front end when it is home in the column
ROD50_BENCH = -62.7             # ... and while the crank is put together


def rod50(y_front, move=None):
    t = {"name": "Timing rod, 50 mm", "base": [0.0, y_front, ZS - TIMING_R], "axis": [0, 1, 0], "radius": 1.5, "height": 50.0}
    if move:
        t["move"] = move
    return t


# The 20 mm rod stands in the right-hand hole of the port face (as you see it from behind), through the
# valve disc's notch.
_a = math.radians(VALVE_PIN_A)
ROD20_AT = [VALVE_PIN_R * math.cos(_a), Y_PORT - 3.0, ZS + VALVE_PIN_R * math.sin(_a)]


def rod20(move=None):
    t = {"name": "Timing rod, 20 mm", "base": ROD20_AT, "axis": [0, 1, 0], "radius": 1.5, "height": 20.0}
    if move:
        t["move"] = move
    return t


# The printed 0.24 mm valve float shim slipped behind the valve disc while clamping the driver
SHIM = {"name": "Valve float shim (0.24 mm)", "corner": [-7.0, Y_DISC[1], ZS + 2.5], "size": [14.0, 0.24, 15.0],
        "color": "#f2d24b"}

CRANK = ["shaft", "crank_hub", "crank_web", "crank_cap", "ecc_rod_r", "bearing_rod_r", "ecc_rod_l", "bearing_rod_l",
         "M3 x 8, set screw on the shaft's flat", "M3 x 20, web to hub", "M3 x 12, cap to web"]
ARM_R = ["arm_r", "pin_top_r", "piston_rod_r", "piston_r", "pin_wrist_r", "bushing_r"]
ARM_L = ["arm_l", "pin_top_l", "piston_rod_l", "piston_l", "pin_wrist_l", "bushing_l"]
COVER = ["chest_cover", "bearing_rear", "barb"]
WHEEL = ["flywheel", "tyre", "flywheel_weights"]

# --- on the bench, before the engine is put together ----------------------------------------------------
BENCH = [
    dict(id="b_front", title="Front bearing into the column", at="column",
         new={"column": STILL, "bearing_front": v("F", 30)},
         cam=dict(target=[0, -6, 60], yaw=-0.62, pitch=0.25, distance=155),
         text=["Press a <b>624</b> bearing into the boss on the front of the column until it stops. It then stands "
               "0.3 mm proud of the boss.",
               "It takes firm thumb pressure, or a gentle squeeze in a vice. To take it out again, push it from "
               "behind, through the hole round the shaft."]),
    dict(id="b_cover", title="Rear bearing and barb into the chest cover", at="cover",
         new={"chest_cover": STILL, "bearing_rear": v("B", 30), "barb": v("U", 32)},
         cam=dict(target=[0, 30, 68], yaw=2.5, pitch=0.3, distance=160),
         extra=[("PTFE tape", "a turn")],
         text=["Press the other <b>624</b> into the back of the chest cover, from outside, until it stops.",
               "Wrap a turn of <b>PTFE tape</b> round the M8 × 1.25 hose barb (printed or bought brass) and screw "
               "it into the deep top socket of the cover, by hand."]),
    dict(id="b_rods", title="A bearing into each eccentric rod", at="rod_r",
         new={"ecc_rod_r": STILL, "bearing_rod_r": v("B", 24)},
         also=["ecc_rod_l", "bearing_rod_l"], also_at="rod_l",
         cam=dict(target=[18, -14, 59.5], yaw=-2.55, pitch=0.4, distance=110),
         text=["Lay a <b>687</b> bearing on the bench. Hold the rod with the face that lay on the printer's bed "
               "downward, and push its ring down over the bearing until that face meets the bench.",
               "The bearing is then level with that face. It stands 1 mm out of the other face, which is the side "
               "with the block of the fork.",
               "Do the same with the other rod."]),
    dict(id="b_top", title="A piston rod on each arm", at="arm_r",
         new={"arm_r": STILL, "piston_rod_r": v("U", 26), "pin_top_r": v("F", 28)},
         also=["arm_l", "piston_rod_l", "pin_top_l"], also_at="arm_l",
         cam=dict(target=[34, -24, 104], yaw=-0.6, pitch=0.3, distance=135),
         text=["Pass the round top of an arm up through the eye of a <b>piston rod</b>. The arm's cut-away side "
               "faces the piston rod, and so does the hook of its round top.",
               "Press a 10 mm <b>top pin</b> through one side of the eye, through the arm and into the other side. "
               "Leave its ends just inside the eye's faces.",
               "Both arms are the same print. Make up the second one turned over, so that the cut-away sides face "
               "each other across the engine."]),
    dict(id="b_wrist", title="A piston on each piston rod", at="arm_r",
         new={"piston_r": v("L", 32), "pin_wrist_r": v("F", 34)},
         also=["piston_l", "pin_wrist_l"], also_at="arm_l",
         cam=dict(target=[18, -26, 108], yaw=-0.55, pitch=0.35, distance=140),
         text=["Put the flared boss of the piston rod into the slot in the back of its piston and line up the holes.",
               "Press a 22 mm <b>wrist pin</b> through the piston's wall, through the rod and into the far wall. "
               "Pliers leave it level with the piston's surface.",
               "Push it on with a nail or the shank of a small drill until both its ends are the same distance "
               "below the surface, about 2 mm. "
               "Neither end may stand out: a metal pin would scratch the tube."]),
    dict(id="b_wheel", title="Weights and tyre onto the flywheel", at="wheel",
         new={"flywheel": STILL, "flywheel_weights": v("F", 32), "tyre": v("F", 68)},
         cam=dict(target=[0, 26, 60], yaw=-0.75, pitch=0.3, distance=295),
         text=["Cut <b>24 segments</b> from the strip of 1/8 oz <b>wheel weights</b> in one piece. Peel the backing "
               "off and lay the strip round the 97 mm wheel's channel, with a segment on each flat.",
               "Press the red <b>tyre</b> on from the front of the wheel, its open end first, until its lip meets "
               "the front of the rim. The front is the side away from the spokes."]),
]

# --- assembly, steps 1 to 25 ----------------------------------------------------------------------------
ENGINE = [
    dict(id="column", title="Column onto the foot",
         new={"foot": STILL, "column": v("U", 30), "bearing_front": v("U", 30),
              "M3 x 12, column front to foot": v("U", 56), "M3 x 12, column front to foot 2": v("U", 56),
              "M3 x 12, column right buttress": v("R", 30), "M3 x 12, column left buttress": v("L", 30)},
         arrows=[([0, 4, 152], [0, 4, 134])],
         cam=dict(target=[0, 6, 56], yaw=-0.6, pitch=0.32, distance=285),
         text=["Seat the <b>column</b> between the foot's twin rear A-frame buttresses, with its bearing boss "
               "facing the foot's front edge.",
               "Drive two <b>M3 × 12</b> screws straight down through the column's front pads into the foot, and "
               "two <b>M3 × 12</b> horizontally from the left and right sides through the A-frame buttresses into "
               "the column. Tighten all four snugly."]),
    dict(id="block_rings", title="O-rings into the cylinder block", at="block",
         new={"cyl_block": STILL, "oring_tube_l": v("L", 32), "oring_tube_r": v("R", 32)},
         cam=dict(target=[0, -22, 112], yaw=-0.4, pitch=0.3, distance=160),
         extra=[("Silicone grease", "a smear")],
         text=["Grease two <b>30 × 2 O-rings</b> and lay one in the groove inside each end of the clear "
               "<b>cylinder block</b>."]),
    dict(id="block", title="O-ring and cylinder block onto the column",
         new={"oring_block": v("F", 18),
              "cyl_block": v("F", 40), "oring_tube_l": v("F", 40), "oring_tube_r": v("F", 40),
              "M3 x 20, cylinder block": v("B", 36), "M3 x 20, cylinder block 2": v("B", 36),
              "M3 x 20, cylinder block 3": v("B", 36), "M3 x 20, cylinder block 4": v("B", 36)},
         arrows=[([16, -34, 111.92], [16, -10, 111.92])],
         cam=dict(target=[0, -8, 112], yaw=-1.05, pitch=0.3, distance=220),
         text=["Press the lightly greased <b>22 × 2 O-ring</b> into the stadium groove on the column's front face.",
               "Hold the cylinder block against the column over the O-ring and put in four <b>M3 × 20</b> screws "
               "from behind the column (no washers needed). Tighten evenly until the block meets the column."]),
    dict(id="tubes", title="Tube halves into the block",
         new={"tube_r": v("R", 54), "tube_l": v("L", 54)},
         cam=dict(target=[0, -20, 112], yaw=-0.3, pitch=0.3, distance=275),
         text=["Push each 35 mm <b>acrylic tube half</b> into the block, bevelled end first, with a gentle twist, "
               "past the greased O-ring until it seats against its inner stop."]),
    dict(id="retainers", title="Tube retainers onto the block",
         new={"tube_retainer_r": v("R", 34), "tube_retainer_l": v("L", 34),
              "M3 x 12, right tube retainer top": v("U", 28), "M3 x 12, right tube retainer bottom": v("D", 28),
              "M3 x 12, left tube retainer top": v("U", 28), "M3 x 12, left tube retainer bottom": v("D", 28)},
         cam=dict(target=[0, -18, 112], yaw=-0.42, pitch=0.28, distance=255),
         text=["Slip the twin brass <b>tube retainers</b> over the outer ends of both acrylic tubes so their rear "
               "tie-bars wrap cleanly over the top and bottom of the cylinder block.",
               "Secure them with four <b>M3 × 12</b> screws (two top, two bottom). This locks both acrylic tubes "
               "mechanically past 100 kPa with zero drilling in the acrylic and an unobstructed front view."]),
    dict(id="shaft", title="Shaft into the crank hub", at="crank",
         new={"crank_hub": STILL, "shaft": v("B", 82), "M3 x 8, set screw on the shaft's flat": v("U", 26)},
         cam=dict(target=[0, 40, 60], yaw=-2.0, pitch=0.3, distance=250),
         extra=[("M3 hex nut", 1)],
         text=["Drop an <b>M3 hex nut</b> into the hub's rear captive slot and start an <b>M3 × 8</b> set screw.",
               "Push the 70 mm <b>shaft</b> in from the hub end, flat aligned with the screw, until flush with the "
               "disc's front face, and tighten firmly."]),
    dict(id="rod_rear", title="Rear eccentric rod", at="crank",
         new={"ecc_rod_r": v("F", 26), "bearing_rod_r": v("F", 26)},
         cam=dict(target=[12, -16, 60], yaw=-0.75, pitch=0.3, distance=190),
         text=["Take one eccentric rod. Hold it with its bearing's flush face (the face that lay on the bed) toward "
               "the hub, and the block of its fork away from the hub.",
               "Push its bearing over the hub's ribbed spigot until the inner ring meets the small raised land."]),
    dict(id="web", title="Crank web, and the 50 mm rod", at="crank",
         new={"crank_web": v("F", 30), "M3 x 20, web to hub": v("F", 58)},
         tools=[rod50(ROD50_BENCH, v("F", 62))],
         arrows=[([0, -80, ZS - TIMING_R], [0, -66, ZS - TIMING_R])],
         cam=dict(target=[10, -55, 58], yaw=-1.0, pitch=0.3, distance=280),
         extra=[("Metal rod Ø3 × 50 mm, loose", 1)],
         text=["Seat the <b>crank web</b>'s blind double-D pocket over the double-D key on the hub's spigot. It "
               "should fit cleanly without shake.",
               "Start an <b>M3 × 20</b> screw through the web into the hub (no washer needed). Swing the eccentric "
               "rod clear of the timing hole near the web's rim, push the loose <b>50 mm rod</b> through both discs, "
               "and tighten the screw snugly."]),
    dict(id="rod_front", title="Front eccentric rod", at="crank",
         new={"ecc_rod_l": v("F", 30), "bearing_rod_l": v("F", 30)},
         tools=[rod50(ROD50_BENCH)],
         cam=dict(target=[-8, -32, 60], yaw=-0.75, pitch=0.3, distance=200),
         text=["Take the other eccentric rod, its bearing's flush face away from the web and its fork block toward "
               "the web.",
               "Push its bearing over the web's ribbed spigot until the inner ring meets the land."]),
    dict(id="cap", title="Crank cap", at="crank",
         new={"crank_cap": v("F", 34), "M3 x 12, cap to web": v("F", 62)},
         tools=[rod50(ROD50_BENCH)],
         cam=dict(target=[-4, -50, 60], yaw=-0.95, pitch=0.3, distance=230),
         text=["Slide the <b>crank cap</b> over the 50 mm rod and seat its blind double-D pocket onto the web's "
               "double-D key.",
               "Put in an <b>M3 × 12</b> screw (no washer needed). With the 50 mm rod through all three discs, "
               "tighten snugly: the thickened 6 mm web keeps the screw tip 3.2 mm clear of the rear rod."]),
    dict(id="crank_check", title="Check the crank", at="crank", pale=False,
         new={},
         tools=[rod50(ROD50_BENCH)],
         cam=dict(target=[0, -18, 58], yaw=-2.35, pitch=0.3, distance=210),
         text=["Both eccentric rods should swing freely, and the blocks of their forks should point toward each "
               "other.",
               "Leave the 50 mm rod in the discs. Pull it forward until its back end only just shows behind the "
               "hub's disc."]),
    dict(id="crank_in", title="Crank into the column",
         new={p: v("F", 46) for p in CRANK},
         tools=[rod50(ROD50_BENCH, v("F", 46))],
         arrows=[([34, -52, 78], [34, -14, 78])],
         cam=dict(target=[0, -22, 62], yaw=-0.95, pitch=0.3, distance=310),
         text=["Hold the crank in front of the column with the 50 mm rod straight below the shaft.",
               "Swing the rear eccentric rod (next to the hub) out to the right and the front one out to the left, "
               "so each lies above the 50 mm rod. Once inserted, the cylinder above and the rod below keep each "
               "rod on its own side.",
               "Pass the shaft through the front bearing in the column until the hub meets the bearing's inner ring."]),
    dict(id="rod_home", title="The 50 mm rod into the column",
         new={},
         tools=[rod50(ROD50_BENCH)],
         arrows=[([0, -96, ZS - TIMING_R], [0, -66, ZS - TIMING_R])],
         cam=dict(target=[0, -40, 56], yaw=-0.95, pitch=0.3, distance=220),
         text=["Push the 50 mm rod home into the small hole in the column's front face, straight below the shaft. "
               "Turn the crank slightly until the rod finds the hole.",
               "The crank is now locked at inner dead centre, and the hub's set screw points straight up.",
               "Let the two eccentric rods rest on the 50 mm rod."]),
    dict(id="valve", title="Set the valve",
         new={"valve_disc": v("B", 26), "valve_driver": v("B", 48), "M3 x 8, set screw on the shaft": v("B", 48)},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[0, 30, 60], yaw=2.6, pitch=0.25, distance=200),
         extra=[("M3 hex nut", 1), ("Valve float shim (0.24 mm)", 1), ("Metal rod Ø3 × 20 mm, loose", 1),
                ("Thin oil", "a drop")],
         text=["Set the valve now, from behind the engine. It takes the <b>valve disc</b>, the <b>driver</b> with a "
               "captive <b>M3 hex nut</b> and <b>M3 × 8</b> screw, the printed <b>0.24 mm shim</b> and the loose "
               "20 mm rod.",
               "The next two pages show how. Then come back to step 15."]),
    dict(id="washer", title="Seal washer",
         new={"seal_washer": v("B", 30)},
         arrows=[([0, 54, 68.5], [0, 31, 68.5])],
         cam=dict(target=[0, 28, 60], yaw=2.6, pitch=0.25, distance=150),
         extra=[("Silicone grease", "a smear")],
         text=["Put a light smear of grease on the <b>seal washer</b>'s flat bed face.",
               "Slide the washer onto the shaft, that face to the back, so supply air presses it cleanly against "
               "the inside floor of the chest cover."]),
    dict(id="cover", title="Chest cover",
         new={"oring_cover": v("B", 24), **{p: v("B", 50) for p in COVER},
              "M3 x 20, chest cover to column": v("B", 82), "M3 x 20, chest cover to column 2": v("B", 82),
              "M3 x 20, chest cover to column 3": v("B", 82), "M3 x 20, chest cover to column 4": v("B", 82)},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[0, 30, 64], yaw=2.45, pitch=0.28, distance=270),
         extra=[("Silicone grease", "a smear")],
         text=["Grease the last <b>30 × 2 O-ring</b> and press it into the groove in the chest cover's rim.",
               "Slide the clear cover onto the shaft, barb upward, and bolt it <b>from the rear</b> into the "
               "column with four <b>M3 × 20</b> screws (no washers needed). Tighten the four evenly.",
               "Because all four screws enter from behind, you can remove the cover in seconds later to inspect or "
               "re-time the valve without disturbing the crank."]),
    dict(id="bushing", title="Bushing into the arm", at="arm_r",
         new={"bushing_r": v("B", 22)},
         also=["bushing_l"], also_at="arm_l",
         cam=dict(target=[38, -20, 16], yaw=-2.45, pitch=0.3, distance=105),
         text=["Push a <b>pivot bushing</b> into the bottom eye of each rocker arm, from the side that will face the "
               "foot, so its thin flange lies between the arm and the foot."]),
    dict(id="arm", title="Piston into its tube, arm onto the foot",
         new={**{p: v("R", 62) for p in ARM_R}, "M3 x 20, arm pivot": v("F", 38)},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[28, -14, 62], yaw=-0.35, pitch=0.22, distance=315),
         extra=[("Thin oil", "a drop")],
         text=["Put a drop of oil (or whisper of silicone grease) on the piston and slide it, crown first, into its "
               "acrylic tube. Let the arm hang.",
               "Line the bushing up with the hole in the foot's front edge and drive an <b>M3 × 20</b> screw straight "
               "through the bushing into the foot (no washer needed). Tighten it.",
               "The proud bushing shoulder clamps against the foot without pinching the arm: the arm must swing "
               "freely with a trace of front-to-back play."]),
    dict(id="cheek", title="Cheek onto the eccentric rod",
         new={"rod_cheek_r": v("F", 24), "M3 x 12, fork cheek": v("F", 50)},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[32, -34, 60], yaw=-0.8, pitch=0.3, distance=140),
         text=["Swing the eccentric rod's small end up to the arm's middle hole. The rod's end lies on one side of "
               "the arm.",
               "Lay a <b>fork cheek</b> on the other side, and put an <b>M3 × 12</b> screw through the cheek into "
               "the block on the rod. Leave the screw loose for now.",
               "On this right-hand side, the screw goes in from the front."]),
    dict(id="mid_pin", title="Middle pin",
         new={"pin_mid_r": v("F", 30)},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[32, -34, 60], yaw=-0.8, pitch=0.3, distance=140),
         text=["Line up the three holes and press a <b>middle pin</b> (14.0 mm) through the cheek, the arm and the "
               "rod with pliers: one jaw on the pin, the other on the far side of the fork, round the hole. Hold the "
               "arm steady while you press.",
               "Stop when the pin is just below the fork's faces on both sides. Now tighten the cheek's screw."]),
    dict(id="left", title="The other side",
         new={**{p: v("L", 62) for p in ARM_L}, "M3 x 20, arm pivot 1": v("F", 38),
              "rod_cheek_l": v("B", 24), "M3 x 12, fork cheek 1": v("B", 64), "pin_mid_l": v("F", 30)},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[-28, -14, 62], yaw=0.4, pitch=0.22, distance=315),
         text=["Repeat steps 18 to 20 for the left-hand side (its bushing went in at step 17).",
               "Here the cheek lies behind the arm, and its M3 × 12 screw goes in from behind, past the side of the "
               "column: use the short leg of a 2 mm hex key."]),
    dict(id="align", title="Check arm clearances", pale=False,
         new={},
         tools=[rod50(ROD50_HOME)],
         cam=dict(target=[0, -16, 86], yaw=-0.25, pitch=0.85, distance=265),
         text=["Look down at each rocker arm where it passes through its piston-rod eye and its eccentric-rod fork. "
               "Each arm should sit near the middle of both slots without rubbing either cheek.",
               "The twin rear A-frame buttresses lock the column square to the foot automatically. If a fork cheek "
               "rubs slightly, loosen its M3 × 12 screw a hair, centre the cheek on the pin, and re-tighten."]),
    dict(id="wheel", title="Flywheel",
         new={**{p: v("B", 52) for p in WHEEL},
              "M3 x 12, set screw on the shaft's flat": [0.0, 68.0, 26.0]},
         tools=[rod50(ROD50_HOME)],
         arrows=[([0, 96, 114], [0, 62, 114])],
         cam=dict(target=[0, 56, 66], yaw=2.35, pitch=0.28, distance=330),
         extra=[("M3 hex nut", 1)],
         text=["Drop an <b>M3 hex nut</b> into the flywheel's open front-top angled chute and start an "
               "<b>M3 × 12</b> screw into the 32° rear-angled clamp boss.",
               "Slide the 97 mm <b>flywheel</b> onto the rear shaft tail (spokes to the back), pressing the crank "
               "cap gently against the front bearing until the hub's inner-race land kisses the rear 624 bearing.",
               "Align the clamp over the rear shaft flat (straight up while the 50 mm rod is in) and tighten the "
               "M3 × 12 screw cleanly from behind with a straight 2 mm hex key through the open top spoke bay."]),
    dict(id="run_in", title="Rod out, oil, and turn it over", pale=False,
         new={},
         tools=[rod50(ROD50_HOME, v("F", 34))],
         arrows=[([0, -52, ZS - TIMING_R], [0, -76, ZS - TIMING_R])],
         cam=dict(target=[0, -8, 62], yaw=-0.6, pitch=0.25, distance=285),
         extra=[("Thin oil", "a few drops")],
         text=["Pull out the 50 mm rod.",
               "Put a drop of thin oil on each pin, on both pivot bushings, on each piston, and on the valve's face "
               "(through the hose barb).",
               "Spin the flywheel by hand. If it feels pinched, loosen the rear-angled flywheel screw, back the "
               "wheel off a hair from the rear bearing, and re-tighten."]),
    dict(id="board", title="Onto a board, if you like",
         new={"#6 x 3/4 in flathead wood screw, board": v("U", 36),
              "#6 x 3/4 in flathead wood screw, board 2": v("U", 36),
              "#6 x 3/4 in flathead wood screw, board 3": v("U", 36),
              "#6 x 3/4 in flathead wood screw, board 4": v("U", 36)},
         cam=dict(target=[0, 4, 30], yaw=-0.22, pitch=0.92, distance=340),
         text=["To fix the engine to a wooden base, drill 3/32 in pilot holes through all four corner countersinks "
               "of the foot and drive four <b>#6 × ¾ in</b> flathead wood screws.",
               "All four corners are accessible straight down with the engine fully assembled."]),
]

# --- setting the valve, from behind. The numbers are the sub-steps of step 14 ---------------------------
DRIVER = ["valve_driver", "M3 x 8, set screw on the shaft"]
VALVE = [
    dict(id="v_disc", title="Valve disc onto the shaft", number="1·2",
         new={"valve_disc": v("B", 30)},
         hide=DRIVER,
         tools=[rod50(ROD50_HOME)],
         arrows=[([0, 42, 74], [0, 22, 74])],
         cam=dict(target=[0, 26, 60], yaw=2.5, pitch=0.2, distance=135),
         text=["The 50 mm rod holds the crank at inner dead centre (step 13).",
               "Put a drop of thin oil on the column's lapped back face. Slide the <b>valve disc</b> onto the shaft, "
               "the face with the recessed pocket toward the column."]),
    dict(id="v_rod", title="The 20 mm rod finds the timing", number="3·4",
         new={"valve_disc": STILL},
         hide=DRIVER,
         tools=[rod20(v("B", 30))],
         cam=dict(target=[-2, 28, 58], yaw=2.98, pitch=0.42, distance=115),
         text=["In the column's back face, below the shaft, are two small holes, one each side. Turn the disc until "
               "its notch is over the right-hand hole (seen from behind) and stand the loose <b>20 mm rod</b> in "
               "that hole, through the notch.",
               "Turn the disc counter-clockwise (seen from behind) until the edge of the notch stops gently "
               "against the rod."]),
    dict(id="v_driver", title="Driver, with the 0.24 mm float shim", number="5–7",
         new={"valve_driver": v("B", 30), "M3 x 8, set screw on the shaft": v("B", 30)},
         tools=[rod20(), SHIM],
         arrows=[([0, 46, 73], [0, 28, 73])],       # above the shaft: the driver hides the arrow along it
         cam=dict(target=[2, 30, 60], yaw=2.6, pitch=0.25, distance=135),
         text=["Drop an <b>M3 hex nut</b> into the valve driver's captive slot and start an <b>M3 × 8</b> set "
               "screw. Slip the printed <b>0.24 mm valve shim</b> over the shaft behind the valve disc.",
               "Slide the <b>driver</b> onto the shaft, pegs first, so its two pegs drop into the holes in the "
               "disc's back (it fits only one way), pushing the driver lightly against the shim.",
               "Turn the driver counter-clockwise too, as far as its pegs' play allows, holding the disc against "
               "the rod. Pull the shaft gently toward you and tighten the driver's <b>M3 × 8</b> screw (pointing "
               "left as seen from behind).",
               "<b>Remove the 0.24 mm shim and the 20 mm rod</b> before closing the chest! Leave the 50 mm rod in "
               "until step 24."]),
]

STEPS = BENCH + ENGINE[:14] + VALVE + ENGINE[14:]
