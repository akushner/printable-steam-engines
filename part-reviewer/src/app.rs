use crate::ipc::{IpcRequest, IpcResponse, IpcServer};
use crate::manifest::{
    discover_model_folders, list_stl_files, next_snapshot_index, resolve_model_dirs, CameraState,
    FocusCommand, PartReview, ReviewManifest, ReviewStatus, ViewBookmark,
};
use crate::markup::{
    apply_annotation_drag, build_arrow_3d, build_arrow_from_mm, build_circle_from_mm,
    build_ellipse_3d, bump_mark_id_past, from_screen, hit_test_annotations,
    paint_annotation_egui, paint_measurement_egui, pick_surface_point, Annotation,
    CameraProjection, DragHandle, MarkupColor, MarkupTool, Measurement3D, MeshFrame,
    StrokeTracer, STROKE_SNAP_PX,
};
use crate::mesh::LoadedMesh;
use crate::renderer::{CaptureRequest, GlRenderer, RenderOptions, SliceAxis};
use chrono::Utc;
use eframe::egui;
use eframe::egui_glow::CallbackFn;
use glam::{Mat4, Vec3};
use serde_json::json;
use std::path::{Path, PathBuf};
use std::sync::mpsc::SyncSender;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime};

const PRESETS: [(&str, f32, f32, bool); 7] = [
    ("Iso", 0.65, 0.45, false),
    ("Top (Z+)", 0.0, 1.565, true),
    ("Bottom (Z-)", 0.0, -1.565, true),
    ("Front (Y-)", 0.0, 0.0, true),
    ("Back (Y+)", std::f32::consts::PI, 0.0, true),
    ("Left (X-)", -std::f32::consts::FRAC_PI_2, 0.0, true),
    ("Right (X+)", std::f32::consts::FRAC_PI_2, 0.0, true),
];

struct CameraAnim {
    from: CameraState,
    to: CameraState,
    started: Instant,
    duration: Duration,
}

impl CameraAnim {
    fn sample(&self, now: Instant) -> (CameraState, bool) {
        let elapsed = now.saturating_duration_since(self.started).as_secs_f32();
        let raw_t = (elapsed / self.duration.as_secs_f32().max(1e-3)).clamp(0.0, 1.0);
        // Smoothstep easing
        let t = raw_t * raw_t * (3.0 - 2.0 * raw_t);
        // Shortest-angle yaw interpolation
        let mut dyaw = (self.to.yaw - self.from.yaw) % std::f32::consts::TAU;
        if dyaw > std::f32::consts::PI {
            dyaw -= std::f32::consts::TAU;
        } else if dyaw < -std::f32::consts::PI {
            dyaw += std::f32::consts::TAU;
        }
        let lerp = |a: f32, b: f32| a + (b - a) * t;
        let cam = CameraState {
            yaw: self.from.yaw + dyaw * t,
            pitch: lerp(self.from.pitch, self.to.pitch),
            distance: lerp(self.from.distance, self.to.distance),
            pan: [
                lerp(self.from.pan[0], self.to.pan[0]),
                lerp(self.from.pan[1], self.to.pan[1]),
                lerp(self.from.pan[2], self.to.pan[2]),
            ],
            ortho: self.to.ortho,
        };
        (cam, raw_t >= 1.0)
    }
}

struct PendingCaptureMeta {
    part_stem: String,
    label: String,
    /// A label the reviewer (or an agent) actually gave, as opposed to "Annotated view N".
    explicit_label: Option<String>,
    note: String,
    /// The bookmark that already holds exactly this view, to be updated in place.
    replace_idx: Option<usize>,
    /// Frame of the mesh the view is captured on.
    frame: Option<MeshFrame>,
    camera: CameraState,
    rel_path: String,
    full_path: PathBuf,
    annotations: Vec<Annotation>,
    measurements: Vec<Measurement3D>,
    save_bookmark: bool,
    switch_to_idx: Option<usize>,
    ipc_reply: Option<SyncSender<IpcResponse>>,
}

pub struct PartReviewerApp {
    workspace_root: PathBuf,
    discovered_models: Vec<PathBuf>,
    model_dir: PathBuf,
    stl_dir: PathBuf,
    dir_input: String,
    manifest: ReviewManifest,
    part_list: Vec<(String, PathBuf)>,
    selected_idx: usize,
    filter_text: String,
    filter_status: Option<ReviewStatus>,

    current_mesh: Option<LoadedMesh>,
    prev_mesh: Option<LoadedMesh>,
    load_error: Option<String>,
    mesh_dirty_for_gl: bool,
    ghost_dirty_for_gl: bool,
    current_stl_sig: Option<(SystemTime, u64)>,
    last_watch_poll: Instant,
    hot_reload_count: usize,

    camera: CameraState,
    camera_anim: Option<CameraAnim>,
    wireframe: bool,
    show_grid: bool,
    show_overhangs: bool,
    show_ghost_prev: bool,
    slice_axis: SliceAxis,
    slice_pos: f32,
    slice_flip: bool,
    part_color: [f32; 3],
    theme_override: Option<bool>,

    // Visual 3D markup & interactive human takeover state
    markup_tool: MarkupTool,
    last_draw_tool: MarkupTool,
    markup_color: MarkupColor,
    markup_stroke: f32,
    active_annotations: Vec<Annotation>,
    selected_annotation: Option<usize>,
    dragging_annotation: Option<(usize, DragHandle)>,
    annotations_unsaved: bool,
    in_progress_drag: Option<InProgressDrag>,

    // 3D point-to-point ruler state (mm + decimal inches)
    active_measurements: Vec<Measurement3D>,
    ruler_first_pt: Option<Vec3>,

    // Guided walkthrough agenda state
    agenda_idx: Option<usize>,
    show_agenda_banner: bool,

    bookmark_label: String,
    bookmark_note: String,
    pending_bookmark_meta: Option<PendingCaptureMeta>,

    /// Mark whose note box takes the keyboard next frame (set when a mark is drawn).
    focus_note_id: Option<u64>,
    /// Leave resolved marks out of the viewport and of captured screenshots.
    hide_resolved: bool,
    /// Highlight strokes snap to the part's sharp edges and hold their depth.
    snap_edges: bool,

    status_toast: String,
    dirty_manifest: bool,
    /// Signature of review-manifest.json as this window last read or wrote it; a
    /// different one on disk means somebody else (an agent, the CLI) edited the file.
    manifest_sig: Option<(SystemTime, u64)>,
    last_manifest_poll: Instant,
    last_save: Instant,
    last_ipc_poll: Instant,
    last_cmd_ts: String,

    ipc_server: Option<IpcServer>,
    renderer: Arc<Mutex<Option<GlRenderer>>>,
}

enum InProgressDrag {
    Ellipse { start: [f32; 2], current: [f32; 2] },
    Freehand { tracer: StrokeTracer },
    Arrow { start: [f32; 2], current: [f32; 2] },
}

impl InProgressDrag {
    fn to_annotation(
        &self,
        proj: &CameraProjection,
        mesh: Option<&LoadedMesh>,
        color: MarkupColor,
        stroke_width: f32,
    ) -> Option<Annotation> {
        match self {
            InProgressDrag::Ellipse { start, current } => {
                build_ellipse_3d(*start, *current, proj, mesh, color, stroke_width)
            }
            InProgressDrag::Freehand { tracer } => {
                tracer.to_annotation(proj, mesh, color, stroke_width)
            }
            InProgressDrag::Arrow { start, current } => {
                build_arrow_3d(*start, *current, proj, mesh, color, stroke_width)
            }
        }
    }
}

fn preset_camera(base: CameraState, preset: &str) -> Option<CameraState> {
    let p = preset.trim().to_lowercase();
    let mapped = match p.as_str() {
        "underside" | "under" => "bottom",
        "rear" => "back",
        other => other,
    };
    for (label, yaw, pitch, ortho) in PRESETS {
        if label.to_lowercase().starts_with(mapped) {
            return Some(CameraState {
                yaw,
                pitch,
                distance: base.distance,
                pan: [0.0, 0.0, 0.0],
                ortho,
            });
        }
    }
    None
}

fn parse_slice_axis(s: &str) -> SliceAxis {
    match s.trim().to_lowercase().as_str() {
        "x" => SliceAxis::X,
        "y" => SliceAxis::Y,
        "z" => SliceAxis::Z,
        _ => SliceAxis::None,
    }
}

fn file_sig(path: &Path) -> Option<(SystemTime, u64)> {
    let meta = std::fs::metadata(path).ok()?;
    let mtime = meta.modified().ok()?;
    Some((mtime, meta.len()))
}

fn slice_axis_name(a: SliceAxis) -> &'static str {
    match a {
        SliceAxis::None => "off",
        SliceAxis::X => "x",
        SliceAxis::Y => "y",
        SliceAxis::Z => "z",
    }
}

impl PartReviewerApp {
    pub fn new(cc: &eframe::CreationContext<'_>, initial_dir: PathBuf) -> Self {
        let gl = cc
            .gl
            .as_ref()
            .expect("eframe must be launched with the glow OpenGL backend");
        let gl_renderer = GlRenderer::new(gl).expect("failed to initialize OpenGL renderer");

        let workspace_root = std::env::current_dir().unwrap_or_else(|_| initial_dir.clone());
        let discovered_models = discover_model_folders(&workspace_root);

        let chosen = if initial_dir.join("stl").is_dir()
            || crate::manifest::has_stl_files(&initial_dir)
        {
            initial_dir
        } else if let Some(first) = discovered_models.first() {
            first.clone()
        } else {
            initial_dir
        };

        let ipc_server = IpcServer::start(cc.egui_ctx.clone()).ok();

        let mut app = Self {
            workspace_root,
            discovered_models,
            model_dir: PathBuf::new(),
            stl_dir: PathBuf::new(),
            dir_input: String::new(),
            manifest: ReviewManifest::new(&chosen, &chosen),
            part_list: Vec::new(),
            selected_idx: 0,
            filter_text: String::new(),
            filter_status: None,
            current_mesh: None,
            prev_mesh: None,
            load_error: None,
            mesh_dirty_for_gl: false,
            ghost_dirty_for_gl: false,
            current_stl_sig: None,
            last_watch_poll: Instant::now(),
            hot_reload_count: 0,
            camera: CameraState::default(),
            camera_anim: None,
            wireframe: false,
            show_grid: true,
            show_overhangs: false,
            show_ghost_prev: false,
            slice_axis: SliceAxis::None,
            slice_pos: 0.0,
            slice_flip: false,
            part_color: [0.58, 0.65, 0.74],
            theme_override: None,
            markup_tool: MarkupTool::Orbit,
            last_draw_tool: MarkupTool::Circle,
            markup_color: MarkupColor::Green,
            markup_stroke: 3.8,
            active_annotations: Vec::new(),
            selected_annotation: None,
            dragging_annotation: None,
            annotations_unsaved: false,
            in_progress_drag: None,
            active_measurements: Vec::new(),
            ruler_first_pt: None,
            agenda_idx: None,
            show_agenda_banner: true,
            bookmark_label: String::new(),
            bookmark_note: String::new(),
            pending_bookmark_meta: None,
            focus_note_id: None,
            hide_resolved: false,
            snap_edges: true,
            status_toast: String::new(),
            dirty_manifest: false,
            manifest_sig: None,
            last_manifest_poll: Instant::now(),
            last_save: Instant::now(),
            last_ipc_poll: Instant::now(),
            last_cmd_ts: String::new(),
            ipc_server,
            renderer: Arc::new(Mutex::new(Some(gl_renderer))),
        };
        app.open_directory(chosen);
        app
    }

    fn open_directory(&mut self, dir: PathBuf) {
        self.save_if_dirty();
        let (model_dir, stl_dir) = resolve_model_dirs(&dir);
        self.model_dir = model_dir.clone();
        self.stl_dir = stl_dir.clone();
        self.dir_input = model_dir.to_string_lossy().into_owned();
        self.part_list = list_stl_files(&stl_dir);
        let mut load_problem: Option<String> = None;
        self.manifest = match ReviewManifest::load(&model_dir, &stl_dir) {
            Ok(Some(m)) => m,
            Ok(None) => ReviewManifest::new(&model_dir, &stl_dir),
            Err(e) => {
                // A manifest that cannot be read must not be lost to this window's next
                // save: set it aside under another name and start a fresh review.
                let path = ReviewManifest::manifest_path(&model_dir);
                let aside = path.with_extension(format!(
                    "unreadable-{}.json",
                    Utc::now().format("%Y%m%d-%H%M%S")
                ));
                let kept = std::fs::copy(&path, &aside).is_ok();
                load_problem = Some(if kept {
                    format!("{e}; kept a copy as {}", aside.display())
                } else {
                    e
                });
                ReviewManifest::new(&model_dir, &stl_dir)
            }
        };
        self.manifest_sig = file_sig(&ReviewManifest::manifest_path(&model_dir));
        self.dirty_manifest = false;
        // Views saved twice by an earlier build (same camera, same marks) collapse into
        // one; the copies' screenshots go with them unless something still shows them.
        let before: usize = self.manifest.parts.values().map(|p| p.bookmarks.len()).sum();
        let orphans = self.manifest.dedupe_bookmarks();
        let after: usize = self.manifest.parts.values().map(|p| p.bookmarks.len()).sum();
        for shot in &orphans {
            if shot.starts_with("review/snapshots/") {
                let _ = std::fs::remove_file(model_dir.join(shot));
            }
        }
        if after != before {
            self.dirty_manifest = true;
        }
        self.bump_mark_ids();
        for (stem, path) in &self.part_list {
            self.manifest
                .parts
                .entry(stem.clone())
                .or_insert_with(|| PartReview {
                    part_name: stem.clone(),
                    stl_path: path.to_string_lossy().into_owned(),
                    ..Default::default()
                });
        }
        if let Some(srv) = &self.ipc_server {
            srv.write_endpoint(&model_dir);
        }
        self.selected_idx = 0;
        self.agenda_idx = if self.manifest.agenda.is_empty() {
            None
        } else {
            Some(0)
        };
        self.clear_active_overlays();
        self.load_selected_part();
        let ipc_note = self
            .ipc_server
            .as_ref()
            .map(|s| format!(" (IPC :{})", s.port))
            .unwrap_or_default();
        let dedupe_note = if before != after {
            format!("; merged {} duplicate saved view(s)", before - after)
        } else {
            String::new()
        };
        self.status_toast = format!(
            "Loaded {} STL parts from {}{}{}",
            self.part_list.len(),
            stl_dir.display(),
            ipc_note,
            dedupe_note
        );
        if let Some(problem) = load_problem {
            self.status_toast = format!("Could not read the saved review ({problem})");
        }
    }

    /// Keep the mark id generator strictly above every id saved in the manifest.
    fn bump_mark_ids(&self) {
        for p in self.manifest.parts.values() {
            for bm in &p.bookmarks {
                for a in &bm.annotations {
                    bump_mark_id_past(a.id);
                }
                for m in &bm.measurements {
                    bump_mark_id_past(m.id);
                }
            }
        }
    }

    fn selected_stem(&self) -> Option<String> {
        self.part_list.get(self.selected_idx).map(|(s, _)| s.clone())
    }

    /// Is the view on screen (camera, marks, rulers) already saved as a bookmark of the
    /// selected part? Then capturing again only refreshes that bookmark's screenshot.
    fn saved_view_index(&self) -> Option<usize> {
        let stem = self.selected_stem()?;
        let entry = self.manifest.parts.get(&stem)?;
        entry.bookmarks.iter().position(|b| {
            b.same_view(&self.camera, &self.active_annotations, &self.active_measurements)
        })
    }

    /// Pick up edits somebody else made to review-manifest.json (an agent resolving
    /// marks or replying through the CLI or MCP while this window is open), so they
    /// show up here and this window's next save cannot overwrite them.
    ///
    /// With nothing unsaved here the file simply replaces what is in memory. With
    /// unsaved changes the file still wins, except for the selected part (and any part
    /// changed here after the file last changed it), where the status, notes and saved
    /// views being edited are kept, the agent replies of both are joined, and a mark
    /// resolved in either stays resolved.
    fn sync_external_manifest(&mut self) -> bool {
        if self.model_dir.as_os_str().is_empty() {
            return false;
        }
        let sig = file_sig(&ReviewManifest::manifest_path(&self.model_dir));
        if sig.is_none() || sig == self.manifest_sig {
            return false;
        }
        // A file that cannot be read yet (still being written) is tried again next poll.
        let Ok(Some(mut merged)) = ReviewManifest::load(&self.model_dir, &self.stl_dir) else {
            return false;
        };
        let cur = self.selected_stem();
        if self.dirty_manifest {
            // Unsaved edits here survive for the parts they were made on: the selected
            // part, and any part changed here more recently than the file changed it.
            let newer = |a: &str, b: &str| {
                match (
                    chrono::DateTime::parse_from_rfc3339(a),
                    chrono::DateTime::parse_from_rfc3339(b),
                ) {
                    (Ok(x), Ok(y)) => x > y,
                    _ => a > b,
                }
            };
            let local_names: Vec<String> = self.manifest.parts.keys().cloned().collect();
            for name in local_names {
                let Some(local) = self.manifest.parts.get(&name) else {
                    continue;
                };
                let keep_local = match merged.parts.get(&name) {
                    Some(disk) => {
                        cur.as_deref() == Some(name.as_str())
                            || newer(&local.updated_at, &disk.updated_at)
                    }
                    None => true,
                };
                if !keep_local {
                    continue;
                }
                let mut keep = local.clone();
                if let Some(disk) = merged.parts.remove(&name) {
                    for n in &disk.agent_notes {
                        if !keep.agent_notes.contains(n) {
                            keep.agent_notes.push(n.clone());
                        }
                    }
                    keep.agent_notes.sort_by(|a, b| a.created_at.cmp(&b.created_at));
                    for bm in &mut keep.bookmarks {
                        for a in &mut bm.annotations {
                            let on_disk = disk
                                .bookmarks
                                .iter()
                                .flat_map(|b| b.annotations.iter())
                                .find(|x| x.id == a.id);
                            if let Some(d) = on_disk {
                                a.resolved |= d.resolved;
                                if a.resolution.is_none() {
                                    a.resolution = d.resolution.clone();
                                }
                            }
                        }
                    }
                }
                merged.parts.insert(name, keep);
            }
        }
        for (stem, path) in &self.part_list {
            merged.parts.entry(stem.clone()).or_insert_with(|| PartReview {
                part_name: stem.clone(),
                stl_path: path.to_string_lossy().into_owned(),
                ..Default::default()
            });
        }
        if let (Some(name), Some(mesh)) = (&cur, &self.current_mesh) {
            if let Some(entry) = merged.parts.get_mut(name) {
                entry.bbox_mm = mesh.bbox_mm;
                entry.bbox_min_mm = Some(mesh.bbox_bounds_mm().0);
                entry.triangles = mesh.triangles;
            }
        }
        self.manifest = merged;
        self.bump_mark_ids();
        // Marks on screen follow their saved copies (resolved by an agent, say). Marks
        // being edited here only ever gain a resolution, never lose the edit.
        if let Some(entry) = cur.as_ref().and_then(|n| self.manifest.parts.get(n)) {
            for a in &mut self.active_annotations {
                let saved = entry
                    .bookmarks
                    .iter()
                    .rev()
                    .flat_map(|b| b.annotations.iter())
                    .find(|x| x.id == a.id);
                if let Some(sv) = saved {
                    if self.annotations_unsaved {
                        a.resolved |= sv.resolved;
                        if a.resolution.is_none() {
                            a.resolution = sv.resolution.clone();
                        }
                    } else {
                        a.resolved = sv.resolved;
                        a.resolution = sv.resolution.clone();
                        a.note = sv.note.clone();
                        a.color = sv.color;
                    }
                }
            }
        }
        self.agenda_idx = if self.manifest.agenda.is_empty() {
            None
        } else {
            Some(self.agenda_idx.unwrap_or(0).min(self.manifest.agenda.len() - 1))
        };
        self.manifest_sig = sig;
        self.status_toast = format!(
            "Review manifest reloaded (external edit) ({})",
            chrono::Local::now().format("%H:%M:%S")
        );
        true
    }

    fn poll_manifest_external(&mut self) {
        if self.last_manifest_poll.elapsed() < Duration::from_millis(500) {
            return;
        }
        self.last_manifest_poll = Instant::now();
        self.sync_external_manifest();
    }

    fn clear_active_overlays(&mut self) {
        self.active_annotations.clear();
        self.selected_annotation = None;
        self.dragging_annotation = None;
        self.annotations_unsaved = false;
        self.in_progress_drag = None;
        self.active_measurements.clear();
        self.ruler_first_pt = None;
    }

    fn load_selected_part(&mut self) {
        self.current_mesh = None;
        self.prev_mesh = None;
        self.load_error = None;
        self.mesh_dirty_for_gl = false;
        self.ghost_dirty_for_gl = true;
        self.show_ghost_prev = false;
        self.current_stl_sig = None;
        self.clear_active_overlays();
        let Some((stem, path)) = self.part_list.get(self.selected_idx).cloned() else {
            return;
        };
        match LoadedMesh::load_stl(&path) {
            Ok(mesh) => {
                if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                    entry.bbox_mm = mesh.bbox_mm;
                    entry.bbox_min_mm = Some(mesh.bbox_bounds_mm().0);
                    entry.triangles = mesh.triangles;
                    entry.stl_path = path.to_string_lossy().into_owned();
                }
                self.current_stl_sig = file_sig(&path);
                self.current_mesh = Some(mesh);
                self.mesh_dirty_for_gl = true;
                self.slice_axis = SliceAxis::None;
                self.slice_pos = 0.0;
            }
            Err(e) => {
                self.load_error = Some(e);
            }
        }
    }

    /// Hot-reload the current STL in-place, preserving camera, slice plane, annotations & rulers,
    /// and stashing the previous mesh for Before/After Ghost Diff!
    fn hot_reload_current_part(&mut self) -> Result<bool, String> {
        let Some((stem, path)) = self.part_list.get(self.selected_idx).cloned() else {
            return Ok(false);
        };
        let new_mesh = LoadedMesh::load_stl(&path)?;
        self.current_stl_sig = file_sig(&path);

        if let Some(old_mesh) = self.current_mesh.take() {
            // Re-anchor every 3D annotation & ruler in real mm onto the new mesh frame!
            for ann in &mut self.active_annotations {
                ann.remap_between_meshes(&old_mesh, &new_mesh);
            }
            for m in &mut self.active_measurements {
                m.resync_to_mesh(&new_mesh);
            }
            self.prev_mesh = Some(old_mesh);
            self.ghost_dirty_for_gl = true;
        }
        if let Some(entry) = self.manifest.parts.get_mut(&stem) {
            entry.bbox_mm = new_mesh.bbox_mm;
            entry.bbox_min_mm = Some(new_mesh.bbox_bounds_mm().0);
            entry.triangles = new_mesh.triangles;
            entry.stl_path = path.to_string_lossy().into_owned();
        }
        self.current_mesh = Some(new_mesh);
        self.mesh_dirty_for_gl = true;
        self.load_error = None;
        self.hot_reload_count += 1;
        self.status_toast = format!(
            "Hot-reloaded {stem}.stl (#{}) — toggle Ghost Diff (G) to compare",
            self.hot_reload_count
        );
        Ok(true)
    }

    /// Poll active STL file mtime/size & stl/ directory for new/updated parts.
    fn poll_stl_hot_reload(&mut self) {
        if self.last_watch_poll.elapsed() < Duration::from_millis(350) {
            return;
        }
        self.last_watch_poll = Instant::now();

        // Discover any newly created STLs in stl_dir without disrupting current selection
        let fresh_list = list_stl_files(&self.stl_dir);
        if fresh_list.len() != self.part_list.len() {
            let cur_name = self
                .part_list
                .get(self.selected_idx)
                .map(|(s, _)| s.clone());
            self.part_list = fresh_list;
            for (stem, path) in &self.part_list {
                self.manifest
                    .parts
                    .entry(stem.clone())
                    .or_insert_with(|| PartReview {
                        part_name: stem.clone(),
                        stl_path: path.to_string_lossy().into_owned(),
                        ..Default::default()
                    });
            }
            if let Some(cn) = cur_name {
                if let Some(pos) = self.part_list.iter().position(|(s, _)| s == &cn) {
                    self.selected_idx = pos;
                }
            }
        }

        if let Some((_, path)) = self.part_list.get(self.selected_idx).cloned() {
            if let Some(sig) = file_sig(&path) {
                if self.current_stl_sig != Some(sig) && self.current_mesh.is_some() {
                    // If writer is mid-flush, ignore transient read error and retry on next poll
                    let _ = self.hot_reload_current_part();
                }
            }
        }
    }

    fn ghost_model_matrix(&self) -> Mat4 {
        match (&self.prev_mesh, &self.current_mesh) {
            (Some(prev), Some(cur)) => {
                let s = cur.scale / prev.scale.max(1e-6);
                let t = (prev.center_mm - cur.center_mm) * cur.scale;
                Mat4::from_translation(t) * Mat4::from_scale(Vec3::splat(s))
            }
            _ => Mat4::IDENTITY,
        }
    }

    fn set_camera_target(&mut self, target: CameraState, instant: bool) {
        if instant {
            self.camera = target;
            self.camera_anim = None;
        } else {
            self.camera_anim = Some(CameraAnim {
                from: self.camera,
                to: target,
                started: Instant::now(),
                duration: Duration::from_millis(280),
            });
        }
    }

    fn request_switch_to_idx(&mut self, next_idx: usize) {
        if next_idx == self.selected_idx || next_idx >= self.part_list.len() {
            return;
        }
        if self.annotations_unsaved
            && (!self.active_annotations.is_empty() || !self.active_measurements.is_empty())
            && self.pending_bookmark_meta.is_none()
        {
            self.trigger_bookmark_capture(Some(next_idx), None, None, None, true, None);
            return;
        }
        self.save_if_dirty();
        self.selected_idx = next_idx;
        self.load_selected_part();
    }

    fn select_part_by_name_immediate(&mut self, name: &str) -> bool {
        if let Some(pos) = self.part_list.iter().position(|(s, _)| s == name) {
            if pos != self.selected_idx {
                self.save_if_dirty();
                self.selected_idx = pos;
                self.load_selected_part();
            }
            true
        } else {
            false
        }
    }

    fn apply_preset(&mut self, preset: &str, instant: bool) {
        if let Some(cam) = preset_camera(self.camera, preset) {
            self.set_camera_target(cam, instant);
        }
    }

    fn apply_agenda_item(&mut self, idx: usize) -> Result<(), String> {
        let item = self
            .manifest
            .agenda
            .get(idx)
            .cloned()
            .ok_or_else(|| format!("agenda index {idx} out of bounds"))?;
        self.agenda_idx = Some(idx);
        self.show_agenda_banner = true;
        if !self.select_part_by_name_immediate(&item.part_name) {
            return Err(format!("agenda part '{}' not found", item.part_name));
        }
        if let Some(cam) = item.camera {
            self.set_camera_target(cam, false);
        } else if let Some(preset) = &item.preset {
            self.apply_preset(preset, false);
        }
        if let Some(axis) = &item.slice_axis {
            self.slice_axis = parse_slice_axis(axis);
            self.slice_pos = item.slice_pos.unwrap_or(0.0).clamp(-1.05, 1.05);
            self.slice_flip = item.slice_flip;
        } else {
            self.slice_axis = SliceAxis::None;
        }
        self.active_annotations = item.annotations;
        self.active_measurements = item.measurements;
        if let Some(mesh) = &self.current_mesh {
            for m in &mut self.active_measurements {
                m.resync_to_mesh(mesh);
            }
        }
        self.selected_annotation = None;
        self.annotations_unsaved = false;
        self.status_toast = format!(
            "Agenda {}/{}: {}",
            idx + 1,
            self.manifest.agenda.len(),
            item.title
        );
        Ok(())
    }

    fn save_if_dirty(&mut self) {
        if !self.dirty_manifest || self.model_dir.as_os_str().is_empty() {
            return;
        }
        // Never write over an edit made outside this window: fold it in first.
        self.sync_external_manifest();
        match self.manifest.save(&self.model_dir) {
            Ok(()) => {
                self.dirty_manifest = false;
                self.manifest_sig = file_sig(&ReviewManifest::manifest_path(&self.model_dir));
                self.last_save = Instant::now();
                self.status_toast = format!(
                    "Saved review-manifest.json & REVIEW.md ({})",
                    Utc::now().format("%H:%M:%S")
                );
            }
            Err(e) => {
                self.status_toast = format!("Save failed: {e}");
            }
        }
    }

    fn live_state_json(&self) -> serde_json::Value {
        let part_name = self
            .part_list
            .get(self.selected_idx)
            .map(|(s, _)| s.as_str())
            .unwrap_or("");
        let part_entry = self.manifest.parts.get(part_name);
        let (bmin_mm, bmax_mm) = self
            .current_mesh
            .as_ref()
            .map(|m| m.bbox_bounds_mm())
            .unwrap_or(([0.0; 3], [0.0; 3]));
        json!({
            "model_dir": self.model_dir,
            "part_name": part_name,
            "part_index": self.selected_idx,
            "part_count": self.part_list.len(),
            "bbox_mm": self.current_mesh.as_ref().map(|m| m.bbox_mm),
            "bbox_min_mm": bmin_mm,
            "bbox_max_mm": bmax_mm,
            "center_mm": self.current_mesh.as_ref().map(|m| m.center_mm.to_array()),
            "status": part_entry.map(|p| p.status),
            "notes": part_entry.map(|p| p.notes.as_str()).unwrap_or(""),
            "camera": self.camera,
            "slice": {
                "axis": slice_axis_name(self.slice_axis),
                "pos": self.slice_pos,
                "flip": self.slice_flip,
            },
            "display": {
                "wireframe": self.wireframe,
                "grid": self.show_grid,
                "ortho": self.camera.ortho,
                "overhangs": self.show_overhangs,
                "ghost_prev": self.show_ghost_prev,
                "has_prev_mesh": self.prev_mesh.is_some(),
                "hot_reload_count": self.hot_reload_count,
                "hide_resolved": self.hide_resolved,
                "snap_edges": self.snap_edges,
            },
            // Is the view on screen (camera, marks, rulers) already a saved bookmark?
            "view_saved": self.saved_view_index().is_some(),
            "annotations": self.active_annotations,
            "measurements": self.active_measurements,
            "agenda_index": self.agenda_idx,
            "agenda_len": self.manifest.agenda.len(),
        })
    }

    fn handle_ipc_request(&mut self, req: IpcRequest, reply: SyncSender<IpcResponse>) {
        match req {
            IpcRequest::GetState => {
                let _ = reply.send(IpcResponse::ok(self.live_state_json()));
            }
            IpcRequest::FocusPart {
                part_name,
                preset,
                ortho,
                instant,
            } => {
                if !self.select_part_by_name_immediate(&part_name) {
                    let _ = reply.send(IpcResponse::err(format!("part '{part_name}' not found")));
                    return;
                }
                let mut target = self.camera;
                if let Some(p) = &preset {
                    if let Some(c) = preset_camera(target, p) {
                        target = c;
                    }
                }
                if let Some(o) = ortho {
                    target.ortho = o;
                }
                self.set_camera_target(target, instant);
                self.status_toast = format!("AI focused '{part_name}'");
                let _ = reply.send(IpcResponse::ok(self.live_state_json()));
            }
            IpcRequest::SetCamera {
                preset,
                yaw,
                pitch,
                distance,
                pan,
                ortho,
                look_at_mm,
                normal_mm,
                instant,
            } => {
                let mut target = self.camera;
                if let Some(p) = &preset {
                    if let Some(c) = preset_camera(target, p) {
                        target = c;
                    }
                }
                if let Some(pt_mm) = look_at_mm {
                    if let Some(mesh) = &self.current_mesh {
                        let norm_pt = mesh.from_mm(pt_mm);
                        target.pan = norm_pt.to_array();
                        if let Some(n_mm) = normal_mm {
                            let n = Vec3::from_array(n_mm).normalize_or_zero();
                            if n.length_squared() > 0.1 {
                                target.pitch = n.z.clamp(-0.999, 0.999).asin().clamp(-1.56, 1.56);
                                target.yaw = n.x.atan2(-n.y);
                            }
                        }
                        if distance.is_none() {
                            target.distance = 1.6;
                        }
                    }
                }
                if let Some(y) = yaw {
                    target.yaw = y;
                }
                if let Some(p) = pitch {
                    target.pitch = p.clamp(-1.565, 1.565);
                }
                if let Some(d) = distance {
                    target.distance = d.clamp(0.4, 12.0);
                }
                if let Some(pn) = pan {
                    target.pan = pn;
                }
                if let Some(o) = ortho {
                    target.ortho = o;
                }
                self.set_camera_target(target, instant);
                let _ = reply.send(IpcResponse::ok(json!({ "camera": target })));
            }
            IpcRequest::SetSlice {
                axis,
                pos,
                pos_mm,
                midpoint,
                flip,
            } => {
                if let Some(ax) = axis {
                    self.slice_axis = parse_slice_axis(&ax);
                }
                if midpoint {
                    self.slice_pos = 0.0;
                } else if let Some(mm) = pos_mm {
                    if let Some(mesh) = &self.current_mesh {
                        let norm = match self.slice_axis {
                            SliceAxis::X => (mm - mesh.center_mm.x) * mesh.scale,
                            SliceAxis::Y => (mm - mesh.center_mm.y) * mesh.scale,
                            SliceAxis::Z => (mm - mesh.center_mm.z) * mesh.scale,
                            SliceAxis::None => 0.0,
                        };
                        self.slice_pos = norm.clamp(-1.05, 1.05);
                    }
                } else if let Some(p) = pos {
                    self.slice_pos = p.clamp(-1.05, 1.05);
                }
                if let Some(fl) = flip {
                    self.slice_flip = fl;
                }
                let _ = reply.send(IpcResponse::ok(json!({
                    "axis": slice_axis_name(self.slice_axis),
                    "pos": self.slice_pos,
                    "flip": self.slice_flip,
                })));
            }
            IpcRequest::SetDisplay {
                wireframe,
                grid,
                ortho,
                overhangs,
                ghost_prev,
                hide_resolved,
            } => {
                if let Some(w) = wireframe {
                    self.wireframe = w;
                }
                if let Some(g) = grid {
                    self.show_grid = g;
                }
                if let Some(o) = ortho {
                    self.camera.ortho = o;
                }
                if let Some(ov) = overhangs {
                    self.show_overhangs = ov;
                }
                if let Some(gp) = ghost_prev {
                    self.show_ghost_prev = gp;
                }
                if let Some(hr) = hide_resolved {
                    self.hide_resolved = hr;
                }
                let _ = reply.send(IpcResponse::ok(json!({
                    "hide_resolved": self.hide_resolved,
                    "wireframe": self.wireframe,
                    "grid": self.show_grid,
                    "ortho": self.camera.ortho,
                    "overhangs": self.show_overhangs,
                    "ghost_prev": self.show_ghost_prev,
                    "has_prev_mesh": self.prev_mesh.is_some(),
                })));
            }
            IpcRequest::AddAnnotation {
                shape,
                color,
                center_mm,
                radius_mm,
                normal_mm,
                from_mm,
                to_mm,
                note,
                author,
            } => {
                let Some(mesh) = &self.current_mesh else {
                    let _ = reply.send(IpcResponse::err("no mesh loaded"));
                    return;
                };
                let col = color
                    .as_deref()
                    .and_then(MarkupColor::from_str_loose)
                    .unwrap_or(MarkupColor::Green);
                let author = author.unwrap_or_else(|| "ai".to_string());
                let ann = match shape.to_lowercase().as_str() {
                    "arrow" => {
                        let Some(f) = from_mm else {
                            let _ = reply.send(IpcResponse::err("arrow requires from_mm"));
                            return;
                        };
                        let Some(t) = to_mm else {
                            let _ = reply.send(IpcResponse::err("arrow requires to_mm"));
                            return;
                        };
                        build_arrow_from_mm(mesh, f, t, col, note, author)
                    }
                    _ => {
                        let c = center_mm.unwrap_or_else(|| mesh.center_mm.to_array());
                        let r = radius_mm.unwrap_or_else(|| {
                            (mesh.bbox_mm[0].max(mesh.bbox_mm[1]) * 0.10).clamp(3.0, 20.0)
                        });
                        build_circle_from_mm(mesh, c, r, normal_mm, col, note, author)
                    }
                };
                let resp_val = json!(ann);
                self.active_annotations.push(ann);
                self.selected_annotation = Some(self.active_annotations.len() - 1);
                self.annotations_unsaved = true;
                let _ = reply.send(IpcResponse::ok(resp_val));
            }
            IpcRequest::UpdateAnnotation {
                id,
                note,
                color,
                resolved,
            } => {
                if let Some(ann) = self.active_annotations.iter_mut().find(|a| a.id == id) {
                    if let Some(n) = note {
                        ann.note = n;
                    }
                    if let Some(c) = color.as_deref().and_then(MarkupColor::from_str_loose) {
                        ann.color = c;
                    }
                    if let Some(r) = resolved {
                        ann.resolved = r;
                    }
                    self.annotations_unsaved = true;
                    let _ = reply.send(IpcResponse::ok(json!(ann)));
                } else {
                    let _ = reply.send(IpcResponse::err(format!("annotation id {id} not found")));
                }
            }
            IpcRequest::DeleteAnnotation { id } => {
                if let Some(pos) = self.active_annotations.iter().position(|a| a.id == id) {
                    self.active_annotations.remove(pos);
                    self.selected_annotation = None;
                    let _ = reply.send(IpcResponse::ok(json!({ "deleted": id })));
                } else {
                    let _ = reply.send(IpcResponse::err(format!("annotation id {id} not found")));
                }
            }
            IpcRequest::ClearAnnotations => {
                self.active_annotations.clear();
                self.selected_annotation = None;
                self.annotations_unsaved = false;
                let _ = reply.send(IpcResponse::ok(json!({ "cleared": true })));
            }
            IpcRequest::AddMeasurement {
                from_mm,
                to_mm,
                label,
                color,
            } => {
                let Some(mesh) = &self.current_mesh else {
                    let _ = reply.send(IpcResponse::err("no mesh loaded"));
                    return;
                };
                let col = color
                    .as_deref()
                    .and_then(MarkupColor::from_str_loose)
                    .unwrap_or(MarkupColor::Yellow);
                let m = Measurement3D::from_mm_points(from_mm, to_mm, mesh, label, col);
                let data = json!({
                    "measurement": m,
                    "distance_mm": m.distance_mm(),
                    "distance_in": m.distance_in(),
                    "formatted": m.formatted_label(),
                });
                self.active_measurements.push(m);
                self.annotations_unsaved = true;
                let _ = reply.send(IpcResponse::ok(data));
            }
            IpcRequest::ClearMeasurements => {
                self.active_measurements.clear();
                self.ruler_first_pt = None;
                let _ = reply.send(IpcResponse::ok(json!({ "cleared": true })));
            }
            IpcRequest::SetAgenda { items, goto } => {
                self.manifest.agenda = items;
                self.dirty_manifest = true;
                self.save_if_dirty();
                if let Some(idx) = goto {
                    if let Err(e) = self.apply_agenda_item(idx) {
                        let _ = reply.send(IpcResponse::err(e));
                        return;
                    }
                } else if !self.manifest.agenda.is_empty() {
                    self.agenda_idx = Some(0);
                    self.show_agenda_banner = true;
                } else {
                    self.agenda_idx = None;
                }
                let _ = reply.send(IpcResponse::ok(json!({
                    "agenda_len": self.manifest.agenda.len(),
                    "agenda_index": self.agenda_idx,
                })));
            }
            IpcRequest::GotoAgenda { index } => match self.apply_agenda_item(index) {
                Ok(()) => {
                    let _ = reply.send(IpcResponse::ok(self.live_state_json()));
                }
                Err(e) => {
                    let _ = reply.send(IpcResponse::err(e));
                }
            },
            IpcRequest::StepAgenda { delta } => {
                if self.manifest.agenda.is_empty() {
                    let _ = reply.send(IpcResponse::err("no agenda loaded"));
                    return;
                }
                let len = self.manifest.agenda.len() as isize;
                let cur = self.agenda_idx.unwrap_or(0) as isize;
                let next = (cur + delta).rem_euclid(len) as usize;
                match self.apply_agenda_item(next) {
                    Ok(()) => {
                        let _ = reply.send(IpcResponse::ok(self.live_state_json()));
                    }
                    Err(e) => {
                        let _ = reply.send(IpcResponse::err(e));
                    }
                }
            }
            IpcRequest::ClearAgenda => {
                self.manifest.agenda.clear();
                self.agenda_idx = None;
                self.dirty_manifest = true;
                self.save_if_dirty();
                let _ = reply.send(IpcResponse::ok(json!({ "cleared": true })));
            }
            IpcRequest::CaptureView {
                label,
                note,
                out_path,
                save_bookmark,
            } => {
                // Snap any in-flight camera animation to its target before capturing
                if let Some(anim) = self.camera_anim.take() {
                    self.camera = anim.to;
                }
                self.trigger_bookmark_capture(
                    None,
                    label,
                    note,
                    out_path.map(PathBuf::from),
                    save_bookmark,
                    Some(reply),
                );
            }
            IpcRequest::SetStatus {
                part_name,
                status,
                note,
                agent_reply,
                author,
            } => {
                let target_stem = part_name.or_else(|| {
                    self.part_list
                        .get(self.selected_idx)
                        .map(|(s, _)| s.clone())
                });
                let Some(stem) = target_stem else {
                    let _ = reply.send(IpcResponse::err("no part selected"));
                    return;
                };
                if !self.manifest.parts.contains_key(&stem) {
                    let _ = reply.send(IpcResponse::err(format!("part '{stem}' not found")));
                    return;
                }
                if let Some(r) = agent_reply {
                    let _ = self.manifest.add_agent_reply(
                        &stem,
                        &r,
                        author.as_deref(),
                        note.as_deref(),
                        status,
                    );
                } else if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                    if let Some(st) = status {
                        entry.status = st;
                    }
                    if let Some(n) = note {
                        entry.notes = n;
                    }
                    entry.updated_at = Utc::now().to_rfc3339();
                }
                self.dirty_manifest = true;
                self.save_if_dirty();
                let _ = reply.send(IpcResponse::ok(json!({ "part_name": stem })));
            }
            IpcRequest::ShowView {
                part_name,
                index,
                label,
            } => {
                if let Some(name) = &part_name {
                    if !self.select_part_by_name_immediate(name) {
                        let _ = reply.send(IpcResponse::err(format!("part '{name}' not found")));
                        return;
                    }
                }
                let Some(stem) = self.selected_stem() else {
                    let _ = reply.send(IpcResponse::err("no part selected"));
                    return;
                };
                let views = self
                    .manifest
                    .parts
                    .get(&stem)
                    .map(|p| p.bookmarks.as_slice())
                    .unwrap_or(&[]);
                let idx = match (index, &label) {
                    (Some(i), _) => Some(i).filter(|i| *i < views.len()),
                    (None, Some(l)) => views.iter().position(|b| &b.label == l),
                    (None, None) => views.len().checked_sub(1),
                };
                match idx {
                    Some(i) => {
                        self.restore_bookmark(&stem, i);
                        // An agent asking for a view wants it now, not mid-animation.
                        if let Some(anim) = self.camera_anim.take() {
                            self.camera = anim.to;
                        }
                        let _ = reply.send(IpcResponse::ok(self.live_state_json()));
                    }
                    None => {
                        let labels: Vec<&str> = views.iter().map(|b| b.label.as_str()).collect();
                        let _ = reply.send(IpcResponse::err(format!(
                            "no such saved view on '{stem}' (it has {}: {})",
                            labels.len(),
                            labels.join(", ")
                        )));
                    }
                }
            }
            IpcRequest::ReloadPart => {
                match self.hot_reload_current_part() {
                    Ok(_) => {
                        let _ = reply.send(IpcResponse::ok(self.live_state_json()));
                    }
                    Err(e) => {
                        let _ = reply.send(IpcResponse::err(e));
                    }
                }
            }
        }
    }

    fn poll_ipc(&mut self) {
        // Drain all live TCP IPC requests immediately
        let mut pending = Vec::new();
        if let Some(srv) = &self.ipc_server {
            while let Ok(cmd) = srv.rx.try_recv() {
                pending.push(cmd);
            }
        }
        for cmd in pending {
            self.handle_ipc_request(cmd.req, cmd.reply);
        }

        // Legacy file-based command fallback
        if self.last_ipc_poll.elapsed() < Duration::from_millis(400) {
            return;
        }
        self.last_ipc_poll = Instant::now();
        let cmd_path = ReviewManifest::command_path(&self.model_dir);
        if let Ok(raw) = std::fs::read_to_string(&cmd_path) {
            if let Ok(cmd) = serde_json::from_str::<FocusCommand>(&raw) {
                if cmd.timestamp != self.last_cmd_ts {
                    self.last_cmd_ts = cmd.timestamp.clone();
                    if self.select_part_by_name_immediate(&cmd.part_name) {
                        if let Some(preset) = &cmd.preset {
                            self.apply_preset(preset, false);
                        }
                        if let Some(cam) = cmd.camera {
                            self.camera.ortho = cam.ortho;
                        }
                        self.status_toast = format!("MCP focused part '{}'", cmd.part_name);
                    }
                    let disk = ReviewManifest::load_or_create(&self.model_dir, &self.stl_dir);
                    for (k, v) in disk.parts {
                        if let Some(cur) = self.manifest.parts.get_mut(&k) {
                            if v.agent_notes.len() > cur.agent_notes.len() {
                                cur.agent_notes = v.agent_notes;
                            }
                        }
                    }
                }
            }
        }
    }

    /// Show a saved view: its camera, marks and rulers. A view saved on an STL that has
    /// since been rebuilt to another size is moved from the frame it was saved in to
    /// the current mesh, so every mark stays on the same millimetre of the part.
    fn restore_bookmark(&mut self, stem: &str, idx: usize) {
        let Some(bm) = self
            .manifest
            .parts
            .get(stem)
            .and_then(|p| p.bookmarks.get(idx))
            .cloned()
        else {
            return;
        };
        let mut cam = bm.camera;
        let mut anns = bm.annotations;
        let mut meas = bm.measurements;
        let mut moved = false;
        if let Some(mesh) = &self.current_mesh {
            let now = MeshFrame::of(mesh);
            if let Some(saved) = bm.frame.filter(|f| !f.same_as(&now)) {
                for a in &mut anns {
                    a.remap_frames(&saved, &now);
                }
                cam.pan = now.from_mm(saved.to_mm(cam.pan));
                cam.distance = (cam.distance * now.scale / saved.scale.max(1e-9)).clamp(0.4, 12.0);
                moved = true;
            }
            // Rulers carry their ends in mm, so they can always be placed exactly.
            for m in &mut meas {
                m.resync_to_mesh(mesh);
            }
        }
        self.set_camera_target(cam, false);
        self.active_annotations = anns;
        self.active_measurements = meas;
        self.selected_annotation = None;
        self.annotations_unsaved = false;
        if moved {
            self.status_toast = format!(
                "Showing '{}' re-placed in mm on the rebuilt STL (it was saved on a different size)",
                bm.label
            );
        }
    }

    fn step_part(&mut self, delta: isize) {
        if self.part_list.is_empty() {
            return;
        }
        let len = self.part_list.len() as isize;
        let next = (self.selected_idx as isize + delta).rem_euclid(len) as usize;
        self.request_switch_to_idx(next);
    }

    fn trigger_bookmark_capture(
        &mut self,
        switch_to_idx: Option<usize>,
        override_label: Option<String>,
        override_note: Option<String>,
        override_out: Option<PathBuf>,
        save_bookmark: bool,
        ipc_reply: Option<SyncSender<IpcResponse>>,
    ) {
        let Some((stem, _)) = self.part_list.get(self.selected_idx).cloned() else {
            if let Some(r) = ipc_reply {
                let _ = r.send(IpcResponse::err("no part selected"));
            }
            return;
        };
        // Marks saved by older builds get their mm anchor and geometry now, so every
        // saved mark can be found in CAD without the STL it was drawn on.
        let frame = self.current_mesh.as_ref().map(MeshFrame::of);
        if let Some(f) = &frame {
            for a in &mut self.active_annotations {
                a.ensure_mm(f);
            }
        }
        // A view that is already saved exactly as it is on screen is updated in place
        // (same bookmark, same screenshot file): a second click must not add a copy.
        let replace_idx = if save_bookmark && override_out.is_none() {
            self.saved_view_index()
        } else {
            None
        };
        let replace_shot = replace_idx.and_then(|i| {
            self.manifest
                .parts
                .get(&stem)
                .and_then(|p| p.bookmarks.get(i))
                .and_then(|b| b.screenshot.clone())
        });
        // One past the highest snapshot index a surviving bookmark references, and
        // past any file already on disk: reusing a name would silently overwrite a
        // screenshot another bookmark still points at (seen after bookmark deletes).
        let mut count = self
            .manifest
            .parts
            .get(&stem)
            .map(|p| next_snapshot_index(&p.bookmarks, &stem))
            .unwrap_or(1);
        while self
            .model_dir
            .join(format!("review/snapshots/{stem}_{count:02}.png"))
            .exists()
        {
            count += 1;
        }
        let has_marks = !self.active_annotations.is_empty() || !self.active_measurements.is_empty();
        let explicit_label = override_label
            .filter(|s| !s.trim().is_empty())
            .or_else(|| {
                Some(self.bookmark_label.trim().to_string()).filter(|s| !s.is_empty())
            });
        let existing_label = replace_idx.and_then(|i| {
            self.manifest
                .parts
                .get(&stem)
                .and_then(|p| p.bookmarks.get(i))
                .map(|b| b.label.clone())
        });
        let label = explicit_label.clone().or(existing_label).unwrap_or_else(|| {
            if has_marks {
                format!("Annotated view {count}")
            } else {
                format!("View {count}")
            }
        });
        let note = override_note.unwrap_or_else(|| self.bookmark_note.trim().to_string());
        let (rel, full) = if let Some(custom) = override_out {
            let rel_str = custom
                .strip_prefix(&self.model_dir)
                .map(|p| p.to_string_lossy().into_owned())
                .unwrap_or_else(|_| custom.to_string_lossy().into_owned());
            (rel_str, custom)
        } else {
            let rel_str =
                replace_shot.unwrap_or_else(|| format!("review/snapshots/{stem}_{count:02}.png"));
            let full_p = self.model_dir.join(&rel_str);
            (rel_str, full_p)
        };
        let annotations = self.active_annotations.clone();
        let measurements = self.active_measurements.clone();
        if let Ok(mut guard) = self.renderer.lock() {
            if let Some(r) = guard.as_mut() {
                r.pending_capture = Some(CaptureRequest {
                    path: full.clone(),
                    annotations: annotations.clone(),
                    measurements: measurements.clone(),
                    hide_resolved: self.hide_resolved,
                });
            }
        }
        self.pending_bookmark_meta = Some(PendingCaptureMeta {
            part_stem: stem,
            label,
            explicit_label,
            note,
            replace_idx,
            frame,
            camera: self.camera,
            rel_path: rel,
            full_path: full,
            annotations,
            measurements,
            save_bookmark,
            switch_to_idx,
            ipc_reply,
        });
        self.bookmark_label.clear();
        self.bookmark_note.clear();
    }

    fn finish_pending_capture(&mut self) {
        let cap_res = self
            .renderer
            .lock()
            .ok()
            .and_then(|mut g| g.as_mut().and_then(|r| r.last_capture_result.take()));
        if let Some(res) = cap_res {
            if let Some(meta) = self.pending_bookmark_meta.take() {
                let mark_count = meta.annotations.len();
                let ruler_count = meta.measurements.len();
                // Still the same bookmark it was when the capture was asked for?
                let replace_idx = meta.replace_idx.filter(|&i| {
                    meta.save_bookmark
                        && self
                            .manifest
                            .parts
                            .get(&meta.part_stem)
                            .and_then(|p| p.bookmarks.get(i))
                            .map(|b| b.same_view(&meta.camera, &meta.annotations, &meta.measurements))
                            .unwrap_or(false)
                });
                let (shot, ipc_res) = match res {
                    Ok(_) => {
                        self.status_toast = if replace_idx.is_some() {
                            format!(
                                "This view was already saved: refreshed its screenshot -> {}",
                                meta.rel_path
                            )
                        } else if mark_count + ruler_count > 0 {
                            format!(
                                "Saved annotated view ({mark_count} mark{}, {ruler_count} ruler{}) -> {}",
                                if mark_count == 1 { "" } else { "s" },
                                if ruler_count == 1 { "" } else { "s" },
                                meta.rel_path
                            )
                        } else {
                            format!("Saved view bookmark -> {}", meta.rel_path)
                        };
                        (
                            Some(meta.rel_path.clone()),
                            IpcResponse::ok(json!({
                                "part_name": meta.part_stem,
                                "label": meta.label,
                                "screenshot": meta.rel_path,
                                "path": meta.full_path,
                                "annotations": meta.annotations.len(),
                                "measurements": meta.measurements.len(),
                                "updated_existing_bookmark": replace_idx.is_some(),
                            })),
                        )
                    }
                    Err(e) => {
                        self.status_toast = format!("Capture error: {e}");
                        (None, IpcResponse::err(e))
                    }
                };
                if meta.save_bookmark {
                    if let Some(entry) = self.manifest.parts.get_mut(&meta.part_stem) {
                        if let Some(bm) = replace_idx.and_then(|i| entry.bookmarks.get_mut(i)) {
                            if let Some(l) = meta.explicit_label {
                                bm.label = l;
                            }
                            if !meta.note.is_empty() {
                                bm.note = meta.note;
                            }
                            if shot.is_some() {
                                bm.screenshot = shot;
                            }
                            bm.frame = bm.frame.or(meta.frame);
                            for (saved, fresh) in bm.annotations.iter_mut().zip(meta.annotations) {
                                if saved.geometry_mm.is_none() {
                                    saved.geometry_mm = fresh.geometry_mm;
                                }
                                if saved.anchor_mm.is_none() {
                                    saved.anchor_mm = fresh.anchor_mm;
                                }
                            }
                        } else {
                            entry.bookmarks.push(ViewBookmark {
                                label: meta.label,
                                note: meta.note,
                                camera: meta.camera,
                                screenshot: shot,
                                annotations: meta.annotations,
                                measurements: meta.measurements,
                                created_at: Utc::now().to_rfc3339(),
                                frame: meta.frame,
                            });
                        }
                        entry.updated_at = Utc::now().to_rfc3339();
                        self.dirty_manifest = true;
                        self.annotations_unsaved = false;
                        self.save_if_dirty();
                    }
                }
                if let Some(reply) = meta.ipc_reply {
                    let _ = reply.send(ipc_res);
                }
                if let Some(next_idx) = meta.switch_to_idx {
                    self.selected_idx = next_idx;
                    self.load_selected_part();
                }
            }
        }
    }
}

fn status_button_style(
    status: ReviewStatus,
    active: bool,
    dark_mode: bool,
) -> (egui::Color32, egui::Color32, egui::Stroke) {
    if active {
        let fill = match status {
            ReviewStatus::Approved => egui::Color32::from_rgb(34, 139, 76),
            ReviewStatus::NeedsFix => egui::Color32::from_rgb(205, 58, 48),
            ReviewStatus::Pending => egui::Color32::from_rgb(90, 102, 118),
            ReviewStatus::Skipped => egui::Color32::from_rgb(112, 108, 122),
        };
        (fill, egui::Color32::WHITE, egui::Stroke::new(1.2_f32, fill))
    } else if dark_mode {
        (
            egui::Color32::from_rgb(48, 52, 60),
            egui::Color32::from_rgb(225, 230, 238),
            egui::Stroke::new(1.0_f32, egui::Color32::from_rgb(76, 82, 94)),
        )
    } else {
        (
            egui::Color32::from_rgb(238, 240, 245),
            egui::Color32::from_rgb(30, 34, 42),
            egui::Stroke::new(1.0_f32, egui::Color32::from_rgb(186, 192, 202)),
        )
    }
}

fn part_status_badge(status: ReviewStatus, dark_mode: bool) -> (&'static str, egui::Color32) {
    if dark_mode {
        match status {
            ReviewStatus::Pending => ("[ ]", egui::Color32::from_rgb(185, 192, 202)),
            ReviewStatus::Approved => ("[OK]", egui::Color32::from_rgb(90, 215, 130)),
            ReviewStatus::NeedsFix => ("[FIX]", egui::Color32::from_rgb(250, 115, 95)),
            ReviewStatus::Skipped => ("[-]", egui::Color32::from_rgb(185, 180, 125)),
        }
    } else {
        match status {
            ReviewStatus::Pending => ("[ ]", egui::Color32::from_rgb(56, 62, 72)),
            ReviewStatus::Approved => ("[OK]", egui::Color32::from_rgb(20, 125, 62)),
            ReviewStatus::NeedsFix => ("[FIX]", egui::Color32::from_rgb(195, 42, 34)),
            ReviewStatus::Skipped => ("[-]", egui::Color32::from_rgb(120, 104, 30)),
        }
    }
}

impl eframe::App for PartReviewerApp {
    fn on_exit(&mut self, gl: Option<&glow::Context>) {
        self.save_if_dirty();
        if let Some(gl) = gl {
            if let Ok(guard) = self.renderer.lock() {
                if let Some(r) = guard.as_ref() {
                    r.destroy(gl);
                }
            }
        }
    }

    fn update(&mut self, ctx: &egui::Context, frame: &mut eframe::Frame) {
        if let Some(want_dark) = self.theme_override {
            let currently_dark = ctx.style().visuals.dark_mode;
            if want_dark != currently_dark {
                ctx.set_visuals(if want_dark {
                    egui::Visuals::dark()
                } else {
                    egui::Visuals::light()
                });
            }
        }
        let dark_mode = ctx.style().visuals.dark_mode;

        // Finish previous frame's capture BEFORE processing new IPC commands & STL hot-reloads
        self.finish_pending_capture();
        self.poll_stl_hot_reload();
        self.poll_manifest_external();
        self.poll_ipc();

        // Advance smooth camera animation if active
        if let Some(anim) = &self.camera_anim {
            let (cam, done) = anim.sample(Instant::now());
            self.camera = cam;
            if done {
                self.camera_anim = None;
            } else {
                ctx.request_repaint();
            }
        }

        // Upload mesh & ghost diff mesh to OpenGL if updated
        if self.mesh_dirty_for_gl {
            if let (Some(gl), Some(mesh)) = (frame.gl(), self.current_mesh.as_ref()) {
                if let Ok(mut guard) = self.renderer.lock() {
                    if let Some(r) = guard.as_mut() {
                        r.upload_mesh(gl, mesh);
                        self.mesh_dirty_for_gl = false;
                    }
                }
            }
        }
        if self.ghost_dirty_for_gl {
            if let Some(gl) = frame.gl() {
                if let Ok(mut guard) = self.renderer.lock() {
                    if let Some(r) = guard.as_mut() {
                        r.upload_ghost_mesh(gl, self.prev_mesh.as_ref());
                        self.ghost_dirty_for_gl = false;
                    }
                }
            }
        }

        if self.dirty_manifest && self.last_save.elapsed() > Duration::from_secs(2) {
            self.save_if_dirty();
        }

        // Keyboard shortcuts when not typing in a text box
        if !ctx.wants_keyboard_input() {
            ctx.input(|i| {
                if i.key_pressed(egui::Key::ArrowDown) || i.key_pressed(egui::Key::N) {
                    self.step_part(1);
                } else if i.key_pressed(egui::Key::ArrowUp) || i.key_pressed(egui::Key::P) {
                    self.step_part(-1);
                } else if i.key_pressed(egui::Key::R) {
                    self.set_camera_target(CameraState::default(), false);
                } else if i.key_pressed(egui::Key::W) {
                    self.wireframe = !self.wireframe;
                } else if i.key_pressed(egui::Key::S) && !i.modifiers.command {
                    self.snap_edges = !self.snap_edges;
                    self.status_toast = format!(
                        "Highlight edge snap {}",
                        if self.snap_edges { "on" } else { "off" }
                    );
                } else if i.key_pressed(egui::Key::H) {
                    self.show_overhangs = !self.show_overhangs;
                } else if i.key_pressed(egui::Key::G) && self.prev_mesh.is_some() {
                    self.show_ghost_prev = !self.show_ghost_prev;
                } else if i.key_pressed(egui::Key::O) {
                    self.camera.ortho = !self.camera.ortho;
                } else if i.key_pressed(egui::Key::T) {
                    self.apply_preset("top", false);
                } else if i.key_pressed(egui::Key::Escape) || i.key_pressed(egui::Key::Num1) {
                    self.markup_tool = MarkupTool::Orbit;
                    self.in_progress_drag = None;
                    self.ruler_first_pt = None;
                    self.dragging_annotation = None;
                } else if i.key_pressed(egui::Key::Num2) {
                    self.markup_tool = MarkupTool::Circle;
                    self.last_draw_tool = MarkupTool::Circle;
                } else if i.key_pressed(egui::Key::Num3) {
                    self.markup_tool = MarkupTool::Freehand;
                    self.last_draw_tool = MarkupTool::Freehand;
                } else if i.key_pressed(egui::Key::Num4) {
                    self.markup_tool = MarkupTool::Arrow;
                    self.last_draw_tool = MarkupTool::Arrow;
                } else if i.key_pressed(egui::Key::Num5) {
                    self.markup_tool = MarkupTool::Select;
                } else if i.key_pressed(egui::Key::Num6) || i.key_pressed(egui::Key::M) {
                    self.markup_tool = MarkupTool::Ruler;
                    self.ruler_first_pt = None;
                } else if i.modifiers.command && i.key_pressed(egui::Key::Z) {
                    if self.active_annotations.pop().is_some() {
                        self.selected_annotation = None;
                        self.annotations_unsaved =
                            !self.active_annotations.is_empty() || !self.active_measurements.is_empty();
                    }
                }
            });
        }

        // Is the view on screen already a saved bookmark (same camera, marks, rulers)?
        let already_saved = self.pending_bookmark_meta.is_none() && self.saved_view_index().is_some();

        // === TOP TOOLBAR ===
        egui::TopBottomPanel::top("toolbar").show(ctx, |ui| {
            ui.horizontal_wrapped(|ui| {
                ui.strong("Model:");
                egui::ComboBox::from_id_salt("model_switcher")
                    .width(230.0)
                    .selected_text(
                        self.model_dir
                            .file_name()
                            .and_then(|s| s.to_str())
                            .unwrap_or("(select)"),
                    )
                    .show_ui(ui, |ui| {
                        let models = self.discovered_models.clone();
                        for m in models {
                            let label = m
                                .strip_prefix(&self.workspace_root)
                                .unwrap_or(&m)
                                .to_string_lossy()
                                .into_owned();
                            if ui.selectable_label(m == self.model_dir, label).clicked() {
                                self.open_directory(m);
                            }
                        }
                    });

                let resp = ui.add(
                    egui::TextEdit::singleline(&mut self.dir_input)
                        .desired_width(210.0)
                        .hint_text("Path to model or stl/ dir"),
                );
                if (resp.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)))
                    || ui.button("Open").clicked()
                {
                    let p = PathBuf::from(self.dir_input.trim());
                    if p.exists() {
                        self.open_directory(p);
                    } else {
                        self.status_toast = format!("Path not found: {}", p.display());
                    }
                }

                ui.separator();
                for (label, yaw, pitch, ortho) in PRESETS {
                    if ui.button(label).clicked() {
                        self.set_camera_target(
                            CameraState {
                                yaw,
                                pitch,
                                distance: self.camera.distance,
                                pan: [0.0, 0.0, 0.0],
                                ortho,
                            },
                            false,
                        );
                    }
                }
                ui.separator();
                ui.checkbox(&mut self.camera.ortho, "Ortho (O)");
                ui.checkbox(&mut self.wireframe, "Wire (W)");
                ui.checkbox(&mut self.show_grid, "Grid");
                ui.checkbox(&mut self.snap_edges, "Snap (S)").on_hover_text(
                    "Highlight strokes snap to the part's sharp edges (rims, chamfers, corners) \
                     and hold their depth, so a line traced along an edge stays on it from every angle",
                );
                ui.checkbox(&mut self.show_overhangs, "Overhangs (H)")
                    .on_hover_text("Highlight faces > 45° overhang (orange/red) and Z=0 print bed (teal)");
                ui.add_enabled(
                    self.prev_mesh.is_some(),
                    egui::Checkbox::new(&mut self.show_ghost_prev, "Ghost Diff (G)"),
                )
                .on_hover_text("Overlay previous STL before hot-reload in translucent orange");
                ui.separator();
                let theme_lbl = if dark_mode { "Light UI" } else { "Dark UI" };
                if ui
                    .button(theme_lbl)
                    .on_hover_text("Toggle Light / Dark UI theme")
                    .clicked()
                {
                    self.theme_override = Some(!dark_mode);
                }
            });

            ui.horizontal_wrapped(|ui| {
                ui.strong("Tools:");
                for (tool, label, tip) in [
                    (MarkupTool::Orbit, "Orbit (1)", "Rotate/pan/zoom the 3D part (Esc or 1)"),
                    (MarkupTool::Circle, "Circle (2)", "Drag to circle a hole, edge, or feature in 3D (2)"),
                    (MarkupTool::Freehand, "Highlight (3)", "Freehand circle or trace along 3D edges (3)"),
                    (MarkupTool::Arrow, "Arrow (4)", "Drag a 3D arrow pointing to a feature (4)"),
                    (MarkupTool::Select, "Move/Edit (5)", "Click any mark to select & drag/resize it on the 3D surface (5)"),
                    (MarkupTool::Ruler, "Ruler (M)", "Click two 3D points to measure in mm and decimal inches (6 or M)"),
                ] {
                    let active = self.markup_tool == tool;
                    let (fill, text_col, stroke) = if active {
                        let accent = match tool {
                            MarkupTool::Orbit | MarkupTool::Select => egui::Color32::from_rgb(56, 114, 210),
                            MarkupTool::Ruler => egui::Color32::from_rgb(196, 138, 12),
                            _ => self.markup_color.color32(),
                        };
                        let txt = match tool {
                            MarkupTool::Orbit | MarkupTool::Select | MarkupTool::Ruler => egui::Color32::WHITE,
                            _ => self.markup_color.text_on_swatch(),
                        };
                        (accent, txt, egui::Stroke::new(1.2_f32, accent))
                    } else if dark_mode {
                        (
                            egui::Color32::from_rgb(48, 52, 60),
                            egui::Color32::from_rgb(225, 230, 238),
                            egui::Stroke::new(1.0_f32, egui::Color32::from_rgb(76, 82, 94)),
                        )
                    } else {
                        (
                            egui::Color32::from_rgb(238, 240, 245),
                            egui::Color32::from_rgb(30, 34, 42),
                            egui::Stroke::new(1.0_f32, egui::Color32::from_rgb(186, 192, 202)),
                        )
                    };
                    let btn = egui::Button::new(egui::RichText::new(label).color(text_col).strong())
                        .fill(fill)
                        .stroke(stroke);
                    if ui.add(btn).on_hover_text(tip).clicked() {
                        self.markup_tool = tool;
                        if matches!(tool, MarkupTool::Circle | MarkupTool::Freehand | MarkupTool::Arrow) {
                            self.last_draw_tool = tool;
                        }
                        if tool != MarkupTool::Ruler {
                            self.ruler_first_pt = None;
                        }
                    }
                }

                ui.add_space(4.0);
                for col in MarkupColor::ALL {
                    let selected = self.markup_color == col;
                    let (rect, resp) = ui.allocate_exact_size(egui::vec2(20.0, 20.0), egui::Sense::click());
                    let center = rect.center();
                    if selected {
                        let ring = if dark_mode {
                            egui::Color32::WHITE
                        } else {
                            egui::Color32::from_rgb(24, 28, 36)
                        };
                        ui.painter().circle_stroke(center, 9.5, egui::Stroke::new(2.2_f32, ring));
                    }
                    ui.painter().circle_filled(center, 7.2, col.color32());
                    ui.painter().circle_stroke(
                        center,
                        7.2,
                        egui::Stroke::new(0.8_f32, egui::Color32::from_black_alpha(110)),
                    );
                    if resp
                        .on_hover_text(format!("{} color (recolors selected mark or activates draw)", col.label()))
                        .clicked()
                    {
                        self.markup_color = col;
                        if self.markup_tool == MarkupTool::Select {
                            if let Some(si) = self.selected_annotation {
                                if let Some(a) = self.active_annotations.get_mut(si) {
                                    a.color = col;
                                    self.annotations_unsaved = true;
                                }
                            }
                        } else if self.markup_tool == MarkupTool::Orbit {
                            self.markup_tool = self.last_draw_tool;
                        }
                    }
                }

                ui.add_space(4.0);
                let has_any = !self.active_annotations.is_empty() || !self.active_measurements.is_empty();
                if ui
                    .add_enabled(!self.active_annotations.is_empty(), egui::Button::new("Undo"))
                    .on_hover_text("Remove last mark (Ctrl+Z)")
                    .clicked()
                {
                    self.active_annotations.pop();
                    self.selected_annotation = None;
                    self.annotations_unsaved =
                        !self.active_annotations.is_empty() || !self.active_measurements.is_empty();
                }
                if ui
                    .add_enabled(has_any, egui::Button::new("Clear"))
                    .on_hover_text("Clear marks and rulers on viewport")
                    .clicked()
                {
                    self.clear_active_overlays();
                }
                if has_any {
                    let total_overlays = self.active_annotations.len() + self.active_measurements.len();
                    // Green while there is something new to save; plain once this exact
                    // view is in the manifest, so a second click is clearly a re-capture.
                    let (save_btn, tip) = if already_saved {
                        (
                            egui::Button::new("Saved ✔ (re-capture)"),
                            "This view and its marks are already saved. Click to take its screenshot again (no second copy is added).",
                        )
                    } else {
                        (
                            egui::Button::new(
                                egui::RichText::new(format!("Save Annotated View ({total_overlays})"))
                                    .color(egui::Color32::WHITE)
                                    .strong(),
                            )
                            .fill(egui::Color32::from_rgb(34, 139, 76)),
                            "Save screenshot with 3D marks & rulers burned in + add to REVIEW.md",
                        )
                    };
                    if ui.add(save_btn).on_hover_text(tip).clicked() {
                        self.trigger_bookmark_capture(None, None, None, None, true, None);
                    }
                }

                ui.separator();
                ui.label("Slice:");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::None, "Off");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::X, "X");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::Y, "Y");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::Z, "Z");
                if self.slice_axis != SliceAxis::None {
                    ui.add(egui::Slider::new(&mut self.slice_pos, -1.05..=1.05).text("Plane"));
                    if ui.small_button("Mid").on_hover_text("Snap slice to midpoint (0.0)").clicked() {
                        self.slice_pos = 0.0;
                    }
                    ui.checkbox(&mut self.slice_flip, "Flip");
                }
                ui.separator();
                if ui.button("Save Manifest").clicked() {
                    self.dirty_manifest = true;
                    self.save_if_dirty();
                }
                if !self.status_toast.is_empty() {
                    ui.separator();
                    let toast_col = if dark_mode {
                        egui::Color32::from_rgb(130, 210, 150)
                    } else {
                        egui::Color32::from_rgb(20, 125, 62)
                    };
                    ui.colored_label(toast_col, &self.status_toast);
                }
            });

            // Optional Guided Walkthrough Agenda Banner
            if self.show_agenda_banner && !self.manifest.agenda.is_empty() {
                let idx = self.agenda_idx.unwrap_or(0).min(self.manifest.agenda.len() - 1);
                let item = self.manifest.agenda[idx].clone();
                ui.separator();
                ui.horizontal_wrapped(|ui| {
                    let badge_bg = egui::Color32::from_rgb(56, 114, 210);
                    ui.label(
                        egui::RichText::new(format!(
                            " Agenda {}/{} ",
                            idx + 1,
                            self.manifest.agenda.len()
                        ))
                        .background_color(badge_bg)
                        .color(egui::Color32::WHITE)
                        .strong(),
                    );
                    ui.strong(&item.title);
                    if !item.talking_points.is_empty() {
                        ui.label("—");
                        ui.label(&item.talking_points);
                    }
                    if ui.small_button("◀ Prev").clicked() {
                        let prev = (idx + self.manifest.agenda.len() - 1) % self.manifest.agenda.len();
                        let _ = self.apply_agenda_item(prev);
                    }
                    if ui.small_button("Apply View").clicked() {
                        let _ = self.apply_agenda_item(idx);
                    }
                    if ui.small_button("Next ▶").clicked() {
                        let next = (idx + 1) % self.manifest.agenda.len();
                        let _ = self.apply_agenda_item(next);
                    }
                    if ui.small_button("Hide").clicked() {
                        self.show_agenda_banner = false;
                    }
                });
            }
        });

        // === LEFT PART LIST SIDEBAR ===
        egui::SidePanel::left("parts_panel")
            .resizable(true)
            .default_width(240.0)
            .min_width(180.0)
            .max_width(360.0)
            .show(ctx, |ui| {
                let total = self.part_list.len();
                let approved = self
                    .manifest
                    .parts
                    .values()
                    .filter(|p| p.status == ReviewStatus::Approved)
                    .count();
                let needs_fix = self
                    .manifest
                    .parts
                    .values()
                    .filter(|p| p.status == ReviewStatus::NeedsFix)
                    .count();
                ui.heading(format!("Parts ({total})"));
                ui.label(format!(
                    "Approved: {approved}  |  Needs Fix: {needs_fix}  |  Left: {}",
                    total.saturating_sub(approved + needs_fix)
                ));
                let frac = if total > 0 {
                    (approved + needs_fix) as f32 / total as f32
                } else {
                    0.0
                };
                ui.add(egui::ProgressBar::new(frac).show_percentage());

                ui.horizontal(|ui| {
                    ui.add(
                        egui::TextEdit::singleline(&mut self.filter_text)
                            .desired_width(130.0)
                            .hint_text("Filter parts..."),
                    );
                    if ui.button("Prev").clicked() {
                        self.step_part(-1);
                    }
                    if ui.button("Next").clicked() {
                        self.step_part(1);
                    }
                });
                ui.horizontal(|ui| {
                    ui.selectable_value(&mut self.filter_status, None, "All");
                    ui.selectable_value(
                        &mut self.filter_status,
                        Some(ReviewStatus::Pending),
                        "Pending",
                    );
                    ui.selectable_value(
                        &mut self.filter_status,
                        Some(ReviewStatus::NeedsFix),
                        "Fix",
                    );
                    ui.selectable_value(
                        &mut self.filter_status,
                        Some(ReviewStatus::Approved),
                        "OK",
                    );
                });
                ui.separator();

                egui::ScrollArea::vertical().show(ui, |ui| {
                    let q = self.filter_text.to_lowercase();
                    let mut clicked_idx = None;
                    for (idx, (stem, _)) in self.part_list.iter().enumerate() {
                        if !q.is_empty() && !stem.to_lowercase().contains(&q) {
                            continue;
                        }
                        let part_entry = self.manifest.parts.get(stem);
                        let st = part_entry.map(|p| p.status).unwrap_or_default();
                        if let Some(want) = self.filter_status {
                            if st != want {
                                continue;
                            }
                        }
                        let has_notes = part_entry
                            .map(|p| !p.notes.trim().is_empty())
                            .unwrap_or(false);
                        let bm_count = part_entry.map(|p| p.bookmarks.len()).unwrap_or(0);
                        let open_marks = part_entry.map(|p| p.open_mark_count()).unwrap_or(0);
                        let (badge, col) = part_status_badge(st, dark_mode);
                        let mut label = format!("{badge} {stem}");
                        if has_notes {
                            label.push_str(" *");
                        }
                        if bm_count > 0 {
                            label.push_str(&format!(" [{bm_count}]"));
                        }
                        if open_marks > 0 {
                            // Marks still waiting for a fix (each id counted once).
                            label.push_str(&format!(" · {open_marks} open"));
                        }
                        let selected = idx == self.selected_idx;
                        let rich = egui::RichText::new(label).color(if selected {
                            ui.visuals().strong_text_color()
                        } else {
                            col
                        });
                        if ui.selectable_label(selected, rich).clicked() {
                            clicked_idx = Some(idx);
                        }
                    }
                    if let Some(idx) = clicked_idx {
                        self.request_switch_to_idx(idx);
                    }
                });
            });

        // === RIGHT CRITIQUE & BOOKMARKS PANEL ===
        let max_right_w = (ctx.screen_rect().width() * 0.42).clamp(300.0, 520.0);
        egui::SidePanel::right("review_panel")
            .resizable(true)
            .default_width(365.0)
            .min_width(280.0)
            .max_width(max_right_w)
            .show(ctx, |ui| {
                let Some((stem, _)) = self.part_list.get(self.selected_idx).cloned() else {
                    ui.label("No STL parts found in this folder.");
                    return;
                };
                ui.heading(&stem);
                if let Some(mesh) = &self.current_mesh {
                    ui.label(format!(
                        "{:.1} × {:.1} × {:.1} mm  ({:.2} × {:.2} × {:.2} in)  [{} tris]",
                        mesh.bbox_mm[0],
                        mesh.bbox_mm[1],
                        mesh.bbox_mm[2],
                        mesh.bbox_mm[0] / 25.4,
                        mesh.bbox_mm[1] / 25.4,
                        mesh.bbox_mm[2] / 25.4,
                        mesh.triangles
                    ));
                }
                if let Some(err) = &self.load_error {
                    ui.colored_label(egui::Color32::RED, err);
                }

                ui.separator();
                let mut changed = false;
                if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                    ui.horizontal(|ui| {
                        for (st, lbl) in [
                            (ReviewStatus::Approved, "Approved"),
                            (ReviewStatus::NeedsFix, "Needs Fix"),
                            (ReviewStatus::Pending, "Pending"),
                            (ReviewStatus::Skipped, "Skip"),
                        ] {
                            let active = entry.status == st;
                            let (fill, text_col, stroke) =
                                status_button_style(st, active, dark_mode);
                            let rich = if active {
                                egui::RichText::new(lbl).color(text_col).strong()
                            } else {
                                egui::RichText::new(lbl).color(text_col)
                            };
                            let btn = egui::Button::new(rich).fill(fill).stroke(stroke);
                            if ui.add(btn).clicked() {
                                entry.status = st;
                                entry.updated_at = Utc::now().to_rfc3339();
                                changed = true;
                            }
                        }
                    });

                    ui.add_space(6.0);
                    ui.strong("Critique Notes (type or dictate):");
                    let resp = ui.add(
                        egui::TextEdit::multiline(&mut entry.notes)
                            .desired_rows(5)
                            .desired_width(f32::INFINITY)
                            .hint_text(
                                "e.g. 'Add 0.5mm fillets to edges circled in green' or 'Check wall thickness measured by ruler'",
                            ),
                    );
                    if resp.changed() {
                        entry.updated_at = Utc::now().to_rfc3339();
                        if !entry.notes.trim().is_empty() && entry.status == ReviewStatus::Pending {
                            entry.status = ReviewStatus::NeedsFix;
                        }
                        changed = true;
                    }
                }
                if changed {
                    self.dirty_manifest = true;
                }

                let row_w = ui.max_rect().width();

                // Active 3D annotations editor (select, cycle color, resolve, edit note, delete)
                if !self.active_annotations.is_empty() {
                    ui.separator();
                    ui.horizontal(|ui| {
                        ui.strong(format!("Active 3D Markup ({})", self.active_annotations.len()));
                        if self.annotations_unsaved {
                            let badge_col = if dark_mode {
                                egui::Color32::from_rgb(250, 195, 75)
                            } else {
                                egui::Color32::from_rgb(175, 105, 0)
                            };
                            ui.colored_label(badge_col, "(unsaved)");
                        }
                        ui.checkbox(&mut self.hide_resolved, "Hide resolved")
                            .on_hover_text("Leave resolved marks out of the 3D view and of captured screenshots");
                    });
                    let mut remove_mark: Option<usize> = None;
                    let mut select_mark: Option<usize> = None;
                    let mut focus_given = false;
                    let focus_note_id = self.focus_note_id;
                    // The note gets a full-width line of its own, so it can be read whole.
                    let note_w = (row_w - 28.0).clamp(140.0, 480.0);
                    egui::ScrollArea::vertical()
                        .id_salt("active_markup_scroll")
                        .max_height(280.0)
                        .show(ui, |ui| {
                            for (i, ann) in self.active_annotations.iter_mut().enumerate() {
                                let is_sel = self.selected_annotation == Some(i);
                                ui.horizontal(|ui| {
                                    let who = if ann.author == "ai" { "AI" } else { "U" };
                                    // View index matches the screenshot badge; the persistent
                                    // id is what CLI/MCP updates use, so show both.
                                    let tag = format!("#{} id:{} {who}", i + 1, ann.id);
                                    let tag_btn = egui::Button::new(
                                        egui::RichText::new(tag)
                                            .color(ann.color.text_on_swatch())
                                            .strong()
                                            .small(),
                                    )
                                    .fill(ann.color.color32_alpha(if ann.resolved { 120 } else { 255 }));
                                    if ui
                                        .add(tag_btn)
                                        .on_hover_text("Click to select & move in 3D")
                                        .clicked()
                                    {
                                        select_mark = Some(i);
                                    }
                                    if ui.small_button("C").on_hover_text("Cycle mark color").clicked() {
                                        ann.color = ann.color.next();
                                        self.annotations_unsaved = true;
                                    }
                                    if ui
                                        .checkbox(&mut ann.resolved, "Resolved")
                                        .on_hover_text("Mark resolved (drawn dimmed)")
                                        .changed()
                                    {
                                        if !ann.resolved {
                                            ann.resolution = None;
                                        }
                                        self.annotations_unsaved = true;
                                    }
                                    if ui.small_button("X").on_hover_text("Delete this mark").clicked() {
                                        remove_mark = Some(i);
                                    }
                                    if is_sel {
                                        ui.small("◀");
                                    }
                                });
                                let resp = ui.add(
                                    egui::TextEdit::multiline(&mut ann.note)
                                        .id_salt(("mark_note", ann.id))
                                        .desired_rows(1)
                                        .desired_width(note_w)
                                        // Enter finishes the note; Shift+Enter adds a line.
                                        .return_key(Some(egui::KeyboardShortcut::new(
                                            egui::Modifiers::SHIFT,
                                            egui::Key::Enter,
                                        )))
                                        .hint_text(format!(
                                            "{} {} note... (Enter when done)",
                                            ann.color.name(),
                                            ann.kind.shape_name()
                                        )),
                                );
                                if resp.changed() {
                                    self.annotations_unsaved = true;
                                }
                                if focus_note_id == Some(ann.id) {
                                    // Just drawn: type its note straight away.
                                    resp.request_focus();
                                    resp.scroll_to_me(Some(egui::Align::Center));
                                    focus_given = true;
                                } else if resp.has_focus()
                                    && ui.input(|inp| {
                                        inp.key_pressed(egui::Key::Enter) && !inp.modifiers.shift
                                    })
                                {
                                    resp.surrender_focus();
                                }
                                if ann.resolved {
                                    let how = ann
                                        .resolution
                                        .as_deref()
                                        .filter(|r| !r.trim().is_empty())
                                        .map(|r| format!("[RESOLVED] {}", r.trim()))
                                        .unwrap_or_else(|| "[RESOLVED]".to_string());
                                    ui.add(
                                        egui::Label::new(egui::RichText::new(how).small().weak())
                                            .wrap(),
                                    );
                                }
                                ui.add_space(3.0);
                            }
                        });
                    if focus_given || focus_note_id.is_some() {
                        self.focus_note_id = None;
                    }
                    if let Some(si) = select_mark {
                        self.selected_annotation = Some(si);
                        self.markup_tool = MarkupTool::Select;
                    }
                    if let Some(i) = remove_mark {
                        self.active_annotations.remove(i);
                        self.selected_annotation = None;
                        self.annotations_unsaved =
                            !self.active_annotations.is_empty() || !self.active_measurements.is_empty();
                    }
                }

                // Active 3D point-to-point rulers (mm + decimal inches)
                if !self.active_measurements.is_empty() {
                    ui.separator();
                    ui.strong(format!("3D Rulers ({})", self.active_measurements.len()));
                    let mut remove_ruler: Option<usize> = None;
                    egui::ScrollArea::vertical()
                        .id_salt("active_rulers_scroll")
                        .max_height(95.0)
                        .show(ui, |ui| {
                            for (i, m) in self.active_measurements.iter().enumerate() {
                                ui.horizontal(|ui| {
                                    if ui.small_button("X").clicked() {
                                        remove_ruler = Some(i);
                                    }
                                    let d = m.delta_mm();
                                    ui.colored_label(
                                        m.color.ui_text_color(dark_mode),
                                        egui::RichText::new(m.formatted_label()).strong().small(),
                                    )
                                    .on_hover_text(format!(
                                        "ΔX {:.2}, ΔY {:.2}, ΔZ {:.2} mm",
                                        d[0], d[1], d[2]
                                    ));
                                });
                            }
                        });
                    if let Some(ri) = remove_ruler {
                        self.active_measurements.remove(ri);
                    }
                }

                ui.separator();
                let has_overlays =
                    !self.active_annotations.is_empty() || !self.active_measurements.is_empty();
                ui.strong(if has_overlays {
                    "Capture Annotated View + Screenshot"
                } else {
                    "Capture View Bookmark + Screenshot"
                });
                ui.add(
                    egui::TextEdit::singleline(&mut self.bookmark_label)
                        .desired_width(f32::INFINITY)
                        .hint_text("Label (e.g. Underside fillet check)"),
                );
                ui.add(
                    egui::TextEdit::singleline(&mut self.bookmark_note)
                        .desired_width(f32::INFINITY)
                        .hint_text("Short note for this view..."),
                );
                let cap_btn_lbl = if !has_overlays {
                    "Capture Current 3D View".to_string()
                } else {
                    format!(
                        "Capture Annotated View ({} mark{}, {} ruler{})",
                        self.active_annotations.len(),
                        if self.active_annotations.len() == 1 { "" } else { "s" },
                        self.active_measurements.len(),
                        if self.active_measurements.len() == 1 { "" } else { "s" },
                    )
                };
                let cap_clicked = if already_saved {
                    ui.button("Saved ✔ (re-capture this view)")
                        .on_hover_text(
                            "This view is already saved. Click to take its screenshot again; a label or note typed above is applied to it. No second copy is added.",
                        )
                        .clicked()
                } else if !has_overlays {
                    ui.button(cap_btn_lbl).clicked()
                } else {
                    let fill = egui::Color32::from_rgb(34, 139, 76);
                    ui.add(
                        egui::Button::new(
                            egui::RichText::new(cap_btn_lbl)
                                .color(egui::Color32::WHITE)
                                .strong(),
                        )
                        .fill(fill),
                    )
                    .clicked()
                };
                if cap_clicked {
                    self.trigger_bookmark_capture(None, None, None, None, true, None);
                }

                ui.separator();
                let mut restore_bm: Option<usize> = None;
                let mut delete_bm: Option<usize> = None;
                egui::ScrollArea::vertical().show(ui, |ui| {
                    if let Some(entry) = self.manifest.parts.get(&stem) {
                        if !entry.bookmarks.is_empty() {
                            ui.strong(format!("Saved Views ({})", entry.bookmarks.len()));
                            for (i, bm) in entry.bookmarks.iter().enumerate() {
                                ui.group(|ui| {
                                    ui.horizontal_wrapped(|ui| {
                                        if ui
                                            .button(&bm.label)
                                            .on_hover_text("Show this view and its marks")
                                            .clicked()
                                        {
                                            restore_bm = Some(i);
                                        }
                                        let open = bm.annotations.iter().filter(|a| !a.resolved).count();
                                        let done = bm.annotations.len() - open;
                                        let mut counts: Vec<String> = Vec::new();
                                        if open > 0 {
                                            counts.push(format!("{open} open"));
                                        }
                                        if done > 0 {
                                            counts.push(format!("{done} resolved"));
                                        }
                                        if !bm.measurements.is_empty() {
                                            counts.push(format!(
                                                "{} ruler{}",
                                                bm.measurements.len(),
                                                if bm.measurements.len() == 1 { "" } else { "s" }
                                            ));
                                        }
                                        if !counts.is_empty() {
                                            let col = if open > 0 {
                                                MarkupColor::Orange.ui_text_color(dark_mode)
                                            } else {
                                                MarkupColor::Green.ui_text_color(dark_mode)
                                            };
                                            ui.colored_label(
                                                col,
                                                egui::RichText::new(counts.join(", ")).small(),
                                            );
                                        }
                                        if ui
                                            .small_button("X")
                                            .on_hover_text("Delete this saved view and its screenshot")
                                            .clicked()
                                        {
                                            delete_bm = Some(i);
                                        }
                                    });
                                    if !bm.note.is_empty() {
                                        ui.label(&bm.note);
                                    }
                                    for (mi, ann) in bm.annotations.iter().enumerate() {
                                        let who = if ann.author == "ai" { "[AI] " } else { "" };
                                        let mut summary = format!(
                                            "#{} id={} {}{} {}",
                                            mi + 1,
                                            ann.id,
                                            who,
                                            ann.color.name(),
                                            ann.kind.shape_name(),
                                        );
                                        if !ann.note.trim().is_empty() {
                                            summary.push_str(": ");
                                            summary.push_str(ann.note.trim());
                                        }
                                        if ann.resolved {
                                            summary.push_str(" [RESOLVED]");
                                            if let Some(r) =
                                                ann.resolution.as_deref().filter(|r| !r.trim().is_empty())
                                            {
                                                summary.push(' ');
                                                summary.push_str(r.trim());
                                            }
                                        }
                                        let text = egui::RichText::new(summary).small();
                                        let text = if ann.resolved {
                                            text.weak()
                                        } else {
                                            text.color(ann.color.ui_text_color(dark_mode))
                                        };
                                        ui.add(egui::Label::new(text).wrap());
                                    }
                                    for m in &bm.measurements {
                                        ui.colored_label(
                                            m.color.ui_text_color(dark_mode),
                                            egui::RichText::new(format!(
                                                "Ruler: {}",
                                                m.formatted_label()
                                            ))
                                            .small(),
                                        );
                                    }
                                    if let Some(s) = &bm.screenshot {
                                        ui.small(s);
                                    }
                                });
                            }
                        }

                        if !entry.agent_notes.is_empty() {
                            ui.add_space(6.0);
                            ui.strong(format!("Agent Replies ({})", entry.agent_notes.len()));
                            // Newest first: the reply to the marks just made is on top.
                            for an in entry.agent_notes.iter().rev() {
                                ui.group(|ui| {
                                    let when = chrono::DateTime::parse_from_rfc3339(&an.created_at)
                                        .map(|t| {
                                            t.with_timezone(&chrono::Local)
                                                .format("%Y-%m-%d %H:%M")
                                                .to_string()
                                        })
                                        .unwrap_or_else(|_| an.created_at.clone());
                                    ui.horizontal_wrapped(|ui| {
                                        ui.label(egui::RichText::new(&an.author).strong().small());
                                        ui.label(egui::RichText::new(when).small().weak());
                                    });
                                    ui.add(egui::Label::new(&an.message).wrap());
                                });
                            }
                        }
                    }
                });

                if let Some(i) = restore_bm {
                    self.restore_bookmark(&stem, i);
                }
                if let Some(idx) = delete_bm {
                    let removed_shot = self
                        .manifest
                        .parts
                        .get_mut(&stem)
                        .and_then(|entry| {
                            if idx < entry.bookmarks.len() {
                                self.dirty_manifest = true;
                                entry.updated_at = Utc::now().to_rfc3339();
                                entry.bookmarks.remove(idx).screenshot
                            } else {
                                None
                            }
                        });
                    // Remove the snapshot file too, unless another bookmark still
                    // references it, so deleted views do not leave orphan PNGs that
                    // later captures could be confused with.
                    if let Some(shot) = removed_shot {
                        let still_used = self.manifest.screenshot_in_use(&shot);
                        if !still_used && shot.starts_with("review/snapshots/") {
                            let _ = std::fs::remove_file(self.model_dir.join(&shot));
                        }
                    }
                }
            });

        // === CENTRAL 3D VIEWPORT ===
        egui::CentralPanel::default()
            .frame(egui::Frame::NONE)
            .show(ctx, |ui| {
                let rect = ui.available_rect_before_wrap();
                let response = ui.allocate_rect(rect, egui::Sense::click_and_drag());
                let shift_held = ui.input(|i| i.modifiers.shift);
                let aspect = (rect.width() / rect.height().max(1.0)).max(0.05);
                let cam_proj_pre = CameraProjection::from_camera(self.camera, aspect);

                if response.hovered() {
                    match self.markup_tool {
                        MarkupTool::Circle | MarkupTool::Freehand | MarkupTool::Arrow | MarkupTool::Ruler
                            if !shift_held =>
                        {
                            ctx.set_cursor_icon(egui::CursorIcon::Crosshair);
                        }
                        MarkupTool::Select if !shift_held => {
                            ctx.set_cursor_icon(egui::CursorIcon::Grab);
                        }
                        _ => {}
                    }
                }

                // Primary interaction depends on active tool (Shift+drag always orbits!)
                if self.markup_tool == MarkupTool::Orbit || shift_held {
                    if response.dragged_by(egui::PointerButton::Primary) {
                        self.camera_anim = None;
                        let delta = response.drag_delta();
                        self.camera.yaw -= delta.x * 0.01;
                        self.camera.pitch = (self.camera.pitch + delta.y * 0.01).clamp(-1.565, 1.565);
                    }
                    if self.markup_tool == MarkupTool::Orbit && response.double_clicked() {
                        self.set_camera_target(CameraState::default(), false);
                    }
                } else if self.markup_tool == MarkupTool::Select {
                    if response.clicked_by(egui::PointerButton::Primary) {
                        if let Some(pos) = response.interact_pointer_pos() {
                            self.selected_annotation = hit_test_annotations(
                                &self.active_annotations,
                                self.selected_annotation,
                                &cam_proj_pre,
                                rect,
                                pos,
                            )
                            .map(|(idx, _)| idx);
                        }
                    }
                    if response.drag_started_by(egui::PointerButton::Primary) {
                        if let Some(pos) = response.interact_pointer_pos() {
                            if let Some((idx, handle)) = hit_test_annotations(
                                &self.active_annotations,
                                self.selected_annotation,
                                &cam_proj_pre,
                                rect,
                                pos,
                            ) {
                                self.selected_annotation = Some(idx);
                                self.dragging_annotation = Some((idx, handle));
                            } else {
                                self.dragging_annotation = None;
                            }
                        }
                    }
                    if response.dragged_by(egui::PointerButton::Primary) {
                        if let (Some((idx, handle)), Some(pos)) =
                            (self.dragging_annotation, response.interact_pointer_pos())
                        {
                            if let Some(ann) = self.active_annotations.get_mut(idx) {
                                let norm = from_screen(rect, pos);
                                apply_annotation_drag(
                                    ann,
                                    handle,
                                    norm,
                                    &cam_proj_pre,
                                    self.current_mesh.as_ref(),
                                );
                                self.annotations_unsaved = true;
                            }
                        } else {
                            // Dragging empty background in Select mode smoothly orbits!
                            self.camera_anim = None;
                            let delta = response.drag_delta();
                            self.camera.yaw -= delta.x * 0.01;
                            self.camera.pitch =
                                (self.camera.pitch + delta.y * 0.01).clamp(-1.565, 1.565);
                        }
                    }
                    if response.drag_stopped_by(egui::PointerButton::Primary) {
                        self.dragging_annotation = None;
                    }
                } else if self.markup_tool == MarkupTool::Ruler {
                    if response.clicked_by(egui::PointerButton::Primary) {
                        if let (Some(pos), Some(mesh)) =
                            (response.interact_pointer_pos(), self.current_mesh.as_ref())
                        {
                            let norm = from_screen(rect, pos);
                            if let Some(pt3) =
                                pick_surface_point(norm, &cam_proj_pre, Some(mesh), Vec3::ZERO)
                            {
                                if let Some(first) = self.ruler_first_pt.take() {
                                    let m = Measurement3D::from_norm_points(
                                        first,
                                        pt3,
                                        mesh,
                                        String::new(),
                                        self.markup_color,
                                    );
                                    self.status_toast = format!("Measured: {}", m.formatted_label());
                                    self.active_measurements.push(m);
                                    self.annotations_unsaved = true;
                                } else {
                                    self.ruler_first_pt = Some(pt3);
                                    self.status_toast =
                                        "Ruler: click second point on the 3D part...".to_string();
                                }
                            }
                        }
                    }
                } else {
                    // Draw modes: Circle / Freehand / Arrow
                    if response.drag_started_by(egui::PointerButton::Primary) {
                        if let Some(pos) = response.interact_pointer_pos() {
                            let p = from_screen(rect, pos);
                            self.in_progress_drag = Some(match self.markup_tool {
                                MarkupTool::Circle => InProgressDrag::Ellipse { start: p, current: p },
                                MarkupTool::Freehand => {
                                    let mesh = self.current_mesh.as_ref();
                                    let snap = self
                                        .snap_edges
                                        .then(|| STROKE_SNAP_PX / rect.height().max(1.0));
                                    let mut tracer =
                                        StrokeTracer::new(&cam_proj_pre, mesh, aspect, snap);
                                    tracer.push(p, &cam_proj_pre, mesh);
                                    InProgressDrag::Freehand { tracer }
                                }
                                MarkupTool::Arrow => InProgressDrag::Arrow { start: p, current: p },
                                _ => unreachable!(),
                            });
                        }
                    }
                    if response.dragged_by(egui::PointerButton::Primary) {
                        if let (Some(drag), Some(pos)) =
                            (self.in_progress_drag.as_mut(), response.interact_pointer_pos())
                        {
                            let p = from_screen(rect, pos);
                            match drag {
                                InProgressDrag::Ellipse { current, .. }
                                | InProgressDrag::Arrow { current, .. } => {
                                    *current = p;
                                }
                                InProgressDrag::Freehand { tracer } => {
                                    let moved = tracer.last_screen_point().map_or(true, |last| {
                                        let dx = p[0] - last[0];
                                        let dy = p[1] - last[1];
                                        dx * dx + dy * dy > 0.000015
                                    });
                                    if moved {
                                        tracer.push(p, &cam_proj_pre, self.current_mesh.as_ref());
                                    }
                                }
                            }
                        }
                    }
                    if response.drag_stopped_by(egui::PointerButton::Primary) {
                        if let Some(drag) = self.in_progress_drag.take() {
                            if let Some(ann) = drag.to_annotation(
                                &cam_proj_pre,
                                self.current_mesh.as_ref(),
                                self.markup_color,
                                self.markup_stroke,
                            ) {
                                if let InProgressDrag::Freehand { tracer } = &drag {
                                    if self.snap_edges {
                                        self.status_toast = format!(
                                            "Highlight: {} of {} points on an edge (S turns edge snap off)",
                                            tracer.snapped_count(),
                                            tracer.len()
                                        );
                                    }
                                }
                                // The note box of the new mark takes the keyboard, so the
                                // comment can be typed at once; Enter goes back to drawing.
                                self.focus_note_id = Some(ann.id);
                                self.active_annotations.push(ann);
                                self.selected_annotation = Some(self.active_annotations.len() - 1);
                                self.annotations_unsaved = true;
                            }
                        }
                    }
                }

                // Pan & Zoom work in every mode
                if response.dragged_by(egui::PointerButton::Secondary)
                    || response.dragged_by(egui::PointerButton::Middle)
                {
                    self.camera_anim = None;
                    let delta = response.drag_delta();
                    let speed = self.camera.distance * 0.0015;
                    let cy = self.camera.yaw.cos();
                    let sy = self.camera.yaw.sin();
                    let right = [cy, sy, 0.0];
                    self.camera.pan[0] -= right[0] * delta.x * speed;
                    self.camera.pan[1] -= right[1] * delta.x * speed;
                    self.camera.pan[2] += delta.y * speed;
                }
                if response.hovered() {
                    let scroll = ui.input(|i| i.raw_scroll_delta.y);
                    if scroll.abs() > 0.0 {
                        self.camera_anim = None;
                        let factor = (-scroll * 0.002).exp();
                        self.camera.distance = (self.camera.distance * factor).clamp(0.4, 12.0);
                    }
                }

                let (min_norm_z, bed_eps_norm) = self
                    .current_mesh
                    .as_ref()
                    .map(|m| (m.min_norm_z(), m.length_from_mm(0.45)))
                    .unwrap_or((-1.0, 0.01));
                let opts = RenderOptions {
                    camera: self.camera,
                    wireframe: self.wireframe,
                    show_grid: self.show_grid,
                    show_overhangs: self.show_overhangs,
                    show_ghost_prev: self.show_ghost_prev,
                    min_norm_z,
                    bed_eps_norm,
                    ghost_model: self.ghost_model_matrix(),
                    slice_axis: self.slice_axis,
                    slice_pos: self.slice_pos,
                    slice_flip: self.slice_flip,
                    part_color: self.part_color,
                };
                let renderer = self.renderer.clone();
                let callback = egui::PaintCallback {
                    rect,
                    callback: Arc::new(CallbackFn::new(move |info, painter| {
                        let vp = info.viewport_in_pixels();
                        if let Ok(mut guard) = renderer.lock() {
                            if let Some(r) = guard.as_mut() {
                                r.paint(
                                    painter.gl(),
                                    [vp.left_px, vp.from_bottom_px, vp.width_px, vp.height_px],
                                    &opts,
                                );
                            }
                        }
                    })),
                };
                let painter = ui.painter().with_clip_rect(rect);
                painter.add(callback);

                // Project 3D annotations & 3D rulers through the live camera
                let cam_proj = CameraProjection::from_camera(self.camera, aspect);
                for (i, ann) in self.active_annotations.iter().enumerate() {
                    if ann.resolved && self.hide_resolved {
                        continue;
                    }
                    let is_sel = self.selected_annotation == Some(i)
                        && self.markup_tool == MarkupTool::Select;
                    paint_annotation_egui(
                        &painter,
                        rect,
                        ann,
                        &cam_proj,
                        self.current_mesh.as_ref(),
                        Some(i + 1),
                        is_sel,
                    );
                }
                if let Some(drag) = &self.in_progress_drag {
                    if let Some(preview) = drag.to_annotation(
                        &cam_proj,
                        self.current_mesh.as_ref(),
                        self.markup_color,
                        self.markup_stroke,
                    ) {
                        paint_annotation_egui(
                            &painter,
                            rect,
                            &preview,
                            &cam_proj,
                            self.current_mesh.as_ref(),
                            Some(self.active_annotations.len() + 1),
                            false,
                        );
                    }
                }
                for m in &self.active_measurements {
                    paint_measurement_egui(&painter, rect, m, &cam_proj);
                }
                // Live ruler preview from first clicked point to current cursor
                if self.markup_tool == MarkupTool::Ruler {
                    if let (Some(first), Some(pos), Some(mesh)) = (
                        self.ruler_first_pt,
                        response.hover_pos(),
                        self.current_mesh.as_ref(),
                    ) {
                        let norm = from_screen(rect, pos);
                        if let Some(second) = pick_surface_point(norm, &cam_proj, Some(mesh), first)
                        {
                            let preview = Measurement3D::from_norm_points(
                                first,
                                second,
                                mesh,
                                String::new(),
                                self.markup_color,
                            );
                            paint_measurement_egui(&painter, rect, &preview, &cam_proj);
                        }
                    }
                }

                // Bottom-left controls hint overlay
                let hint = match self.markup_tool {
                    MarkupTool::Orbit => {
                        "Drag: Orbit | Right-drag: Pan | Scroll: Zoom | 2/3/4: Mark | 5: Move/Edit | M: Ruler (mm/in) | N/P: Next/Prev".to_string()
                    }
                    MarkupTool::Select => {
                        "MOVE/EDIT MODE: Click a mark to select | Drag mark/handle on 3D surface | Drag background: Orbit | Esc/1: Orbit".to_string()
                    }
                    MarkupTool::Ruler => {
                        if self.ruler_first_pt.is_some() {
                            "RULER MODE: Click 2nd 3D point to pin measurement (mm + in) | Esc: Cancel".to_string()
                        } else {
                            "RULER MODE: Click 1st 3D point on the part | Shift+drag: Orbit | Esc/1: Orbit".to_string()
                        }
                    }
                    tool => {
                        let tname = match tool {
                            MarkupTool::Circle => "Circle",
                            MarkupTool::Freehand => "Highlight",
                            MarkupTool::Arrow => "Arrow",
                            _ => unreachable!(),
                        };
                        format!(
                            "DRAW MODE ({} {}{}): Drag to mark in 3D | Shift+drag: Orbit | S: Edge snap | 5: Move/Edit | Esc/1: Orbit",
                            self.markup_color.label(),
                            tname,
                            match (tool, self.snap_edges) {
                                (MarkupTool::Freehand, true) => ", edge snap on",
                                (MarkupTool::Freehand, false) => ", edge snap off",
                                _ => "",
                            }
                        )
                    }
                };
                let hint_pos = egui::pos2(rect.left() + 10.0, rect.bottom() - 10.0);
                painter.text(
                    hint_pos,
                    egui::Align2::LEFT_BOTTOM,
                    hint,
                    egui::FontId::proportional(12.0),
                    egui::Color32::from_rgba_unmultiplied(215, 225, 240, 210),
                );

                // Bottom-right overlay legend when Overhangs or Ghost Diff is active
                if self.show_overhangs || (self.show_ghost_prev && self.prev_mesh.is_some()) {
                    let mut legend = Vec::new();
                    if self.show_overhangs {
                        legend.push("Overhangs: Teal=Bed | Orange=45-60° | Red=>60°");
                    }
                    if self.show_ghost_prev && self.prev_mesh.is_some() {
                        legend.push("Ghost Diff: Translucent Orange = Previous STL");
                    }
                    let text = legend.join("   •   ");
                    let pos = egui::pos2(rect.right() - 10.0, rect.bottom() - 10.0);
                    painter.text(
                        pos,
                        egui::Align2::RIGHT_BOTTOM,
                        text,
                        egui::FontId::proportional(12.0),
                        egui::Color32::from_rgba_unmultiplied(255, 210, 140, 235),
                    );
                }
            });

        ctx.request_repaint_after(Duration::from_millis(250));
    }
}
