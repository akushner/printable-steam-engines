//! The review fix loop without a window: read the reviewer's marks, close them, reply.
//!
//!     part-reviewer fixes   <MODEL_DIR> [--part NAME] [--author user|ai] [--all] [--json]
//!     part-reviewer resolve <MODEL_DIR> --id N [--id M ...] [--note TEXT] [--reopen]
//!     part-reviewer reply   <MODEL_DIR> --part NAME --message TEXT [--author NAME]
//!                           [--status pending|approved|needs_fix|skipped] [--notes TEXT]
//!
//! These work on `review/review-manifest.json` directly, through the same code as the
//! MCP tools. A running GUI notices the file change and reloads it.

use crate::manifest::{
    list_stl_files, resolve_model_dirs, OpenAnnotation, PartReview, ReviewManifest, ReviewStatus,
};
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

pub fn usage() -> &'static str {
    "Headless review fix loop (no GUI or MCP needed):\n  \
       part-reviewer fixes <MODEL_DIR> [--part NAME] [--author user|ai] [--all] [--json]\n      \
         List saved review marks, one per mark id, with the reviewer's note and the drawn\n      \
         shape in STL mm and part-local mm. Unresolved only unless --all. --json prints\n      \
         the same data the MCP tool list_open_fixes returns.\n  \
       part-reviewer resolve <MODEL_DIR> --id N [--id M ...] [--note TEXT] [--reopen]\n      \
         Mark saved marks resolved (--reopen: open again). --note records how it was\n      \
         fixed; the reviewer's own note is kept.\n  \
       part-reviewer reply <MODEL_DIR> --part NAME --message TEXT [--author NAME]\n                           \
         [--status pending|approved|needs_fix|skipped] [--notes TEXT]\n      \
         Attach a reply to a part; optionally set its status and replace its notes.\n"
}

/// Values of every `--name VALUE` pair, in order.
fn flag_values(args: &[String], name: &str) -> Vec<String> {
    args.windows(2)
        .filter(|w| w[0] == name)
        .map(|w| w[1].clone())
        .collect()
}

fn flag_value(args: &[String], name: &str) -> Option<String> {
    flag_values(args, name).into_iter().next()
}

fn has_flag(args: &[String], name: &str) -> bool {
    args.iter().any(|a| a == name)
}

/// The directory argument: the first argument that is not a flag or a flag's value.
fn dir_arg(args: &[String], value_flags: &[&str]) -> PathBuf {
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        if value_flags.contains(&a) {
            i += 2;
        } else if a.starts_with("--") {
            i += 1;
        } else {
            return PathBuf::from(a);
        }
    }
    PathBuf::from(".")
}

/// Open a model's review for headless work: the manifest on disk (an unreadable one is
/// an error, never silently replaced by an empty review) with an entry for every STL.
pub fn open_model(dir: &Path) -> Result<(PathBuf, PathBuf, ReviewManifest), String> {
    let (model_dir, stl_dir) = resolve_model_dirs(dir);
    let mut manifest = match ReviewManifest::load(&model_dir, &stl_dir)? {
        Some(m) => m,
        None => ReviewManifest::new(&model_dir, &stl_dir),
    };
    for (stem, path) in list_stl_files(&stl_dir) {
        manifest.parts.entry(stem.clone()).or_insert_with(|| PartReview {
            part_name: stem,
            stl_path: path.to_string_lossy().into_owned(),
            ..Default::default()
        });
    }
    Ok((model_dir, stl_dir, manifest))
}

/// Bring each part's stored STL size and bbox minimum up to date with the STL on disk,
/// so headings quote the current dimensions after a headless rebuild. Both are taken
/// from the same mesh. Saved marks are not affected: loading the manifest has already
/// pinned every bookmark to the frame it was drawn in (`backfill_frames`).
/// With `only_missing`, only parts that have no bbox minimum yet are read.
/// Best effort: a missing or unreadable STL leaves the stored values in place.
pub fn refresh_bbox_from_stl(manifest: &mut ReviewManifest, stl_dir: &Path, only_missing: bool) {
    for (stem, path) in list_stl_files(stl_dir) {
        if let Some(entry) = manifest.parts.get_mut(&stem) {
            if only_missing && entry.bbox_min_mm.is_some() {
                continue;
            }
            if let Ok(mesh) = crate::mesh::LoadedMesh::load_stl(&path) {
                entry.bbox_mm = mesh.bbox_mm;
                entry.bbox_min_mm = Some(mesh.bbox_bounds_mm().0);
                entry.triangles = mesh.triangles;
            }
        }
    }
}

/// What `list_open_fixes` (MCP) and `fixes --json` return.
pub fn fixes_json(
    manifest: &ReviewManifest,
    model_dir: &Path,
    part: Option<&str>,
    author: Option<&str>,
    only_unresolved: bool,
) -> Value {
    let fixes = manifest.open_annotations(part, author, only_unresolved);
    json!({
        "model_dir": model_dir,
        "count": fixes.len(),
        "only_unresolved": only_unresolved,
        "fixes": fixes,
    })
}

/// The marks as text, grouped by part: for a person, or an agent reading a terminal.
pub fn fixes_text(
    manifest: &ReviewManifest,
    part: Option<&str>,
    author: Option<&str>,
    only_unresolved: bool,
) -> String {
    let marks = manifest.open_annotations(part, author, only_unresolved);
    let mut out = String::new();
    let mut parts_seen: Vec<&str> = Vec::new();
    for m in &marks {
        if !parts_seen.contains(&m.part_name.as_str()) {
            parts_seen.push(m.part_name.as_str());
        }
    }
    for name in &parts_seen {
        let Some(p) = manifest.parts.get(*name) else {
            continue;
        };
        out.push_str(&format!(
            "{}  [{}]  {:.1} x {:.1} x {:.1} mm",
            name,
            p.status.key(),
            p.bbox_mm[0],
            p.bbox_mm[1],
            p.bbox_mm[2]
        ));
        if let Some(mn) = p.bbox_min_mm {
            out.push_str(&format!(
                ", STL bbox min ({:.1}, {:.1}, {:.1})",
                mn[0], mn[1], mn[2]
            ));
        }
        out.push('\n');
        for m in marks.iter().filter(|m| m.part_name == *name) {
            out.push_str(&mark_text(m));
        }
        out.push('\n');
    }
    let what = if only_unresolved { "open mark" } else { "mark" };
    out.push_str(&format!(
        "{} {}{} on {} part{}",
        marks.len(),
        what,
        if marks.len() == 1 { "" } else { "s" },
        parts_seen.len(),
        if parts_seen.len() == 1 { "" } else { "s" },
    ));
    if only_unresolved {
        let total = manifest.open_annotations(part, author, false).len();
        out.push_str(&format!(" ({} resolved; --all lists them too)", total - marks.len()));
    }
    out.push('\n');
    out
}

fn mark_text(m: &OpenAnnotation) -> String {
    let mut out = format!("  {}\n", m.headline());
    for line in m.detail_lines() {
        out.push_str(&format!("      {line}\n"));
    }
    if let Some(shot) = m.views.iter().rev().find_map(|v| v.screenshot.as_deref()) {
        out.push_str(&format!("      screenshot: {shot}\n"));
    }
    out
}

fn run_fixes(args: &[String]) -> Result<String, String> {
    let dir = dir_arg(args, &["--part", "--author"]);
    let (model_dir, stl_dir, mut manifest) = open_model(&dir)?;
    // Read-only: only fetch a bbox minimum where a part has none, to give local mm.
    refresh_bbox_from_stl(&mut manifest, &stl_dir, true);
    let part = flag_value(args, "--part");
    let author = flag_value(args, "--author");
    let only_unresolved = !has_flag(args, "--all");
    if let Some(p) = &part {
        if !manifest.parts.contains_key(p) {
            return Err(format!("part not found: {p}"));
        }
    }
    if has_flag(args, "--json") {
        let v = fixes_json(&manifest, &model_dir, part.as_deref(), author.as_deref(), only_unresolved);
        Ok(serde_json::to_string_pretty(&v).unwrap_or_default() + "\n")
    } else {
        Ok(fixes_text(&manifest, part.as_deref(), author.as_deref(), only_unresolved))
    }
}

fn run_resolve(args: &[String]) -> Result<String, String> {
    let dir = dir_arg(args, &["--id", "--note"]);
    let ids = flag_values(args, "--id")
        .iter()
        .map(|s| s.parse::<u64>().map_err(|e| format!("bad --id '{s}': {e}")))
        .collect::<Result<Vec<u64>, String>>()?;
    if ids.is_empty() {
        return Err("resolve needs --id N (repeat --id for several marks)".to_string());
    }
    let reopen = has_flag(args, "--reopen");
    let note = flag_value(args, "--note");
    let (model_dir, stl_dir, mut manifest) = open_model(&dir)?;
    // Check every id before changing anything, so a typo does not half-apply.
    let known: Vec<u64> = manifest.open_annotations(None, None, false).iter().map(|m| m.id).collect();
    let missing: Vec<String> = ids.iter().filter(|id| !known.contains(id)).map(|id| id.to_string()).collect();
    if !missing.is_empty() {
        return Err(format!(
            "no saved mark with id {} (run `part-reviewer fixes {} --all` to list them)",
            missing.join(", "),
            dir.display()
        ));
    }
    refresh_bbox_from_stl(&mut manifest, &stl_dir, false);
    let mut out = String::new();
    for id in &ids {
        let n = manifest.set_saved_resolution(*id, !reopen, note.clone())?;
        out.push_str(&format!(
            "{} id={} ({} saved view{})\n",
            if reopen { "reopened" } else { "resolved" },
            id,
            n,
            if n == 1 { "" } else { "s" }
        ));
    }
    manifest.save(&model_dir)?;
    let left = manifest.open_annotations(None, None, true).len();
    out.push_str(&format!(
        "{} open mark{} left; wrote {}\n",
        left,
        if left == 1 { "" } else { "s" },
        ReviewManifest::manifest_path(&model_dir).display()
    ));
    Ok(out)
}

fn run_reply(args: &[String]) -> Result<String, String> {
    let dir = dir_arg(args, &["--part", "--message", "--author", "--status", "--notes"]);
    let part = flag_value(args, "--part").ok_or_else(|| "reply needs --part NAME".to_string())?;
    let message =
        flag_value(args, "--message").ok_or_else(|| "reply needs --message TEXT".to_string())?;
    let status = match flag_value(args, "--status") {
        Some(s) => Some(ReviewStatus::from_str_loose(&s).ok_or_else(|| {
            format!("unknown status '{s}' (pending|approved|needs_fix|skipped)")
        })?),
        None => None,
    };
    let (model_dir, stl_dir, mut manifest) = open_model(&dir)?;
    if !manifest.parts.contains_key(&part) {
        return Err(format!("part not found: {part}"));
    }
    refresh_bbox_from_stl(&mut manifest, &stl_dir, false);
    manifest.add_agent_reply(
        &part,
        &message,
        flag_value(args, "--author").as_deref(),
        flag_value(args, "--notes").as_deref(),
        status,
    )?;
    manifest.save(&model_dir)?;
    let entry = &manifest.parts[&part];
    Ok(format!(
        "reply added to {} (status {}, {} repl{}); wrote {}\n",
        part,
        entry.status.key(),
        entry.agent_notes.len(),
        if entry.agent_notes.len() == 1 { "y" } else { "ies" },
        ReviewManifest::manifest_path(&model_dir).display()
    ))
}

/// Run one headless subcommand and return what it prints.
pub fn run(sub: &str, args: &[String]) -> Result<String, String> {
    if has_flag(args, "--help") || has_flag(args, "-h") {
        return Ok(usage().to_string());
    }
    match sub {
        "fixes" => run_fixes(args),
        "resolve" => run_resolve(args),
        "reply" => run_reply(args),
        other => Err(format!("unknown command '{other}'\n\n{}", usage())),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::manifest::{CameraState, ViewBookmark};
    use crate::markup::{Annotation, MarkupColor, MarkupKind};
    use std::fs;

    fn args(list: &[&str]) -> Vec<String> {
        list.iter().map(|s| s.to_string()).collect()
    }

    /// A model folder with a saved review holding two user marks on one part.
    fn model_with_marks(tag: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("part-reviewer-cli-{tag}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(dir.join("stl")).unwrap();
        let mark = |id: u64, note: &str, end: [f32; 3]| Annotation {
            id,
            color: MarkupColor::Orange,
            kind: MarkupKind::Arrow3D { start: [0.0, 0.0, 0.0], end },
            stroke_width: 3.8,
            note: note.to_string(),
            author: "user".to_string(),
            resolved: false,
            anchor_mm: Some([end[0] * 100.0, end[1] * 100.0 + 10.0, end[2] * 100.0 + 40.0]),
            geometry_mm: None,
            resolution: None,
        };
        let mut m = ReviewManifest::new(&dir, &dir.join("stl"));
        m.parts.insert(
            "holder".to_string(),
            PartReview {
                part_name: "holder".to_string(),
                status: ReviewStatus::NeedsFix,
                bbox_mm: [200.0, 60.0, 80.0],
                bbox_min_mm: Some([-100.0, -20.0, 0.0]),
                bookmarks: vec![ViewBookmark {
                    label: "Annotated view 1".to_string(),
                    note: String::new(),
                    camera: CameraState::default(),
                    screenshot: Some("review/snapshots/holder_01.png".to_string()),
                    annotations: vec![
                        mark(21, "wonky chamfer", [0.6, 0.3, -0.27]),
                        mark(22, "heavy wall", [-0.085, 0.12, -0.275]),
                    ],
                    measurements: vec![],
                    created_at: "2026-01-01T00:00:00+00:00".to_string(),
                    frame: None,
                }],
                ..Default::default()
            },
        );
        m.save(&dir).unwrap();
        dir
    }

    #[test]
    fn fixes_lists_each_open_mark_with_mm_geometry() {
        let dir = model_with_marks("fixes");
        let d = dir.to_string_lossy().into_owned();
        let text = run("fixes", &args(&[&d])).unwrap();
        assert!(text.contains("id=21") && text.contains("id=22"), "{text}");
        assert!(text.contains("wonky chamfer"), "{text}");
        assert!(text.contains("arrow tail (0.0, 10.0, 40.0) -> tip (60.0, 40.0, 13.0)"), "{text}");
        assert!(text.contains("local mm: arrow tail (100.0, 30.0, 40.0) -> tip (160.0, 60.0, 13.0)"), "{text}");
        assert!(text.contains("2 open marks on 1 part"), "{text}");

        let v: Value = serde_json::from_str(&run("fixes", &args(&[&d, "--json"])).unwrap()).unwrap();
        assert_eq!(v["count"], 2);
        assert_eq!(v["fixes"][0]["id"], 21);
        assert_eq!(v["fixes"][0]["geometry_mm"]["shape"], "arrow");
        assert_eq!(v["fixes"][0]["views"][0]["view_index"], 1);
        assert!(run("fixes", &args(&[&d, "--part", "nope"])).is_err());
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn resolve_and_reply_write_the_manifest_and_markdown() {
        let dir = model_with_marks("resolve");
        let d = dir.to_string_lossy().into_owned();
        // An unknown id changes nothing, not even the known one given with it.
        assert!(run("resolve", &args(&[&d, "--id", "21", "--id", "999"])).is_err());
        assert_eq!(open_model(&dir).unwrap().2.open_annotations(None, None, true).len(), 2);

        let out = run("resolve", &args(&[&d, "--id", "21", "--note", "one chamfer all round"])).unwrap();
        assert!(out.contains("resolved id=21") && out.contains("1 open mark left"), "{out}");
        let (_, _, m) = open_model(&dir).unwrap();
        let all = m.open_annotations(None, None, false);
        assert!(all[0].resolved);
        assert_eq!(all[0].note, "wonky chamfer", "the reviewer's note must survive");
        assert_eq!(all[0].resolution.as_deref(), Some("one chamfer all round"));
        assert!(!all[1].resolved);

        let text = run("fixes", &args(&[&d])).unwrap();
        assert!(!text.contains("id=21") && text.contains("id=22"), "{text}");
        assert!(run("fixes", &args(&[&d, "--all"])).unwrap().contains("resolution: one chamfer all round"));

        run("resolve", &args(&[&d, "--id", "21", "--reopen"])).unwrap();
        assert_eq!(open_model(&dir).unwrap().2.open_annotations(None, None, true).len(), 2);

        let out = run(
            "reply",
            &args(&[&d, "--part", "holder", "--message", "rebuilt", "--status", "pending", "--notes", "v3"]),
        )
        .unwrap();
        assert!(out.contains("status pending"), "{out}");
        let (_, _, m) = open_model(&dir).unwrap();
        let p = &m.parts["holder"];
        assert_eq!(p.status, ReviewStatus::Pending);
        assert_eq!(p.notes, "v3");
        assert_eq!(p.agent_notes.len(), 1);
        assert_eq!(p.agent_notes[0].author, "Agent");
        assert_eq!(p.agent_notes[0].message, "rebuilt");
        let md = fs::read_to_string(ReviewManifest::markdown_path(&dir)).unwrap();
        assert!(md.contains("*Agent*: rebuilt") && md.contains("## Pending Review"), "{md}");
        assert!(run("reply", &args(&[&d, "--part", "nope", "--message", "x"])).is_err());
        assert!(run("reply", &args(&[&d, "--part", "holder", "--message", "x", "--status", "done"])).is_err());
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn an_unreadable_manifest_is_an_error_not_an_empty_review() {
        let dir = model_with_marks("broken");
        fs::write(ReviewManifest::manifest_path(&dir), "{ not json").unwrap();
        let d = dir.to_string_lossy().into_owned();
        assert!(run("fixes", &args(&[&d])).is_err());
        assert!(run("reply", &args(&[&d, "--part", "holder", "--message", "x"])).is_err());
        assert_eq!(fs::read_to_string(ReviewManifest::manifest_path(&dir)).unwrap(), "{ not json");
        let _ = fs::remove_dir_all(&dir);
    }
}
