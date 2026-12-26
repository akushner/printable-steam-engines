# Sectioned horizontal steam engine with reversing gear *(Legacy v1/v2 Archive)*

> [!CAUTION]
> **ABANDON HOPE ALL YE WHO PRINT HERE — SUPERSEDED HISTORICAL ARCHIVE!**
>
> This directory preserves the earlier v1/v2 low-mounted Eisco-style cutaway engine **strictly for historical and educational reference** (showing real-world mechanical iteration and why certain design shortcuts fail in FDM). **Do not print this version for a new build.**
>
> It has been completely superseded by two clean-sheet, **100% support-free** redesigns that fix the `36.9°` radius-rod binding, `29%` valve-train backlash, fragile vertically-printed shafts, drilled acrylic window, under-base pillow blocks, and blow-open spill valve:
> - **[Option A — High-Mounted Walschaerts Cutaway](../horizontal-cutaway-high-mounted-walschaerts/)**: classic curved expansion link moved up onto the valve centerline (`≤ 12.5°` rod angle, 6-part linkage, direct front reversing lever).
> - **[Option B — Hackworth Radial Cutaway](../horizontal-cutaway-hackworth-radial/)**: ultra-clean 1859 straight-slot radial reversing gear (only 5 valve-gear parts, `≤ 4.0°` valve rod angle, 100% unobstructed crosshead & conrod).

A working, printable model of a horizontal slide-valve steam engine, cut open
along the cylinder so that the piston, the D valve and the steam passages can be
watched through a window. A hand lever shifts the valve gear between ahead,
stop and astern. It is inspired by the classic sectioned demonstration engines
that several educational suppliers sell, worked out again from first
principles at its own size, and every printed part fits a Bambu Lab A1.

![The engine](snapshots/engine.png)

![Running ahead, reversing, running astern](snapshots/reversing.gif)

![The whole engine running, governor and all](snapshots/running.gif)

| | |
|---|---|
| Overall size | 289 × 91 × 126 mm (over the hose barb, the flywheel, the lever and the base's corner lugs) |
| Base | 266 × 77 × 30 mm, one piece, printed on the plate's diagonal. A lug at each corner (280 × 91 over them) screws it to a wooden board |
| Bore × stroke | 24 × 34 mm |
| Valve | D slide valve, 2.2 mm ports, ±2.8 mm travel, no lap |
| Reversing | Link motion: return crank, expansion link, die block, lever with three detents |
| Flywheel | 100 mm, a whole strip of 24 stick-on steel wheel weights round the rim under a sleeve: 127 g (or eighteen M6 nuts: 101 g). It turns in a slot through the base |
| Power take-off | V groove round the flywheel for a belt up to 2 mm; a 10 mm pulley for the driven shaft, 12 : 1 |
| Crankshaft | runs in two ball bearings, a 687ZZ and a 624ZZ |
| Printed parts | 30 and the optional belt pulley. Only two need supports: the inlet barb (PETG-topped) and the cylinder, under its round inlet boss, from the bed only (the flywheel for nuts needs them too, in its pockets) |
| Hardware | 36 M3 screws, 22 washers, a strip of 24 stick-on wheel weights (or 18 M6 nuts), 2 bearings, a 4 mm and a 3 mm metal rod (brass, steel or hard aluminium), a 65 × 76 mm window; for a board, 4 #4 × ¾" flathead wood screws (#0 square drive for brass ones) |
| Runs on | Breath, or a tyre inflator with its stop set low. Never steam: the plastic softens at 60 °C |
| Add-on | A flyball governor, driven by a belt from the flywheel, that holds the speed by spilling air (below) |

## The governor

A Watt flyball governor stands behind the engine, between the flywheel and
the cylinder, and a belt from the flywheel's groove spins it. The faster the
engine runs, the further its two balls fly out, lifting a sleeve on the
spindle: from rest at about 98 rpm (engine) to fully out at about 136 rpm, on
the middle groove of its three-step pulley. The other two grooves move that
range down to 82–114 or up to 117–162 rpm.

The sleeve works a spill valve. The engine's air passes through the valve on
its way in, and when the balls rise, a lever lifts off a nozzle on top of it
and lets some of that air escape. On a tyre inflator, which pushes a fixed
flow, the sums say it holds the engine between about 98 and 112 rpm from no
load to the most the pump can turn, where on its own the engine would race to
several hundred.

![The governor](snapshots/governor.png)

![Speeding up and slowing down](snapshots/governor.gif)

It stands behind the engine, between the flywheel and the cylinder, and its
balls are two 16 mm stainless steel ones held in printed clamps. It is a
separate print project (`print/…-governor-A1.3mf`, five plates, about 4½ hours
and 78 g), or comes with the engine in `print/…-with-governor-A1.3mf` (eight
plates, 14 hours, 327 g). Its stand screws to the back edge of the base, which
has two bosses underneath for it; nothing else on the engine changes. How it was worked
out is in `docs/DESIGN.md`, and how to build it in `docs/PRINT_AND_ASSEMBLY.md`,
section 9.

To give to someone building one, print `docs/BUILD_GUIDE.pdf`: 30 pages with a
picture of every assembly step, the parts and hardware lists, the governor as an
optional section, and a full-size drilling template for the window. Print it at
100 % (actual size) so the template and the screw gauges come out true.

## Where things are

| Path | What it holds |
|---|---|
| `docs/DESIGN.md` | How the engine works and how it is laid out, why each choice was made, how it was checked |
| `docs/PRINT_AND_ASSEMBLY.md` | Parts list, print settings and orientation for the A1, assembly steps, setting the valve |
| `docs/BUILD_GUIDE.pdf` | The printable build guide: every step drawn, the parts and hardware, the window template at full size |
| `stl/` | One STL per printed part, already lying on its print face (`base.stl` is turned 45° to fit the plate) |
| `print/` | Bambu Studio projects, ready to slice: the engine on eight plates, the governor on five, and both together on eight, one filament to a plate (the barbs' plate also uses PETG, for their supports; the cylinder's inlet boss has support from the bed); and a drawing of each (`plates.py --printer` lays them out for other printers) |
| `step/` | STEP of every part and of the assembly, for any CAD program |
| `solidcraft/` | SolidCraft designs; `assembly.solidcraft` has the joints and five motion studies (open it and play "Running" on a loop to watch it all move) |
| `snapshots/` | Renders and animations |
| `scripts/` | The generator that all of the above comes from |

### The generator

| File | What it does |
|---|---|
| `kin.py` | Solves the mechanism: where every pin is at any crank angle and lever position |
| `layout.py` | The plan: datums, fits, the depth stack, and the sizes several parts share |
| `cylinder.py` | Cylinder block, window, the legs under it |
| `frame.py` | Base, bearing pedestals, frame |
| `piston_valve.py` | Piston, slide valve, glands, inlet barb |
| `crank.py` | Crosshead, connecting rod, crank, flywheel, belt pulley |
| `valve_gear.py` | The reversing link motion |
| `fit_test.py` | Coupons to try every fit before printing the engine |
| `gov_kin.py` | The governor's numbers: where its head's pins go, how high the balls fly at each speed, the drive, and the speed the spill valve holds on the pump |
| `governor.py` | The governor: stand, stepped pulley, bevel gears, spindle, arms, steel balls and their clamps, links, sleeve and collar, spill valve and lever |
| `assembly.py` | The assembly: joints, travel limits, motion studies |
| `verify.py` | Turns the assembly through every gear and checks it |
| `render.sh` | Pictures and animations |
| `hide.py` | Leaves the governor out of the engine's own pictures |
| `printing.py` | Filaments and slicer settings for the print projects |
| `generate.py` | Runs the modules above and writes a SolidCraft script for each part |
| `build.sh` | Builds every script into a design, a STEP file and an STL, then checks the assembly, every STL and every overhang, and remakes the print projects |
| `valve_svg.py` | Draws `docs/spill_valve.svg`, how the spill valve works, from the numbers in `gov_kin.py` |
| `guide_steps.py` | The build guide's steps: the words, the parts each step adds, and how far each is drawn pulled out |
| `guide_render.py` | Draws the guide's pictures from the assembly (the drawing itself is `lib/guide_pictures.py`) |
| `guide.py` | The guide's pages and their words; prints `docs/BUILD_GUIDE.pdf` (the page pieces are `lib/guide_pages.py`) |

The SolidCraft writer itself is shared by all the models and lives in
`../lib/`, with the bevel-gear outlines (`gears.py`).

## Rebuilding

Everything is generated; nothing is drawn by hand.

```sh
cd scripts
./build.sh            # all parts, the assembly, then the verification sweep (about three minutes)
./build.sh frame link # only those parts, then the assembly and the sweep
./build.sh --nuts     # a flywheel for eighteen M6 nuts instead of stick-on wheel weights
./build.sh --weights 10.55x13.24x4.5 --pitch 10.67   # another strip: segment round the rim x across x thick, and pitch
./render.sh           # pictures and animations into snapshots/
python3 ../../scripts/report.py ..        # volume and printed size of each part; fails on a split body or a leaky STL
python3 ../../scripts/overhangs.py ..     # each printed part, the way up it prints: fails on a roof or bridge not in overhangs_ok.txt
python3 ../../scripts/params_check.py ..  # changes every parameter in every design and checks the part still rebuilds
python3 ../../scripts/plates.py ..        # lays the parts out on plates: print/…-A1.3mf (--printer, --mixed for others)
python3 kin.py        # the valve-gear numbers on their own
python3 gov_kin.py    # the governor's: speed against the arms' angle, the belt, the speed it holds
python3 guide_render.py && python3 guide.py   # the build guide's pictures, then docs/BUILD_GUIDE.pdf
```

It needs `solidcraft-cli` on the `PATH` (the latest release; 0.57.0 was used; set `SOLIDCRAFT_CLI`
to use another) and Python 3 with no extra packages.
`ffmpeg` is used only for the `.mp4` copies of the animations, and Google
Chrome only to print the build guide (set `CHROME` to use another).
The print projects need Bambu Studio installed (2.9.2 was used; set
`BAMBU_STUDIO` to its executable if it is not in the usual place); without it
`build.sh` says so and leaves them alone.

`build.sh` ends by driving the assembly through a full turn at five lever
positions: ahead, stop, astern and the two halfway points. It compares the
crosshead and valve positions with `kin.py`, checks every pose for
interference with all the screws in place, and lists parts that pass within
0.45 mm of each other without being jointed. Before that it swings the
governor's arms from rest to their stop at eight turns of the engine, with
the lever ahead and astern, and checks the sleeve's rise and the valve
lever's turn against `gov_kin.py` and every pose for interference. The current design passes; the only close
pass it lists is the bevel gears' 0.1 mm of backlash.

## Fits for your printer and filament

Printers and filaments differ: a hole drawn 5.8 mm can come out 5.6 on one and 5.75 on another. So the
sizes that decide whether a part turns, slides or grips are the ones you can change without touching the
scripts, and the fit test tries the most sensitive ones at several sizes.

| Coupon | What to try | Parameter |
|---|---|---|
| link, four eyes marked one to four dots | each eye on the pins coupon's short boss | `eye_d`, every pivot in the engine and the governor |
| pins, three holes marked one to three dots | a 4 mm rod through each | `gov_run_d`, the governor's turning rods |
| bearings, three stubs marked one to three dots | the 687 over each | `shaft_grip_d`, the flywheel's grip on its bearing |
| bearings, the two pockets | the 687 and the 624 | `bearing_fit` |
| pins, the tall socket | the 4 mm rod pressed in | `gov_press_d` |
| pins, the short socket | the 3 mm rod pressed in | `rod3_press_d` |
| pins, the boss's hole; link, the plain hole | an M3 screw | `tap_d`, `clr_d` |

On every row of dots, two dots is the size the parts are drawn with, and each dot is 0.1 mm: one dot is
0.1 smaller, three dots 0.1 larger, four dots 0.2 larger. Pick the fewest dots that work. If that isn't two,
write the new size into a file called `fits.json` in this folder:

```json
{"eye_d": 5.9, "gov_run_d": 4.3}
```

Then make everything again and print the fit test once more. Its rows are centred on your sizes now, so two
dots should be the right one:

```sh
cd scripts
./build.sh                                     # every part, the checks, and the print projects in print/
python3 guide_render.py && python3 guide.py    # only if you want the build guide to match
```

`build.sh` prints the values it took from the file, and stops if the file names a parameter that doesn't
exist. Any parameter in the table under "Editing a part in SolidCraft" below can go in the file. To keep
one file for each filament, give `build.sh` the file to use: `FITS=../fits-pla-basic.json ./build.sh`. Build
every part when you change a fit, not only some of them: one size is used by many parts.

## Editing a part in SolidCraft

Each design that `build.sh` writes into `solidcraft/` carries its own
parameters, and its sketches and features are named for what they make (the
sketch of the feature `Bore` is `Bore sketch`). Open a part, change a
parameter, and the part rebuilds:

| Parameters | What they are |
|---|---|
| `pin_d`, `eye_d`, `tap_d`, `clr_d` | the fits: pivot boss, the eye on it, the hole a screw threads into, the hole it passes through |
| `frame_t`, `link_t`, `web_t`, `layer_gap`, `pad_room`, `bracket_step` | the thicknesses and gaps that stack up in depth |
| `y_…_front`, `y_…_back` | the faces of each layer, derived from the stack above |
| `piston_gap` | the piston's clearance in the bore and from the window |
| `bearing_fit` | how much larger each bearing pocket is than its bearing |
| `shaft_grip_d` | across the three ribs on the flywheel's shaft that grip the 687's inner ring |
| `spokes`, `spoke_t`, `hub_d`, `weights` | the flywheel: its spokes and the flats under its weights are each one feature and a pattern |
| `motor_shaft_d` | the shaft the belt pulley is pressed onto |
| `gov_run_d`, `gov_press_d` | holes for 4 mm rods: one they turn or slide in (the governor's), one they are pressed into (the piston rod in the piston and the crosshead, the flywheel's tail pin, and the governor's rods) |
| `rod3_press_d` | the hole a 3 mm rod is pressed into: the valve driver on its spindle |
| `gov_ball_d` | the governor's balls |

What follows a parameter: every thickness, pin length and hole depth, where each
feature starts, every round feature sized by a fit, and every pattern count.

What does not: the outlines. The shape of a link or of the cylinder section is
drawn from coordinates the generator worked out (most come from the valve-gear
solution), and stays as drawn.

Parameters live in each file separately. Changing `link_t` in one design
changes that part only; to change it for the whole engine, change it in
`scripts/layout.py` and rebuild.

## Status

The model is complete and checks out in CAD. Some parts have been printed and
tried: the flywheel's grip on its bearing (7.15 mm) is the size the fit test
chose. The other fits (0.3 mm on the pivots, 0.05–0.1 mm on the pressed rods)
are still standard allowances, not measured ones; see "Fits for your printer
and filament". `stl/fit_test_pins.stl`, `stl/fit_test_link.stl` and
`stl/fit_test_bearings.stl` carry every fit of the links and the bearings (and
of the nuts, if you build the flywheel for M6 nuts), and
`stl/fit_test_bore.stl` is a slice of the cylinder to try the piston in: print
those four, and the piston, first.
They are plate 1 of the project in `print/`.
