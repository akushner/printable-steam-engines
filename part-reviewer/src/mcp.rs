use crate::manifest::{
    list_stl_files, resolve_model_dirs, AgentNote, CameraState, FocusCommand, PartReview,
    ReviewManifest,
};
use chrono::Utc;
use serde_json::{json, Value};
use std::io::{self, BufRead, Write};
use std::path::{Path, PathBuf};

/// Minimal JSON-RPC 2.0 MCP server over stdio so an AI agent can read the live review manifest,
/// inspect per-part notes/screenshots, post replies, and drive the open GUI to focus a part.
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

        // Notifications have no id -> no response required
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
                    "model_dir": { "type": "string", "description": "Path to model folder (optional if default dir was passed on CLI)" }
                }
            }
        },
        {
            "name": "get_review_manifest",
            "description": "Return the full structured review manifest (all part statuses, critique notes, camera bookmarks, and screenshot paths).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "model_dir": { "type": "string" },
                    "only_needs_fix": { "type": "boolean", "description": "If true, return only parts marked needs_fix" }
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
            "description": "Attach an AI agent engineering reply / fix plan onto a part in review-manifest.json (reloads live in GUI).",
            "inputSchema": {
                "type": "object",
                "required": ["part_name", "message"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" },
                    "message": { "type": "string" },
                    "author": { "type": "string" }
                }
            }
        },
        {
            "name": "focus_part",
            "description": "Command the running part-reviewer GUI to switch to a specific part and optional view preset (iso, top, bottom, front, back, left, right).",
            "inputSchema": {
                "type": "object",
                "required": ["part_name"],
                "properties": {
                    "model_dir": { "type": "string" },
                    "part_name": { "type": "string" },
                    "preset": { "type": "string", "enum": ["iso", "top", "bottom", "front", "back", "left", "right"] },
                    "ortho": { "type": "boolean" }
                }
            }
        }
    ])
}

fn resolve_arg_dir(args: &Value, default_dir: Option<&Path>) -> Result<(PathBuf, PathBuf), String> {
    let raw = args
        .get("model_dir")
        .and_then(|v| v.as_str())
        .map(PathBuf::from)
        .or_else(|| default_dir.map(|p| p.to_path_buf()))
        .ok_or_else(|| "model_dir is required (or pass a directory when launching --mcp)".to_string())?;
    Ok(resolve_model_dirs(&raw))
}

fn handle_tool(name: &str, args: &Value, default_dir: Option<&Path>) -> Result<Value, String> {
    let (model_dir, stl_dir) = resolve_arg_dir(args, default_dir)?;
    let mut manifest = ReviewManifest::load_or_create(&model_dir, &stl_dir);
    for (stem, path) in list_stl_files(&stl_dir) {
        manifest.parts.entry(stem.clone()).or_insert_with(|| PartReview {
            part_name: stem,
            stl_path: path.to_string_lossy().into_owned(),
            ..Default::default()
        });
    }

    match name {
        "list_parts" => {
            let rows: Vec<Value> = manifest
                .parts
                .values()
                .map(|p| {
                    json!({
                        "part_name": p.part_name,
                        "status": p.status,
                        "bbox_mm": p.bbox_mm,
                        "has_notes": !p.notes.trim().is_empty(),
                        "bookmarks": p.bookmarks.len(),
                        "agent_notes": p.agent_notes.len(),
                    })
                })
                .collect();
            Ok(json!({ "model_dir": model_dir, "count": rows.len(), "parts": rows }))
        }
        "get_review_manifest" => {
            let only_fix = args
                .get("only_needs_fix")
                .and_then(|v| v.as_bool())
                .unwrap_or(false);
            if only_fix {
                let mut filtered = manifest.clone();
                filtered
                    .parts
                    .retain(|_, p| p.status == crate::manifest::ReviewStatus::NeedsFix);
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
            let author = args
                .get("author")
                .and_then(|v| v.as_str())
                .unwrap_or("Antigravity");
            let entry = manifest
                .parts
                .get_mut(part)
                .ok_or_else(|| format!("part not found: {part}"))?;
            entry.agent_notes.push(AgentNote {
                author: author.to_string(),
                message: msg.to_string(),
                created_at: Utc::now().to_rfc3339(),
            });
            entry.updated_at = Utc::now().to_rfc3339();
            manifest.save(&model_dir)?;
            Ok(json!({ "ok": true, "part_name": part, "manifest_path": ReviewManifest::manifest_path(&model_dir) }))
        }
        "focus_part" => {
            let part = args
                .get("part_name")
                .and_then(|v| v.as_str())
                .ok_or_else(|| "part_name is required".to_string())?;
            let preset = args.get("preset").and_then(|v| v.as_str()).map(|s| s.to_string());
            let ortho = args.get("ortho").and_then(|v| v.as_bool());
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
            Ok(json!({ "ok": true, "focused": part, "command_file": path }))
        }
        _ => Err(format!("unknown tool: {name}")),
    }
}
