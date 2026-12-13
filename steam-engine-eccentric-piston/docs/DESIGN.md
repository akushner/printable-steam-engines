# Design: Eccentric-Piston Steam Engine (Robert S. Hedin, 2× Imperial)

A working CAD and printable model of Robert S. Hedin's **"Unusual Steam Engine"** (*Steam and Stirling Engines You Can Build 1*, ed. William C. Fitt, 1980, pp. 6–10; originally from Robert Scott Burn, *The Steam Engine*, London, 1854), faithfully reconstructed at **exact 2× imperial scale**.

Every base dimension is authored in **inches** (`unit: "in"` in SolidCraft) using clean imperial shop fractions so the exact same design prints cleanly on a **Bambu Lab A1** (0.4 mm nozzle) and can also be machined piece-by-piece on an **imperial lathe, mill, and drill press** (such as a 10" Seneca Falls Star lathe).

---

## Why 2× Imperial Scale

Hedin's original brass/steel engine (`1.00"` bore, `3.00"` flywheel) uses `2-56` screws threaded into the edges of `.125"` plates, `.060"` levers, `.084"` pivot pins, and a `.250"` spool valve — fine for watchmaker metalwork, but below a 0.4 mm FDM nozzle's comfortable structural minimum.

Doubling every linear dimension to **2× imperial** solves every FDM conflict while keeping **100% standard imperial stock sizes** (no oddball metric conversions):

| Feature | Hedin 1× | This model (2× Imperial) | Metric equivalent |
|---|---|---|---|
| Piston & cylinder bore | `1.00"` × `.75"` | **`2.00"` × `1.50"`** | 50.8 × 38.1 mm |
| Piston eccentricity `e` | `.25"` | **`0.500"` (`1/2"`)** | 12.7 mm |
| Rod / arm / slot radius `R` | `2.50"` | **`5.000"`** | 127.0 mm |
| Crank throw | `.375"` | **`0.750"` (`3/4"`)** | 19.05 mm |
| Frame side plates | `.125"` | **`0.250"` (`1/4"`)** | 6.35 mm |
| Crankshaft, piston axle & flywheel shaft | `.250"` / `.1875"` | **Solid `5 mm` brass rod in `685ZZ`** | 5.0 mm (11 mm OD bearing) |
| Crank pins (3 short + 1 long drive) | `.1875"` | **Solid `4 mm` brass rod in `624ZZ`** | 4.0 mm (13 mm OD bearing) |
| Cranks thickness (4× identical) | `.19"` | **`0.375"` (`3/8"`)** | 9.525 mm |
| Rods & arms thickness | `.125"` | **`5.0 mm` (`0.197"`)** | Exact width of `685ZZ`/`624ZZ` |
| Cover curved axle slot width | `.265"` | **`0.250"` (`1/4"`)** | 6.35 mm (slim seal on 5 mm rod) |
| Spacers thickness | `.030"` | **`0.0625"` (`1/16"`)** | 1.59 mm (inner-ring OD only) |
| Levers thickness | `.060"` | **`0.125"` (`1/8"`)** | 3.175 mm |
| Spool valve bore | `.250"` | **`0.500"` (`1/2"`)** | 12.7 mm |
| Eccentric offset | `.109"` (`7/64"`) | **`0.21875"` (`7/32"`)** | 5.56 mm |
| Flywheel OD | `3.00"` | **`6.000"`** | 152.4 mm |
| Victorian stand elevation | — | **`1.750"` (`1-3/4"`)** | 44.45 mm (`0.400"` flywheel clearance) |

### Hybrid hardware (FDM vs. Metal)
- **FDM build (defaults in `scripts/layout.py`):** replaces all printed shafts and crank pins with solid **5 mm brass shafts** running in **8 × `685ZZ` (`5 × 11 × 5 mm`)** shielded bearings (2 crankshaft bearings, 4 guide-arm ends, 2 twin flywheel pillow-block bearings) and solid **4 mm brass crank pins** running in **4 × `624ZZ` (`4 × 13 × 5 mm`)** bearings in the connecting rods — all 12 bearings come from a single standard `693/623/624/685/687/627` assortment kit. Uses **M3 and M4 cap & flat-head screws** (8–20 mm), **4 mm brass valve pivot pins**, **3 mm brass bearing dowels**, the repo-standard **M8 × 1.25 screw-in hose barb** (5–6 mm neoprene hose), and **40 × 1/8 oz stick-on steel wheel weights** (`5.0 oz` / `142 g`) in the two-part spoked flywheel + tyre (247 g total, `1.10×10⁻³ kg·m²`).
- **Metal build (`fits-metal.json`):** run `FITS=../fits-metal.json ./build.sh` to tighten clearances to `.001"–.002"`, switch fastener bores to `#6-32` / `#8-32` and `5/32"` / `1/8"` drill rod, and optionally substitute imperial `R188` (`1/4" × 1/2"`) bearings or plain bronze journals on `1/4"`/`1/2"` imperial drill rod. Full third-angle imperial shop drawings are in `docs/SHOP_DRAWINGS.pdf`.

---

## Mechanism & Kinematics (`scripts/kin.py`)

World coordinates are in inches relative to the baseplate top (`Z = 0`): `X` right (toward valve block), `Y` front-to-back (frame inner span `Y = 0.000..1.500`, midplane `Y_MID = 0.750"`), `Z` up.

### Eccentric piston & parallelogram drive
- Crankshaft centre `C = (0, 1.400")`. Crankshaft turns clockwise by `θ` from `+Z` toward `+X`.
- Four cranks (`0.750"` throw, front and back 90° apart, each 45° from piston eccentricity) and two `5.000"` connecting rods form two parallelograms with zero dead centres, locking piston rotation 1:1 to the crankshaft: `φ = θ + 45°`.
- Two `5.000"` guide arms pivoting on `C` and the `5.000"` radius curved slots in both cylinder covers hold the piston axle `A` on the arc `A = C + R·(sin α, cos α)`.
- The `2.000"` wide vertical walls of the chamber constrain the piston centre `Q = A + e·(sin φ, cos φ)` to `Q_x = 0`, giving:
  `α = asin(−e·sin φ / R) ∈ [−5.74°, +5.74°]`
  `Q_z ∈ [5.900", 6.900"]` (piston perimeter spans `4.900"..7.900"`, staying inside the `4.880"..8.000"` chamber with `≥ 0.020"` vertical clearance at all angles).

### Axial Y-stack (mirrored about `Y_MID = 0.750"`)
Every moving layer occupies its own isolated plane with inner-ring-only `1/16"` spacers (`Ø7.0 mm` for `685ZZ`, `Ø6.2 mm` for `624ZZ`) so nothing ever rubs a bearing outer race or shield:

| Layer | Thickness | Front Y | Back Y |
|---|---|---|---|
| Frame plates / Part A / Piston | `1.500"` | `0.000 .. 1.500` | *(centred)* |
| Eccentric (23) & flat Strap (22) | `0.600"` / `0.250"` | `0.625 .. 1.225` | *(inside frame)* |
| Cylinder covers (3) & Bearing outer flange (11) | `0.250"` | `-0.250 .. 0.000` | `1.500 .. 1.750` |
| Inner `5 mm` shaft spacers (`Ø7.0 mm`) | `0.0625"` | `-0.3125 .. -0.250` | `1.750 .. 1.8125` |
| Guide arms (9) + flush `685ZZ` bearings | `5.0 mm` | `-0.509 .. -0.3125` | `1.8125 .. 2.009` |
| Outer `5 mm` shaft spacers (`Ø7.0 mm`) | `0.0625"` | `-0.572 .. -0.509` | `2.009 .. 2.072` |
| Cranks (5)(6) — 4× identical (`M3 × 8` set screws) | `0.375"` | `-0.947 .. -0.572` | `2.072 .. 2.447` |
| Pin spacers (`Ø6.2 mm`) | `0.0625"` | `-1.009 .. -0.947` | `2.447 .. 2.509` |
| Connecting rods (8) + flush `624ZZ` bearings | `5.0 mm` | `-1.206 .. -1.009` | `2.509 .. 2.706` |
| Brass crankpin caps (3 short `4 mm` pins) | `0.125"` | `-1.331 .. -1.206` | `2.706 .. 2.831` |
| Coupling (12) (driven by `27 mm` long `4 mm` pin) | `1.500"` | — | `2.875 .. 4.375` |
| Arched flywheel bearing (13) + twin `685ZZ` | `1.040"` + `0.500"` | — | `4.410 .. 5.950` |
| Flywheel (14) hub + weighted rim & tyre | `0.250"` + `0.750"` | — | `5.975 .. 6.975` |

Both the `5 mm` brass crankshaft and `5 mm` brass piston axle cut to identical **`86 mm`** (`3.394"`) lengths; the `5 mm` brass flywheel shaft cuts to **`104 mm`** (`4.100"`).

### Valve gear & verified timing
- Eccentric (23) sits inside the frame on the crankshaft (`0.21875"` = `7/32"` throw, set at `ECC_LEAD = 190°` ahead of the front crank).
- Flat straight eccentric strap (22, `3.320"` centres) passes through the `0.375" × 3.000"` vertical slot in `frame_right` (`Z = 1.72"..2.71"` swept envelope inside `1.00"..4.00"` slot).
- Fulcrum link (20, `0.640"` centres) hangs from valve bracket (19) at `B = (2.430", 4.624")` (only `+0.004"` off nominal, dead centre in the `±0.060"` vertical slot) to the middle pivot of lever pair (21).
- Lever pair (21) amplifies the eccentric throw by `0.750 / 0.620 = 1.21×`, driving the spool valve vertically by **`0.459"`** (`−0.230"..+0.229"`, centred to `+0.00013"`):
  - **Upper cylinder port** (`Z = 7.080"`, drives down-stroke `θ = 315°..135°`): intake `335°–110°` (`140°`), closed `115°–125°` & `320°–330°`, exhaust `130°–315°` (`190°`).
  - **Lower cylinder port** (`Z = 6.080"`, drives up-stroke `θ = 135°..315°`): intake `170°–280°` (`115°`), closed `145°–165°` & `285°–300°`, exhaust `305°–140°` (`200°`).
  - **Simultaneous intake:** never (`[]`).

---

## Printability & Verification

- **33 printed STL parts** (all support-free except `barb`, which lies on a hex flat with 30° tree support under its ridges for lengthwise layer strength):
  - `frame_left`, `frame_right`, `part_a_top`, `part_a_bot`, `cover_front`, `cover_back`, `bearing_front`, `baseplate`, `stand_front`, `sub_base`, `plaque`, `rods`, `arms`, `levers`, `link`, `strap`, `spacers`, `pin_cover`, `acrylic_jig`, `fit_test`: all print flat with zero overhangs and broken exterior edges (mating faces stay dead flat).
  - `crank_shaft_front` (4× identical), `eccentric`, `flywheel_bearing` (45° internal cone above front `685ZZ` pocket), `steam_connection`, `bracket`, `coupling`: print with flat base down and bosses/sockets pointing up.
  - `valve_block`: prints top-cap down with the blind `0.500"` bore open upward; intake port is `5/16"` (`r = 3.97 mm`) so it bridges cleanly without supports.
  - `spool`: prints top-end down using two `45°` internal transitions (preserving the exact sharp metering corners at `0.240"` and `0.860"` from the top) -> zero overhangs.
  - `flywheel` & `tyre`: flywheel prints back-face down (hub up); tyre prints lip down -> zero overhangs.
- Verified with `scripts/verify.py`, `scripts/report.py`, `scripts/overhangs.py`, and Bambu Studio 2.9.2 (`scripts/make_plates.sh`):
  - **0 clashes** at every crank angle across all 92 assembly bodies (`0.0001 mm` max axle/piston error, `0.0002 mm` spool error).
  - **0 bad overhangs** across all 33 printed parts and **0 Bambu Studio slicer warnings** across all 7 A1 plates.
  - **Every printed part is a single solid body and every STL is watertight (`manifold = yes`).**
