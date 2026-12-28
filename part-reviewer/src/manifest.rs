use crate::markup::{Annotation, Measurement3D};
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
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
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
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentNote {
    pub author: String,
    pub message: String,
    pub created_at: String,
}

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

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct PartReview {
    pub part_name: String,
    pub stl_path: String,
    pub status: ReviewStatus,
    pub notes: String,
    pub bbox_mm: [f32; 3],
    pub triangles: usize,
    pub bookmarks: Vec<ViewBookmark>,
    #[serde(default)]
    pub agent_notes: Vec<AgentNote>,
    pub updated_at: String,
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

    pub fn load_or_create(model_dir: &Path, stl_dir: &Path) -> Self {
        let path = Self::manifest_path(model_dir);
        if let Ok(raw) = fs::read_to_string(&path) {
            if let Ok(mut m) = serde_json::from_str::<ReviewManifest>(&raw) {
                m.model_dir = model_dir.to_string_lossy().into_owned();
                m.stl_dir = stl_dir.to_string_lossy().into_owned();
                return m;
            }
        }
        Self::new(model_dir, stl_dir)
    }

    pub fn save(&mut self, model_dir: &Path) -> Result<(), String> {
        self.updated_at = Utc::now().to_rfc3339();
        let rev_dir = Self::review_dir(model_dir);
        fs::create_dir_all(&rev_dir).map_err(|e| format!("mkdir {}: {e}", rev_dir.display()))?;
        let json = serde_json::to_string_pretty(self).map_err(|e| e.to_string())?;
        fs::write(Self::manifest_path(model_dir), json).map_err(|e| e.to_string())?;
        fs::write(Self::markdown_path(model_dir), self.to_markdown()).map_err(|e| e.to_string())?;
        Ok(())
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
            "- **Summary:** {} total | {} approved | {} needs fix | {} pending\n\n",
            total, approved, needs_fix, pending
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
                            for (i, ann) in bm.annotations.iter().enumerate() {
                                let loc = ann
                                    .anchor_mm
                                    .map(|p| format!(" @ ({:.1}, {:.1}, {:.1}) mm", p[0], p[1], p[2]))
                                    .unwrap_or_default();
                                let who = if ann.author.is_empty() || ann.author == "user" {
                                    ""
                                } else {
                                    " [AI]"
                                };
                                let res = if ann.resolved { " [RESOLVED]" } else { "" };
                                if ann.note.trim().is_empty() {
                                    out.push_str(&format!(
                                        "  - Mark #{}{}{} ({} {}{})\n",
                                        i + 1,
                                        who,
                                        res,
                                        ann.color.name(),
                                        ann.kind.shape_name(),
                                        loc
                                    ));
                                } else {
                                    out.push_str(&format!(
                                        "  - Mark #{}{}{} ({} {}{}): {}\n",
                                        i + 1,
                                        who,
                                        res,
                                        ann.color.name(),
                                        ann.kind.shape_name(),
                                        loc,
                                        ann.note.trim()
                                    ));
                                }
                            }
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
