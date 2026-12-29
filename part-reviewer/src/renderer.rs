use crate::manifest::CameraState;
use crate::markup::{composite_overlays, Annotation, CameraProjection, Measurement3D};
use crate::mesh::LoadedMesh;
use glam::Mat4;
use glow::HasContext;
use std::path::PathBuf;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SliceAxis {
    None,
    X,
    Y,
    Z,
}

#[derive(Debug, Clone)]
pub struct RenderOptions {
    pub camera: CameraState,
    pub wireframe: bool,
    pub show_grid: bool,
    pub show_overhangs: bool,
    pub show_ghost_prev: bool,
    pub min_norm_z: f32,
    pub bed_eps_norm: f32,
    pub ghost_model: Mat4,
    pub slice_axis: SliceAxis,
    pub slice_pos: f32,
    pub slice_flip: bool,
    pub part_color: [f32; 3],
}

pub struct CaptureRequest {
    pub path: PathBuf,
    pub annotations: Vec<Annotation>,
    pub measurements: Vec<Measurement3D>,
    /// Leave resolved marks out of the burned-in overlay (they keep their badge numbers).
    pub hide_resolved: bool,
}

pub struct GlRenderer {
    program: glow::Program,
    line_program: glow::Program,
    vao: glow::VertexArray,
    vbo: glow::Buffer,
    vertex_count: i32,
    ghost_vao: glow::VertexArray,
    ghost_vbo: glow::Buffer,
    ghost_vertex_count: i32,
    grid_vao: glow::VertexArray,
    grid_vbo: glow::Buffer,
    grid_vertex_count: i32,
    pub pending_capture: Option<CaptureRequest>,
    pub last_capture_result: Option<Result<PathBuf, String>>,
}

const MESH_VERT: &str = r#"#version 330 core
layout (location = 0) in vec3 a_pos;
layout (location = 1) in vec3 a_normal;

uniform mat4 u_mvp;
uniform mat4 u_model;

out vec3 v_pos;
out vec3 v_normal;

void main() {
    vec4 wp = u_model * vec4(a_pos, 1.0);
    v_pos = wp.xyz;
    v_normal = mat3(u_model) * a_normal;
    gl_Position = u_mvp * vec4(a_pos, 1.0);
}
"#;

const MESH_FRAG: &str = r#"#version 330 core
in vec3 v_pos;
in vec3 v_normal;

uniform vec3 u_view_pos;
uniform vec3 u_color;
uniform int u_wireframe;
uniform int u_overhangs;
uniform int u_ghost_mode;
uniform float u_min_z;
uniform float u_bed_eps;
uniform int u_slice_axis;
uniform float u_slice_pos;
uniform float u_slice_sign;

out vec4 frag_color;

void main() {
    if (u_slice_axis == 1 && (v_pos.x - u_slice_pos) * u_slice_sign > 0.0) discard;
    if (u_slice_axis == 2 && (v_pos.y - u_slice_pos) * u_slice_sign > 0.0) discard;
    if (u_slice_axis == 3 && (v_pos.z - u_slice_pos) * u_slice_sign > 0.0) discard;

    if (u_ghost_mode == 1) {
        if (u_wireframe == 1) {
            frag_color = vec4(1.0, 0.52, 0.14, 0.55);
        } else {
            vec3 gn = normalize(v_normal);
            if (!gl_FrontFacing) gn = -gn;
            float l = 0.45 + 0.55 * max(dot(gn, normalize(vec3(0.6, -0.7, 0.8))), 0.0);
            frag_color = vec4(vec3(1.0, 0.46, 0.12) * l, 0.30);
        }
        return;
    }

    if (u_wireframe == 1) {
        frag_color = vec4(0.08, 0.10, 0.14, 0.55);
        return;
    }

    vec3 n = normalize(v_normal);
    bool back = !gl_FrontFacing;
    if (back) {
        n = -n;
    }

    vec3 view_dir = normalize(u_view_pos - v_pos);
    vec3 l1 = normalize(vec3(0.65, -0.70, 0.90));
    vec3 l2 = normalize(vec3(-0.80, 0.45, 0.35));
    vec3 l3 = normalize(vec3(0.05, 0.55, -0.80));

    float diff1 = max(dot(n, l1), 0.0);
    float diff2 = max(dot(n, l2), 0.0);
    float diff3 = max(dot(n, l3), 0.0);

    vec3 half1 = normalize(l1 + view_dir);
    float spec = pow(max(dot(n, half1), 0.0), 42.0) * 0.28;

    float hemi = 0.5 * (n.z + 1.0);
    vec3 ambient = mix(vec3(0.14, 0.16, 0.20), vec3(0.32, 0.35, 0.40), hemi);

    vec3 base = back ? vec3(0.86, 0.44, 0.28) : u_color;

    // 45-deg overhang & Z=0 print-bed footprint heatmap
    if (u_overhangs == 1 && !back) {
        if (v_pos.z <= u_min_z + u_bed_eps && n.z < -0.92) {
            // Flat bottom face resting on the print bed
            base = vec3(0.18, 0.72, 0.58);
        } else if (n.z < -0.866) {
            // Steep overhang > 60 deg from vertical (needs support!)
            base = vec3(0.95, 0.18, 0.18);
        } else if (n.z < -0.7071) {
            // Overhang 45..60 deg from vertical (caution)
            float t = clamp((-n.z - 0.7071) / (0.866 - 0.7071), 0.0, 1.0);
            base = mix(vec3(0.98, 0.62, 0.14), vec3(0.95, 0.24, 0.16), t);
        }
    }

    vec3 col = base * (ambient + 0.68 * diff1 + 0.30 * diff2 + 0.18 * diff3) + vec3(spec);
    frag_color = vec4(col, 1.0);
}
"#;

const LINE_VERT: &str = r#"#version 330 core
layout (location = 0) in vec3 a_pos;
layout (location = 1) in vec3 a_col;

uniform mat4 u_mvp;
out vec3 v_col;

void main() {
    v_col = a_col;
    gl_Position = u_mvp * vec4(a_pos, 1.0);
}
"#;

const LINE_FRAG: &str = r#"#version 330 core
in vec3 v_col;
out vec4 frag_color;

void main() {
    frag_color = vec4(v_col, 1.0);
}
"#;

unsafe fn compile_program(
    gl: &glow::Context,
    vert: &str,
    frag: &str,
) -> Result<glow::Program, String> {
    let program = gl.create_program().map_err(|e| e.to_string())?;
    let vs = gl.create_shader(glow::VERTEX_SHADER).map_err(|e| e.to_string())?;
    gl.shader_source(vs, vert);
    gl.compile_shader(vs);
    if !gl.get_shader_compile_status(vs) {
        return Err(format!("vertex shader: {}", gl.get_shader_info_log(vs)));
    }
    let fs = gl.create_shader(glow::FRAGMENT_SHADER).map_err(|e| e.to_string())?;
    gl.shader_source(fs, frag);
    gl.compile_shader(fs);
    if !gl.get_shader_compile_status(fs) {
        return Err(format!("fragment shader: {}", gl.get_shader_info_log(fs)));
    }
    gl.attach_shader(program, vs);
    gl.attach_shader(program, fs);
    gl.link_program(program);
    if !gl.get_program_link_status(program) {
        return Err(format!("link program: {}", gl.get_program_info_log(program)));
    }
    gl.detach_shader(program, vs);
    gl.detach_shader(program, fs);
    gl.delete_shader(vs);
    gl.delete_shader(fs);
    Ok(program)
}

fn build_grid_and_axes() -> Vec<f32> {
    let mut v = Vec::new();
    let z = -1.02_f32;
    let grid_col = [0.24_f32, 0.27, 0.32];
    let major_col = [0.33_f32, 0.37, 0.44];
    for i in -6..=6 {
        let f = i as f32 * 0.25;
        let c = if i % 2 == 0 { major_col } else { grid_col };
        v.extend_from_slice(&[f, -1.5, z, c[0], c[1], c[2], f, 1.5, z, c[0], c[1], c[2]]);
        v.extend_from_slice(&[-1.5, f, z, c[0], c[1], c[2], 1.5, f, z, c[0], c[1], c[2]]);
    }
    let o = [-1.35_f32, -1.35, z];
    let len = 0.45_f32;
    v.extend_from_slice(&[o[0], o[1], o[2], 0.95, 0.28, 0.28, o[0] + len, o[1], o[2], 0.95, 0.28, 0.28]);
    v.extend_from_slice(&[o[0], o[1], o[2], 0.28, 0.88, 0.38, o[0], o[1] + len, o[2], 0.28, 0.88, 0.38]);
    v.extend_from_slice(&[o[0], o[1], o[2], 0.30, 0.62, 0.98, o[0], o[1], o[2] + len, 0.30, 0.62, 0.98]);
    v
}

unsafe fn create_mesh_vao(gl: &glow::Context) -> Result<(glow::VertexArray, glow::Buffer), String> {
    let vao = gl.create_vertex_array().map_err(|e| e.to_string())?;
    let vbo = gl.create_buffer().map_err(|e| e.to_string())?;
    gl.bind_vertex_array(Some(vao));
    gl.bind_buffer(glow::ARRAY_BUFFER, Some(vbo));
    let stride = 6 * std::mem::size_of::<f32>() as i32;
    gl.enable_vertex_attrib_array(0);
    gl.vertex_attrib_pointer_f32(0, 3, glow::FLOAT, false, stride, 0);
    gl.enable_vertex_attrib_array(1);
    gl.vertex_attrib_pointer_f32(1, 3, glow::FLOAT, false, stride, 3 * 4);
    gl.bind_vertex_array(None);
    Ok((vao, vbo))
}

impl GlRenderer {
    pub fn new(gl: &glow::Context) -> Result<Self, String> {
        unsafe {
            let program = compile_program(gl, MESH_VERT, MESH_FRAG)?;
            let line_program = compile_program(gl, LINE_VERT, LINE_FRAG)?;

            let (vao, vbo) = create_mesh_vao(gl)?;
            let (ghost_vao, ghost_vbo) = create_mesh_vao(gl)?;

            let grid_data = build_grid_and_axes();
            let (grid_vao, grid_vbo) = create_mesh_vao(gl)?;
            gl.bind_buffer(glow::ARRAY_BUFFER, Some(grid_vbo));
            gl.buffer_data_u8_slice(
                glow::ARRAY_BUFFER,
                bytemuck_slice(&grid_data),
                glow::STATIC_DRAW,
            );
            gl.bind_buffer(glow::ARRAY_BUFFER, None);

            Ok(Self {
                program,
                line_program,
                vao,
                vbo,
                vertex_count: 0,
                ghost_vao,
                ghost_vbo,
                ghost_vertex_count: 0,
                grid_vao,
                grid_vbo,
                grid_vertex_count: (grid_data.len() / 6) as i32,
                pending_capture: None,
                last_capture_result: None,
            })
        }
    }

    pub fn upload_mesh(&mut self, gl: &glow::Context, mesh: &LoadedMesh) {
        unsafe {
            gl.bind_buffer(glow::ARRAY_BUFFER, Some(self.vbo));
            gl.buffer_data_u8_slice(
                glow::ARRAY_BUFFER,
                bytemuck_slice(&mesh.vertices),
                glow::STATIC_DRAW,
            );
            gl.bind_buffer(glow::ARRAY_BUFFER, None);
        }
        self.vertex_count = mesh.vertex_count as i32;
    }

    pub fn upload_ghost_mesh(&mut self, gl: &glow::Context, mesh: Option<&LoadedMesh>) {
        if let Some(m) = mesh {
            unsafe {
                gl.bind_buffer(glow::ARRAY_BUFFER, Some(self.ghost_vbo));
                gl.buffer_data_u8_slice(
                    glow::ARRAY_BUFFER,
                    bytemuck_slice(&m.vertices),
                    glow::STATIC_DRAW,
                );
                gl.bind_buffer(glow::ARRAY_BUFFER, None);
            }
            self.ghost_vertex_count = m.vertex_count as i32;
        } else {
            self.ghost_vertex_count = 0;
        }
    }

    pub fn paint(&mut self, gl: &glow::Context, viewport_px: [i32; 4], opts: &RenderOptions) {
        let [vx, vy, vw, vh] = viewport_px;
        if vw <= 2 || vh <= 2 {
            return;
        }
        let aspect = vw as f32 / vh as f32;
        let cam_proj = CameraProjection::from_camera(opts.camera, aspect);
        let eye = cam_proj.eye;
        let model = Mat4::IDENTITY;
        let mvp = cam_proj.vp * model;

        unsafe {
            gl.enable(glow::SCISSOR_TEST);
            gl.scissor(vx, vy, vw, vh);
            gl.viewport(vx, vy, vw, vh);
            gl.clear_color(0.11, 0.13, 0.16, 1.0);
            gl.clear(glow::COLOR_BUFFER_BIT | glow::DEPTH_BUFFER_BIT);
            gl.enable(glow::DEPTH_TEST);
            gl.depth_func(glow::LESS);
            gl.disable(glow::CULL_FACE);

            if opts.show_grid {
                gl.use_program(Some(self.line_program));
                let loc = gl.get_uniform_location(self.line_program, "u_mvp");
                gl.uniform_matrix_4_f32_slice(loc.as_ref(), false, &mvp.to_cols_array());
                gl.bind_vertex_array(Some(self.grid_vao));
                gl.draw_arrays(glow::LINES, 0, self.grid_vertex_count);
                gl.bind_vertex_array(None);
            }

            if self.vertex_count > 0 {
                gl.use_program(Some(self.program));
                let loc_mvp = gl.get_uniform_location(self.program, "u_mvp");
                let loc_model = gl.get_uniform_location(self.program, "u_model");
                let loc_view = gl.get_uniform_location(self.program, "u_view_pos");
                let loc_col = gl.get_uniform_location(self.program, "u_color");
                let loc_wire = gl.get_uniform_location(self.program, "u_wireframe");
                let loc_ov = gl.get_uniform_location(self.program, "u_overhangs");
                let loc_ghost = gl.get_uniform_location(self.program, "u_ghost_mode");
                let loc_minz = gl.get_uniform_location(self.program, "u_min_z");
                let loc_bed = gl.get_uniform_location(self.program, "u_bed_eps");
                let loc_sa = gl.get_uniform_location(self.program, "u_slice_axis");
                let loc_sp = gl.get_uniform_location(self.program, "u_slice_pos");
                let loc_ss = gl.get_uniform_location(self.program, "u_slice_sign");

                gl.uniform_matrix_4_f32_slice(loc_mvp.as_ref(), false, &mvp.to_cols_array());
                gl.uniform_matrix_4_f32_slice(loc_model.as_ref(), false, &model.to_cols_array());
                gl.uniform_3_f32(loc_view.as_ref(), eye.x, eye.y, eye.z);
                gl.uniform_3_f32(
                    loc_col.as_ref(),
                    opts.part_color[0],
                    opts.part_color[1],
                    opts.part_color[2],
                );
                let sa = match opts.slice_axis {
                    SliceAxis::None => 0,
                    SliceAxis::X => 1,
                    SliceAxis::Y => 2,
                    SliceAxis::Z => 3,
                };
                gl.uniform_1_i32(loc_sa.as_ref(), sa);
                gl.uniform_1_f32(loc_sp.as_ref(), opts.slice_pos);
                gl.uniform_1_f32(loc_ss.as_ref(), if opts.slice_flip { -1.0 } else { 1.0 });
                gl.uniform_1_i32(loc_ov.as_ref(), if opts.show_overhangs { 1 } else { 0 });
                gl.uniform_1_f32(loc_minz.as_ref(), opts.min_norm_z);
                gl.uniform_1_f32(loc_bed.as_ref(), opts.bed_eps_norm);
                gl.uniform_1_i32(loc_ghost.as_ref(), 0);

                gl.bind_vertex_array(Some(self.vao));
                gl.uniform_1_i32(loc_wire.as_ref(), 0);
                gl.polygon_mode(glow::FRONT_AND_BACK, glow::FILL);
                gl.draw_arrays(glow::TRIANGLES, 0, self.vertex_count);

                if opts.wireframe {
                    gl.enable(glow::POLYGON_OFFSET_LINE);
                    gl.polygon_offset(-1.0, -1.0);
                    gl.polygon_mode(glow::FRONT_AND_BACK, glow::LINE);
                    gl.uniform_1_i32(loc_wire.as_ref(), 1);
                    gl.draw_arrays(glow::TRIANGLES, 0, self.vertex_count);
                    gl.polygon_mode(glow::FRONT_AND_BACK, glow::FILL);
                    gl.disable(glow::POLYGON_OFFSET_LINE);
                }
                gl.bind_vertex_array(None);

                // Before/After Ghost Diff overlay (previous STL aligned in real millimeters!)
                if opts.show_ghost_prev && self.ghost_vertex_count > 0 {
                    let ghost_mvp = cam_proj.vp * opts.ghost_model;
                    gl.uniform_matrix_4_f32_slice(loc_mvp.as_ref(), false, &ghost_mvp.to_cols_array());
                    gl.uniform_matrix_4_f32_slice(loc_model.as_ref(), false, &opts.ghost_model.to_cols_array());
                    gl.uniform_1_i32(loc_ghost.as_ref(), 1);

                    gl.enable(glow::BLEND);
                    gl.blend_func(glow::SRC_ALPHA, glow::ONE_MINUS_SRC_ALPHA);
                    gl.depth_mask(false);
                    gl.bind_vertex_array(Some(self.ghost_vao));

                    gl.uniform_1_i32(loc_wire.as_ref(), 0);
                    gl.polygon_mode(glow::FRONT_AND_BACK, glow::FILL);
                    gl.draw_arrays(glow::TRIANGLES, 0, self.ghost_vertex_count);

                    gl.enable(glow::POLYGON_OFFSET_LINE);
                    gl.polygon_offset(-1.5, -1.5);
                    gl.uniform_1_i32(loc_wire.as_ref(), 1);
                    gl.polygon_mode(glow::FRONT_AND_BACK, glow::LINE);
                    gl.draw_arrays(glow::TRIANGLES, 0, self.ghost_vertex_count);
                    gl.polygon_mode(glow::FRONT_AND_BACK, glow::FILL);
                    gl.disable(glow::POLYGON_OFFSET_LINE);

                    gl.bind_vertex_array(None);
                    gl.depth_mask(true);
                    gl.disable(glow::BLEND);
                }
            }

            if let Some(req) = self.pending_capture.take() {
                let res = capture_viewport_png(
                    gl,
                    vx,
                    vy,
                    vw,
                    vh,
                    &req.path,
                    &req.annotations,
                    &req.measurements,
                    &cam_proj,
                    req.hide_resolved,
                );
                self.last_capture_result = Some(res);
            }

            gl.disable(glow::DEPTH_TEST);
            gl.disable(glow::SCISSOR_TEST);
        }
    }

    pub fn destroy(&self, gl: &glow::Context) {
        unsafe {
            gl.delete_program(self.program);
            gl.delete_program(self.line_program);
            gl.delete_vertex_array(self.vao);
            gl.delete_buffer(self.vbo);
            gl.delete_vertex_array(self.ghost_vao);
            gl.delete_buffer(self.ghost_vbo);
            gl.delete_vertex_array(self.grid_vao);
            gl.delete_buffer(self.grid_vbo);
        }
    }
}

unsafe fn capture_viewport_png(
    gl: &glow::Context,
    vx: i32,
    vy: i32,
    vw: i32,
    vh: i32,
    path: &PathBuf,
    annotations: &[Annotation],
    measurements: &[Measurement3D],
    cam_proj: &CameraProjection,
    hide_resolved: bool,
) -> Result<PathBuf, String> {
    let w = vw as usize;
    let h = vh as usize;
    let mut pixels = vec![0u8; w * h * 4];
    gl.pixel_store_i32(glow::PACK_ALIGNMENT, 1);
    gl.read_pixels(
        vx,
        vy,
        vw,
        vh,
        glow::RGBA,
        glow::UNSIGNED_BYTE,
        glow::PixelPackData::Slice(Some(&mut pixels)),
    );
    let row_bytes = w * 4;
    let mut flipped = vec![0u8; w * h * 4];
    for y in 0..h {
        let src = (h - 1 - y) * row_bytes;
        let dst = y * row_bytes;
        flipped[dst..dst + row_bytes].copy_from_slice(&pixels[src..src + row_bytes]);
    }
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }
    let mut img = image::RgbaImage::from_raw(vw as u32, vh as u32, flipped)
        .ok_or_else(|| "failed to build RGBA image".to_string())?;
    composite_overlays(&mut img, annotations, measurements, cam_proj, hide_resolved);
    img.save(path).map_err(|e| format!("save PNG: {e}"))?;
    Ok(path.clone())
}

fn bytemuck_slice(data: &[f32]) -> &[u8] {
    unsafe {
        std::slice::from_raw_parts(
            data.as_ptr() as *const u8,
            std::mem::size_of_val(data),
        )
    }
}
