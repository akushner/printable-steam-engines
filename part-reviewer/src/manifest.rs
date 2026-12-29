use crate::markup::{Annotation, GeometryMm, MarkupColor, Measurement3D, MeshFrame, SURFACE_LIFT};
use chrono::Utc;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, Default)]
#[serde(rename_all = "snake_case")]
pub enum ReviewStatus {
    #[default]
    Pending,
    Approved,
    NeedsFix,
    Skipped,
}

#[allow(dead_code)]
impl ReviewStatus {
    pub fn label(self) -> &'static str {
        match self {
            ReviewStatus::Pending => "Pending",
            ReviewStatus::Approved => "Approved",
            ReviewStatus::NeedsFix => "Needs Fix",
            ReviewStatus::Skipped => "Skipped",
        }
    }

    /// The snake_case name used in the manifest and on the command line.
    pub fn key(self) -> &'static str {
        match self {
            ReviewStatus::Pending => "pending",
            ReviewStatus::Approved => "approved",
            ReviewStatus::NeedsFix => "needs_fix",
            ReviewStatus::Skipped => "skipped",
        }
    }

    pub fn from_str_loose(s: &str) -> Option<Self> {
        match s.trim().to_lowercase().replace('-', "_").as_str() {
            "approved" | "ok" => Some(ReviewStatus::Approved),
            "needs_fix" | "fix" => Some(ReviewStatus::NeedsFix),
            "pending" => Some(ReviewStatus::Pending),
            "skipped" | "skip" => Some(ReviewStatus::Skipped),
            _ => None,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct CameraState {
    pub yaw: f32,
    pub pitch: f32,
    pub distance: f32,
    pub pan: [f32; 3],
    pub ortho: bool,
}

impl Default for CameraState {
    fn default() -> Self {
        Self {
            yaw: 0.65,
            pitch: 0.45,
            distance: 2.6,
            pan: [0.0, 0.0, 0.0],
            ortho: false,
        }
    }
}

impl CameraState {
    /// The same view, to within what the eye can tell.
    pub fn close_to(&self, other: &CameraState) -> bool {
        let eps = 1e-4_f32;
        self.ortho == other.ortho
            && (self.yaw - other.yaw).abs() < eps
            && (self.pitch - other.pitch).abs() < eps
            && (self.distance - other.distance).abs() < eps
            && (0..3).all(|i| (self.pan[i] - other.pan[i]).abs() < eps)
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ViewBookmark {
    pub label: String,
    pub note: String,
    pub camera: CameraState,
    pub screenshot: Option<String>,
    #[serde(default)]
    pub annotations: Vec<Annotation>,
    #[serde(default)]
    pub measurements: Vec<Measurement3D>,
    pub created_at: String,
    /// Frame of the STL this view was captured on: the camera pan and the mark shapes
    /// are in its normalised units. Bookmarks saved by older builds have none; it is
    /// worked out again on load where the saved marks allow it (`backfill_frames`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub frame: Option<MeshFrame>,
}

impl ViewBookmark {
    /// Does this bookmark already hold exactly this view: the same camera, the same
    /// marks with the same content, the same rulers?
    pub fn same_view(
        &self,
        camera: &CameraState,
        annotations: &[Annotation],
        measurements: &[Measurement3D],
    ) -> bool {
        self.camera.close_to(camera)
            && self.annotations.len() == annotations.len()
            && self.measurements.len() == measurements.len()
            && self
                .annotations
                .iter()
                .zip(annotations)
                .all(|(a, b)| a.same_content(b))
            && self.measurements.iter().zip(measurements).all(|(a, b)| a == b)
    }

    /// "Annotated view 3" / "View 3": a label the reviewer never typed.
    fn has_auto_label(&self) -> bool {
        let rest = self
            .label
            .strip_prefix("Annotated view ")
            .or_else(|| self.label.strip_prefix("View "));
        rest.map(|r| !r.is_empty() && r.chars().all(|c| c.is_ascii_digit()))
            .unwrap_or(false)
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct AgentNote {
    pub author: String,
    pub message: String,
    pub created_at: String,
}

/// Who a reply is from when nobody says.
pub const DEFAULT_REPLY_AUTHOR: &str = "Agent";

/// One step in a guided AI/human review walkthrough agenda.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgendaItem {
    pub title: String,
    pub part_name: String,
    #[serde(default)]
    pub talking_points: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub preset: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub camera: Option<CameraState>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slice_axis: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slice_pos: Option<f32>,
    #[serde(default)]
    pub slice_flip: bool,
    #[serde(default)]
    pub annotations: Vec<Annotation>,
    #[serde(default)]
    pub measurements: Vec<Measurement3D>,
}

/// One saved view a mark appears in.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct MarkView {
    pub bookmark_label: String,
    pub screenshot: Option<String>,
    /// 1-based index inside the bookmark, matching the badge burned into the screenshot.
    pub view_index: usize,
}

/// One saved review mark, flattened for agent triage: the headless extraction shape.
/// A mark saved in several views (the same view captured twice, or the same marks seen
/// from another angle) is listed once, with every view it appears in. It carries the
/// persistent `id` (what `resolve` / `update_saved_annotation` need), the reviewer's
/// note, and the drawn shape in real STL millimetres and in part-local millimetres
/// (STL mm minus the STL bounding-box minimum), without the raw freehand point lists.
#[derive(Debug, Clone, Serialize)]
pub struct OpenAnnotation {
    pub part_name: String,
    pub status: ReviewStatus,
    /// Persistent annotation id, stable across saves and the key for updates.
    pub id: u64,
    pub author: String,
    pub color: String,
    pub shape: String,
    pub note: String,
    pub resolved: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub resolution: Option<String>,
    /// Every saved view this mark is in, in manifest order.
    pub views: Vec<MarkView>,
    /// The first of `views`, kept at the top level for older callers.
    pub bookmark_label: String,
    pub screenshot: Option<String>,
    pub view_index: usize,
    pub anchor_mm: Option<[f32; 3]>,
    /// Anchor relative to the STL bounding-box minimum, when that minimum is known.
    pub anchor_rel_bbox_min_mm: Option<[f32; 3]>,
    /// The drawn shape in STL mm.
    pub geometry_mm: Option<GeometryMm>,
    /// The drawn shape relative to the STL bounding-box minimum (part-local mm).
    pub geometry_rel_bbox_min_mm: Option<GeometryMm>,
    /// The bounding-box minimum the part-local values were measured from.
    pub bbox_min_mm: Option<[f32; 3]>,
}

impl OpenAnnotation {
    fn state_tag(&self) -> &'static str {
        if self.resolved {
            "[RESOLVED]"
        } else {
            "[OPEN]"
        }
    }

    /// `Mark id=5222 (view #1) [OPEN] [user] (blue circle @ (60.2, 40.0, 13.5) mm): note`
    pub fn headline(&self) -> String {
        let loc = self
            .anchor_mm
            .map(|p| format!(" @ ({:.1}, {:.1}, {:.1}) mm", p[0], p[1], p[2]))
            .unwrap_or_default();
        let mut out = format!(
            "Mark id={} (view #{}) {} [{}] ({} {}{})",
            self.id,
            self.view_index,
            self.state_tag(),
            self.author,
            self.color,
            self.shape,
            loc
        );
        if !self.note.trim().is_empty() {
            out.push_str(": ");
            out.push_str(self.note.trim());
        }
        out
    }

    /// The lines under a headline: shape in STL mm and part-local mm, the views the mark
    /// is in when there is more than one, and how it was resolved.
    pub fn detail_lines(&self) -> Vec<String> {
        let mut out = Vec::new();
        if let Some(g) = &self.geometry_mm {
            out.push(format!("STL mm: {}", g.summary()));
        }
        if let Some(g) = &self.geometry_rel_bbox_min_mm {
            out.push(format!("local mm: {}", g.summary()));
        }
        if self.views.len() > 1 {
            let views: Vec<String> = self
                .views
                .iter()
                .map(|v| format!("{} (#{})", v.bookmark_label, v.view_index))
                .collect();
            out.push(format!("seen in: {}", views.join(", ")));
        }
        if let Some(r) = self.resolution.as_deref().filter(|r| !r.trim().is_empty()) {
            out.push(format!("resolution: {}", r.trim()));
        }
        out
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct PartReview {
    pub part_name: String,
    pub stl_path: String,
    pub status: ReviewStatus,
    pub notes: String,
    pub bbox_mm: [f32; 3],
    /// STL bounding-box minimum in mm, when a loaded mesh has provided it.
    /// `anchor_mm` values are in STL file coordinates, so this is what an agent
    /// needs to map a mark back into a part-local frame. Older manifests omit it.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub bbox_min_mm: Option<[f32; 3]>,
    pub triangles: usize,
    pub bookmarks: Vec<ViewBookmark>,
    #[serde(default)]
    pub agent_notes: Vec<AgentNote>,
    pub updated_at: String,
}

impl PartReview {
    /// Saved marks still open on this part, each id counted once however many views
    /// hold it.
    pub fn open_mark_count(&self) -> usize {
        let mut open: Vec<u64> = Vec::new();
        let mut closed: Vec<u64> = Vec::new();
        // A mark's last saved copy says whether it is resolved.
        for a in self.bookmarks.iter().flat_map(|b| b.annotations.iter()) {
            open.retain(|id| *id != a.id);
            closed.retain(|id| *id != a.id);
            if a.resolved {
                closed.push(a.id);
            } else {
                open.push(a.id);
            }
        }
        open.len()
    }
}

/// The frame a bookmark's normalised coordinates were made in: the one saved with it,
/// or for older bookmarks one that provably fits its marks. Each mark anchor and ruler
/// end was saved both normalised and in mm, so a candidate frame can be checked against
/// them. The part's stored bbox is tried first; when the STL has been rebuilt since (so
/// that bbox no longer fits), the frame is solved from the marks themselves.
fn bookmark_frame(part: &PartReview, bm: &ViewBookmark) -> Option<MeshFrame> {
    if bm.frame.is_some() {
        return bm.frame;
    }
    // (normalised, mm, exact): AI-placed marks keep the mm they were asked for while
    // the drawn shape is lifted off the surface, so they only fit to within that lift.
    let mut pairs: Vec<([f32; 3], [f32; 3], bool)> = Vec::new();
    for a in &bm.annotations {
        if let (Some(w), Some(mm)) = (a.kind.world_anchor(), a.anchor_mm) {
            pairs.push((w.to_array(), mm, !a.author.eq_ignore_ascii_case("ai")));
        }
    }
    for m in &bm.measurements {
        pairs.push((m.start_norm, m.start_mm, true));
        pairs.push((m.end_norm, m.end_mm, true));
    }
    let fits = |f: &MeshFrame| {
        pairs.iter().all(|(n, mm, exact)| {
            let got = f.to_mm(*n);
            let err = (0..3).map(|i| (got[i] - mm[i]).powi(2)).sum::<f32>().sqrt();
            let tol = if *exact { 0.1 } else { 0.15 + SURFACE_LIFT / f.scale.max(1e-9) };
            err <= tol
        })
    };
    if let Some(f) = part
        .bbox_min_mm
        .and_then(|mn| MeshFrame::from_bbox(part.bbox_mm, mn))
    {
        if fits(&f) {
            return Some(f);
        }
    }
    let exact: Vec<([f32; 3], [f32; 3])> = pairs
        .iter()
        .filter(|p| p.2)
        .map(|p| (p.0, p.1))
        .collect();
    MeshFrame::solve_from_pairs(&exact).filter(|f| fits(f))
}

/// Every mark saved on a part, one entry per id, in order of first appearance.
/// The content (note, resolved, shape) is that of the mark's last saved copy.
fn part_marks(p: &PartReview) -> Vec<OpenAnnotation> {
    let mut out: Vec<OpenAnnotation> = Vec::new();
    for bm in &p.bookmarks {
        let frame = bookmark_frame(p, bm);
        let bbox_min = frame.and_then(|f| f.bbox_min_mm()).or(p.bbox_min_mm);
        for (i, ann) in bm.annotations.iter().enumerate() {
            let view = MarkView {
                bookmark_label: bm.label.clone(),
                screenshot: bm.screenshot.clone(),
                view_index: i + 1,
            };
            let geometry = ann
                .geometry_mm
                .clone()
                .or_else(|| frame.and_then(|f| ann.kind.geometry_mm(&f)));
            let anchor = ann.anchor_mm.or_else(|| {
                frame.and_then(|f| ann.kind.world_anchor().map(|w| f.to_mm(w.to_array())))
            });
            let rel = |a: [f32; 3], mn: [f32; 3]| [a[0] - mn[0], a[1] - mn[1], a[2] - mn[2]];
            if let Some(existing) = out.iter_mut().find(|o| o.id == ann.id) {
                existing.views.push(view);
                existing.author = ann.author.clone();
                existing.color = ann.color.name().to_string();
                existing.shape = ann.kind.shape_name().to_string();
                existing.note = ann.note.clone();
                existing.resolved = ann.resolved;
                existing.resolution = ann.resolution.clone();
                existing.anchor_mm = anchor;
                existing.anchor_rel_bbox_min_mm = anchor.zip(bbox_min).map(|(a, mn)| rel(a, mn));
                existing.geometry_rel_bbox_min_mm =
                    geometry.as_ref().zip(bbox_min).map(|(g, mn)| g.relative_to(mn));
                existing.geometry_mm = geometry;
                existing.bbox_min_mm = bbox_min;
                continue;
            }
            out.push(OpenAnnotation {
                part_name: p.part_name.clone(),
                status: p.status,
                id: ann.id,
                author: ann.author.clone(),
                color: ann.color.name().to_string(),
                shape: ann.kind.shape_name().to_string(),
                note: ann.note.clone(),
                resolved: ann.resolved,
                resolution: ann.resolution.clone(),
                bookmark_label: view.bookmark_label.clone(),
                screenshot: view.screenshot.clone(),
                view_index: view.view_index,
                views: vec![view],
                anchor_mm: anchor,
                anchor_rel_bbox_min_mm: anchor.zip(bbox_min).map(|(a, mn)| rel(a, mn)),
                geometry_rel_bbox_min_mm: geometry
                    .as_ref()
                    .zip(bbox_min)
                    .map(|(g, mn)| g.relative_to(mn)),
                geometry_mm: geometry,
                bbox_min_mm: bbox_min,
            });
        }
    }
    out
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ReviewManifest {
    pub version: u32,
    pub model_dir: String,
    pub stl_dir: String,
    pub updated_at: String,
    pub parts: BTreeMap<String, PartReview>,
    #[serde(default)]
    pub agenda: Vec<AgendaItem>,
}

/// Legacy file-based focus command (kept for backwards compatibility alongside live TCP IPC).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FocusCommand {
    pub part_name: String,
    pub camera: Option<CameraState>,
    pub preset: Option<String>,
    pub timestamp: String,
}

/// Pretty JSON with every array of plain numbers on one line. `serde_json`'s pretty
/// printer gives each number a line of its own, which turns one freehand stroke into
/// five hundred lines; here a 3D point is one line. The output is still ordinary JSON.
pub fn compact_number_arrays(pretty: &str) -> String {
    fn is_number(s: &str) -> bool {
        s.starts_with(|c: char| c.is_ascii_digit() || c == '-') && s.parse::<f64>().is_ok()
    }
    let lines: Vec<&str> = pretty.lines().collect();
    let mut out = String::with_capacity(pretty.len());
    let mut i = 0;
    while i < lines.len() {
        let line = lines[i];
        // A line can only end in `[` where an array opens: a string value ends in `"`.
        if line.trim_end().ends_with('[') {
            let mut j = i + 1;
            while j < lines.len() && is_number(lines[j].trim().trim_end_matches(',')) {
                j += 1;
            }
            if j > i + 1 && j < lines.len() {
                let close = lines[j].trim();
                if close == "]" || close == "]," {
                    let nums: Vec<&str> = lines[i + 1..j]
                        .iter()
                        .map(|l| l.trim().trim_end_matches(','))
                        .collect();
                    out.push_str(line.trim_end());
                    out.push_str(&nums.join(", "));
                    out.push_str(close);
                    out.push('\n');
                    i = j + 1;
                    continue;
                }
            }
        }
        out.push_str(line);
        out.push('\n');
        i += 1;
    }
    if !pretty.ends_with('\n') {
        out.pop();
    }
    out
}

impl ReviewManifest {
    pub fn new(model_dir: &Path, stl_dir: &Path) -> Self {
        Self {
            version: 1,
            model_dir: model_dir.to_string_lossy().into_owned(),
            stl_dir: stl_dir.to_string_lossy().into_owned(),
            updated_at: Utc::now().to_rfc3339(),
            parts: BTreeMap::new(),
            agenda: Vec::new(),
        }
    }

    pub fn review_dir(model_dir: &Path) -> PathBuf {
        model_dir.join("review")
    }

    pub fn manifest_path(model_dir: &Path) -> PathBuf {
        Self::review_dir(model_dir).join("review-manifest.json")
    }

    pub fn markdown_path(model_dir: &Path) -> PathBuf {
        Self::review_dir(model_dir).join("REVIEW.md")
    }

    #[allow(dead_code)]
    pub fn snapshots_dir(model_dir: &Path) -> PathBuf {
        Self::review_dir(model_dir).join("snapshots")
    }

    pub fn command_path(model_dir: &Path) -> PathBuf {
        Self::review_dir(model_dir).join(".review-command.json")
    }

    pub fn ipc_info_path(model_dir: &Path) -> PathBuf {
        Self::review_dir(model_dir).join(".reviewer-ipc.json")
    }

    /// Read the manifest that is on disk. `Ok(None)` when there is none yet; an error
    /// when there is one that cannot be read (it may be half written), so a caller
    /// never mistakes a bad read for an empty review.
    pub fn load(model_dir: &Path, stl_dir: &Path) -> Result<Option<Self>, String> {
        let path = Self::manifest_path(model_dir);
        let raw = match fs::read_to_string(&path) {
            Ok(r) => r,
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(None),
            Err(e) => return Err(format!("read {}: {e}", path.display())),
        };
        let mut m = serde_json::from_str::<ReviewManifest>(&raw)
            .map_err(|e| format!("parse {}: {e}", path.display()))?;
        m.model_dir = model_dir.to_string_lossy().into_owned();
        m.stl_dir = stl_dir.to_string_lossy().into_owned();
        m.backfill_frames();
        Ok(Some(m))
    }

    pub fn load_or_create(model_dir: &Path, stl_dir: &Path) -> Self {
        match Self::load(model_dir, stl_dir) {
            Ok(Some(m)) => m,
            _ => Self::new(model_dir, stl_dir),
        }
    }

    /// The manifest as it is written to disk.
    pub fn to_json(&self) -> Result<String, String> {
        let json = serde_json::to_string_pretty(self).map_err(|e| e.to_string())?;
        Ok(compact_number_arrays(&json))
    }

    pub fn save(&mut self, model_dir: &Path) -> Result<(), String> {
        self.updated_at = Utc::now().to_rfc3339();
        let rev_dir = Self::review_dir(model_dir);
        fs::create_dir_all(&rev_dir).map_err(|e| format!("mkdir {}: {e}", rev_dir.display()))?;
        let json = self.to_json()?;
        // Write beside the file and rename over it, so a reader (the live GUI watching
        // for external edits, an agent) never sees a half-written manifest.
        let path = Self::manifest_path(model_dir);
        let tmp = rev_dir.join(format!(".review-manifest.json.tmp{}", std::process::id()));
        fs::write(&tmp, json).map_err(|e| e.to_string())?;
        if let Err(e) = fs::rename(&tmp, &path) {
            let _ = fs::remove_file(&tmp);
            return Err(format!("write {}: {e}", path.display()));
        }
        fs::write(Self::markdown_path(model_dir), self.to_markdown()).map_err(|e| e.to_string())?;
        Ok(())
    }

    /// Give bookmarks saved by older builds the frame their coordinates were made in
    /// (see `bookmark_frame`), and their marks the mm anchor and geometry they lack.
    /// Run on every load, before anything can change a part's stored bbox, so a later
    /// rebuild of the STL cannot cut old marks off from their millimetres.
    pub fn backfill_frames(&mut self) -> usize {
        let mut filled = 0;
        for p in self.parts.values_mut() {
            let frames: Vec<Option<MeshFrame>> =
                p.bookmarks.iter().map(|bm| bookmark_frame(p, bm)).collect();
            for (bm, frame) in p.bookmarks.iter_mut().zip(frames) {
                if bm.frame.is_none() && frame.is_some() {
                    bm.frame = frame;
                    filled += 1;
                }
                if let Some(f) = bm.frame {
                    for a in &mut bm.annotations {
                        a.ensure_mm(&f);
                    }
                }
            }
        }
        filled
    }

    /// Drop bookmarks that repeat an earlier one of the same part exactly (same camera,
    /// same marks, same rulers): what clicking "save view" twice used to leave behind.
    /// The first is kept; a label or note typed only on the copy moves onto it. Returns
    /// the screenshots of the dropped copies that no remaining bookmark refers to.
    pub fn dedupe_bookmarks(&mut self) -> Vec<String> {
        let mut dropped: Vec<String> = Vec::new();
        for p in self.parts.values_mut() {
            let mut kept: Vec<ViewBookmark> = Vec::with_capacity(p.bookmarks.len());
            for bm in std::mem::take(&mut p.bookmarks) {
                if let Some(first) = kept
                    .iter_mut()
                    .find(|k| k.same_view(&bm.camera, &bm.annotations, &bm.measurements))
                {
                    if first.has_auto_label() && !bm.has_auto_label() {
                        first.label = bm.label.clone();
                    }
                    if first.note.trim().is_empty() && !bm.note.trim().is_empty() {
                        first.note = bm.note.clone();
                    }
                    if first.screenshot.is_none() {
                        first.screenshot = bm.screenshot.clone();
                    } else if let Some(s) = bm.screenshot {
                        dropped.push(s);
                    }
                    p.updated_at = Utc::now().to_rfc3339();
                } else {
                    kept.push(bm);
                }
            }
            p.bookmarks = kept;
        }
        dropped.retain(|s| !self.screenshot_in_use(s));
        dropped.sort();
        dropped.dedup();
        dropped
    }

    /// Is this screenshot path referred to by any bookmark of any part?
    pub fn screenshot_in_use(&self, rel: &str) -> bool {
        self.parts
            .values()
            .any(|p| p.bookmarks.iter().any(|b| b.screenshot.as_deref() == Some(rel)))
    }

    pub fn to_markdown(&self) -> String {
        let mut out = String::new();
        out.push_str("# Part Review Manifest\n\n");
        out.push_str(&format!("- **Model:** `{}`\n", self.model_dir));
        out.push_str(&format!("- **Updated:** `{}`\n", self.updated_at));
        let total = self.parts.len();
        let approved = self.parts.values().filter(|p| p.status == ReviewStatus::Approved).count();
        let needs_fix = self.parts.values().filter(|p| p.status == ReviewStatus::NeedsFix).count();
        let pending = self.parts.values().filter(|p| p.status == ReviewStatus::Pending).count();
        out.push_str(&format!(
            "- **Summary:** {} total | {} approved | {} needs fix | {} pending\n",
            total, approved, needs_fix, pending
        ));
        let all_marks = self.open_annotations(None, None, false);
        let open_marks = all_marks.iter().filter(|m| !m.resolved).count();
        let open_user = all_marks
            .iter()
            .filter(|m| !m.resolved && m.author.eq_ignore_ascii_case("user"))
            .count();
        out.push_str(&format!(
            "- **Marks:** {} open ({} from the reviewer) | {} resolved\n\n",
            open_marks,
            open_user,
            all_marks.len() - open_marks
        ));

        if !self.agenda.is_empty() {
            out.push_str("## Walkthrough Agenda\n\n");
            for (i, item) in self.agenda.iter().enumerate() {
                out.push_str(&format!(
                    "{}. **{}** (`{}`)",
                    i + 1,
                    item.title,
                    item.part_name
                ));
                if !item.talking_points.trim().is_empty() {
                    out.push_str(&format!(" — {}", item.talking_points.trim()));
                }
                out.push('\n');
            }
            out.push('\n');
        }

        let mut sections = [
            (ReviewStatus::NeedsFix, "## Action Items — Needs Fix"),
            (ReviewStatus::Pending, "## Pending Review"),
            (ReviewStatus::Approved, "## Approved"),
            (ReviewStatus::Skipped, "## Skipped"),
        ];

        for (status, heading) in &mut sections {
            let items: Vec<&PartReview> = self
                .parts
                .values()
                .filter(|p| p.status == *status)
                .collect();
            if items.is_empty() {
                continue;
            }
            out.push_str(heading);
            out.push_str("\n\n");
            for p in items {
                out.push_str(&format!(
                    "### `{}` ({:.1} × {:.1} × {:.1} mm / {:.2} × {:.2} × {:.2} in)\n",
                    p.part_name,
                    p.bbox_mm[0],
                    p.bbox_mm[1],
                    p.bbox_mm[2],
                    p.bbox_mm[0] / 25.4,
                    p.bbox_mm[1] / 25.4,
                    p.bbox_mm[2] / 25.4,
                ));
                if !p.notes.trim().is_empty() {
                    out.push('\n');
                    out.push_str(p.notes.trim());
                    out.push('\n');
                }
                if let Some(mn) = p.bbox_min_mm {
                    out.push_str(&format!(
                        "\nSTL bbox min: ({:.1}, {:.1}, {:.1}) mm (mark anchors are in STL mm; subtract this to get part-local mm)\n",
                        mn[0], mn[1], mn[2]
                    ));
                }

                // Every mark once, open ones first, whatever number of views it is in.
                let mut marks = part_marks(p);
                if !marks.is_empty() {
                    marks.sort_by_key(|m| m.resolved);
                    let open = marks.iter().filter(|m| !m.resolved).count();
                    out.push_str(&format!(
                        "\n**Marks:** {} open, {} resolved (STL mm; \"local mm\" is measured from the STL bbox min of the STL the mark was drawn on)\n",
                        open,
                        marks.len() - open
                    ));
                    for m in &marks {
                        out.push_str(&format!("- {}\n", m.headline()));
                        for line in m.detail_lines() {
                            out.push_str(&format!("  - {line}\n"));
                        }
                    }
                }

                if !p.bookmarks.is_empty() {
                    out.push_str("\n**View Bookmarks:**\n");
                    for bm in &p.bookmarks {
                        let shot = bm
                            .screenshot
                            .as_deref()
                            .map(|s| format!(" — `{}`", s))
                            .unwrap_or_default();
                        out.push_str(&format!(
                            "- **{}** (yaw {:.2}, pitch {:.2}, ortho={}): {}{}\n",
                            bm.label, bm.camera.yaw, bm.camera.pitch, bm.camera.ortho, bm.note, shot
                        ));
                        if !bm.annotations.is_empty() {
                            // The notes are in the Marks list above; here only which
                            // badge number in this screenshot is which mark.
                            let refs: Vec<String> = bm
                                .annotations
                                .iter()
                                .enumerate()
                                .map(|(i, a)| {
                                    format!(
                                        "#{} = id={}{}",
                                        i + 1,
                                        a.id,
                                        if a.resolved { " (resolved)" } else { "" }
                                    )
                                })
                                .collect();
                            out.push_str(&format!("  - Badges: {}\n", refs.join(", ")));
                        }
                        if !bm.measurements.is_empty() {
                            for m in &bm.measurements {
                                out.push_str(&format!(
                                    "  - Ruler: {} (from ({:.1}, {:.1}, {:.1}) to ({:.1}, {:.1}, {:.1}) mm)\n",
                                    m.formatted_label(),
                                    m.start_mm[0],
                                    m.start_mm[1],
                                    m.start_mm[2],
                                    m.end_mm[0],
                                    m.end_mm[1],
                                    m.end_mm[2],
                                ));
                            }
                        }
                        if let Some(s) = bm.screenshot.as_deref() {
                            let rel_img = s.strip_prefix("review/").unwrap_or(s);
                            out.push_str(&format!("  ![{}]({})\n", bm.label, rel_img));
                        }
                    }
                }
                if !p.agent_notes.is_empty() {
                    out.push_str("\n**Agent Notes:**\n");
                    for an in &p.agent_notes {
                        out.push_str(&format!("- *{}*: {}\n", an.author, an.message));
                    }
                }
                out.push('\n');
            }
        }
        out
    }

    /// Saved marks flattened for agent triage, one entry per mark id per part, without
    /// freehand point lists. With `only_unresolved`, resolved marks are dropped.
    /// `author` filters loosely (`"user"`, `"ai"`, ...); `part_name` restricts to one part.
    pub fn open_annotations(
        &self,
        part_name: Option<&str>,
        author: Option<&str>,
        only_unresolved: bool,
    ) -> Vec<OpenAnnotation> {
        let mut out = Vec::new();
        for p in self.parts.values() {
            if let Some(want) = part_name {
                if p.part_name != want {
                    continue;
                }
            }
            for m in part_marks(p) {
                if only_unresolved && m.resolved {
                    continue;
                }
                if let Some(want) = author {
                    if !m.author.eq_ignore_ascii_case(want) {
                        continue;
                    }
                }
                out.push(m);
            }
        }
        out
    }

    /// Apply `f` to every saved copy of the mark with this id; returns how many copies.
    fn for_each_saved_mark(&mut self, id: u64, mut f: impl FnMut(&mut Annotation)) -> usize {
        let mut matched = 0usize;
        for p in self.parts.values_mut() {
            let mut touched = false;
            for bm in &mut p.bookmarks {
                for ann in &mut bm.annotations {
                    if ann.id == id {
                        f(ann);
                        matched += 1;
                        touched = true;
                    }
                }
            }
            if touched {
                p.updated_at = Utc::now().to_rfc3339();
            }
        }
        matched
    }

    /// Update a saved bookmark annotation by persistent id, in the manifest itself.
    /// This is the headless counterpart of the live-GUI update: it works with no
    /// window running, which is how an agent closes a fix after rebuilding a part.
    /// The same id can legitimately appear in more than one bookmark when the same
    /// marks were captured from two angles, so every copy is updated and the count
    /// is returned.
    pub fn update_saved_annotation(
        &mut self,
        id: u64,
        note: Option<String>,
        color: Option<MarkupColor>,
        resolved: Option<bool>,
    ) -> Result<usize, String> {
        let matched = self.for_each_saved_mark(id, |ann| {
            if let Some(n) = &note {
                ann.note = n.clone();
            }
            if let Some(c) = color {
                ann.color = c;
            }
            if let Some(r) = resolved {
                ann.resolved = r;
            }
        });
        if matched == 0 {
            Err(format!(
                "saved annotation id {id} not found in any bookmark (live-only marks must be captured first)"
            ))
        } else {
            Ok(matched)
        }
    }

    /// Resolve (or reopen) a saved mark by id, optionally recording how it was fixed.
    /// The reviewer's own note is left alone: the fix description goes in `resolution`.
    /// Reopening clears the resolution unless a new one is given.
    pub fn set_saved_resolution(
        &mut self,
        id: u64,
        resolved: bool,
        resolution: Option<String>,
    ) -> Result<usize, String> {
        let matched = self.for_each_saved_mark(id, |ann| {
            ann.resolved = resolved;
            match &resolution {
                Some(r) => ann.resolution = Some(r.clone()).filter(|r| !r.trim().is_empty()),
                None if !resolved => ann.resolution = None,
                None => {}
            }
        });
        if matched == 0 {
            Err(format!(
                "saved annotation id {id} not found in any bookmark (live-only marks must be captured first)"
            ))
        } else {
            Ok(matched)
        }
    }

    /// Attach a reply to a part, optionally replacing its critique notes and setting
    /// its status in the same step (how a fixed part is handed back for re-review).
    pub fn add_agent_reply(
        &mut self,
        part: &str,
        message: &str,
        author: Option<&str>,
        notes: Option<&str>,
        status: Option<ReviewStatus>,
    ) -> Result<(), String> {
        let entry = self
            .parts
            .get_mut(part)
            .ok_or_else(|| format!("part not found: {part}"))?;
        if let Some(n) = notes {
            entry.notes = n.to_string();
        }
        if let Some(s) = status {
            entry.status = s;
        }
        entry.agent_notes.push(AgentNote {
            author: author
                .map(str::trim)
                .filter(|a| !a.is_empty())
                .unwrap_or(DEFAULT_REPLY_AUTHOR)
                .to_string(),
            message: message.to_string(),
            created_at: Utc::now().to_rfc3339(),
        });
        entry.updated_at = Utc::now().to_rfc3339();
        Ok(())
    }
}

/// Next `stem_NN.png` snapshot index for a part: one past the highest index any
/// bookmark still references, so a capture never reuses (and overwrites) a file
/// that a surviving bookmark points at after another bookmark was deleted.
pub fn next_snapshot_index(bookmarks: &[ViewBookmark], stem: &str) -> usize {
    let prefix = format!("{stem}_");
    let mut max_seen = 0usize;
    for bm in bookmarks {
        if let Some(s) = bm.screenshot.as_deref() {
            let file = s.rsplit('/').next().unwrap_or(s);
            if let Some(rest) = file.strip_prefix(&prefix) {
                if let Some(num) = rest.strip_suffix(".png") {
                    if let Ok(n) = num.parse::<usize>() {
                        max_seen = max_seen.max(n);
                    }
                }
            }
        }
    }
    max_seen + 1
}

/// Resolve a user-provided directory into (model_dir, stl_dir).
pub fn resolve_model_dirs(input: &Path) -> (PathBuf, PathBuf) {
    let stl_sub = input.join("stl");
    if stl_sub.is_dir() && has_stl_files(&stl_sub) {
        return (input.to_path_buf(), stl_sub);
    }
    if input.is_dir() && has_stl_files(input) {
        let model = if input.file_name().and_then(|s| s.to_str()) == Some("stl") {
            input.parent().unwrap_or(input).to_path_buf()
        } else {
            input.to_path_buf()
        };
        return (model, input.to_path_buf());
    }
    (input.to_path_buf(), stl_sub)
}

pub fn has_stl_files(dir: &Path) -> bool {
    fs::read_dir(dir)
        .ok()
        .map(|rd| {
            rd.filter_map(|e| e.ok()).any(|e| {
                e.path()
                    .extension()
                    .and_then(|x| x.to_str())
                    .map(|x| x.eq_ignore_ascii_case("stl"))
                    .unwrap_or(false)
            })
        })
        .unwrap_or(false)
}

pub fn list_stl_files(stl_dir: &Path) -> Vec<(String, PathBuf)> {
    let mut items = Vec::new();
    if let Ok(rd) = fs::read_dir(stl_dir) {
        for entry in rd.filter_map(|e| e.ok()) {
            let path = entry.path();
            if path
                .extension()
                .and_then(|x| x.to_str())
                .map(|x| x.eq_ignore_ascii_case("stl"))
                .unwrap_or(false)
            {
                if let Some(stem) = path.file_stem().and_then(|s| s.to_str()) {
                    items.push((stem.to_string(), path));
                }
            }
        }
    }
    items.sort_by(|a, b| a.0.cmp(&b.0));
    items
}

/// Discover sibling model folders containing an `stl/` directory under a workspace root.
pub fn discover_model_folders(root: &Path) -> Vec<PathBuf> {
    let mut found = Vec::new();
    if let Ok(rd) = fs::read_dir(root) {
        for entry in rd.filter_map(|e| e.ok()) {
            let p = entry.path();
            if p.is_dir() && has_stl_files(&p.join("stl")) {
                found.push(p);
            } else if p.is_dir() {
                if let Ok(sub) = fs::read_dir(&p) {
                    for s in sub.filter_map(|e| e.ok()) {
                        let sp = s.path();
                        if sp.is_dir() && has_stl_files(&sp.join("stl")) {
                            found.push(sp);
                        }
                    }
                }
            }
        }
    }
    found.sort();
    found
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::markup::{MarkupColor, MarkupKind};

    fn user_mark(id: u64) -> Annotation {
        Annotation {
            id,
            color: MarkupColor::Red,
            kind: MarkupKind::Ellipse3D {
                center: [0.0; 3],
                axis_u: [0.1, 0.0, 0.0],
                axis_v: [0.0, 0.1, 0.0],
            },
            stroke_width: 3.8,
            note: "remove the wings".to_string(),
            author: "user".to_string(),
            resolved: false,
            anchor_mm: Some([103.0, -15.0, 40.0]),
            geometry_mm: None,
            resolution: None,
        }
    }

    fn bookmark(label: &str, shot: &str, anns: Vec<Annotation>) -> ViewBookmark {
        ViewBookmark {
            label: label.to_string(),
            note: String::new(),
            camera: CameraState::default(),
            screenshot: Some(shot.to_string()),
            annotations: anns,
            measurements: vec![],
            created_at: "2026-01-01T00:00:00+00:00".to_string(),
            frame: None,
        }
    }

    fn manifest_with_user_mark() -> ReviewManifest {
        let mut m = ReviewManifest::new(Path::new("model"), Path::new("model/stl"));
        m.parts.insert(
            "widget".to_string(),
            PartReview {
                part_name: "widget".to_string(),
                status: ReviewStatus::NeedsFix,
                bbox_mm: [218.0, 64.9, 82.0],
                bbox_min_mm: Some([-109.0, -22.0, 0.0]),
                bookmarks: vec![bookmark(
                    "Annotated view 5",
                    "review/snapshots/widget_05.png",
                    vec![user_mark(641)],
                )],
                ..Default::default()
            },
        );
        m
    }

    /// A part 200 x 60 x 80 mm with its STL minimum at (-100, -20, 0), so its frame is
    /// centre (0, 10, 40) and scale 0.01, and a mark drawn on it at a known place.
    fn manifest_in_known_frame() -> (ReviewManifest, MeshFrame) {
        let frame = MeshFrame::from_bbox([200.0, 60.0, 80.0], [-100.0, -20.0, 0.0]).unwrap();
        let place = |mm: [f32; 3]| frame.from_mm(mm);
        let mut circle = user_mark(11);
        circle.kind = MarkupKind::Ellipse3D {
            center: place([60.0, 40.0, 13.0]),
            axis_u: [0.05, 0.0, 0.0],
            axis_v: [0.0, 0.0, 0.03],
        };
        circle.anchor_mm = Some([60.0, 40.0, 13.0]);
        let mut arrow = user_mark(12);
        arrow.kind = MarkupKind::Arrow3D {
            start: place([4.0, 33.0, -6.0]),
            end: place([-8.5, 22.0, 12.5]),
        };
        arrow.anchor_mm = Some([-8.5, 22.0, 12.5]);
        arrow.note = "heavy wall".to_string();
        let mut m = ReviewManifest::new(Path::new("model"), Path::new("model/stl"));
        m.parts.insert(
            "holder".to_string(),
            PartReview {
                part_name: "holder".to_string(),
                status: ReviewStatus::NeedsFix,
                bbox_mm: [200.0, 60.0, 80.0],
                bbox_min_mm: Some([-100.0, -20.0, 0.0]),
                bookmarks: vec![bookmark(
                    "Annotated view 1",
                    "review/snapshots/holder_01.png",
                    vec![circle, arrow],
                )],
                ..Default::default()
            },
        );
        (m, frame)
    }

    fn close(a: [f32; 3], b: [f32; 3]) -> bool {
        (0..3).all(|i| (a[i] - b[i]).abs() < 0.02)
    }

    #[test]
    fn markdown_prints_persistent_id_and_open_state() {
        let md = manifest_with_user_mark().to_markdown();
        assert!(md.contains("id=641"), "markdown must expose the persistent id:\n{md}");
        assert!(md.contains("(view #1)"));
        assert!(md.contains("[OPEN]"));
        assert!(md.contains("[user]"));
    }

    #[test]
    fn markdown_lists_each_mark_once_however_many_views_hold_it() {
        let mut m = manifest_with_user_mark();
        let part = m.parts.get_mut("widget").unwrap();
        let mut second = part.bookmarks[0].clone();
        second.label = "From the left".to_string();
        second.camera.yaw = 1.0;
        part.bookmarks.push(second);
        let md = m.to_markdown();
        assert_eq!(md.matches("remove the wings").count(), 1, "note repeated:\n{md}");
        assert!(md.contains("seen in: Annotated view 5 (#1), From the left (#1)"), "{md}");
        assert!(md.contains("Badges: #1 = id=641"), "{md}");
    }

    #[test]
    fn open_annotations_lists_a_mark_once_with_every_view() {
        let mut m = manifest_with_user_mark();
        let open = m.open_annotations(None, Some("user"), true);
        assert_eq!(open.len(), 1);
        assert_eq!(open[0].id, 641);
        assert_eq!(open[0].view_index, 1);
        assert_eq!(open[0].anchor_rel_bbox_min_mm, Some([212.0, 7.0, 40.0]));
        // AI-authored marks are filtered out by the author filter.
        assert!(m.open_annotations(None, Some("ai"), true).is_empty());

        // The same marks captured again (a second, identical bookmark) are still one fix.
        let part = m.parts.get_mut("widget").unwrap();
        let copy = bookmark("Annotated view 6", "review/snapshots/widget_06.png", vec![user_mark(641)]);
        part.bookmarks.push(copy);
        let open = m.open_annotations(None, None, true);
        assert_eq!(open.len(), 1, "one mark id must be one fix");
        assert_eq!(open[0].views.len(), 2);
        assert_eq!(open[0].views[1].bookmark_label, "Annotated view 6");
        assert_eq!(open[0].views[1].screenshot.as_deref(), Some("review/snapshots/widget_06.png"));
        assert_eq!(m.parts["widget"].open_mark_count(), 1);
        m.update_saved_annotation(641, None, None, Some(true)).unwrap();
        assert_eq!(m.parts["widget"].open_mark_count(), 0);
    }

    #[test]
    fn legacy_marks_get_mm_geometry_from_the_part_bbox() {
        let (m, _) = manifest_in_known_frame();
        let open = m.open_annotations(Some("holder"), None, true);
        assert_eq!(open.len(), 2);
        match open[0].geometry_mm.as_ref().expect("circle geometry") {
            GeometryMm::Circle { center, radius_mm, normal } => {
                assert!(close(*center, [60.0, 40.0, 13.0]), "{center:?}");
                assert!((radius_mm - 4.0).abs() < 0.01, "{radius_mm}"); // mean of 5 and 3 mm
                assert!((normal[1].abs() - 1.0).abs() < 1e-3, "{normal:?}");
            }
            other => panic!("expected a circle, got {other:?}"),
        }
        match open[0].geometry_rel_bbox_min_mm.as_ref().unwrap() {
            GeometryMm::Circle { center, .. } => assert!(close(*center, [160.0, 60.0, 13.0])),
            other => panic!("expected a circle, got {other:?}"),
        }
        match open[1].geometry_mm.as_ref().expect("arrow geometry") {
            GeometryMm::Arrow { from, to } => {
                assert!(close(*from, [4.0, 33.0, -6.0]), "{from:?}");
                assert!(close(*to, [-8.5, 22.0, 12.5]), "{to:?}");
            }
            other => panic!("expected an arrow, got {other:?}"),
        }
        assert_eq!(open[1].bbox_min_mm, Some([-100.0, -20.0, 0.0]));
    }

    #[test]
    fn frame_survives_a_rebuilt_stl_with_a_different_bbox() {
        // Loading backfills the frame while the stored bbox still fits the marks.
        let (mut m, frame) = manifest_in_known_frame();
        assert_eq!(m.backfill_frames(), 1);
        let saved = m.parts["holder"].bookmarks[0].frame.expect("frame backfilled");
        assert!(saved.same_as(&frame));
        assert!(m.parts["holder"].bookmarks[0].annotations[0].geometry_mm.is_some());

        // A manifest whose stored bbox was already overwritten by a rebuilt, larger STL:
        // the frame is solved from the marks' own normalised + mm anchors instead.
        let (mut stale, frame) = manifest_in_known_frame();
        let part = stale.parts.get_mut("holder").unwrap();
        part.bbox_mm = [230.0, 70.0, 90.0];
        part.bbox_min_mm = Some([-115.0, -25.0, 0.0]);
        let open = stale.open_annotations(Some("holder"), None, true);
        match open[1].geometry_mm.as_ref().expect("arrow geometry from solved frame") {
            GeometryMm::Arrow { from, to } => {
                assert!(close(*from, [4.0, 33.0, -6.0]), "{from:?}");
                assert!(close(*to, [-8.5, 22.0, 12.5]), "{to:?}");
            }
            other => panic!("expected an arrow, got {other:?}"),
        }
        stale.backfill_frames();
        let solved = stale.parts["holder"].bookmarks[0].frame.expect("solved frame");
        assert!((solved.scale - frame.scale).abs() < 1e-5);
        assert!(close(solved.center_mm, frame.center_mm));
    }

    #[test]
    fn update_saved_annotation_resolves_by_id_and_reports_misses() {
        let mut m = manifest_with_user_mark();
        assert_eq!(m.update_saved_annotation(641, None, None, Some(true)), Ok(1));
        assert!(m.open_annotations(None, None, true).is_empty());
        assert!(m.update_saved_annotation(9999, None, None, Some(true)).is_err());
    }

    #[test]
    fn resolving_records_the_fix_and_keeps_the_reviewers_note() {
        let mut m = manifest_with_user_mark();
        assert_eq!(m.set_saved_resolution(641, true, Some("wings removed".to_string())), Ok(1));
        let all = m.open_annotations(None, None, false);
        assert!(all[0].resolved);
        assert_eq!(all[0].note, "remove the wings");
        assert_eq!(all[0].resolution.as_deref(), Some("wings removed"));
        let md = m.to_markdown();
        assert!(md.contains("[RESOLVED]") && md.contains("resolution: wings removed"), "{md}");
        // Reopening clears the resolution.
        assert_eq!(m.set_saved_resolution(641, false, None), Ok(1));
        let all = m.open_annotations(None, None, true);
        assert_eq!(all.len(), 1);
        assert_eq!(all[0].resolution, None);
        assert!(m.set_saved_resolution(9999, true, None).is_err());
    }

    #[test]
    fn agent_reply_sets_author_notes_and_status() {
        let mut m = manifest_with_user_mark();
        m.add_agent_reply("widget", "rebuilt", None, Some("new notes"), Some(ReviewStatus::Pending))
            .unwrap();
        m.add_agent_reply("widget", "again", Some("Claude"), None, None).unwrap();
        let p = &m.parts["widget"];
        assert_eq!(p.status, ReviewStatus::Pending);
        assert_eq!(p.notes, "new notes");
        assert_eq!(p.agent_notes[0].author, DEFAULT_REPLY_AUTHOR);
        assert_eq!(p.agent_notes[1].author, "Claude");
        assert!(m.add_agent_reply("nope", "x", None, None, None).is_err());
    }

    #[test]
    fn dedupe_bookmarks_drops_exact_repeats_and_reports_orphan_screenshots() {
        let mut m = manifest_with_user_mark();
        let part = m.parts.get_mut("widget").unwrap();
        // An exact repeat (what a second click on "save view" used to add)...
        let mut repeat = part.bookmarks[0].clone();
        repeat.label = "Annotated view 6".to_string();
        repeat.screenshot = Some("review/snapshots/widget_06.png".to_string());
        repeat.note = "typed on the copy".to_string();
        part.bookmarks.push(repeat);
        // ...and the same marks from another angle, which is a real second view.
        let mut other_angle = part.bookmarks[0].clone();
        other_angle.label = "Side".to_string();
        other_angle.camera.yaw += 0.5;
        other_angle.screenshot = Some("review/snapshots/widget_07.png".to_string());
        part.bookmarks.push(other_angle);

        let orphans = m.dedupe_bookmarks();
        assert_eq!(orphans, vec!["review/snapshots/widget_06.png".to_string()]);
        let part = &m.parts["widget"];
        assert_eq!(part.bookmarks.len(), 2);
        assert_eq!(part.bookmarks[0].label, "Annotated view 5");
        assert_eq!(part.bookmarks[0].note, "typed on the copy");
        assert_eq!(part.bookmarks[1].label, "Side");
        // Nothing left to drop.
        assert!(m.dedupe_bookmarks().is_empty());
        assert_eq!(m.parts["widget"].bookmarks.len(), 2);
    }

    #[test]
    fn same_view_notices_a_changed_note_or_resolved_flag() {
        let m = manifest_with_user_mark();
        let bm = &m.parts["widget"].bookmarks[0];
        assert!(bm.same_view(&bm.camera, &bm.annotations, &bm.measurements));
        let mut edited = bm.annotations.clone();
        edited[0].note.push('!');
        assert!(!bm.same_view(&bm.camera, &edited, &bm.measurements));
        let mut resolved = bm.annotations.clone();
        resolved[0].resolved = true;
        assert!(!bm.same_view(&bm.camera, &resolved, &bm.measurements));
        // The derived mm fields do not make a view "different".
        let mut with_geometry = bm.annotations.clone();
        with_geometry[0].geometry_mm = Some(GeometryMm::Arrow { from: [0.0; 3], to: [1.0; 3] });
        assert!(bm.same_view(&bm.camera, &with_geometry, &bm.measurements));
    }

    #[test]
    fn compact_json_keeps_points_on_one_line_and_round_trips() {
        let (mut m, _) = manifest_in_known_frame();
        m.backfill_frames();
        let part = m.parts.get_mut("holder").unwrap();
        part.notes = "a note ending in a bracket [\nand a number line\n12,\n]".to_string();
        part.bookmarks[0].annotations.push(Annotation {
            kind: MarkupKind::Freehand3D {
                points: vec![[-0.5, 0.25, 1.0e-7], [0.5, -0.125, 3.0], [1.0, 2.0, -3.5]],
            },
            ..user_mark(13)
        });
        let pretty = serde_json::to_string_pretty(&m).unwrap();
        let compact = m.to_json().unwrap();
        assert!(
            compact.lines().count() + 60 < pretty.lines().count(),
            "{} lines compact, {} pretty",
            compact.lines().count(),
            pretty.lines().count()
        );
        assert!(compact.contains("[0.5, -0.125, 3.0]"), "{compact}");
        assert!(compact.contains("\"pan\": [0.0, 0.0, 0.0]"), "{compact}");
        let a: serde_json::Value = serde_json::from_str(&pretty).unwrap();
        let b: serde_json::Value = serde_json::from_str(&compact).unwrap();
        assert_eq!(a, b, "compact JSON must hold exactly the same data");
        let back: ReviewManifest = serde_json::from_str(&compact).unwrap();
        assert_eq!(back.parts["holder"].notes, m.parts["holder"].notes);
        assert_eq!(back.parts["holder"].bookmarks[0].annotations.len(), 3);
    }

    #[test]
    fn save_and_load_round_trip_through_the_compact_file() {
        let dir = std::env::temp_dir().join(format!("part-reviewer-test-{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        let (mut m, frame) = manifest_in_known_frame();
        m.save(&dir).unwrap();
        let back = ReviewManifest::load(&dir, &dir.join("stl")).unwrap().expect("manifest on disk");
        let bm = &back.parts["holder"].bookmarks[0];
        assert!(bm.frame.expect("frame backfilled on load").same_as(&frame));
        assert_eq!(bm.annotations.len(), 2);
        assert!(bm.annotations.iter().all(|a| a.geometry_mm.is_some()));
        assert!(fs::read_to_string(ReviewManifest::markdown_path(&dir)).unwrap().contains("id=12"));
        // A manifest that cannot be parsed is an error, never an empty review.
        fs::write(ReviewManifest::manifest_path(&dir), "{ half written").unwrap();
        assert!(ReviewManifest::load(&dir, &dir.join("stl")).is_err());
        let _ = fs::remove_dir_all(&dir);
        assert!(matches!(ReviewManifest::load(&dir, &dir.join("stl")), Ok(None)));
    }

    #[test]
    fn next_snapshot_index_never_reuses_a_referenced_name() {
        let m = manifest_with_user_mark();
        let bms = &m.parts["widget"].bookmarks;
        assert_eq!(next_snapshot_index(bms, "widget"), 6);
        assert_eq!(next_snapshot_index(&[], "widget"), 1);
    }
}
