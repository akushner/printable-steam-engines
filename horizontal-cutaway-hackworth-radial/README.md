# Hackworth Radial Valve Gear Horizontal Cutaway Steam Engine (Option B)

An educational, **100% support-free** 3D-printable horizontal cutaway reversing steam engine using **John Wesley Hackworth's 1859 Radial Valve Gear**. Built as the sibling model to **Option A** (`horizontal-cutaway-high-mounted-walschaerts`) on the exact same modular cylinder, bedplate, split-cap pillow blocks, continuous 5 mm brass crankshaft, and 100 mm weighted flywheel — allowing a student to compare classic curved-link Walschaerts motion (Option A) side-by-side with ultra-minimal straight-slot Hackworth radial gear (Option B)!

![Engine 3/4 view](snapshots/engine.png)

## Why Hackworth Radial Gear?

Hackworth's 1859 radial gear is the cleanest, lowest-part-count, most visually intuitive reversing valve gear ever invented:
- **Only 5 valve-gear parts total** (`return_crank`, `ecc_rod`, tilting `guide`, captive brass `slide_block`, and straight horizontal `valve_rod`) — **ZERO** lifting link, **ZERO** lifting arm, **ZERO** weigh shaft, **ZERO** reach rod, and **ZERO** curved slot!
- **Instant visual "aha!" for a 13-year-old:** the eccentric pin rotates dead in-phase (`0°`) with the crank pin and drives the brass `slide_block` up and down inside the straight slotted `guide` (which **is** the red reversing lever itself!).
  - **Mid (`0°`, straight vertical):** the slide block bobs straight up and down → horizontal `valve_rod` stays still → **dead stop!**
  - **Ahead (`+24.5°`, tilted right):** upward bobbing pushes `valve_rod` right (`+90.2°` phase, `5.83 mm` stroke) → **runs forward!**
  - **Astern (`-24.5°`, tilted left):** upward bobbing pushes `valve_rod` left (`-90.4°` phase, `5.51 mm` stroke) → **reverses!**
- **10.7× less valve-spindle side load than v2:** the dead-straight `108 mm` horizontal `valve_rod` never tilts more than **`4.0°`** (vs `36.9°` in the earlier v2 low-mounted cutaway and `12.5°` in Option A).
- **100% unobstructed crosshead & connecting rod:** the Victorian cast-iron portal arch frame carries the Hackworth trunnion directly at its crown above the crankshaft (`P = (0, 109.5)`), leaving the entire crosshead, brass piston rod, red connecting rod, and horizontal valve rod wide open to watch!

| Feature | Earlier v2 (Low-Mounted) | Option A (High Walschaerts) | **Option B (Hackworth Radial)** |
|---|---|---|---|
| **Valve-gear parts** | 11 | 7 | **5** (zero lifting chain, zero curved slot!) |
| **Max valve-rod angle** | 36.9° (`0.75×` side thrust) | 12.5° (`0.22×`) | **`4.0°` (`0.07×` — 10.7× lower!)** |
| **Kinematic joints** | 20 | 14 | **11** (pure straight slider!) |
| **Reversing mechanism** | Hidden behind flywheel + reach rod + 30 mm vertical weigh shaft | Front lever + lifting arm + lifting link | **The straight guide IS the lever itself!** (`+24.5° / 0° / -24.5°` crown detent) |
| **Modular compatibility** | Standalone | Shares cylinder, flywheel, pillow blocks, crank web, glands, fit gauge | **100% shares 29 of 35 parts with Option A!** |
| **Supports required** | Cylinder & barb | **0% (100% support-free)** | **0% (100% support-free across all 35 parts)** |

## Views

| Front elevation | Hackworth radial valve gear close-up |
|---|---|
| ![Front](snapshots/front.png) | ![Valve gear](snapshots/valve_gear.png) |

| Cutaway cylinder & clamped bezel | Split-cap pillow block & modular flywheel |
|---|---|
| ![Cylinder](snapshots/cylinder.png) | ![Pillow block](snapshots/pillow_block.png) |

| Rear 3/4 view | Frame-to-cylinder lap joint & stand |
|---|---|
| ![Rear](snapshots/rear.png) | ![Frame joint](snapshots/frame_joint.png) |

| Continuous running loop | Reversing motion animation |
|---|---|
| ![Running animation](snapshots/running.gif) | ![Reversing animation](snapshots/reversing.gif) |

## Hardware & Bill of Materials (Shared with Option A!)

- **Brass rods (`≤ 5 mm` only — cut marks built into `fit_gauge.stl`):**
  - `5 mm` brass rod: **1 piece × 50 mm** (continuous crankshaft)
  - `4 mm` brass rod: **1 piece × 75 mm** (piston rod) and **1 piece × 62 mm** (valve spindle)
- **Bearings (single SKU):**
  - `2 × 685ZZ` ball bearings (`5 × 11 × 5 mm`)
- **Screws & nuts (3 M3 lengths):**
  - `3 × M3 × 8` button head screws
  - `35 × M3 × 12` button head screws
  - `1 × M3 × 16` button head screw (full-length steel core reinforcing the Ø 6 mm wrist pin)
  - `6 × M3` washers, 7 mm across (they hold the moving rods on: the screw heads are smaller than the eyes)
  - `3 × M3` hex nuts (captive clamps in `flywheel`, `crank_web`, and `valve_knuckle`)
  - `4 × #6 × 3/4"` flathead wood screws (mounting base lugs to a wooden display board)
- **Flywheel weights:**
  - 1 strip of `24 × 1/8 oz` adhesive steel wheel weights (fits both Motion Pro `08-0552` and standard `10.55 × 13.24 × 4.5 mm` strips)
- **Window & air supply:**
  - `1 × 56 × 65 × 2 mm` plain rectangular clear acrylic pane (straight cuts only — zero holes, zero corner cuts)
  - `1 × M8 × 1.25` brass hose barb (6 mm or 8 mm silicone hose), or use the included support-free printed `barb.stl`
- **Optional drive belt & modular governor:**
  - `2 mm` polyurethane round belt (heat-welded loop), running in the flywheel tyre's `90°` V-groove or from a `Ø 34 mm` clamp-on PTO pulley on a `60 mm` crankshaft tail
  - Rear bedplate deck includes **universal `M3` governor mounting bosses** (`28 mm` apart at `ZB = 30`) ready for the standalone [Watt Flyball Governor](../governors/watt-flyball/)!

## Fit Test, Engraved Gauge & Gasket-Cutting Templates

Plate 1 includes the **exact same engraved `fit_gauge.stl`** (`685ZZ`, `M8`, `5C`, `4P`, `4C`, `4R`, `T`, `C`, `EYE`, `PIN`, `NUT`, `M3x8`, `M3x12`, `M3x16`, `#6x3/4`, and `RODS 50/62/75` cut marks) plus the two reusable hand-cut gasket templates (`window_gasket_template.stl` with Exacto knife slots and `head_gasket_template.stl` with punch-guide holes) and `piston.stl`.

## Print Plates (`.3mf` Projects)

All three projects in `print/` are pre-sliced for Bambu Studio (`0` errors, `0` supports, `0` floating regions):

| Project File | Printer / Mode | Plates | Time & Filament | Best For |
|---|---|---:|---:|---|
| `print/horizontal-cutaway-hackworth-radial-packed-A1.3mf` | Bambu A1 (or P3C), single-filament PLA, **no TPU** | **3** | 11h 34m · 327 g | **Fastest unattended prototype build** — Plate 1 = fit test + gasket templates + piston; Plates 2–3 = all 27 remaining engine parts jammed onto 2 beds |
| `print/horizontal-cutaway-hackworth-radial-P3C-mixed.3mf` | Bambu P3C (256 × 256 mm), multi-color mixed plates | **6** | 11h 01m · 350 g | **Minimal-plate multi-color P3C build** — packs **23 engine parts in 5 colors onto Plate 5** + fine `0.12 mm` Plate 6 (`plaque`, `cylinder`, `cylinder_cap`); skip Plate 1 if hand-cutting gaskets |
| `print/horizontal-cutaway-hackworth-radial-A1.3mf` | Bambu A1, 1 filament color per plate | **9** | 12h 43m · 329 g | **Multi-color final build on a single-filament A1** (zero AMS swaps) |

## Exploring the Assembly in SolidCraft

Open `solidcraft/assembly.solidcraft`:
- **Configurations** (`Ahead (locked)` active by default, plus `Mid (locked)`, `Astern (locked)`, and `Free lever`): locks the tilting Hackworth guide cleanly in its detent so dragging the flywheel by hand spins the engine with `0.0000 mm` guide drift.
- **Motion Studies** (`Running` 4-turn seamless loop listed first, plus `Ahead`, `Astern`, and `Reversing`): click Play in the Motion panel from any configuration.

## Rebuilding

```bash
cd scripts
./build.sh      # regenerates all CAD parts, STLs, STEPs, assembly, and runs checks
./render.sh     # renders snapshots/*.png and animations/*.gif
```
