# Air compressor

![The air compressor](snapshots/compressor.png)

A small piston pump to run the engines in this repository on its own air, instead of a workshop
compressor or a tyre inflator. A 12 V gearmotor turns a crank disc, and a connecting rod works a piston
up and down in a clear acrylic tube. Two reed valves in the cylinder head let the air in and out. Everything
else is printed: the frame, the cylinder head, the valves and the soda-bottle tank's cap fitting.
There is no plywood and no acrylic plate.

It is made for low pressure and steady flow, which is what the engines want: they run on 3 to 10 kPa
(half a psi to a psi and a half), and they need about 0.2 litres of air a second.

| | |
|---|---|
| Swept volume | 17.0 cm³ a turn: 26 mm bore, 32 mm stroke |
| Flow | at most 0.28 l/s, at the motor's full 1000 rpm; less against pressure. Not measured yet |
| Pressure | made for 3 to 10 kPa; stop it at 20 kPa (3 psi). It is not a tyre pump |
| Size | 92 × 128 mm base, 156 mm tall to the top of the head cover (177 mm with the barb and the foot pads) |
| Printed parts | 20 designs (including 3 experimental support-free barb variants), about 332 cm³ |

## Why it is built this way

- **Reed valves, not ball check valves.** A bought check valve needs about 2 to 7 kPa to open (a
  quarter of a psi to 1 psi, by sellers' figures for the small plastic ones), and at 10 kPa that is a
  large part of what the pump makes. A reed is a tongue cut on three sides in a thin sheet, lying over a port. By its
  stiffness it should open with well under 1 kPa (worked out, not measured), the way the valve plate
  in a real compressor does. Both reeds are cut in one TPU sheet, which is also the gasket between the
  cylinder head and the head cover. So there is no thread to tap and no fitting to seal. Until you can
  print TPU, a sheet of rubber cut by hand will do (see "A valve sheet cut from rubber").
- **The crank sits on the motor's own shaft.** The crank disc is the flywheel too: four pockets in its
  back carry eight 1/8 oz stick-on steel wheel weights (two stacked per pocket, balancing ~52 % of the
  reciprocating mass and boosting flywheel inertia), and a set screw grips the shaft's flat. There is
  no separate crankshaft to slip on its pins.
- **Low friction everywhere.** The fast 1000 rpm gearmotor has only a small gearbox, so it has little
  torque to spare. The piston has a single O-ring in a groove wider than the ring, so it floats
  instead of being dragged. The connecting rod has a small ball bearing at each end.
- **The cylinder head seals round the outside of the tube**, with an O-ring in a groove. So the tube's
  length only has to be right to a millimetre, which a fine saw can manage (there is a printed jig for
  the cut: see below). The cylinder head and the cylinder foot are both screwed to the frame plate. No
  tie rods clamp the tube.
- **The tube is the one thing not printed.** An O-ring needs a smooth, round bore to slide in, and
  printed layers are neither. A clear tube also lets you watch the piston.

## What to buy

| | |
|---|---|
| Gearmotor | 12 V, 1000 rpm; a round 37 mm gearbox; a 6 mm D shaft 7 mm off the gearbox's centre, standing 13 to 21 mm out of the gearbox's face, its flat reaching back to within 7 mm of that face; a raised ring round the shaft, no wider than 12 mm and no taller than 6 mm; six M3 holes on a 31 mm circle. Sellers' names for it change: go by these sizes. The pump was built with one geared 1:3, rated 0.15 kgf·cm at 0.35 A; a stronger one fits too (see "A stronger motor") |
| Tube | clear acrylic, 30 mm outside, 26 mm inside; cut 42 mm long, ends square and smoothed. The model's tube is 41.9 mm, and anything from 40 to 42.5 mm works |
| Bearings | 2 × 623ZZ (3 × 10 × 4 mm) |
| O-rings | 1 × 22 × 2 mm (piston), 1 × 30 × 2 mm (cylinder head), NBR |
| Screws | M3 button head: 6 × 8 mm, 10 × 12 mm, 5 × 16 mm; 2 plain M3 nuts (a lock nut will not go into the set screw's slot) |
| Board (if you like) | a piece of pine or oak, and 4 #8 × 1" flathead wood screws |
| Grease, tape | a little silicone grease for the O-rings and the tube; PTFE tape for the barbs' threads |
| Tank | a 1 to 2 litre soda bottle, with its cap; 2 litres if you have one. It evens out the pump's puffs: see "Running it" |
| Wheel weights | 8 segments (1.0 oz total) of 1/8 oz stick-on steel wheel weight strip (`10.55 × 13.24 × 4.5 mm`, same strips the engines use), two stacked in each of the crank disc's four back pockets |
| Hose | soft silicone tube 6 mm (1/4") wide inside, two pieces; silicone tube 2.5 to 3 mm wide inside, for a pressure sensor |
| Supply | 12 V DC, 1 A or more, and a switch |
| Fuse | 1 A slow-blow (marked T1A), 5 × 20 mm, in an inline holder |
| Wire | 22 AWG stranded, red and black |
| Tube jig (if you like) | 1 × M4 × 20 socket cap screw; 4 #4 wood screws or two clamps to hold it down; a piece of tube 75 mm long or longer to cut from (see [`jigs/`](../jigs/README.md)) |

Tools: a 2 mm hex key; a 5/64" drill, whose shank is a gauge in step 8; for the tube, a fine saw, a flat
file, abrasive paper (400 grit), a fine marker and a deburring tool or a sharp knife; a drill with a
1/2" bit and one or two smaller ones, for the bottle's cap; a 10 mm spanner and needle-nose pliers,
for the barbs; a soldering iron, or two clip leads, for the motor's wires. For a board: 3/32" (7/64"
for oak) and 13/64" drills, and a screwdriver.

The pump is meant to be switched by a small microcontroller board, through a transistor switch for the
motor, with a pressure sensor and a 12 V supply. That side is not in this folder yet.

## What to print

Print the fit test first (plate 1 of the project in `print/`). The jig for cutting the tube is not in
this project: it is in the repository's `jigs/` folder (see below).

| Part | Filament | |
|---|---|---|
| Frame, base | PETG | 5 walls, 6 top/bottom layers, 40 % infill: stiff under load, and handles motor warmth |
| Cylinder head, head cover, cylinder foot | clear PETG | 5 walls: the cylinder head and the head cover hold air; and you can watch the valves |
| Tank manifold, tank nut | clear PETG | |
| Crank disc | PLA, solid | it is the flywheel: solid infill makes it heavier |
| Connecting rod, piston, 2 pin washers | PLA | the piston in fine 0.12 mm layers, 4 walls, 25 % infill (cored crown for lower vibration) |
| Hose barb (3 prints), sensor barb | PLA, with PETG support | M8 × 1.25 (4.0 mm bore), on their sides, 0.12 mm layers; or screw in bought M8 × 1.25 brass barbs (sockets are 8.5 mm deep). Plate 8 holds 3 experimental support-free barb variants (`barb_cradle`, `barb_flat`, `barb_45`) |
| Valve sheet, tank gasket, 4 foot pads | TPU 95A | the sheet in 0.2 mm layers: three of them, 0.6 mm. No TPU yet: see below |
| Fit test | clear PETG | and once more in the crank disc's PLA, to be sure (see below) |

The STLs in `stl/` lie on the face they print on.

Plate 6, the barbs, needs clear PETG loaded as well as its PLA. The top layers of the barbs' support
are PETG, which bonds poorly to PLA, so that the support should break away. With one filament only,
give the barbs support in their own PLA, with the values of the 0.20 mm process the project is built
on: Support/raft interface in the barbs' filament, Top Z distance 0.2 mm, Top interface spacing
0.5 mm, Support/object xy distance 0.35 mm (not tried). The project holds these four as the barbs'
own settings, so change them there: beside Process, switch from Global to Objects and pick the
barbs. Lying on its side, a barb's thread and ridges are built in layer steps, which are 40 % lower
at 0.12 mm than at 0.20 mm. At 0.08 mm they are a third lower again, and the plate takes 2 h 24 min
in place of 1 h 37 min: every layer with PETG in it needs a change of filament.

## Fit test

- **The tube** pushes into the socket with the 30 × 2 O-ring in its groove. It should go in with a
  firm push, and not pull out without one. If it is loose, the O-ring is not squeezed enough: try one
  2.5 mm thick (30 × 2.5), which may be too tight. If it will not go in by hand, try one 1.8 mm thick
  (30 × 1.8): it fills its groove without being squeezed, so it may leak. Neither has been tried.
  (`tube_socket_d` is the socket's own width, for a tube that will not enter even without the O-ring.)
- **The motor's shaft** slides into the smaller, D-shaped hole on the tab without forcing, and doesn't
  turn in it. Too tight: make `shaft_bore_d` and `shaft_key` 0.05 larger. It turns in the hole: make
  `shaft_key` 0.05 smaller.
- **A 623 bearing** presses into the larger hole on the tab with firm thumb pressure, and stays in.
  The rod's pockets are the same size. Too hard to press in: make `bearing_fit` 0.05 larger. Loose:
  0.05 smaller.

The project prints the test in the cylinder head's clear PETG. The crank disc and the rod are PLA,
which may come out a little different: to be sure of the shaft and the bearing, print the block once
more in that PLA. Whether the difference matters has not been tried.

To change a fit, don't edit the scripts. Write the new sizes into a file called `fits.json` in this
folder, for example `{"tube_socket_d": 30.3, "shaft_bore_d": 6.2}`, and run `scripts/build.sh` to make
every part and the print project again. It prints the values it took from the file, and stops if a name
is wrong. `FITS=fits-petg.json scripts/build.sh` uses another file, so each filament can have its own.
The guide's two scripts find `fits.json` by themselves; a file given with `FITS=` has to be given to
them too. The reversing engine's README says more, under "Fits for your printer and filament".

## A valve sheet cut from rubber

Until you can print TPU, cut the valve sheet and the tank gasket from a sheet of rubber, and stick
four small rubber bumpers, about 12 mm across, under the base in place of the foot pads. Nothing
printed changes: the rubber lies where the printed sheet would, and with a sheet up to 1.6 mm thick
the head cover's screws still reach well into the cylinder head. Later, print the sheet in TPU and try
it in place of the rubber: run the same engine from each, the supply set the same, and see which runs
faster.

- **What to buy:** solid rubber sheet, about 60 Shore A (sellers say 60A, or medium soft). EPDM is a
  usual rubber for flap valves; neoprene, nitrile or natural rubber will do too.
- **How thick:** 1 mm, or 1/32 in. By sums with typical figures for rubber that hard, a 1 mm sheet bends
  about as easily as the printed one, and 1/32 in more easily (not measured). A 1/16 in (1.6 mm) sheet
  is stiffer: try it next if the pump gives little air.
- **Not:** foam or sponge rubber, a sheet with a sticky back or a cloth layer inside, cork or fibre
  gasket sheet, or silicone: sellers' figures give silicone the least resistance to tearing once it is
  cut.

`docs/BUILD_GUIDE.pdf` has a page with the valve sheet (twice, one to spare) and the tank gasket drawn
at life size, with a ruler to check the print. Print that page at 100 %, stick a drawing to the
rubber, punch the small circles at the ends of each U if you have a leather punch that small (a cut
that ends in a hole is less likely to tear on), and cut each U with a new razor blade against a steel
rule, each side in one firm stroke. Cut the outline with scissors and punch the four holes (3 mm or
1/8 in), or cut a small cross for each. Each tongue must lift freely along its three cut sides. Lay it
on as in step 12; either face may be up.

If you would rather not print the paper, [`jigs/`](../jigs/README.md#gasket-templates) has printed
templates for both, which take about 20 minutes: the knife runs down slots in the valve sheet's
template and round its edge.

## A jig for cutting the tube

![The tube jig at work, with the near half of its arch cut away to show the pad under the screw](../jigs/snapshots/tube_jig.png)

The repository's [`jigs/`](../jigs/README.md) folder has a printed jig for cutting the tube square and
to length with a razor saw. It holds the tube against a stop, guides the saw in a slot marked 42, and
keeps the tube from turning with one M4 × 20 screw, which presses on a small printed pad and not on
the tube (the picture has the arch cut open, to show the pad). It needs 75 mm of tube or more to cut
from. Its README says how to print and use it. It has not been tried yet.

## Putting it together

`docs/BUILD_GUIDE.pdf` has these steps with a picture of each, and the parts, the hardware and the
tube's cutting gauge at full size. Print it at 100 %.

The frame:

1. Stand the frame on the base's top (the chamfered side with a cone-shaped hole in each corner), over
   the four small holes near the middle. They line up only one way round: with the frame's ledge, the
   thick strip along its bottom, toward the back of the pump, where the motor will go. Screw it on
   from below (4 × M3 × 12). Press the foot pads into the four blind holes underneath, inboard of the
   corner screw holes, or leave them off if the pump goes on a board.
2. To fix the pump to a board, do it now: drill a 3/32" pilot hole (7/64" for oak) through each of the
   base's four cone-shaped corner holes and drive the #8 × 1" screws. Under the board, stick-on rubber
   bumpers will do; to use the printed foot pads instead, drill four 13/64" holes, 3 mm deep, in the
   board's underside near its corners, for their pegs. (Later, with the pump built, an ordinary
   screwdriver still reaches all four corner screws straight down.)
3. Hold the motor with its body below its shaft, between the two side walls on the back of the frame,
   and push the raised ring round its shaft into the big hole from behind. Turn the motor a little,
   until the six threaded holes in its face line up with the six holes round the big one, and screw
   it on from the front (6 × M3 × 8). Tighten the six well: the crank disc will cover them. The disc's
   hub, the thick middle round its hole for the shaft, turns about half a millimetre in front of
   the top two heads, so they must be button heads.

On the bench, what turns and slides:

4. Press a 623 into each eye of the connecting rod. The larger eye (16 mm across) is the big end, for
   the crank pin; the smaller (14 mm) goes into the piston.
5. Look up into the piston: the two flat walls across it are its cheeks. Lower the piston over the
   rod's small end, so that the end goes up between them: a close fit, between two small raised rings,
   one on each cheek round its hole. Put the M3 × 12 wrist pin in through the hole in the piston's side and through
   the bearing, and screw it into the far cheek. Turn it only until its head touches down: it has less
   than 4 mm of thread in the plastic. Once the tube is on, it cannot be reached.
6. Drop an M3 nut into the slot in the back of the crank disc's hub, beside the D-shaped hole for the
   shaft, and push it to the bottom (not into the six-sided pocket: that is for the crank pin's nut).
   Lay the M3 × 12 set screw in the groove that runs across the disc's back from a notch in the rim to
   the hub, and turn it through the nut, stopping before its tip comes out into the hole for the shaft.
   It keeps the nut in. If the screw will not catch the nut's thread, check that the nut is right at the
   bottom of its slot, with a flat against each side. Use this length: in a printed disc an M3 × 8
   stopped about 1 mm short of the shaft's flat. While the disc's back is facing you, stick eight 1/8 oz
   steel wheel weights into its four rectangular pockets (two stacked per pocket, pressed flat).
7. Put the crank pin together: M3 × 16, a pin washer (flat, wide side against the screw's head), the
   rod's big end, the second pin washer the other way round (the small raised collar of each washer
   faces the bearing), then through the small hole in the disc's flat front, the one away from the
   middle. Press the other nut into the six-sided pocket behind, hold it there, and tighten the screw
   until its head touches down firmly: the collars grip the bearing's middle ring, the one round its
   hole, and the rod must still swing freely.

Onto the frame:

8. Push the disc a little way onto the motor's shaft, the flat in its hole against the flat on the
   shaft, and turn it until the crank pin is to the right of the shaft. Lay the shank of a 5/64" drill
   (2 mm thick) flat against the frame and slide it in from the right, level with the shaft, until it
   touches the shaft. That is the crank pin's side: on the set screw's side the hub has a slot in it,
   and the hex key is in the way. Push the disc on until its hub touches the drill, and no further: the
   drill keeps the hub clear of the heads of the motor's screws. Hold the disc against the drill with
   one hand, which holds the drill too, and with the other turn the set screw in through the notch in
   the rim, with the long arm of the hex key, until it touches the shaft's flat. Do not tighten it yet.
   Pull the drill out. Hold the piston up and turn the disc once round by hand: it must not touch the
   heads of the motor's screws behind it. (A second 2 mm hex key will do for the drill: the first is on
   the set screw.)
9. Lower the cylinder foot over the piston, its wide socket up and the two holes in its back toward
   the frame, and screw it to the frame (2 × M3 × 12 from the back, the lower pair of holes). It has
   to go on now: once the tube is on the piston, it cannot pass.
10. Turn the disc until the piston is as high as it goes. Put the 22 × 2 O-ring in the piston's groove and
    grease it. Grease the inside of the tube. Lower the tube over the piston, bevelled end up, easing
    the O-ring into its end, and push it down into the cylinder foot's socket.

The cylinder head and its valves:

11. Put the 30 × 2 O-ring in the cylinder head's groove and grease it. Push the cylinder head down
    over the tube's top, socket down, until its holes meet the frame's upper pair, and screw it on
    (2 × M3 × 12 from the back). Its top is then level with the top of the frame.
12. Lay the valve sheet on the cylinder head with the tongues' roots (their uncut sides) toward the
    front. The screw holes fit either way round, so go by the tongues.
13. Set the head cover on the sheet, its threaded hole on the right as you face the front of the pump. It
    fits the other way round too, but then the pump does not work; the right way, its front and back
    edges are level with the cylinder head's. Screw it down (4 × M3 × 16, one in each corner recess),
    evenly and not hard: the sheet is the gasket.
14. Screw a hose barb into the head cover, with a turn of PTFE tape: by hand, or gently with a 10 mm
    spanner. Stop when it is firm: the thread is plastic.
15. Turn the disc by hand. The piston should slide the whole way with no tight place, and air should
    come out of the barb as it rises. If it is stiff, loosen the set screw a turn and turn the disc a
    few times more, so that the disc can slide along the shaft to where the rod runs straight. Try
    the drill from step 8 once more: its shank should still slide in between the hub and the frame.
    If it does not, set the disc again as in step 8. If setting it with the drill makes the disc stiff
    again, loosen the set screw and turn the disc until it runs freely, as before. Then turn it once
    round slowly: it must not touch the heads of the motor's screws behind it. Then tighten the set
    screw through the notch in the rim: firmly, not hard.

The tank's fitting:

16. Drill a 1/2" hole in the middle of the bottle's cap, working up from a smaller drill. Lay the
    tank gasket on the cap, push the tank manifold's stem down through both, and tighten the tank nut
    on the stem inside the cap, by hand.
17. Screw the other two hose barbs and the sensor barb into the tank manifold, each with a turn of
    PTFE tape. The three holes are the same: any barb goes in any of them. Do it by hand: there is no
    room between the barbs for a spanner. If one needs more, the tips of needle-nose pliers may reach
    its hexagon (not tried). Stop when it is firm: the thread is plastic. Screw the cap onto the bottle.

## Running it

![What joins to what: the supply and its switch, the pump, the soda bottle and an engine](docs/connections.svg)

The drawing shows the pump from its left side. The pump's hose goes to one of the tank's two hose
barbs, the engine's to the other: either barb will do for either hose. With the reversing engine's
governor, the hose from the tank goes onto the spill valve's barb marked I, and a short hose joins its
barb marked O to the engine (see that engine's guide).
The sensor barb is for a pressure sensor's silicone tube; until you have a sensor, close it with a
short piece of the silicone tube folded over. Air comes into the pump through the small hole in the
head cover's top, beside the barb: leave it open.

**What the bottle is for.** The pump gives its air in puffs, one each turn, 17 cm³ at a time. Straight
down a hose, each puff would reach the engine as a jolt. A puff into the bottle lifts the pressure
much less: by about 2 kPa at most in a 1 litre bottle and about 1 kPa in a 2 litre one, while the
engines run on 3 to 10 kPa. So the engine gets a steadier pressure, and the bigger bottle gives the
steadier pressure: use a 2 litre one if you have it. (Worked out, not measured.)

The bottle is not a store of air, and it needs no regulator: the pressure settles where the engine
takes air as fast as the pump gives it. Without a governor, the engine's speed follows the pump: to
slow it, turn the supply down. If it cannot be turned down, let some air out through a T-piece with a
small valve on its side branch (see the reversing engine's guide; not tried here). Do not pinch the
hose: that does not slow the engine, it only raises the pressure in the bottle.

The reversing engine's governor holds its speed by letting the spare air out, but by its own sums
only up to a point: at this pump's full speed and a light load it cannot (worked out, not tried).

**If the engine stops, switch the pump off at once.** The pump goes on pushing air into the bottle,
and nothing stops the pressure rising until the motor stalls, which a strong motor may not do until
well past 20 kPa.

**Will it run an engine?** It should. The engines in this repository are made for about 0.2 litres
of air a second, and at the motor's full speed this pump moves at most 0.28. That may be more than an
engine wants: with a light load it would then run fast. So if your supply can be turned down, start
low. All of this is worked out: nobody has tried it yet.

Solder a wire to each of the motor's two tabs, or clip on two leads. Join the supply's + to one tab
through the 1 A slow-blow fuse, close to the supply, and a switch; join its − to the other tab. The
motor the pump was built with draws 0.35 A at its rated load. The fuse blows at once on a short, but
it may not blow when the motor stalls: then switch it off yourself. Either way round will do: the pump
works the same whichever way the disc turns. If the supply can be turned down, start at 6 V or so. On 12 V you
should hear the reeds click and feel air at the barb.

Until you have a pressure sensor you cannot see the pressure. Run the pump only into the tank with an
engine running from it, or into the open air, and switch it off if the motor slows.

- **No air.** Check that the valve sheet and the head cover are the right way round: the tongues'
  roots to the front, the barb on the right (steps 12 and 13).
- **Little air.** Look for a leak at the cylinder head's O-ring, or at the head cover's screws
  (tighten them evenly). The small hole in the head cover's top is the air's way in: it must stay
  open.
- **Hard to turn.** The disc may not be where the rod runs straight: set it again first (step 15).
  If the piston alone is hard to push through the tube, its O-ring is squeezed too much: grease it,
  or try one 1.8 mm thick (22 × 1.8): it fills its groove without being squeezed, so it may leak.
  Not tried.
- **The disc creeps along the shaft.** Tighten the set screw. It should be an M3 × 12: a shorter one
  may not reach the shaft's flat.

Stop it at 20 kPa (3 psi): the opposed piston engine should not be given more. Averaged over a turn,
the air asks the motor for about 0.13 kgf·cm at 5 kPa, 0.26 at 10 and 0.50 at 20, and at 20 kPa up to
1.8 kgf·cm (0.18 N·m) at the hardest point of each turn; friction adds more. The disc is a flywheel,
which carries the motor over the hardest point. The motor the pump was built with is rated 0.15
kgf·cm: it should keep up to about 5 kPa, slow down above that, and may stall before 20 kPa (the torque
is worked out; the stall is not measured). A stalled motor gets hot: switch it off. In software, cut
the motor off at 20 kPa.

**A stronger motor.** One with the sizes under "What to buy", 12 V and 1000 rpm with nothing to turn
(a slower one gives too little air), rated 0.6 kgf·cm or more: more than the air asks for at 20 kPa,
averaged over a turn. Give it a 2 A supply and a 2 A slow-blow fuse (T2A). It may not stall at all,
so a controller must stop it at 20 kPa.

## Changing it

The numbers are in `scripts/layout.py`: the motor, the crank, the tube, the O-rings and the valves.
Run `scripts/build.sh` to make every file again, and `scripts/render.sh` for the pictures. After a
change to the tube, also run `build.sh` and `render.sh` in the repository's `jigs/scripts/`: the
tube jig takes its slot from this model's tube, and the build guide shows the jig. The build checks
a whole turn of the pump for parts
running into each other, and checks each printed part, the way up it prints, for a roof or bridge that
would sag without support (`scripts/overhangs_ok.txt` lists the few small ones that print fine). Each SolidCraft file carries its own parameters (most of the fits above, and a few
thicknesses), so it can be edited on its own.

The build guide is made in two steps, run in `scripts/`: `python3 guide_render.py` draws its pictures
from the designs, and `python3 guide.py` lays out the pages and prints `docs/BUILD_GUIDE.pdf` with
Google Chrome (set `CHROME` to use another). It also draws `docs/connections.svg`, the picture under
"Running it". Its steps and their words are in `guide_steps.py`. Run both after a change to the
model, or the guide will show the old pump.

## Where the idea came from

The pump began as a remake of cndewil's
[(Mostly) 3D printed Air Compressor / Vacuum Pump](https://www.printables.com/model/1175682-mostly-3d-printed-air-compressor-vacuum-pump)
on Printables: a piston working in a clear acrylic tube of the same width. Thank you, cndewil.

This one is drawn afresh for the engines here. It works at low pressure, has two reed valves, and
puts the crank on the motor's own shaft.
