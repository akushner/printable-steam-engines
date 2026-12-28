use crate::manifest::CameraState;
use crate::mesh::LoadedMesh;
use eframe::egui;
use glam::{Mat4, Vec3, Vec4};
use image::{Rgba, RgbaImage};
use serde::{Deserialize, Serialize};

/// Shared camera math matching the OpenGL renderer 1-to-1 so 3D annotations stay locked to the part.
#[derive(Debug, Clone, Copy)]
pub struct CameraProjection {
    pub eye: Vec3,
    pub forward: Vec3,
    pub vp: Mat4,
    pub inv_vp: Mat4,
    pub ortho: bool,
}

impl CameraProjection {
    pub fn from_camera(cam: CameraState, aspect: f32) -> Self {
        let aspect = aspect.max(0.05);
        let target = Vec3::from_array(cam.pan);
        let cp = cam.pitch.cos();
        let sp = cam.pitch.sin();
        let cy = cam.yaw.cos();
        let sy = cam.yaw.sin();
        // Z-up CAD convention: yaw=0 looks from -Y toward +Y; pitch=+pi/2 looks straight down from +Z
        let eye = target + Vec3::new(sy * cp, -cy * cp, sp) * cam.distance.max(0.2);
        let forward = (target - eye).normalize_or_zero();
        let up = if sp.abs() > 0.995 {
            Vec3::new(-sy * sp.signum(), cy * sp.signum(), 0.0)
        } else {
            Vec3::Z
        };

        let view = Mat4::look_at_rh(eye, target, up);
        let proj = if cam.ortho {
            let half_h = cam.distance * 0.45;
            let half_w = half_h * aspect;
            Mat4::orthographic_rh(-half_w, half_w, -half_h, half_h, 0.05, 50.0)
        } else {
            Mat4::perspective_rh(40.0_f32.to_radians(), aspect, 0.05, 50.0)
        };
        let vp = proj * view;
        let inv_vp = vp.inverse();
        Self {
            eye,
            forward,
            vp,
            inv_vp,
            ortho: cam.ortho,
        }
    }

    /// Project a 3D world point (normalized mesh space) to viewport-normalized `[0..1, 0..1]` coords.
    pub fn project_to_norm(&self, world: Vec3) -> Option<[f32; 2]> {
        let clip: Vec4 = self.vp * world.extend(1.0);
        if clip.w <= 1e-4 {
            return None;
        }
        let ndc = clip.truncate() / clip.w;
        Some([0.5 * (ndc.x + 1.0), 0.5 * (1.0 - ndc.y)])
    }

    /// Unproject a viewport-normalized `[0..1, 0..1]` point into a 3D ray `(origin, unit_dir)`.
    /// Works identically for both perspective and orthographic cameras.
    pub fn unproject_ray(&self, norm: [f32; 2]) -> (Vec3, Vec3) {
        let ndc_x = norm[0] * 2.0 - 1.0;
        let ndc_y = 1.0 - norm[1] * 2.0;
        let p_near = self.inv_vp.project_point3(Vec3::new(ndc_x, ndc_y, -1.0));
        let p_far = self.inv_vp.project_point3(Vec3::new(ndc_x, ndc_y, 1.0));
        let dir = (p_far - p_near).normalize_or_zero();
        (p_near, dir)
    }

    /// Ray origin used for occlusion testing toward a 3D world point (handles orthographic views cleanly).
    pub fn view_origin_for_point(&self, world: Vec3) -> Vec3 {
        if self.ortho {
            world - self.forward * 10.0
        } else {
            self.eye
        }
    }
}

/// Intersect ray `(ro, rd)` with plane `(plane_pt, plane_n)`.
fn ray_plane(ro: Vec3, rd: Vec3, plane_pt: Vec3, plane_n: Vec3) -> Option<Vec3> {
    let denom = rd.dot(plane_n);
    if denom.abs() < 1e-5 {
        return None;
    }
    let t = (plane_pt - ro).dot(plane_n) / denom;
    if t > 0.0 {
        Some(ro + rd * t)
    } else {
        None
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum MarkupColor {
    Red,
    Green,
    Blue,
    Yellow,
    Orange,
    Magenta,
}

impl MarkupColor {
    pub const ALL: [MarkupColor; 6] = [
        MarkupColor::Red,
        MarkupColor::Green,
        MarkupColor::Blue,
        MarkupColor::Yellow,
        MarkupColor::Orange,
        MarkupColor::Magenta,
    ];

    pub fn name(self) -> &'static str {
        match self {
            MarkupColor::Red => "red",
            MarkupColor::Green => "green",
            MarkupColor::Blue => "blue",
            MarkupColor::Yellow => "yellow",
            MarkupColor::Orange => "orange",
            MarkupColor::Magenta => "magenta",
        }
    }

    pub fn label(self) -> &'static str {
        match self {
            MarkupColor::Red => "Red",
            MarkupColor::Green => "Green",
            MarkupColor::Blue => "Blue",
            MarkupColor::Yellow => "Yellow",
            MarkupColor::Orange => "Orange",
            MarkupColor::Magenta => "Magenta",
        }
    }

    pub fn rgb(self) -> [u8; 3] {
        match self {
            MarkupColor::Red => [239, 68, 68],
            MarkupColor::Green => [34, 197, 94],
            MarkupColor::Blue => [59, 130, 246],
            MarkupColor::Yellow => [250, 204, 21],
            MarkupColor::Orange => [249, 115, 22],
            MarkupColor::Magenta => [236, 72, 153],
        }
    }

    pub fn color32(self) -> egui::Color32 {
        let [r, g, b] = self.rgb();
        egui::Color32::from_rgb(r, g, b)
    }

    pub fn color32_alpha(self, alpha: u8) -> egui::Color32 {
        let [r, g, b] = self.rgb();
        egui::Color32::from_rgba_unmultiplied(r, g, b, alpha)
    }

    /// Readable badge text color on top of this swatch color.
    pub fn text_on_swatch(self) -> egui::Color32 {
        match self {
            MarkupColor::Yellow => egui::Color32::from_rgb(24, 24, 28),
            _ => egui::Color32::WHITE,
        }
    }

    /// High-contrast label color for light/dark UI text lists.
    pub fn ui_text_color(self, dark_mode: bool) -> egui::Color32 {
        if dark_mode {
            match self {
                MarkupColor::Red => egui::Color32::from_rgb(252, 120, 120),
                MarkupColor::Green => egui::Color32::from_rgb(80, 225, 130),
                MarkupColor::Blue => egui::Color32::from_rgb(110, 175, 255),
                MarkupColor::Yellow => egui::Color32::from_rgb(252, 220, 75),
                MarkupColor::Orange => egui::Color32::from_rgb(255, 160, 80),
                MarkupColor::Magenta => egui::Color32::from_rgb(248, 125, 190),
            }
        } else {
            match self {
                MarkupColor::Red => egui::Color32::from_rgb(190, 32, 32),
                MarkupColor::Green => egui::Color32::from_rgb(18, 128, 58),
                MarkupColor::Blue => egui::Color32::from_rgb(26, 92, 200),
                MarkupColor::Yellow => egui::Color32::from_rgb(148, 108, 0),
                MarkupColor::Orange => egui::Color32::from_rgb(190, 78, 12),
                MarkupColor::Magenta => egui::Color32::from_rgb(176, 28, 106),
            }
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MarkupTool {
    Orbit,
    Circle,
    Freehand,
    Arrow,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "shape", rename_all = "snake_case")]
pub enum MarkupKind {
    /// 3D world-space ellipse anchored to the mesh surface (follows orbit, pan, and zoom!).
    Ellipse3D {
        center: [f32; 3],
        axis_u: [f32; 3],
        axis_v: [f32; 3],
    },
    /// 3D world-space freehand highlight polyline hugging the mesh surface.
    Freehand3D {
        points: Vec<[f32; 3]>,
    },
    /// 3D world-space arrow anchored to the mesh surface.
    Arrow3D {
        start: [f32; 3],
        end: [f32; 3],
    },
    /// Legacy 2D viewport-space ellipse (kept for backwards compatibility with older manifests).
    Ellipse {
        center: [f32; 2],
        radii: [f32; 2],
    },
    /// Legacy 2D viewport-space freehand highlight.
    Freehand {
        points: Vec<[f32; 2]>,
    },
    /// Legacy 2D viewport-space arrow.
    Arrow {
        start: [f32; 2],
        end: [f32; 2],
    },
}

impl MarkupKind {
    pub fn shape_name(&self) -> &'static str {
        match self {
            MarkupKind::Ellipse3D { .. } | MarkupKind::Ellipse { .. } => "circle",
            MarkupKind::Freehand3D { .. } | MarkupKind::Freehand { .. } => "highlight",
            MarkupKind::Arrow3D { .. } | MarkupKind::Arrow { .. } => "arrow",
        }
    }

    /// Representative 3D anchor point (normalized mesh space) for occlusion checking & mm readout.
    pub fn world_anchor(&self) -> Option<Vec3> {
        match self {
            MarkupKind::Ellipse3D { center, .. } => Some(Vec3::from_array(*center)),
            MarkupKind::Freehand3D { points } => {
                if points.is_empty() {
                    return None;
                }
                let mut sum = Vec3::ZERO;
                for p in points {
                    sum += Vec3::from_array(*p);
                }
                Some(sum / points.len() as f32)
            }
            MarkupKind::Arrow3D { end, .. } => Some(Vec3::from_array(*end)),
            MarkupKind::Ellipse { .. } | MarkupKind::Freehand { .. } | MarkupKind::Arrow { .. } => {
                None
            }
        }
    }
}

fn default_stroke_width() -> f32 {
    3.8
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Annotation {
    pub color: MarkupColor,
    pub kind: MarkupKind,
    #[serde(default = "default_stroke_width")]
    pub stroke_width: f32,
    #[serde(default)]
    pub note: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub anchor_mm: Option<[f32; 3]>,
}

impl Annotation {
    pub fn new(color: MarkupColor, kind: MarkupKind, stroke_width: f32, mesh: Option<&LoadedMesh>) -> Self {
        let anchor_mm = match (mesh, kind.world_anchor()) {
            (Some(m), Some(w)) => Some(m.to_mm(w)),
            _ => None,
        };
        Self {
            color,
            kind,
            stroke_width,
            note: String::new(),
            anchor_mm,
        }
    }
}

// ---------------------------------------------------------------------------
// 3D surface-anchored construction from viewport drags
// ---------------------------------------------------------------------------

const SURFACE_LIFT: f32 = 0.008;

/// Build a 3D ellipse anchored to the mesh surface.
/// - If circling a flat face or a hole on a flat face, snaps flush onto that face plane.
/// - If circling a lug/corner/grazing edge, anchors at the 3D hit depth facing the drawing camera
///   so the circle still moves, rotates, and scales in 3D with the part.
pub fn build_ellipse_3d(
    start_norm: [f32; 2],
    end_norm: [f32; 2],
    proj: &CameraProjection,
    mesh: Option<&LoadedMesh>,
    color: MarkupColor,
    stroke_width: f32,
) -> Option<Annotation> {
    let cx = 0.5 * (start_norm[0] + end_norm[0]);
    let cy = 0.5 * (start_norm[1] + end_norm[1]);
    let rx = 0.5 * (end_norm[0] - start_norm[0]).abs();
    let ry = 0.5 * (end_norm[1] - start_norm[1]).abs();
    if rx < 0.004 && ry < 0.004 {
        return None;
    }
    let rx = rx.max(0.006);
    let ry = ry.max(0.006);

    let (c_ro, c_rd) = proj.unproject_ray([cx, cy]);
    let view_n = (-proj.forward).normalize_or_zero();

    let (plane_pt, plane_n) = if let Some(m) = mesh {
        let center_hit = m.raycast(c_ro, c_rd);

        // Sample 8 perimeter points so circling an open hole (empty center!) still locks onto the hole rim!
        let mut perim_hits: Vec<(Vec3, Vec3, f32)> = Vec::with_capacity(8);
        for k in 0..8 {
            let a = (k as f32 / 8.0) * std::f32::consts::TAU;
            let (ro, rd) = proj.unproject_ray([cx + rx * a.cos(), cy + ry * a.sin()]);
            if let Some(hit) = m.raycast(ro, rd) {
                perim_hits.push(hit);
            }
        }

        if let Some((hp, hn, _)) = center_hit {
            // Check if the perimeter hits lie roughly on the same flat plane as the center hit
            let on_face = hn.dot(view_n) > 0.42
                && !perim_hits.is_empty()
                && perim_hits
                    .iter()
                    .filter(|(p, n, _)| n.dot(hn) > 0.80 && (*p - hp).dot(hn).abs() < 0.06)
                    .count()
                    * 2
                    >= perim_hits.len();
            if on_face {
                (hp + hn * SURFACE_LIFT, hn)
            } else {
                (hp + view_n * SURFACE_LIFT, view_n)
            }
        } else if !perim_hits.is_empty() {
            // Center passed through a hole or off an edge -> anchor to the perimeter rim!
            let mut avg_n = Vec3::ZERO;
            let mut avg_p = Vec3::ZERO;
            for (p, n, _) in &perim_hits {
                avg_p += *p;
                avg_n += *n;
            }
            avg_p /= perim_hits.len() as f32;
            let avg_n_len = avg_n.length();
            let avg_n_unit = if avg_n_len > 1e-4 {
                avg_n / avg_n_len
            } else {
                view_n
            };
            // Are perimeter hits coplanar (e.g. circling a hole in a flat plate)?
            let coplanar = perim_hits.len() >= 3
                && avg_n_unit.dot(view_n) > 0.42
                && perim_hits
                    .iter()
                    .all(|(p, n, _)| n.dot(avg_n_unit) > 0.80 && (*p - avg_p).dot(avg_n_unit).abs() < 0.06);
            if coplanar {
                (avg_p + avg_n_unit * SURFACE_LIFT, avg_n_unit)
            } else {
                // Circling a protruding lug or silhouette edge -> use median depth facing camera
                let mut ts: Vec<f32> = perim_hits.iter().map(|h| h.2).collect();
                ts.sort_by(|a, b| a.total_cmp(b));
                let med_t = ts[ts.len() / 2];
                let anchor = c_ro + c_rd * med_t;
                (anchor + view_n * SURFACE_LIFT, view_n)
            }
        } else {
            (Vec3::ZERO, view_n)
        }
    } else {
        (Vec3::ZERO, view_n)
    };

    let center3 = ray_plane(c_ro, c_rd, plane_pt, plane_n).unwrap_or(plane_pt);
    let (u_ro, u_rd) = proj.unproject_ray([cx + rx, cy]);
    let (v_ro, v_rd) = proj.unproject_ray([cx, cy + ry]);
    let pu = ray_plane(u_ro, u_rd, plane_pt, plane_n)?;
    let pv = ray_plane(v_ro, v_rd, plane_pt, plane_n)?;

    let axis_u = pu - center3;
    let axis_v = pv - center3;
    if axis_u.length() < 1e-4 && axis_v.length() < 1e-4 {
        return None;
    }

    Some(Annotation::new(
        color,
        MarkupKind::Ellipse3D {
            center: center3.to_array(),
            axis_u: axis_u.to_array(),
            axis_v: axis_v.to_array(),
        },
        stroke_width,
        mesh,
    ))
}

/// Build a 3D freehand highlight curve hugging the mesh surface.
pub fn build_freehand_3d(
    points_norm: &[[f32; 2]],
    proj: &CameraProjection,
    mesh: Option<&LoadedMesh>,
    color: MarkupColor,
    stroke_width: f32,
) -> Option<Annotation> {
    if points_norm.len() < 2 {
        return None;
    }
    let view_n = (-proj.forward).normalize_or_zero();
    let mut pts3: Vec<Option<Vec3>> = Vec::with_capacity(points_norm.len());
    let mut last_hit: Option<Vec3> = None;

    for &np in points_norm {
        let (ro, rd) = proj.unproject_ray(np);
        if let Some((hp, hn, _)) = mesh.and_then(|m| m.raycast(ro, rd)) {
            let p = hp + hn * SURFACE_LIFT;
            last_hit = Some(p);
            pts3.push(Some(p));
        } else if let Some(anchor) = last_hit {
            let p = ray_plane(ro, rd, anchor, view_n).unwrap_or(anchor);
            pts3.push(Some(p));
        } else {
            pts3.push(None);
        }
    }

    // Backfill any leading points that started just outside the silhouette using the first hit depth
    let fallback_anchor = pts3.iter().flatten().next().copied().unwrap_or(Vec3::ZERO);
    let mut out = Vec::with_capacity(points_norm.len());
    for (idx, maybe_p) in pts3.into_iter().enumerate() {
        if let Some(p) = maybe_p {
            out.push(p.to_array());
        } else {
            let (ro, rd) = proj.unproject_ray(points_norm[idx]);
            if let Some(p) = ray_plane(ro, rd, fallback_anchor, view_n) {
                out.push(p.to_array());
            }
        }
    }

    if out.len() < 2 {
        return None;
    }

    Some(Annotation::new(
        color,
        MarkupKind::Freehand3D { points: out },
        stroke_width,
        mesh,
    ))
}

/// Build a 3D arrow anchored to the mesh surface (tip snaps onto the pointed feature).
pub fn build_arrow_3d(
    start_norm: [f32; 2],
    end_norm: [f32; 2],
    proj: &CameraProjection,
    mesh: Option<&LoadedMesh>,
    color: MarkupColor,
    stroke_width: f32,
) -> Option<Annotation> {
    let dx = end_norm[0] - start_norm[0];
    let dy = end_norm[1] - start_norm[1];
    if (dx * dx + dy * dy).sqrt() < 0.008 {
        return None;
    }

    let view_n = (-proj.forward).normalize_or_zero();
    let (s_ro, s_rd) = proj.unproject_ray(start_norm);
    let (e_ro, e_rd) = proj.unproject_ray(end_norm);

    let hit_end = mesh.and_then(|m| m.raycast(e_ro, e_rd));
    let hit_start = mesh.and_then(|m| m.raycast(s_ro, s_rd));

    let (start3, end3) = match (hit_start, hit_end) {
        (Some((sp, sn, _)), Some((ep, en, _))) => {
            (sp + sn * SURFACE_LIFT, ep + en * SURFACE_LIFT)
        }
        (None, Some((ep, en, _))) => {
            let e = ep + en * SURFACE_LIFT;
            let s = ray_plane(s_ro, s_rd, e, view_n).unwrap_or(e);
            (s, e)
        }
        (Some((sp, sn, _)), None) => {
            let s = sp + sn * SURFACE_LIFT;
            let e = ray_plane(e_ro, e_rd, s, view_n).unwrap_or(s);
            (s, e)
        }
        (None, None) => {
            let s = ray_plane(s_ro, s_rd, Vec3::ZERO, view_n)?;
            let e = ray_plane(e_ro, e_rd, Vec3::ZERO, view_n)?;
            (s, e)
        }
    };

    Some(Annotation::new(
        color,
        MarkupKind::Arrow3D {
            start: start3.to_array(),
            end: end3.to_array(),
        },
        stroke_width,
        mesh,
    ))
}

// ---------------------------------------------------------------------------
// Projection of any Annotation (3D or legacy 2D) into viewport-normalized geometry
// ---------------------------------------------------------------------------

enum ProjectedShape {
    Polyline { pts: Vec<[f32; 2]>, badge: [f32; 2] },
    Arrow { start: [f32; 2], end: [f32; 2], badge: [f32; 2] },
}

fn topmost_rightmost(pts: &[[f32; 2]]) -> [f32; 2] {
    let mut best = pts[0];
    for &p in pts {
        if p[1] < best[1] || ((p[1] - best[1]).abs() < 0.01 && p[0] > best[0]) {
            best = p;
        }
    }
    best
}

fn project_annotation(ann: &Annotation, proj: &CameraProjection) -> Option<ProjectedShape> {
    match &ann.kind {
        MarkupKind::Ellipse3D {
            center,
            axis_u,
            axis_v,
        } => {
            let c = Vec3::from_array(*center);
            let u = Vec3::from_array(*axis_u);
            let v = Vec3::from_array(*axis_v);
            let n = 64;
            let mut pts = Vec::with_capacity(n + 1);
            for i in 0..=n {
                let a = (i as f32 / n as f32) * std::f32::consts::TAU;
                let w = c + u * a.cos() + v * a.sin();
                if let Some(np) = proj.project_to_norm(w) {
                    pts.push(np);
                }
            }
            if pts.len() < 3 {
                return None;
            }
            let badge = topmost_rightmost(&pts);
            Some(ProjectedShape::Polyline { pts, badge })
        }
        MarkupKind::Freehand3D { points } => {
            let mut pts = Vec::with_capacity(points.len());
            for p in points {
                if let Some(np) = proj.project_to_norm(Vec3::from_array(*p)) {
                    pts.push(np);
                }
            }
            if pts.len() < 2 {
                return None;
            }
            let badge = topmost_rightmost(&pts);
            Some(ProjectedShape::Polyline { pts, badge })
        }
        MarkupKind::Arrow3D { start, end } => {
            let p0 = proj.project_to_norm(Vec3::from_array(*start))?;
            let p1 = proj.project_to_norm(Vec3::from_array(*end))?;
            Some(ProjectedShape::Arrow {
                start: p0,
                end: p1,
                badge: p0,
            })
        }
        MarkupKind::Ellipse { center, radii } => {
            let n = 64;
            let mut pts = Vec::with_capacity(n + 1);
            for i in 0..=n {
                let a = (i as f32 / n as f32) * std::f32::consts::TAU;
                pts.push([center[0] + radii[0] * a.cos(), center[1] + radii[1] * a.sin()]);
            }
            let diag = std::f32::consts::FRAC_1_SQRT_2;
            let badge = [
                (center[0] + radii[0] * diag).clamp(0.02, 0.98),
                (center[1] - radii[1] * diag).clamp(0.02, 0.98),
            ];
            Some(ProjectedShape::Polyline { pts, badge })
        }
        MarkupKind::Freehand { points } => {
            if points.len() < 2 {
                return None;
            }
            let badge = topmost_rightmost(points);
            Some(ProjectedShape::Polyline {
                pts: points.clone(),
                badge,
            })
        }
        MarkupKind::Arrow { start, end } => Some(ProjectedShape::Arrow {
            start: *start,
            end: *end,
            badge: *start,
        }),
    }
}

// ---------------------------------------------------------------------------
// Live egui viewport overlay rendering
// ---------------------------------------------------------------------------

fn to_screen(rect: egui::Rect, p: [f32; 2]) -> egui::Pos2 {
    egui::pos2(rect.left() + p[0] * rect.width(), rect.top() + p[1] * rect.height())
}

pub fn from_screen(rect: egui::Rect, pos: egui::Pos2) -> [f32; 2] {
    let w = rect.width().max(1.0);
    let h = rect.height().max(1.0);
    [
        ((pos.x - rect.left()) / w).clamp(0.0, 1.0),
        ((pos.y - rect.top()) / h).clamp(0.0, 1.0),
    ]
}

pub fn paint_annotation_egui(
    painter: &egui::Painter,
    rect: egui::Rect,
    ann: &Annotation,
    proj: &CameraProjection,
    mesh: Option<&LoadedMesh>,
    index: Option<usize>,
) {
    let Some(shape) = project_annotation(ann, proj) else {
        return;
    };

    // Subtle dimming when the annotated feature is rotated around to the back side of the part
    let occluded = match (mesh, ann.kind.world_anchor()) {
        (Some(m), Some(w)) => m.is_occluded(proj.view_origin_for_point(w), w),
        _ => false,
    };

    let (fg_alpha, halo_alpha) = if occluded { (125_u8, 95_u8) } else { (255_u8, 210_u8) };
    let col = ann.color.color32_alpha(fg_alpha);
    let halo = egui::Color32::from_rgba_unmultiplied(12, 14, 18, halo_alpha);
    let sw = ann.stroke_width.max(1.5);

    let badge_norm = match shape {
        ProjectedShape::Polyline { pts, badge } => {
            let spts: Vec<egui::Pos2> = pts.iter().map(|&p| to_screen(rect, p)).collect();
            painter.add(egui::Shape::line(spts.clone(), egui::Stroke::new(sw + 2.6, halo)));
            painter.add(egui::Shape::line(spts, egui::Stroke::new(sw, col)));
            badge
        }
        ProjectedShape::Arrow { start, end, badge } => {
            let p0 = to_screen(rect, start);
            let p1 = to_screen(rect, end);
            let dir = p1 - p0;
            let len = dir.length();
            if len > 2.0 {
                let u = dir / len;
                let perp = egui::vec2(-u.y, u.x);
                let head_len = (sw * 4.2).clamp(11.0, 22.0).min(len * 0.55);
                let head_w = head_len * 0.48;
                let left = p1 - u * head_len + perp * head_w;
                let right = p1 - u * head_len - perp * head_w;
                let shaft_end = p1 - u * (head_len * 0.65);

                painter.line_segment([p0, shaft_end], egui::Stroke::new(sw + 2.6, halo));
                painter.add(egui::Shape::convex_polygon(
                    vec![p1, left, right],
                    col,
                    egui::Stroke::new(1.5_f32, halo),
                ));
                painter.line_segment([p0, shaft_end], egui::Stroke::new(sw, col));
            }
            badge
        }
    };

    if let Some(num) = index {
        let anchor = to_screen(rect, badge_norm);
        let r = 10.0;
        painter.circle_filled(anchor, r + 1.5, halo);
        painter.circle_filled(anchor, r, col);
        let txt_col = if occluded {
            let c = ann.color.text_on_swatch();
            egui::Color32::from_rgba_unmultiplied(c.r(), c.g(), c.b(), 190)
        } else {
            ann.color.text_on_swatch()
        };
        painter.text(
            anchor,
            egui::Align2::CENTER_CENTER,
            format!("{num}"),
            egui::FontId::proportional(12.0),
            txt_col,
        );
    }
}

// ---------------------------------------------------------------------------
// Software anti-aliased rasterizer to burn annotations directly into saved PNGs
// ---------------------------------------------------------------------------

fn blend_pixel(img: &mut RgbaImage, x: i32, y: i32, col: [u8; 3], alpha: f32) {
    if x < 0 || y < 0 || x >= img.width() as i32 || y >= img.height() as i32 {
        return;
    }
    let a = alpha.clamp(0.0, 1.0);
    if a <= 0.001 {
        return;
    }
    let dst = img.get_pixel_mut(x as u32, y as u32);
    let inv = 1.0 - a;
    dst[0] = (col[0] as f32 * a + dst[0] as f32 * inv).round().clamp(0.0, 255.0) as u8;
    dst[1] = (col[1] as f32 * a + dst[1] as f32 * inv).round().clamp(0.0, 255.0) as u8;
    dst[2] = (col[2] as f32 * a + dst[2] as f32 * inv).round().clamp(0.0, 255.0) as u8;
    dst[3] = 255;
}

fn draw_thick_segment(
    img: &mut RgbaImage,
    p0: [f32; 2],
    p1: [f32; 2],
    radius: f32,
    col: [u8; 3],
    opacity: f32,
) {
    let pad = radius + 2.0;
    let min_x = (p0[0].min(p1[0]) - pad).floor().max(0.0) as i32;
    let max_x = (p0[0].max(p1[0]) + pad).ceil().min(img.width() as f32 - 1.0) as i32;
    let min_y = (p0[1].min(p1[1]) - pad).floor().max(0.0) as i32;
    let max_y = (p0[1].max(p1[1]) + pad).ceil().min(img.height() as f32 - 1.0) as i32;

    let dx = p1[0] - p0[0];
    let dy = p1[1] - p0[1];
    let len_sq = dx * dx + dy * dy;

    for y in min_y..=max_y {
        for x in min_x..=max_x {
            let px = x as f32 + 0.5;
            let py = y as f32 + 0.5;
            let t = if len_sq > 1e-6 {
                (((px - p0[0]) * dx + (py - p0[1]) * dy) / len_sq).clamp(0.0, 1.0)
            } else {
                0.0
            };
            let cx = p0[0] + t * dx;
            let cy = p0[1] + t * dy;
            let dist = ((px - cx).powi(2) + (py - cy).powi(2)).sqrt();
            if dist <= radius + 1.0 {
                let cov = (radius + 0.75 - dist).clamp(0.0, 1.0);
                blend_pixel(img, x, y, col, cov * opacity);
            }
        }
    }
}

fn draw_filled_circle(
    img: &mut RgbaImage,
    c: [f32; 2],
    radius: f32,
    col: [u8; 3],
    opacity: f32,
) {
    let pad = radius + 2.0;
    let min_x = (c[0] - pad).floor().max(0.0) as i32;
    let max_x = (c[0] + pad).ceil().min(img.width() as f32 - 1.0) as i32;
    let min_y = (c[1] - pad).floor().max(0.0) as i32;
    let max_y = (c[1] + pad).ceil().min(img.height() as f32 - 1.0) as i32;

    for y in min_y..=max_y {
        for x in min_x..=max_x {
            let dist = ((x as f32 + 0.5 - c[0]).powi(2) + (y as f32 + 0.5 - c[1]).powi(2)).sqrt();
            if dist <= radius + 1.0 {
                let cov = (radius + 0.75 - dist).clamp(0.0, 1.0);
                blend_pixel(img, x, y, col, cov * opacity);
            }
        }
    }
}

fn draw_filled_triangle(
    img: &mut RgbaImage,
    a: [f32; 2],
    b: [f32; 2],
    c: [f32; 2],
    col: [u8; 3],
) {
    let min_x = a[0].min(b[0]).min(c[0]).floor().max(0.0) as i32;
    let max_x = a[0].max(b[0]).max(c[0]).ceil().min(img.width() as f32 - 1.0) as i32;
    let min_y = a[1].min(b[1]).min(c[1]).floor().max(0.0) as i32;
    let max_y = a[1].max(b[1]).max(c[1]).ceil().min(img.height() as f32 - 1.0) as i32;

    let edge = |p: [f32; 2], q: [f32; 2], r: [f32; 2]| {
        (r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])
    };
    let area = edge(a, b, c);
    if area.abs() < 1e-4 {
        return;
    }

    for y in min_y..=max_y {
        for x in min_x..=max_x {
            let p = [x as f32 + 0.5, y as f32 + 0.5];
            let w0 = edge(b, c, p) / area;
            let w1 = edge(c, a, p) / area;
            let w2 = edge(a, b, p) / area;
            if w0 >= 0.0 && w1 >= 0.0 && w2 >= 0.0 {
                img.put_pixel(x as u32, y as u32, Rgba([col[0], col[1], col[2], 255]));
            }
        }
    }
}

fn digit_bitmap(d: u8) -> [u8; 7] {
    match d {
        0 => [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
        1 => [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
        2 => [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
        3 => [0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110],
        4 => [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010],
        5 => [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
        6 => [0b01110, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b01110],
        7 => [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
        8 => [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
        9 => [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100],
        _ => [0; 7],
    }
}

fn draw_badge_number(img: &mut RgbaImage, center: [f32; 2], num: usize, col: [u8; 3], scale: i32) {
    let s = format!("{num}");
    let digits: Vec<u8> = s.bytes().filter_map(|b| b.checked_sub(b'0')).collect();
    if digits.is_empty() {
        return;
    }
    let digit_w = 5 * scale;
    let digit_h = 7 * scale;
    let gap = scale;
    let total_w = digits.len() as i32 * digit_w + (digits.len() as i32 - 1) * gap;
    let start_x = center[0].round() as i32 - total_w / 2;
    let start_y = center[1].round() as i32 - digit_h / 2;

    for (idx, d) in digits.iter().enumerate() {
        let bmp = digit_bitmap(*d);
        let ox = start_x + idx as i32 * (digit_w + gap);
        for (row, &bits) in bmp.iter().enumerate() {
            for bit in 0..5 {
                if (bits >> (4 - bit)) & 1 == 1 {
                    for dy in 0..scale {
                        for dx in 0..scale {
                            blend_pixel(
                                img,
                                ox + bit * scale + dx,
                                start_y + row as i32 * scale + dy,
                                col,
                                1.0,
                            );
                        }
                    }
                }
            }
        }
    }
}

/// Composite all annotations (3D projected via `proj`, or legacy 2D) onto the captured RGBA viewport image.
pub fn composite_annotations(img: &mut RgbaImage, annotations: &[Annotation], proj: &CameraProjection) {
    if annotations.is_empty() {
        return;
    }
    let w = img.width() as f32;
    let h = img.height() as f32;
    let dpi_scale = (h / 760.0).clamp(0.85, 2.5);
    let halo_col = [12, 14, 18];

    for (idx, ann) in annotations.iter().enumerate() {
        let Some(shape) = project_annotation(ann, proj) else {
            continue;
        };
        let col = ann.color.rgb();
        let rad = (ann.stroke_width * 0.5 * dpi_scale).max(1.2);
        let halo_rad = rad + 1.4 * dpi_scale;

        let badge_norm = match shape {
            ProjectedShape::Polyline { pts, badge } => {
                let px_pts: Vec<[f32; 2]> = pts.iter().map(|p| [p[0] * w, p[1] * h]).collect();
                for seg in px_pts.windows(2) {
                    draw_thick_segment(img, seg[0], seg[1], halo_rad, halo_col, 0.82);
                }
                for seg in px_pts.windows(2) {
                    draw_thick_segment(img, seg[0], seg[1], rad, col, 1.0);
                }
                badge
            }
            ProjectedShape::Arrow { start, end, badge } => {
                let p0 = [start[0] * w, start[1] * h];
                let p1 = [end[0] * w, end[1] * h];
                let dx = p1[0] - p0[0];
                let dy = p1[1] - p0[1];
                let len = (dx * dx + dy * dy).sqrt();
                if len > 2.0 {
                    let ux = dx / len;
                    let uy = dy / len;
                    let px = -uy;
                    let py = ux;
                    let head_len = (rad * 8.4).clamp(13.0 * dpi_scale, 28.0 * dpi_scale).min(len * 0.55);
                    let head_w = head_len * 0.48;
                    let left = [p1[0] - ux * head_len + px * head_w, p1[1] - uy * head_len + py * head_w];
                    let right = [p1[0] - ux * head_len - px * head_w, p1[1] - uy * head_len - py * head_w];
                    let shaft_end = [p1[0] - ux * (head_len * 0.65), p1[1] - uy * (head_len * 0.65)];

                    draw_thick_segment(img, p0, shaft_end, halo_rad, halo_col, 0.82);
                    draw_thick_segment(img, p1, left, 1.4 * dpi_scale, halo_col, 0.85);
                    draw_thick_segment(img, p1, right, 1.4 * dpi_scale, halo_col, 0.85);
                    draw_thick_segment(img, left, right, 1.4 * dpi_scale, halo_col, 0.85);
                    draw_filled_triangle(img, p1, left, right, col);
                    draw_thick_segment(img, p0, shaft_end, rad, col, 1.0);
                }
                badge
            }
        };

        let center = [badge_norm[0] * w, badge_norm[1] * h];
        let badge_r = 10.5 * dpi_scale;
        draw_filled_circle(img, center, badge_r + 1.8 * dpi_scale, halo_col, 0.88);
        draw_filled_circle(img, center, badge_r, col, 1.0);
        let text_col = match ann.color {
            MarkupColor::Yellow => [24, 24, 28],
            _ => [255, 255, 255],
        };
        let px_scale = (dpi_scale.round() as i32).clamp(1, 3);
        draw_badge_number(img, center, idx + 1, text_col, px_scale);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn annotations_3d_follow_camera_rotation_and_composite() {
        let mesh = LoadedMesh::unit_cube_for_test();
        let cam1 = CameraState::default();
        let proj1 = CameraProjection::from_camera(cam1, 4.0 / 3.0);

        let ell = build_ellipse_3d([0.42, 0.42], [0.58, 0.58], &proj1, Some(&mesh), MarkupColor::Green, 3.8)
            .expect("ellipse on cube");
        let free = build_freehand_3d(
            &[[0.45, 0.45], [0.50, 0.48], [0.55, 0.52]],
            &proj1,
            Some(&mesh),
            MarkupColor::Red,
            3.8,
        )
        .expect("freehand on cube");
        let arr = build_arrow_3d([0.30, 0.70], [0.50, 0.50], &proj1, Some(&mesh), MarkupColor::Yellow, 3.8)
            .expect("arrow on cube");

        assert!(ell.anchor_mm.is_some(), "expected 3D mm anchor on mesh");

        // Rotate the camera 60 degrees and verify the projected screen position actually moves with the cube!
        let mut cam2 = cam1;
        cam2.yaw += 1.05;
        let proj2 = CameraProjection::from_camera(cam2, 4.0 / 3.0);
        let w = ell.kind.world_anchor().unwrap();
        let p1 = proj1.project_to_norm(w).unwrap();
        let p2 = proj2.project_to_norm(w).unwrap();
        assert!(
            ((p1[0] - p2[0]).powi(2) + (p1[1] - p2[1]).powi(2)).sqrt() > 0.02,
            "3D annotation should move on screen when camera rotates"
        );

        let anns = vec![ell, free, arr];
        let json = serde_json::to_string(&anns).expect("serialize");
        let parsed: Vec<Annotation> = serde_json::from_str(&json).expect("deserialize");
        assert_eq!(parsed.len(), 3);

        let mut img = RgbaImage::from_pixel(400, 300, Rgba([28, 33, 41, 255]));
        composite_annotations(&mut img, &parsed, &proj2);

        let has_green = img.pixels().any(|p| p[1] > 170 && p[0] < 90 && p[2] < 130);
        let has_red = img.pixels().any(|p| p[0] > 200 && p[1] < 100 && p[2] < 100);
        let has_yellow = img.pixels().any(|p| p[0] > 220 && p[1] > 180 && p[2] < 70);
        assert!(has_green, "expected green 3D ellipse pixels");
        assert!(has_red, "expected red 3D freehand pixels");
        assert!(has_yellow, "expected yellow 3D arrow pixels");
    }
}
