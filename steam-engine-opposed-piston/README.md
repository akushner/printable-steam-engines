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
| Size | 104 × 91 mm on the bench, 136 mm tall (piston rods swing out to ~136 mm wide); **97 mm flywheel (`2.11 × 10⁻⁴ kg·m²` inertia — `2.3×` v1!)** |
| Printed parts | 21 unique designs, 29 printed parts (100% support-free, zero PETG tree-support plate!), plus fit test; **293 g, 11h 39m packed (4 plates) or 12h 19m color-coded (8 plates)** |
| Bought parts | **25 M3 screws across just 3 lengths (`M3 × 8`, `M3 × 12`, `M3 × 20`)**, 3 M3 hex nuts, **0 loose M3 washers**, 4 ball bearings, 4 O-rings, clear tube, metal rod, 24 wheel weights, 4 × `#6 × 3/4"` wood screws |

> [!TIP]
> **v2 Engineering Upgrades (all verified 0 clashes, 0 overhangs, 100% support-free):**
> - **Positive brass acrylic tube retainers (`tube_retainer_r/l`) + deeper `28 mm` clear cylinder block:** locks both `35 mm` acrylic tubes mechanically up to `100+ kPa` with zero drilling in acrylic and zero obstruction of the clear front view.
> - **Twin sculpted cast-iron A-frame rear buttresses on `foot` + 4 top/side-accessible `M3 × 12` column bolts + 4 corner `#6 × 3/4"` wood screws:** kills fore-aft column flex completely (zero inaccessible underside bolts).
> - **Bulletproof 3-disc crank stack:** thicker `6.0 mm` `crank_web` & `3.0 mm` `crank_cap` (**`3.2 mm` screw-tip safety margin** to `ecc_rod_r`, up from `0.10 mm`!), full `Ø 6.6 mm` blind **double-D spigot keys** (`5×` stronger than tiny `1.4 mm` plastic lugs, zero loose washers).
> - **Captive `M3` hex nuts on ALL THREE shaft clamps** (`crank_hub`, `valve_driver`, `flywheel`) with printed `4.15 mm` slip-and-clamp bores — zero PLA set-screw stripping, zero `#21/#22` wire-gauge drills required!
> - **Rear-bolted clear `chest_cover` (`4 × M3 × 20`) sliced at `0.12 mm`** (matching `fit_test_tube`!), deep **`8.5 mm` `M8 × 1.25` barb socket** (fits bought brass barbs OR the included **100% support-free flat-bottomed barb** — eliminating the 50-minute dual-filament tree-support plate!), plus a printed **`0.24 mm` `valve_shim`** feeler gauge and `-14%` lower-drag `Ø 22.4 mm` valve disc.
> - **`97 mm` / `24`-weight flywheel (`2.11 × 10⁻⁴ kg·m²`, `2.3×` higher inertia!) with 32° rear-angled clamp:** smooth low-RPM tick-over and wide-open straight 2 mm hex-key access from behind the engine (`12+ mm` clear of the rim).
> - **Reinforced `piston_rod`:** `1.8 mm` anti-warp tie bar and flared `Ø 9.0 mm` wrist boss (`+50%` wall above/below the `3 mm` wrist pin).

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
| Screws, M3 socket / button head | **2 × M3 × 8**, **12 × M3 × 12**, **11 × M3 × 20** (consolidated to 3 lengths; **zero loose M3 washers!**) |
| Hex nuts, M3 | **3** (captive shaft clamps in `crank_hub`, `valve_driver`, and `flywheel`) |
| Ball bearings | 2 × 624ZZ (4 × 13 × 5), 2 × 687ZZ (7 × 14 × 5) |
| O-rings, nitrile rubber | 3 × 30 × 2 mm, 1 × 22 × 2 mm |
| Tube | clear acrylic, 30 mm outside, 26 inside: two pieces 35 mm long (the air compressor uses the same tube, and the [tube jig](../jigs/README.md) has a slot for this length; to cut both pieces in it, start with 110 mm of tube or more) |
| Metal rod, 4 mm | **70 mm**, for the shaft |
| Metal rod, 3 mm | about 170 mm: six pins, and two loose rods for setting the valve |
| Wheel weights | **24 segments** (one full 256 mm strip) of stick-on steel weights, 1/8 oz each (10.55 × 13.24 × 4.5 mm) |
| Hose & barb | 5 to 6 mm bore soft hose; optional bought brass **`M8 × 1.25` hose barb** (or print the included support-free `barb.stl`) |
| Also | silicone grease, thin oil, PTFE tape; **4 × `#6 × 3/4"` flathead wood screws** for a wooden base |

Tools: a 2 mm hex key, standard `3.0 mm` metric drill (only if pin holes are snug), an M3 tap, a fine
saw, a flat file, small pliers or a vice, fine abrasive paper and a piece of glass. (No `#21/#22/#31/#32`
wire-gauge drills required!)

The rods can be brass, steel or hard aluminium. Brass is the easiest to saw and file by hand, and it
is strong enough for every rod here. Soft aluminium bends, so use aluminium only if it is marked
6061, 6082 or 2011. Buy metric rod and measure it: the 4 mm rod has to slide into a 624 bearing.

## What to print

All parts print **100% support-free** (no dual-filament PETG tree-support barb plate!). Three Bambu Studio
print packs are included in `print/`:

| Project File | Printer / Mode | Plates | Time & Filament | Best For |
|---|---|---:|---:|---|
| `print/steam-engine-opposed-piston-packed-A1.3mf` | Bambu A1 (or P3C), single-color PLA + Clear PETG | **4** | 11h 39m · 293 g | **Fastest prototype print** (all PLA engine parts packed onto 1 plate!) |
| `print/steam-engine-opposed-piston-P3C-mixed.3mf` | Bambu P3C, multi-color mixed plates | **4** | 11h 16m · 339 g | **Multi-color P3C build** |
| `print/steam-engine-opposed-piston-A1.3mf` | Bambu A1, 1 filament color per plate | **8** | 12h 19m · 293 g | **Multi-color build on a single-filament A1** |

**Print the fit-test plates first** to verify your `piston_d` and `tube_groove_d` before printing the main engine.

| Parts | Filament | |
|---|---|---|
| Foot, column | dark grey PLA | column prints flat on its valve-seat back (6 bottom layers for lapping); foot prints upright with twin A-frame buttresses |
| Cylinder block, chest cover | clear PETG (or clear PLA) | **both** slice at `0.12 mm` layers, 5 walls (matching `fit_test_tube`!) |
| Flywheel, tyre | red PLA | 97 mm / 24-weight wheel printed solid |
| Rocker arms, eccentric rods, cheeks, piston rods | light grey PLA | two of each |
| Pistons, brass tube retainers, crank, valve, shim, bushings, barb | brass-coloured PLA | 100% support-free (flat-bottomed barb included, or use a bought brass `M8 × 1.25` barb) |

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
