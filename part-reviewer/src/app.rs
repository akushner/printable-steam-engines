use crate::manifest::{
    discover_model_folders, list_stl_files, resolve_model_dirs, CameraState, FocusCommand,
    PartReview, ReviewManifest, ReviewStatus, ViewBookmark,
};
use crate::mesh::LoadedMesh;
use crate::renderer::{CaptureRequest, GlRenderer, RenderOptions, SliceAxis};
use chrono::Utc;
use eframe::egui;
use eframe::egui_glow::CallbackFn;
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

const PRESETS: [(&str, f32, f32, bool); 7] = [
    ("Iso", 0.65, 0.45, false),
    ("Top (Z+)", 0.0, 1.565, true),
    ("Bottom (Z-)", 0.0, -1.565, true),
    ("Front (Y-)", 0.0, 0.0, true),
    ("Back (Y+)", std::f32::consts::PI, 0.0, true),
    ("Left (X-)", -std::f32::consts::FRAC_PI_2, 0.0, true),
    ("Right (X+)", std::f32::consts::FRAC_PI_2, 0.0, true),
];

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
    load_error: Option<String>,
    mesh_dirty_for_gl: bool,

    camera: CameraState,
    wireframe: bool,
    show_grid: bool,
    slice_axis: SliceAxis,
    slice_pos: f32,
    slice_flip: bool,
    part_color: [f32; 3],

    bookmark_label: String,
    bookmark_note: String,
    pending_bookmark_meta: Option<(String, String, CameraState, String)>,

    status_toast: String,
    dirty_manifest: bool,
    last_save: Instant,
    last_ipc_poll: Instant,
    last_cmd_ts: String,

    renderer: Arc<Mutex<Option<GlRenderer>>>,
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
            load_error: None,
            mesh_dirty_for_gl: false,
            camera: CameraState::default(),
            wireframe: false,
            show_grid: true,
            slice_axis: SliceAxis::None,
            slice_pos: 0.0,
            slice_flip: false,
            part_color: [0.58, 0.65, 0.74],
            bookmark_label: String::new(),
            bookmark_note: String::new(),
            pending_bookmark_meta: None,
            status_toast: String::new(),
            dirty_manifest: false,
            last_save: Instant::now(),
            last_ipc_poll: Instant::now(),
            last_cmd_ts: String::new(),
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
        self.manifest = ReviewManifest::load_or_create(&model_dir, &stl_dir);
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
        self.selected_idx = 0;
        self.load_selected_part();
        self.status_toast = format!(
            "Loaded {} STL parts from {}",
            self.part_list.len(),
            stl_dir.display()
        );
    }

    fn load_selected_part(&mut self) {
        self.current_mesh = None;
        self.load_error = None;
        self.mesh_dirty_for_gl = false;
        let Some((stem, path)) = self.part_list.get(self.selected_idx).cloned() else {
            return;
        };
        match LoadedMesh::load_stl(&path) {
            Ok(mesh) => {
                if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                    entry.bbox_mm = mesh.bbox_mm;
                    entry.triangles = mesh.triangles;
                    entry.stl_path = path.to_string_lossy().into_owned();
                }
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

    fn select_part_by_name(&mut self, name: &str) -> bool {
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

    fn apply_preset(&mut self, preset: &str) {
        let p = preset.to_lowercase();
        for (label, yaw, pitch, ortho) in PRESETS {
            if label.to_lowercase().starts_with(&p) {
                self.camera.yaw = yaw;
                self.camera.pitch = pitch;
                self.camera.ortho = ortho;
                self.camera.pan = [0.0, 0.0, 0.0];
                return;
            }
        }
    }

    fn save_if_dirty(&mut self) {
        if !self.dirty_manifest || self.model_dir.as_os_str().is_empty() {
            return;
        }
        match self.manifest.save(&self.model_dir) {
            Ok(()) => {
                self.dirty_manifest = false;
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

    fn poll_mcp_ipc(&mut self) {
        if self.last_ipc_poll.elapsed() < Duration::from_millis(400) {
            return;
        }
        self.last_ipc_poll = Instant::now();
        let cmd_path = ReviewManifest::command_path(&self.model_dir);
        if let Ok(raw) = std::fs::read_to_string(&cmd_path) {
            if let Ok(cmd) = serde_json::from_str::<FocusCommand>(&raw) {
                if cmd.timestamp != self.last_cmd_ts {
                    self.last_cmd_ts = cmd.timestamp.clone();
                    if self.select_part_by_name(&cmd.part_name) {
                        if let Some(preset) = &cmd.preset {
                            self.apply_preset(preset);
                        }
                        if let Some(cam) = cmd.camera {
                            self.camera.ortho = cam.ortho;
                        }
                        self.status_toast = format!("MCP focused part '{}'", cmd.part_name);
                    }
                    // Also reload any new agent notes from manifest on disk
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

    fn step_part(&mut self, delta: isize) {
        if self.part_list.is_empty() {
            return;
        }
        self.save_if_dirty();
        let len = self.part_list.len() as isize;
        let next = (self.selected_idx as isize + delta).rem_euclid(len) as usize;
        self.selected_idx = next;
        self.load_selected_part();
    }

    fn trigger_bookmark_capture(&mut self) {
        let Some((stem, _)) = self.part_list.get(self.selected_idx).cloned() else {
            return;
        };
        let count = self
            .manifest
            .parts
            .get(&stem)
            .map(|p| p.bookmarks.len() + 1)
            .unwrap_or(1);
        let label = if self.bookmark_label.trim().is_empty() {
            format!("View {count}")
        } else {
            self.bookmark_label.trim().to_string()
        };
        let note = self.bookmark_note.trim().to_string();
        let rel = format!("review/snapshots/{stem}_{count:02}.png");
        let full = self.model_dir.join(&rel);
        if let Ok(mut guard) = self.renderer.lock() {
            if let Some(r) = guard.as_mut() {
                r.pending_capture = Some(CaptureRequest { path: full });
            }
        }
        self.pending_bookmark_meta = Some((label, note, self.camera, rel));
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
            if let Some((label, note, camera, rel)) = self.pending_bookmark_meta.take() {
                if let Some((stem, _)) = self.part_list.get(self.selected_idx).cloned() {
                    let shot = match res {
                        Ok(_) => {
                            self.status_toast = format!("Saved view bookmark -> {rel}");
                            Some(rel)
                        }
                        Err(e) => {
                            self.status_toast = format!("Bookmark saved (screenshot err: {e})");
                            None
                        }
                    };
                    if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                        entry.bookmarks.push(ViewBookmark {
                            label,
                            note,
                            camera,
                            screenshot: shot,
                            created_at: Utc::now().to_rfc3339(),
                        });
                        entry.updated_at = Utc::now().to_rfc3339();
                        self.dirty_manifest = true;
                        self.save_if_dirty();
                    }
                }
            }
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
        self.poll_mcp_ipc();
        self.finish_pending_capture();

        // Upload mesh to OpenGL if a new part was loaded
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

        // Auto-save every 2 seconds if dirty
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
                    self.camera = CameraState::default();
                } else if i.key_pressed(egui::Key::W) {
                    self.wireframe = !self.wireframe;
                } else if i.key_pressed(egui::Key::O) {
                    self.camera.ortho = !self.camera.ortho;
                } else if i.key_pressed(egui::Key::T) {
                    self.apply_preset("top");
                }
            });
        }

        // === TOP TOOLBAR ===
        egui::TopBottomPanel::top("toolbar").show(ctx, |ui| {
            ui.horizontal_wrapped(|ui| {
                ui.strong("Model:");
                egui::ComboBox::from_id_salt("model_switcher")
                    .width(260.0)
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
                        .desired_width(240.0)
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
                        self.camera.yaw = yaw;
                        self.camera.pitch = pitch;
                        self.camera.ortho = ortho;
                        self.camera.pan = [0.0, 0.0, 0.0];
                    }
                }
                ui.separator();
                ui.checkbox(&mut self.camera.ortho, "Ortho (O)");
                ui.checkbox(&mut self.wireframe, "Wire (W)");
                ui.checkbox(&mut self.show_grid, "Grid");
            });

            ui.horizontal(|ui| {
                ui.label("Cross-section:");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::None, "Off");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::X, "X");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::Y, "Y");
                ui.selectable_value(&mut self.slice_axis, SliceAxis::Z, "Z");
                if self.slice_axis != SliceAxis::None {
                    ui.add(egui::Slider::new(&mut self.slice_pos, -1.05..=1.05).text("Plane"));
                    ui.checkbox(&mut self.slice_flip, "Flip");
                }
                ui.separator();
                if ui.button("Save Manifest Now").clicked() {
                    self.dirty_manifest = true;
                    self.save_if_dirty();
                }
                if !self.status_toast.is_empty() {
                    ui.separator();
                    ui.colored_label(egui::Color32::from_rgb(130, 200, 145), &self.status_toast);
                }
            });
        });

        // === LEFT PART LIST SIDEBAR ===
        egui::SidePanel::left("parts_panel")
            .resizable(true)
            .default_width(250.0)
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
                            .desired_width(140.0)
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
                        let st = self
                            .manifest
                            .parts
                            .get(stem)
                            .map(|p| p.status)
                            .unwrap_or_default();
                        if let Some(want) = self.filter_status {
                            if st != want {
                                continue;
                            }
                        }
                        let has_notes = self
                            .manifest
                            .parts
                            .get(stem)
                            .map(|p| !p.notes.trim().is_empty())
                            .unwrap_or(false);
                        let (badge, col) = match st {
                            ReviewStatus::Pending => ("[ ]", egui::Color32::GRAY),
                            ReviewStatus::Approved => ("[OK]", egui::Color32::from_rgb(80, 210, 120)),
                            ReviewStatus::NeedsFix => ("[FIX]", egui::Color32::from_rgb(245, 110, 90)),
                            ReviewStatus::Skipped => ("[-]", egui::Color32::from_rgb(160, 160, 120)),
                        };
                        let label = if has_notes {
                            format!("{badge} {stem} *")
                        } else {
                            format!("{badge} {stem}")
                        };
                        let selected = idx == self.selected_idx;
                        let rich = egui::RichText::new(label).color(if selected {
                            egui::Color32::WHITE
                        } else {
                            col
                        });
                        if ui.selectable_label(selected, rich).clicked() {
                            clicked_idx = Some(idx);
                        }
                    }
                    if let Some(idx) = clicked_idx {
                        if idx != self.selected_idx {
                            self.save_if_dirty();
                            self.selected_idx = idx;
                            self.load_selected_part();
                        }
                    }
                });
            });

        // === RIGHT CRITIQUE & BOOKMARKS PANEL ===
        egui::SidePanel::right("review_panel")
            .resizable(true)
            .default_width(340.0)
            .show(ctx, |ui| {
                let Some((stem, _)) = self.part_list.get(self.selected_idx).cloned() else {
                    ui.label("No STL parts found in this folder.");
                    return;
                };
                ui.heading(&stem);
                if let Some(mesh) = &self.current_mesh {
                    ui.label(format!(
                        "Size: {:.1} × {:.1} × {:.1} mm  ({} tris)",
                        mesh.bbox_mm[0], mesh.bbox_mm[1], mesh.bbox_mm[2], mesh.triangles
                    ));
                }
                if let Some(err) = &self.load_error {
                    ui.colored_label(egui::Color32::RED, err);
                }

                ui.separator();
                let mut changed = false;
                if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                    ui.horizontal(|ui| {
                        for (st, lbl, col) in [
                            (ReviewStatus::Approved, "Approved", egui::Color32::from_rgb(60, 180, 100)),
                            (ReviewStatus::NeedsFix, "Needs Fix", egui::Color32::from_rgb(220, 80, 65)),
                            (ReviewStatus::Pending, "Pending", egui::Color32::GRAY),
                            (ReviewStatus::Skipped, "Skip", egui::Color32::DARK_GRAY),
                        ] {
                            let active = entry.status == st;
                            let btn = egui::Button::new(lbl).fill(if active {
                                col
                            } else {
                                egui::Color32::from_gray(42)
                            });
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
                            .desired_rows(7)
                            .desired_width(f32::INFINITY)
                            .hint_text(
                                "Describe occlusions, printability, screw access, clearances...",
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

                ui.separator();
                ui.strong("Capture View Bookmark + Screenshot");
                ui.add(
                    egui::TextEdit::singleline(&mut self.bookmark_label)
                        .desired_width(f32::INFINITY)
                        .hint_text("Label (e.g. Top-down bolt occlusion)"),
                );
                ui.add(
                    egui::TextEdit::singleline(&mut self.bookmark_note)
                        .desired_width(f32::INFINITY)
                        .hint_text("Short note for this angle..."),
                );
                if ui.button("Capture Current 3D View").clicked() {
                    self.trigger_bookmark_capture();
                }

                ui.separator();
                let mut restore_cam: Option<CameraState> = None;
                let mut delete_bm: Option<usize> = None;
                egui::ScrollArea::vertical().show(ui, |ui| {
                    if let Some(entry) = self.manifest.parts.get(&stem) {
                        if !entry.bookmarks.is_empty() {
                            ui.strong(format!("Saved Views ({})", entry.bookmarks.len()));
                            for (i, bm) in entry.bookmarks.iter().enumerate() {
                                ui.group(|ui| {
                                    ui.horizontal(|ui| {
                                        if ui.button(&bm.label).clicked() {
                                            restore_cam = Some(bm.camera);
                                        }
                                        if ui.small_button("X").clicked() {
                                            delete_bm = Some(i);
                                        }
                                    });
                                    if !bm.note.is_empty() {
                                        ui.label(&bm.note);
                                    }
                                    if let Some(s) = &bm.screenshot {
                                        ui.small(s);
                                    }
                                });
                            }
                        }

                        if !entry.agent_notes.is_empty() {
                            ui.add_space(6.0);
                            ui.strong("Agent Replies");
                            for an in &entry.agent_notes {
                                ui.group(|ui| {
                                    ui.small(&an.author);
                                    ui.label(&an.message);
                                });
                            }
                        }
                    }
                });

                if let Some(cam) = restore_cam {
                    self.camera = cam;
                }
                if let Some(idx) = delete_bm {
                    if let Some(entry) = self.manifest.parts.get_mut(&stem) {
                        if idx < entry.bookmarks.len() {
                            entry.bookmarks.remove(idx);
                            self.dirty_manifest = true;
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

                // Orbit / Pan / Zoom interactions
                if response.dragged_by(egui::PointerButton::Primary) {
                    let delta = response.drag_delta();
                    self.camera.yaw -= delta.x * 0.01;
                    self.camera.pitch = (self.camera.pitch + delta.y * 0.01).clamp(-1.565, 1.565);
                }
                if response.dragged_by(egui::PointerButton::Secondary)
                    || response.dragged_by(egui::PointerButton::Middle)
                {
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
                        let factor = (-scroll * 0.002).exp();
                        self.camera.distance = (self.camera.distance * factor).clamp(0.4, 12.0);
                    }
                }
                if response.double_clicked() {
                    self.camera = CameraState::default();
                }

                let opts = RenderOptions {
                    camera: self.camera,
                    wireframe: self.wireframe,
                    show_grid: self.show_grid,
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
                ui.painter().add(callback);

                // Subtle bottom-left controls hint overlay
                let hint_pos = egui::pos2(rect.left() + 10.0, rect.bottom() - 22.0);
                ui.painter().text(
                    hint_pos,
                    egui::Align2::LEFT_BOTTOM,
                    "Drag: Orbit | Right-drag: Pan | Scroll: Zoom | Double-click/R: Reset | T: Top Ortho | N/P: Next/Prev",
                    egui::FontId::proportional(12.0),
                    egui::Color32::from_rgba_unmultiplied(210, 220, 235, 190),
                );
            });

        // Keep light repaint cadence so MCP focus commands are picked up promptly
        ctx.request_repaint_after(Duration::from_millis(500));
    }
}
