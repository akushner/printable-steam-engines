use crate::ipc::{self, IpcRequest};
use crate::headless::{fixes_json, open_model, refresh_bbox_from_stl};
use crate::manifest::{
    resolve_model_dirs, AgendaItem, CameraState, FocusCommand, ReviewManifest, ReviewStatus,
};
use chrono::Utc;
use serde_json::{json, Value};
use std::io::{self, BufRead, Write};
use std::path::{Path, PathBuf};

/// JSON-RPC 2.0 MCP server over stdio bridging AI agents to both the persistent review manifest
/// and the live interactive part-reviewer GUI (camera, slice plane, 3D annotations, 3D ruler,
/// walkthrough agenda, and live viewport screenshot capture).
pub fn run_mcp_server(default_dir: Option<PathBuf>) -> Result<(), String> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let req: Value = match serde_json::from_str(trimmed) {
            Ok(v) => v,
            Err(e) => {
                let err = json!({
                    "jsonrpc": "2.0",
                    "id": null,
                    "error": { "code": -32700, "message": format!("parse error: {e}") }
                });
                let _ = writeln!(out, "{err}");
                let _ = out.flush();
                continue;
            }
        };

        let id = req.get("id").cloned();
        let method = req.get("method").and_then(|v| v.as_str()).unwrap_or("");
        let params = req.get("params").cloned().unwrap_or(Value::Null);

        if id.is_none() {
            continue;
        }
        let id = id.unwrap();

        let response = match method {
            "initialize" => json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": { "tools": {} },
                    "serverInfo": { "name": "part-reviewer", "version": env!("CARGO_PKG_VERSION") }
                }
            }),
            "ping" => json!({ "jsonrpc": "2.0", "id": id, "result": {} }),
            "tools/list" => json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": { "tools": tool_definitions() }
            }),
            "tools/call" => {
                let name = params.get("name").and_then(|v| v.as_str()).unwrap_or("");
                let args = params.get("arguments").cloned().unwrap_or_else(|| json!({}));
                match handle_tool(name, &args, default_dir.as_deref()) {
                    Ok(val) => json!({
                        "jsonrpc": "2.0",
                        "id": id,
                        "result": {
                            "content": [{ "type": "text", "text": serde_json::to_string_pretty(&val).unwrap_or_default() }]
                        }
                    }),
                    Err(msg) => json!({
                        "jsonrpc": "2.0",
                        "id": id,
                        "result": {
                            "isError": true,
                            "content": [{ "type": "text", "text": msg }]
                        }
                    }),
                }
            }
            _ => json!({
                "jsonrpc": "2.0",
                "id": id,
                "error": { "code": -32601, "message": format!("unknown method: {method}") }
            }),
        };

        let _ = writeln!(out, "{response}");
        let _ = out.flush();
    }
    Ok(())
}

fn tool_definitions() -> Value {
    json!([
        {
            "name": "list_parts",
            "description": "List all STL parts in a model folder with their current review status, dimensions, and comment counts.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" }
                }
            }
        },
        {
            "name": "get_review_manifest",
            "description": "Return the full structured review manifest (statuses, critique notes, camera bookmarks, 3D annotations, rulers, walkthrough agenda).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "only_needs_fix": { "type": "boolean" }
                }
            }
        },
        {
            "name": "get_part_notes",
            "description": "Get detailed review notes, camera bookmarks, screenshots, and agent replies for one part.",
            "inputSchema": {
                "type": "object",
                "required": ["part_name"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" }
                }
            }
        },
        {
            "name": "add_agent_reply",
            "description": "Attach an AI agent engineering reply / fix plan onto a part in review-manifest.json. Optionally replace the part critique `notes` and set its review `status` (pending|approved|needs_fix|skipped) in the same save, so a fixed part can be handed back for re-review. `author` defaults to \"Agent\". A running GUI reloads the manifest by itself.",
            "inputSchema": {
                "type": "object",
                "required": ["part_name", "message"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" },
                    "message": { "type": "string" },
                    "author": { "type": "string" },
                    "notes": { "type": "string" },
                    "status": { "type": "string", "enum": ["pending", "approved", "needs_fix", "skipped"] }
                }
            }
        },
        {
            "name": "list_open_fixes",
            "description": "List saved review marks for fix extraction, one entry per mark id (a mark saved in several views is listed once, with every view in `views`): persistent id, author, color, shape, the reviewer's note, resolved state, and the drawn shape in real STL mm (`geometry_mm`: circle centre/radius/normal, arrow tail `from` and tip `to`, highlight extent and a short path) and in part-local mm relative to the STL bbox min (`geometry_rel_bbox_min_mm`). Defaults to unresolved marks only; this is the headless way to get a user's review marks with no GUI running (same as `part-reviewer fixes <dir> --json`).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" },
                    "author": { "type": "string" },
                    "only_unresolved": { "type": "boolean" }
                }
            }
        },
        {
            "name": "update_saved_annotation",
            "description": "Update a saved bookmark annotation by persistent id directly in review-manifest.json, with no GUI needed (a running GUI reloads the file by itself). Use it to close marks from list_open_fixes after a fix is built: set `resolved: true` and say how it was fixed in `resolution`, which is kept apart from the reviewer's own `note`. `note` and `color` overwrite the mark's own note and color.",
            "inputSchema": {
                "type": "object",
                "required": ["id"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "id": { "type": "integer" },
                    "note": { "type": "string" },
                    "color": { "type": "string" },
                    "resolved": { "type": "boolean" },
                    "resolution": { "type": "string" }
                }
            }
        },
        {
            "name": "get_live_state",
            "description": "Query the live running part-reviewer GUI for the active part, bbox_mm, camera, slice plane, display modes, active 3D annotations (including any marks the user drew or moved!), active 3D rulers, and agenda state.",
            "inputSchema": {
                "type": "object",
                "properties": { "model_dir": { "type": "string" } }
            }
        },
        {
            "name": "focus_part",
            "description": "Switch the running GUI to a specific part and optional view preset (iso, top, bottom/underside, front, back/rear, left, right).",
            "inputSchema": {
                "type": "object",
                "required": ["part_name"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" },
                    "preset": { "type": "string" },
                    "ortho": { "type": "boolean" },
                    "instant": { "type": "boolean" }
                }
            }
        },
        {
            "name": "set_camera",
            "description": "Smoothly animate the live GUI camera to a preset, exact yaw/pitch/distance/pan, or focus on a 3D point in STL millimeters (look_at_mm).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "preset": { "type": "string" },
                    "yaw": { "type": "number" },
                    "pitch": { "type": "number" },
                    "distance": { "type": "number" },
                    "pan": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "ortho": { "type": "boolean" },
                    "look_at_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "normal_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "instant": { "type": "boolean" }
                }
            }
        },
        {
            "name": "set_slice",
            "description": "Control the live cross-section slice plane (axis: off|x|y|z; midpoint: true, pos in [-1..1], or pos_mm in real STL mm; flip: bool).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "axis": { "type": "string", "enum": ["off", "x", "y", "z"] },
                    "pos": { "type": "number" },
                    "pos_mm": { "type": "number" },
                    "midpoint": { "type": "boolean" },
                    "flip": { "type": "boolean" }
                }
            }
        },
        {
            "name": "set_display",
            "description": "Toggle live display modes in the GUI (wireframe, grid, ortho, overhangs 45-deg heatmap, ghost_prev before/after diff, hide_resolved to leave resolved marks out of the view and of captured screenshots).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "wireframe": { "type": "boolean" },
                    "grid": { "type": "boolean" },
                    "ortho": { "type": "boolean" },
                    "overhangs": { "type": "boolean" },
                    "ghost_prev": { "type": "boolean" },
                    "hide_resolved": { "type": "boolean" }
                }
            }
        },
        {
            "name": "add_annotation",
            "description": "Place a 3D surface-anchored annotation (circle or arrow) onto the active part in real STL millimeters so it appears live on the user's screen and can be moved by the user.",
            "inputSchema": {
                "type": "object",
                "required": ["shape"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "shape": { "type": "string", "enum": ["circle", "arrow"] },
                    "color": { "type": "string", "enum": ["red", "green", "blue", "yellow", "orange", "magenta"] },
                    "center_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "radius_mm": { "type": "number" },
                    "normal_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "from_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "to_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "note": { "type": "string" }
                }
            }
        },
        {
            "name": "update_annotation",
            "description": "Update a live GUI active annotation's note, color, or resolved status by id (requires the running GUI and the mark loaded in its viewport; for saved bookmark marks with no GUI, use update_saved_annotation).",
            "inputSchema": {
                "type": "object",
                "required": ["id"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "id": { "type": "integer" },
                    "note": { "type": "string" },
                    "color": { "type": "string" },
                    "resolved": { "type": "boolean" }
                }
            }
        },
        {
            "name": "delete_annotation",
            "description": "Remove an active annotation by id.",
            "inputSchema": {
                "type": "object",
                "required": ["id"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "id": { "type": "integer" }
                }
            }
        },
        {
            "name": "add_measurement",
            "description": "Add a 3D point-to-point ruler between two STL millimeter coordinates (displays both mm and decimal inches).",
            "inputSchema": {
                "type": "object",
                "required": ["from_mm", "to_mm"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "from_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "to_mm": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
                    "label": { "type": "string" },
                    "color": { "type": "string" }
                }
            }
        },
        {
            "name": "set_agenda",
            "description": "Load a structured walkthrough agenda into the live GUI so the AI and user can step through parts, views, sections, and talking points together.",
            "inputSchema": {
                "type": "object",
                "required": ["items"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "items": { "type": "array", "items": { "type": "object" } },
                    "goto": { "type": "integer" }
                }
            }
        },
        {
            "name": "goto_agenda",
            "description": "Jump the live GUI to a specific 0-based agenda step (applying its part, camera, slice plane, annotations, and rulers).",
            "inputSchema": {
                "type": "object",
                "required": ["index"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "index": { "type": "integer" }
                }
            }
        },
        {
            "name": "show_saved_view",
            "description": "Show a saved view of a part in the live GUI: its camera, marks and rulers, as clicking it in Saved Views does (by 0-based index or label; the last saved view when neither is given). A view saved on an STL that has since been rebuilt to another size is re-placed in real mm on the current mesh. Returns the live state.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" },
                    "index": { "type": "integer" },
                    "label": { "type": "string" }
                }
            }
        },
        {
            "name": "capture_view",
            "description": "Capture a live PNG screenshot of the GUI viewport (with 3D annotations and rulers burned in) and return its path.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "label": { "type": "string" },
                    "note": { "type": "string" },
                    "out_path": { "type": "string" },
                    "save_bookmark": { "type": "boolean" }
                }
            }
        }
    ])
}

fn opt_vec3(args: &Value, key: &str) -> Result<Option<[f32; 3]>, String> {
    let Some(v) = args.get(key) else {
        return Ok(None);
    };
    if v.is_null() {
        return Ok(None);
    }
    let arr = v
        .as_array()
        .ok_or_else(|| format!("{key} must be a 3-element array"))?;
    if arr.len() != 3 {
        return Err(format!("{key} must have 3 elements"));
    }
    Ok(Some([
        arr[0].as_f64().ok_or_else(|| format!("{key}[0] must be a number"))? as f32,
        arr[1].as_f64().ok_or_else(|| format!("{key}[1] must be a number"))? as f32,
        arr[2].as_f64().ok_or_else(|| format!("{key}[2] must be a number"))? as f32,
    ]))
}

fn resolve_arg_dir(args: &Value, default_dir: Option<&Path>) -> Option<(PathBuf, PathBuf)> {
    let raw = args
        .get("model_dir")
        .and_then(|v| v.as_str())
        .map(PathBuf::from)
        .or_else(|| default_dir.map(|p| p.to_path_buf()))?;
    Some(resolve_model_dirs(&raw))
}

fn call_live_ipc(model_dir: Option<&Path>, req: &IpcRequest) -> Result<Value, String> {
    let resp = ipc::send_request(model_dir, req)?;
    if resp.ok {
        Ok(resp.data)
    } else {
        Err(resp.error.unwrap_or_else(|| "IPC command failed".to_string()))
    }
}

fn handle_tool(name: &str, args: &Value, default_dir: Option<&Path>) -> Result<Value, String> {
    let resolved = resolve_arg_dir(args, default_dir);
    let model_dir_opt = resolved.as_ref().map(|(m, _)| m.as_path());

    // Live GUI IPC tools (work even if model_dir is omitted via global live endpoint)
    match name {
        "get_live_state" => return call_live_ipc(model_dir_opt, &IpcRequest::GetState),
        "set_camera" => {
            let req = IpcRequest::SetCamera {
                preset: args.get("preset").and_then(|v| v.as_str()).map(|s| s.to_string()),
                yaw: args.get("yaw").and_then(|v| v.as_f64()).map(|f| f as f32),
                pitch: args.get("pitch").and_then(|v| v.as_f64()).map(|f| f as f32),
                distance: args.get("distance").and_then(|v| v.as_f64()).map(|f| f as f32),
                pan: opt_vec3(args, "pan")?,
                ortho: args.get("ortho").and_then(|v| v.as_bool()),
                look_at_mm: opt_vec3(args, "look_at_mm")?,
                normal_mm: opt_vec3(args, "normal_mm")?,
                instant: args.get("instant").and_then(|v| v.as_bool()).unwrap_or(false),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "set_slice" => {
            let req = IpcRequest::SetSlice {
                axis: args.get("axis").and_then(|v| v.as_str()).map(|s| s.to_string()),
                pos: args.get("pos").and_then(|v| v.as_f64()).map(|f| f as f32),
                pos_mm: args.get("pos_mm").and_then(|v| v.as_f64()).map(|f| f as f32),
                midpoint: args.get("midpoint").and_then(|v| v.as_bool()).unwrap_or(false),
                flip: args.get("flip").and_then(|v| v.as_bool()),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "set_display" => {
            let req = IpcRequest::SetDisplay {
                wireframe: args.get("wireframe").and_then(|v| v.as_bool()),
                grid: args.get("grid").and_then(|v| v.as_bool()),
                ortho: args.get("ortho").and_then(|v| v.as_bool()),
                overhangs: args.get("overhangs").and_then(|v| v.as_bool()),
                ghost_prev: args.get("ghost_prev").and_then(|v| v.as_bool()),
                hide_resolved: args.get("hide_resolved").and_then(|v| v.as_bool()),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "add_annotation" => {
            let req = IpcRequest::AddAnnotation {
                shape: args
                    .get("shape")
                    .and_then(|v| v.as_str())
                    .unwrap_or("circle")
                    .to_string(),
                color: args.get("color").and_then(|v| v.as_str()).map(|s| s.to_string()),
                center_mm: opt_vec3(args, "center_mm")?,
                radius_mm: args.get("radius_mm").and_then(|v| v.as_f64()).map(|f| f as f32),
                normal_mm: opt_vec3(args, "normal_mm")?,
                from_mm: opt_vec3(args, "from_mm")?,
                to_mm: opt_vec3(args, "to_mm")?,
                note: args.get("note").and_then(|v| v.as_str()).unwrap_or("").to_string(),
                author: Some("ai".to_string()),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "update_annotation" => {
            let req = IpcRequest::UpdateAnnotation {
                id: args
                    .get("id")
                    .and_then(|v| v.as_u64())
                    .ok_or_else(|| "id is required".to_string())?,
                note: args.get("note").and_then(|v| v.as_str()).map(|s| s.to_string()),
                color: args.get("color").and_then(|v| v.as_str()).map(|s| s.to_string()),
                resolved: args.get("resolved").and_then(|v| v.as_bool()),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "delete_annotation" => {
            let req = IpcRequest::DeleteAnnotation {
                id: args
                    .get("id")
                    .and_then(|v| v.as_u64())
                    .ok_or_else(|| "id is required".to_string())?,
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "add_measurement" => {
            let from_mm = opt_vec3(args, "from_mm")?
                .ok_or_else(|| "from_mm is required".to_string())?;
            let to_mm = opt_vec3(args, "to_mm")?
                .ok_or_else(|| "to_mm is required".to_string())?;
            let req = IpcRequest::AddMeasurement {
                from_mm,
                to_mm,
                label: args.get("label").and_then(|v| v.as_str()).unwrap_or("").to_string(),
                color: args.get("color").and_then(|v| v.as_str()).map(|s| s.to_string()),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "set_agenda" => {
            let items: Vec<AgendaItem> = serde_json::from_value(
                args.get("items").cloned().unwrap_or_else(|| json!([])),
            )
            .map_err(|e| format!("invalid agenda items: {e}"))?;
            let goto = args.get("goto").and_then(|v| v.as_u64()).map(|n| n as usize);
            match call_live_ipc(model_dir_opt, &IpcRequest::SetAgenda { items: items.clone(), goto }) {
                Ok(v) => return Ok(v),
                Err(live_err) => {
                    // No GUI running: the agenda also lives in the manifest, so store
                    // it there instead of failing. A later GUI launch loads it back.
                    let (dir, _) = resolved.ok_or_else(|| {
                        format!("{live_err}; and model_dir not provided for offline agenda save")
                    })?;
                    let (model_dir, _, mut manifest) = open_model(&dir)?;
                    manifest.agenda = items;
                    manifest.save(&model_dir)?;
                    return Ok(json!({
                        "ok": true,
                        "offline_saved": true,
                        "agenda_len": manifest.agenda.len(),
                    }));
                }
            }
        }
        "goto_agenda" => {
            let index = args
                .get("index")
                .and_then(|v| v.as_u64())
                .ok_or_else(|| "index is required".to_string())? as usize;
            return call_live_ipc(model_dir_opt, &IpcRequest::GotoAgenda { index });
        }
        "show_saved_view" => {
            let req = IpcRequest::ShowView {
                part_name: args.get("part_name").and_then(|v| v.as_str()).map(|s| s.to_string()),
                index: args.get("index").and_then(|v| v.as_u64()).map(|n| n as usize),
                label: args.get("label").and_then(|v| v.as_str()).map(|s| s.to_string()),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "capture_view" => {
            let req = IpcRequest::CaptureView {
                label: args.get("label").and_then(|v| v.as_str()).map(|s| s.to_string()),
                note: args.get("note").and_then(|v| v.as_str()).map(|s| s.to_string()),
                out_path: args.get("out_path").and_then(|v| v.as_str()).map(|s| s.to_string()),
                save_bookmark: args.get("save_bookmark").and_then(|v| v.as_bool()).unwrap_or(true),
            };
            return call_live_ipc(model_dir_opt, &req);
        }
        "focus_part" => {
            let part = args
                .get("part_name")
                .and_then(|v| v.as_str())
                .ok_or_else(|| "part_name is required".to_string())?;
            let preset = args.get("preset").and_then(|v| v.as_str()).map(|s| s.to_string());
            let ortho = args.get("ortho").and_then(|v| v.as_bool());
            let instant = args.get("instant").and_then(|v| v.as_bool()).unwrap_or(false);
            let req = IpcRequest::FocusPart {
                part_name: part.to_string(),
                preset: preset.clone(),
                ortho,
                instant,
            };
            if let Ok(v) = call_live_ipc(model_dir_opt, &req) {
                return Ok(v);
            }
            // Fallback to legacy command file if GUI isn't listening on TCP
            let (model_dir, _) = resolved.ok_or_else(|| {
                "GUI not running and model_dir not provided".to_string()
            })?;
            let camera = ortho.map(|o| CameraState { ortho: o, ..CameraState::default() });
            let cmd = FocusCommand {
                part_name: part.to_string(),
                camera,
                preset,
                timestamp: Utc::now().to_rfc3339(),
            };
            let rev_dir = ReviewManifest::review_dir(&model_dir);
            std::fs::create_dir_all(&rev_dir).map_err(|e| e.to_string())?;
            let path = ReviewManifest::command_path(&model_dir);
            std::fs::write(&path, serde_json::to_string_pretty(&cmd).unwrap())
                .map_err(|e| e.to_string())?;
            return Ok(json!({ "ok": true, "focused": part, "command_file": path }));
        }
        _ => {}
    }

    // Manifest-backed tools. An unreadable manifest is an error here, never replaced
    // by an empty one (a save would then wipe the review).
    let (dir, _) = resolved.ok_or_else(|| {
        "model_dir is required (or pass a directory when launching --mcp)".to_string()
    })?;
    let (model_dir, stl_dir, mut manifest) = open_model(&dir)?;

    match name {
        "list_parts" => {
            let rows: Vec<Value> = manifest
                .parts
                .values()
                .map(|p| {
                    let marks = manifest.open_annotations(Some(p.part_name.as_str()), None, false);
                    json!({
                        "part_name": p.part_name,
                        "status": p.status,
                        "bbox_mm": p.bbox_mm,
                        "bbox_min_mm": p.bbox_min_mm,
                        "has_notes": !p.notes.trim().is_empty(),
                        "bookmarks": p.bookmarks.len(),
                        "agent_notes": p.agent_notes.len(),
                        "annotations": marks.len(),
                        "unresolved_annotations": marks.iter().filter(|a| !a.resolved).count(),
                        "unresolved_user_annotations": marks
                            .iter()
                            .filter(|a| !a.resolved && a.author.eq_ignore_ascii_case("user"))
                            .count(),
                    })
                })
                .collect();
            Ok(json!({ "model_dir": model_dir, "count": rows.len(), "parts": rows }))
        }
        "list_open_fixes" => {
            // Read-only: only fetch a bbox minimum where a part has none yet.
            refresh_bbox_from_stl(&mut manifest, &stl_dir, true);
            let only_unresolved = args
                .get("only_unresolved")
                .and_then(|v| v.as_bool())
                .unwrap_or(true);
            Ok(fixes_json(
                &manifest,
                &model_dir,
                args.get("part_name").and_then(|v| v.as_str()),
                args.get("author").and_then(|v| v.as_str()),
                only_unresolved,
            ))
        }
        "update_saved_annotation" => {
            let id = args
                .get("id")
                .and_then(|v| v.as_u64())
                .ok_or_else(|| "id is required".to_string())?;
            let color = match args.get("color").and_then(|v| v.as_str()) {
                Some(s) => Some(
                    crate::markup::MarkupColor::from_str_loose(s)
                        .ok_or_else(|| format!("unknown color '{s}'"))?,
                ),
                None => None,
            };
            refresh_bbox_from_stl(&mut manifest, &stl_dir, false);
            let resolved_arg = args.get("resolved").and_then(|v| v.as_bool());
            let matched = manifest.update_saved_annotation(
                id,
                args.get("note").and_then(|v| v.as_str()).map(|s| s.to_string()),
                color,
                resolved_arg,
            )?;
            if let Some(res) = args.get("resolution").and_then(|v| v.as_str()) {
                let now_resolved = manifest
                    .open_annotations(None, None, false)
                    .iter()
                    .find(|m| m.id == id)
                    .map(|m| m.resolved)
                    .unwrap_or(false);
                manifest.set_saved_resolution(
                    id,
                    resolved_arg.unwrap_or(now_resolved),
                    Some(res.to_string()),
                )?;
            }
            manifest.save(&model_dir)?;
            Ok(json!({ "ok": true, "id": id, "matched_bookmarks": matched }))
        }
        "get_review_manifest" => {
            let only_fix = args
                .get("only_needs_fix")
                .and_then(|v| v.as_bool())
                .unwrap_or(false);
            if only_fix {
                // "Needs fix" for triage means the status says so OR a saved mark is
                // still unresolved: a part can carry user fix marks before anyone
                // flips its status, and those parts must not be filtered out.
                let mut filtered = manifest.clone();
                filtered.parts.retain(|_, p| {
                    p.status == ReviewStatus::NeedsFix
                        || p.bookmarks
                            .iter()
                            .flat_map(|b| b.annotations.iter())
                            .any(|a| !a.resolved)
                });
                Ok(serde_json::to_value(filtered).map_err(|e| e.to_string())?)
            } else {
                Ok(serde_json::to_value(manifest).map_err(|e| e.to_string())?)
            }
        }
        "get_part_notes" => {
            let part = args
                .get("part_name")
                .and_then(|v| v.as_str())
                .ok_or_else(|| "part_name is required".to_string())?;
            let entry = manifest
                .parts
                .get(part)
                .ok_or_else(|| format!("part not found: {part}"))?;
            Ok(serde_json::to_value(entry).map_err(|e| e.to_string())?)
        }
        "add_agent_reply" => {
            let part = args
                .get("part_name")
                .and_then(|v| v.as_str())
                .ok_or_else(|| "part_name is required".to_string())?;
            let msg = args
                .get("message")
                .and_then(|v| v.as_str())
                .ok_or_else(|| "message is required".to_string())?;
            let status = match args.get("status").and_then(|v| v.as_str()) {
                Some(s) => Some(ReviewStatus::from_str_loose(s).ok_or_else(|| {
                    format!("unknown status '{s}' (pending|approved|needs_fix|skipped)")
                })?),
                None => None,
            };
            manifest.add_agent_reply(
                part,
                msg,
                args.get("author").and_then(|v| v.as_str()),
                args.get("notes").and_then(|v| v.as_str()),
                status,
            )?;
            manifest.save(&model_dir)?;
            Ok(json!({ "ok": true, "part_name": part, "manifest_path": ReviewManifest::manifest_path(&model_dir) }))
        }
        _ => Err(format!("unknown tool: {name}")),
    }
}
