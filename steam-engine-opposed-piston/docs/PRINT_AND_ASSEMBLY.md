# Printing and Assembly — Opposed Piston Steam Engine (v2)

Every STL in `stl/` is **100% support-free** (no PETG tree-support barb plate!) and already oriented flat on its print face. Three ready-to-slice Bambu Studio projects live in `print/`:
- **`print/steam-engine-opposed-piston-packed-A1.3mf`** — 4 plates (fastest prototype print: all PLA engine parts packed together, 11 h 39 m, 293 g).
- **`print/steam-engine-opposed-piston-P3C-mixed.3mf`** — 4 multi-colour plates for P3C (11 h 16 m, 339 g).
- **`print/steam-engine-opposed-piston-A1.3mf`** — 8 plates, one filament colour per plate for single-filament A1 (12 h 19 m, 293 g).

## 1. Hardware & Supplies (v2 Consolidated BOM)

| Item | Qty | Where it goes |
|---|---:|---|
| M3 × 8 button head screw | 2 | `crank_hub` shaft clamp (1), `valve_driver` shaft clamp (1) |
| M3 × 12 button head screw | 12 | `tube_retainer_r/l` top & bottom clamps (4), `column` front feet (2) & rear A-frame buttresses (2), `rod_cheek_r/l` (2), `crank_cap` to `crank_web` (1), `flywheel` 32° rear-angled shaft clamp (1) |
| M3 × 20 button head screw | 11 | `column` to `cyl_block` (4), rear-bolted `chest_cover` to `column` (4), `bushing_r/l` rocker-arm pivots (2), `crank_web` to `crank_hub` (1) |
| M3 hex nut (5.5 mm AF) | 3 | captive slots in `crank_hub`, `valve_driver`, and `flywheel` (zero stripped PLA threads!) |
| Ball bearing 624ZZ (4 × 13 × 5 mm) | 2 | front (`column`) and rear (`chest_cover`) main shaft bearings |
| Ball bearing 687ZZ (7 × 14 × 5 mm) | 2 | big ends of `ecc_rod_r` and `ecc_rod_l` |
| O-ring 30 × 2 mm (nitrile) | 3 | right cylinder tube (1), left cylinder tube (1), `chest_cover` seal (1) |
| O-ring 22 × 2 mm (nitrile) | 1 | air transfer seal between `column` and `cyl_block` |
| Clear acrylic tube, 30 mm OD × 26 mm ID | 2 × 35 mm | cylinder halves (nothing drilled in acrylic — mechanically locked by `tube_retainer_r/l`!) |
| Metal rod Ø4 × 70 mm (brass or steel) | 1 | main crankshaft (file two 6 mm flats on the same side at 6.2 mm from front and 8.1 mm from rear) |
| Metal rod Ø3 (brass or steel) | ~170 mm | 4 short rocker/piston pins + 2 loose timing-setup rods (50 mm crank pin + 20 mm valve pin) |
| Strip of 24 × 1/8 oz stick-on wheel weights | 1 strip | 97 mm flywheel rim weight channel (10.55 × 13.24 × 4.5 mm segments, uncut) |
| M8 × 1.25 hose barb + 5–6 mm ID soft hose | 1 | top air inlet on `chest_cover` (bought brass barb OR included support-free printed `barb.stl`) |
| #6 × ¾ in flathead wood screws (optional) | 4 | four corners of `foot`, if mounting to a wooden board |

**Zero loose M3 washers** and **no `#21/#22/#31/#32` wire-gauge drills** are required: captive M3 nuts clamp the printed `4.15 mm` shaft bores directly, and every pivot boss stands proud to prevent pinching.

## 2. Print the Fit Test Plates First

Print the fit-test plates (`fit_test_tube`, `fit_test_pins`, `fit_test_bearings`, `fit_test_piston_1..4`, `fit_test_bushing`) before printing the main engine:
1. **`piston_d` (`fit_test_piston_1..4`):** Wipe one clean 35 mm acrylic tube half, hold it upright, and drop all 4 numbered piston slugs through square. The largest slug that slides smoothly end-to-end under its own weight is your exact `piston_d`.
2. **`tube_groove_d` (`fit_test_tube`):** Grease a 30 × 2 O-ring and seat it in each of the 3 graded rings (`1` / `2` / `3` dots). Pick the ring where the acrylic tube pushes in firmly by hand with an airtight seal. Also test a `624ZZ` bearing in the left pocket and your `M8 × 1.25` barb in the right threaded socket.
3. **`bearing_fit` & `spigot_grip_d` (`fit_test_bearings`):** Check a `624ZZ` and `687ZZ` in the two pockets, and press a `687ZZ` over the three ribbed spigots (`1` / `2` / `3` dots).
4. **`eye_d`, `tap_d`, `clr_d` (`fit_test_pins` + `fit_test_bushing`):** Spin `fit_test_bushing` in the 4 graded eyes, check 3 mm pin fits, and test an M3 screw in `T` (self-tap) and `C` (clearance).
5. If any size differs from the 2-dot nominal, put it in `fits.json` (e.g. `{"piston_d": 25.95, "eye_d": 6.0}`) and re-run `scripts/build.sh`.

## 3. Lapping & Preparation

- **Lap the valve seat & disc:** Wet-sand the flat back face of `column` (the valve seat) and the flat front face of `valve_disc` on 400-grit, then 800-grit abrasive paper laid on a piece of glass or mirror tile until both faces show a uniform satin finish with zero high ridges. Rinse clean and dry thoroughly.
- **Prepare the 4 mm × 70 mm shaft:** Deburr both ends cleanly and file two small 0.4 mm deep flats (about 6 mm long) on the same side of the rod — centered ~6.2 mm from the front end (`crank_hub`) and ~8.1 mm from the rear end (`flywheel`).
- **Bearings:** For the lowest starting pressure (3–5 kPa / 0.5–1 psi), flush factory grease from all 4 bearings (`2 × 624ZZ`, `2 × 687ZZ`) with isopropyl alcohol and add one drop of thin sewing-machine oil.

## 4. Step-by-Step Assembly (v2)

1. **Column onto foot:** Seat `column` between the twin A-frame rear buttresses of `foot`. Drive 2 × `M3 × 12` straight down through the front column ears into `foot`, and 2 × `M3 × 12` horizontally from the left and right sides through the A-frame buttresses into `column`.
2. **Cylinder block & positive tube retainers:** Seat the greased `22 × 2` O-ring in the groove on the front of `column`, hold clear `cyl_block` against it, and bolt from the back of `column` with 4 × `M3 × 20`. Grease two `30 × 2` O-rings, seat them inside `cyl_block`'s left and right tube grooves, push both 35 mm acrylic tube halves firmly home, and clamp the twin brass **`tube_retainer_r/l`** brackets over the ends of the tubes with 4 × `M3 × 12` (top & bottom).
3. **Pistons, piston rods & rocker arms:** Press 3 mm pins into `piston_r/l` + `piston_rod_r/l` and into the tops of `arm_r/l`. Smear a whisper of silicone grease on both pistons and slide them cleanly into the left and right acrylic tubes. Bolt the bottom of `arm_r/l` to `foot` through `bushing_r/l` with 2 × `M3 × 20` (the proud bushing shoulder prevents pinching!).
4. **Bearings & 3-disc crank stack:** Press one `624ZZ` into `column` and one into clear `chest_cover`. Press both `687ZZ` bearings onto the ribbed spigots of `crank_hub` and `crank_web`, then slip `ecc_rod_r` (rear) and `ecc_rod_l` (front) over their bearings. Key `crank_web` onto `crank_hub`'s blind double-D spigot (`1 × M3 × 20`), and key `crank_cap` onto `crank_web`'s double-D spigot (`1 × M3 × 12`). Join the small ends of `ecc_rod_r/l` to the middle of `arm_r/l` with 3 mm pins and lock `rod_cheek_r/l` with 2 × `M3 × 12`.
5. **Shaft, rotary valve & rear-bolted chest cover:**
   - Drop an M3 hex nut into `crank_hub` and start an `M3 × 8` set screw; push the 4 mm × 70 mm shaft in from the rear through `column`'s `624ZZ` into `crank_hub` (aligning the front flat with the set screw) and tighten.
   - Slide `seal_washer`, `valve_disc` (lapped face against `column`, lightly smeared with thin oil), the `0.24 mm` `valve_shim` (optional temporary feeler gauge to verify zero bind, remove before closing!), and `valve_driver` (with captive M3 hex nut + `M3 × 8`, finger-tight for now) onto the shaft.
   - **Set valve timing:** Insert the loose 50 mm × 3 mm timing rod through the aligned holes in the crank discs into `column` (locking pistons at inner dead centre), and the loose 20 mm × 3 mm rod through `valve_disc` into `column`'s timing hole; engage `valve_driver`'s two pegs into `valve_disc` with ~0.2 mm axial play, tighten `valve_driver`'s `M3 × 8` set screw firmly, and remove BOTH loose timing rods!
   - Seat the greased `30 × 2` O-ring in `chest_cover`, wrap PTFE tape on the `M8 × 1.25` barb and thread it into the top inlet boss, slide `chest_cover` onto the shaft, and bolt it **from the rear** into `column` with 4 × `M3 × 20`.
6. **97 mm Weighted Flywheel (32° rear-angled clamp):**
   - Wrap the uncut strip of 24 × 1/8 oz wheel weights around `flywheel`'s rim channel and press on `tyre`.
   - Drop an M3 hex nut into the front-top angled chute of `flywheel` and start an `M3 × 12` screw into the **32° rear-angled clamp boss**.
   - Slide `flywheel` onto the rear shaft tail until its inner-race land kisses the rear `624ZZ` inner ring, align with the rear shaft flat, and tighten the `M3 × 12` screw cleanly from behind with a straight 2 mm hex key!

## 5. Running on Gentle Air

- Connect a 5–6 mm soft hose from an air pump or regulated tank set to **1–3 psi (7–20 kPa)** — **air only, never steam!**
- Because the commercial acrylic tubes seal 360° via nitrile O-rings and air pressure seats the lapped rotary valve disc directly onto `column`, the opposed-piston engine has **virtually zero leakage** and typically starts cleanly under **1 psi (5–7 kPa)**!
- Need to fine-tune valve timing later? Just loosen the rear-angled flywheel clamp screw, pull the flywheel off, and unbolt the 4 rear `chest_cover` screws — zero disturbance to the cranktrain or pistons!
