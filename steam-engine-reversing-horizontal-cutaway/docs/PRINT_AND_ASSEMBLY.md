# Printing and assembly

For a Bambu Lab A1 with the standard 0.4 mm nozzle. Every STL in `stl/` is
already lying on the face it should be printed on: load it and leave it as it
lands.

The same build, with a picture of every step, is in `BUILD_GUIDE.pdf` next to
this file, ready to print (at 100 %) and hand to someone.

Or skip the loading: `print/steam-engine-reversing-horizontal-cutaway-A1.3mf`
is a Bambu Studio project with every part already laid out on eight plates,
one filament to a plate (the barb's plate also uses PETG, for its support),
and all the settings of section 3 in it. Building the governor too?
`print/steam-engine-reversing-horizontal-cutaway-with-governor-A1.3mf` has the
engine and the governor together, still on eight plates: 13 h 52 min and
327 g, against about 15 h 20 min for the two projects one after the other. One
plate holds all three barbs and the thread test, so the PETG for their
supports is loaded once.

On a printer that changes filament by itself, such as a P3C with its rack of
hotends, `plates.py` can lay the same parts out one filament to a plate or
with the filaments sharing plates (see "Other printers, and fewer plates" at
the end). Only the A1 projects are kept in `print/`.

## 1. What you need besides the printer

| Item | Qty | Where it goes |
|---|---|---|
| M3 × 6 button head screw | 8 | pivots of the link, the lifting link and the reach rod (6), die block on the radius rod (1), valve knuckle clamp (1) |
| M3 × 8 button head screw | 8 | legs to base (4), remaining pivots (4) |
| M3 × 10 button head screw | 9 | window (4), legs to cylinder (4), frame to front pedestal (1) |
| M3 × 10 countersunk screw | 1 | crank web to shaft |
| M3 × 12 button head screw | 7 | pedestals (4, two each), frame to cylinder (2), weigh shaft (1) |
| M3 × 16 button head screw | 1 | wrist pin: it runs down the middle of the pin |
| M3 × 30 button head screw | 2 | motion bracket |
| #4 × ¾" flathead wood screw | 4 | optional: one through the lug at each corner of the base, to screw the engine to a wooden board |
| M3 washer, 7 mm outside | 22 | under every pivot screw, the frame's screw into the front pedestal and the eight screws that come up through the base |
| Strip of 24 stick-on steel wheel weights, 1/8 oz each (13.24 × 10.55 mm, 4.5 mm thick on the tape), or 18 M6 hex nuts | 1 strip | weights in the flywheel rim. The strips are sold for balancing motorcycle wheels; the whole strip goes in, uncut. For nuts, print `stl/flywheel-for-m6-nuts.stl` and `stl/fit_test_bearings-for-m6-nuts.stl` in place of `flywheel.stl` and `fit_test_bearings.stl` |
| Ball bearing 687ZZ, 7 × 14 × 5 | 1 | front pedestal |
| Ball bearing 624ZZ, 4 × 13 × 5 | 1 | rear pedestal |
| Metal rod Ø4 × 82 mm | 1 | piston rod |
| Metal rod Ø4 × 15 mm | 1 | tail pin in the back of the flywheel (cut from the same rod) |
| Metal rod Ø3 × 63 mm | 1 | valve spindle |
| Clear acrylic, 2 mm, 65 × 76 mm | 1 | window (or print `glass.stl` in clear PETG or clear PLA, solid; you will see less through it) |
| Soft tube, 5–6 mm bore | — | to blow through, or to the pump |
| Silicone grease | a smear | piston, valve and the joint under the window |
| PTFE tape | | a turn round the inlet barb's thread, so that it seals |
| Rubber band or round belt, up to 2 mm thick | optional | from the flywheel to whatever the engine drives (section 8) |

Socket-head screws will also do; button heads look better and are what the
clearances were checked with. No heat-set inserts: the screws cut their own
thread in Ø2.6 holes.

Cut the three rods to length and take the sharp edge off each end with a file,
so they start cleanly in their holes. The rods carry very little load, so they
need not be steel: brass is the easiest to saw and file by hand, and hard
aluminium (marked 6061, 6082 or 2011) works too. Soft aluminium wire will not
stay straight: do not use it. Buy metric rod and measure it, 3.00 and
4.00 mm: the 4 mm rod has to slide into the 624 bearing.

The bearings come greased, which drags a little at these loads. They will run
in as they are; for the freest wheel, flush the grease out with a solvent and
add one drop of thin oil.

The window: a 65 × 76 rectangle with the two top corners cut off 8 mm at 45°,
and four Ø3.4 holes (a #29 drill) at (14.5, 68), (49.5, 68), (15, 8) and
(49, 8), measured from the bottom left corner. `step/glass.step` is the exact
outline.

Tools: a 2 mm hex key, a screwdriver for the wood screws if you screw the
engine to a board, a fine file, pliers, a drop of thin oil, and
cyanoacrylate glue in case a pressed fit comes out loose.

## 2. Print the fit test first

`fit_test_pins.stl`, `fit_test_link.stl` and `fit_test_bearings.stl` take a few
minutes and carry every fit of the links, the bearings and the nuts. Print
them in the filament you will use for the links. `fit_test_bore.stl` is a
24 mm slice of the cylinder: print it and `piston.stl` in the cylinder's
filament, with the settings the cylinder will get (section 3).
Plate 1 of the project is exactly this: the four coupons and the piston, the
bore slice and the piston already set fine.

| Try | It should |
|---|---|
| Each of the link's four eyes, marked one to four dots, on the short boss | turn freely with barely any shake; the one with the fewest dots that does is your fit (two dots is what the parts have) |
| An M3 screw in the hole in that boss | cut its thread without splitting the boss |
| The link's flatted hole on the flatted pin | slide on by hand and not twist |
| The 4 mm rod in the tall socket | need a firm push and stay put |
| The 3 mm rod in the short socket | the same |
| Only if you build the governor: the 4 mm rod through each of the three holes in the pins piece, marked one to three dots | turn and slide freely with little shake; the one with the fewest dots that does is your fit (two dots is what the governor has) |
| The 687 bearing in the larger pocket, the 624 in the smaller | press in with a thumb and stay; push out again through the hole behind |
| The 687 over each of the three ribbed stubs, marked with one, two and three dots | slide over the plain end, then need a firm press over the ribs and not turn on them; the one with fewest dots that does is your fit (two dots is what the flywheel has) |
| Only in the nuts version: an M6 nut in the pocket on the side of the block | push in snugly |
| The piston, dropped flat side up into the half of the bore slice whose lips are eased, then pushed along into the other half | drop in without force, and slide the whole length under a light push with no shake you can see |

On every row of dots, each dot is 0.1 mm and two dots is the size the parts
are drawn with. If the fewest dots that work is not two, or a rod, bearing or
screw is tight or loose, write the new size into a file called `fits.json` in
the model's folder, such as `{"eye_d": 5.9}`. The names are `eye_d` for the
eyes, `gov_run_d` for the governor's rod holes, `shaft_grip_d` for the ribbed
stubs, `bearing_fit` for the bearing pockets, `gov_press_d` and
`rod3_press_d` for the 4 mm and 3 mm rod sockets, and `tap_d` and `clr_d`
for the screw holes. Then run `scripts/build.sh` again and print the fit test
once more: its rows are now centred on your sizes. Or change the slicer's
hole compensation instead.

The piston is drawn 0.1 mm clear of the bore, which is as close as a print
can be expected to come out. If it is tight, rub its round surface on fine
abrasive paper laid flat until it slides. If it will not go at all, or
rattles, change `piston_gap` (it is a parameter in `piston.solidcraft`, and
`PISTON_GAP` in `layout.py`) by 0.05 and print the piston again. The
piston is the part to change; the bore stays 24 mm.

## 3. Print settings

`print/steam-engine-reversing-horizontal-cutaway-A1.3mf` carries everything in
this section. Open it in Bambu Studio, choose the filament you have for each
of its five colours, and PETG for the slot called Clear (plate 2 needs it, for
the barb's support), then slice and print one plate at a time, loading that
plate's spool first. The list below is for another slicer, or to check the
project against.

- 0.20 mm layers, PLA. Three walls. 15 % infill, except the **flywheel and
  its tyre at 100 %**: weight in the rim is what carries the engine over the
  dead centres. The inlet barb and the thread test are printed solid too.
- No supports, except under the inlet barb, which prints on its side (and in
  the nuts version of the flywheel, in its pockets): the project gives them
  support whose top layers are PETG, which bonds poorly to PLA, so that the
  support should break away. Load PETG in the slot the project calls Clear.
  The cylinder gets plain support too, standing on the bed only, under the
  round boss its inlet barb screws into; nothing inside the cylinder is
  supported.
- Print the `barb` at 0.12 mm layers. It lies on its side, so its thread and
  its ridges are built in layer steps, and these are 40 % lower than at
  0.20 mm. Its support is tree support: the normal support the project had
  before also filled the barb's bore from end to end. In the slicer's words:
  Threshold angle 30°, Support/object xy distance 0.2 mm, Top Z distance 0,
  Top interface layers 3, Top interface spacing 0, and PETG for Support/raft
  interface. Overhanging walls are slowed to 60, 30 and 10 mm/s, the speeds
  of the slicer's own 0.12 mm process. The `thread_test` is at 0.12 mm too:
  it shares the barb's plate, which has a prime tower, and the slicer wants
  one layer height on such a plate.
- A still finer barb: at 0.08 mm layers the steps are a third lower again,
  and plate 2 takes 1 h 26 min in place of 1 h 00 min, because every layer
  with PETG in it needs a change of filament: 20 of them, not 14. Set the
  thread test to the same height.
- With one filament only (no PETG), give the barb support in its own PLA, with
  the values of the 0.20 mm process the project is built on: Support/raft
  interface in the barb's filament, Top Z distance 0.2 mm, Top interface
  spacing 0.5 mm, Support/object xy distance 0.35 mm. The project holds these
  four as the barb's own settings, so change them there: beside Process,
  switch from Global to Objects and pick the barb (in the governor's projects,
  each `gov_barb` as well). This has not been tried on these barbs.
- A 5 mm brim on the four tall narrow parts: `weigh_shaft`, `valve_knuckle`,
  `crosshead`, `gland_valve`.
- `base.stl` is turned 45° and measures 246.6 mm square on the 256 mm plate,
  so it only just fits. Leave it centred, with no brim and no skirt.
- Print `cylinder` (and `fit_test_bore`) at 0.12 mm layers, with ironing on
  the topmost surface. The bore lies on its side as a trough, so its floor
  is built in layer steps, and at 0.20 mm those steps are grooves the air
  follows past the piston. Ironing flattens the cut face, which the window
  has to seal against. Print the `piston` at 0.12 mm layers too, without
  ironing.

### Plates, by colour

The colours are only a suggestion; any will do. Every part is PLA. A plate is
named for its colour, except two: the fit test, which is light grey, and the
barb's plate, which is printed in the Brass filament. Brass is brass-coloured
PLA. These are the plates of
`print/steam-engine-reversing-horizontal-cutaway-A1.3mf`, in the order to
print them:

![The eight plates](../print/steam-engine-reversing-horizontal-cutaway-A1.svg)

| Plate | Filament | Parts | Time | Plastic |
|---|---|---|---|---|
| 1 Fit test | Light grey or silver | `fit_test_pins`, `fit_test_link`, `fit_test_bearings`, `fit_test_bore`, `piston` | 1:03 | 20 g |
| 2 Barb | Gold or brass-coloured, and PETG for the support | `barb`, `thread_test` | 1:00 | 10 g |
| 3 Dark grey, 1 of 2 | Dark grey | `base`, on its own | 2:22 | 102 g |
| 4 Dark grey, 2 of 2 | Dark grey | `frame`, `pedestal_front`, `pedestal_rear`, `legs`, `bracket` | 1:20 | 31 g |
| 5 Light grey | Light grey or silver | `cylinder`, `crank_web`, `return_crank`, `link`, `ecc_rod`, `radius_rod`, `lifting_link`, `lifting_arm`, `weigh_shaft`, `reach_rod`, `lever`, `valve_knuckle` | 2:29 | 44 g |
| 6 Red | Red (the nuts version of the flywheel: and PETG for the support in its pockets) | `flywheel`, `flywheel_tyre`, `conrod` | 1:51 | 44 g |
| 7 Black | Black | `crosshead` | 0:21 | 3 g |
| 8 Brass | Gold or brass-coloured | `valve`, `valve_driver`, `gland_piston`, `gland_valve`, `die_block`, `pto_pulley` | 0:17 | 2 g |
| | | | 10:47 | 256 g |

The inlet barb prints on its side, so it needs support (and so do the pockets
of the nuts version of the flywheel). The layers of support that touch it are
PETG, which bonds poorly to PLA, so that the support should break away. Load
PETG in the slot the project calls Clear. The barb and the thread test have
plate 2 to themselves, since it needs PETG as well; the changes of filament,
and the prime tower they need, are about half of that plate's hour. Screw the
barb into the thread test when the plate is done: it should go in by hand,
without wobble. That checks the thread before the cylinder is printed, on
plate 5.

The times and weights are Bambu Studio's estimates for the A1 with its
standard 0.20 mm process and Bambu PLA Basic (generic PETG for the barb's
support). A time can come out some seconds different each time the slicer
runs, so the last minute of one may not match your own slicing. Each row is
rounded on its own, the times down to the whole minute, so the rows may not
add up exactly to the totals (the times come to a few minutes less). The grey
square in a corner of each plate is a zone the A1's profile keeps clear.

The window is not in the project, since it is better cut from acrylic. To
print it, run `python3 ../scripts/plates.py --with glass` in this model's
folder: it adds a plate of clear PETG (or use clear PLA). Solid infill, and
slow it down in the slicer. You will see less through it than through
acrylic.

### Other printers, and fewer plates

`plates.py`, in the repository's `scripts/`, lays the plates out and writes the project. It reads the
bed and the presets of any printer from the installed Bambu Studio, so the
same parts can be laid out for another machine, and with `--mixed` the
filaments share plates, for a printer that changes filament by itself:

```sh
cd steam-engine-reversing-horizontal-cutaway
python3 ../scripts/plates.py --printers             # the printers Bambu Studio knows, and their beds
python3 ../scripts/plates.py --printer H3C          # one filament per plate, on a 330 x 320 mm bed
python3 ../scripts/plates.py --printer H3C --mixed  # fewest plates
```

What Bambu Studio estimates for this engine, fit test included. The first A1
row is from the project in `print/`, and the P3C and H3C rows from the
commands above (`--printer P3C` for the P3C). The row for an A1 with an AMS is older, from before
the bigger flywheel and the base's corner lugs. It cannot be remade: with its
lugs the base needs the whole plate, and a plate that filaments share keeps a
corner for the prime tower, so `--mixed` stops there on an A1.

| Printer | Plates | Time | Plastic |
|---|---|---|---|
| A1, one filament per plate | 8 | 10:47 | 256 g |
| A1 with an AMS, filaments sharing (older) | 4 | 21:01 | 372 g |
| P3C, one filament per plate | 8 | 8:12 | 248 g |
| P3C, filaments sharing | 4 | 8:42 | 271 g |
| H3C, one filament per plate | 7 | 8:08 | 248 g |
| H3C, filaments sharing | 3 | 8:47 | 272 g |

When that row was made, the A1 with one filament per plate took 8:54 and
223 g: an AMS more than doubled the time and purged 150 g, which is why the
project keeps to one filament per plate. Going by their profiles in Bambu
Studio, the P3C and H3C carry a rack of hotends (seven and nine) and change
those instead, so sharing costs them about half an hour to 40 minutes and
about 24 g, and saves four plate changes. A plate that holds several filaments
needs a prime tower, and the slicer then wants one layer height across the
plate, so the cylinder, the barb and the thread test, which are in 0.12 mm
layers, still get a plate of their own.

Every project is checked before it is written: the layout is redrawn from
the finished file and tested for parts off the bed or closer than 4 mm, and
Bambu Studio slices every plate. `build.sh` remakes the projects in `print/`
whenever a part has changed.

### How each part lies

| Part | On the bed | Height |
|---|---|---|
| `base` | upside down, top face on the plate | 30 |
| `cylinder` | on its back, cut face up; support from the bed under the inlet boss | 19 |
| `frame` | front face down; flange and lever boss upward | 16.5 |
| `pedestal_front` | on the back face, bearing pocket down, boss upward | 14 |
| `pedestal_rear` | on the back face, bearing pocket upward | 5.5 |
| `legs` (one arched piece) | on its front face; no supports | 19 |
| `flywheel` | back face down, shaft upward; no supports (the nuts version: PETG-topped support in its pockets) | 34.9 |
| `flywheel_tyre` | flat, lip down; the belt groove needs no support | 15.5 |
| `pto_pulley` (optional) | on either end | 6.4 |
| `conrod` | front face down, wrist pin upward | 16.4 |
| `crank_web`, `return_crank` | back face down, pin upward | 11–12 |
| `crosshead` | on its crank end, rod socket upward | 22 |
| `piston` | on its head end, rod socket upward | 11 |
| `gland_piston` | on an end face | 3.4 |
| `gland_valve` | on the end of its neck, spigot upward | 11.9 |
| `valve` | on its back, the step for the spindle upward | 11.6 |
| `valve_driver` | flat | 9 |
| `valve_knuckle` | block down, pin upward | 17.7 |
| `link`, `radius_rod`, `lifting_arm` | back face down, pins upward | 7–12 |
| `die_block` | flange down | 3.2 |
| `bracket` | plate down, posts upward | 25.6 |
| `weigh_shaft` | arm down, shaft upward | 32.8 |
| `lever` | back face down, the small cone upward | 3.9 |
| `ecc_rod`, `lifting_link` | flat | 3 |
| `reach_rod` | back face down, its two bosses upward | 6.7 |
| `barb` | on its side, on a flat of the hexagon, PETG supports under it | 10 |
| `thread_test` | flat | 6 |
| `fit_test_pins`, `fit_test_bearings` | plate down | 12, 14.2 |
| `fit_test_link` | flat | 3 |
| `fit_test_bore` | on its back, cut face up, as the cylinder is | 17 |

## 4. Before assembly

- Clear any stringing from the eyes and slots. Do not ream them unless the
  fit test said so.
- Run each screw once into its own hole, then take it out. That forms the
  thread while the part is easy to hold.
- Try each link on its boss. It must turn under its own weight.

## 5. Assembly

Left and right, front and back are as you face the engine with the cylinder
on the left.

### Cylinder

1. Screw the **legs**, one arched piece, under the cylinder with four
   **M3 × 10**, from below, up through the top of the arch. Their front face
   goes flush with the cut face.
2. Wrap a turn of PTFE tape round the **barb**'s thread and screw it into
   the boss on the left end of the cylinder, by hand and then an eighth of a
   turn with a 10 mm spanner: the threads are plastic.
3. Lay the **valve** on the port face, hollow side down, with the step for
   the spindle toward you.
4. Press the **driver** block onto the 3 mm spindle, 1.5 mm from one end.
   From inside the chest, feed the long end of the spindle out through the
   hole in the right-hand wall, then lay the spindle onto the valve's step
   with the driver in the valve's notch. The valve must stay loose: lift it
   a little with a fingernail and it should drop back onto the port face.
5. Slide the **valve rod gland** over the spindle from outside, neck outward,
   and press it into the chest wall, flat side toward you. The spindle must
   slide in it freely; if it does not, run a 3.2 mm (1/8 in) drill through the
   gland.
6. Push the **piston** into the bore at the far left end, where the lips are
   eased for it: flat side toward you, the hole for the rod to the right. It
   goes in nowhere else: do not force it past the thin lips, which seal it.
   Then slide it a little to the right, where the bore wraps round it and
   holds it in.
7. Put the **piston rod gland** into its seat in the right-hand end of the
   cylinder, flat side toward you.

### Frame and piston rod

8. Screw the **frame**'s flange to the right-hand end of the cylinder with two
   **M3 × 12**. They sit behind the guide bars. The flange holds the gland in.
9. Push the 4 mm rod through the notch in the flange, the gland and the
   cylinder end, and press it into the piston until it bottoms in the
   piston's socket. The piston backs against the left end of the bore while
   you push.
10. Hook the **crosshead** over the upper guide bar in the gap where the lower
    bar stops, long end toward the cylinder, and slide it left onto both bars.
    Press it onto the rod until the rod bottoms in its socket.

### Base, flywheel and pedestals

11. Press the **687 bearing** into the back of the front pedestal and the
    **624 bearing** into the front of the rear pedestal. The 624 stands
    0.8 mm proud; that is intended. To get a bearing out again, push it
    from the other side with a drill shank through the hole behind it: 8 mm
    (5/16 in) for the 687, 5 mm (7/32 in) for the 624. That way the shank
    pushes only on the inner ring.
12. Peel the paper off a strip of 24 **wheel weights** and wrap it round
    the channel in the flywheel's rim, sticky side down, one segment on
    each flat; start with an end against a spoke's line and press each
    segment down as you go. The ends meet with a gap of a millimetre or
    two, which is intended. (For nuts, push the eighteen **M6 nuts** into
    their pockets.) Then slide the **tyre** on from the shaft side, plain
    edge first, until its lip meets the rim. Press the 15 mm **tail pin** into the hole in the back
    of the hub until it stops.
13. Stand the **front pedestal** on the base over the front pair of holes,
    its round boss facing forward. Put two **M3 × 12**, each with a washer,
    up through the base into it, and leave them a little loose. Pass the
    flywheel's shaft through its bearing from behind and press it home onto
    the three ribs. Slide the **rear pedestal** along the top of the base
    from behind, so its bearing goes over the tail pin, until its holes are
    over the rear pair. Put in two **M3 × 12** with washers the same way,
    also loose. Ease it back a hair so the bearing does not press on the
    hub, and spin the wheel: it should turn freely for a long time. Now
    tighten all four pedestal screws. The shaft has lined up both pedestals,
    and they stay that way.
14. Stand the cylinder and frame on the base about 12 mm in front of their
    place, so that the ring at the end of the frame is just in front of the
    end of the flywheel's shaft. Slide them straight back: the ring goes over
    the shaft and onto the front pedestal's boss, until the frame meets the
    arm that reaches out behind it from the pedestal. The end of the boss is
    then level with the front of the ring, and the four feet are over their
    holes. The ring is closed: it cannot be lowered onto the boss from
    above. Fix the feet from below with four **M3 × 8** and washers. Then
    screw the frame to the pedestal's arm with an **M3 × 10** and a washer,
    from the front, through the hole in the frame a little left of the ring.
    That screw is what stops the frame flexing.

### Crank and connecting rod

15. Push the **crank web** onto the flats of the shaft, crank pin forward, and
    fix it with the **countersunk M3 × 10**.
16. Put the **connecting rod**'s long pin through the crosshead from the front
    and its other end over the crank pin. Fit **M3 × 16** and a washer into
    the back of the pin. It slides down the middle of the pin and cuts its
    thread in the rod's eye behind it: turn it in until the washer meets the
    pin's end, then stop. An M3 tap run into the eye first makes it easier.
17. Push the **return crank** onto the flats at the end of the crank pin, its
    arm pointing back toward the shaft so that its pin ends up close to the
    shaft's centre. Fix it with **M3 × 8** and a washer. This also keeps the
    connecting rod on.

Turn the wheel. The piston should travel the bore and stop 2.5 mm short of
each end.

### Valve gear

18. Slide the **valve knuckle** onto the free end of the spindle, pin toward
    you and screw hole on top, its outer face level with the end of the
    spindle. The middle of the driver and the middle of the knuckle's pin are
    then 55 mm apart. Nip it there with an **M3 × 6** in the top.
19. Pass the **weigh shaft** through the hole in the frame from behind, its
    arm pointing up. From the front, slide the **lifting arm** onto its flats,
    hub toward you, arm pointing left.
20. Put the **radius rod** on the knuckle's pin: **M3 × 8** and a washer.
21. Hang the **lifting link** between the pin on the lifting arm and the pin
    in the middle of the radius rod: **M3 × 6** and a washer on each.
22. Drop the **die block** into the slot of the **expansion link** from the
    front, flange toward you, at one end of the slot, clear of the bar across
    the middle (the trunnion pad). The flange sits down in the step round the
    slot. Holding it there, put the link in front of the radius rod so the
    rod's 5 mm pin goes through the die from behind. With the die still at the
    end of the slot, fit an **M3 × 6** and a washer into the end of the pin,
    from the front. Turn it in until the washer meets the pin's end, then stop:
    the die must slide and turn freely. Slide the die along under the pad and
    back: the screw head passes through the tunnel under it.
23. Fit the **eccentric rod** between the link's lower pin (**M3 × 6**,
    washer) and the return crank's pin (**M3 × 8**, washer).
24. Place the **motion bracket** over the pin on the link's round pad and the
    end of the weigh shaft, with its two posts against the frame. Fix it with
    two **M3 × 30**. Then fit **M3 × 6** and a washer in the link's pin and
    **M3 × 12** and a washer in the end of the weigh shaft. Each sits down in
    a round recess in the bracket's face.

### Reversing lever

25. From above, lower the **lever** into the gap between the frame and the
    flywheel, behind the boss on the back of the frame, its small cone
    toward the frame. Push its eye forward onto the boss and swing it until
    its cone drops into one of the three holes in the frame. Then fix it
    from behind with **M3 × 8** and a washer. Turn the flywheel until a gap
    between spokes lets the hex key through.
26. Lower the **reach rod** from above into the gap between the lever and
    the flywheel, its two bosses toward the front, and push the bosses
    forward through the eyes of the lever and of the weigh shaft's arm.
    From the front, fit **M3 × 6** and a washer into each boss.
27. Wipe a thin film of silicone grease onto the cut face of the cylinder
    all round the bore, the passages and the chest, and onto the piston and
    the front and underside of the valve. Fix the **window** with four
    **M3 × 10**. Snug only: acrylic cracks. The grease should show as an
    unbroken wet line round every opening.
28. Optional: screw the base down to a wooden board, through the lug at
    each of its four corners, with four **#4 × ¾" flathead wood screws**.
    Drive them until the heads sit in their recesses, and no further. Do
    this last: once the engine is down, the screws under the base cannot be
    reached. If you will fit the governor or any endless belt, hang the belt
    first (sections 8 and 9): the rear pedestal comes out for it, and its
    screws are under the base too.

## 6. Setting the valve

1. Put the lever in the middle hole. Turn the wheel: the valve must stand
   still. If it creeps, the lever's cone is not sitting in its hole.
2. Look through the window. The valve should cover both steam ports equally.
   If it sits to one side, slacken the screw in the top of the knuckle, slide
   the spindle until it does, and tighten the screw again.
3. Move the lever to an end hole and turn the wheel by hand. Each port should
   open fully, and by the same amount, as the piston leaves that end.

## 7. Running

- A drop of thin oil on the piston rod, the valve spindle and the crosshead
  bars. Grease on the piston and the valve, from step 27. The printed pivots
  run dry.
- Lever in the hole furthest from the cylinder: the top of the wheel runs
  away from the cylinder. Lever in the hole nearest the cylinder: the other
  way. Middle hole: stop.
- Blow steadily through the tube and flick the wheel in the right direction.
  A few kilopascals is enough if the engine turns freely. A regulator set
  very low also works.
- If the engine walks about as it runs, screw its base to a wooden board
  through its corner lugs (end of section 5).
- Air only. PLA softens at about 60 °C and steam will ruin it.

### On a tyre inflator

A cordless tyre inflator is a pump built for
pressure, not volume: about 10 to 12 litres a minute, and up to 8 bar if
nothing stops it. The engine needs the opposite, so:

- **Set the inflator's automatic stop as low as it goes before you connect
  it, and never above 0.7 bar (10 psi).** While the engine runs the gauge
  will read about nothing, a few hundredths of a bar, and the pump will not
  stop on its own. If the engine stalls, pressure climbs to the setting and
  the pump stops. Without the setting it would go on until the window or the
  chest gave way.
- Join it to the tube with the tapered nozzle that comes with it, or with a
  tyre valve stem with its core taken out. Push the tube well onto the barb.
- All the pump's air has to go through the engine or leak, so the engine
  runs at one speed: whatever that flow gives. To slow it, put a T-piece in
  the tube with a small valve or a clamp on the side branch and let air
  spill. Pinching the tube does nothing but load the pump. The governor
  (section 9) does this for you.
- The engine only holds pressure against so small a pump if the gaps are
  close: the piston fit from section 2, grease, and a valve that is free to
  seat. If it hisses and will not turn, that is where to look.
- Keep to the pump's duty cycle (often five minutes on, five off).

If it will not run: take the tube off and spin the wheel by hand. It should
coast for several turns. If it does not, find the tight joint (most often a
pivot screw driven so far that its washer pinches the link) and free it.

## 8. Driving something from the engine

The groove round the flywheel is a belt pulley. It takes a rubber band or a
round belt up to 2 mm thick; a 2 mm belt lies level with the rim, which
turns in its slot through the base with 5 mm to spare.

- An endless belt (a rubber band, an O-ring) goes on over the tail pin, so
  the rear pedestal has to be out of the way. If the engine is screwed to a
  board, first take out the four wood screws in its corner lugs and lift it
  off, so you can reach under the base. Take out the pedestal's two screws
  from under the base and slide it straight back along the top of the
  base. Hang the belt in the groove and slide the pedestal home over the
  tail pin again. Put its two screws back loosely, ease it back a hair so
  its bearing does not press on the hub, and spin the wheel: it should turn
  freely. Then tighten both screws. Nothing else comes apart. A belt that
  can be joined where it sits needs not even that: a model steam engine's
  spring belt hooks together, and a waxed thread can be tied.
- `pto_pulley.stl` is a 10 mm pulley with the same groove for the other end.
  Its bore is a press fit on a 2 mm shaft. For another shaft, change
  `motor_shaft_d` in `pto_pulley.solidcraft` and export it again. The belt
  runs on a 98 mm circle on the wheel and an 8 mm circle on the pulley: the
  pulley turns twelve times for each turn of the engine.
- Line the driven pulley up with the groove: 20 mm behind the centre line of
  the piston rod. Keep the belt just taut. Tension is friction, and the
  engine has little to spare.
- Stand the driven machine to the right of the wheel or above it, with its
  shaft at least 25 mm above the table. The bottom run of the belt leaves
  the wheel inside the base and comes out through the open end of the slot;
  lower than that, it drags on the table.

### Lighting an LED

A small permanent-magnet motor turned by the belt is a dynamo, and its
voltage follows its speed: turned at half its rated no-load speed it gives
about half its rated voltage. A red LED lights from about 1.8 V, a white
one from about 2.8 V.

- Pick the motor for volts per rpm. With the engine at 150 rpm the pulley
  turns at 1,800. A motor rated 6 V at 3,000 rpm (the kind sold for solar
  models and CD drives) gives over 3 V there. A 3 V toy motor that runs at
  10,000 rpm gives half a volt and will never light it.
- A motor that turns with no feel of steps between the fingers is what you
  want. A stepper motor gives plenty of volts, but its magnetic detents,
  multiplied twelve times by the belt, are more than this engine can turn.
- An LED conducts one way only. If it stays dark, swap its leads, or run
  the engine the other way.
- What there is to give: on 3 kPa the piston does about 60 mJ of work a
  turn, so about 0.2 W at 200 rpm before friction takes its share. An LED
  glowing at 2 mA needs 5 mW from the dynamo and perhaps 20 mW from the
  belt. That is within reach, and the engine will slow as it takes the
  load. These are estimates; nothing here has run yet.

## 9. The governor

A flyball governor that stands behind the engine, between the flywheel and
the cylinder, and is driven by a belt from the flywheel's groove. The faster
the engine runs, the further its two steel balls fly out, and as they rise a
lever lifts off the nozzle of a valve that the engine's air passes through,
letting some of it escape. Its stand screws to the back edge of the base,
into two bosses under the base's top. `docs/DESIGN.md` says how it was worked
out.

### What it needs

| Item | Qty | Where it goes |
|---|---|---|
| M3 × 6 button head screw | 7 | the arms on the cap (2), the links on the arms (2) and on the sleeve (2), the gear's clamp (1) |
| M3 × 12 button head screw | 4 | the ball clamps (2, no washer), the stand to the base (2) |
| M3 × 10 button head screw | 2 | the spill valve to the stand |
| M3 washer, 7 mm outside | 10 | under the six pivot screws, the two stand screws and the two valve screws |
| Stainless steel ball, 16 mm | 2 | the governor's balls |
| Metal rod Ø4 × 90 mm | 1 | the spindle |
| Metal rod Ø4 × 37 mm | 1 | the lay shaft; better a little long than short |
| Metal rod Ø4 × 14 mm | 1 | the valve lever's pivot |
| Spring belt, 2 mm, or round belt or O-ring up to 2 mm thick | 1 | from the flywheel to the governor. The path is 450–467 mm depending on the groove: join a spring belt at about 430 mm, cut a polyurethane belt to about 420 mm |
| Soft tube, 5–6 mm bore | 1 more length | from the valve to the engine; the pump's tube goes on the valve |
| Superglue | | the collar on the sleeve |
| PTFE tape | | a turn round each barb's thread, so that it seals |

### Printing it

`print/steam-engine-reversing-horizontal-cutaway-governor-A1.3mf` is its own
project, five plates, 4 h 38 min and 78 g. Four are one filament each. The
first holds the valve's two barbs, in brass-coloured PLA, and uses PETG as
well: the barbs print on their side, so they need support, and the layers of
support that touch them are PETG, which bonds poorly to PLA, so that the
support should break away. Load PETG in the slot the project calls Clear. The
changes of filament and the prime tower they need are about half of that
plate's 1 h 04 min.

| Plate | Parts |
|---|---|
| Barbs (brass-coloured PLA, PETG supports) | `gov_barb` ×2 |
| Dark grey | `gov_stand` |
| Light grey | `gov_arm` ×2, `gov_link` ×2, `gov_cap`, `gov_lever` |
| Red | `gov_pulley` |
| Brass (brass-coloured PLA) | `gov_gear`, `gov_pinion`, `gov_sleeve`, `gov_collar`, `gov_ball` ×2, `gov_ball_cap` ×2, `gov_valve` |

The settings of section 3 hold, the barbs' too. The ball clamps, both gears,
the barbs and the valve's body are printed solid (so that no air finds its way
through the infill), and the cap has a brim; the project has all of this. The arms, links,
ball clamps and barbs come in pairs from one STL each, printed twice. Screw a
barb into the engine's thread test (on the engine's plate 2): it should go
in by hand, without wobble. The test's socket is printed in 0.12 mm layers and
the valve body's in 0.20 mm, so this checks the barb's thread more than the
valve's. How each part lies:

| Part | On the bed | Height |
|---|---|---|
| `gov_stand` | on its side plate, everything else standing up from it | 56 |
| `gov_pulley` | largest groove down | 16.8 |
| `gov_pinion` | on the back of its teeth, hub up | 10.5 |
| `gov_gear` | on the back of its teeth, hub up | 16 |
| `gov_cap` | on its top face, tube up | 26 |
| `gov_sleeve` | upside down, on its top face, the spigot up | 24.6 |
| `gov_collar` | on its lower flange | 14.6 |
| `gov_arm`, `gov_link` | flat, pin up | 6.7 |
| `gov_ball`, `gov_ball_cap` | on its outer face, the ball's seat open at the top | 6 |
| `gov_lever` | flat, the face that closes the nozzle down | 8 |
| `gov_valve` | standing on its underside, the nozzle up | 35.5 |
| `gov_barb` | on its side, on a flat of the hexagon, PETG supports under it | 10 |

The pivots use the engine's fits, so the fit test covers them too. The rods
are pressed into 3.95 mm holes (the tall socket on the fit test's pins piece)
and turn or slide in 4.2 mm ones. The pins piece has three holes for the
turning rod, marked with one to three dots; two dots is the governor's size.
If another hole was best, set `gov_run_d` (or `gov_press_d` for the pressed
holes) in `fits.json`, as section 2 says, and build again.

### Putting it together

Cut the three rods and take the sharp edge off each end. Run each screw into its
hole once and out again, as for the engine.

1. **Lay shaft.** Push the 37 mm rod through the bearing block of the stand.
   Press the **pulley** onto its front end (the end toward the engine),
   smallest groove toward the block, until the rod is flush with the
   pulley's front face. Press the **pinion** onto the back end, teeth toward
   the spindle, until the rod is flush with its hub.
   The shaft should spin with a little end float. If it pinches, the rod was
   cut short: ease the pulley back a fraction.
2. **Gear and spindle.** Put the clamp screw loosely into the **gear**'s hub.
   Hold the gear in the gap between the stand's two arms, its flat back up.
   Push the 90 mm rod down through the upper bearing and the gear until it
   stands in the footstep. Lift the gear until its hub is 1 mm above the
   footstep (a folded card is about right), turn it so its teeth go in
   with the pinion's, and tighten the clamp onto the rod.
3. Turn the pulley by hand. The spindle must turn smoothly all the way round,
   with a little free play between the teeth at every point. If it binds,
   loosen the clamp and raise the gear a fraction; if the play is large,
   lower it.
4. **Sleeve.** Glue the **collar** onto the spigot under the sleeve, lower
   (flat-topped) flange away from the sleeve, pushed up against the
   sleeve's shoulder, and wipe off any glue that reaches the bore. When it
   has set, slide the sleeve down the spindle from the top, collar first,
   its two lugs toward front and back.
5. **Cap.** Press it onto the top of the spindle, tube down, until the rod is
   flush with its top.
6. **Arms.** Put each arm's eye on one of the cap's pins, its link pin facing
   away from the cap, and fit an M3 × 6 screw and washer. It must swing under
   its own weight and come to rest against the small stop below the pin.
7. **Links.** Put each link's eye on its arm's link pin and its own pin
   through the sleeve's lug on the same side, with an M3 × 6 screw and washer
   at each end.
8. **Balls.** Lay a clamp half (the one with the threaded hole) flat side up,
   set a steel ball in its seat and the arm's end in its groove, put the
   other half on top and screw through both and the arm with an M3 × 12, no
   washer. The ball should be held without rattling; if it is tight, the
   halves will not close, and a little sanding of the seats fixes that.
9. Lift one ball. The other should rise with it and the sleeve slide up the
   spindle; let go and everything should drop back to the stops. If it
   sticks, find the tight pivot.
10. **Valve.** Wrap a turn of PTFE tape round each **barb**'s thread and
    screw it into a socket under the valve's body, by hand and then an
    eighth of a turn with a 10 mm spanner: the threads are plastic. Blow through one with a finger over the other: the
    air should come out of the nozzle on top and nowhere else.
11. **Lever.** Put its knuckle between the body's two cheeks, the fork
    pointing away from the body, and press the 14 mm rod through cheek,
    knuckle and cheek until it is flush both sides. The lever should drop
    onto the nozzle under its own weight.
12. Hold the valve against the outside of the stand's side plate, the flange
    with the slot toward the back, and bring it in so that the fork's two pins
    go either side of the collar into its groove. Screw it on through the slot
    with two M3 × 10 and washers, loosely for now.

### Setting it up

1. Stand the governor behind the engine, its foot on the base's back edge
   behind the oblong well and its other foot on the table, and slide it
   until its two screw holes line up with the two holes in the base's top.
   Screw it down with two M3 × 12 and washers. That lines the pulley's middle
   groove up with the flywheel's, and holds it there.
2. The belt goes round the flywheel as in section 8. If the engine is
   screwed to a board, take it off the board first. Take out the rear
   pedestal's two screws from under the base, slide the pedestal straight
   back along the base, hang the belt in the groove and slide the pedestal
   home. Put its two screws back loosely, ease it back a hair so that its
   bearing does not press on the hub, spin the wheel, then tighten them. If
   the engine was on a board, screw it back down. Then take the belt round
   the governor's pulley, in the middle groove.
3. Keep the belt just taut enough not to slip. Its pull is most of what the
   governor costs the engine.
4. **Air.** Put the pump's tube on the valve's barb marked **I**, and a
   short tube from the barb marked **O** to the engine's barb, at the
   cylinder's far end. (Inside, both barbs meet the nozzle in one passage, so
   swapping them does no harm; the marks only keep the hoses tidy.)
5. **Valve.** With the balls at rest, slide the valve's body up until the
   lever sits on the nozzle and the arms just lift off their stops, then
   tighten the two screws. The governor's weight now holds the valve shut.
   Blow into the pump's tube: no air should leave the nozzle, and lifting a
   ball should let it out. A smear of silicone grease on the nozzle's rim
   helps it seal.

Then run the engine. Below about 98 rpm the balls stay down and the valve
stays shut; as the engine passes that, they lift and the valve opens, and on
the pump the engine should settle between about 98 and 112 rpm whatever it
is driving. To make it run faster, slide the valve's body further up; to
change the speed a lot, move the belt: the back (smallest) groove brings the
balls' range down to about 82–114 rpm, the front groove up to about
117–162 rpm. The belt then runs at a slight angle, which a round belt does
not mind. If the balls bob up and down instead of settling, the governor is
hunting; a quarter turn more on one arm's pivot screw adds a little friction,
which damps it. These speeds come from the sums, not from a running engine.
To check them, time the flywheel with a strobe: the raised line on the
front of one spoke, seen through the wheel, is there for that. Touch its top
with white paint or a paint pen. When the strobe's flash rate matches the
wheel, the line stands still. It also stands still at half the speed and at
a third, so start high and come down to the first rate that freezes it.
