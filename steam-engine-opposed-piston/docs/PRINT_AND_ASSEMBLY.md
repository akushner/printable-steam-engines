# Printing and assembly

For a Bambu Lab A1 with the standard 0.4 mm nozzle. Every STL in `stl/` is already lying on the face
it should be printed on: load it and leave it as it lands. Or open
`print/steam-engine-opposed-piston-A1.3mf` in Bambu Studio, which has every part laid out on nine
plates, one filament to a plate (the barb's plate also uses clear PETG, for its support), with the
settings of section 3 in it.

The same build, with a picture of every step, is in `BUILD_GUIDE.pdf` next to this file, ready to
print (at 100 %) and hand to someone.

Left and right in this guide are as you see them from the front of the engine, where the crank is.
The flywheel is at the back.

Nobody has built this engine yet. If a step turns out wrong, the model is what to trust: open
`solidcraft/assembly.solidcraft`, or look at the pictures in `snapshots/`.

## 1. What you need besides the printer

| Item | Qty | Where it goes |
|---|---|---|
| M3 × 6 button head screw | 2 | set screws: valve driver, flywheel |
| M3 × 10 button head screw | 1 | set screw: crank hub |
| M3 × 12 button head screw | 3 | crank cap (1), the two fork cheeks (2) |
| M3 × 16 button head screw | 5 | foot to column (2), crank web (1), arm pivots (2) |
| M3 × 20 button head screw | 4 | cylinder block, from behind the column |
| M3 × 30 button head screw | 4 | chest cover, from the front of the column |
| M3 washer, 7 mm outside | 12 | under the block's and the cover's screws (8), the web's and the cap's (2), the arm pivots' (2) |
| Ball bearing 624ZZ, 4 × 13 × 5 | 2 | the shaft |
| Ball bearing 687ZZ, 7 × 14 × 5 | 2 | the eccentric rods |
| O-ring 30 × 2 (30 inside, 2 thick), nitrile rubber | 3 | round each tube half (2), under the chest cover (1) |
| O-ring 22 × 2, nitrile rubber | 1 | between the column and the cylinder block |
| Clear acrylic tube, 30 outside, 26 inside | 2 pieces, 35 mm | the cylinder |
| Metal rod Ø4 | 69 mm | shaft |
| Metal rod Ø3 | 2 × 22 mm | wrist pins |
| Metal rod Ø3 | 2 × 13.2 mm | middle pins |
| Metal rod Ø3 | 2 × 10 mm | top pins |
| Metal rod Ø3 | 1 × 50 mm, 1 × 20 mm | loose: they hold the crank and the valve while the valve is set |
| Stick-on steel wheel weights, 1/8 oz segments, each about 10.6 mm along the strip and 13.2 across | 18 segments | flywheel rim; leave them joined by their tape |
| Soft hose, 5 to 6 mm bore | | from the air supply |
| Silicone grease, thin oil, PTFE tape | | O-rings; pins and pistons; the barb's thread |
| #4 × ¾" flathead wood screw | 2 | if you fix the engine to a board |

**Which metal for the rods.** The forces in this engine are small, so the rods need not be steel.

- **Brass** is the easiest to saw and file by hand, and it is strong enough for every rod here.
- **Steel** is stronger. That matters only for the shaft, and only if the engine runs for long near
  its 20 kPa limit. If you use steel, choose mild steel, drill rod (silver steel) or 303 stainless.
  A file will not cut a hardened shaft, and music wire is slow, hard work to file.
- **Hard aluminium** (6061, 6082 or 2011) is strong enough too. Some thin aluminium rod is a soft
  kind, though, sold for bending or as craft wire, and soft aluminium bends: use aluminium only if
  it is marked 6061, 6082 or 2011.
- Whichever you choose, buy metric rod and measure it: 3.00 and 4.00 mm. Rod sold as 1/8 in is too
  thick for the 3 mm holes, and 5/32 in is a little thin and will be loose in the bearings. Before
  you cut the 4 mm rod, see that it slides into a 624 bearing by hand, without shake.

`DESIGN.md` has the forces behind this, under "Which metal".

Tools:

- a 2 mm hex key, the ordinary L-shaped kind;
- number drills #21, #22, #31 and #32, turned by hand in a pin vice or a tap wrench (a power drill
  melts the plastic);
- an M3 tap. A bottoming tap helps in the cylinder block's four blind holes;
- a caliper, for the shaft's flats and the pins' lengths;
- a fine saw, a flat file and a needle file, a deburring tool;
- abrasive paper, 400 and 800 grit, and a piece of glass or a mirror tile to lay it on;
- small pliers or a small vice, to press the pins and bearings;
- a 1/16" drill and a screwdriver, if you fix the engine to a board.

Cut the rods and the tube first:

- **The shaft**, 69 mm of 4 mm rod. Take the sharp edge off both ends. File two flats on it, both on
  the same side: each 7 mm long and 0.4 mm deep, so that the rod measures 3.6 mm across the flat.
  Let each flat's ends slope up gently, with no sharp step: a sharp step is where a turning shaft
  starts to crack after long running. The middle of one is 6.7 mm from the front end, the middle of
  the other 8.1 mm from the rear end. (The two are so nearly alike that the shaft also works turned
  end for end.)
- **The pins.** Round their ends with a file, so that they start in their holes and cannot scratch.
- **The tube.** Saw it gently with a fine blade, turning it as you go. Each piece should be 35 mm
  long with square ends; half a millimetre either way does not matter. (The repository's `jigs/`
  folder has a printed jig with a slot for this cut; to cut both pieces in it, start with 110 mm of
  tube or more. It has not been tried yet.) Scrape the sharp edge off the
  inside of each end with the deburring tool. On one end of each piece, file the outside edge to a
  small bevel: that end goes into the block, past the O-ring.

## 2. Print the fit test first

Plates 1 to 4 of the project come before everything else. Plate 1 is the hose barb. Plates 2, 3 and
4 are the fit test: small pieces that carry nearly every fit in the engine (not the crank's lug
slots: see step 8), so that a size that is wrong for your printer and filament shows up in an hour
and not at the end.

| Try | It should | If it does not |
|---|---|---|
| Each of the four piston slugs, dropped square into a clean tube half held upright | The largest one that slides right through under its own weight, from either end, is your piston size. The slugs are marked inside with their diameters | Set `piston_d` to that slug's number. If none slides, set `piston_d` 0.2 smaller and print the four again; if even the four-dot one slides, 0.2 larger |
| The tube pushed through each of the three rings of the clear coupon, with a greased 30 × 2 O-ring in the ring's groove | Go through with a firm push by hand and then stay put | The ring that does this gives `tube_groove_d`: one dot is 33.0, two dots 33.2, three dots 33.4 |
| A 624 bearing in the pocket at the left end of the clear coupon, and in the smaller pocket of the bearing plate | Go in with firm thumb pressure or a gentle squeeze in a vice, stay in, and push out again through the hole behind | `bearing_fit` 0.05 larger if too hard, 0.05 smaller if loose |
| A 687 bearing in the larger pocket of the bearing plate | The same | The same |
| A 687 pressed over each of the three ribbed stubs on the bearing plate | Need a firm press, and then not turn on the stub | The stub that does this gives `spigot_grip_d`: one dot is 7.05, two dots 7.15, three dots 7.25. To take the bearing off again, pull it straight off, prying gently under its outer ring from two opposite sides: the ribs are only plastic |
| The small bushing in each of the four eyes of the grey bar | Turn freely, with no shake you can feel | The eye that does this gives `eye_d`: one dot is 5.8, two dots 5.9, three dots 6.0, four dots 6.1 |
| A 3 mm rod in the hole marked P | Need a firm press and stay put | Loose: `rod3_press_d` 0.05 smaller. Too hard to press: 0.05 larger |
| The hole marked 31, drilled #31 | Let a 3 mm rod turn freely without shake | The drill sets this fit. If the drill cuts nothing, the printed hole is too big: `rod3_pilot_d` 0.1 smaller |
| The hole marked 22, drilled #22 | Grip the 4 mm rod: a push fit | The drill sets this fit too. If it cuts nothing: `rod4_pilot_d` 0.1 smaller |
| The hole marked 21, drilled #21 | Let the 4 mm rod turn | The same |
| An M3 screw in the hole marked T | Cut its own thread without splitting the bar | Splits: `tap_d` 0.1 larger. Strips: 0.1 smaller |
| An M3 screw in the hole marked C | Slide through | Tight: `clr_d` 0.1 larger |
| The barb in the threaded socket at the right end of the clear coupon | Screw in by hand | |

In every row of dots, two dots is the size the engine's parts are drawn with.

**If a size needs changing**, write it into a file called `fits.json` in the model's folder, for
example `{"piston_d": 25.95, "eye_d": 6.0}`, and run `scripts/build.sh`. It makes every part and the
print project again with your sizes, and the fit test with them, centred on the new sizes. That
needs SolidCraft's command-line tool. Without it: a tight fit can be eased with abrasive paper or
the next drill, and the pistons can be rubbed down (see below), but a loose one needs a new print.
A piston can still be printed at another size without the tool. In Bambu Studio, unlock uniform
scaling and scale the piston in X and Y only, not Z, by your size ÷ 25.9: for 25.95 that is
25.95 ÷ 25.9 = 100.19 %.

**The pistons are the fit that matters most.** When they are printed, try each in its own tube half.
Oil it lightly, hold the tube upright, close the bottom end with a finger and let the piston go from
the top. It should sink slowly on the air trapped under it, taking ten seconds or more to go 20 mm,
and drop freely when you take the finger away. If it sinks in two or three seconds it is too loose,
and the engine will waste most of its air: print one 0.05 larger (through `fits.json`, or scaled as
above). If it sticks, rub it round and
round in a loop of 800 grit paper until it slides.

## 3. Print settings

The project carries all of this. The list is for another slicer, or to check the project against.

- PLA, 0.20 mm layers, three walls, 15 % infill, no supports, no brim, except as below.
- **Five walls and six top and bottom layers** for the cylinder block and the chest cover, so that
  they hold air. The block also in 0.12 mm layers, for its O-ring grooves. The project prints both
  in clear PETG, because the barb's support needs that filament anyway. Clear PLA should hold air
  as well: air gets through a print mostly by the gaps between its lines, and those depend more on
  how it is printed than on the plastic. If you use clear PLA, print the clear coupon on plate 2 in
  it too, so that its fits are the block's. Either comes out frosted, not clear like glass.
- **0.12 mm layers** for the pistons (four walls), the three crank discs, the valve disc, the seal
  washer and the barb.
- **Solid (100 % infill)** for the three crank discs, the valve disc, driver and seal washer, the
  eccentric rods and their cheeks, the piston rods, the bushings, the barb and the flywheel.
- Four walls and six bottom layers for the column, which prints on its back: that face is rubbed
  flat as the valve's seat. Five walls for the rocker arms.
- **The barb** prints on its side, on tree support whose three top layers are PETG, which bonds
  poorly to PLA, so that the support should break away. Tree support, because the normal support the
  project had before also filled the barb's bore from end to end. In the slicer's words: Threshold
  angle 30°, Support/object xy distance 0.2 mm, Top Z distance 0, Top interface layers 3, Top
  interface spacing 0, and PETG for Support/raft interface. Overhanging walls are slowed to 60, 30
  and 10 mm/s, the speeds of the slicer's own 0.12 mm process. The barb has a plate of its own
  because it needs both filaments loaded: that means a prime tower, and the slicer wants one layer
  height on a plate that has one.
- A still finer barb: lying on its side, the barb's thread and ridges are built in layer steps,
  which are 40 % lower at 0.12 mm than at 0.20 mm. At 0.08 mm they are a third lower again, and
  plate 1 takes 1 h 09 min in place of 0 h 50 min, because every layer with PETG in it needs a
  change of filament: 16 of them, not 12.
- With one filament only (no PETG), give the barb support in its own PLA, with the values of the
  0.20 mm process the project is built on: Support/raft interface in the barb's filament, Top Z
  distance 0.2 mm, Top interface spacing 0.5 mm, Support/object xy distance 0.35 mm. The project
  holds these four as the barb's own settings, so change them there: beside Process, switch from
  Global to Objects and pick the barb. This has not been tried on this barb.
- Each fit test piece is sliced as the main part it stands for: the bearing plate as the crank, the
  pins bar as the arms, the tube coupon as the cylinder block. The pockets and holes on them that
  stand for other parts come close, but not exactly.

| Plate | Filament | Parts | Time | Plastic |
|---|---|---|---|---|
| 1 | brass-coloured PLA, PETG support | barb | 0 h 50 | 8 g |
| 2 | clear PETG | fit test: tube coupon | 0 h 46 | 11 g |
| 3 | light grey PLA | fit test: pins bar | 0 h 23 | 7 g |
| 4 | brass-coloured PLA | fit test: bearing plate, four piston slugs, bushing | 1 h 10 | 24 g |
| 5 | dark grey PLA | column, foot | 1 h 51 | 70 g |
| 6 | clear PETG | chest cover, cylinder block | 2 h 02 | 42 g |
| 7 | red PLA | flywheel, tyre | 0 h 52 | 26 g |
| 8 | light grey PLA | 2 rocker arms, 2 eccentric rods, 2 cheeks, 2 piston rods | 0 h 50 | 20 g |
| 9 | brass-coloured PLA | crank hub, web and cap, 2 pistons, valve disc and driver, seal washer, 2 bushings | 1 h 39 | 31 g |

The times and weights are Bambu Studio's estimates for an A1 with its standard 0.20 mm process,
Bambu PLA Basic and generic PETG: about 10½ hours and 237 g in all. A time can come out some seconds
different each time the slicer runs, so the last minute of one may not match your own slicing. Each
row is rounded on its own, the times down to the whole minute, so the rows may not add up exactly to
the totals (the times come to a few minutes less).

How each part lies on the bed:

| Part | Lies |
|---|---|
| Foot | upside down, on its top |
| Column | on its back, the valve's face down |
| Cylinder block | standing on its left end, the bore upright |
| Chest cover | on its back, the chest open upward |
| Pistons | crown down |
| Piston rods | on edge, the eye's two sides standing up |
| Crank hub | standing on its hub end, the spigot up |
| Crank web | back down, the spigot up |
| Crank cap | front down |
| Eccentric rods | flat, the block of the fork up |
| Rocker arms, cheeks | flat |
| Bushings | flange down |
| Valve disc | on its back, the face that seals up |
| Valve driver | on its back, the pegs up |
| Seal washer | flat |
| Flywheel | on its back, the hub up |
| Tyre | lip down |
| Barb | on its side, on a flat of its hexagon |

## 4. Getting the parts ready

Do all the drilling, tapping and rubbing before you start to put the engine together.

**Drill**, by hand, straight, clearing the chips often:

| Part | Hole | Drill |
|---|---|---|
| Crank hub | the shaft's bore, from the hub end. Stop when the drill's full width shows in the opening beside the spigot, about 12 mm in. Do not drill into the spigot | #22 |
| Flywheel | the shaft's bore, right through | #22 |
| Valve disc, valve driver, seal washer | the shaft's bore | #21 |
| Pistons (2) | the wrist pin's hole, right across | #31 |
| Piston rods (2) | the two holes in the eye | #31 |
| Piston rods (2) | the one hole at the other end | #32 |
| Eccentric rods (2), cheeks (2) | the pin hole at the small end (not the screw hole beside it) | #31 |

**Tap M3:**

| Part | Holes |
|---|---|
| Cylinder block | the four in its flat back, 8 mm deep |
| Chest cover | the four in its rim, as deep as the tap will go (about 11 mm). The screw cuts the rest of the thread: turn it in gently the first time and back it out once |
| Crank hub | the set screw's hole in the cone, and the hole through the hub beside the bore |
| Crank web | the hole through the middle of its spigot (tap it from the back of the disc) |
| Eccentric rods (2) | the hole through the block of the fork |
| Valve driver, flywheel | the set screw's hole |

The four holes in the foot and the column can be tapped too, or the screws left to cut their own
thread.

**Rub flat**, on 400 and then 800 grit paper laid on glass, with a drop of water, moving the part in
figures of eight and turning it now and then:

- the column's back face. The part that matters is round the shaft's hole, where the disc turns
  (the disc is 23.6 across): rub until that part is evenly dull;
- the valve disc's face, the one with the pocket in it, until it is dull all over;
- the seal washer's face that lay on the bed.

Wash the dust off. These three faces decide how much air the valve wastes.

**Press in:**

- A 624 into the boss on the front of the column, until it stops. It then stands 0.3 mm proud.
- A 624 into the back of the chest cover, from outside, until it stops.
- A 687 into each eccentric rod. Lay the bearing on the bench and push the rod's ring down over it,
  with the face that lay on the printer's bed downward, until that face meets the bench. The bearing
  is then level with that face and stands 1 mm out of the other, which is the side with the block.
- A top pin (10 mm) through each rocker arm's top hole, with a piston rod's eye round the arm: the
  pin goes through one side of the eye, presses through the arm, and into the other side. Leave its
  ends just inside the eye's faces. The arm's cut-away side faces the piston rod, and so does the
  hook of its round top. Both arms are the same print; one is turned over, so that the cut-away
  sides face each other across the engine.

**The wrist pins.** Put the end of each piston rod into the slot in the back of its piston, line up
the holes, and press a 22 mm pin through the piston's wall, through the rod, and into the far wall.
The pliers will leave it level with the piston's surface. Push it on with a nail or the shank of a
small drill until both its ends are the same distance below the surface, about 2 mm. Neither end
may stand out of the piston: a metal pin would scratch the tube.

**Screw the barb** into the top of the chest cover, with a turn of PTFE tape round its thread.

**The flywheel.** Cut 18 segments from the strip of weights in one piece, peel the backing off, and
lay the strip round the channel with a segment on each flat. Press the tyre on from the front of the
wheel, its open end first, until its lip meets the front of the rim. The front is the side away from
the spokes.

## 5. Assembly

**The frame**

1. Stand the column on the foot with its bearing boss (the raised ring on its face) toward the
   foot's front edge, the edge with the two small holes for the arms' pivots. Put in the two
   M3 × 16 from underneath. Leave them just loose enough that the column can be nudged front to
   back. They are tightened in step 22.
2. Press the 22 × 2 O-ring into the long groove in the column's front face.
3. Grease two 30 × 2 O-rings and lay one in the groove inside each end of the cylinder block.
4. Hold the block on the column, over the O-ring, and put in four M3 × 20 with washers from behind
   the column. Tighten them evenly until the block's back meets the column.
5. Push each tube half into the block, bevelled end first, with a little twist, until it stops.
   Look through the clear block to see that it is home.

**The crank**, on the bench

6. Push the shaft into the crank hub from the hub end, with a flat in line with the set screw's
   hole, until the shaft's end is level with the disc's face. You can see it in the opening beside
   the spigot. It must not stand out of the face. Tighten the M3 × 10 set screw onto the flat.
7. Take one eccentric rod. Hold it with its bearing's flush face (the face that lay on the bed)
   toward the hub and the block of its fork away from the hub. Push its bearing over the hub's
   spigot until the inner ring meets the small raised land round the spigot's foot.
8. Put the crank web on: its slot goes over the two lugs on the end of the spigot. It should push
   on without shake. If it will not go on, do not force it: file the slot's two long sides with a
   needle file, a few strokes at a time, until it does. Put the M3 × 16 and a washer through the
   web into the hub, but before you tighten it, swing the eccentric rod clear of the small hole
   near the rim of the web, and push the 50 mm rod through that hole and on through the hub's
   hole. With the rod in, tighten the screw: snug, not hard.
9. Take the other eccentric rod, its bearing's flush face away from the web and its block toward
   the web. Push its bearing over the web's spigot until the inner ring meets the land.
10. Slide the cap on over the front end of the 50 mm rod and over the web's two lugs (ease its slot
    as in step 8 if it needs it), and put in the M3 × 12 and a washer. With the rod through all
    three discs, tighten the screw until it is snug and no more: it has less than 4 mm of thread.
    Use no longer screw than 12.
11. Both eccentric rods should swing freely, and the blocks of their forks should point toward each
    other. Leave the 50 mm rod in the discs. Pull it forward until its back end only just shows
    behind the hub's disc.

**Shaft and valve**

12. Hold the crank in front of the column with the 50 mm rod straight below the shaft. Swing the
    rear eccentric rod (the one next to the hub) out to the right and the front one out to the
    left, so that each lies above the 50 mm rod. This matters: once the crank is in, the cylinder
    above and the 50 mm rod below keep each rod on the side it is on. Now pass the shaft through
    the bearing in the column until the hub meets the bearing.
13. Push the 50 mm rod on into the small hole in the column's face, straight below the shaft. Turn
    the crank a little either way until the rod finds the hole. The crank is now held with the
    pistons at their inner dead centre, and the set screw of the hub points straight up. Let the
    two eccentric rods rest on the 50 mm rod.
14. Set the valve, from behind. This is section 6.
15. Put a smear of grease on the seal washer's face that lay on the bed, the one you rubbed flat,
    and slide the washer onto the shaft, that face to the back.
16. Grease the last 30 × 2 O-ring and press it into the groove in the chest cover's rim, round the
    groove's inside wall: it is a little tight there and stays put. Slide the cover over the shaft,
    barb upward, and put in four M3 × 30 with washers from the front of the column, the two upper
    ones first. Each lower one is behind an eccentric rod: swing that rod up level and hold it
    there while you put the screw in and turn it. Tighten them evenly.

**Arms and pistons**, one side and then the other

17. Push a bushing into the bottom eye of each arm, from the side that will face the foot, so that
    its thin flange lies between the arm and the foot.
18. Put a drop of oil on the piston and slide it, crown first, into its tube. Let the arm hang.
    Bring the bushing to the hole in the foot's front edge and put an M3 × 16 with a washer through
    the bushing into the foot. Tighten it. The screw clamps the bushing, not the arm: the arm must
    still swing freely, with a little play front to back.
19. Swing the eccentric rod's small end up to the arm's middle hole. The rod's end lies on one side
    of the arm; lay a cheek on the other side, and put an M3 × 12 through the cheek into the block on
    the rod. Leave the screw loose. On the right-hand side the screw goes in from the front. On the
    left it goes in from behind, past the side of the column: use the hex key with its short leg
    in the screw.
20. Line up the three holes and press a middle pin (13.2 mm) through the cheek, the arm and the rod
    with pliers, one jaw on the pin and the other on the far side of the fork, round the hole. Hold
    the arm steady while you press. Stop when the pin is just below the fork's faces on both sides.
    Now tighten the cheek's screw.
21. Do steps 18 to 20 for the other side.

**Finishing**

22. Look at each arm where it passes through the eye of its piston rod and through the fork of its
    eccentric rod. It should stand near the middle of both, touching neither side. If both arms are
    off the same way, nudge the column forward or back on the foot: it moves about 0.2 mm each way
    on its screws. Then tighten the two screws under the foot. If 0.2 mm is not enough, take out
    the two pivot screws and the two screws under the foot, lift the engine off the foot, and file
    the foot's two screw holes a little longer, front to back, with a round needle file: about
    0.2 mm more each way, beyond which the screws' heads meet the sides of their recesses. Then set
    the engine back on the foot and put the four screws in again, the pivot screws through their
    bushings as before.
23. Push the flywheel onto the back of the shaft, spokes to the back, so that the small raised
    land on its hub faces the bearing. Its set screw goes over the shaft's flat, which is on top
    while the 50 mm rod is in. The wheel grips the shaft, so pushing it on pushes the shaft
    forward too: press the crank cap back toward the column with one hand, so that the hub stays
    against the front bearing, and with the other hand push the wheel on until its land just
    touches the rear bearing. Push gently: pressing hard would squeeze the two bearings. Then
    tighten the M3 × 6 set screw. The hex key's short leg goes in between two spokes from behind.
24. Pull out the 50 mm rod. Put a drop of thin oil on each pin, on the two pivot bushings where the
    arms turn on them, on each piston and on the valve's face (through the barb). Turn the
    flywheel by hand: it should go round with no tight place, and keep turning for a moment when
    you flick it. The shaft should have no play front to back that you can feel. If it is stiff,
    loosen the wheel's screw, pull the wheel back a hair (it grips the shaft, and the hub stops
    the shaft from following), and tighten it again.
25. To fix the engine to a board, drill a 1/16" pilot hole through each lug and drive a #4 wood
    screw. A screwdriver reaches both straight down.

## 6. Setting the valve

The valve has to open to the supply just after the pistons are closest together, and nothing on the
parts says where that is. Two loose rods find it.

1. The 50 mm rod holds the crank (step 13).
2. Put a drop of thin oil on the column's back face. Slide the valve disc onto the shaft, the face
   with the pocket toward the column.
3. In the column's back face, below the shaft, are two small holes, one each side. Turn the disc
   until its notch is over the right-hand one (seen from behind, where you are now), and stand the
   20 mm rod in that hole, through the notch.
4. Turn the disc counter-clockwise (as you see it from behind) until the edge of the notch stops
   against the rod.
5. Slide the driver onto the shaft, pegs first, and turn it until its two pegs drop into the two
   holes in the disc's back. It fits only one way. Fold a strip of paper once (about 0.2 mm thick)
   and hold its end against the disc's back, beside the shaft, on the side away from the notch.
   Push the driver along the shaft toward the disc until its hub pinches the paper. Leave the paper
   there until the set screw is tight: it keeps a gap, so that the disc can float.
6. Turn the driver counter-clockwise too, as far as its pegs' play allows, so that it holds the
   disc against the rod. Pull the end of the shaft gently toward you, so that the crank hub sits
   on the front bearing, and keep it there while you tighten the driver's M3 × 6 set screw. The
   screw points to your left.
7. Take the paper and the 20 mm rod out. Leave the 50 mm rod in until the engine is together.

The engine then runs clockwise, seen from the front.

**To run it the other way**, use the other hole, the left-hand one as you see it from behind, and
turn the disc and then the driver clockwise (seen from behind) against the rod. The disc is its own
mirror image, so the timing is the same either way. The driver's screw then points to your right, a
little below level.

**To set it again later**, take off the flywheel, the chest cover (four screws from the front) and
the seal washer. Turn the crank until the 50 mm rod goes through the discs into the column. Loosen
the driver's screw, slide the driver off the back of the shaft, and start from step 3.

## 7. Running

The engine wants 3 to 10 kPa: half a psi to a psi and a half. That is very little. You can blow it
round by mouth through the hose. The printed air compressor in this repository, with a soda bottle
as a tank, is what it is sized for. A workshop compressor needs a regulator turned right down and a
needle valve after it. Do not put more than about 20 kPa (3 psi) on it: the tube halves are held in
the block only by their O-rings.

Give the flywheel a flick the way the valve is set to run (clockwise seen from the front, or
counter-clockwise if you set it for the other way) as the air comes on.

If it will not run:

- **Turn it by hand with no air.** A flick should carry it round a turn or more. If not, find what
  rubs. Loosen one thing at a time: the cheeks' screws, the pivot screws, the cap. Look at the arms
  in their forks (step 22). Check that the flywheel is not pressed hard against the rear bearing
  (step 24).
- **Listen for air** with the crank held still. Air hissing out of the front bearing's boss all the
  time means the valve's faces are not flat, or the disc is held off its seat by the driver. Air
  from the back of the chest cover means the seal washer is not seated. Air from the ends of the
  tubes means the pistons are too loose.
- **It kicks back and stops.** The valve is set for the other direction, or the driver's screw has
  slipped. Set it again.
- **It runs, then slows as it warms.** A piston is tight. Rub it down a little.
- **A tube half creeps outward.** Push it home. If it does it again, a small bead of clear silicone
  round the mouth of the socket holds it, and peels off again.

It should run evenly from about 200 turns a minute upward, and will not run much slower than 100:
below that the flywheel cannot carry it through the half turn in which it gets no push.
