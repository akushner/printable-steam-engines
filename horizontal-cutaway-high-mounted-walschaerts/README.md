# High-Mounted Walschaerts Horizontal Cutaway Steam Engine (Option A)

An educational, **100% support-free** 3D-printable horizontal cutaway reversing steam engine driven by compressed air (4–15 PSI). Designed as a clean-sheet mechanical redesign of the earlier low-mounted Eisco-style cutaway (`steam-engine-reversing-horizontal-cutaway`), specifically engineered for reliability, visual clarity, minimal hardware, and a fun weekend build for a 13-year-old with simple hand tools.

![Engine 3/4 view](snapshots/engine.png)

## Why This Redesign?

Every single mechanical compromise found in the earlier v2 low-mounted linkage was eliminated:

| Feature | Earlier v2 (Low-Mounted) | Option A (High-Mounted Walschaerts) |
|---|---|---|
| **Valve-gear moving parts** | 10 parts (6 cantilevered layers, 21.7 mm overhang) | **6 parts** (3 compact layers, `link` directly on frame, captive screwed `die_block`) |
| **Max radius-rod obliquity** | 36.9° (75% sideways binding force on 3 mm spindle) | **12.4°** (3.4× less side load + dedicated valve-rod guide lug) |
| **Die-block retention** | Rear/front flange + tunnel under trunnion pad | **Captive back-stepped brass `die_block`** locked onto `radius_rod` from front by `M3 × 8` (zero tunnel needed) |
| **Reversing lever & detent** | Behind flywheel + blind reach rod + fragile 30 mm vertical weigh shaft | **Direct front-mounted lever** on upper frame with deep `3.2 × 1.6 mm` positive detent (`1.2 mm` engagement) |
| **Frame rigidity & stand** | Single-point front tie; one-piece stand added in v2 | **Closed box-girder frame** bolted via front lap-joint to `cylinder`, top-down to `base`, and horizontally to `pedestal_front` + **one-piece swept arched stand (`legs`)** |
| **Crankshaft & bearings** | Vertically-printed PLA shaft + `687ZZ` + `624ZZ` | **Continuous 5 mm brass rod** + twin identical **`685ZZ`** bearings |
| **Pillow blocks & belt swap** | Bolted from underneath base (must unbolt engine from board) | **Sculpted top-bolted split-cap pillow blocks** — lift cap off and swap 2 mm PU belt in 10 s |
| **Modular 100 mm flywheel** | Integral printed shaft (hard to reuse) | **Clamp-on 5 mm hub** (captive M3 nut + set screw, 24 × 1/8 oz weights, 2 mm PU belt V-groove) — drops straight onto **Option B** too |
| **Cylinder bore & ports** | Head-end entry-lip leak slivers + supported inlet boss | **Bolt-on head cap** with unbroken 24 mm bore + vertical support-free `M8 × 1.25` socket + **1/16" port-face lintels** so valve legs never drop into ports |
| **Cutaway window** | 6-sided hand-cut & drilled acrylic (cracks easily) | **Plain uncut 56 × 65 × 2 mm acrylic rectangle** in a **positive-stop flush bezel** (2.4 mm pocket + hidden dogbone corner reliefs + controlled 33% TPU gasket squeeze) |
| **Fasteners & rods** | 7 M3 lengths + 22 loose washers + 3 mm & 4 mm rods + `#4` wood screws | **3 M3 lengths (`M3 × 8`, `M3 × 12`, `1 × M3 × 16` wrist-pin core)** + 3 M3 nuts + **0 loose washers** + 4 & 5 mm brass rods + `#6 × 3/4"` wood screws |
| **Bedplate & supports** | Base crammed 45° diagonal; PETG supports on cylinder & barb | **Base prints straight** (`240.3 × 100.3 mm` on Bambu A1) with recessed **embossed `WALSCHAERTS CUTAWAY` brass nameplate plaque**; **100% support-free across all 37 parts** |

## Views

| Front elevation | Valve gear close-up |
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

## Hardware & Bill of Materials

- **Brass rods (`≤ 5 mm` only — no 3 mm or 7 mm SKUs; cut marks built into `fit_gauge.stl`):**
  - `5 mm` brass rod: **1 piece × 50 mm** (continuous crankshaft)
  - `4 mm` brass rod: **1 piece × 75 mm** (piston rod) and **1 piece × 62 mm** (valve spindle)
- **Bearings (single SKU):**
  - `2 × 685ZZ` ball bearings (`5 × 11 × 5 mm`)
- **Screws & nuts (consolidated to 3 M3 lengths, zero loose M3 washers):**
  - `7 × M3 × 8` socket head cap screws
  - `34 × M3 × 12` socket head cap screws
  - `1 × M3 × 16` socket head cap screw (full-length steel core reinforcing the Ø 6 mm wrist pin)
  - `3 × M3` hex nuts (captive clamps in `flywheel`, `crank_web`, and `valve_knuckle`)
  - `4 × #6 × 3/4"` flathead wood screws (mounting base lugs to a wooden display board)
- **Flywheel weights:**
  - 1 strip of `24 × 1/8 oz` adhesive steel wheel weights (fits both Motion Pro `08-0552` `10.2 × 13.1 mm` and standard `10.55 × 13.24 × 4.5 mm` strips)
- **Window & air supply:**
  - `1 × 56 × 65 × 2 mm` plain rectangular clear acrylic pane (straight cuts only — zero holes, zero chamfered corners)
  - `1 × M8 × 1.25` brass hose barb (6 mm or 8 mm silicone hose), or use the included support-free printed `barb.stl`
- **Optional drive belt & modular governor:**
  - `2 mm` polyurethane round belt (heat-welded loop), running in the flywheel tyre's `90°` V-groove or from a `Ø 34 mm` clamp-on PTO pulley on a `60 mm` crankshaft tail
  - Rear bedplate deck includes **universal `M3` governor mounting bosses** (`28 mm` apart at `ZB = 30`) ready for the standalone [Watt Flyball Governor](../governors/watt-flyball/)!

## Fit Test, Engraved Gauge & Gasket-Cutting Templates

Print **Plate 1** first — it combines the engraved `fit_gauge.stl`, the two reusable hand-cut gasket templates (so you don't need TPU for a prototype build), and `piston.stl`.

| Engraved Fit & Measuring Gauge | Window Gasket Template | Head Gasket Template |
|---|---|---|
| ![Fit gauge](snapshots/fit_gauge.png) | ![Window gasket template](snapshots/window_gasket_template.png) | ![Head gasket template](snapshots/head_gasket_template.png) |

Every hole, boss, and slot on `fit_gauge.stl` (`108 × 60 × 8.5 mm`) is crisply debossed (`0.6 mm` deep) right on the top face so you never need a PDF on the workbench:

| Engraved Label | Size / Feature | What It Tests / Measures |
|---|---|---|
| `685ZZ` | Ø 11.12 mm pocket + Ø 8.2 mm push-out bore | `685ZZ` bearing press fit (`pedestal_front`, `pedestal_rear`) |
| `M8` | Full-depth `M8 × 1.25` helical thread | Brass or printed air-inlet hose barb thread (`cylinder_cap`) |
| `5C` | Ø 5.15 mm slip-and-clamp bore | `5 mm` brass crankshaft fit (`crank_web`, `flywheel`) |
| `4P` | Ø 3.92 mm tight press-fit socket | `4 mm` brass rod press fit (`piston`, `crosshead`) |
| `4C` | Ø 4.15 mm slip-and-clamp bore | `4 mm` brass rod clamp fit (`valve_knuckle`) |
| `4R` | Ø 4.30 mm running guide bore | `4 mm` brass rod sliding fit (`gland_piston`, `gland_valve`, `frame`) |
| `T` | Ø 2.60 mm self-tapping pilot | `M3` self-tapping screw bite in PLA/PETG |
| `C` | Ø 3.40 mm clearance bore | `M3` free-sliding pass-through hole |
| `EYE` | Ø 5.85 mm link eye bore | Link-to-boss running clearance (test against `PIN`) |
| `PIN` | Ø 5.50 mm proud stepped pivot boss | Integral stepped pivot boss (`0.35 mm` radial clearance in `EYE`) |
| `NUT` | Right-edge captive `M3` hex slot | Captive `M3` nut retention (`flywheel`, `crank_web`, `valve_knuckle`) |
| `M3x8`, `M3x12`, `M3x16`, `#6x3/4` | Lay-in screw recesses | Drop any screw into the matching slot to verify its length |
| `RODS` (`50`, `62`, `75`) | Back-edge cut-length trough | Exact cut marks for `50 mm` (`5 mm` crank), `62 mm` (`4 mm` valve spindle), and `75 mm` (`4 mm` piston rod) |

- **`window_gasket_template.stl`** (`2.0 mm` thick, `56 × 65 mm` outer): trace the perimeter on sheet rubber, cardstock, or craft foam, then run an Exacto blade through the 4 interrupted `1.0 mm` inner guide slots (held together by four `4 mm` bridges) and snip the 4 corner tabs.
- **`head_gasket_template.stl`** (`2.0 mm` thick, `18.4 × 72.5 mm` outer): trace the perimeter and mark/punch all `5 × Ø 3.4 mm` bolt holes plus the `Ø 5.8 mm` `INLET` port using a craft/leather hole punch.

## Print Plates (`.3mf` Projects)

All three projects in `print/` are pre-sliced for Bambu Studio (`0` errors, `0` supports, `0` floating regions):

| Project File | Printer / Mode | Plates | Time & Filament | Best For |
|---|---|---:|---:|---|
| `print/horizontal-cutaway-high-mounted-walschaerts-packed-A1.3mf` | Bambu A1 (or P3C), single-filament PLA, **no TPU** | **3** | 11h 39m · 329 g | **Fastest unattended prototype build** — Plate 1 = fit test + gasket templates + piston; Plates 2–3 = all 29 remaining engine parts jammed onto 2 beds |
| `print/horizontal-cutaway-high-mounted-walschaerts-P3C-mixed.3mf` | Bambu P3C (256 × 256 mm), multi-color mixed plates | **6** | 11h 07m · 352 g | **Minimal-plate multi-color P3C build** — packs 25 engine parts in 5 colors onto a single 0.2 mm bed (Plate 5) + 1 fine 0.12 mm bed (Plate 6); skip Plate 1 if hand-cutting gaskets |
| `print/horizontal-cutaway-high-mounted-walschaerts-A1.3mf` | Bambu A1, 1 filament color per plate | **9** | 12h 50m · 331 g | **Multi-color build on a single-filament A1** (no AMS filament swaps — each plate is one color/material) |

## Exploring the Assembly in SolidCraft

Open `solidcraft/assembly.solidcraft`:
- **Configurations** (`Ahead (locked)` active by default, plus `Mid (locked)`, `Astern (locked)`, and `Free lever`): keeps the reversing lever locked in its detent when you drag the flywheel by hand so it never flops around. Switch to `Mid (locked)` or `Astern (locked)` to spin the flywheel in Stop or Reverse, or `Free lever` to drag the lever directly.
- **Motion Studies** (`Running` listed first for a seamless 4-turn loop, plus `Ahead`, `Astern`, and `Reversing`): click Play in the Motion panel from any configuration — each study automatically configures the lever detent and plays smoothly.

## Rebuilding

```bash
cd scripts
./build.sh      # regenerates all CAD parts, STLs, STEPs, assembly, and runs checks
./render.sh     # renders snapshots/*.png and animations/*.gif
```
