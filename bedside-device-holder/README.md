# Bedside Device Holder — Pixel 9 Pro XL, Pixel 10 Pro XL & Samsung Galaxy Tab S11

3D-printable, 100% support-free bedside organizer designed to screw cleanly into the side of a wooden bedstand. Built with SolidCraft (`scripts/`) and iterated interactively using `part-reviewer`'s live CLI/IPC remote control, 3D mm/inch rulers, 45° overhang heatmap, and Hot-Reload Before/After Ghost Diff!

## Parts (`stl/`)

| Part | Dimensions | Purpose |
| --- | --- | --- |
| `dual_phone_cradle.stl` | `186.0 × 37.0 × 56.0 mm` (`7.32 × 1.46 × 2.20 in`) | Twin-bay cradle for **Pixel 9 Pro XL + Pixel 10 Pro XL** in overmolded cases (`86 × 17.5 mm` bays). Holds only the **bottom 1/3** (`56 mm`) so 2/3 of each phone stays visible. Features **32 mm (`1.26 in`) wide vertical front USB-C cord gaps**, 30 mm open floor slots, a **bed-grounded dual USB-C cord-park cleat**, and 4 straight-access `#8 × 1"` flush countersunk wood-screw holes. |
| `tablet_cradle_s11.stl` | `187.0 × 26.5 × 58.0 mm` (`7.36 × 1.04 × 2.28 in`) | Modular bedside cradle for **Samsung Galaxy Tab S11 (11")** (currently parameterized for portrait `178 × 16.5 mm`; edit `tab_bay_w` / `tab_bay_d` in `scripts/layout.py` once measured in its case). |
| `cord_keeper_clip.stl` | `44.0 × 16.0 × 14.0 mm` (`1.73 × 0.63 × 0.55 in`) | Optional standalone snap-in dual USB-C cable park cleat (parks two USB-C connectors at fingertip reach). |
| `drill_template_jig.stl` | `186.0 × 56.0 × 3.2 mm` (`7.32 × 2.20 × 0.13 in`) | Flat bedside pilot-drill & leveling jig matching `dual_phone_cradle`'s exact `91.0 × 23.0 mm` 4-screw mounting pattern. |

## Open the Interactive Review Walkthrough

```bash
cd part-reviewer
cargo run --release -- ../bedside-device-holder
```

A 5-step guided walkthrough agenda is pre-loaded in `review/review-manifest.json` (plus annotated screenshots and notes in `review/REVIEW.md`). Use `◀ Prev` / `Next ▶` in the top Agenda banner to step through each view, press **`H`** to toggle the 45° overhang heatmap, **`M`** to measure any feature in mm + decimal inches, or **`5`** to drag/adjust any 3D annotation.

## Rebuild After Editing Dimensions

Edit parameters in `scripts/layout.py` (e.g. `phone_bay_w`, `phone_bay_d`, `cord_gap_w`, `tab_bay_w`, `tab_bay_d`) and run:

```bash
./bedside-device-holder/scripts/build.sh
```

If `part-reviewer` is open, it will **automatically hot-reload** the updated STL and let you press **`G`** (`Ghost Diff`) to compare Before vs. After in translucent orange!
