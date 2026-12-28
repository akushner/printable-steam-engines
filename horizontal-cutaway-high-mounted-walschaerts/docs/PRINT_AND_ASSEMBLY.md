# Printing and Assembly — Option A (High-Mounted Walschaerts Horizontal Cutaway Engine)

> **Printable illustrated booklet:** See [BUILD_GUIDE.pdf](BUILD_GUIDE.pdf) next to this file for a US Letter, step-by-step illustrated guide with 1:1 life-size screw/rod/window gauges and the 1842–1910 history of reversing valve gears.

Every part in `stl/` is **100% support-free** and already oriented flat on its print face. Three ready-to-slice Bambu Studio projects live in `print/`:
- **`print/horizontal-cutaway-high-mounted-walschaerts-A1.3mf`** — 9 plates, one colour per plate (A1, ~13 h 26 m, 354 g).
- **`print/horizontal-cutaway-high-mounted-walschaerts-P3C-mixed.3mf`** — 6 multi-colour plates (P3C, ~11 h 46 m, 377 g).
- **`print/horizontal-cutaway-high-mounted-walschaerts-packed-A1.3mf`** — 3 densely packed prototype plates in one colour (A1, ~12 h 14 m, 352 g).

## 1. Hardware & Supplies

| Item | Qty | Where it goes |
|---|---:|---|
| M3 × 8 button head screw | 7 | eccentric rod (2), die block (1), lifting link (2), valve knuckle pivot & clamp (2) |
| M3 × 12 button head screw | 34 | cylinder cap (5), window bezel (4), stand to cylinder (4), stand to base (4), pillow blocks & split caps (8), frame lap-joint, foot & pedestal tie (4), flywheel & crank web shaft clamps (2), return crank (1), link trunnion & reversing lever pivots (2) |
| M3 × 16 button head screw | 1 | reinforced 6 mm wrist pin core (connecting rod → crosshead) |
| M3 hex nut (5.5 mm AF) | 3 | captive pockets in flywheel hub, crank web, and valve knuckle |
| Ball bearing 685ZZ (5 × 11 × 5 mm) | 2 | front and rear split-cap pillow blocks |
| Brass rod Ø5 × 50 mm | 1 | continuous crankshaft |
| Brass rod Ø4 × 75 mm | 1 | piston rod |
| Brass rod Ø4 × 62 mm | 1 | valve spindle |
| Clear acrylic sheet, 2 mm, 56 × 65 mm | 1 | plain uncut rectangle (zero holes, zero angled corners!) |
| Strip of 24 × 1/8 oz stick-on wheel weights | 1 | flywheel rim weight channel (10.55 × 13.24 × 4.5 mm segments) |
| M8 × 1.25 hose barb + 6 mm ID silicone hose | 1 | top air inlet on bolt-on cylinder head cap (brass or printed barb) |
| #6 × ¾ in flathead wood screws (optional) | 4 | corner lugs on base, to mount on a wooden display board |
| 2 mm polyurethane round belt (optional) | 1 | flywheel V-groove to optional Watt governor (`governors/watt-flyball/`) |

**No loose M3 washers** and **no heat-set inserts** are needed: every pivot boss stands 0.35–0.40 mm proud of its link so screws bottom cleanly on the boss shoulder without pinching, and all threaded holes self-tap cleanly in PLA.

## 2. Print Plate 1 First — Zero-Reamer Fit Test & Bench-Stop Rod Scoring Jig

Print the **Fit test & templates** plates (`fit_gauge`, `rod_stop`, `fit_pin`, `fit_bore`, `piston`, `window_gasket_template`, `head_gasket_template`) first:
1. **Graded holes (`EYE`, `5C`, `4R`, `685ZZ`):** Spin `fit_pin` in the 4 engraved `EYE` diameters, test your 5 mm and 4 mm brass rods in `5C` and `4R`, press a `685ZZ` bearing into the 3 graded pockets, and drop `piston` through `fit_bore`. If a neighbouring step feels smoother on your printer, record that diameter in `fits.json` (e.g., `{"eye_d": 5.95}`) and run `scripts/build.sh` — no tapered reamer required.
2. **Open-edge screw V-grooves (front edge):** Lay any `M3 × 8`, `M3 × 12`, `M3 × 16`, or `#6 × ¾"` screw perpendicular to the front edge to verify length — slides straight off with a fingertip.
3. **Open-ended brass-rod scoring trough + drop-in `rod_stop` (back edge):**
   - Lay stock 4 mm or 5 mm brass rod into the 90° V-trough extending off the **right edge** of `fit_gauge`.
   - **75 mm piston rod:** Push the rod firmly left against the permanent 75 mm end wall, then score dead flush against the right edge of the gauge block.
   - **62 mm valve spindle & 50 mm crankshaft:** Drop the T-shaped PLA `rod_stop` into the `62` or `50` recess, push the brass rod firmly left (pinning `rod_stop` solid against the left datum wall for zero clearance slop), and score dead flush against the right edge of the block.
4. **Hand-cut gasket templates (optional if skipping TPU):** Trace `window_gasket_template` and `head_gasket_template` onto thin rubber sheet or card; slice the inner window opening through the 4 interrupted knife slots and punch the 5 head bolts + air inlet.

## 3. Assembly Overview (14 Steps)

1. **Stand & plaque on base:** Bolt `legs` to `base` top-down with 4 × `M3 × 12`; press `plaque` into the front beveled recess.
2. **Cylinder on stand:** Lower `cylinder` onto `legs` and drive 4 × `M3 × 12` straight up through `base`'s open cylinder well.
3. **Slide valve & spindle:** Press `valve_driver` onto the Ø4 × 62 mm rod (~2 mm from left end), seat `valve` on the bridged port lintels, feed the spindle out right, and press in `gland_valve`.
4. **Piston, rod, head cap & barb:** Grease `piston` (including its twin labyrinth grooves and flat window face) lightly, slide into the unbroken left end of the 24 mm bore, press in `gland_piston`, push the Ø4 × 75 mm rod home into `piston`, add `head_gasket`, press `cylinder` and `cylinder_cap` **face-down on a flat table** while tightening the 5 × `M3 × 12` screws (so the front window face is dead coplanar!), and thread in the M8 × 1.25 `barb` with PTFE tape.
5. **Gasketed acrylic window:** Smear a thin film of silicone grease on the cylinder cutaway face, place the plain 56 × 65 × 2 mm acrylic rectangle **dead flush** on the cylinder face, place `window_gasket` **in front of the acrylic** (between glass and bezel, as a compliant clamping cushion!), and bolt `window_frame` evenly with 4 × `M3 × 12`.
6. **Split-cap pillow block bases & bearings:** Bolt `pedestal_front` and `pedestal_rear` top-down onto `base` (4 × `M3 × 12`) and drop in both `685ZZ` bearings.
7. **Frame & crosshead:** Press `crosshead` onto the piston rod, slide `frame` over the crosshead guide bars, and fasten with 4 × `M3 × 12` (2 lap-joint into cylinder, 1 down through front foot lug into base, 1 horizontally into `pedestal_front` central waist).
8. **Prepare flywheel:** Wrap the strip of 24 × 1/8 oz wheel weights around the rim channel, press on `flywheel_tyre`, drop an M3 hex nut into the rear-top chute between the top two spokes, and start an `M3 × 12` screw into the 32° angled clamp boss.
9. **Crankshaft & lift-off caps:** Slide the Ø5 × 50 mm brass crankshaft through `bearing_rear`, `flywheel`, `bearing_front`, and `front_spacer`; bolt down `cap_front` and `cap_rear` (4 × `M3 × 12`); tighten the 32° angled flywheel clamp screw straight from front-top with a standard 2 mm hex key.
10. **Crank web, conrod & return crank:** Drop an M3 nut into `crank_web` and clamp onto the 5 mm shaft (`M3 × 12`); install `conrod` onto crank pin and crosshead (`M3 × 16` wrist pin); press `return_crank` onto the D-keyed crank pin (`M3 × 12`).
11. **Expansion link & eccentric rod:** Mount `link` trunnion in upper frame (`M3 × 12` from behind); attach `ecc_rod` between `return_crank` and link tail (2 × `M3 × 8`).
12. **Die block, radius rod & valve knuckle:** Drop an M3 nut into `valve_knuckle` and slip it onto the 4 mm valve spindle (leave clamp loose); drop `die_block` into `link` slot and connect `radius_rod` to both `die_block` and `valve_knuckle` (2 × `M3 × 8`).
13. **Reversing lever & lifting link:** Mount red `lever` in upper frame quadrant (`M3 × 12` from behind); connect `lifting_link` between `lever` and `radius_rod` (2 × `M3 × 8`).
14. **Set valve timing & run on gentle air:** Snap `lever` to **Mid-gear**, centre `valve` over the middle exhaust port through the clear window, tighten the `M3 × 8` valve knuckle clamp, apply gentle air (3–15 kPa / 0.5–2 psi — **never steam**), and flip cleanly between **Ahead**, **Mid-gear**, and **Astern**!
