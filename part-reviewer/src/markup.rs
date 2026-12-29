use crate::manifest::CameraState;
use crate::mesh::LoadedMesh;
use eframe::egui;
use glam::{Mat4, Vec3, Vec4};
use image::RgbaImage;
use serde::{Deserialize, Serialize};
use std::sync::atomic::{AtomicU64, Ordering};

static NEXT_MARK_ID: AtomicU64 = AtomicU64::new(1);

pub fn next_mark_id() -> u64 {
    NEXT_MARK_ID.fetch_add(1, Ordering::Relaxed)
}

pub fn bump_mark_id_past(id: u64) {
    let mut cur = NEXT_MARK_ID.load(Ordering::Relaxed);
    while id >= cur {
        match NEXT_MARK_ID.compare_exchange(cur, id + 1, Ordering::Relaxed, Ordering::Relaxed) {
            Ok(_) => break,
            Err(v) => cur = v,
        }
    }
}

/// Shared camera math matching the OpenGL renderer 1-to-1 so 3D annotations & rulers stay locked to the part.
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

    pub fn project_to_norm(&self, world: Vec3) -> Option<[f32; 2]> {
        let clip: Vec4 = self.vp * world.extend(1.0);
        if clip.w <= 1e-4 {
            return None;
        }
        let ndc = clip.truncate() / clip.w;
        Some([0.5 * (ndc.x + 1.0), 0.5 * (1.0 - ndc.y)])
    }

    pub fn unproject_ray(&self, norm: [f32; 2]) -> (Vec3, Vec3) {
        let ndc_x = norm[0] * 2.0 - 1.0;
        let ndc_y = 1.0 - norm[1] * 2.0;
        let p_near = self.inv_vp.project_point3(Vec3::new(ndc_x, ndc_y, -1.0));
        let p_far = self.inv_vp.project_point3(Vec3::new(ndc_x, ndc_y, 1.0));
        let dir = (p_far - p_near).normalize_or_zero();
        (p_near, dir)
    }

    pub fn view_origin_for_point(&self, world: Vec3) -> Vec3 {
        if self.ortho {
            world - self.forward * 10.0
        } else {
            self.eye
        }
    }
}

pub fn ray_plane(ro: Vec3, rd: Vec3, plane_pt: Vec3, plane_n: Vec3) -> Option<Vec3> {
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

    pub fn from_str_loose(s: &str) -> Option<Self> {
        match s.trim().to_lowercase().as_str() {
            "red" | "r" => Some(MarkupColor::Red),
            "green" | "g" => Some(MarkupColor::Green),
            "blue" | "b" => Some(MarkupColor::Blue),
            "yellow" | "y" => Some(MarkupColor::Yellow),
            "orange" | "o" => Some(MarkupColor::Orange),
            "magenta" | "pink" | "m" | "purple" => Some(MarkupColor::Magenta),
            _ => None,
        }
    }

    pub fn next(self) -> Self {
        let idx = Self::ALL.iter().position(|&c| c == self).unwrap_or(0);
        Self::ALL[(idx + 1) % Self::ALL.len()]
    }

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

    pub fn text_on_swatch(self) -> egui::Color32 {
        match self {
            MarkupColor::Yellow => egui::Color32::from_rgb(24, 24, 28),
            _ => egui::Color32::WHITE,
        }
    }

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

/// The normalised-coordinate frame of a loaded mesh: `norm = (mm - center_mm) * scale`.
/// Mark shapes and camera pans are stored in these normalised units, so they only mean
/// something together with the frame of the STL they were drawn on. Saving the frame
/// with a bookmark lets a mark be turned back into real millimetres (and re-placed on a
/// rebuilt STL of a different size) long after that STL has changed.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct MeshFrame {
    pub center_mm: [f32; 3],
    pub scale: f32,
    /// STL bounding-box size at capture time, when known (gives the bbox minimum).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub bbox_mm: Option<[f32; 3]>,
}

impl MeshFrame {
    pub fn of(mesh: &LoadedMesh) -> Self {
        Self {
            center_mm: mesh.center_mm.to_array(),
            scale: mesh.scale,
            bbox_mm: Some(mesh.bbox_mm),
        }
    }

    /// The frame `LoadedMesh::load_stl` gives an STL with this bounding box.
    pub fn from_bbox(bbox_mm: [f32; 3], bbox_min_mm: [f32; 3]) -> Option<Self> {
        let max_extent = bbox_mm[0].max(bbox_mm[1]).max(bbox_mm[2]);
        if !(max_extent > 1e-3) {
            return None;
        }
        Some(Self {
            center_mm: [
                bbox_min_mm[0] + 0.5 * bbox_mm[0],
                bbox_min_mm[1] + 0.5 * bbox_mm[1],
                bbox_min_mm[2] + 0.5 * bbox_mm[2],
            ],
            scale: 2.0 / max_extent,
            bbox_mm: Some(bbox_mm),
        })
    }

    pub fn to_mm(&self, p: [f32; 3]) -> [f32; 3] {
        let s = self.scale.max(1e-9);
        [
            p[0] / s + self.center_mm[0],
            p[1] / s + self.center_mm[1],
            p[2] / s + self.center_mm[2],
        ]
    }

    pub fn from_mm(&self, mm: [f32; 3]) -> [f32; 3] {
        [
            (mm[0] - self.center_mm[0]) * self.scale,
            (mm[1] - self.center_mm[1]) * self.scale,
            (mm[2] - self.center_mm[2]) * self.scale,
        ]
    }

    pub fn bbox_min_mm(&self) -> Option<[f32; 3]> {
        self.bbox_mm.map(|b| {
            [
                self.center_mm[0] - 0.5 * b[0],
                self.center_mm[1] - 0.5 * b[1],
                self.center_mm[2] - 0.5 * b[2],
            ]
        })
    }

    /// Same placement and scale (the optional bbox size is not compared).
    pub fn same_as(&self, other: &MeshFrame) -> bool {
        let dc = (0..3)
            .map(|i| (self.center_mm[i] - other.center_mm[i]).abs())
            .fold(0.0_f32, f32::max);
        dc < 2e-3 && (self.scale - other.scale).abs() <= 1e-5 * self.scale.abs().max(1e-9)
    }

    /// Work a frame out from marks that carry both normalised and mm positions (a mark's
    /// anchor, a ruler's ends): the two that lie furthest apart fix the scale, and either
    /// fixes the centre. Used for bookmarks saved before frames were stored, when the
    /// part's STL has since been rebuilt and its stored bbox no longer matches.
    pub fn solve_from_pairs(pairs: &[([f32; 3], [f32; 3])]) -> Option<Self> {
        let mut best: Option<(f32, usize, usize)> = None;
        for i in 0..pairs.len() {
            for j in (i + 1)..pairs.len() {
                let d = (Vec3::from_array(pairs[i].1) - Vec3::from_array(pairs[j].1)).length();
                if best.map(|b| d > b.0).unwrap_or(true) {
                    best = Some((d, i, j));
                }
            }
        }
        let (d_mm, i, j) = best?;
        let d_norm = (Vec3::from_array(pairs[i].0) - Vec3::from_array(pairs[j].0)).length();
        if d_mm < 2.0 || d_norm < 1e-4 {
            return None;
        }
        let scale = d_norm / d_mm;
        let c = Vec3::from_array(pairs[i].1) - Vec3::from_array(pairs[i].0) / scale;
        Some(Self {
            center_mm: c.to_array(),
            scale,
            bbox_mm: None,
        })
    }
}

fn fmt_pt(p: [f32; 3]) -> String {
    format!("({:.1}, {:.1}, {:.1})", p[0], p[1], p[2])
}

/// A mark's shape in real STL millimetres, for an agent that has to find the feature in
/// CAD: the circle that was drawn, the arrow's tail and tip (the tip is the thing pointed
/// at), or a highlight stroke's extent and a short path along it.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "shape", rename_all = "snake_case")]
pub enum GeometryMm {
    Circle {
        center: [f32; 3],
        radius_mm: f32,
        /// Axis of the plane the circle lies in (unit, largest component positive).
        /// It says which way the marked face is turned, not which side is outside.
        normal: [f32; 3],
    },
    Arrow {
        from: [f32; 3],
        to: [f32; 3],
    },
    Highlight {
        bbox_min: [f32; 3],
        bbox_max: [f32; 3],
        length_mm: f32,
        start: [f32; 3],
        end: [f32; 3],
        path: Vec<[f32; 3]>,
    },
}

impl GeometryMm {
    /// The same shape measured from `origin` (the STL bbox minimum gives part-local mm).
    pub fn relative_to(&self, origin: [f32; 3]) -> Self {
        let sub = |p: [f32; 3]| [p[0] - origin[0], p[1] - origin[1], p[2] - origin[2]];
        match self {
            GeometryMm::Circle {
                center,
                radius_mm,
                normal,
            } => GeometryMm::Circle {
                center: sub(*center),
                radius_mm: *radius_mm,
                normal: *normal,
            },
            GeometryMm::Arrow { from, to } => GeometryMm::Arrow {
                from: sub(*from),
                to: sub(*to),
            },
            GeometryMm::Highlight {
                bbox_min,
                bbox_max,
                length_mm,
                start,
                end,
                path,
            } => GeometryMm::Highlight {
                bbox_min: sub(*bbox_min),
                bbox_max: sub(*bbox_max),
                length_mm: *length_mm,
                start: sub(*start),
                end: sub(*end),
                path: path.iter().map(|p| sub(*p)).collect(),
            },
        }
    }

    /// One line a person or an agent can read, in mm.
    pub fn summary(&self) -> String {
        match self {
            GeometryMm::Circle {
                center,
                radius_mm,
                normal,
            } => format!(
                "circle centre {} r {:.1} mm, in the plane across axis ({:.2}, {:.2}, {:.2})",
                fmt_pt(*center),
                radius_mm,
                normal[0],
                normal[1],
                normal[2]
            ),
            GeometryMm::Arrow { from, to } => {
                format!("arrow tail {} -> tip {}", fmt_pt(*from), fmt_pt(*to))
            }
            GeometryMm::Highlight {
                bbox_min,
                bbox_max,
                length_mm,
                path,
                ..
            } => format!(
                "highlight spans {} .. {}, {:.0} mm long, path {}",
                fmt_pt(*bbox_min),
                fmt_pt(*bbox_max),
                length_mm,
                path.iter().map(|p| fmt_pt(*p)).collect::<Vec<_>>().join(" ")
            ),
        }
    }
}

/// Ramer-Douglas-Peucker on a 3D polyline: keep the points more than `eps` off the chord.
fn rdp_keep(pts: &[Vec3], eps: f32, lo: usize, hi: usize, keep: &mut [bool]) {
    if hi <= lo + 1 {
        return;
    }
    let (a, b) = (pts[lo], pts[hi]);
    let ab = b - a;
    let len2 = ab.length_squared();
    let mut far = (0.0_f32, lo);
    for (k, p) in pts.iter().enumerate().take(hi).skip(lo + 1) {
        let d = if len2 < 1e-12 {
            p.distance(a)
        } else {
            let t = ((*p - a).dot(ab) / len2).clamp(0.0, 1.0);
            p.distance(a + ab * t)
        };
        if d > far.0 {
            far = (d, k);
        }
    }
    if far.0 > eps {
        keep[far.1] = true;
        rdp_keep(pts, eps, lo, far.1, keep);
        rdp_keep(pts, eps, far.1, hi, keep);
    }
}

/// A stroke cut down to at most `max_pts` points that still follow its shape.
pub fn simplify_path_mm(pts: &[[f32; 3]], max_pts: usize) -> Vec<[f32; 3]> {
    let max_pts = max_pts.max(2);
    if pts.len() <= max_pts {
        return pts.to_vec();
    }
    let v: Vec<Vec3> = pts.iter().map(|p| Vec3::from_array(*p)).collect();
    let mut eps = 0.4_f32;
    for _ in 0..40 {
        let mut keep = vec![false; v.len()];
        keep[0] = true;
        keep[v.len() - 1] = true;
        rdp_keep(&v, eps, 0, v.len() - 1, &mut keep);
        let out: Vec<[f32; 3]> = pts
            .iter()
            .zip(keep.iter())
            .filter(|(_, k)| **k)
            .map(|(p, _)| *p)
            .collect();
        if out.len() <= max_pts {
            return out;
        }
        eps *= 1.5;
    }
    // Never reached in practice; fall back to even sampling.
    (0..max_pts)
        .map(|k| pts[k * (pts.len() - 1) / (max_pts - 1)])
        .collect()
}

pub const HIGHLIGHT_PATH_POINTS: usize = 12;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MarkupTool {
    Orbit,
    Circle,
    Freehand,
    Arrow,
    Select,
    Ruler,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "shape", rename_all = "snake_case")]
pub enum MarkupKind {
    Ellipse3D {
        center: [f32; 3],
        axis_u: [f32; 3],
        axis_v: [f32; 3],
    },
    Freehand3D {
        points: Vec<[f32; 3]>,
    },
    Arrow3D {
        start: [f32; 3],
        end: [f32; 3],
    },
    // Legacy 2D viewport variants kept for backwards compatibility
    Ellipse {
        center: [f32; 2],
        radii: [f32; 2],
    },
    Freehand {
        points: Vec<[f32; 2]>,
    },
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

    /// This shape in real STL millimetres, given the frame its normalised coordinates
    /// were made in. The legacy 2D viewport shapes have no 3D position and give `None`.
    pub fn geometry_mm(&self, frame: &MeshFrame) -> Option<GeometryMm> {
        let inv = 1.0 / frame.scale.max(1e-9);
        match self {
            MarkupKind::Ellipse3D {
                center,
                axis_u,
                axis_v,
            } => {
                let u = Vec3::from_array(*axis_u);
                let v = Vec3::from_array(*axis_v);
                // Which way round the two axes were stored depends on how the circle
                // was made, so the sign of their cross product means nothing: give the
                // plane's axis with its largest component positive.
                let mut n = u.cross(v).normalize_or_zero();
                let big = n.abs().max_element();
                if (n.x.abs() == big && n.x < 0.0)
                    || (n.y.abs() == big && n.y < 0.0)
                    || (n.z.abs() == big && n.z < 0.0)
                {
                    n = -n;
                }
                Some(GeometryMm::Circle {
                    center: frame.to_mm(*center),
                    radius_mm: 0.5 * (u.length() + v.length()) * inv,
                    normal: n.to_array(),
                })
            }
            MarkupKind::Arrow3D { start, end } => Some(GeometryMm::Arrow {
                from: frame.to_mm(*start),
                to: frame.to_mm(*end),
            }),
            MarkupKind::Freehand3D { points } => {
                if points.is_empty() {
                    return None;
                }
                let mm: Vec<[f32; 3]> = points.iter().map(|p| frame.to_mm(*p)).collect();
                let mut lo = [f32::INFINITY; 3];
                let mut hi = [f32::NEG_INFINITY; 3];
                for p in &mm {
                    for k in 0..3 {
                        lo[k] = lo[k].min(p[k]);
                        hi[k] = hi[k].max(p[k]);
                    }
                }
                let length_mm = mm
                    .windows(2)
                    .map(|w| (Vec3::from_array(w[1]) - Vec3::from_array(w[0])).length())
                    .sum();
                Some(GeometryMm::Highlight {
                    bbox_min: lo,
                    bbox_max: hi,
                    length_mm,
                    start: mm[0],
                    end: mm[mm.len() - 1],
                    path: simplify_path_mm(&mm, HIGHLIGHT_PATH_POINTS),
                })
            }
            MarkupKind::Ellipse { .. } | MarkupKind::Freehand { .. } | MarkupKind::Arrow { .. } => {
                None
            }
        }
    }
}

fn default_stroke_width() -> f32 {
    3.8
}

fn default_author() -> String {
    "user".to_string()
}

fn default_ruler_color() -> MarkupColor {
    MarkupColor::Yellow
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Annotation {
    #[serde(default = "next_mark_id")]
    pub id: u64,
    pub color: MarkupColor,
    pub kind: MarkupKind,
    #[serde(default = "default_stroke_width")]
    pub stroke_width: f32,
    #[serde(default)]
    pub note: String,
    #[serde(default = "default_author")]
    pub author: String,
    #[serde(default)]
    pub resolved: bool,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub anchor_mm: Option<[f32; 3]>,
    /// The drawn shape in STL mm (see `GeometryMm`), refreshed with `anchor_mm`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub geometry_mm: Option<GeometryMm>,
    /// How a resolved mark was fixed, written by whoever resolved it. Kept apart from
    /// `note` so the reviewer's own words are never overwritten.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub resolution: Option<String>,
}

impl Annotation {
    pub fn new(
        color: MarkupColor,
        kind: MarkupKind,
        stroke_width: f32,
        mesh: Option<&LoadedMesh>,
    ) -> Self {
        let anchor_mm = match (mesh, kind.world_anchor()) {
            (Some(m), Some(w)) => Some(m.to_mm(w)),
            _ => None,
        };
        let geometry_mm = mesh.and_then(|m| kind.geometry_mm(&MeshFrame::of(m)));
        Self {
            id: next_mark_id(),
            color,
            kind,
            stroke_width,
            note: String::new(),
            author: "user".to_string(),
            resolved: false,
            anchor_mm,
            geometry_mm,
            resolution: None,
        }
    }

    pub fn refresh_anchor_mm(&mut self, mesh: Option<&LoadedMesh>) {
        if let (Some(m), Some(w)) = (mesh, self.kind.world_anchor()) {
            self.anchor_mm = Some(m.to_mm(w));
            self.geometry_mm = self.kind.geometry_mm(&MeshFrame::of(m));
        }
    }

    /// Fill in the mm anchor and geometry where they are missing (marks saved by older
    /// builds), without disturbing values that are already there.
    pub fn ensure_mm(&mut self, frame: &MeshFrame) {
        if self.anchor_mm.is_none() {
            if let Some(w) = self.kind.world_anchor() {
                self.anchor_mm = Some(frame.to_mm(w.to_array()));
            }
        }
        if self.geometry_mm.is_none() {
            self.geometry_mm = self.kind.geometry_mm(frame);
        }
    }

    /// Same mark with the same content: what a reviewer would call "nothing changed".
    /// The derived mm fields are left out, since older saves do not carry them.
    pub fn same_content(&self, other: &Annotation) -> bool {
        self.id == other.id
            && self.color == other.color
            && self.kind == other.kind
            && self.note == other.note
            && self.author == other.author
            && self.resolved == other.resolved
            && self.resolution == other.resolution
            && (self.stroke_width - other.stroke_width).abs() < 1e-4
    }

    /// Re-map a 3D annotation in real millimeters from `old_mesh`'s normalized frame to `new_mesh`'s frame
    /// so marks stay glued to the exact physical mm feature across STL hot-reloads even if bbox size changes!
    pub fn remap_between_meshes(&mut self, old_mesh: &LoadedMesh, new_mesh: &LoadedMesh) {
        self.remap_frames(&MeshFrame::of(old_mesh), &MeshFrame::of(new_mesh));
    }

    /// Move a mark from one normalised frame to another, keeping its place in real mm.
    pub fn remap_frames(&mut self, old: &MeshFrame, new: &MeshFrame) {
        let remap_pt = |p: [f32; 3]| -> [f32; 3] { new.from_mm(old.to_mm(p)) };
        let scale_ratio = new.scale / old.scale.max(1e-6);
        match &mut self.kind {
            MarkupKind::Ellipse3D {
                center,
                axis_u,
                axis_v,
            } => {
                *center = remap_pt(*center);
                *axis_u = (Vec3::from_array(*axis_u) * scale_ratio).to_array();
                *axis_v = (Vec3::from_array(*axis_v) * scale_ratio).to_array();
            }
            MarkupKind::Freehand3D { points } => {
                for p in points.iter_mut() {
                    *p = remap_pt(*p);
                }
            }
            MarkupKind::Arrow3D { start, end } => {
                *start = remap_pt(*start);
                *end = remap_pt(*end);
            }
            _ => {}
        }
        if let Some(w) = self.kind.world_anchor() {
            self.anchor_mm = Some(new.to_mm(w.to_array()));
        }
        self.geometry_mm = self.kind.geometry_mm(new);
    }
}

/// 3D point-to-point ruler measurement displaying both mm and decimal inches.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Measurement3D {
    #[serde(default = "next_mark_id")]
    pub id: u64,
    pub start_norm: [f32; 3],
    pub end_norm: [f32; 3],
    pub start_mm: [f32; 3],
    pub end_mm: [f32; 3],
    #[serde(default)]
    pub label: String,
    #[serde(default = "default_ruler_color")]
    pub color: MarkupColor,
}

impl Measurement3D {
    pub fn from_norm_points(
        start_norm: Vec3,
        end_norm: Vec3,
        mesh: &LoadedMesh,
        label: String,
        color: MarkupColor,
    ) -> Self {
        Self {
            id: next_mark_id(),
            start_norm: start_norm.to_array(),
            end_norm: end_norm.to_array(),
            start_mm: mesh.to_mm(start_norm),
            end_mm: mesh.to_mm(end_norm),
            label,
            color,
        }
    }

    pub fn from_mm_points(
        start_mm: [f32; 3],
        end_mm: [f32; 3],
        mesh: &LoadedMesh,
        label: String,
        color: MarkupColor,
    ) -> Self {
        Self {
            id: next_mark_id(),
            start_norm: mesh.from_mm(start_mm).to_array(),
            end_norm: mesh.from_mm(end_mm).to_array(),
            start_mm,
            end_mm,
            label,
            color,
        }
    }

    pub fn distance_mm(&self) -> f32 {
        (Vec3::from_array(self.end_mm) - Vec3::from_array(self.start_mm)).length()
    }

    pub fn distance_in(&self) -> f32 {
        self.distance_mm() / 25.4
    }

    pub fn delta_mm(&self) -> [f32; 3] {
        [
            (self.end_mm[0] - self.start_mm[0]).abs(),
            (self.end_mm[1] - self.start_mm[1]).abs(),
            (self.end_mm[2] - self.start_mm[2]).abs(),
        ]
    }

    /// Crisp measurement readout with both millimeters and decimal inches (e.g. `18.50 mm (0.728")`).
    pub fn formatted_label(&self) -> String {
        let mm = self.distance_mm();
        let inches = self.distance_in();
        if self.label.trim().is_empty() {
            format!("{mm:.2} mm ({inches:.3}\")")
        } else {
            format!("{}: {mm:.2} mm ({inches:.3}\")", self.label.trim())
        }
    }

    /// Re-sync normalized coords after an STL hot-reload when bbox center/scale may have changed.
    pub fn resync_to_mesh(&mut self, mesh: &LoadedMesh) {
        self.start_norm = mesh.from_mm(self.start_mm).to_array();
        self.end_norm = mesh.from_mm(self.end_mm).to_array();
    }
}

// ---------------------------------------------------------------------------
// 3D surface-anchored construction (GUI drag + AI real-world mm placement)
// ---------------------------------------------------------------------------

pub const SURFACE_LIFT: f32 = 0.008;

/// How strongly a resolved mark is drawn, in the viewport and in saved screenshots.
pub const RESOLVED_OPACITY: f32 = 0.42;

/// Construct an orthonormal basis `(u, v)` perpendicular to unit normal `n`.
fn tangent_basis(n: Vec3) -> (Vec3, Vec3) {
    let n = n.normalize_or_zero();
    let ref_v = if n.z.abs() < 0.9 { Vec3::Z } else { Vec3::X };
    let u = ref_v.cross(n).normalize_or_zero();
    let v = n.cross(u).normalize_or_zero();
    (u, v)
}

/// Build an AI-placed 3D circle in real-world STL millimeters.
pub fn build_circle_from_mm(
    mesh: &LoadedMesh,
    center_mm: [f32; 3],
    radius_mm: f32,
    normal_mm: Option<[f32; 3]>,
    color: MarkupColor,
    note: String,
    author: String,
) -> Annotation {
    let center_n = mesh.from_mm(center_mm);
    let n = normal_mm
        .map(|v| Vec3::from_array(v).normalize_or_zero())
        .filter(|v| v.length_squared() > 0.1)
        .unwrap_or_else(|| mesh.nearest_surface_normal(center_n));
    let (u, v) = tangent_basis(n);
    let r_n = mesh.length_from_mm(radius_mm.max(0.5));
    let lifted = center_n + n * SURFACE_LIFT;
    let mut ann = Annotation::new(
        color,
        MarkupKind::Ellipse3D {
            center: lifted.to_array(),
            axis_u: (u * r_n).to_array(),
            axis_v: (v * r_n).to_array(),
        },
        3.8,
        Some(mesh),
    );
    ann.note = note;
    ann.author = author;
    ann.anchor_mm = Some(center_mm);
    ann
}

/// Build an AI-placed 3D arrow in real-world STL millimeters.
pub fn build_arrow_from_mm(
    mesh: &LoadedMesh,
    from_mm: [f32; 3],
    to_mm: [f32; 3],
    color: MarkupColor,
    note: String,
    author: String,
) -> Annotation {
    let start_n = mesh.from_mm(from_mm);
    let end_n = mesh.from_mm(to_mm);
    let n = mesh.nearest_surface_normal(end_n);
    let mut ann = Annotation::new(
        color,
        MarkupKind::Arrow3D {
            start: (start_n + n * SURFACE_LIFT).to_array(),
            end: (end_n + n * SURFACE_LIFT).to_array(),
        },
        3.8,
        Some(mesh),
    );
    ann.note = note;
    ann.author = author;
    ann.anchor_mm = Some(to_mm);
    ann
}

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

        let mut perim_hits: Vec<(Vec3, Vec3, f32)> = Vec::with_capacity(8);
        for k in 0..8 {
            let a = (k as f32 / 8.0) * std::f32::consts::TAU;
            let (ro, rd) = proj.unproject_ray([cx + rx * a.cos(), cy + ry * a.sin()]);
            if let Some(hit) = m.raycast(ro, rd) {
                perim_hits.push(hit);
            }
        }

        if let Some((hp, hn, _)) = center_hit {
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
            let coplanar = perim_hits.len() >= 3
                && avg_n_unit.dot(view_n) > 0.42
                && perim_hits.iter().all(|(p, n, _)| {
                    n.dot(avg_n_unit) > 0.80 && (*p - avg_p).dot(avg_n_unit).abs() < 0.06
                });
            if coplanar {
                (avg_p + avg_n_unit * SURFACE_LIFT, avg_n_unit)
            } else {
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

/// Raycast a screen point onto the mesh (or fallback plane through `fallback_pt`) for ruler picking / handle dragging.
pub fn pick_surface_point(
    norm_xy: [f32; 2],
    proj: &CameraProjection,
    mesh: Option<&LoadedMesh>,
    fallback_pt: Vec3,
) -> Option<Vec3> {
    let (ro, rd) = proj.unproject_ray(norm_xy);
    if let Some((hp, hn, _)) = mesh.and_then(|m| m.raycast(ro, rd)) {
        Some(hp + hn * SURFACE_LIFT)
    } else {
        let view_n = (-proj.forward).normalize_or_zero();
        ray_plane(ro, rd, fallback_pt, view_n)
    }
}

// ---------------------------------------------------------------------------
// Interactive Select / Move / Resize manipulation for human takeover
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DragHandle {
    Move,
    ResizeEllipse,
    ArrowStart,
    ArrowEnd,
}

fn dist_point_to_seg_px(p: egui::Pos2, a: egui::Pos2, b: egui::Pos2) -> f32 {
    let ab = b - a;
    let len2 = ab.length_sq();
    if len2 < 1e-4 {
        return p.distance(a);
    }
    let t = ((p - a).dot(ab) / len2).clamp(0.0, 1.0);
    p.distance(a + ab * t)
}

/// Hit-test pointer against existing annotations (prioritizing handles of the currently selected annotation).
pub fn hit_test_annotations(
    anns: &[Annotation],
    selected_idx: Option<usize>,
    proj: &CameraProjection,
    rect: egui::Rect,
    pointer: egui::Pos2,
) -> Option<(usize, DragHandle)> {
    // 1. Check direct resize / endpoint handles on the currently selected mark first
    if let Some(si) = selected_idx {
        if let Some(ann) = anns.get(si) {
            match &ann.kind {
                MarkupKind::Ellipse3D {
                    center,
                    axis_u,
                    ..
                } => {
                    let h = Vec3::from_array(*center) + Vec3::from_array(*axis_u);
                    if let Some(np) = proj.project_to_norm(h) {
                        if to_screen(rect, np).distance(pointer) <= 13.0 {
                            return Some((si, DragHandle::ResizeEllipse));
                        }
                    }
                }
                MarkupKind::Arrow3D { start, end } => {
                    if let Some(np) = proj.project_to_norm(Vec3::from_array(*end)) {
                        if to_screen(rect, np).distance(pointer) <= 13.0 {
                            return Some((si, DragHandle::ArrowEnd));
                        }
                    }
                    if let Some(np) = proj.project_to_norm(Vec3::from_array(*start)) {
                        if to_screen(rect, np).distance(pointer) <= 13.0 {
                            return Some((si, DragHandle::ArrowStart));
                        }
                    }
                }
                _ => {}
            }
        }
    }

    // 2. Check badges & strokes of all annotations (top-most first)
    for (idx, ann) in anns.iter().enumerate().rev() {
        let Some(shape) = project_annotation(ann, proj) else {
            continue;
        };
        match shape {
            ProjectedShape::Polyline { pts, badge } => {
                if to_screen(rect, badge).distance(pointer) <= 14.0 {
                    return Some((idx, DragHandle::Move));
                }
                let spts: Vec<egui::Pos2> = pts.iter().map(|&p| to_screen(rect, p)).collect();
                for seg in spts.windows(2) {
                    if dist_point_to_seg_px(pointer, seg[0], seg[1]) <= 9.0 {
                        return Some((idx, DragHandle::Move));
                    }
                }
            }
            ProjectedShape::Arrow { start, end, badge } => {
                let p0 = to_screen(rect, start);
                let p1 = to_screen(rect, end);
                if p1.distance(pointer) <= 13.0 {
                    return Some((idx, DragHandle::ArrowEnd));
                }
                if to_screen(rect, badge).distance(pointer) <= 14.0 || p0.distance(pointer) <= 13.0 {
                    return Some((idx, DragHandle::ArrowStart));
                }
                if dist_point_to_seg_px(pointer, p0, p1) <= 9.0 {
                    return Some((idx, DragHandle::Move));
                }
            }
        }
    }
    None
}

/// Apply an interactive 3D drag to an annotation (human takeover of AI or user marks!).
pub fn apply_annotation_drag(
    ann: &mut Annotation,
    handle: DragHandle,
    norm_xy: [f32; 2],
    proj: &CameraProjection,
    mesh: Option<&LoadedMesh>,
) {
    let cur_anchor = ann.kind.world_anchor().unwrap_or(Vec3::ZERO);
    let Some(target3) = pick_surface_point(norm_xy, proj, mesh, cur_anchor) else {
        return;
    };

    match (&mut ann.kind, handle) {
        (
            MarkupKind::Ellipse3D {
                center,
                axis_u,
                axis_v,
            },
            DragHandle::Move,
        ) => {
            // Re-orient cleanly if moved onto a surface with a new normal
            let (ro, rd) = proj.unproject_ray(norm_xy);
            if let Some((hp, hn, _)) = mesh.and_then(|m| m.raycast(ro, rd)) {
                let ru = Vec3::from_array(*axis_u).length().max(0.02);
                let rv = Vec3::from_array(*axis_v).length().max(0.02);
                let (u, v) = tangent_basis(hn);
                *center = (hp + hn * SURFACE_LIFT).to_array();
                *axis_u = (u * ru).to_array();
                *axis_v = (v * rv).to_array();
            } else {
                *center = target3.to_array();
            }
        }
        (
            MarkupKind::Ellipse3D {
                center,
                axis_u,
                axis_v,
            },
            DragHandle::ResizeEllipse,
        ) => {
            let c = Vec3::from_array(*center);
            let u = Vec3::from_array(*axis_u);
            let v = Vec3::from_array(*axis_v);
            let n = u.cross(v).normalize_or_zero();
            let (ro, rd) = proj.unproject_ray(norm_xy);
            let p_on_plane = if n.length_squared() > 0.1 {
                ray_plane(ro, rd, c, n).unwrap_or(target3)
            } else {
                target3
            };
            let new_r = (p_on_plane - c).length().clamp(0.015, 1.5);
            let old_ru = u.length().max(1e-4);
            let ratio = new_r / old_ru;
            *axis_u = (u * ratio).to_array();
            *axis_v = (v * ratio).to_array();
        }
        (MarkupKind::Freehand3D { points }, DragHandle::Move) => {
            let delta = target3 - cur_anchor;
            for p in points.iter_mut() {
                *p = (Vec3::from_array(*p) + delta).to_array();
            }
        }
        (MarkupKind::Arrow3D { start, end }, DragHandle::Move) => {
            let delta = target3 - Vec3::from_array(*end);
            *start = (Vec3::from_array(*start) + delta).to_array();
            *end = target3.to_array();
        }
        (MarkupKind::Arrow3D { start, .. }, DragHandle::ArrowStart) => {
            *start = target3.to_array();
        }
        (MarkupKind::Arrow3D { end, .. }, DragHandle::ArrowEnd) => {
            *end = target3.to_array();
        }
        _ => {}
    }

    ann.refresh_anchor_mm(mesh);
}

// ---------------------------------------------------------------------------
// Projection of Annotations & Rulers into viewport-normalized geometry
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
// Live egui viewport overlay rendering (annotations + selection handles + rulers)
// ---------------------------------------------------------------------------

pub fn to_screen(rect: egui::Rect, p: [f32; 2]) -> egui::Pos2 {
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
    selected: bool,
) {
    let Some(shape) = project_annotation(ann, proj) else {
        return;
    };

    let occluded = match (mesh, ann.kind.world_anchor()) {
        (Some(m), Some(w)) => m.is_occluded(proj.view_origin_for_point(w), w),
        _ => false,
    };

    let (fg_alpha, halo_alpha) = if ann.resolved {
        ((255.0 * RESOLVED_OPACITY) as u8, 80_u8)
    } else if occluded && !selected {
        (125_u8, 95_u8)
    } else {
        (255_u8, 210_u8)
    };
    let col = ann.color.color32_alpha(fg_alpha);
    let halo = egui::Color32::from_rgba_unmultiplied(12, 14, 18, halo_alpha);
    let sw = ann.stroke_width.max(1.5) + if selected { 1.0 } else { 0.0 };

    let badge_norm = match shape {
        ProjectedShape::Polyline { pts, badge } => {
            let spts: Vec<egui::Pos2> = pts.iter().map(|&p| to_screen(rect, p)).collect();
            if selected {
                painter.add(egui::Shape::line(
                    spts.clone(),
                    egui::Stroke::new(sw + 4.5, egui::Color32::from_rgba_unmultiplied(255, 255, 255, 210)),
                ));
            }
            painter.add(egui::Shape::line(spts.clone(), egui::Stroke::new(sw + 2.4, halo)));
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

                if selected {
                    painter.line_segment(
                        [p0, shaft_end],
                        egui::Stroke::new(sw + 4.5, egui::Color32::from_rgba_unmultiplied(255, 255, 255, 210)),
                    );
                }
                painter.line_segment([p0, shaft_end], egui::Stroke::new(sw + 2.4, halo));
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
        if selected {
            painter.circle_stroke(anchor, r + 3.5, egui::Stroke::new(2.0_f32, egui::Color32::WHITE));
        }
        painter.circle_filled(anchor, r + 1.5, halo);
        painter.circle_filled(anchor, r, col);
        let txt_col = if occluded && !selected {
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

    // Draw interactive draggable handles when selected
    if selected {
        let handle_fill = egui::Color32::WHITE;
        let handle_stroke = egui::Stroke::new(2.0_f32, egui::Color32::from_rgb(20, 24, 32));
        match &ann.kind {
            MarkupKind::Ellipse3D {
                center,
                axis_u,
                ..
            } => {
                let h = Vec3::from_array(*center) + Vec3::from_array(*axis_u);
                if let Some(np) = proj.project_to_norm(h) {
                    let sp = to_screen(rect, np);
                    painter.circle_filled(sp, 6.0, handle_fill);
                    painter.circle_stroke(sp, 6.0, handle_stroke);
                }
            }
            MarkupKind::Arrow3D { start, end } => {
                for pt in [*start, *end] {
                    if let Some(np) = proj.project_to_norm(Vec3::from_array(pt)) {
                        let sp = to_screen(rect, np);
                        painter.circle_filled(sp, 6.0, handle_fill);
                        painter.circle_stroke(sp, 6.0, handle_stroke);
                    }
                }
            }
            _ => {}
        }
    }
}

pub fn paint_measurement_egui(
    painter: &egui::Painter,
    rect: egui::Rect,
    m: &Measurement3D,
    proj: &CameraProjection,
) {
    let Some(n0) = proj.project_to_norm(Vec3::from_array(m.start_norm)) else {
        return;
    };
    let Some(n1) = proj.project_to_norm(Vec3::from_array(m.end_norm)) else {
        return;
    };
    let p0 = to_screen(rect, n0);
    let p1 = to_screen(rect, n1);
    let col = m.color.color32();
    let halo = egui::Color32::from_rgba_unmultiplied(12, 14, 18, 225);

    painter.line_segment([p0, p1], egui::Stroke::new(5.0_f32, halo));
    painter.line_segment([p0, p1], egui::Stroke::new(2.6_f32, col));

    // End ticks & dots
    let dir = p1 - p0;
    let perp = if dir.length() > 2.0 {
        let u = dir.normalized();
        egui::vec2(-u.y, u.x) * 7.0
    } else {
        egui::vec2(0.0, 7.0)
    };
    for p in [p0, p1] {
        painter.line_segment([p - perp, p + perp], egui::Stroke::new(4.2_f32, halo));
        painter.line_segment([p - perp, p + perp], egui::Stroke::new(2.2_f32, col));
        painter.circle_filled(p, 4.5, halo);
        painter.circle_filled(p, 3.2, col);
    }

    // High-contrast midpoint pill label showing mm AND decimal inches
    let mid = egui::pos2(0.5 * (p0.x + p1.x), 0.5 * (p0.y + p1.y) - 14.0);
    let text = m.formatted_label();
    let font = egui::FontId::proportional(12.5);
    let galley = painter.layout_no_wrap(text, font, egui::Color32::WHITE);
    let pill = egui::Rect::from_center_size(mid, galley.size() + egui::vec2(12.0, 6.0));
    painter.rect_filled(pill, 4.0, egui::Color32::from_rgba_unmultiplied(16, 20, 28, 232));
    painter.rect_stroke(pill, 4.0, egui::Stroke::new(1.4_f32, col), egui::StrokeKind::Outside);
    painter.galley(pill.min + egui::vec2(6.0, 3.0), galley, egui::Color32::WHITE);
}

// ---------------------------------------------------------------------------
// Software anti-aliased rasterizer to burn annotations & rulers into saved PNGs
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

fn draw_filled_rect(
    img: &mut RgbaImage,
    x0: i32,
    y0: i32,
    x1: i32,
    y1: i32,
    col: [u8; 3],
    opacity: f32,
) {
    for y in y0.max(0)..=y1.min(img.height() as i32 - 1) {
        for x in x0.max(0)..=x1.min(img.width() as i32 - 1) {
            blend_pixel(img, x, y, col, opacity);
        }
    }
}

fn draw_filled_triangle(
    img: &mut RgbaImage,
    a: [f32; 2],
    b: [f32; 2],
    c: [f32; 2],
    col: [u8; 3],
    opacity: f32,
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
                blend_pixel(img, x, y, col, opacity);
            }
        }
    }
}

/// Crisp 5x7 bitmap font for PNG badges and 3D ruler dimension labels (`mm` + decimal `in`).
fn glyph_5x7(ch: char) -> [u8; 7] {
    match ch.to_ascii_uppercase() {
        '0' => [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
        '1' => [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
        '2' => [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
        '3' => [0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110],
        '4' => [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010],
        '5' => [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
        '6' => [0b01110, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b01110],
        '7' => [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
        '8' => [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
        '9' => [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100],
        '.' => [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100],
        '"' => [0b01010, 0b01010, 0b01010, 0b00000, 0b00000, 0b00000, 0b00000],
        '(' => [0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010],
        ')' => [0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000],
        ':' => [0b00000, 0b00100, 0b00100, 0b00000, 0b00100, 0b00100, 0b00000],
        '-' => [0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000],
        '/' => [0b00001, 0b00010, 0b00100, 0b00100, 0b01000, 0b10000, 0b00000],
        'A' => [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
        'B' => [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
        'C' => [0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110],
        'D' => [0b11100, 0b10010, 0b10001, 0b10001, 0b10001, 0b10010, 0b11100],
        'E' => [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
        'F' => [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
        'G' => [0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01110],
        'H' => [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
        'I' => [0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
        'J' => [0b00111, 0b00010, 0b00010, 0b00010, 0b10010, 0b10010, 0b01100],
        'K' => [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
        'L' => [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
        'M' => [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
        'N' => [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
        'O' => [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
        'P' => [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
        'Q' => [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
        'R' => [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
        'S' => [0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110],
        'T' => [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
        'U' => [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
        'V' => [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
        'W' => [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001],
        'X' => [0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001],
        'Y' => [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
        'Z' => [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111],
        _ => [0; 7],
    }
}

fn draw_bitmap_text(img: &mut RgbaImage, center: [f32; 2], text: &str, col: [u8; 3], scale: i32) {
    let chars: Vec<char> = text.chars().collect();
    if chars.is_empty() {
        return;
    }
    let cw = 5 * scale;
    let ch = 7 * scale;
    let gap = scale;
    let total_w = chars.len() as i32 * cw + (chars.len() as i32 - 1) * gap;
    let start_x = center[0].round() as i32 - total_w / 2;
    let start_y = center[1].round() as i32 - ch / 2;

    for (idx, &c) in chars.iter().enumerate() {
        let bmp = glyph_5x7(c);
        let ox = start_x + idx as i32 * (cw + gap);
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

/// Burn one mark into the image at full strength; `idx` is its 0-based place in the list
/// (the badge shows `idx + 1`).
fn burn_annotation(
    img: &mut RgbaImage,
    idx: usize,
    ann: &Annotation,
    proj: &CameraProjection,
    dpi_scale: f32,
    px_scale: i32,
) {
    let w = img.width() as f32;
    let h = img.height() as f32;
    let halo_col = [12, 14, 18];
    let Some(shape) = project_annotation(ann, proj) else {
        return;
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
                let head_len =
                    (rad * 8.4).clamp(13.0 * dpi_scale, 28.0 * dpi_scale).min(len * 0.55);
                let head_w = head_len * 0.48;
                let left = [
                    p1[0] - ux * head_len + px * head_w,
                    p1[1] - uy * head_len + py * head_w,
                ];
                let right = [
                    p1[0] - ux * head_len - px * head_w,
                    p1[1] - uy * head_len - py * head_w,
                ];
                let shaft_end = [
                    p1[0] - ux * (head_len * 0.65),
                    p1[1] - uy * (head_len * 0.65),
                ];

                draw_thick_segment(img, p0, shaft_end, halo_rad, halo_col, 0.82);
                draw_thick_segment(img, p1, left, 1.4 * dpi_scale, halo_col, 0.85);
                draw_thick_segment(img, p1, right, 1.4 * dpi_scale, halo_col, 0.85);
                draw_thick_segment(img, left, right, 1.4 * dpi_scale, halo_col, 0.85);
                draw_filled_triangle(img, p1, left, right, col, 1.0);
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
    draw_bitmap_text(img, center, &format!("{}", idx + 1), text_col, px_scale);
}

/// Composite all 3D annotations and 3D point-to-point rulers onto the captured RGBA viewport image.
/// Resolved marks are burned in dimmed, or left out with `hide_resolved`; either way a
/// mark keeps its badge number (its 1-based place in `annotations`).
pub fn composite_overlays(
    img: &mut RgbaImage,
    annotations: &[Annotation],
    measurements: &[Measurement3D],
    proj: &CameraProjection,
    hide_resolved: bool,
) {
    let w = img.width() as f32;
    let h = img.height() as f32;
    let dpi_scale = (h / 760.0).clamp(0.85, 2.5);
    let halo_col = [12, 14, 18];
    let px_scale = (dpi_scale.round() as i32).clamp(1, 3);

    // Resolved marks first, on a layer of their own that is then blended in as a whole:
    // they recede evenly behind the open marks, which are drawn on top at full strength.
    if !hide_resolved && annotations.iter().any(|a| a.resolved) {
        let mut layer = img.clone();
        for (idx, ann) in annotations.iter().enumerate().filter(|(_, a)| a.resolved) {
            burn_annotation(&mut layer, idx, ann, proj, dpi_scale, px_scale);
        }
        let keep = 1.0 - RESOLVED_OPACITY;
        for (dst, src) in img.pixels_mut().zip(layer.pixels()) {
            if dst != src {
                for c in 0..3 {
                    dst[c] = (src[c] as f32 * RESOLVED_OPACITY + dst[c] as f32 * keep).round() as u8;
                }
            }
        }
    }
    for (idx, ann) in annotations.iter().enumerate().filter(|(_, a)| !a.resolved) {
        burn_annotation(img, idx, ann, proj, dpi_scale, px_scale);
    }

    // Burn 3D point-to-point rulers onto the saved PNG
    for m in measurements {
        let Some(n0) = proj.project_to_norm(Vec3::from_array(m.start_norm)) else {
            continue;
        };
        let Some(n1) = proj.project_to_norm(Vec3::from_array(m.end_norm)) else {
            continue;
        };
        let p0 = [n0[0] * w, n0[1] * h];
        let p1 = [n1[0] * w, n1[1] * h];
        let col = m.color.rgb();
        let rad = 1.4 * dpi_scale;
        draw_thick_segment(img, p0, p1, rad + 1.3 * dpi_scale, halo_col, 0.88);
        draw_thick_segment(img, p0, p1, rad, col, 1.0);
        for p in [p0, p1] {
            draw_filled_circle(img, p, 4.5 * dpi_scale, halo_col, 0.9);
            draw_filled_circle(img, p, 3.0 * dpi_scale, col, 1.0);
        }

        let label = m.formatted_label();
        let mid = [0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]) - 16.0 * dpi_scale];
        let text_w = (label.chars().count() as i32) * (6 * px_scale);
        let pad_x = 6 * px_scale;
        let pad_y = 4 * px_scale;
        let half_w = text_w / 2 + pad_x;
        let half_h = (7 * px_scale) / 2 + pad_y;
        let mx = mid[0].round() as i32;
        let my = mid[1].round() as i32;
        draw_filled_rect(img, mx - half_w - 1, my - half_h - 1, mx + half_w + 1, my + half_h + 1, col, 0.95);
        draw_filled_rect(img, mx - half_w, my - half_h, mx + half_w, my + half_h, [16, 20, 28], 0.92);
        draw_bitmap_text(img, mid, &label, [255, 255, 255], px_scale);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use image::Rgba;

    fn near(a: [f32; 3], b: [f32; 3], tol: f32) -> bool {
        (0..3).all(|i| (a[i] - b[i]).abs() <= tol)
    }

    #[test]
    fn geometry_mm_for_circle_arrow_and_highlight() {
        // The test cube is 20 mm across, centred on the origin, at scale 0.05.
        let mesh = LoadedMesh::unit_cube_for_test();
        let frame = MeshFrame::of(&mesh);
        assert_eq!(frame.bbox_min_mm(), Some([-10.0, -10.0, -10.0]));

        let circle = build_circle_from_mm(
            &mesh,
            [2.0, -3.0, 10.0],
            4.0,
            Some([0.0, 0.0, 1.0]),
            MarkupColor::Blue,
            String::new(),
            "ai".to_string(),
        );
        match circle.geometry_mm.as_ref().expect("circle geometry") {
            GeometryMm::Circle { center, radius_mm, normal } => {
                // Drawn lifted a hair off the face it sits on.
                assert!(near(*center, [2.0, -3.0, 10.0], SURFACE_LIFT / mesh.scale + 1e-3), "{center:?}");
                assert!((radius_mm - 4.0).abs() < 1e-3, "{radius_mm}");
                assert!(near(*normal, [0.0, 0.0, 1.0], 1e-3), "{normal:?}");
            }
            other => panic!("expected a circle, got {other:?}"),
        }

        let arrow = Annotation::new(
            MarkupColor::Orange,
            MarkupKind::Arrow3D { start: [0.0, -0.9, -0.2], end: [0.25, -0.5, 0.1] },
            3.8,
            Some(&mesh),
        );
        assert_eq!(
            arrow.geometry_mm,
            Some(GeometryMm::Arrow { from: [0.0, -18.0, -4.0], to: [5.0, -10.0, 2.0] })
        );
        // The anchor of an arrow is its tip: the thing pointed at.
        assert_eq!(arrow.anchor_mm, Some([5.0, -10.0, 2.0]));

        // An L-shaped stroke of 41 points: 10 mm along X, then 10 mm up Z.
        let mut pts: Vec<[f32; 3]> = (0..=20).map(|k| [k as f32 * 0.025, -0.5, 0.0]).collect();
        pts.extend((1..=20).map(|k| [0.5, -0.5, k as f32 * 0.025]));
        let stroke = Annotation::new(MarkupColor::Orange, MarkupKind::Freehand3D { points: pts }, 3.8, Some(&mesh));
        match stroke.geometry_mm.as_ref().expect("highlight geometry") {
            GeometryMm::Highlight { bbox_min, bbox_max, length_mm, start, end, path } => {
                assert!(near(*bbox_min, [0.0, -10.0, 0.0], 1e-3));
                assert!(near(*bbox_max, [10.0, -10.0, 10.0], 1e-3));
                assert!((length_mm - 20.0).abs() < 1e-2, "{length_mm}");
                assert!(near(*start, [0.0, -10.0, 0.0], 1e-3) && near(*end, [10.0, -10.0, 10.0], 1e-3));
                assert!(path.len() <= HIGHLIGHT_PATH_POINTS, "{} points", path.len());
                // The corner of the L is what a simplified path must keep.
                assert_eq!(path.len(), 3, "{path:?}");
                assert!(near(path[1], [10.0, -10.0, 0.0], 1e-3), "{path:?}");
                let rel = stroke.geometry_mm.as_ref().unwrap().relative_to([-10.0, -10.0, -10.0]);
                match rel {
                    GeometryMm::Highlight { start, .. } => assert!(near(start, [10.0, 0.0, 10.0], 1e-3)),
                    other => panic!("expected a highlight, got {other:?}"),
                }
            }
            other => panic!("expected a highlight, got {other:?}"),
        }
        assert!(stroke.geometry_mm.as_ref().unwrap().summary().contains("20 mm long"));
    }

    #[test]
    fn simplify_path_never_exceeds_the_point_budget() {
        // A wiggly spiral of 300 points keeps its ends and fits the budget.
        let pts: Vec<[f32; 3]> = (0..300)
            .map(|k| {
                let t = k as f32 * 0.07;
                [t.cos() * (5.0 + t), t.sin() * (5.0 + t), (t * 3.0).sin() * 2.0]
            })
            .collect();
        let out = simplify_path_mm(&pts, 12);
        assert!(out.len() <= 12 && out.len() >= 2, "{}", out.len());
        assert_eq!(out[0], pts[0]);
        assert_eq!(out[out.len() - 1], pts[299]);
        assert_eq!(simplify_path_mm(&pts[..5], 12).len(), 5);
    }

    #[test]
    fn remap_frames_keeps_a_mark_on_the_same_mm_and_legacy_marks_gain_geometry() {
        let old = MeshFrame::from_bbox([218.0, 66.0, 82.0], [-109.0, -22.0, 0.0]).unwrap();
        let new = MeshFrame::from_bbox([199.0, 63.6, 76.0], [-99.5, -23.6, 0.0]).unwrap();
        assert!(!old.same_as(&new) && old.same_as(&old));
        let mut ann = Annotation {
            id: 7,
            color: MarkupColor::Red,
            kind: MarkupKind::Arrow3D { start: old.from_mm([0.0, 30.0, -5.0]), end: old.from_mm([-83.6, 22.0, 12.5]) },
            stroke_width: 3.8,
            note: String::new(),
            author: "user".to_string(),
            resolved: false,
            anchor_mm: None,
            geometry_mm: None,
            resolution: None,
        };
        // A mark saved before mm geometry existed is filled in from its frame.
        ann.ensure_mm(&old);
        assert!(near(ann.anchor_mm.unwrap(), [-83.6, 22.0, 12.5], 1e-3));
        ann.remap_frames(&old, &new);
        match ann.geometry_mm.as_ref().unwrap() {
            GeometryMm::Arrow { from, to } => {
                assert!(near(*from, [0.0, 30.0, -5.0], 1e-3), "{from:?}");
                assert!(near(*to, [-83.6, 22.0, 12.5], 1e-3), "{to:?}");
            }
            other => panic!("expected an arrow, got {other:?}"),
        }
        match &ann.kind {
            MarkupKind::Arrow3D { end, .. } => assert!(near(new.to_mm(*end), [-83.6, 22.0, 12.5], 1e-3)),
            _ => unreachable!(),
        }
        // Two marks that carry both normalised and mm positions give the frame back.
        let solved = MeshFrame::solve_from_pairs(&[
            (old.from_mm([60.0, 40.0, 13.0]), [60.0, 40.0, 13.0]),
            (old.from_mm([-58.0, 12.0, 18.5]), [-58.0, 12.0, 18.5]),
        ])
        .unwrap();
        assert!((solved.scale - old.scale).abs() < 1e-6 && near(solved.center_mm, old.center_mm, 1e-2));
        assert!(MeshFrame::solve_from_pairs(&[([0.0; 3], [1.0; 3])]).is_none());
    }

    #[test]
    fn resolved_marks_are_burned_in_dimmed_or_left_out() {
        let mesh = LoadedMesh::unit_cube_for_test();
        let proj = CameraProjection::from_camera(CameraState::default(), 4.0 / 3.0);
        let mut mark = build_circle_from_mm(
            &mesh,
            [0.0, 0.0, 10.0],
            4.0,
            Some([0.0, 0.0, 1.0]),
            MarkupColor::Green,
            String::new(),
            "user".to_string(),
        );
        let bg = Rgba([28, 33, 41, 255]);
        // Pixels in the mark's own full-strength green (the badge number stays white).
        let strong = |img: &RgbaImage| {
            img.pixels().filter(|p| p[1] > 170 && p[0] < 90 && p[2] < 130).count()
        };
        let mut open = RgbaImage::from_pixel(400, 300, bg);
        composite_overlays(&mut open, &[mark.clone()], &[], &proj, false);
        mark.resolved = true;
        let mut dimmed = RgbaImage::from_pixel(400, 300, bg);
        composite_overlays(&mut dimmed, &[mark.clone()], &[], &proj, false);
        let mut hidden = RgbaImage::from_pixel(400, 300, bg);
        composite_overlays(&mut hidden, &[mark], &[], &proj, true);
        assert!(strong(&open) > 50, "open mark at full strength");
        assert_eq!(strong(&dimmed), 0, "a resolved mark must not be at full strength");
        assert!(
            dimmed.pixels().filter(|p| p[1] > 70 && p[1] < 150 && p[0] < 60).count() > 50,
            "a resolved mark is still drawn, dimmed"
        );
        assert!(hidden.pixels().all(|p| *p == bg), "hidden resolved mark leaves no pixels");
    }

    #[test]
    fn annotations_3d_ruler_and_ai_mm_placement() {
        let mesh = LoadedMesh::unit_cube_for_test();
        let cam1 = CameraState::default();
        let proj1 = CameraProjection::from_camera(cam1, 4.0 / 3.0);

        let mut ell = build_circle_from_mm(
            &mesh,
            [0.0, 0.0, 10.0],
            4.0,
            Some([0.0, 0.0, 1.0]),
            MarkupColor::Green,
            "no fillet on bottom".to_string(),
            "ai".to_string(),
        );
        assert_eq!(ell.author, "ai");
        assert!(ell.anchor_mm.is_some());

        // Drag the circle across the cube and verify its mm anchor updates
        apply_annotation_drag(&mut ell, DragHandle::Move, [0.55, 0.45], &proj1, Some(&mesh));
        assert!(ell.anchor_mm.is_some());

        // Create a 3D ruler and verify mm + decimal inch formatting
        let ruler = Measurement3D::from_mm_points(
            [-10.0, 0.0, 10.0],
            [10.0, 0.0, 10.0],
            &mesh,
            "Width".to_string(),
            MarkupColor::Yellow,
        );
        assert!((ruler.distance_mm() - 20.0).abs() < 1e-3);
        let lbl = ruler.formatted_label();
        assert!(lbl.contains("20.00 mm") && lbl.contains("0.787\""));

        let mut img = RgbaImage::from_pixel(400, 300, Rgba([28, 33, 41, 255]));
        composite_overlays(&mut img, &[ell], &[ruler], &proj1, false);
        let has_green = img.pixels().any(|p| p[1] > 170 && p[0] < 90 && p[2] < 130);
        let has_yellow = img.pixels().any(|p| p[0] > 220 && p[1] > 180 && p[2] < 70);
        assert!(has_green, "expected green 3D ellipse pixels");
        assert!(has_yellow, "expected yellow 3D ruler pixels");
    }
}
