#!/usr/bin/env python3
"""Render a 30-second seamlessly looping HD fly-by MP4 of the running Eccentric-Piston Steam Engine.

- Uses headless SolidCraft MCP (`grid=False`, `axes=False`, zero blue joint markers / UI chrome)
- Runs 6 parallel workers to render 720 frames (30.0 s @ 24 fps, 1280x720 HD)
- Exact periodic loop: 1 full 360 deg camera orbit + gentle pitch/zoom wave + 12 exact crank turns
- Encodes an iPhone / iMessage / universal H.264 (I420/yuv420p, faststart) MP4 via GStreamer x264enc + mp4mux
"""
import concurrent.futures
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
ASSEMBLY = os.path.join(MODEL, "solidcraft", "assembly.solidcraft")
OUT_MP4 = os.path.join(MODEL, "snapshots", "flyby.mp4")

FPS = 24
DURATION_S = 30
N_FRAMES = FPS * DURATION_S        # 720 frames = exact 30.00 seconds
CRANK_TURNS = 12                   # 12 full turns in 30 s = 24 RPM (2.5 s/rev, 720 * 1.2 = 12 * 72 steps!)
STUDY_STEPS = 72.0                 # Running study has 72 steps = 1 full 360 deg turn
WIDTH, HEIGHT = 1280, 720
WORKERS = 6


def camera_for(i):
    """Exact periodic cinematic orbit camera for frame i in 0..N_FRAMES-1."""
    t = i / float(N_FRAMES)
    u = 2.0 * math.pi * t
    yaw = -0.62 - u                                  # full 360 deg orbit starting at hero front-right
    pitch = 0.21 + 0.09 * math.sin(u)                # gentle rise over valve/flywheel, dip at front plaque
    dist = 445.0 - 40.0 * math.cos(2.0 * u)          # slight zoom-in on front & rear hero passes, wide on broadsides
    return {
        "target": [10.0, 62.0, 74.0],
        "yaw": round(yaw, 6),
        "pitch": round(pitch, 6),
        "distance": round(dist, 2),
    }


def render_chunk(args):
    worker_id, indices, frame_dir = args
    p = subprocess.Popen(
        ["solidcraft-cli", "mcp", "--headless", "--in", ASSEMBLY, "--allow-any-path"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    mid = 0

    def rpc(method, params=None):
        nonlocal mid
        mid += 1
        msg = {"jsonrpc": "2.0", "id": mid, "method": method}
        if params is not None:
            msg["params"] = params
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise RuntimeError("Worker %d: SolidCraft closed early" % worker_id)
        return json.loads(line)

    try:
        rpc("initialize", {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "flyby-%d" % worker_id, "version": "1"},
        })
        p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        p.stdin.flush()
        for count, i in enumerate(indices, 1):
            step = (i * CRANK_TURNS * STUDY_STEPS / N_FRAMES) % STUDY_STEPS
            r1 = rpc("tools/call", {"name": "call_command", "arguments": {
                "id": "motion.play",
                "params": {"study": "Running", "step": round(step, 4), "preview": True, "quiet": True},
            }})
            if r1.get("error") or r1.get("result", {}).get("isError"):
                raise RuntimeError("motion.play failed at frame %d: %s" % (i, r1))
            out_png = os.path.join(frame_dir, "frame_%04d.png" % i)
            r2 = rpc("tools/call", {"name": "screenshot", "arguments": {
                "path": out_png,
                "width": WIDTH,
                "height": HEIGHT,
                "grid": False,
                "axes": False,
                "camera": camera_for(i),
            }})
            if r2.get("error") or r2.get("result", {}).get("isError"):
                raise RuntimeError("screenshot failed at frame %d: %s" % (i, r2))
            if count % 30 == 0:
                print("worker %d: %d/%d frames" % (worker_id, count, len(indices)), flush=True)
    finally:
        p.terminate()
        try:
            p.wait(timeout=3)
        except Exception:
            p.kill()


def encode_mp4(frame_dir, out_mp4):
    """Encode PNG sequence into an iPhone-friendly H.264 (I420 / yuv420p, faststart) MP4."""
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    # GStreamer pipeline: multifilesrc -> pngdec -> videoconvert -> I420 -> x264enc (High, CRF 18) -> mp4mux faststart
    cmd = [
        "gst-launch-1.0", "-e",
        "multifilesrc", "location=%s/frame_%%04d.png" % frame_dir, "start-index=0", "stop-index=%d" % (N_FRAMES - 1),
        "caps=image/png,framerate=%d/1" % FPS,
        "!", "pngdec",
        "!", "videoconvert",
        "!", "video/x-raw,format=I420,framerate=%d/1" % FPS,
        "!", "x264enc", "pass=qual", "quantizer=18", "speed-preset=slow", "key-int-max=%d" % (FPS * 2), "bframes=2",
        "!", "video/x-h264,profile=main",
        "!", "h264parse",
        "!", "mp4mux", "faststart=true",
        "!", "filesink", "location=" + out_mp4,
    ]
    subprocess.run(cmd, check=True)


def main():
    t0 = time.monotonic()
    frame_dir = tempfile.mkdtemp(prefix="ecc_flyby_")
    try:
        # Interleave frame indices across workers so progress stays even
        chunks = [(w, list(range(w, N_FRAMES, WORKERS)), frame_dir) for w in range(WORKERS)]
        print("Rendering %d frames (%dx%d @ %dfps = %ds, %d crank turns) across %d workers..."
              % (N_FRAMES, WIDTH, HEIGHT, FPS, DURATION_S, CRANK_TURNS, WORKERS), flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            list(ex.map(render_chunk, chunks))
        t1 = time.monotonic()
        print("Rendered %d frames in %.1fs; encoding H.264 MP4..." % (N_FRAMES, t1 - t0), flush=True)
        encode_mp4(frame_dir, OUT_MP4)
        # Keep 4 sample frames for visual verification before cleaning up temp dir
        for idx in (0, 180, 360, 540):
            shutil.copy(os.path.join(frame_dir, "frame_%04d.png" % idx), "/tmp/flyby_check_%04d.png" % idx)
        sz = os.path.getsize(OUT_MP4) / (1024 * 1024)
        print("DONE: %s (%.2f MB, total %.1fs)" % (OUT_MP4, sz, time.monotonic() - t0), flush=True)
    finally:
        shutil.rmtree(frame_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
