# Part Reviewer — Future Enhancements TODO

- [ ] **Theme selector:** Solarized mode, Light mode, and Dark mode (persisted in user prefs). (Today: a Light/Dark toggle, not persisted.)
- [ ] **Quit button / File menu:** Add a `File` dropdown menu with **Open Folder…**, **Export Review Markdown**, and **Quit** (`Ctrl+Q`).
- [ ] **In-app Markdown review viewer:** Render/preview the generated `REVIEW.md` directly inside the app so you can read through all flagged items in one place.
- [ ] **Inline Markdown commenting (Antigravity-style):** Allow highlighting text or sections inside the rendered `REVIEW.md` preview to attach threaded review comments and follow-up actions that sync back into `review-manifest.json` and MCP.

## Fix-loop follow-ups

- [ ] **Agenda marks have no frame:** marks and rulers stored on walkthrough agenda items are still in normalised units with no saved STL frame, so they are not re-placed after a rebuild the way saved views are.
- [ ] **Hidden resolved marks can still be picked:** with **Hide resolved** on, Move/Edit hit-testing still finds the hidden marks.
- [ ] **Approximate frames for AI-only legacy views:** a view saved by an older build that holds only AI-placed marks, on an STL rebuilt since, gets no frame back (the AI anchors are not exact enough to solve one), so its marks list an anchor but no shape.
- [ ] **Per-part dirty tracking:** when the window has unsaved changes and the manifest changes on disk, which side wins is decided per part by "selected part, or changed here more recently"; a per-field merge would be finer.
- [ ] **Confirm before delete:** the `X` on a saved view deletes it and its screenshot at once.

## Done

- [x] Capturing a view that is already saved updates it in place; duplicate saved views are merged when a folder is opened.
- [x] Marks carry their shape in STL mm (`geometry_mm`) and saved views the STL frame they were captured on; older manifests are upgraded on load.
- [x] `part-reviewer fixes | resolve | reply`: the fix loop without a GUI or MCP.
- [x] The GUI reloads `review-manifest.json` when it is edited outside the window, and never saves over such an edit.
- [x] Compact manifest JSON (number arrays on one line).
- [x] Note box takes focus after drawing a mark; full-width wrapping notes; resolved marks dimmed or hidden; open/resolved counts on saved views and parts; agent replies newest first with time and author.
