use glam::Vec3;
use std::fs::OpenOptions;
use std::path::Path;

const CHUNK_TRIS: usize = 64;

struct TriChunk {
    bmin: Vec3,
    bmax: Vec3,
    start: usize,
    end: usize,
}

/// A sharp edge of the mesh, in normalized coordinates: where two faces meet at a crease (a rim,
/// the edge of a chamfer, a corner), or an open edge. Smooth tessellation of a round is not one.
/// Highlight strokes snap to these, so a line traced along a rim stays on the rim.
#[derive(Debug, Clone, Copy)]
pub struct FeatureEdge {
    pub a: Vec3,
    pub b: Vec3,
    /// Unit normal pointing away from the material at the edge (the mean of its faces' normals).
    pub normal: Vec3,
}

/// Faces meeting at more than this angle make a feature edge.
const CREASE_DEG: f32 = 25.0;

/// The feature edges of a triangle soup whose shared vertices are bit-identical.
fn find_feature_edges(tri_verts: &[[Vec3; 3]], tri_normals: &[Vec3]) -> Vec<FeatureEdge> {
    use std::collections::HashMap;
    type Key = [u32; 3];
    let key = |p: Vec3| -> Key { [p.x.to_bits(), p.y.to_bits(), p.z.to_bits()] };
    // per undirected edge: its end points, the first face's normal, the sum of normals, the
    // number of faces on it, and whether any pair of them makes a crease
    let mut edges: HashMap<(Key, Key), (Vec3, Vec3, Vec3, Vec3, u32, bool)> =
        HashMap::with_capacity(tri_verts.len() * 3 / 2);
    let cos_crease = CREASE_DEG.to_radians().cos();
    for (tri, &n) in tri_verts.iter().zip(tri_normals.iter()) {
        for (i, j) in [(0usize, 1usize), (1, 2), (2, 0)] {
            let (p, q) = (tri[i], tri[j]);
            let (kp, kq) = (key(p), key(q));
            if kp == kq {
                continue;
            }
            let k = if kp < kq { (kp, kq) } else { (kq, kp) };
            let e = edges.entry(k).or_insert((p, q, n, Vec3::ZERO, 0, false));
            if e.4 > 0 && e.2.dot(n) < cos_crease {
                e.5 = true;
            }
            e.3 += n;
            e.4 += 1;
        }
    }
    let mut out: Vec<FeatureEdge> = edges
        .into_values()
        .filter(|e| e.5 || e.4 != 2)
        .map(|(a, b, first, sum, _, _)| FeatureEdge {
            a,
            b,
            normal: if sum.length_squared() > 1e-8 { sum.normalize() } else { first },
        })
        .collect();
    // a stable order, so snapping does not depend on the hash map's iteration order
    out.sort_by(|x, y| {
        (x.a.x, x.a.y, x.a.z, x.b.x, x.b.y, x.b.z)
            .partial_cmp(&(y.a.x, y.a.y, y.a.z, y.b.x, y.b.y, y.b.z))
            .unwrap_or(std::cmp::Ordering::Equal)
    });
    out
}

/// Interleaved vertex buffer `[px, py, pz, nx, ny, nz]` normalized around origin with radius ~1.0,
/// plus a lightweight chunked AABB accelerator for fast ray-mesh picking of 3D annotations.
pub struct LoadedMesh {
    pub vertices: Vec<f32>,
    pub vertex_count: usize,
    pub triangles: usize,
    pub bbox_mm: [f32; 3],
    pub center_mm: Vec3,
    pub scale: f32,
    tri_verts: Vec<[Vec3; 3]>,
    tri_normals: Vec<Vec3>,
    chunks: Vec<TriChunk>,
    feature_edges: Vec<FeatureEdge>,
}

impl LoadedMesh {
    pub fn load_stl(path: &Path) -> Result<Self, String> {
        let mut file = OpenOptions::new()
            .read(true)
            .open(path)
            .map_err(|e| format!("open {}: {e}", path.display()))?;
        let stl = stl_io::read_stl(&mut file)
            .map_err(|e| format!("parse STL {}: {e}", path.display()))?;

        if stl.faces.is_empty() {
            return Err(format!("STL {} has 0 triangles", path.display()));
        }

        let mut bmin = Vec3::splat(f32::INFINITY);
        let mut bmax = Vec3::splat(f32::NEG_INFINITY);
        for v in &stl.vertices {
            let p = Vec3::new(v[0], v[1], v[2]);
            bmin = bmin.min(p);
            bmax = bmax.max(p);
        }

        let size = bmax - bmin;
        let center = 0.5 * (bmin + bmax);
        let max_extent = size.x.max(size.y).max(size.z).max(1e-3);
        let scale = 2.0 / max_extent; // fits comfortably inside [-1, 1]^3

        let triangles = stl.faces.len();
        let mut vertices = Vec::with_capacity(triangles * 3 * 6);
        let mut tri_verts = Vec::with_capacity(triangles);
        let mut tri_normals = Vec::with_capacity(triangles);

        for face in &stl.faces {
            let v0 = stl.vertices[face.vertices[0]];
            let v1 = stl.vertices[face.vertices[1]];
            let v2 = stl.vertices[face.vertices[2]];
            let p0 = (Vec3::new(v0[0], v0[1], v0[2]) - center) * scale;
            let p1 = (Vec3::new(v1[0], v1[1], v1[2]) - center) * scale;
            let p2 = (Vec3::new(v2[0], v2[1], v2[2]) - center) * scale;

            let mut n = (p1 - p0).cross(p2 - p0);
            let nlen = n.length();
            if nlen > 1e-8 {
                n /= nlen;
            } else {
                let fnv = Vec3::new(face.normal[0], face.normal[1], face.normal[2]);
                n = if fnv.length() > 1e-6 {
                    fnv.normalize()
                } else {
                    Vec3::Z
                };
            }

            tri_verts.push([p0, p1, p2]);
            tri_normals.push(n);

            for p in [p0, p1, p2] {
                vertices.extend_from_slice(&[p.x, p.y, p.z, n.x, n.y, n.z]);
            }
        }

        let mut chunks = Vec::with_capacity((triangles + CHUNK_TRIS - 1) / CHUNK_TRIS);
        let mut i = 0;
        while i < triangles {
            let end = (i + CHUNK_TRIS).min(triangles);
            let mut cmin = Vec3::splat(f32::INFINITY);
            let mut cmax = Vec3::splat(f32::NEG_INFINITY);
            for tri in &tri_verts[i..end] {
                for &p in tri {
                    cmin = cmin.min(p);
                    cmax = cmax.max(p);
                }
            }
            chunks.push(TriChunk {
                bmin: cmin,
                bmax: cmax,
                start: i,
                end,
            });
            i = end;
        }

        let feature_edges = find_feature_edges(&tri_verts, &tri_normals);

        Ok(Self {
            vertex_count: triangles * 3,
            vertices,
            triangles,
            bbox_mm: [size.x, size.y, size.z],
            center_mm: center,
            scale,
            tri_verts,
            tri_normals,
            chunks,
            feature_edges,
        })
    }

    /// Convert a normalized 3D point back into real-world STL coordinates (mm).
    pub fn to_mm(&self, norm_pt: Vec3) -> [f32; 3] {
        let p = norm_pt / self.scale + self.center_mm;
        [p.x, p.y, p.z]
    }

    /// Convert real-world STL coordinates (mm) into normalized 3D mesh space (`[-1, 1]^3`).
    pub fn from_mm(&self, pt_mm: [f32; 3]) -> Vec3 {
        (Vec3::from_array(pt_mm) - self.center_mm) * self.scale
    }

    /// Convert a length in mm into normalized mesh units.
    pub fn length_from_mm(&self, len_mm: f32) -> f32 {
        len_mm * self.scale
    }

    /// Bounding box min/max in real-world STL mm.
    pub fn bbox_bounds_mm(&self) -> ([f32; 3], [f32; 3]) {
        let half = Vec3::from_array(self.bbox_mm) * 0.5;
        let lo = self.center_mm - half;
        let hi = self.center_mm + half;
        (lo.to_array(), hi.to_array())
    }

    /// The mesh's sharp edges (creases and open edges), in normalized coordinates.
    pub fn feature_edges(&self) -> &[FeatureEdge] {
        &self.feature_edges
    }

    /// Minimum normalized Z coordinate of the mesh (for print-bed / overhang shading).
    pub fn min_norm_z(&self) -> f32 {
        self.chunks
            .iter()
            .map(|c| c.bmin.z)
            .fold(f32::INFINITY, f32::min)
    }

    /// Find the normal of the triangle closest to `norm_pt` (used when AI places a circle without an explicit normal).
    pub fn nearest_surface_normal(&self, norm_pt: Vec3) -> Vec3 {
        let mut best_d2 = f32::INFINITY;
        let mut best_n = Vec3::Z;
        for (tri, &n) in self.tri_verts.iter().zip(self.tri_normals.iter()) {
            let centroid = (tri[0] + tri[1] + tri[2]) / 3.0;
            let d2 = centroid.distance_squared(norm_pt);
            if d2 < best_d2 {
                best_d2 = d2;
                best_n = n;
            }
        }
        best_n.normalize_or_zero()
    }

    /// Raycast against the normalized mesh. Returns `(hit_point, outward_normal, ray_t)` for the closest hit.
    pub fn raycast(&self, origin: Vec3, dir: Vec3) -> Option<(Vec3, Vec3, f32)> {
        let inv_dir = Vec3::new(
            if dir.x.abs() > 1e-9 { 1.0 / dir.x } else { f32::INFINITY },
            if dir.y.abs() > 1e-9 { 1.0 / dir.y } else { f32::INFINITY },
            if dir.z.abs() > 1e-9 { 1.0 / dir.z } else { f32::INFINITY },
        );

        let mut best_t = f32::INFINITY;
        let mut best_normal = Vec3::Z;

        for ch in &self.chunks {
            if !ray_hits_aabb(origin, inv_dir, ch.bmin, ch.bmax, best_t) {
                continue;
            }
            for idx in ch.start..ch.end {
                let [v0, v1, v2] = self.tri_verts[idx];
                if let Some(t) = ray_triangle(origin, dir, v0, v1, v2) {
                    if t > 1e-4 && t < best_t {
                        best_t = t;
                        let mut n = self.tri_normals[idx];
                        if n.dot(dir) > 0.0 {
                            n = -n;
                        }
                        best_normal = n;
                    }
                }
            }
        }

        if best_t.is_finite() {
            Some((origin + dir * best_t, best_normal, best_t))
        } else {
            None
        }
    }

    /// Check if `point` is occluded from `origin` along `dir` (another mesh surface is strictly in front of it).
    pub fn is_occluded(&self, origin: Vec3, target_point: Vec3) -> bool {
        let delta = target_point - origin;
        let dist = delta.length();
        if dist < 1e-4 {
            return false;
        }
        let dir = delta / dist;
        if let Some((_, _, hit_t)) = self.raycast(origin, dir) {
            hit_t + 0.022 < dist
        } else {
            false
        }
    }
}

fn ray_hits_aabb(origin: Vec3, inv_dir: Vec3, bmin: Vec3, bmax: Vec3, max_t: f32) -> bool {
    let t1 = (bmin.x - origin.x) * inv_dir.x;
    let t2 = (bmax.x - origin.x) * inv_dir.x;
    let mut tmin = t1.min(t2);
    let mut tmax = t1.max(t2);

    let t3 = (bmin.y - origin.y) * inv_dir.y;
    let t4 = (bmax.y - origin.y) * inv_dir.y;
    tmin = tmin.max(t3.min(t4));
    tmax = tmax.min(t3.max(t4));

    let t5 = (bmin.z - origin.z) * inv_dir.z;
    let t6 = (bmax.z - origin.z) * inv_dir.z;
    tmin = tmin.max(t5.min(t6));
    tmax = tmax.min(t5.max(t6));

    tmax >= tmin.max(0.0) && tmin <= max_t
}

/// Möller–Trumbore ray-triangle intersection (double-sided).
fn ray_triangle(origin: Vec3, dir: Vec3, v0: Vec3, v1: Vec3, v2: Vec3) -> Option<f32> {
    let e1 = v1 - v0;
    let e2 = v2 - v0;
    let h = dir.cross(e2);
    let a = e1.dot(h);
    if a.abs() < 1e-7 {
        return None;
    }
    let f = 1.0 / a;
    let s = origin - v0;
    let u = f * s.dot(h);
    if !(0.0..=1.0).contains(&u) {
        return None;
    }
    let q = s.cross(e1);
    let v = f * dir.dot(q);
    if v < 0.0 || u + v > 1.0 {
        return None;
    }
    let t = f * e2.dot(q);
    if t > 1e-4 {
        Some(t)
    } else {
        None
    }
}

#[cfg(test)]
impl LoadedMesh {
    /// Construct a small unit cube mesh in memory for unit tests.
    pub fn unit_cube_for_test() -> Self {
        let mut tri_verts = Vec::new();
        let mut tri_normals = Vec::new();
        let faces = [
            // +Z top
            (Vec3::new(-0.5, -0.5, 0.5), Vec3::new(0.5, -0.5, 0.5), Vec3::new(0.5, 0.5, 0.5), Vec3::new(-0.5, 0.5, 0.5), Vec3::Z),
            // -Z bottom
            (Vec3::new(-0.5, 0.5, -0.5), Vec3::new(0.5, 0.5, -0.5), Vec3::new(0.5, -0.5, -0.5), Vec3::new(-0.5, -0.5, -0.5), Vec3::NEG_Z),
            // -Y front
            (Vec3::new(-0.5, -0.5, -0.5), Vec3::new(0.5, -0.5, -0.5), Vec3::new(0.5, -0.5, 0.5), Vec3::new(-0.5, -0.5, 0.5), Vec3::NEG_Y),
            // +Y back
            (Vec3::new(0.5, 0.5, -0.5), Vec3::new(-0.5, 0.5, -0.5), Vec3::new(-0.5, 0.5, 0.5), Vec3::new(0.5, 0.5, 0.5), Vec3::Y),
            // +X right
            (Vec3::new(0.5, -0.5, -0.5), Vec3::new(0.5, 0.5, -0.5), Vec3::new(0.5, 0.5, 0.5), Vec3::new(0.5, -0.5, 0.5), Vec3::X),
            // -X left
            (Vec3::new(-0.5, 0.5, -0.5), Vec3::new(-0.5, -0.5, -0.5), Vec3::new(-0.5, -0.5, 0.5), Vec3::new(-0.5, 0.5, 0.5), Vec3::NEG_X),
        ];
        for (a, b, c, d, n) in faces {
            tri_verts.push([a, b, c]);
            tri_normals.push(n);
            tri_verts.push([a, c, d]);
            tri_normals.push(n);
        }
        let triangles = tri_verts.len();
        let chunks = vec![TriChunk {
            bmin: Vec3::splat(-0.5),
            bmax: Vec3::splat(0.5),
            start: 0,
            end: triangles,
        }];
        let feature_edges = find_feature_edges(&tri_verts, &tri_normals);
        Self {
            vertices: Vec::new(),
            vertex_count: triangles * 3,
            triangles,
            bbox_mm: [20.0, 20.0, 20.0],
            center_mm: Vec3::ZERO,
            scale: 0.05,
            tri_verts,
            tri_normals,
            chunks,
            feature_edges,
        }
    }
}
