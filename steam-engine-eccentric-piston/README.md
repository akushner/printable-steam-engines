# Eccentric-Piston Steam Engine (Robert S. Hedin, 2× Imperial)

![Eccentric-piston steam engine](snapshots/engine.png)

A working model of Robert S. Hedin's **"Unusual Steam Engine"** (*Steam and Stirling Engines You Can Build 1*, ed. William C. Fitt, 1980, pp. 6–10; based on Robert Scott Burn, *The Steam Engine*, London, 1854), scaled **2× in clean imperial fractions** on Victorian cast-iron stand legs with a flat PLA sub-base and engraved brass nameplate. It prints cleanly on a **Bambu Lab A1** with a **4-colour AMS Lite** (0.4 mm nozzle) using solid brass rod and press-fit miniature ball bearings, while keeping a direct path to machining every piece on an **imperial lathe, mill, and drill press**.

The piston is a `2.00"` disc that both rotates and oscillates inside a rectangular chamber (`2.00" × 3.12"`). Its `5 mm` brass axle is offset `0.500"` from the piston centre, rides in a slim `0.250"` wide, `5.00"` radius curved slot in the cylinder covers (front cover clear PETG or 2 mm Lucite acrylic so you can watch the mechanism), and is driven 1:1 by four identical cranks, solid `4 mm` brass crank pins, and ball-bearing parallelogram rods (`624ZZ`) and guide arms (`685ZZ`) with zero dead centres. An internal eccentric on the `5 mm` brass crankshaft drives a flat straight strap through the right frame plate into a hanging-link bell-crank lever and `1/2"` spool valve fed by the repo-standard screw-in `M8 × 1.25` air hose barb.

![Running](snapshots/running.gif)

Open `solidcraft/assembly.solidcraft` in SolidCraft and press **Play** on the **Running** motion study (or drag the flywheel directly) to watch the complete 1-DOF closed-loop mechanism turn continuously.

| | |
|---|---|
| Bore & stroke | `2.000"` dia × `1.500"` deep chamber, `±0.500"` (`1.000"` stroke) eccentric piston |
| Overall size | ~`4.25" × 9.38" × 10.88"` (`108 × 238 × 276 mm`) including Victorian stand, sub-base & `6.00"` flywheel |
| Flywheel | `6.000"` (`152.4 mm`) spoked two-part wheel + press-on tyre carrying **40 × 1/8 oz** stick-on steel wheel weights (**247 g**, `1.10×10⁻³ kg·m²`) on twin `685ZZ` bearings |
| Units | **Imperial base dimensions** (`unit: "in"` SolidCraft parameters); STEP/STL exports in mm |
| Printed parts | 33 watertight single-body STLs (all support-free except `barb`, which uses 30° tree support under its ridges); sliced cleanly in Bambu Studio 2.9.2 across 7 A1 plates (**943 g**, **30h12**, **0 warnings**) |
| Bearings | **8 × `685ZZ`** (`5 × 11 × 5 mm`) + **4 × `624ZZ`** (`4 × 13 × 5 mm`) from a standard `693/623/624/685/687/627` kit |
| FDM hardware | M3 & M4 cap/flat-head screws (8–20 mm), 3/4/5 mm brass rod, 40 × 1/8 oz wheel weights, 5–6 mm neoprene air hose |
| Metal path | `FITS=../fits-metal.json ./build.sh` restores `.001"–.002"` metal fits and imperial hardware bores; dimensioned imperial drawings in `docs/SHOP_DRAWINGS.pdf` |

## Views

| Front | Valve side | Cylinder close-up |
|---|---|---|
| ![Front](snapshots/front.png) | ![Valve side](snapshots/valve.png) | ![Cylinder](snapshots/cylinder.png) |

## Documentation

- **[docs/BUILD_GUIDE.pdf](docs/BUILD_GUIDE.pdf)** — 21-page illustrated US Letter build booklet with SolidCraft exploded step drawings, dimensioned part cards, 1:1 screw/rod cutting gauges, 1:1 Lucite cover template, and 2D blueprint showcase.
- **[docs/SHOP_DRAWINGS.pdf](docs/SHOP_DRAWINGS.pdf)** — 10-sheet third-angle American orthographic CAD shop drawings (imperial inches, hidden lines, center marks, Prussian-blue General Arrangement blueprint) for the lathe, mill, and drill press.
- **[docs/SOURCE.md](docs/SOURCE.md)** — full transcription of Hedin's 1980 article and drawings, plus resolved dimension notes.
- **[docs/DESIGN.md](docs/DESIGN.md)** — 2× imperial scaling rationale, bearing drivetrain, kinematics, axial Y-stack, and verified valve timing.
- **[docs/PRINT_AND_ASSEMBLY.md](docs/PRINT_AND_ASSEMBLY.md)** — Bambu Lab A1 print settings, full BOM, assembly steps, and imperial metal-shop machining notes.

## Rebuilding & Plates

Requires `solidcraft-cli` and standard-library Python 3 (plus Bambu Studio for `.3mf` plate generation):

```sh
cd scripts
./build.sh                           # rebuild all 92 parts, assembly, sweep, report & overhang checks
./build.sh piston                    # rebuild one part + assembly + verification
FITS=../fits-metal.json ./build.sh   # rebuild with tight imperial metal-machining fits
./make_plates.sh                     # pack & slice-verify Bambu Studio A1 .3mf plates (7 plates)
python3 shop_drawings.py             # regenerate docs/SHOP_DRAWINGS.pdf from SolidCraft
python3 guide_render.py && python3 guide.py   # re-render step pictures and docs/BUILD_GUIDE.pdf
python3 render_flyby.py              # render a 30 s looping HD H.264 fly-by video (snapshots/flyby.mp4)
```

`fits.json` (in this folder) overrides any parameter without editing the scripts. Print Plate 1 (`fit_test.stl`, `acrylic_jig.stl`, `barb.stl`) first to verify bearing press-fits, brass-rod bores, and the M8 × 1.25 hose barb on your printer.
