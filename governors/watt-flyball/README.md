# Modular Watt Flyball Governor (`governors/watt-flyball/`)

A **100% support-free**, standalone **Watt Flyball Governor** engineered as a universal bolt-on accessory for **every engine in this repository** (`horizontal-cutaway-high-mounted-walschaerts`, `horizontal-cutaway-hackworth-radial`, `steam-engine-opposed-piston`, and `steam-engine-eccentric-piston`).

![Modular Watt Flyball Governor](snapshots/governor.png)

## Design Highlights

- **Drive Option #1 — Zero-Gear 90° Twisted `2 mm` PU Round Belt:**
  - Vertical `5 mm` brass spindle rides on **twin `685ZZ` (`5 × 11 × 5 mm`) ball bearings** (identical bearing & `5 mm` brass rod SKU as Options A & B!) with a graceful `45°` swan-neck cast-iron arch — **zero bevel gears, zero folded-card shimming, near-zero drag**.
  - Spindle weight rests directly on the lower `685ZZ` inner race via `gov_spacer.stl`.
  - **2-step horizontal spindle pulley (`Ø 28 mm` / `Ø 42 mm` pitch)** with captive `M3` nut clamp, paired with the included **`Ø 34 mm` clamp-on engine crankshaft PTO pulley (`gov_pto_pulley.stl`)**:
    - **Top groove (`Ø 28 mm`, ratio `1 : 1.21`):** governs **`106 – 152 RPM`** (low-pressure / breath-driven cutaway engines)
    - **Bottom groove (`Ø 42 mm`, ratio `1 : 0.81`):** governs **`159 – 227 RPM`** (compressor-driven & fast opposed-piston engines)
- **Valve Option A — Clear-Window Balanced Rotary Barrel Throttle:**
  - Replaces the old v2 blow-open spill nozzle (which blew open at `0.4 psi` and choked airflow `3.4×` below port area!) with a **100% pressure-balanced cylindrical brass rotary barrel** (`Ø 6.0 mm` L-channel = `28.3 mm²` full-flow bore → **zero choke, zero blow-open torque from `3 kPa` breath to `100 kPa` shop air!**).
  - **Front cutaway clear acrylic window (`24 × 24 × 2 mm` plain square + `0.6 mm` TPU gasket + positive-stop cast-iron bezel)** faces **straight toward the viewer (`-Y`)** — kids watch the brass L-channel rotate live and throttle the air stream right beside the cutaway cylinder with **no mirror needed!**
  - Built-in **`M3 × 12` adjustable idle-stop screw** under the rear red throttle crank arm lets you dial in minimum governed speed in seconds.
  - Deep **`8.5 mm` `M8 × 1.25` inlet (bottom) & outlet (left)** sockets take standard bought brass `M8 × 1.25` barbs or support-free printed barbs.
- **Universal Dual-Mode Mount:**
  - **Direct Engine Mount (Option A & Option B):** bolt `gov_bridge.stl` (`2 × M3 × 12`) onto the standardized `GOV_MOUNT` rear deck bosses (`28 mm` apart at `ZB = 30`) on Option A or Option B's `base.stl`.
  - **Standalone Board Mount (any engine):** skip `gov_bridge` and bolt `gov_stand`'s slotted `#6` wood-screw feet directly to your wooden display board beside *any* engine (slide `±4 mm` in the slots to tension the `2 mm` PU belt!).
- **True 2-Pronged Straddle Yoke & Dead-Flat Square Brass Spool (Zero Superglue, Zero Camming Wedge!):**
  - `gov_sleeve` prints upside-down with a **90° dead-flat square upper groove shoulder** and an integral `M10 × 1.5` bottom stub; the matching **`gov_sleeve_collar` (14 mm hex brass nut)** threads snugly up against a crisp positive stop shoulder to form a true square-walled `4.6 mm` spool groove — **zero 45° wedge, zero superglue!**
  - `gov_lever` (back prong) and `gov_yoke_front` (front prong, keyed with a double-D boss + `1 × M3 × 12`) form a rigid **closed 2-pronged straddle yoke** capturing **both** front (`-Y`) and back (`+Y`) sides of the brass sleeve groove with opposing `Ø 4.0 mm` guide pins — mechanically impossible to slip or pop off, and permanently coupled in `assembly.solidcraft` via `joint.motion_link`!
  - Captive `M3` hex nuts in `gov_cap`, `gov_pulley`, and `gov_pto_pulley`, plus integral `0.4 mm` proud stepped pivot bosses (zero loose M3 washers!).

## Views

| Front elevation | Rear linkage & idle-stop screw |
|---|---|
| ![Front](snapshots/front.png) | ![Rear](snapshots/rear.png) |

| Clear-window balanced rotary barrel valve | Live governing animation |
|---|---|
| ![Valve close-up](snapshots/valve.png) | ![Governing animation](snapshots/governing.gif) |

## Hardware & Bill of Materials

- **Brass rod (`5 mm` — same SKU as Options A & B crankshaft):**
  - `1 × 164 mm` (vertical governor spindle)
  - *(Optional)* Cut a `60 mm` piece of `5 mm` brass rod for the engine crankshaft (instead of `50 mm`) to clamp `gov_pto_pulley.stl` directly onto the rear tail behind `pedestal_rear`.
- **Bearings (same SKU as Options A & B):**
  - `2 × 685ZZ` ball bearings (`5 × 11 × 5 mm`)
- **Flyballs:**
  - `2 × 16 mm` stainless steel balls (`16.7 g` each)
- **Screws & nuts (same consolidated M3 hardware — zero loose washers!):**
  - `13 × M3 × 8` socket head cap screws
  - `14 × M3 × 12` socket head cap screws
  - `3 × M3` hex nuts (captive clamps in `gov_cap`, `gov_pulley`, and `gov_pto_pulley`)
  - `2 × #6 × 3/4"` flathead wood screws (for standalone wooden-board mounting)
- **Window, belt & barbs:**
  - `1 × 24 × 24 × 2 mm` plain square clear acrylic pane (straight cuts only, zero holes)
  - `2 mm` polyurethane round belt (heat-welded loop)
  - `2 × M8 × 1.25` brass hose barbs (or support-free printed barbs)

## Print Plates (`.3mf` Projects)

All three projects in `print/` are pre-sliced for Bambu Studio (`0` errors, `0` supports, `0` cantilevers):

| Project File | Printer / Mode | Plates | Time & Filament | Best For |
|---|---|---:|---:|---|
| `print/watt-flyball-governor-packed-A1.3mf` | Bambu A1 (or P3C), single-filament PLA, **no TPU** | **1** | 5h 18m · 119 g | **Entire governor on ONE single plate** (includes hand-cut window gasket template!) |
| `print/watt-flyball-governor-P3C-mixed.3mf` | Bambu P3C (256 × 256 mm), multi-color mixed | **3** | 5h 26m · 142 g | **Multi-color P3C build** (20 parts in 4 colors on Plate 2 + `0.12 mm` valve & threaded sleeve on Plate 3) |
| `print/watt-flyball-governor-A1.3mf` | Bambu A1, 1 filament color per plate | **5** | 6h 09m · 120 g | **Multi-color build on a single-filament A1** |

## Rebuilding

```bash
cd scripts
./build.sh      # regenerates all CAD parts, STLs, STEPs, assembly, and runs checks
./render.sh     # renders snapshots/*.png and governing.gif
```
