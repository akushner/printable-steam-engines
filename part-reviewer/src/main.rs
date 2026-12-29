mod app;
mod headless;
mod ipc;
mod manifest;
mod markup;
mod mcp;
mod mesh;
mod renderer;

use std::path::PathBuf;

fn main() -> eframe::Result<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();

    let first = args.first().map(|s| s.as_str());
    let headless_cmd = matches!(first, Some("fixes" | "resolve" | "reply"));

    if args.iter().any(|a| a == "--help" || a == "-h") && first != Some("ctl") && !headless_cmd {
        println!(
            "part-reviewer — Interactive 3D STL part reviewer (egui + OpenGL), CLI remote & MCP bridge\n\n\
             USAGE:\n  \
               part-reviewer [MODEL_OR_STL_DIR]          Launch 3D GUI reviewer\n  \
               part-reviewer ctl <command> [args...]     Drive a running GUI (camera, slice, 3D marks, ruler, agenda, capture)\n  \
               part-reviewer --mcp [MODEL_OR_STL_DIR]    Run stdio MCP JSON-RPC 2.0 server\n\n{}",
            headless::usage()
        );
        return Ok(());
    }

    // The fix loop without a window: read the reviewer's marks, close them, reply.
    if headless_cmd {
        match headless::run(first.unwrap_or(""), &args[1..]) {
            Ok(out) => print!("{out}"),
            Err(e) => {
                eprintln!("part-reviewer {}: {e}", first.unwrap_or(""));
                std::process::exit(1);
            }
        }
        return Ok(());
    }

    if args.first().map(|s| s.as_str()) == Some("ctl") {
        if let Err(e) = ipc::run_ctl(&args[1..]) {
            eprintln!("part-reviewer ctl error: {e}");
            std::process::exit(1);
        }
        return Ok(());
    }

    if let Some(pos) = args.iter().position(|a| a == "--mcp") {
        let dir = args
            .iter()
            .enumerate()
            .find(|(i, a)| *i != pos && !a.starts_with('-'))
            .map(|(_, s)| PathBuf::from(s));
        if let Err(e) = mcp::run_mcp_server(dir) {
            eprintln!("MCP server error: {e}");
            std::process::exit(1);
        }
        return Ok(());
    }

    let initial_dir = args
        .into_iter()
        .find(|a| !a.starts_with('-'))
        .map(PathBuf::from)
        .unwrap_or_else(|| std::env::current_dir().unwrap_or_else(|_| PathBuf::from(".")));

    let native_options = eframe::NativeOptions {
        viewport: eframe::egui::ViewportBuilder::default()
            .with_inner_size([1440.0, 880.0])
            .with_title("Part Reviewer — 3D CAD Inspection"),
        depth_buffer: 24,
        ..Default::default()
    };

    eframe::run_native(
        "Part Reviewer",
        native_options,
        Box::new(move |cc| Ok(Box::new(app::PartReviewerApp::new(cc, initial_dir)))),
    )
}
