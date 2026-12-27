use glam::Vec3;
use std::fs::OpenOptions;
use std::path::Path;

/// Interleaved vertex buffer `[px, py, pz, nx, ny, nz]` normalized around origin with radius ~1.0.
pub struct LoadedMesh {
    pub vertices: Vec<f32>,
    pub vertex_count: usize,
    pub triangles: usize,
    pub bbox_mm: [f32; 3],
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

            for p in [p0, p1, p2] {
                vertices.extend_from_slice(&[p.x, p.y, p.z, n.x, n.y, n.z]);
            }
        }

        Ok(Self {
            vertex_count: triangles * 3,
            vertices,
            triangles,
            bbox_mm: [size.x, size.y, size.z],
        })
    }
}
