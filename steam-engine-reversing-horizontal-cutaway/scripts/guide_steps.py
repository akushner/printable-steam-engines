"""The build guide's assembly steps: what each step adds, where it comes from, and what to do.

Each step names the parts it adds, by their name in the assembly (an occurrence, such as "crank_web")
or by a body's name (a single screw, such as "M3 x 8, wrist pin"), with the way each one has to travel
to go in: the picture draws it pulled out that far, with an arrow showing the way. Everything fitted
in earlier steps is drawn pale; `only` limits the picture to a few parts, for a step done on the bench.

Directions are world directions: x runs along the engine from the cylinder toward the flywheel, -y is
toward you (the window side), z is up.
"""


def v(*moves):
    """v("F", 30, "U", 10) -> the sum of 30 mm toward the front and 10 mm up."""
    d = {"F": (0, -1, 0), "B": (0, 1, 0), "U": (0, 0, 1), "D": (0, 0, -1), "L": (-1, 0, 0), "R": (1, 0, 0)}
    out = [0.0, 0.0, 0.0]
    for k, n in zip(moves[::2], moves[1::2]):
        out = [o + n * c for o, c in zip(out, d[k])]
    return out


STILL = [0.0, 0.0, 0.0]

# Cameras: {target, yaw, pitch, distance}. yaw 0 looks at the front; negative swings round to the
# flywheel's side, about 2.6 looks from behind; a negative pitch looks up from below.
FRONT_LEFT = {"yaw": 0.55, "pitch": 0.32}
FRONT_RIGHT = {"yaw": -0.5, "pitch": 0.3}
BEHIND = {"yaw": 2.65, "pitch": 0.3}

CYL_GROUP = ["cylinder", "legs", "barb", "valve", "valve_driver", "valve_spindle", "gland_valve",
             "piston", "gland_piston", "frame", "piston_rod", "crosshead",
             "M3 x 10, legs to cylinder", "M3 x 10, legs to cylinder 2",
             "M3 x 10, legs to cylinder 3", "M3 x 10, legs to cylinder 4",
             "M3 x 12, frame to cylinder", "M3 x 12, frame to cylinder 2"]
WHEEL = ["flywheel", "flywheel_tyre", "flywheel_weights", "tail_pin"]

ENGINE = [
    dict(id="legs", title="Legs under the cylinder", at="cylinder",
         new={"cylinder": STILL, "legs": v("D", 32),
              "M3 x 10, legs to cylinder": v("D", 62), "M3 x 10, legs to cylinder 2": v("D", 62),
              "M3 x 10, legs to cylinder 3": v("D", 62), "M3 x 10, legs to cylinder 4": v("D", 62)},
         cam=dict(target=[-192, 6, 48], yaw=0.6, pitch=-0.42, distance=190),
         text=["Screw the <b>legs</b>, one arched piece, under the cylinder with four <b>M3 × 10</b>, from "
               "below, up through the top of the arch. Their front face goes flush with the cut face."]),
    dict(id="barb", title="Inlet barb", at="cylinder",
         new={"barb": v("L", 46)},
         cam=dict(target=[-222, 4, 90], yaw=0.75, pitch=0.25, distance=175),
         extra=[("PTFE tape", "a turn")],
         text=["Wrap one turn of <b>PTFE tape</b> round the barb's thread.",
               "Screw it into the round boss on the left end of the cylinder: by hand, then just an eighth of a "
               "turn more with a 10 mm spanner. The threads are plastic, so don't force it."]),
    dict(id="valve", title="Slide valve and its spindle", at="cylinder",
         new={"valve": v("F", 42), "valve_driver": v("F", 42), "valve_spindle": v("F", 42),
              "gland_valve": v("R", 34)},
         cam=dict(target=[-180, -16, 100], yaw=0.65, pitch=0.5, distance=165),
         extra=[("Metal rod Ø3 × 63 mm", 1)],
         text=["Lay the <b>slide valve</b> on the port face, hollow side down, the step for the spindle toward you.",
               "Press the <b>driver</b> onto the 3 mm rod, 1.5 mm from one end. From inside the chest, feed "
               "the long end out through the right-hand wall and drop the driver into the valve's notch.",
               "Slide the <b>valve rod gland</b> over the rod from outside, neck outward, and press it into the "
               "wall, flat side toward you. The rod must slide freely: if not, run a 1/8 in (3.2 mm) drill "
               "through."]),
    dict(id="piston", title="Piston and piston-rod gland", at="cylinder",
         new={"piston": v("F", 45, "L", 29), "gland_piston": v("F", 45)},
         via={"piston": v("L", 29)},        # it goes in at the head end; the rod slides it along later
         cam=dict(target=[-178, -18, 76], yaw=0.65, pitch=0.5, distance=170),
         text=["Push the <b>piston</b> into the bore at the far left end, where the lips are eased for it: flat "
               "side toward you, the hole for the rod facing right. It goes in nowhere else: don't force it past "
               "the thin lips, which seal it.",
               "Slide it a little to the right, where the bore wraps round it and holds it in.",
               "Put the <b>piston-rod gland</b> into its seat in the right-hand end of the cylinder, flat "
               "side toward you."]),
    dict(id="frame", title="Frame", at="cylinder",
         new={"frame": v("R", 40), "M3 x 12, frame to cylinder": v("R", 75), "M3 x 12, frame to cylinder 2": v("R", 75)},
         cam=dict(target=[-125, 4, 80], yaw=-0.55, pitch=0.3, distance=270),
         text=["Screw the <b>frame</b>'s flange to the right-hand end of the cylinder with two <b>M3 × 12</b>. "
               "They sit behind the guide bars.",
               "The flange holds the piston-rod gland in."]),
    dict(id="rod", title="Piston rod and crosshead", at="cylinder",
         new={"piston_rod": v("R", 95), "crosshead": v("F", 28)},
         cam=dict(target=[-120, -6, 72], yaw=-0.3, pitch=0.3, distance=230),
         extra=[("Metal rod Ø4 × 82 mm", 1)],
         text=["Push the 4 mm rod through the notch in the frame's flange, the gland and the cylinder end, and "
               "press it into the piston until it bottoms. Hold the piston against the left end of the bore "
               "while you push.",
               "Hook the black <b>crosshead</b> over the upper guide bar in the gap where the lower bar stops, long "
               "end toward the cylinder, and slide it left onto both bars. Press it onto the rod until the rod "
               "bottoms in its socket."]),
    dict(id="bearings", title="Bearings into the pedestals", at="pedestals",
         new={"pedestal_front": STILL, "pedestal_rear": STILL, "bearing_front": v("B", 26, "U", 22),
              "bearing_rear": v("F", 26, "U", 22)},
         cam=dict(target=[0, 17, 60], yaw=-1.3, pitch=0.25, distance=150),
         extra=[("Ball bearing 687ZZ (7 × 14 × 5)", 1), ("Ball bearing 624ZZ (4 × 13 × 5)", 1)],
         text=["Press the <b>687</b> bearing (the bigger hole) into the back of the front pedestal.",
               "Press the <b>624</b> bearing into the front of the rear pedestal. It stands 0.8 mm proud of the "
               "face: that is meant to be.",
               "To get a bearing out again, push it from the other side with a rod through the hole behind it: "
               "an 8 mm (5/16 in) drill shank for the 687, a 5 mm (7/32 in) one for the 624, so it pushes only on "
               "the inner ring."]),
    dict(id="wheel", title="Weights, tyre and tail pin", at="wheel",
         new={"flywheel": STILL, "flywheel_weights": v("F", 40), "flywheel_tyre": v("F", 85), "tail_pin": v("B", 28)},
         cam=dict(target=[0, -22, 70], yaw=-0.75, pitch=0.3, distance=280),
         extra=[("Strip of 24 stick-on wheel weights", 1), ("Metal rod Ø4 × 15 mm", 1)],
         text=["Peel the paper off a strip of 24 <b>wheel weights</b> and wrap it round the channel in the rim, "
               "sticky side down, one segment on each flat. Start with an end against a spoke's line and press "
               "each segment down as you go. The ends meet with a gap of a millimetre or two.",
               "Slide the red <b>tyre</b> on from the shaft side, plain edge first, until its lip meets the rim.",
               "Press the 15 mm <b>tail pin</b> into the hole in the back of the hub until it stops."]),
    dict(id="front_ped", title="Front pedestal and flywheel",
         new={"base": STILL, "pedestal_front": v("U", 75), "bearing_front": v("U", 75),
              "M3 x 12, front pedestal to base": v("D", 34), "M3 x 12, front pedestal to base 2": v("D", 34),
              **{w: v("B", 80) for w in WHEEL}},
         cam=dict(target=[-10, 30, 50], yaw=-2.25, pitch=0.35, distance=300),
         text=["Stand the <b>front pedestal</b> on the base, its round boss facing forward, over the front pair "
               "of holes. Put two <b>M3 × 12</b> screws with washers up through the base into it, and leave them "
               "a little loose. They go in from underneath, where the picture can't show them.",
               "Pass the flywheel's shaft through the bearing from behind and press it home onto the three ribs."]),
    dict(id="rear_ped", title="Rear pedestal",
         new={"pedestal_rear": v("B", 45), "bearing_rear": v("B", 45), "M3 x 12, rear pedestal to base": v("D", 34),
              "M3 x 12, rear pedestal to base 2": v("D", 34)},
         cam=dict(target=[0, 30, 50], yaw=-2.3, pitch=0.35, distance=230),
         text=["Slide the <b>rear pedestal</b> along the base's top from behind, so its bearing goes over the "
               "tail pin, until its holes are over the rear pair in the base.",
               "Put two <b>M3 × 12</b> screws with washers up through the base into it. Ease it back a hair so "
               "the bearing doesn't press on the hub, and spin the wheel: it should turn freely. Now tighten "
               "all four pedestal screws. The shaft has lined both pedestals up, and they stay that way."]),
    dict(id="mount_cyl", title="Cylinder and frame onto the base",
         new={**{p: v("F", 45) for p in CYL_GROUP},
              "M3 x 8, legs to base": v("D", 34), "M3 x 8, legs to base 2": v("D", 34),
              "M3 x 8, legs to base 3": v("D", 34), "M3 x 8, legs to base 4": v("D", 34),
              "M3 x 10, frame to front pedestal": v("F", 40)},
         arrows=[([0, -39, 70], [0, -7, 70])],       # the frame's ring, onto the pedestal's boss
         cam=dict(target=[-80, -8, 62], yaw=-1.05, pitch=0.38, distance=360),
         text=["Stand the cylinder and frame on the base about 12 mm in front of their place (the picture draws "
               "them further out), so that the ring at the end of the frame is just in front of the end of the "
               "flywheel's shaft.",
               "Slide them straight back. The ring goes over the shaft and onto the front pedestal's boss, until "
               "the frame meets the arm that reaches out from the pedestal behind it. The end of the boss is then "
               "level with the front of the ring, and the four feet are over their holes.",
               "Fix the feet from below with four <b>M3 × 8</b> and washers. Then screw the frame to the "
               "pedestal's arm with an <b>M3 × 10</b> and a washer, from the front, through the hole in the frame "
               "a little left of the ring. This is what keeps the frame from flexing."]),
    dict(id="crank", title="Crank web",
         new={"crank_web": v("F", 40), "M3 x 10 countersunk, web on shaft": v("F", 72)},
         cam=dict(target=[0, -28, 76], yaw=-0.95, pitch=0.25, distance=175),
         text=["Push the <b>crank web</b> onto the flats of the shaft, crank pin toward you, and fix it with the "
               "<b>countersunk M3 × 10</b>."]),
    dict(id="conrod", title="Connecting rod",
         new={"conrod": v("F", 30), "M3 x 16, wrist pin": v("B", 30)},
         cam=dict(target=[-45, -8, 76], yaw=-0.35, pitch=0.3, distance=230),
         text=["Put the red <b>connecting rod</b>'s long pin through the crosshead from the front, and its other "
               "end over the crank pin.",
               "Fit an <b>M3 × 16</b> and a washer into the back of the wrist pin (reach it from behind the engine). "
               "It slides down the middle of the pin and cuts its thread in the rod behind it: turn it in until "
               "the washer meets the pin's end, then stop. An M3 tap run into the rod first makes it easier."]),
    dict(id="return_crank", title="Return crank",
         new={"return_crank": v("F", 42), "M3 x 8, return crank on crank pin": v("F", 72)},
         cam=dict(target=[2, -32, 78], yaw=-0.95, pitch=0.25, distance=175),
         text=["Push the <b>return crank</b> onto the flats at the end of the crank pin, its arm pointing back "
               "toward the shaft, so its pin ends up close to the shaft's centre.",
               "Fix it with an <b>M3 × 8</b> and a washer. This also keeps the connecting rod on."]),
    dict(id="knuckle", title="Valve knuckle",
         new={"valve_knuckle": v("R", 26), "M3 x 6, valve spindle clamp": v("R", 26, "U", 18)},
         cam=dict(target=[-138, -8, 104], yaw=-0.45, pitch=0.35, distance=140),
         text=["Slide the <b>valve knuckle</b> onto the free end of the valve rod, pin toward you and screw hole on "
               "top, its outer face level with the end of the rod.",
               "Nip it there with an <b>M3 × 6</b> in the top. You will set it exactly later (Setting the valve)."]),
    dict(id="weigh", title="Weigh shaft and lifting arm",
         new={"weigh_shaft": v("B", 40), "lifting_arm": v("F", 28)},
         cam=dict(target=[-75, -6, 100], yaw=-0.55, pitch=0.3, distance=190),
         text=["Pass the <b>weigh shaft</b> through the hole in the frame from behind, its arm pointing up.",
               "From the front, slide the <b>lifting arm</b> onto its flats, hub toward you, arm pointing left."]),
    dict(id="radius", title="Radius rod and lifting link",
         new={"radius_rod": v("F", 25), "M3 x 8, radius rod": v("F", 45),
              "lifting_link": v("F", 38), "M3 x 6, lifting link on radius rod": v("F", 58),
              "M3 x 6, lifting link on lifting arm": v("F", 58)},
         cam=dict(target=[-108, -24, 96], yaw=-0.6, pitch=0.3, distance=175),
         text=["Put the <b>radius rod</b> on the knuckle's pin and fit an <b>M3 × 8</b> and a washer.",
               "Hang the <b>lifting link</b> between the pin on the lifting arm and the pin in the middle of the "
               "radius rod: an <b>M3 × 6</b> and a washer on each."]),
    dict(id="link", title="Expansion link and eccentric rod",
         new={"die_block": v("F", 18), "link": v("F", 34), "ecc_rod": v("F", 40),
              "M3 x 6, die block on radius rod": v("F", 50),
              "M3 x 6, eccentric rod on link": v("F", 62), "M3 x 8, eccentric rod on return crank": v("F", 58)},
         cam=dict(target=[-48, -22, 76], yaw=-0.42, pitch=0.3, distance=230),
         text=["Drop the <b>die block</b> into the slot of the <b>expansion link</b> from the front, flange "
               "toward you, at one end of the slot, clear of the bar across the middle. Holding it there, put the "
               "link in front of the radius rod so the rod's pin goes through the die from behind.",
               "With the die still at the end of the slot, fit an <b>M3 × 6</b> and a washer into the end of the "
               "pin. Stop when the washer meets the pin: the die must slide freely. Its head passes under the bar "
               "through the tunnel.",
               "Fit the <b>eccentric rod</b> between the link's lower pin (<b>M3 × 6</b> and a washer) and the "
               "return crank's pin (<b>M3 × 8</b> and a washer)."]),
    dict(id="bracket", title="Motion bracket",
         new={"bracket": v("F", 36), "M3 x 30, bracket to frame": v("F", 82), "M3 x 30, bracket to frame 2": v("F", 82),
              "M3 x 6, trunnion": v("F", 62), "M3 x 12, weigh shaft end": v("F", 66)},
         cam=dict(target=[-66, -26, 84], yaw=-0.5, pitch=0.3, distance=230),
         text=["Place the <b>motion bracket</b> over the pin on the link's round pad and the end of the weigh "
               "shaft, its two posts against the frame. Fix it with two <b>M3 × 30</b>.",
               "Then fit an <b>M3 × 6</b> and a washer in the link's pin, and an <b>M3 × 12</b> and a washer in the "
               "end of the weigh shaft. Each sits down in a round recess in the bracket's face."]),
    dict(id="lever", title="Reversing lever",
         new={"lever": v("U", 85, "B", 5), "M3 x 8, lever pivot": v("B", 56)},
         via={"lever": v("B", 5)},
         cam=dict(target=[22, 14, 112], yaw=2.4, pitch=0.62, distance=250),
         text=["From above, lower the <b>lever</b> into the gap between the frame and the flywheel, behind the "
               "boss on the back of the frame, its small cone toward the frame.",
               "Push its eye forward onto the boss and swing it until its cone drops into one of the three holes "
               "in the frame. Then fix it from behind with an <b>M3 × 8</b> and a washer.",
               "Turn the flywheel until a gap between spokes lets the hex key through."]),
    dict(id="reach", title="Reach rod",
         new={"reach_rod": v("U", 60, "B", 4), "M3 x 6, reach rod on weigh shaft arm": v("F", 26),
              "M3 x 6, reach rod on lever": v("F", 26)},
         via={"reach_rod": v("B", 4)},
         cam=dict(target=[-25, 12, 110], yaw=2.5, pitch=0.62, distance=260),
         text=["Lower the <b>reach rod</b> from above into the gap between the lever and the flywheel, its two "
               "bosses toward the front. Push the bosses forward through the eyes of the lever and of the weigh "
               "shaft's arm.",
               "From the front, fit an <b>M3 × 6</b> and a washer into each boss."]),
    dict(id="window", title="Grease and window",
         new={"glass": v("F", 32), "M3 x 10, glass": v("F", 58), "M3 x 10, glass 2": v("F", 58),
              "M3 x 10, glass 3": v("F", 58), "M3 x 10, glass 4": v("F", 58)},
         cam=dict(target=[-185, -12, 84], yaw=0.45, pitch=0.22, distance=210),
         extra=[("Silicone grease", "a smear")],
         text=["Wipe a thin film of <b>silicone grease</b> on the cut face of the cylinder all round the bore, the "
               "passages and the valve chest, and on the piston and the front and underside of the valve.",
               "Fix the <b>window</b> with four <b>M3 × 10</b>. Snug only: acrylic cracks. The grease should show "
               "as an unbroken wet line round every opening."]),
    dict(id="board", title="Screw it to a board, if you like",
         new={"#4 x 3/4 in flathead wood screw, board": v("U", 42), "#4 x 3/4 in flathead wood screw, board 2": v("U", 42),
              "#4 x 3/4 in flathead wood screw, board 3": v("U", 42), "#4 x 3/4 in flathead wood screw, board 4": v("U", 42)},
         cam=dict(target=[-100, 4, 40], yaw=2.95, pitch=0.9, distance=380),
         extra=[("Wooden board, about 300 × 130 mm, at least 16 mm thick", 1)],
         text=["Do this last, and after any belt is hung (pages {drive_page} and {belt_page}): the screws under "
               "the base, the rear pedestal's among them, can't be reached once the engine is down.",
               "Stand the engine on the board (the picture looks from behind). For the governor, leave 30 mm of "
               "board behind the base.",
               "Mark the board through the four corner lugs and drill a 1/16 in pilot hole at each mark.",
               "Drive four <b>#4 × ¾ in flathead wood screws</b> until each head sits in its lug's recess. Don't "
               "force them: the lugs are plastic."]),
]

GOV_STAND = ["gov_stand"]
GOV_ALL = ["gov_stand", "gov_lay_shaft", "gov_pulley", "gov_pinion", "gov_gear", "gov_spindle", "gov_cap", "gov_sleeve",
           "gov_collar", "gov_arm", "gov_ball", "gov_ball_cap", "gov_steel_ball", "gov_link", "gov_arm_2", "gov_ball_2",
           "gov_ball_cap_2", "gov_steel_ball_2", "gov_link_2", "gov_lever", "gov_pivot_rod", "gov_valve", "gov_barb",
           "gov_barb_2", "gov_gear_screws", "gov_cap_screws", "gov_arm_screws", "gov_ball_cap_screws", "gov_link_screws",
           "gov_arm_2_screws", "gov_ball_cap_2_screws", "gov_link_2_screws", "gov_valve_screws"]
GOV_VALVE = ["gov_valve", "gov_barb", "gov_barb_2", "gov_lever", "gov_pivot_rod"]
GOV_CAM = dict(yaw=2.45, pitch=0.25)

GOVERNOR = [
    dict(id="g_lay", title="Lay shaft, pulley and pinion", gov=True, at="governor",
         new={"gov_stand": STILL, "gov_lay_shaft": v("F", 55), "gov_pulley": v("F", 110), "gov_pinion": v("B", 40)},
         cam=dict(target=[-119, 30, 62], yaw=-0.9, pitch=0.3, distance=280),
         extra=[("Metal rod Ø4 × 37 mm", 1)],
         text=["Push the 37 mm rod through the bearing block of the stand.",
               "Press the red <b>pulley</b> onto its front end (the end toward the engine), smallest groove toward "
               "the block, until the rod is flush with the pulley's front face.",
               "Press the <b>pinion</b> onto the back end, teeth toward the spindle, until the rod is flush "
               "with its hub. The shaft should spin with a little end float; if it pinches, ease the pulley back."]),
    dict(id="g_spindle", title="Gear and spindle", gov=True, at="governor",
         new={"gov_gear": STILL, "gov_gear_screws": v("R", 22), "gov_spindle": v("U", 150)},
         cam=dict(target=[-122, 50, 160], yaw=2.3, pitch=0.22, distance=430),
         extra=[("Metal rod Ø4 × 90 mm", 1)],
         text=["Put the clamp screw (<b>M3 × 6</b>) loosely into the <b>gear</b>'s hub. Hold the gear in the "
               "gap between the stand's two arms, flat back up.",
               "Push the 90 mm rod down through the upper bearing and the gear until it stands in the footstep.",
               "Lift the gear until its hub is 1 mm above the footstep (a folded card), turn it so its teeth mesh "
               "with the pinion's, and tighten the clamp.",
               "If the spindle binds, raise the gear a fraction; if the teeth have a lot of play, lower it."]),
    dict(id="g_sleeve", title="Sleeve, collar and cap", gov=True, at="governor",
         new={"gov_collar": v("U", 58), "gov_sleeve": v("U", 80), "gov_cap": v("U", 118)},
         cam=dict(target=[-119, 50, 170], yaw=2.3, pitch=0.2, distance=400),
         extra=[("Superglue", "a drop")],
         text=["Glue the <b>collar</b> onto the spigot under the <b>sleeve</b>, its flat-topped flange away from "
               "the sleeve, pushed up against the sleeve's shoulder. Wipe off any glue that reaches the bore.",
               "When it has set, slide the sleeve down the spindle from the top, collar first, its two lugs toward "
               "front and back.",
               "Press the <b>cap</b> onto the top of the spindle, tube down, until the rod is flush with its top."]),
    dict(id="g_arms", title="Arms and links", gov=True, at="governor",
         new={"gov_arm": v("F", 24), "M3 x 6, governor arm pin": v("F", 44),
              "gov_arm_2": v("B", 24), "M3 x 6, governor arm pin 2": v("B", 44),
              "gov_link": v("F", 34), "M3 x 6, governor link on arm": v("F", 56), "M3 x 6, governor link on sleeve": v("F", 56),
              "gov_link_2": v("B", 34), "M3 x 6, governor link on arm 1": v("B", 56),
              "M3 x 6, governor link on sleeve 1": v("B", 56)},
         cam=dict(target=[-119, 56, 128], yaw=2.55, pitch=0.25, distance=220),
         text=["Put each <b>arm</b>'s eye on one of the cap's pins, its link pin facing away from the cap, and fit an "
               "<b>M3 × 6</b> and a washer. It must swing under its own weight and rest against the small stop "
               "below the pin.",
               "Put each <b>link</b>'s eye on its arm's link pin and its own pin through the sleeve's lug on the "
               "same side, with an <b>M3 × 6</b> and a washer at each end."]),
    dict(id="g_balls", title="Steel balls", gov=True, at="governor",
         new={"gov_steel_ball": STILL, "gov_steel_ball_2": STILL,
              "gov_ball": v("F", 22), "gov_ball_cap": v("B", 22), "M3 x 12, governor ball clamp": v("B", 46),
              "gov_ball_2": v("B", 22), "gov_ball_cap_2": v("F", 22), "M3 x 12, governor ball clamp 1": v("F", 46)},
         cam=dict(target=[-119, 56, 118], yaw=2.55, pitch=0.25, distance=220),
         extra=[("Stainless steel ball, 16 mm", 2)],
         text=["Lay a clamp half (the one with the threaded hole) flat side up, set a <b>steel ball</b> in its seat "
               "and the arm's end in its groove, put the other half on top, and screw through both and the arm "
               "with an <b>M3 × 12</b>, no washer.",
               "The ball should be held without rattling. If the halves won't close, sand the seats a little."]),
    dict(id="g_valve", title="Spill valve", gov=True, at="valve",
         new={"gov_valve": STILL, "gov_barb": v("D", 40), "gov_barb_2": v("D", 40), "gov_lever": v("U", 30),
              "gov_pivot_rod": v("F", 45)},
         cam=dict(target=[-160, 60, 72], yaw=0.75, pitch=0.2, distance=200),
         extra=[("Metal rod Ø4 × 14 mm", 1), ("PTFE tape", "a turn each")],
         text=["Wrap a turn of PTFE tape round each <b>barb</b>'s thread and screw it into a socket under the "
               "valve: by hand, then an eighth of a turn with a 10 mm spanner.",
               "Blow into one barb with a finger over the other: air should come out of the nozzle only.",
               "Put the <b>lever</b>'s knuckle between the body's two cheeks, the fork pointing away from the body, "
               "and press the 14 mm rod through cheek, knuckle and cheek until it is flush both sides. The lever "
               "should drop onto the nozzle under its own weight."]),
    dict(id="g_mount", title="Spill valve onto the stand", gov=True, at="governor",
         new={**{p: v("L", 60) for p in GOV_VALVE}, "gov_valve_screws": v("L", 88)},
         cam=dict(target=[-150, 55, 92], yaw=0.35, pitch=0.25, distance=280),
         text=["Hold the valve against the outside of the stand's side plate, the flange with the slot toward the "
               "back, and bring it in so the fork's two pins go either side of the collar, into its groove.",
               "Screw it on through the slot with two <b>M3 × 10</b> and washers, loosely for now."]),
    dict(id="g_engine", title="Governor onto the engine", gov=True,
         new={**{p: v("U", 75) for p in GOV_ALL if p != "gov_stand_screws"}, "gov_stand": v("U", 75),
              "M3 x 12, governor stand to base": v("U", 115),
              "M3 x 12, governor stand to base 2": v("U", 115)},
         cam=dict(target=[-110, 50, 95], yaw=2.1, pitch=0.3, distance=360),
         text=["Stand the governor behind the engine, one foot on the base's back edge behind the oblong well and "
               "the other on the table. Slide it until its two screw holes line up with the two holes in the base.",
               "Screw it down with two <b>M3 × 12</b> and washers. That lines the pulley's middle groove up with the "
               "flywheel's groove."]),
]
