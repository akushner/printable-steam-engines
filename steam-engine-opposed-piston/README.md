# Opposed piston engine

![The opposed piston engine](snapshots/engine.png)

Two pistons face each other in one clear cylinder. Air let in between them pushes them apart, each
piston pushes the top of a tall rocker arm, and a rod from the middle of each arm turns the crank.
The two pistons always move in opposite ways, so their pushes on the frame cancel.

It is Elmer Verburg's "Opposed Piston Steam Engine", from the book *Steam and Stirling Engines You Can
Build* (edited by William C. Fitt), made one and a half times the size of his drawings so that it can
be printed. His engine is aluminium, with brass pistons, bearing and eccentrics, and needs no
castings. This one keeps his linkage exactly and changes what a printer and a few kPa of air need
changed. `docs/DESIGN.md` says what, and why.

![Running](snapshots/running.gif)

| | |
|---|---|
| Bore and stroke | 26 × 19.1 mm, two pistons |
| Swept volume | 20.3 cm³ a turn |
| Air | made for 3 to 10 kPa (half a psi to a psi and a half), about 0.2 litres a second |
| Size | 111 × 97 mm on the bench, 132 mm tall (the piston rods' ends swing out to about 136 mm wide when it runs); the flywheel is 76 mm across |
| Printed parts | 19 designs, 25 prints, and a fit test of 8 small pieces; 237 g and about 10½ hours in all |
| Bought parts | 19 M3 screws, 4 small ball bearings, 4 O-rings, a clear tube, metal rod, wheel weights |

Nothing has been printed or run yet. The design builds, its parts are checked for printing, and the
assembled engine turns through a whole turn on the computer with nothing touching. `docs/DESIGN.md`
ends with a list of what that does not prove.

## What is different from the book

- **The cylinder is a bought clear tube**, 26 mm inside, cut in two. Each half pushes into a printed
  block in the middle, where the air comes in. Nothing is drilled in the tube. You can watch the two
  pistons meet.
- **The valve is a disc**, turning on the back of the column inside a clear chest. The air presses it
  on its seat, so it seals better the harder it is pushed. The book's valve is two flats on the shaft,
  which a 4 mm rod has no room for.
- **The eccentrics are a crank with two ball bearings.** A printed eccentric in a printed strap would
  rub away most of the work.
- **The shaft runs in two ball bearings**, and the flywheel carries steel wheel weights in its rim.

## What to buy

| | |
|---|---|
| Screws, M3 button head | 2 × 6 mm, 1 × 10, 3 × 12, 5 × 16, 4 × 20, 4 × 30 |
| Washers, M3, 7 mm outside | 12 |
| Ball bearings | 2 × 624ZZ (4 × 13 × 5), 2 × 687ZZ (7 × 14 × 5) |
| O-rings, nitrile rubber | 3 × 30 × 2 mm, 1 × 22 × 2 mm |
| Tube | clear acrylic, 30 mm outside, 26 inside: two pieces 35 mm long (the air compressor uses the same tube, and the [tube jig](../jigs/README.md), not tried yet, has a slot for this length; to cut both pieces in it, start with 110 mm of tube or more) |
| Metal rod, 4 mm | 69 mm, for the shaft |
| Metal rod, 3 mm | about 170 mm: six pins, and two loose rods for setting the valve |
| Wheel weights | 18 segments of a strip of stick-on steel weights, 1/8 oz each: about 10.6 mm along the strip, 13.2 across and 4.5 thick (a strip of 24 measures 255 to 256 mm) |
| Hose | 5 to 6 mm bore, soft |
| Also | silicone grease, thin oil, PTFE tape; two #4 × ¾" flathead wood screws to fix it to a board |

Tools: a 2 mm hex key, number drills #21, #22, #31 and #32 with something to turn them by hand, an M3
tap, a caliper, a fine saw, a flat file and a needle file, a deburring tool, small pliers or a vice,
fine abrasive paper and a piece of glass.

The rods can be brass, steel or hard aluminium. Brass is the easiest to saw and file by hand, and it
is strong enough for every rod here. Soft aluminium bends, so use aluminium only if it is marked
6061, 6082 or 2011. Buy metric rod and measure it: the 4 mm rod has to slide into a 624 bearing.

## What to print

Open `print/steam-engine-opposed-piston-A1.3mf` in Bambu Studio. It has nine plates. Each is one
filament, except plate 1, the hose barb: it lies on its side on tree support whose top layers are
clear PETG, which bonds poorly to PLA, so that the support should break away. That needs both
filaments loaded. With only one, give the barb support in its own PLA: the settings are in
`docs/PRINT_AND_ASSEMBLY.md`, section 3. **Print the first four plates before the rest**: they are the
hose barb and the fit test.

| Parts | Filament | |
|---|---|---|
| Foot, column | dark grey PLA | the column with six solid bottom layers: it prints on its back, which is the valve's seat |
| Cylinder block, chest cover | clear PETG, or clear PLA (then print the fit test's clear coupon, plate 2, in it too) | 5 walls, so that they hold air; the block in 0.12 mm layers |
| Flywheel, tyre | red PLA | the wheel solid |
| Rocker arms, eccentric rods, cheeks, piston rods | light grey PLA | two of each |
| Pistons, crank, valve, bushings, barb | brass-coloured PLA (the barb on PETG support) | pistons, crank, valve disc and barb in 0.12 mm layers |

The STLs in `stl/` lie on the face they print on, if you would rather use another slicer.

## Building it

`docs/PRINT_AND_ASSEMBLY.md` has the fit test, the print settings, the drilling and tapping, the
order of assembly, how to set the valve, and what to look at if it will not run.

To give to someone building one, print `docs/BUILD_GUIDE.pdf`: 28 pages with a picture of every step,
the printed parts and the hardware, the fit test, and the valve setting drawn stage by stage. Print it
at 100 % (actual size), so that the gauges for the screws and the rods come out true.

## Changing it

The numbers are in `scripts/layout.py`: the linkage, the fits, the cylinder, the valve's timing. Each
part is a short function in one of the files beside it. `scripts/build.sh` makes every file again and
checks the result: the motion, each part's solid and its overhangs, and the print plates.
`scripts/render.sh` makes the pictures. After a change to the tube, also run `build.sh` and `render.sh`
in the repository's `jigs/scripts/`: the tube jig takes a slot from this model's tube.

The build guide is made in two steps, run in `scripts/`: `python3 guide_render.py` draws its pictures
from the assembly, and `python3 guide.py` lays out the pages and prints `docs/BUILD_GUIDE.pdf` with
Google Chrome (set `CHROME` to use another). Its steps and their words are in `guide_steps.py`. Run both
after a change to the model, or the guide will show the old engine.

To change a fit for your printer, don't edit the scripts. Write the sizes into a file called
`fits.json` in this folder, for example `{"piston_d": 25.95, "eye_d": 6.0}`, and run
`scripts/build.sh`. It says which values it took from the file, and stops if a name is wrong.

## Credit

The engine and its linkage are Elmer Verburg's design, published in *Steam and Stirling Engines You
Can Build*, edited by William C. Fitt, who also took its photographs. The book's drawings are not
reproduced here. The foot, column, rocker arms and rods follow his drawings, one and a half times the
size; the cylinder, the valve, the crank and the flywheel are new.
