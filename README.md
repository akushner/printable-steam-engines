# Printable steam engines

Working models of steam engines that you can print at home, put together with
a few screws and run on air. Each one is cut open or has clear parts, so you can
watch the piston and the valve move while it runs. They are designed for a Bambu
Lab printer with the standard 0.4 mm nozzle, and every part fits a 256 mm plate.

## The models

| | |
|---|---|
| [![Reversing horizontal engine](steam-engine-reversing-horizontal-cutaway/snapshots/engine.png)](steam-engine-reversing-horizontal-cutaway/) | **[steam-engine-reversing-horizontal-cutaway](steam-engine-reversing-horizontal-cutaway/)**<br>A horizontal slide-valve engine with link-motion reversing gear: a lever runs it ahead, stops it, or runs it astern. 289 × 91 × 126 mm, 31 printed parts, 34 M3 screws, two small ball bearings and a strip of 24 stick-on steel wheel weights in a 100 mm flywheel. A lug at each corner of the base screws it to a board. Add-on: a flyball governor driven from the flywheel that holds the engine's speed by spilling air, a print project of its own. |
| [![Opposed piston engine](steam-engine-opposed-piston/snapshots/engine.png)](steam-engine-opposed-piston/) | **[steam-engine-opposed-piston](steam-engine-opposed-piston/)**<br>Two pistons facing each other in one clear cylinder, each working a tall rocker arm: a design published for home machinists, made one and a half times its size and changed to print. A disc valve in a clear chest, a crank on two ball bearings. 111 × 97 × 132 mm, 19 printed designs, 19 M3 screws, four small ball bearings and eighteen stick-on steel wheel weights in a 76 mm flywheel. Designed and checked on the computer; not yet built. |
| [![Air compressor](air-compressor/snapshots/compressor.png)](air-compressor/) | **[air-compressor](air-compressor/)**<br>A piston pump to run the engines on their own air: a 12 V gearmotor, a crank disc on its shaft, a piston in a clear acrylic tube, and reed valves cut in a printed TPU sheet. 17 cm³ a turn, at most 0.28 l/s at the motor's full speed, for the 3 to 10 kPa the engines run on. 92 × 128 × 156 mm, 20 printed designs, 21 M3 screws, two 623 bearings, two O-rings, eight 1/8 oz wheel weights. |

There is also a folder of [jigs](jigs/): printed tools for building the models. So far it holds one,
for cutting the clear tube that the air compressor and the opposed piston engine share.

## Printing one

You don't need to run any of the code. Each model has a `print/` folder with a
Bambu Studio project, its parts already laid out on plates, one filament
colour per plate (a few plates also use PETG, for supports):

1. Open the `.3mf` file in Bambu Studio (2.9 or later).
2. Choose your own filament for each colour.
3. **Print the fit test first**: the plates whose names begin "Fit test", at
   or near the start of the project. They are small coupons that carry the engine's
   fits, such as the piston in its cylinder. The model's
   `docs/PRINT_AND_ASSEMBLY.md` (for the air compressor, its `README.md`) says
   which plates they are and what else to print with them, how each fit should
   feel, and what to change if it doesn't.
4. Then print the other plates and follow the assembly steps in the same file.
   Every model also has `docs/BUILD_GUIDE.pdf`: the same build with a
   picture of every step, made to be printed on paper.

The STL of every part is in the model's `stl/` folder, already lying on the face
it should be printed on, if you would rather use another slicer.

## How the repository is laid out

| Path | What it holds |
|---|---|
| `steam-engine-…/`, `air-compressor/` | One folder for each model, named for what it is |
| `jigs/` | Printed tools for building the models, laid out like a model's folder, with a print project of their own |
| `lib/` | Python shared by the models: writing SolidCraft designs, drawing 2D outlines, bevel gears, the build guide's pictures and pages |
| `scripts/` | Tools shared by the models: checking the STLs, laying parts out on plates for Bambu Studio |

Inside a model's folder:

| Path | What it holds |
|---|---|
| `README.md` | What the model is and how big; for the air compressor, also how to print it and put it together |
| `docs/` | The build guide, a PDF with a picture of every step; for the engines, also how each was designed and why, and how to print it and put it together |
| `scripts/` | The generator: every part is a short Python function |
| `solidcraft/`, `step/`, `stl/` | The designs, written by the generator: SolidCraft files, STEP for any other CAD program, STL for printing |
| `print/` | Bambu Studio projects, ready to slice |
| `snapshots/` | Pictures and animations |

Nothing in the design folders is drawn by hand. Change a number in a model's
`scripts/`, run its `build.sh`, and every file is made again. The history of
this repository is meant to be read: each commit adds one piece of the first
engine, from the physics to the print files.

## Rebuilding

You need SolidCraft's command-line tool, `solidcraft-cli`, and Python 3 with no extra packages. Bambu Studio is needed
only to remake the print projects, and Google Chrome only to print a build guide.

```sh
cd steam-engine-reversing-horizontal-cutaway/scripts
./build.sh
```

Each model's README has the details.

## Licence

The models (designs, STLs, print projects, pictures and documents) are
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): print
them, change them, share them, but don't sell them. The code is MIT. See
`LICENSE`.

The engines are drawn from the principles of classic demonstration models,
not copied from any manufacturer's drawings, and this project is not
connected with any company that makes or sells such models. One of them, the
opposed piston engine, follows a design published for home machinists; its own
README names the designer and the book. Its linkage and the outlines of its
frame and arms follow the book; the book's drawings are not reproduced; its
cylinder, valve, crank and flywheel are new. The air compressor began as a
remake of a pump published on Printables; its README names the designer.
