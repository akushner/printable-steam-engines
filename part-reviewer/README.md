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
| Highlight edge snap | **Snap (S)** checkbox or `S`, on by default. A highlight stroke drawn along an edge of the part (a rim, a chamfer line, a corner) is pulled onto that edge within 14 px, and stays on the edge it started on. Where there is no edge to follow, the stroke stays at the depth it is already at, so a wobble across a rim no longer drops it onto a face far behind. An edge the stroke only crosses does not catch it. When a stroke ends, the status line says how many of its points landed on an edge. Turn snap off to draw freely across a face |
| Note on a mark | Draw the mark, then just type: its note box takes the keyboard. `Enter` finishes the note (`Shift+Enter` for a new line) and you can draw the next mark |
| Resolved marks | Tick **Resolved** on a mark: it is drawn dimmed, in the view and in screenshots. **Hide resolved** leaves them out altogether |
| Save a view | **Save Annotated View** (green while there is something new to save). Once the view on screen is saved it reads **Saved ✔ (re-capture)**: clicking again refreshes that view's screenshot and never adds a second copy |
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

# Toggle 45° overhang heatmap, Before/After Ghost Diff, or leave resolved marks out
part-reviewer ctl display --overhangs true
part-reviewer ctl display --ghost-prev true
part-reviewer ctl display --hide-resolved true

# Show a saved view with its marks (by 0-based index or label), as clicking it does
part-reviewer ctl view --part foot --index 0

# Load a guided walkthrough agenda & capture a live annotated PNG
part-reviewer ctl agenda --file agenda.json --goto 0
part-reviewer ctl capture --label "Buttress check"

# Set a part's status and leave a reply from a named author (default author: Agent)
part-reviewer ctl set-status --part foot --status pending --reply "Rebuilt, please re-review" --author Claude
```

`ctl state` also reports `view_saved` (is the view on screen already a saved bookmark?), and `ctl capture` answers `updated_existing_bookmark: true` when it refreshed a saved view instead of adding one. Every `ctl` command takes `--model-dir <DIR>` to pick the window reviewing that model.

## Hot-Reload & Before/After Ghost Diff

Whenever an STL file on disk is updated (e.g., after re-running `scripts/generate.py` or `scripts/build.sh`), `part-reviewer` automatically hot-reloads the mesh in-place while preserving your camera angle, slice plane, 3D annotations (re-mapped in real mm!), and 3D rulers. Toggle **Ghost Diff (`G`)** to overlay the previous STL in translucent orange aligned in real-world millimeters.

## Saved Review Manifest & MCP Server (`--mcp`)

Every edit saves to `<model_dir>/review/`:
- `review-manifest.json` — structured statuses, dimensions, critique notes, camera bookmarks, 3D annotations (`anchor_mm`, `geometry_mm`, `author`, `resolved`, `resolution`), 3D rulers, walkthrough agenda, and agent replies. Arrays of numbers are written on one line, so a freehand stroke is one line per point.
- `REVIEW.md` — Markdown action list: per part a **Marks** list (each mark once, open ones first, with its id, the reviewer's note and its shape in mm), then the saved views with their screenshots and which badge number is which mark, mm/inch dimensions, and the walkthrough agenda.
- `snapshots/<part>_01.png` — viewport PNGs with 3D annotations and mm/in rulers burned in.

What a saved mark carries, for whoever has to find the feature in CAD:
- `anchor_mm` — one point in STL mm (a circle's centre, an arrow's tip, a highlight's centroid).
- `geometry_mm` — the drawn shape in STL mm: a circle's `center`, `radius_mm` and plane axis `normal`; an arrow's tail `from` and tip `to` (the tip is the thing pointed at); a highlight's `bbox_min`/`bbox_max`, `length_mm`, `start`, `end` and a `path` of at most 12 points along the stroke.
- Each saved view also stores the `frame` (centre, scale and bbox of the STL it was captured on). Mark shapes and the camera pan are in that frame's normalised units, so a view saved before a rebuild is re-placed on the same millimetres when it is shown on the rebuilt STL, and its marks keep their mm even after the STL changes size. Manifests from older builds are upgraded on load: the frame is checked against (or solved from) the marks' own mm anchors.

Launch the stdio MCP bridge for AI agents:
```bash
./part-reviewer/target/release/part-reviewer --mcp /path/to/model
```

## Headless Fix Loop (no GUI, no MCP)

The three steps an agent needs after a review, as plain commands on the manifest:

```bash
# 1. What did the reviewer ask for? One entry per mark id, unresolved only (--all for every mark).
part-reviewer fixes ../bedside-device-holder [--part NAME] [--author user|ai] [--all] [--json]

# 2. After the fix is built: close marks, saying how each was fixed.
part-reviewer resolve ../bedside-device-holder --id 5222 --id 5817 --note "one chamfer all round the balcony"
part-reviewer resolve ../bedside-device-holder --id 5222 --reopen

# 3. Hand the part back: reply, and optionally set its status and replace its notes.
part-reviewer reply ../bedside-device-holder --part concept_d3_outboard_sill \
    --message "Rebuilt, please re-review" --author Claude --status pending --notes "v3: ..."
```

`fixes` prints, per mark: `Mark id=5222 (view #1) [OPEN] [user] (blue circle @ (60.2, 40.0, 13.5) mm): seems like a wonky chamfer`, then the shape in **STL mm** and in **local mm** (STL mm minus the STL bounding-box minimum: measured from the part's own minimum corner. An STL export may place the part differently from the CAD origin, for instance laid on its print face, so check axis by axis which of the two matches your CAD model), the views it is in and a screenshot. A mark saved in several views is listed once. `--json` gives the same data as the MCP tool `list_open_fixes`.

`resolve --note` is stored as the mark's `resolution`; the reviewer's own note is never overwritten. An id that does not exist stops the command before anything is changed. A manifest that cannot be read is an error, never treated as an empty review.

A running GUI watches `review-manifest.json`: when one of these commands (or the MCP tools `update_saved_annotation` / `add_agent_reply`, or any other writer) changes it, the window reloads it within about half a second ("Review manifest reloaded (external edit)"), marks on screen take on their new resolved state, and the window's own next save keeps the outside edit. If the window has unsaved changes of its own, those win for the part being edited; agent replies from both sides are kept and a mark resolved on either side stays resolved.

The MCP tools cover the same ground: `list_open_fixes`, `update_saved_annotation` (`resolved`, `resolution`), `add_agent_reply` (`author`, `notes`, `status`), and for a live window `show_saved_view`, `capture_view`, `set_display` (`hide_resolved`).

## Tests

`cargo test` covers the manifest (duplicate views, mm geometry, frames across a rebuilt STL, compact JSON round trip, markdown), the headless commands and the mark rendering.
