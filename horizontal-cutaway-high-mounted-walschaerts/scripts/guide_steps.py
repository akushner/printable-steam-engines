"""Assembly steps for Option A — High-Mounted Walschaerts Horizontal Cutaway Steam Engine.

Each step names the parts/screws it adds with exploded pull-out vectors for guide_render.py,
camera framing, extra non-printed hardware chips, and clear instructions written for a 13-year-old
or first-time builder.
"""


def v(*moves):
    """v("F", 30, "U", 10) -> sum of 30 mm toward front (-Y) and 10 mm up (+Z)."""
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
         text=["Press the brass <b>valve driver</b> onto the <b>4 × 62 mm</b> brass rod about 2 mm from the left end (it should grip firmly without slipping).",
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
         text=["Bolt the <b>front pillow block</b> (the one with the central waist hole) and <b>rear pillow block</b> straight down onto the base using four <b>M3 × 12</b> screws — every bolt sits clear outside the bearing shoulders.",
               "Drop the two identical <b>685ZZ ball bearings</b> into their lower cradles (for lowest friction on gentle air, rinse factory grease with alcohol and add one drop of thin oil)."]),

    dict(id="frame", title="Box-girder frame and crosshead",
         new={"crosshead": v("F", 24), "frame": v("F", 46),
              "M3 x 12, frame lap-joint to cylinder": v("F", 72), "M3 x 12, frame lap-joint to cylinder 2": v("F", 72),
              "M3 x 12, frame foot to base": v("U", 34), "M3 x 12, frame to front pedestal tie arm": v("F", 72)},
         cam=dict(target=[-68, -10, 68], yaw=-0.38, pitch=0.28, distance=255),
         text=["First press the black <b>crosshead</b> onto the right end of the piston rod, with its slide grooves aligned vertically.",
               "Hold the <b>frame</b> in front of the engine, slide its upper and lower guide bars gently over the crosshead, and bring the frame flush against the cylinder's crank-end tabs and the front pillow block.",
               "Secure with four <b>M3 × 12</b> screws: two into the cylinder lap joint, one straight down through the front foot lug into the base, and one horizontally into the front pedestal's central waist."]),

    dict(id="wheel_prep", title="Weighted flywheel (on the bench)", at="wheel",
         new={"flywheel": STILL, "flywheel_weights": v("F", 34), "flywheel_tyre": v("F", 72),
              "M3 x 12, flywheel clamp on 5 mm shaft": v("F", 28, "U", 44)},
         cam=dict(target=[0, -4, 72], yaw=-0.78, pitch=0.32, distance=240),
         extra=[("Strip of 24 × 1/8 oz wheel weights", 1), ("M3 hex nut", 1)],
         text=["Peel the backing off a strip of <b>24 × 1/8 oz wheel weights</b> and wrap it neatly round the 24-flat rim channel, pressing each segment down firmly.",
               "Slide the red <b>flywheel tyre</b> (with its 2 mm PU belt V-groove) onto the rim from the front until its lip seats cleanly.",
               "Drop one <b>M3 hex nut</b> into the rear-top angled chute between the top two spokes and start an <b>M3 × 12</b> screw into the 32° angled clamp boss (leave the tip clear of the 5 mm bore)."]),

    dict(id="crankshaft", title="Crankshaft, flywheel and lift-off bearing caps",
         new={"crankshaft": v("B", 62), "flywheel": v("U", 66), "flywheel_tyre": v("U", 66),
              "flywheel_weights": v("U", 66), "M3 x 12, flywheel clamp on 5 mm shaft": v("U", 66),
              "front_spacer": v("F", 24), "cap_front": v("U", 46), "cap_rear": v("U", 46),
              "M3 x 12, front bearing cap": v("U", 72), "M3 x 12, front bearing cap 2": v("U", 72),
              "M3 x 12, rear bearing cap": v("U", 72), "M3 x 12, rear bearing cap 2": v("U", 72)},
         cam=dict(target=[4, 16, 76], yaw=-0.65, pitch=0.34, distance=220),
         extra=[("Brass rod Ø5 × 50 mm", 1)],
         text=["Hold the assembled <b>flywheel</b> down in the base slot between the two bearings, flat back face toward the rear bearing.",
               "Slide the <b>5 × 50 mm</b> brass crankshaft through the rear bearing, the flywheel hub, the front bearing, and the <b>front bearing spacer</b> (leave about 6 mm projecting behind the rear bearing for an optional governor belt pulley).",
               "Bolt down both sculpted <b>bearing caps</b> with four <b>M3 × 12</b> screws (they lightly clamp the 685ZZ outer races so you can lift them off in 10 seconds for belt swaps!). Tighten the angled flywheel clamp screw straight from the front-top with a standard 2 mm hex key."]),

    dict(id="crank_conrod", title="Crank web, connecting rod and return crank",
         new={"crank_web": v("F", 24), "M3 x 12, crank web clamp on 5 mm shaft": v("F", 24, "D", 18),
              "conrod": v("F", 46), "M3 x 16, wrist pin": v("F", 66),
              "return_crank": v("F", 68), "M3 x 12, return crank on crank pin": v("F", 90)},
         cam=dict(target=[-42, -26, 68], yaw=-0.42, pitch=0.24, distance=205),
         extra=[("M3 hex nut", 1)],
         text=["Drop an <b>M3 hex nut</b> into the back pocket of the <b>crank web</b>, slide it onto the front of the 5 mm crankshaft flush against the front spacer, and clamp firmly with an <b>M3 × 12</b> screw.",
               "Slip the red <b>connecting rod</b> onto the crank pin journal and into the crosshead bore; drive the single <b>M3 × 16</b> screw straight through the wrist pin (its proud boss stops it from pinching!).",
               "Press the steel-grey <b>return crank</b> onto the D-keyed crank pin tip and lock it with an <b>M3 × 12</b> screw. Spin the flywheel: the piston should glide full stroke with almost zero effort."]),

    dict(id="link_ecc", title="High-mounted expansion link and eccentric rod",
         new={"link": v("F", 28), "M3 x 12, trunnion on frame": v("B", 30),
              "ecc_rod": v("F", 56), "M3 x 8, eccentric rod on return crank": v("F", 80),
              "M3 x 8, eccentric rod on link tail": v("F", 80)},
         cam=dict(target=[-40, -24, 92], yaw=-0.35, pitch=0.22, distance=185),
         text=["Slide the curved <b>expansion link</b>'s trunnion shaft from the front into the upper frame boss and retain it from behind with an <b>M3 × 12</b> screw (its shoulder lets the link rock freely without binding).",
               "Hook the <b>eccentric rod</b> onto the return crank's eccentric pin and the bottom tail pin of the expansion link, retaining both ends with <b>M3 × 8</b> screws — no loose washers needed."]),

    dict(id="die_radius", title="Die block, radius rod and valve knuckle",
         new={"die_block": v("F", 26), "valve_knuckle": v("F", 34), "radius_rod": v("F", 52),
              "M3 x 8, radius rod retained on die block": v("F", 74),
              "M3 x 8, radius rod on knuckle": v("F", 74),
              "M3 x 8, valve spindle clamp": v("U", 24)},
         cam=dict(target=[-82, -24, 108], yaw=-0.25, pitch=0.22, distance=175),
         extra=[("M3 hex nut", 1)],
         text=["Drop an <b>M3 hex nut</b> into the top slot of the <b>valve knuckle</b> and slide it onto the protruding 4 mm valve spindle (leave the clamp screw finger-tight until valve-setting step!).",
               "Slip the brass <b>die block</b> into the expansion link's curved slot, hook the <b>radius rod</b> onto both the die block and the valve knuckle, and retain both pivots with <b>M3 × 8</b> screws."]),

    dict(id="reversing", title="Reversing lever and lifting link",
         new={"lever": v("F", 30), "M3 x 12, reversing lever pivot": v("B", 30),
              "lifting_link": v("F", 54), "M3 x 8, lifting link on reversing lever": v("F", 78),
              "M3 x 8, lifting link on radius rod": v("F", 78)},
         cam=dict(target=[-64, -22, 118], yaw=-0.28, pitch=0.24, distance=175),
         text=["Insert the red <b>reversing lever</b>'s trunnion into the upper frame quadrant from the front and secure it from behind with an <b>M3 × 12</b> screw. Test the three positions — you should feel a crisp detent snap at Ahead, Mid-gear, and Astern.",
               "Connect the lever arm to the mid-point of the radius rod with the <b>lifting link</b> and two <b>M3 × 8</b> screws."]),

    dict(id="board", title="Optional wooden display board",
         new={"#6 x 3/4 in flathead wood screw, wooden board": v("U", 32),
              "#6 x 3/4 in flathead wood screw, wooden board 2": v("U", 32),
              "#6 x 3/4 in flathead wood screw, wooden board 3": v("U", 32),
              "#6 x 3/4 in flathead wood screw, wooden board 4": v("U", 32)},
         cam=dict(target=[-75, 10, 44], yaw=-0.45, pitch=0.35, distance=310),
         text=["To mount the finished engine onto a wooden plaque or display board (with room behind it for the optional Watt flyball governor), pre-drill four 3/32 in pilot holes through the four corner lugs and drive four <b>#6 × ¾ in flathead wood screws</b> flush."]),
]
