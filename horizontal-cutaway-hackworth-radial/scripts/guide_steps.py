"""Assembly steps for Option B — Hackworth Radial Valve Gear Horizontal Cutaway Steam Engine.

Same modular cylinder, frame-pedestal bedplate, and weighted flywheel as Option A, paired with John
Wesley Hackworth's 1859 radial reversing gear: just ONE tilting guide, ONE slide block, ONE eccentric
rod, and ONE valve rod (only 3 moving valve-gear parts!).
"""


def v(*moves):
    d = {"F": (0, -1, 0), "B": (0, 1, 0), "U": (0, 0, 1), "D": (0, 0, -1), "L": (-1, 0, 0), "R": (1, 0, 0)}
    out = [0.0, 0.0, 0.0]
    for k, n in zip(moves[::2], moves[1::2]):
        out = [o + n * c for o, c in zip(out, d[k])]
    return out


STILL = [0.0, 0.0, 0.0]

STEPS = [
    dict(id="stand", title="Cylinder stand and nameplate on the base",
         new={"base": STILL, "legs": v("U", 28), "plaque": v("F", 22),
              "M3 x 12, stand to base": v("U", 56), "M3 x 12, stand to base 2": v("U", 56),
              "M3 x 12, stand to base 3": v("U", 56), "M3 x 12, stand to base 4": v("U", 56)},
         cam=dict(target=[-135, 0, 32], yaw=0.45, pitch=0.42, distance=265),
         text=["Set the one-piece arched <b>cylinder stand</b> on the left end of the <b>base</b>, flush side forward.",
               "Drop four <b>M3 × 12</b> screws straight down through the flat outer foot toes and tighten into the base.",
               "Press the brass-coloured <b>nameplate plaque</b> into the beveled front recess on the base (a tiny dot of CA glue holds it permanently)."]),

    dict(id="cylinder", title="Cylinder block onto the stand",
         new={"cylinder": v("U", 32),
              "M3 x 12, stand to cylinder": v("D", 44), "M3 x 12, stand to cylinder 2": v("D", 44),
              "M3 x 12, stand to cylinder 3": v("D", 44), "M3 x 12, stand to cylinder 4": v("D", 44)},
         cam=dict(target=[-155, -2, 66], yaw=0.58, pitch=-0.22, distance=220),
         text=["Lower the <b>cylinder</b> onto the top of the stand with its cutaway face toward the front and the three steam ports at the top.",
               "Reach straight up through the open rectangular well underneath the base and drive four <b>M3 × 12</b> screws up through the stand crown into the bottom of the cylinder."]),

    dict(id="valve", title="Slide valve, driver, spindle and gland",
         new={"valve": v("F", 34), "valve_driver": v("F", 34), "valve_spindle": v("R", 52), "gland_valve": v("R", 26)},
         cam=dict(target=[-148, -10, 108], yaw=0.52, pitch=0.35, distance=175),
         extra=[("Brass rod Ø4 × 62 mm", 1)],
         text=["Press the brass <b>valve driver</b> onto the <b>4 × 62 mm</b> brass rod about 2 mm from the left end.",
               "Lay the <b>slide valve</b> on the port face, hollow cavity down, resting cleanly across the three bridged port lintels.",
               "Feed the long right end of the spindle out through the right steam-chest wall, drop the driver into the valve's notch, and press the <b>valve gland</b> over the rod from outside. The spindle must glide effortlessly."]),

    dict(id="piston", title="Piston, piston rod, gland and head cap",
         new={"piston": v("L", 40), "piston_rod": v("R", 55), "gland_piston": v("R", 22),
              "head_gasket": v("L", 52), "cylinder_cap": v("L", 72), "barb": v("U", 28),
              "M3 x 12, head cap to cylinder": v("L", 98), "M3 x 12, head cap to cylinder 2": v("L", 98),
              "M3 x 12, head cap to cylinder 3": v("L", 98), "M3 x 12, head cap to cylinder 4": v("L", 98),
              "M3 x 12, head cap to cylinder 5": v("L", 98)},
         cam=dict(target=[-165, 2, 82], yaw=0.72, pitch=0.28, distance=245),
         extra=[("Brass rod Ø4 × 75 mm", 1), ("M8×1.25 barb (brass or printed)", 1)],
         text=["Lightly grease the <b>piston</b> and slide it into the open left end of the 24 mm bore, flat side forward.",
               "Press the <b>piston-rod gland</b> into the right wall and push the <b>4 × 75 mm</b> rod home into the piston.",
               "Add the <b>head gasket</b>, press the cylinder and <b>head cap</b> face-down on a flat table while tightening the five <b>M3 × 12</b> screws (so the front window face is dead coplanar!), then thread the <b>M8 × 1.25 barb</b> with PTFE tape."]),

    dict(id="window", title="Gasketed rectangular acrylic window",
         new={"glass": v("F", 22), "window_gasket": v("F", 38), "window_frame": v("F", 56),
              "M3 x 12, window bezel to cylinder": v("F", 78), "M3 x 12, window bezel to cylinder 2": v("F", 78),
              "M3 x 12, window bezel to cylinder 3": v("F", 78), "M3 x 12, window bezel to cylinder 4": v("F", 78)},
         cam=dict(target=[-160, -20, 86], yaw=0.35, pitch=0.22, distance=185),
         extra=[("Clear acrylic 56 × 65 × 2 mm", 1)],
         text=["Check that both the piston and slide valve move freely, and smear a thin film of silicone or petroleum grease across the cylinder face, piston grooves/flat face, and D-valve front face.",
               "Place the plain rectangular <b>56 × 65 × 2 mm acrylic window</b> directly flush against the greased cylinder face (zero gasket behind the glass — that keeps the piston and valve within 0.05 mm of the acrylic!).",
               "Seat the <b>window gasket</b> (0.6 mm TPU or hand-cut craft foam/rubber cushion) <i>in front of</i> the acrylic inside the <b>window bezel</b> pocket, and tighten the four <b>M3 × 12</b> screws until the bezel bottoms evenly on its positive stops."]),

    dict(id="pedestals", title="Split-cap pillow block bases and bearings",
         new={"pedestal_front": v("U", 32), "pedestal_rear": v("U", 32),
              "bearing_front": v("U", 56), "bearing_rear": v("U", 56),
              "M3 x 12, front pillow block to base": v("U", 60), "M3 x 12, front pillow block to base 2": v("U", 60),
              "M3 x 12, rear pillow block to base": v("U", 60), "M3 x 12, rear pillow block to base 2": v("U", 60)},
         cam=dict(target=[0, 18, 56], yaw=-0.58, pitch=0.40, distance=185),
         extra=[("Ball bearing 685ZZ (5 × 11 × 5)", 2)],
         text=["Bolt the <b>front pillow block</b> (with the central waist hole) and <b>rear pillow block</b> straight down onto the base using four <b>M3 × 12</b> screws.",
               "Drop the two identical <b>685ZZ ball bearings</b> into their lower cradles (for lowest friction on gentle air, rinse factory grease and add one drop of thin oil)."]),

    dict(id="frame", title="Reversing guide, portal arch frame and crosshead",
         new={"crosshead": v("F", 24), "frame": v("F", 46), "slide_block": v("F", 66), "guide": v("F", 84),
              "M3 x 12, tilting guide trunnion on frame": v("F", 24),
              "M3 x 12, frame lap-joint to cylinder": v("F", 72), "M3 x 12, frame lap-joint to cylinder 2": v("F", 72),
              "M3 x 12, frame left foot to base": v("U", 34), "M3 x 12, frame right foot to base": v("U", 34),
              "M3 x 12, frame to front pedestal tie arm": v("F", 72)},
         cam=dict(target=[-58, -10, 72], yaw=-0.38, pitch=0.28, distance=265),
         text=["<b>On the bench first:</b> push the brass <b>slide block</b> into the red <b>guide</b> from behind, pin first, at the open end of the slot beside the trunnion bridge, then slide it under the bridge. It can't go in once the guide is on the frame.",
               "Put the guide's trunnion through the top of the <b>frame</b> and hold it from behind with an <b>M3 × 12</b> and <b>two washers</b>, tight enough that the lever stays where you leave it. The flywheel blocks this screw later.",
               "Press the black <b>crosshead</b> onto the right end of the piston rod, slide grooves vertical.",
               "Slide the Hackworth <b>portal arch frame</b> gently over the crosshead until it sits flush against the cylinder tabs and the front pillow block.",
               "Secure with five <b>M3 × 12</b> screws: two into the cylinder lap joint, two straight down through the left and right foot lugs into the base, and one horizontally into the front pedestal's waist."]),

    dict(id="wheel_prep", title="Weighted flywheel (on the bench)", at="wheel",
         new={"flywheel": STILL, "flywheel_weights": v("F", 34), "flywheel_tyre": v("F", 72),
              "M3 x 12, flywheel clamp on 5 mm shaft": v("F", 28, "U", 44)},
         cam=dict(target=[0, -4, 72], yaw=-0.78, pitch=0.32, distance=240),
         extra=[("Strip of 24 × 1/8 oz wheel weights", 1), ("M3 hex nut", 1)],
         text=["Peel the backing off a strip of <b>24 × 1/8 oz wheel weights</b> and wrap it neatly round the 24-flat rim channel.",
               "Slide the red <b>flywheel tyre</b> onto the rim from the front until its lip seats cleanly.",
               "Drop one <b>M3 hex nut</b> into the rear-top angled chute between the top two spokes and start an <b>M3 × 12</b> screw into the 32° angled clamp boss."]),

    dict(id="crankshaft", title="Crankshaft, flywheel and lift-off bearing caps",
         new={"crankshaft": v("B", 62), "flywheel": v("U", 66), "flywheel_tyre": v("U", 66),
              "flywheel_weights": v("U", 66), "M3 x 12, flywheel clamp on 5 mm shaft": v("U", 66),
              "front_spacer": v("F", 24), "cap_front": v("U", 46), "cap_rear": v("U", 46),
              "M3 x 12, front bearing cap": v("U", 72), "M3 x 12, front bearing cap 2": v("U", 72),
              "M3 x 12, rear bearing cap": v("U", 72), "M3 x 12, rear bearing cap 2": v("U", 72)},
         cam=dict(target=[4, 16, 76], yaw=-0.65, pitch=0.34, distance=220),
         extra=[("Brass rod Ø5 × 50 mm", 1)],
         text=["Hold the assembled <b>flywheel</b> down in the base slot between the two bearings.",
               "Slide the <b>5 × 50 mm</b> brass crankshaft through the rear bearing, flywheel hub, front bearing, and <b>front bearing spacer</b>.",
               "Bolt down both sculpted <b>bearing caps</b> with four <b>M3 × 12</b> screws, then turn the wheel until its clamp screw points at the cylinder (the arch is in the way at the top) and tighten it with a 2 mm hex key."]),

    dict(id="crank_conrod", title="Crank web, connecting rod and eccentric arm",
         new={"crank_web": v("F", 24), "M3 x 12, crank web clamp on 5 mm shaft": v("F", 24, "D", 18),
              "conrod": v("F", 46), "M3 x 16, wrist pin": v("F", 66),
              "return_crank": v("F", 68), "M3 x 12, return crank on crank pin": v("F", 90)},
         cam=dict(target=[-42, -26, 68], yaw=-0.42, pitch=0.24, distance=205),
         extra=[("M3 hex nut", 1)],
         text=["Drop an <b>M3 hex nut</b> into the back pocket of the <b>crank web</b>, slide it onto the 5 mm crankshaft flush against the front spacer, and clamp firmly with an <b>M3 × 12</b> screw.",
               "Slip the red <b>connecting rod</b> onto the crank pin and into the crosshead; drive the <b>M3 × 16</b> wrist-pin screw and its <b>washer</b> home.",
               "Press the Hackworth <b>eccentric arm</b> onto the D-keyed crank pin tip (bringing the eccentric pin inward to r = 6.2 mm) and lock with an <b>M3 × 12</b> screw and no washer. Its head must sit down inside the arm, or the eccentric rod hits it. Run an M3 tap into the crank pin first: the pin is thin."]),

    dict(id="rods_knuckle", title="Eccentric rod, valve rod and valve knuckle",
         new={"valve_knuckle": v("F", 32), "ecc_rod": v("F", 48), "valve_rod": v("F", 66),
              "M3 x 8, eccentric rod on eccentric arm": v("F", 72),
              "M3 x 12, valve rod & eccentric rod on slide block": v("F", 88),
              "M3 x 8, radius rod on knuckle": v("F", 88),
              "M3 x 8, valve spindle clamp": v("U", 24)},
         cam=dict(target=[-54, -26, 104], yaw=-0.28, pitch=0.22, distance=205),
         extra=[("M3 hex nut", 1)],
         text=["Drop an <b>M3 hex nut</b> into the top slot of the <b>valve knuckle</b> and slide it onto the 4 mm valve spindle (leave clamp finger-tight until valve-setting step!).",
               "Hook the long horizontal <b>valve rod</b> onto the slide block first (it is the rear one) and onto the valve knuckle (<b>M3 × 8</b> and washer).",
               "Put the <b>eccentric rod</b> in front of it, relieved side to the back and relief at the bottom, on the slide block (shared <b>M3 × 12</b> and washer) and on the eccentric arm (<b>M3 × 8</b> and washer). Every washer here matters: the screw heads are smaller than the eyes."]),

    dict(id="board", title="Optional wooden display board",
         new={"#6 x 3/4 in flathead wood screw, wooden board": v("U", 32),
              "#6 x 3/4 in flathead wood screw, wooden board 2": v("U", 32),
              "#6 x 3/4 in flathead wood screw, wooden board 3": v("U", 32),
              "#6 x 3/4 in flathead wood screw, wooden board 4": v("U", 32)},
         cam=dict(target=[-75, 10, 44], yaw=-0.45, pitch=0.35, distance=310),
         text=["To mount the finished engine onto a wooden plaque or display board (with room behind it for the optional Watt flyball governor), pre-drill four 3/32 in pilot holes through the corner lugs and drive four <b>#6 × ¾ in flathead wood screws</b> flush."]),
]
