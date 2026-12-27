# Part Reviewer (`part-reviewer`)

Standalone Rust + `egui` + OpenGL (`glow`) 3D part-by-part inspection tool for walking through every STL in a CAD project, checking screw access and physical printability, recording critique notes & camera-angle screenshots, and syncing with an AI CAD agent via a structured review manifest and built-in MCP server.

## Quick Start

```bash
cd part-reviewer
cargo run --release -- ../horizontal-cutaway-high-mounted-walschaerts
```

You can point it at either a model folder (it automatically finds `stl/` inside) or directly at any folder of `.stl` files, or switch between all model folders in the workspace from the top toolbar dropdown.

## Controls & Inspection Tools

| Action | Control |
| --- | --- |
| Orbit | Left-drag |
| Pan | Right-drag or Middle-drag |
| Zoom | Scroll wheel |
| Reset camera | Double-click or `R` |
| Top orthographic view (check vertical screw access!) | `T` or **Top (Z+)** button |
| Orthographic / Perspective toggle | `O` |
| Wireframe overlay | `W` |
| Next / Previous part | `N` / `P` or `↓` / `↑` |
| Cross-section slice plane | `X` / `Y` / `Z` toolbar toggles + plane slider |

## Saved Review Manifest & Screenshots

Every edit automatically saves to `<model_dir>/review/`:
- `review-manifest.json` — full structured status, dimensions, critique notes, camera bookmarks, screenshot paths, and agent replies.
- `REVIEW.md` — clean Markdown action list grouped by **Needs Fix**, **Pending**, **Approved**, and **Skipped**.
- `snapshots/<part>_01.png` — viewport screenshots captured via **Capture Current 3D View**.

## Built-in MCP Server (`--mcp`)

`part-reviewer` includes a stdio JSON-RPC 2.0 MCP server so an AI coding/CAD agent can read your review notes, inspect captured screenshots, post replies, and even drive the open GUI to focus a specific part and view angle:

```bash
./part-reviewer/target/release/part-reviewer --mcp /path/to/model
```

### Exposed MCP Tools
- `list_parts` — list all STL parts with status, dimensions, and comment counts.
- `get_review_manifest` — return the full manifest (or filter `only_needs_fix: true`).
- `get_part_notes` — return notes, camera bookmarks, screenshots, and agent replies for one part.
- `add_agent_reply` — write an engineering reply back into `review-manifest.json` (reloads live in the GUI).
- `focus_part` — command the open GUI to jump to a part and view preset (`iso`, `top`, `bottom`, `front`, `back`, `left`, `right`, `ortho`).
