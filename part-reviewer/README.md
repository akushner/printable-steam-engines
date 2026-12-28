# Part Reviewer (`part-reviewer`)

Standalone Rust + `egui` + OpenGL (`glow`) 3D STL inspection & AI co-design studio for stepping through CAD parts, checking printability & overhangs, measuring in mm + decimal inches, placing movable 3D surface-anchored annotations, hot-reloading STL edits with Before/After Ghost Diff, and letting an AI agent drive the live window via CLI (`ctl`) or MCP (`--mcp`).

## Quick Start

```bash
cd part-reviewer
cargo run --release -- ../steam-engine-opposed-piston
```

You can point it at any model folder (it automatically finds `stl/` inside) or any folder of `.stl` files, or switch between workspace models from the top dropdown.

## Controls & Inspection Tools

| Action | Control |
| --- | --- |
| Orbit | Left-drag (or `Shift` + Left-drag in Draw/Ruler mode) |
| Pan | Right-drag or Middle-drag |
| Zoom | Scroll wheel |
| Reset camera | Double-click or `R` |
| View presets | `T` (Top Ortho) or toolbar buttons (`Iso`, `Top`, `Bottom`, `Front`, `Back`, `Left`, `Right`) |
| Orthographic / Wireframe | `O` / `W` |
| 45° Overhang & Bed Heatmap | `H` or **Overhangs (H)** checkbox (Teal = Bed, Orange = 45–60°, Red = >60°) |
| Before / After Ghost Diff | `G` or **Ghost Diff (G)** checkbox (after any STL hot-reload!) |
| 3D Annotation Tools | `1` / `Esc` Orbit · `2` Circle · `3` Freehand Highlight · `4` Arrow · `5` Move/Edit (human takeover!) |
| 3D Point-to-Point Ruler | `6` or `M` (click two 3D points -> displays both `mm` and decimal `in`) |
| Next / Previous part | `N` / `P` or `↓` / `↑` |
| Cross-section slice plane | `X` / `Y` / `Z` toolbar toggles + plane slider + `Mid` button |

## AI / CLI Remote Control (`part-reviewer ctl`)

Every running GUI starts a local TCP IPC server (`127.0.0.1`) so an AI agent or terminal script can drive the live window seamlessly while you watch and take over anytime:

```bash
# Inspect live state (current part, bbox_mm, camera, active marks/rulers, agenda)
part-reviewer ctl state

# Smoothly focus a part & show underside or midpoint cross-section
part-reviewer ctl focus foot --preset underside
part-reviewer ctl slice --axis x --midpoint

# Place 3D surface-anchored marks in real STL millimeters (user can drag/move them!)
part-reviewer ctl annotate --shape circle --color green --center 29,7,48 --radius 12 --normal 1,0,0 --note "no fillet on bottom"

# Measure in mm and decimal inches
part-reviewer ctl measure --from -52,-21.8,0 --to 52,-21.8,0 --label "Foot width"

# Toggle 45° overhang heatmap or Before/After Ghost Diff
part-reviewer ctl display --overhangs true
part-reviewer ctl display --ghost-prev true

# Load a guided walkthrough agenda & capture a live annotated PNG
part-reviewer ctl agenda --file agenda.json --goto 0
part-reviewer ctl capture --label "Buttress check"
```

## Hot-Reload & Before/After Ghost Diff

Whenever an STL file on disk is updated (e.g., after re-running `scripts/generate.py` or `scripts/build.sh`), `part-reviewer` automatically hot-reloads the mesh in-place while preserving your camera angle, slice plane, 3D annotations (re-mapped in real mm!), and 3D rulers. Toggle **Ghost Diff (`G`)** to overlay the previous STL in translucent orange aligned in real-world millimeters.

## Saved Review Manifest & MCP Server (`--mcp`)

Every edit saves to `<model_dir>/review/`:
- `review-manifest.json` — structured statuses, dimensions, critique notes, camera bookmarks, 3D annotations (`anchor_mm`, `author`, `resolved`), 3D rulers, walkthrough agenda, and agent replies.
- `REVIEW.md` — Markdown action list with embedded annotated screenshots, mm/inch dimensions, and walkthrough agenda.
- `snapshots/<part>_01.png` — viewport PNGs with 3D annotations and mm/in rulers burned in.

Launch the stdio MCP bridge for AI agents:
```bash
./part-reviewer/target/release/part-reviewer --mcp /path/to/model
```
