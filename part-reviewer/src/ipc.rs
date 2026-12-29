use crate::manifest::{AgendaItem, ReviewManifest, ReviewStatus};
use crate::markup::MarkupColor;
use eframe::egui;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::sync::mpsc::{self, Receiver, SyncSender};
use std::thread;
use std::time::Duration;

const GLOBAL_IPC_PATH: &str = "/tmp/part-reviewer-live.json";

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct IpcEndpointInfo {
    pub port: u16,
    pub pid: u32,
    pub model_dir: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "cmd", rename_all = "snake_case")]
pub enum IpcRequest {
    GetState,
    FocusPart {
        part_name: String,
        #[serde(default)]
        preset: Option<String>,
        #[serde(default)]
        ortho: Option<bool>,
        #[serde(default)]
        instant: bool,
    },
    SetCamera {
        #[serde(default)]
        preset: Option<String>,
        #[serde(default)]
        yaw: Option<f32>,
        #[serde(default)]
        pitch: Option<f32>,
        #[serde(default)]
        distance: Option<f32>,
        #[serde(default)]
        pan: Option<[f32; 3]>,
        #[serde(default)]
        ortho: Option<bool>,
        #[serde(default)]
        look_at_mm: Option<[f32; 3]>,
        #[serde(default)]
        normal_mm: Option<[f32; 3]>,
        #[serde(default)]
        instant: bool,
    },
    SetSlice {
        #[serde(default)]
        axis: Option<String>,
        #[serde(default)]
        pos: Option<f32>,
        #[serde(default)]
        pos_mm: Option<f32>,
        #[serde(default)]
        midpoint: bool,
        #[serde(default)]
        flip: Option<bool>,
    },
    SetDisplay {
        #[serde(default)]
        wireframe: Option<bool>,
        #[serde(default)]
        grid: Option<bool>,
        #[serde(default)]
        ortho: Option<bool>,
        #[serde(default)]
        overhangs: Option<bool>,
        #[serde(default)]
        ghost_prev: Option<bool>,
        /// Leave resolved marks out of the viewport and of captured screenshots.
        #[serde(default)]
        hide_resolved: Option<bool>,
    },
    AddAnnotation {
        shape: String,
        #[serde(default)]
        color: Option<String>,
        #[serde(default)]
        center_mm: Option<[f32; 3]>,
        #[serde(default)]
        radius_mm: Option<f32>,
        #[serde(default)]
        normal_mm: Option<[f32; 3]>,
        #[serde(default)]
        from_mm: Option<[f32; 3]>,
        #[serde(default)]
        to_mm: Option<[f32; 3]>,
        #[serde(default)]
        note: String,
        #[serde(default)]
        author: Option<String>,
    },
    UpdateAnnotation {
        id: u64,
        #[serde(default)]
        note: Option<String>,
        #[serde(default)]
        color: Option<String>,
        #[serde(default)]
        resolved: Option<bool>,
    },
    DeleteAnnotation {
        id: u64,
    },
    ClearAnnotations,
    AddMeasurement {
        from_mm: [f32; 3],
        to_mm: [f32; 3],
        #[serde(default)]
        label: String,
        #[serde(default)]
        color: Option<String>,
    },
    ClearMeasurements,
    SetAgenda {
        items: Vec<AgendaItem>,
        #[serde(default)]
        goto: Option<usize>,
    },
    GotoAgenda {
        index: usize,
    },
    StepAgenda {
        delta: isize,
    },
    ClearAgenda,
    CaptureView {
        #[serde(default)]
        label: Option<String>,
        #[serde(default)]
        note: Option<String>,
        #[serde(default)]
        out_path: Option<String>,
        #[serde(default = "default_true")]
        save_bookmark: bool,
    },
    SetStatus {
        #[serde(default)]
        part_name: Option<String>,
        #[serde(default)]
        status: Option<ReviewStatus>,
        #[serde(default)]
        note: Option<String>,
        #[serde(default)]
        agent_reply: Option<String>,
        /// Who the reply is from (defaults to "Agent").
        #[serde(default)]
        author: Option<String>,
    },
    ReloadPart,
    /// Show a saved view of a part (camera, marks, rulers), as clicking it does.
    ShowView {
        #[serde(default)]
        part_name: Option<String>,
        /// 0-based place in the part's saved views.
        #[serde(default)]
        index: Option<usize>,
        /// Or the view's label.
        #[serde(default)]
        label: Option<String>,
    },
}

fn default_true() -> bool {
    true
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct IpcResponse {
    pub ok: bool,
    #[serde(default)]
    pub data: Value,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub error: Option<String>,
}

impl IpcResponse {
    pub fn ok(data: Value) -> Self {
        Self {
            ok: true,
            data,
            error: None,
        }
    }
    pub fn err(msg: impl Into<String>) -> Self {
        Self {
            ok: false,
            data: Value::Null,
            error: Some(msg.into()),
        }
    }
}

pub struct PendingIpcCmd {
    pub req: IpcRequest,
    pub reply: SyncSender<IpcResponse>,
}

pub struct IpcServer {
    pub port: u16,
    pub rx: Receiver<PendingIpcCmd>,
}

impl IpcServer {
    pub fn start(ctx: egui::Context) -> Result<Self, String> {
        let listener =
            TcpListener::bind("127.0.0.1:0").map_err(|e| format!("bind IPC socket: {e}"))?;
        let port = listener
            .local_addr()
            .map_err(|e| format!("local_addr: {e}"))?
            .port();
        let (tx, rx) = mpsc::channel::<PendingIpcCmd>();

        thread::spawn(move || {
            for stream in listener.incoming().flatten() {
                let tx_c = tx.clone();
                let ctx_c = ctx.clone();
                thread::spawn(move || {
                    handle_client(stream, tx_c, ctx_c);
                });
            }
        });

        Ok(Self { port, rx })
    }

    pub fn write_endpoint(&self, model_dir: &Path) {
        let info = IpcEndpointInfo {
            port: self.port,
            pid: std::process::id(),
            model_dir: model_dir.to_string_lossy().into_owned(),
        };
        if let Ok(json) = serde_json::to_string_pretty(&info) {
            let rev_dir = ReviewManifest::review_dir(model_dir);
            let _ = fs::create_dir_all(&rev_dir);
            let _ = fs::write(ReviewManifest::ipc_info_path(model_dir), &json);
            let _ = fs::write(GLOBAL_IPC_PATH, &json);
        }
    }
}

fn handle_client(mut stream: TcpStream, tx: mpsc::Sender<PendingIpcCmd>, ctx: egui::Context) {
    let _ = stream.set_read_timeout(Some(Duration::from_secs(10)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));
    let Ok(cloned) = stream.try_clone() else {
        return;
    };
    let mut reader = BufReader::new(cloned);
    let mut line = String::new();
    if reader.read_line(&mut line).is_err() || line.trim().is_empty() {
        return;
    }

    let resp = match serde_json::from_str::<IpcRequest>(line.trim()) {
        Ok(req) => {
            let (rtx, rrx) = mpsc::sync_channel::<IpcResponse>(1);
            if tx.send(PendingIpcCmd { req, reply: rtx }).is_ok() {
                ctx.request_repaint();
                rrx.recv_timeout(Duration::from_secs(15))
                    .unwrap_or_else(|_| IpcResponse::err("GUI timed out handling IPC command"))
            } else {
                IpcResponse::err("GUI IPC channel closed")
            }
        }
        Err(e) => IpcResponse::err(format!("invalid IPC JSON: {e}")),
    };

    if let Ok(out) = serde_json::to_string(&resp) {
        let _ = writeln!(stream, "{out}");
        let _ = stream.flush();
    }
}

/// Discover the live GUI's TCP port (checking model_dir first, then global live endpoint).
pub fn find_live_endpoint(model_dir: Option<&Path>) -> Option<IpcEndpointInfo> {
    if let Some(dir) = model_dir {
        let p = ReviewManifest::ipc_info_path(dir);
        if let Ok(raw) = fs::read_to_string(p) {
            if let Ok(info) = serde_json::from_str::<IpcEndpointInfo>(&raw) {
                if TcpStream::connect_timeout(
                    &format!("127.0.0.1:{}", info.port).parse().unwrap(),
                    Duration::from_millis(250),
                )
                .is_ok()
                {
                    return Some(info);
                }
            }
        }
    }
    if let Ok(raw) = fs::read_to_string(GLOBAL_IPC_PATH) {
        if let Ok(info) = serde_json::from_str::<IpcEndpointInfo>(&raw) {
            if TcpStream::connect_timeout(
                &format!("127.0.0.1:{}", info.port).parse().unwrap(),
                Duration::from_millis(250),
            )
            .is_ok()
            {
                return Some(info);
            }
        }
    }
    None
}

pub fn send_request(model_dir: Option<&Path>, req: &IpcRequest) -> Result<IpcResponse, String> {
    let info = find_live_endpoint(model_dir)
        .ok_or_else(|| "No running part-reviewer GUI found (start `part-reviewer <dir>` first)".to_string())?;
    let mut stream = TcpStream::connect(format!("127.0.0.1:{}", info.port))
        .map_err(|e| format!("connect 127.0.0.1:{}: {e}", info.port))?;
    let _ = stream.set_read_timeout(Some(Duration::from_secs(15)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));
    let payload = serde_json::to_string(req).map_err(|e| e.to_string())?;
    writeln!(stream, "{payload}").map_err(|e| format!("write IPC: {e}"))?;
    stream.flush().map_err(|e| format!("flush IPC: {e}"))?;

    let mut reader = BufReader::new(stream);
    let mut line = String::new();
    reader
        .read_line(&mut line)
        .map_err(|e| format!("read IPC response: {e}"))?;
    serde_json::from_str::<IpcResponse>(line.trim())
        .map_err(|e| format!("parse IPC response: {e} (raw: {line})"))
}

// ---------------------------------------------------------------------------
// `part-reviewer ctl ...` CLI driver
// ---------------------------------------------------------------------------

fn parse_vec3(s: &str) -> Result<[f32; 3], String> {
    let parts: Vec<&str> = s.split(',').map(|x| x.trim()).collect();
    if parts.len() != 3 {
        return Err(format!("expected X,Y,Z (got '{s}')"));
    }
    Ok([
        parts[0].parse::<f32>().map_err(|e| format!("bad X: {e}"))?,
        parts[1].parse::<f32>().map_err(|e| format!("bad Y: {e}"))?,
        parts[2].parse::<f32>().map_err(|e| format!("bad Z: {e}"))?,
    ])
}

fn parse_bool(s: &str) -> Result<bool, String> {
    match s.trim().to_lowercase().as_str() {
        "1" | "true" | "yes" | "on" => Ok(true),
        "0" | "false" | "no" | "off" => Ok(false),
        _ => Err(format!("expected true/false (got '{s}')")),
    }
}

fn get_flag(args: &[String], name: &str) -> Option<String> {
    args.windows(2)
        .find(|w| w[0] == name)
        .map(|w| w[1].clone())
}

fn has_flag(args: &[String], name: &str) -> bool {
    args.iter().any(|a| a == name)
}

pub fn ctl_usage() -> &'static str {
    "part-reviewer ctl — Drive a running part-reviewer GUI from the command line or AI agent\n\n\
     COMMANDS:\n  \
       state | status\n  \
       focus <part> [--preset iso|top|bottom|underside|front|back|rear|left|right] [--ortho true|false] [--instant]\n  \
       camera [--preset ...] [--yaw F] [--pitch F] [--distance F] [--pan X,Y,Z] [--ortho true|false] [--look-at X,Y,Z] [--normal X,Y,Z] [--instant]\n  \
       slice [--axis off|x|y|z] [--pos F | --pos-mm F | --midpoint] [--flip true|false]\n  \
       display [--wireframe true|false] [--grid true|false] [--ortho true|false] [--overhangs true|false] [--ghost-prev true|false] [--hide-resolved true|false]\n  \
       annotate --shape circle|arrow --color red|green|blue|yellow|orange|magenta [--center X,Y,Z] [--radius MM] [--normal X,Y,Z] [--from X,Y,Z] [--to X,Y,Z] [--note TEXT]\n  \
       update-annotation --id ID [--note TEXT] [--color COLOR] [--resolved true|false]\n  \
       delete-annotation --id ID\n  \
       clear-annotations\n  \
       measure --from X,Y,Z --to X,Y,Z [--label TEXT] [--color COLOR]\n  \
       clear-measurements\n  \
       agenda (--file agenda.json | --json '[...]') [--goto N]\n  \
       agenda-goto <N> | agenda-next | agenda-prev | agenda-clear\n  \
       capture [--label TEXT] [--note TEXT] [--out PATH.png] [--no-bookmark]\n  \
       set-status [--part NAME] [--status approved|needs_fix|pending|skipped] [--note TEXT] [--reply TEXT] [--author NAME]\n  \
       view [--part NAME] (--index N | --label TEXT)      show a saved view with its marks\n  \
       reload\n  \
       raw '<json>'\n\n\
     Global optional flag: --model-dir <DIR>\n"
}

pub fn run_ctl(args: &[String]) -> Result<(), String> {
    if args.is_empty() || args[0] == "--help" || args[0] == "-h" || args[0] == "help" {
        print!("{}", ctl_usage());
        return Ok(());
    }

    let model_dir = get_flag(args, "--model-dir").map(PathBuf::from);
    let sub = args[0].as_str();
    let rest = &args[1..];

    let req = match sub {
        "state" | "status" => IpcRequest::GetState,
        "focus" => {
            let part = rest
                .first()
                .filter(|s| !s.starts_with('-'))
                .cloned()
                .ok_or_else(|| "focus requires <part_name>".to_string())?;
            let preset = get_flag(rest, "--preset");
            let ortho = get_flag(rest, "--ortho").map(|s| parse_bool(&s)).transpose()?;
            let instant = has_flag(rest, "--instant");
            IpcRequest::FocusPart {
                part_name: part,
                preset,
                ortho,
                instant,
            }
        }
        "camera" => IpcRequest::SetCamera {
            preset: get_flag(rest, "--preset"),
            yaw: get_flag(rest, "--yaw").map(|s| s.parse::<f32>()).transpose().map_err(|e| format!("yaw: {e}"))?,
            pitch: get_flag(rest, "--pitch").map(|s| s.parse::<f32>()).transpose().map_err(|e| format!("pitch: {e}"))?,
            distance: get_flag(rest, "--distance").map(|s| s.parse::<f32>()).transpose().map_err(|e| format!("distance: {e}"))?,
            pan: get_flag(rest, "--pan").map(|s| parse_vec3(&s)).transpose()?,
            ortho: get_flag(rest, "--ortho").map(|s| parse_bool(&s)).transpose()?,
            look_at_mm: get_flag(rest, "--look-at").map(|s| parse_vec3(&s)).transpose()?,
            normal_mm: get_flag(rest, "--normal").map(|s| parse_vec3(&s)).transpose()?,
            instant: has_flag(rest, "--instant"),
        },
        "slice" => IpcRequest::SetSlice {
            axis: get_flag(rest, "--axis"),
            pos: get_flag(rest, "--pos").map(|s| s.parse::<f32>()).transpose().map_err(|e| format!("pos: {e}"))?,
            pos_mm: get_flag(rest, "--pos-mm").map(|s| s.parse::<f32>()).transpose().map_err(|e| format!("pos-mm: {e}"))?,
            midpoint: has_flag(rest, "--midpoint"),
            flip: get_flag(rest, "--flip").map(|s| parse_bool(&s)).transpose()?,
        },
        "display" => IpcRequest::SetDisplay {
            wireframe: get_flag(rest, "--wireframe").map(|s| parse_bool(&s)).transpose()?,
            grid: get_flag(rest, "--grid").map(|s| parse_bool(&s)).transpose()?,
            ortho: get_flag(rest, "--ortho").map(|s| parse_bool(&s)).transpose()?,
            overhangs: get_flag(rest, "--overhangs").map(|s| parse_bool(&s)).transpose()?,
            ghost_prev: get_flag(rest, "--ghost-prev").map(|s| parse_bool(&s)).transpose()?,
            hide_resolved: get_flag(rest, "--hide-resolved").map(|s| parse_bool(&s)).transpose()?,
        },
        "annotate" => {
            let shape = get_flag(rest, "--shape").unwrap_or_else(|| "circle".to_string());
            let color = get_flag(rest, "--color");
            if let Some(c) = &color {
                if MarkupColor::from_str_loose(c).is_none() {
                    return Err(format!("unknown color '{c}'"));
                }
            }
            IpcRequest::AddAnnotation {
                shape,
                color,
                center_mm: get_flag(rest, "--center").map(|s| parse_vec3(&s)).transpose()?,
                radius_mm: get_flag(rest, "--radius").map(|s| s.parse::<f32>()).transpose().map_err(|e| format!("radius: {e}"))?,
                normal_mm: get_flag(rest, "--normal").map(|s| parse_vec3(&s)).transpose()?,
                from_mm: get_flag(rest, "--from").map(|s| parse_vec3(&s)).transpose()?,
                to_mm: get_flag(rest, "--to").map(|s| parse_vec3(&s)).transpose()?,
                note: get_flag(rest, "--note").unwrap_or_default(),
                author: get_flag(rest, "--author").or_else(|| Some("ai".to_string())),
            }
        }
        "update-annotation" => IpcRequest::UpdateAnnotation {
            id: get_flag(rest, "--id")
                .ok_or_else(|| "update-annotation requires --id <ID>".to_string())?
                .parse::<u64>()
                .map_err(|e| format!("bad id: {e}"))?,
            note: get_flag(rest, "--note"),
            color: get_flag(rest, "--color"),
            resolved: get_flag(rest, "--resolved").map(|s| parse_bool(&s)).transpose()?,
        },
        "delete-annotation" => IpcRequest::DeleteAnnotation {
            id: get_flag(rest, "--id")
                .ok_or_else(|| "delete-annotation requires --id <ID>".to_string())?
                .parse::<u64>()
                .map_err(|e| format!("bad id: {e}"))?,
        },
        "clear-annotations" => IpcRequest::ClearAnnotations,
        "measure" => IpcRequest::AddMeasurement {
            from_mm: parse_vec3(
                &get_flag(rest, "--from")
                    .ok_or_else(|| "measure requires --from X,Y,Z".to_string())?,
            )?,
            to_mm: parse_vec3(
                &get_flag(rest, "--to").ok_or_else(|| "measure requires --to X,Y,Z".to_string())?,
            )?,
            label: get_flag(rest, "--label").unwrap_or_default(),
            color: get_flag(rest, "--color"),
        },
        "clear-measurements" => IpcRequest::ClearMeasurements,
        "agenda" => {
            let raw = if let Some(path) = get_flag(rest, "--file") {
                fs::read_to_string(&path).map_err(|e| format!("read {path}: {e}"))?
            } else if let Some(j) = get_flag(rest, "--json") {
                j
            } else {
                return Err("agenda requires --file <path.json> or --json '[...]'".to_string());
            };
            let items: Vec<AgendaItem> =
                serde_json::from_str(&raw).map_err(|e| format!("parse agenda JSON: {e}"))?;
            let goto = get_flag(rest, "--goto")
                .map(|s| s.parse::<usize>())
                .transpose()
                .map_err(|e| format!("goto: {e}"))?;
            IpcRequest::SetAgenda { items, goto }
        }
        "agenda-goto" => {
            let idx = rest
                .first()
                .ok_or_else(|| "agenda-goto requires <index>".to_string())?
                .parse::<usize>()
                .map_err(|e| format!("bad index: {e}"))?;
            IpcRequest::GotoAgenda { index: idx }
        }
        "agenda-next" => IpcRequest::StepAgenda { delta: 1 },
        "agenda-prev" => IpcRequest::StepAgenda { delta: -1 },
        "agenda-clear" => IpcRequest::ClearAgenda,
        "capture" => IpcRequest::CaptureView {
            label: get_flag(rest, "--label"),
            note: get_flag(rest, "--note"),
            out_path: get_flag(rest, "--out"),
            save_bookmark: !has_flag(rest, "--no-bookmark"),
        },
        "set-status" => {
            let status = get_flag(rest, "--status")
                .map(|s| {
                    ReviewStatus::from_str_loose(&s).ok_or_else(|| format!("unknown status '{s}'"))
                })
                .transpose()?;
            IpcRequest::SetStatus {
                part_name: get_flag(rest, "--part"),
                status,
                note: get_flag(rest, "--note"),
                agent_reply: get_flag(rest, "--reply"),
                author: get_flag(rest, "--author"),
            }
        }
        "reload" => IpcRequest::ReloadPart,
        "view" => IpcRequest::ShowView {
            part_name: get_flag(rest, "--part"),
            index: get_flag(rest, "--index")
                .map(|s| s.parse::<usize>())
                .transpose()
                .map_err(|e| format!("index: {e}"))?,
            label: get_flag(rest, "--label"),
        },
        "raw" => {
            let j = rest
                .first()
                .ok_or_else(|| "raw requires '<json>'".to_string())?;
            serde_json::from_str::<IpcRequest>(j).map_err(|e| format!("parse raw JSON: {e}"))?
        }
        other => return Err(format!("unknown ctl command '{other}' (run `part-reviewer ctl --help`)")),
    };

    let resp = send_request(model_dir.as_deref(), &req)?;
    println!(
        "{}",
        serde_json::to_string_pretty(&json!(resp)).unwrap_or_default()
    );
    if !resp.ok {
        return Err(resp.error.unwrap_or_else(|| "IPC command failed".to_string()));
    }
    Ok(())
}
