# Bedside Device Holder — Pixel 9 Pro XL, Pixel 10 Pro XL & Samsung Galaxy Tab S11

3D-printable, 100% support-free bedside organizer designed to screw cleanly into the side of a wooden bedstand. Built with SolidCraft (`scripts/`) and iterated interactively using `part-reviewer`'s live CLI/IPC remote control, 3D mm/inch rulers, 45° overhang heatmap, and Hot-Reload Before/After Ghost Diff!

## Selected Production Design — Concept D3 (`concept_d3_outboard_sill.stl` + `drill_template_jig.stl`)

Revised four times from the user's `part-reviewer` marks. Round one (the earlier 218 mm version): no side wings, `#6` screws, slimmer mounting flange, tablet-pocket screw access, larger radii. Round two (marks `5222`, `5817`, `5988`, `6236`): a rolled lip on the balconies, one chamfer round the cord gaps and top rim, a light centre in place of the solid divider, and the openwork carried onto the side walls. Round three (marks `6931`, `7084`, `7350`, `7637`, `7853`, `8417`): the same chamfer on every top rim edge, inside and out. Round four (marks `9733`, `10285`, `10582`, `11179`, `11552`, `12073`, `12429`): the same chamfer on the outer rim of every openwork window. See the agent replies in `review/REVIEW.md`.

- **Main Organizer:** `stl/concept_d3_outboard_sill.stl` (`199.0 × 63.5 × 76.0 mm` / `7.83 × 2.50 × 2.99 in`, `193 cm³`)
  - **Rear Slot:** `190.0 × 20.0 mm` portrait bay for **Samsung Galaxy Tab S11** in its case (+ `36 mm` open floor USB-C pass-through).
  - **Front Twin Bays:** `87.0 × 17.5 mm` each for **Pixel 9 Pro XL + Pixel 10 Pro XL** in overmolded cases, `56 mm` bottom-1/3 hold, clean flat printed floors, no felt pads, `34 mm` open floor pass-throughs so phones never rest on cords.
  - **Centre:** the two phones sit `16 mm` apart, held by two `3 mm` fins with an open-top `10 × 17.5 mm` well between them (room for a stylus or a pen) instead of a solid block, and a slim lancet slit in the front spine.
  - **Cord Handling:** `+12 mm` forward-offset sill balconies. Each is the `14.2 × 9.8 mm` stadium plug cup grown by one `3.0 mm` wall, so the wall is the same all the way round, with a `1.8 mm` rolled lip round the whole top edge, a `6.2 mm` front-to-back slip-through groove (thin OEM to heavy braided USB-C cables), parked clear in front of the phone drop-in path.
  - **Edges:** one `1.0 mm` 45° chamfer on every edge of the top face, inside and out: the outer rim (round the `R12` corners and along the side walls) and the rims of the tablet slot, both phone bays and the centre well. On the front wall it runs on round the gap shoulders, down both sides of both cord gaps, inside and outside, and across the sills. Each wall keeps a flat land between its two chamfers (`1 mm` on the fins, `2 mm` on the mid wall, `2.4 mm` on the front wall, `2.5 mm` on the side walls), and the inside chamfers double as lead-ins for the devices. The same `1.0 mm` chamfer runs round the outer rim of every leaf window and arch window (four front wings, both side walls) and of the centre spine slit; the honeycomb pockets already have 45° walls. The windows' inside rims, in the phone bays, are left square.
  - **Openwork:** recessed honeycomb pockets, sweeping leaf windows and lower arch windows on the four front wings and, mirrored round each `R12` corner, on both side walls. Every window is open right through; every roof edge stands at least 50° from the bed.
  - **Mounting:** slim `4.2 mm` back flange with no side wings (flush with the `199 mm` body) and 5 flush `#6` wood screws: 3 on small top ears (`X = -88, 0, +88 mm`, `Z = 68 mm`) plus 2 lower inboard screws (`X = ±84 mm`, `Z = 14 mm`). A driver reaches each lower screw in a straight line through the far wing's arch window, the phone bay and the `14 × 18 mm` diamond opening in the tablet pocket's front wall.
- **Matching Drill Template:** `stl/drill_template_jig.stl` (`199.0 × 76.0 × 3.2 mm`) — exact 5-hole (`2.8 mm` / `7/64"`) pilot-drill & torpedo-level guide matching Concept D3's 3-top + 2-lower `#6` wood-screw flange (`176.0 mm` top pitch, `168.0 mm` bottom pitch, `54.0 mm` vertical spacing). Unchanged by round two.

### Recommended Print & Mounting Settings (Bambu A1 / P1S / X1C)
- **Orientation:** Flat on `Z = 0` (fits comfortably along X on a `256 × 256 mm` build plate).
- **Supports:** **None (`0%`)** — `scripts/overhangs.py` lists no face that needs support on any part of this model.
- **Slicer Settings:** `0.20 mm` layer height, **3–4 walls**, **15% gyroid** infill, PLA+ / Matte PLA / PETG (matte navy/slate PLA matches the Nano Banana 3 aesthetic).
- **Hardware:** `5 × #6 × 1"` flathead countersunk wood screws + `7/64"` (`2.8 mm`) pilot drill bit (using `drill_template_jig.stl`).

## All Aesthetic Design Concepts (`stl/concept_*.stl`)

All three concepts share the exact same functional fit (`86.0 × 17.5 mm` dual Pixel 9/10 Pro XL cased bays, `56 mm` bottom-1/3 cradle so 2/3 of each phone stays visible, `32–34 mm` wide vertical front USB-C cord gaps, 4 flush `#6 × 1"` wood screws, and bed-grounded dual cord-park cleat), while applying FDM industrial design best practices (45° bottom chamfers, concentric vertical fillets `R_inner = R_outer - wall`, crisp top touchpoint chamfers, and 100% support-free openwork):

| Part | Dimensions | Aesthetic Direction |
| --- | --- | --- |
| `concept_d1_center_funnel.stl` | `199.0 × 65.1 × 76.0 mm` (`7.83 × 2.56 × 2.99 in`) | **Nano Banana 3 + Cord Option D1 (Center Twin Gravity-Funnel Dock):** Rear `190 × 20 mm` cased Tab S11 slot (+ open `36 mm` floor slot), twin `87 × 17.5 mm` Pixel bays (`16 mm` apart, flat floor, no felt) with 100% open `34 mm` front+floor charging bays (zero phone-on-cord!), plus bed-grounded center twin `6.0 mm` slip-in / `14.2 × 10 mm` universal USB-C gravity funnels. |
| `concept_d2_jhook_holsters.stl` | `199.0 × 65.1 × 76.0 mm` (`7.83 × 2.56 × 2.99 in`) | **Nano Banana 3 + Cord Option D2 (Side-Entry J-Lock Holsters):** Same `190 × 20 mm` S11 + open phone bays, with two 45°-corbel knock-proof holsters (solid front wall, `6.2 mm` side-entry groove facing each bay gap, universal stadium funnel cup). |
| `concept_d3_outboard_sill.stl` | `199.0 × 63.5 × 76.0 mm` (`7.83 × 2.50 × 2.99 in`) | **Nano Banana 3 + Cord Option D3 (Forward-Offset Sill Balcony):** Keeps the low-sill look in front of each bay, pushed `+12 mm` forward of the phone pocket with a `6.2 mm` front-to-back slide slot into the open `34 mm` bay floor (unplugged phone never touches parked plug!). |
| `concept_a_craftsman_slat.stl` | `188.0 × 37.5 × 59.0 mm` (`7.40 × 1.48 × 2.32 in`) | **Arts & Crafts / Mission Joinery** (*Principles of Design: Furniture, Pottery, & Metalwork*): proud stepped end & center stiles with 45° pyramid caps, Greene & Greene cloud-lift cord-gap shoulders, open lancet spindle gallery, `1.0 mm` 45° bed chamfer & `0.6 mm` top edge bevel. |
| `concept_b_organic_voronoi.stl` | `186.5 × 36.5 × 58.0 mm` (`7.34 × 1.44 × 2.28 in`) | **Biomorphic Bone-Lattice** (red generative lattice inspired): flowing cosine double-wave top rim, staggered 45°-safe organic cellular perforations across front, sides, and back (>40% lighter visually), concentric `R=9.5/5.5 mm` corners, `1.2 mm` bottom chamfer. |
| `concept_c_woven_wicker.stl` | `189.7 × 36.5 × 56.0 mm` (`7.47 × 1.44 × 2.20 in`) | **Woven Wicker / Rattan Basketry & Kumiko**: 45° self-supporting diagonal diamond weave across front wings and side walls framed by a proud 45° rolled & beveled top rim collar, concentric `R=8/4 mm` basket curves, `1.2 mm` bottom chamfer. |

## Core Parts & Accessories (`stl/`)

| Part | Dimensions | Purpose |
| --- | --- | --- |
| `dual_phone_cradle.stl` | `186.0 × 37.0 × 56.0 mm` (`7.32 × 1.46 × 2.20 in`) | Clean utilitarian v2 reference cradle for **Pixel 9 Pro XL + Pixel 10 Pro XL** in overmolded cases. |
| `tablet_cradle_s11.stl` | `199.0 × 30.0 × 58.0 mm` (`7.83 × 1.18 × 2.28 in`) | Modular bedside cradle for **Samsung Galaxy Tab S11 (11")** (currently parameterized for portrait `190 × 20 mm`; edit `tab_bay_w` / `tab_bay_d` in `scripts/layout.py` once measured in its case, and we'll apply your winning aesthetic style A/B/C to it!). |
| `cord_keeper_clip.stl` | `44.0 × 16.0 × 14.0 mm` (`1.73 × 0.63 × 0.55 in`) | Optional standalone snap-in dual USB-C cable park cleat. |
| `drill_template_jig.stl` | `199.0 × 76.0 × 3.2 mm` (`7.83 × 2.99 × 0.13 in`) | Flat bedside pilot-drill & leveling jig matching Concept D3's exact 5-screw `#6` mounting pattern (see production section above). |

## Open the Interactive Review Walkthrough

```bash
cd part-reviewer
cargo run --release -- ../bedside-device-holder
```

A 12-step guided walkthrough agenda is pre-loaded in `review/review-manifest.json` (it starts with the production Concept D3 and its drill jig; annotated screenshots are in `review/REVIEW.md`). Use `◀ Prev` / `Next ▶` in the top Agenda banner to step through each view, press **`H`** to toggle the 45° overhang heatmap, **`M`** to measure any feature in mm + decimal inches, or **`5`** to drag/adjust any 3D annotation.

## Rebuild After Editing Dimensions

Edit parameters in `scripts/layout.py` or aesthetic details in `scripts/concepts.py` and run:

```bash
./bedside-device-holder/scripts/build.sh
```

If `part-reviewer` is open, it will **automatically hot-reload** the updated STL and let you press **`G`** (`Ghost Diff`) to compare Before vs. After in translucent orange!

## Check a Build

```bash
python3 bedside-device-holder/scripts/check_d3.py      # 98 numeric checks of Concept D3, measured by the kernel
python3 scripts/overhangs.py bedside-device-holder     # faces that would need support, every part
```

`check_d3.py` checks the size, that the part is one closed sound body, the five `#6` holes and a straight driver path to each, and, for every feature the review marks asked for, small probe boxes that must be empty (a chamfer, a round, a window, the centre well) or solid (the material that must stay beside it). It exits 1 when a check fails. `--design FILE.solidcraft` checks another saved design, an older build for instance.
