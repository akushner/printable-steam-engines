# Print, Assembly & Metal-Machining Guide

This guide covers building the **2× Imperial Eccentric-Piston Steam Engine** first via **FDM on a Bambu Lab A1** (0.4 mm nozzle, 4-colour AMS Lite, M3/M4 screws, 3/4/5 mm brass rod, 12 press-fit ball bearings, and 40 × 1/8 oz wheel weights), followed by how to machine the exact same imperial design on an **American lathe, mill, and drill press**. See **[BUILD_GUIDE.pdf](BUILD_GUIDE.pdf)** for step-by-step illustrated assembly instructions and **[SHOP_DRAWINGS.pdf](SHOP_DRAWINGS.pdf)** for dimensioned third-angle imperial drawings.

---

## 1. Hardware & Materials (FDM Build)

| Item | Qty | Use |
|---|---|---|
| **`685ZZ` shielded ball bearings** (`5 × 11 × 5 mm`) | 8 | 2× crankshaft bearings, 4× guide-arm ends, 2× twin flywheel pillow-block bearing (from standard `693/623/624/685/687/627` kit) |
| **`624ZZ` shielded ball bearings** (`4 × 13 × 5 mm`) | 4 | 4× connecting-rod crank-pin ends (from the same kit) |
| **M3 × 8 mm** socket-head cap screws | 4 | Tail set screws on the 4 identical crank bars |
| **M3 × 10 mm** socket-head cap screws | 8 | 4× steam connection (25); 2× valve bracket (19); 1× eccentric disc set screw; 1× flywheel hub set screw |
| **M3 × 12 mm** socket-head cap screws | 30 | 12× cylinder covers (3); 4× crankshaft bearings (11); 8× frame side plates to Part A; 6× baseplate to frame legs & flywheel bearing |
| **M3 × 12 mm** flat-head countersunk screws | 2 | Inner right frame wall into valve block (flush) |
| **M3 × 20 mm** socket-head cap screw | 1 | Coupling recessed set screw onto `5 mm` flywheel shaft |
| **M4 × 12 mm** socket-head cap screws | 4 | Brass baseplate corners down into Victorian stand legs |
| **M4 × 16 mm** flat-head countersunk screws | 4 | Flat PLA sub-base underside up into Victorian stand legs (flush) |
| **5 mm brass rod** | `276 mm` | Main shafts in `685ZZ` bearings: 2 × `86 mm` (crankshaft & piston axle), 1 × `104 mm` (flywheel shaft) |
| **4 mm brass rod** | `148 mm` | 3 × `18 mm` short crank pins (`624ZZ`), 1 × `27 mm` long coupling drive pin, 1 × `19 mm` valve bracket fork pin, 3 × `16 mm` bell-crank lever pins |
| **3 mm brass rod** | `48 mm` | 4 × `12 mm` alignment dowels for the two crankshaft bearings |
| **1/8 oz stick-on steel wheel weights** | 40 segments | 1 full strip of 24 + 16 segments (`5.0 oz` / `142 g`), `10.55 × 13.24 × 4.5 mm` on tape — leave joined by the tape! |
| **Neoprene air hose** | — | `5–6 mm` ID soft neoprene hose onto the repo-standard screw-in `M8 × 1.25` hose barb |
| **2 mm clear acrylic (Lucite)** *(optional)* | `70 × 105 mm` | Crystal-clear alternative to printed `cover_front.stl` (cut & drill using `acrylic_jig.stl` or the 1:1 template in `BUILD_GUIDE.pdf`) |
| **Lubricant & glue** | — | Light machine oil, thin silicone grease (frame-to-valve-block seal), CA glue (piston axle, crank pins & caps), PTFE tape (barb thread) |

---

## 2. Printing on a Bambu Lab A1 (0.4 mm nozzle)

Every STL in `stl/` is exported in **mm** and oriented on its print face — **only `barb.stl` uses supports** (30° auto tree support in same-filament PLA under its ridges). Run `./scripts/make_plates.sh` to generate the ready-to-slice 7-plate Bambu Studio project (`print/steam-engine-eccentric-piston-A1.3mf`, 943 g, 30h12, 0 slicer warnings).

### Step 0: Print Plate 1 (Fit Test + Barb + Acrylic Jig) FIRST
Print `fit_test.stl`, `barb.stl`, and `acrylic_jig.stl` (0.12 mm layers, 100% infill, Brass PLA) first. Check:
- `685ZZ` (`11 mm` OD) and `624ZZ` (`13 mm` OD) bearings press firmly into the stepped pockets with zero slop.
- `barb.stl` threads smoothly into the `M8 × 1.25` socket and seats on its hex.
- `5 mm` and `4 mm` brass rods push snugly into the shaft/crank-pin bores, and `4 mm` rod pivots freely in the valve pivot bore.
- `M3` / `M4` screws self-tap cleanly; the `2.000"` piston bore and `0.250"` axle slot measure true.

If any fit is too tight or loose for your filament, edit `fits.json` (in the model folder) and re-run `cd scripts && ./build.sh`.

### Recommended filaments & 4-colour AMS Lite plan (Bambu Lab A1)
- **Defaults:** 4 walls, 25% infill, 0.20 mm layers, **no supports** (only `barb` uses 30° same-filament tree support).
- **Fine & solid (`0.12 mm` layers, 100% infill):** `fit_test`, `piston`, `part_a_top`, `part_a_bot`, `cover_front`, `cover_back`, `valve_block`, `spool` (with outer brim), `steam_connection`, `barb`, `plaque`.
- **Solid (`100%` infill):** `crank_shaft_front`, `eccentric`, `spacer_shaft`, `spacer_pin`, `pin_cover`, `flywheel`, `tyre`, `acrylic_jig`.

**Core 4-slot AMS Lite load (all PLA — prints the entire running engine with zero spool swaps):**

| AMS Slot | Filament | Parts (count) |
|---|---|---|
| **Slot 1** | **Brass / Gold PLA** | `baseplate` (1), `frame_left` (1), `frame_right` (1), `part_a_top` (1), `part_a_bot` (1), `cover_back` (1), `bearing_front` (2), `valve_block` (1), `bracket` (1), `lever_front` (2), `steam_connection` (1), `barb` (1), `pin_cover` (3), `spacer_shaft` (8), `spacer_pin` (4), `plaque` (1), `fit_test` (1), `acrylic_jig` (1) |
| **Slot 2** | **Light grey PLA** | `piston` (1), `crank_shaft_front` (4 — identical cranks), `rod_front` (2), `arm_front` (2), `spool` (1), `link` (1), `strap` (1), `eccentric` (1) |
| **Slot 3** | **Black / Dark iron PLA** | `stand_front` (2 — Victorian cast-iron legs), `coupling` (1), `flywheel_bearing` (1) *(plus `sub_base` if keeping a strict 4-spool build)* |
| **Slot 4** | **Red PLA** | `flywheel` (1), `tyre` (1) |

**Optional single-plate swaps (2nd AMS set / optional parts):**

| Filament | Part | Notes |
|---|---|---|
| **Walnut / Brown PLA** | `sub_base` (1) | One flat plate (`9.375"` = `238.1 mm`, fits A1 256 mm bed) for the wooden-look bottom base (`plaque` drops into its front recess as a separate part). |
| **2 mm Clear Acrylic (Lucite)** *(or optional Clear PETG)* | `cover_front` (1) | Cut from 2 mm Lucite using `acrylic_jig.stl` or the 1:1 template in `docs/BUILD_GUIDE.pdf` (`cover_front.stl` is marked optional; add `--with cover_front` to `make_plates.sh` to slice it). |

*(Total sliced across all 7 A1 plates: **943 g** filament, **30h12** print time — see `print/steam-engine-eccentric-piston-A1.txt`.)*

---

## 3. Assembly Overview (see `docs/BUILD_GUIDE.pdf` for illustrated steps A–D and 1–14)

1. **Press all 12 bearings (Step A):** Press **8 × `685ZZ`** into `bearing_front`/`back` (2× inner pockets), `arm_front`/`back` (4× flush on bench), and `flywheel_bearing` (2× front & rear). Press **4 × `624ZZ`** flush into `rod_front`/`back` (4×).
2. **Cut brass rods & assemble piston (Step B):** Saw `5 mm` brass rod (`2 × 86 mm`, `1 × 104 mm`), `4 mm` brass rod (`3 × 18 mm`, `1 × 27 mm`, `1 × 19 mm`, `3 × 16 mm`), and `3 mm` brass rod (`4 × 12 mm`). Deburr ends lightly. Press one `86 mm × 5 mm` rod symmetrically through `piston` (`24.3 mm` each side) and lock with CA glue.
3. **Valve sub-assembly & weighted flywheel (Steps C–D):** Bolt `steam_connection` (4 × M3 × 10) and `bracket` (2 × M3 × 10) onto `valve_block`; PTFE-tape and thread `barb` into `steam_connection`. Lay **40 segments** of 1/8 oz steel wheel weights onto the 40 facets of `flywheel` and press `tyre` home from the front.
4. **Frame, Victorian stand & sub-base (Steps 1–3):** Bolt `valve_block` to `frame_right` (2 × M3 × 12 flat-head from inside, smear of silicone grease), clamp `part_a_top`/`bot` between `frame_left`/`right` (8 × M3 × 12), bolt frame to `baseplate` (4 × M3 × 12), bolt `stand_front`/`rear` under `baseplate` (4 × M4 × 12), bolt `sub_base` underneath (4 × M4 × 16 flat-head), and drop `plaque` into its front recess.
5. **Crankshaft, eccentric & piston (Steps 4–6):** Slip `strap` onto `eccentric`'s front hub, feed `strap` through the right frame slot from the open front, slide the `86 mm × 5 mm` crankshaft through, and bolt `bearing_front`/`back` with 4 × M3 × 12 + 4 × `3 × 12 mm` brass dowels. Oil the chamber, drop in `piston` + axle, and bolt `cover_back` and `cover_front` (12 × M3 × 12).
6. **Guide arms, cranks, pins & connecting rods (Steps 7–9):** On both sides stack `Ø7.0 mm spacer_shaft` → `arm` (`685ZZ`) → `Ø7.0 mm spacer_shaft` → identical `crank` bar. Press the three `18 mm × 4 mm` short pins and one `27 mm × 4 mm` long drive pin (back crankshaft) flush with the cranks' inner faces. Phase front cranks `0°` (up), back cranks `90°` (right), piston eccentricity `45°` (upper-right), and tighten the four `M3 × 8` tail set screws onto small filed flats. Fit `Ø6.2 mm spacer_pin` → `rod` (`624ZZ`) → brass `pin_cover` caps (CA onto the 3 short pin tips).
7. **Flywheel bearing, coupling & flywheel (Steps 10–12):** Bolt `flywheel_bearing` to `baseplate` (2 × M3 × 12), hold `coupling` on the back crankshaft's long `4 mm` drive pin, slide the `104 mm × 5 mm` flywheel shaft through from behind, lock `coupling` (`M3 × 20` recessed set screw) and `flywheel` (`M3 × 10` hub set screw).
8. **Spool valve, levers & timing (Steps 13–14):** Lap `spool` in `valve_block` until it drops freely under its own weight (exhaust flat facing forward). Pin `link` into `bracket` (`19 mm × 4 mm` pin) and straddle `link`, `spool` eye, and `strap` between `lever_front`/`back` (`3 × 16 mm × 4 mm` pins). Time `eccentric` (`~190°` ahead of front crank) so the upper port opens just as the piston starts downward at TDC (`θ = 315°`), then tighten the `M3 × 10` eccentric set screw.
9. **Run on low-pressure air (0.5–3 psi):** Push a `5–6 mm` neoprene hose onto `barb`, oil the spool and piston lightly, give the flywheel a gentle flick, and enjoy! (Air only for PLA — never live steam.)

---

## 4. Making It in Metal (Imperial Lathe, Mill & Drill Press)

Because every base dimension is exact **2× Hedin imperial**, you can build an all-brass/steel heirloom version on a 10" American lathe (like a Seneca Falls Star), mill, and drill press with **zero metric conversions**:

1. **Generate metal STEP/CAD files:**
   ```sh
   cd scripts
   FITS=../fits-metal.json ./build.sh
   ```
   This switches clearances to `.001"–.002"`, removes the 5 mm brass core bores (making the `1/2"` crankshaft/axle and `3/8"` flywheel shaft solid drill rod), and switches hardware bores to `#6-32` / `#8-32` screws, `5/32"` valve pivot pins, and `1/8"` dowels.
2. **Stock list (all standard imperial bar/plate):**
   - `1/4" × 1-1/2"` brass flat bar: frame side plates (2× `8-1/2"`), covers (2× `2-1/2" × 3-7/8"` from `1/4"` plate), rods & arms (4× `5"` centres), eccentric strap (`3-1/4"`+).
   - `1-1/2" × 2" × 3"` brass block + two sacrificial `1/4" × 1-1/2" × 3"` strips: **Hedin's Part A lathe trick** — soft-solder the two strips to the sides of the block, chuck in a 4-jaw on the 10" lathe, bore **`2.000"` ID** right through the middle to split it into the top and bottom semicircular end caps, then unsolder the sacrificial strips!
   - `2"` stressproof steel (or brass/cast iron) round bar: piston (`2.000" − .002"` OD × `1.498"` long, `.010"` end undercuts).
   - `1/2"` drill rod: crankshaft (`3.46"`), piston axle (`3.50"`), spool valve (`2.50"` + brass clevis eye on `#6-32` stud).
   - `3/8"` drill rod: flywheel shaft (`4.10"`), crank pins (3× `0.300"`, 1× `0.625"`).
   - `1" × 1-1/4" × 3"` brass bar: valve block (ream `0.500"` bore through, mill two `1/8" × 1/4"` grooves on the solder/bolt face, plug the top end).
   - `2-1/2"` steel/iron round bar: coupling (`1-1/2"` long).
   - `6"` steel or cast-iron disc/casting: solid `6.000" × 0.500"–0.750"` flywheel turned on the 10" lathe (no wheel-weight channel or tyre needed — solid steel weighs >4 lb!).
   - `1/8"` brass sheet: lever pair; `1/16"` brass sheet/washers: 12 spacers; `3/32"` brass: 3 crankpin covers.
   - Fasteners: `#6-32` socket/fillister-head screws throughout (replaces M3), `#8-32` setscrews on eccentric/flywheel and baseplate corners (replaces M4), `5/32"` drill rod valve pins (replaces 4 mm), `1/8"` dowel pins (replaces 3 mm).
