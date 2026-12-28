use eframe::egui;
use image::{Rgba, RgbaImage};
use serde::{Deserialize, Serialize};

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
    /// Ellipse/circle in normalized viewport coords ([0..1], [0..1]).
    Ellipse {
        center: [f32; 2],
        radii: [f32; 2],
    },
    /// Freehand highlight/circle polyline in normalized viewport coords.
    Freehand {
        points: Vec<[f32; 2]>,
    },
    /// Arrow pointing from `start` toward `end` in normalized viewport coords.
    Arrow {
        start: [f32; 2],
        end: [f32; 2],
    },
}

impl MarkupKind {
    pub fn shape_name(&self) -> &'static str {
        match self {
            MarkupKind::Ellipse { .. } => "circle",
            MarkupKind::Freehand { .. } => "highlight",
            MarkupKind::Arrow { .. } => "arrow",
        }
    }

    /// Anchor point (normalized [0..1]) for placing a numbered callout badge.
    pub fn badge_anchor(&self) -> [f32; 2] {
        match self {
            MarkupKind::Ellipse { center, radii } => {
                let diag = std::f32::consts::FRAC_1_SQRT_2;
                [
                    (center[0] + radii[0] * diag).clamp(0.02, 0.98),
                    (center[1] - radii[1] * diag).clamp(0.02, 0.98),
                ]
            }
            MarkupKind::Freehand { points } => {
                if points.is_empty() {
                    return [0.5, 0.5];
                }
                // Pick topmost-rightmost point so badge sits cleanly on the loop
                let mut best = points[0];
                for &p in points {
                    if p[1] < best[1] || ((p[1] - best[1]).abs() < 0.01 && p[0] > best[0]) {
                        best = p;
                    }
                }
                [best[0].clamp(0.02, 0.98), best[1].clamp(0.02, 0.98)]
            }
            MarkupKind::Arrow { start, .. } => {
                [start[0].clamp(0.02, 0.98), start[1].clamp(0.02, 0.98)]
            }
        }
    }
}

fn default_stroke_width() -> f32 {
    3.5
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Annotation {
    pub color: MarkupColor,
    pub kind: MarkupKind,
    #[serde(default = "default_stroke_width")]
    pub stroke_width: f32,
    #[serde(default)]
    pub note: String,
}

impl Annotation {
    pub fn new(color: MarkupColor, kind: MarkupKind, stroke_width: f32) -> Self {
        Self {
            color,
            kind,
            stroke_width,
            note: String::new(),
        }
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

fn sample_ellipse_screen(rect: egui::Rect, center: [f32; 2], radii: [f32; 2]) -> Vec<egui::Pos2> {
    let n = 64;
    let mut pts = Vec::with_capacity(n + 1);
    for i in 0..=n {
        let a = (i as f32 / n as f32) * std::f32::consts::TAU;
        let nx = center[0] + radii[0] * a.cos();
        let ny = center[1] + radii[1] * a.sin();
        pts.push(to_screen(rect, [nx, ny]));
    }
    pts
}

pub fn paint_annotation_egui(
    painter: &egui::Painter,
    rect: egui::Rect,
    ann: &Annotation,
    index: Option<usize>,
) {
    let col = ann.color.color32();
    let halo = egui::Color32::from_rgba_unmultiplied(12, 14, 18, 210);
    let sw = ann.stroke_width.max(1.5);

    match &ann.kind {
        MarkupKind::Ellipse { center, radii } => {
            let pts = sample_ellipse_screen(rect, *center, *radii);
            painter.add(egui::Shape::line(pts.clone(), egui::Stroke::new(sw + 2.6, halo)));
            painter.add(egui::Shape::line(pts, egui::Stroke::new(sw, col)));
        }
        MarkupKind::Freehand { points } => {
            if points.len() >= 2 {
                let pts: Vec<egui::Pos2> = points.iter().map(|&p| to_screen(rect, p)).collect();
                painter.add(egui::Shape::line(pts.clone(), egui::Stroke::new(sw + 2.6, halo)));
                painter.add(egui::Shape::line(pts, egui::Stroke::new(sw, col)));
            }
        }
        MarkupKind::Arrow { start, end } => {
            let p0 = to_screen(rect, *start);
            let p1 = to_screen(rect, *end);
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

                // Dark contrast halo
                painter.line_segment([p0, shaft_end], egui::Stroke::new(sw + 2.6, halo));
                painter.add(egui::Shape::convex_polygon(
                    vec![p1, left, right],
                    col,
                    egui::Stroke::new(1.5_f32, halo),
                ));
                // Colored shaft on top
                painter.line_segment([p0, shaft_end], egui::Stroke::new(sw, col));
            }
        }
    }

    if let Some(num) = index {
        let anchor = to_screen(rect, ann.kind.badge_anchor());
        let r = 10.0;
        painter.circle_filled(anchor, r + 1.5, halo);
        painter.circle_filled(anchor, r, col);
        painter.text(
            anchor,
            egui::Align2::CENTER_CENTER,
            format!("{num}"),
            egui::FontId::proportional(12.0),
            ann.color.text_on_swatch(),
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

/// Tiny crisp 5x7 bitmap digits for numbered badges burned into PNG screenshots.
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

/// Composite all annotations onto the captured RGBA viewport image (pixel-accurate at any DPI).
pub fn composite_annotations(img: &mut RgbaImage, annotations: &[Annotation]) {
    if annotations.is_empty() {
        return;
    }
    let w = img.width() as f32;
    let h = img.height() as f32;
    let dpi_scale = (h / 760.0).clamp(0.85, 2.5);
    let halo_col = [12, 14, 18];

    for (idx, ann) in annotations.iter().enumerate() {
        let col = ann.color.rgb();
        let rad = (ann.stroke_width * 0.5 * dpi_scale).max(1.2);
        let halo_rad = rad + 1.4 * dpi_scale;

        match &ann.kind {
            MarkupKind::Ellipse { center, radii } => {
                let n = 72;
                let pts: Vec<[f32; 2]> = (0..=n)
                    .map(|i| {
                        let a = (i as f32 / n as f32) * std::f32::consts::TAU;
                        [(center[0] + radii[0] * a.cos()) * w, (center[1] + radii[1] * a.sin()) * h]
                    })
                    .collect();
                for seg in pts.windows(2) {
                    draw_thick_segment(img, seg[0], seg[1], halo_rad, halo_col, 0.82);
                }
                for seg in pts.windows(2) {
                    draw_thick_segment(img, seg[0], seg[1], rad, col, 1.0);
                }
            }
            MarkupKind::Freehand { points } => {
                if points.len() >= 2 {
                    let pts: Vec<[f32; 2]> = points.iter().map(|p| [p[0] * w, p[1] * h]).collect();
                    for seg in pts.windows(2) {
                        draw_thick_segment(img, seg[0], seg[1], halo_rad, halo_col, 0.82);
                    }
                    for seg in pts.windows(2) {
                        draw_thick_segment(img, seg[0], seg[1], rad, col, 1.0);
                    }
                }
            }
            MarkupKind::Arrow { start, end } => {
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
            }
        }

        // Numbered badge on each mark so notes & colors are 100% unambiguous
        let a = ann.kind.badge_anchor();
        let center = [a[0] * w, a[1] * h];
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
    fn composite_renders_all_shapes_and_roundtrips_json() {
        let anns = vec![
            Annotation {
                color: MarkupColor::Green,
                kind: MarkupKind::Ellipse {
                    center: [0.35, 0.45],
                    radii: [0.12, 0.08],
                },
                stroke_width: 3.8,
                note: "add 0.5mm fillets to these edges".to_string(),
            },
            Annotation {
                color: MarkupColor::Red,
                kind: MarkupKind::Freehand {
                    points: vec![[0.6, 0.2], [0.7, 0.25], [0.68, 0.35], [0.58, 0.3]],
                },
                stroke_width: 3.8,
                note: "should these holes have bearings?".to_string(),
            },
            Annotation {
                color: MarkupColor::Yellow,
                kind: MarkupKind::Arrow {
                    start: [0.15, 0.8],
                    end: [0.35, 0.65],
                },
                stroke_width: 3.8,
                note: String::new(),
            },
        ];

        let json = serde_json::to_string(&anns).expect("serialize");
        let parsed: Vec<Annotation> = serde_json::from_str(&json).expect("deserialize");
        assert_eq!(parsed.len(), 3);
        assert_eq!(parsed[0].color, MarkupColor::Green);
        assert_eq!(parsed[1].kind.shape_name(), "highlight");
        assert_eq!(parsed[2].kind.shape_name(), "arrow");

        let mut img = RgbaImage::from_pixel(400, 300, Rgba([28, 33, 41, 255]));
        composite_annotations(&mut img, &parsed);

        // Verify green, red, and yellow pixels were composited onto the image
        let has_green = img.pixels().any(|p| p[1] > 170 && p[0] < 90 && p[2] < 130);
        let has_red = img.pixels().any(|p| p[0] > 200 && p[1] < 100 && p[2] < 100);
        let has_yellow = img.pixels().any(|p| p[0] > 220 && p[1] > 180 && p[2] < 70);
        assert!(has_green, "expected green ellipse pixels");
        assert!(has_red, "expected red freehand pixels");
        assert!(has_yellow, "expected yellow arrow pixels");
    }
}
