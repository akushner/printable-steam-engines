"""Generate SolidCraft 2D orthographic dimensioned shop drawings (third-angle projection, imperial inches).

Produces:
  - scripts/build/drawings/<part>.png   (high-res 2D CAD sheets for embedding in docs/BUILD_GUIDE.pdf)
  - scripts/build/drawings/assembly_blueprint.png  (classic blueprint General Arrangement showcase)
  - docs/SHOP_DRAWINGS.pdf              (multi-page printable shop drawing pack for the lathe/mill/bench)

Each sheet places standard third-angle orthographic views (with hidden lines and automatic center marks)
plus a full-colour shaded isometric view, pulls real CAD dimensions via drawing.dimension.from_model,
formats them to 3-decimal inches (.000 in), spreads any overlapping radial callouts cleanly, and adds
machinist / FDM build notes.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
SOLID = os.path.join(MODEL, "solidcraft")
OUT_DIR = os.path.join(HERE, "build", "drawings")
PDF_OUT = os.path.join(MODEL, "docs", "SHOP_DRAWINGS.pdf")

SHEETS = [
    dict(
        part="assembly",
        title="GENERAL ARRANGEMENT — ECCENTRIC-PISTON STEAM ENGINE (2x)",
        sheet="GA-01 General Arrangement",
        material="PLA / Brass Rod / 685ZZ & 624ZZ Bearings (or Metal)",
        notes=[
            "SCALE: 2x R. S. HEDIN (1980) / R. S. BURN (1854)  |  ALL DIMENSIONS IN INCHES",
            "DRIVETRAIN: 5 mm BRASS SHAFTS IN 8x 685ZZ  |  4 mm BRASS PINS IN 4x 624ZZ",
            "FLYWHEEL: 6.000 in OD x 0.750 in, 40 x 1/8 oz WEIGHTS (247 g, 0.400 in CLEARANCE)",
            "AIR SUPPLY: M8 x 1.25 SCREW-IN HOSE BARB (5-6 mm NEOPRENE HOSE)",
        ],
        from_model=False,
        blueprint=True,
    ),
    dict(
        part="piston",
        title="ECCENTRIC PISTON (HEDIN PART 4)",
        sheet="DWG-01 Piston",
        material="Light-Grey PLA (0.12 mm, solid) / Lathe: Brass or Cast Iron",
        notes=[
            "NOMINAL OD: 2.000 in (1.992 in FDM / 1.998 in METAL)",
            "AXLE BORE: 5.10 mm (0.201 in) PRESS ONTO 5 mm BRASS AXLE, ECCENTRICITY 0.500 in",
            "BALANCE HOLE: 1.000 in DIA AT +0.380 in OPPOSITE AXLE; 2x 0.375 in LIGHTENING HOLES",
            "AXIAL LENGTH: 1.484 in (0.016 in RUNNING CLEARANCE IN 1.500 in FRAME)",
        ],
    ),
    dict(
        part="part_a_top",
        title="CYLINDER END CAP — PART A (TOP & BOTTOM)",
        sheet="DWG-02 Cylinder Cap Part A",
        material="Brass PLA (0.12 mm, solid) / Lathe: 1.500 x 2.000 x 3.000 in Brass",
        notes=[
            "CYLINDER BORE: 2.000 in DIA SEMICIRCULAR ARCH (LATHE-BORED AS PAIR IN METAL)",
            "DEPTH: 1.500 in  |  WIDTH: 2.000 in  |  STEAM PORT: 0.250 in DIA INTO RIGHT FACE",
            "TAPS: 4x M3 SIDE FRAME TAPS + 1x M3 THRU COVER TAP (METAL: #6-32)",
        ],
    ),
    dict(
        part="frame_right",
        title="FRAME RIGHT SIDE PLATE (HEDIN PART 2)",
        sheet="DWG-03 Frame Right Plate",
        material="Brass PLA / Mill: 0.250 x 1.500 x 8.500 in Brass Flat Bar",
        notes=[
            "OVERALL: 8.500 in TALL x 1.500 in DEEP x 0.250 in THICK",
            "STEAM PORTS: 2x 0.250 in DIA AT Z = 7.680 in & 5.180 in (2.500 in APART)",
            "ECCENTRIC STRAP SLOT: 0.375 in WIDE x 3.000 in TALL (Z = 1.000..4.000 in)",
            "MOUNTING: 2x M3 CSK VALVE BLOCK HOLES, 4x M3 CBORE PART A HOLES",
        ],
    ),
    dict(
        part="valve_block",
        title="VALVE BLOCK (HEDIN PART 17)",
        sheet="DWG-04 Valve Block",
        material="Brass PLA (0.12 mm, solid) / Mill & Lathe: 1.000 x 1.250 x 3.000 in Brass",
        notes=[
            "OVERALL: 1.000 in W x 1.250 in D x 3.000 in H  |  BLIND SPOOL BORE: 0.500 in DIA",
            "PORTS: 2x 0.188 in CYLINDER PORTS (1.000 in APART), 0.313 in INTAKE, 2x 0.313 in EXHAUST",
            "INTERNAL STEAM GROOVES ON LEFT FACE: 0.250 in W x 0.125 in DEEP LINKING FRAME PORTS",
        ],
    ),
    dict(
        part="spool",
        title="SPOOL VALVE (HEDIN PART 18)",
        sheet="DWG-05 Spool Valve",
        material="Light-Grey PLA (0.12 mm, solid, brim) / Lathe: 0.500 in Drill Rod",
        notes=[
            "OD: 0.492 in FDM (0.498 in METAL) IN 0.500 in BORE  |  3.000 in TOP TO EYE CENTRE",
            "PROFILE FROM TOP: 0.240 LAND / 0.620 NECK (0.340 DIA) / 0.260 LAND / 0.620 EXHAUST FLAT",
            "EXHAUST FLAT FACES FRONT (-Y) TOWARD EXHAUST PORTS  |  4.10 mm EYE HOLE",
        ],
    ),
    dict(
        part="crank_shaft_front",
        title="CRANK BAR — 4x IDENTICAL (HEDIN PARTS 5 & 6)",
        sheet="DWG-06 Crank Bar",
        material="Light-Grey PLA (solid) / Mill: 0.375 x 0.750 in Steel Bar",
        notes=[
            "THROW: 0.750 in CENTRES  |  WIDTH: 0.750 in  |  THICKNESS: 0.375 in",
            "BORES: 5.10 mm (5 mm BRASS SHAFT) & 4.10 mm (4 mm BRASS CRANK PIN)",
            "LOCKING: RADIAL M3 x 8 SET SCREW IN TAIL (FILE SMALL FLAT ON 5 mm SHAFT)",
        ],
    ),
    dict(
        part="rod_front",
        title="CONNECTING ROD & GUIDE ARM (HEDIN PARTS 8 & 9)",
        sheet="DWG-07 Connecting Rod",
        material="Light-Grey PLA / Mill: 0.200 x 0.750 in Steel Bar",
        notes=[
            "CENTRES: 5.000 in  |  BAR: 0.375 in W x 5.0 mm THICK  |  END BOSS: 0.750 in OD",
            "CONNECTING RODS (2x): 13.10 mm POCKETS FOR 624ZZ (4 x 13 x 5 mm) BEARINGS",
            "GUIDE ARMS (2x): IDENTICAL PROFILE WITH 11.10 mm POCKETS FOR 685ZZ (5 x 11 x 5 mm)",
        ],
    ),
    dict(
        part="flywheel_bearing",
        title="ARCHED FLYWHEEL PILLOW BLOCK (HEDIN PART 13)",
        sheet="DWG-08 Flywheel Bearing",
        material="Black-Iron PLA / Mill: Cast Iron or Steel Block",
        notes=[
            "SHAFT CENTRE HEIGHT: Z = 1.400 in ABOVE BASEPLATE  |  WIDTH: 1.250 in",
            "TWIN 685ZZ (5 x 11 x 5 mm) POCKETS (11.10 mm DIA) IN FRONT FACE & 0.750 in REAR BOSS",
            "MOUNTING: 2x M3 TAPS ON UNDERSIDE AT X = +-0.3125 in  |  ZERO OVERHANGS",
        ],
    ),
]


class McpClient:
    def __init__(self, design_path):
        self.p = subprocess.Popen(
            ["solidcraft-cli", "mcp", "--headless", "--in", design_path, "--allow-any-path"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        self.mid = 0
        self._send({"jsonrpc": "2.0", "id": 0, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "shop-dwg", "version": "1"}}})
        self.p.stdout.readline()
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def call(self, cmd, params=None):
        self.mid += 1
        self._send({"jsonrpc": "2.0", "id": self.mid, "method": "tools/call",
                    "params": {"name": "call_command", "arguments": {"id": cmd, "params": params or {}}}})
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError("SolidCraft MCP closed unexpectedly")
        r = json.loads(line)
        txt = r["result"]["content"][0]["text"]
        if r["result"].get("isError"):
            return {"_error": txt}
        try:
            return json.loads(txt)
        except Exception:
            return txt

    def close(self):
        try:
            self.p.terminate()
            self.p.wait(timeout=3)
        except Exception:
            pass


def _spread_dimensions(cli, added_dims, views):
    """Set 3-decimal imperial formatting (.000 in) and fan out radial callouts so none overlap."""
    views_by_id = {v["id"]: v for v in views}
    radial_per_view = {}
    for vid, did in added_dims:
        cli.call("drawing.dimension.edit", {"dimension": did, "set": {"decimals": 3}})
        info = cli.call("drawing.dimension.inspect", {"dimension": did})
        if not isinstance(info, dict) or "_error" in info:
            continue
        rec = info.get("record", {})
        if isinstance(rec.get("kind"), dict) and "radial" in rec["kind"]:
            radial_per_view.setdefault(vid, []).append((did, info))

    # Fan radial dimension callouts cleanly around distinct compass angles around the view centre
    angles = [38, 142, 222, 318, 68, 112, 248, 292]
    for vid, dims in radial_per_view.items():
        if len(dims) < 2:
            continue
        v = views_by_id.get(vid, {})
        # View centre in sheet mm (from view.inspect)
        vi = cli.call("drawing.view.inspect", {"view": vid})
        pos = (vi.get("position_mm") if isinstance(vi, dict) else None) or v.get("position_mm") or [100.0, 100.0]
        bounds = (vi.get("bounds_mm") if isinstance(vi, dict) else None) or [pos[0] - 35, pos[1] - 35, pos[0] + 35, pos[1] + 35]
        if isinstance(bounds, list) and len(bounds) == 4:
            rad = max(bounds[2] - bounds[0], bounds[3] - bounds[1]) * 0.56 + 12.0
        else:
            rad = 46.0
        for idx, (did, _info) in enumerate(dims):
            ang = math.radians(angles[idx % len(angles)])
            tx = round(pos[0] + rad * math.cos(ang), 1)
            ty = round(pos[1] + rad * math.sin(ang), 1)
            cli.call("drawing.dimension.edit", {"dimension": did, "set": {"line_through_mm": [tx, ty]}})


def build_sheet(spec):
    part = spec["part"]
    design = os.path.join(SOLID, part + ".solidcraft")
    cli = McpClient(design)
    try:
        dwg = cli.call("drawing.create", {
            "name": spec["title"],
            "projection": "third",
            "units": "in",
            "standard_views": True,
            "first_sheet_name": spec["sheet"],
        })
        if isinstance(dwg, dict) and "_error" in dwg:
            raise RuntimeError("drawing.create failed on %s: %s" % (part, dwg["_error"]))
        sh = dwg["sheets"][0]
        views = sh["views"]
        size_mm = sh.get("size_mm", [420.0, 297.0])
        is_asm = (part == "assembly")
        added_dims = []
        for v in views:
            vid = v["id"]
            if v["kind"] == "pictorial":
                cli.call("drawing.view.edit", {"view": vid, "set": {"visual_style": "shaded_visible"}})
            else:
                # Single parts get hidden lines + center marks; full 92-part assembly stays crisp visible-only!
                cli.call("drawing.view.edit", {"view": vid, "set": {
                    "visual_style": "visible" if is_asm else "visible_hidden",
                }})
                if not is_asm:
                    cli.call("drawing.auto_center_mark.set", {"view": vid, "enabled": True})
                if spec.get("from_model", True):
                    fm = cli.call("drawing.dimension.from_model", {"view": vid})
                    if isinstance(fm, dict):
                        for item in fm.get("added", []):
                            added_dims.append((vid, item["dimension"]))
        if added_dims:
            _spread_dimensions(cli, added_dims, views)

        # Place crisp shop notes cleanly inside the upper-right open area (well inside the 10 mm border!)
        import textwrap
        raw_lines = [spec["title"], "MATERIAL: " + spec["material"], ""] + spec["notes"]
        wrapped = []
        for ln in raw_lines:
            wrapped.extend(textwrap.wrap(ln, width=58) if ln else [""])
        cap = 2.9 if is_asm else 2.2
        nx = round(size_mm[0] - (205.0 if is_asm else 160.0), 1)
        ny = round(size_mm[1] - (68.0 if is_asm else 50.0), 1)
        cli.call("drawing.note.add", {
            "anchor": {"sheet": spec["sheet"]},
            "at": [nx, ny],
            "cap_mm": cap,
            "align": "left",
            "content": "\n".join(wrapped),
        })

        png_path = os.path.join(OUT_DIR, part + ".png")
        r = cli.call("drawing.export", {
            "format": "png",
            "sheet": spec["sheet"],
            "path": png_path,
            "dpi": 160,
            "colour": "rgb",
            "paper": "white",
            "stamp": False,
        })
        if isinstance(r, dict) and "_error" in r:
            raise RuntimeError("drawing.export PNG failed on %s: %s" % (part, r["_error"]))

        if spec.get("blueprint"):
            bp_path = os.path.join(OUT_DIR, part + "_blueprint.png")
            cli.call("drawing.export", {
                "format": "png",
                "sheet": spec["sheet"],
                "path": bp_path,
                "dpi": 160,
                "colour": "rgb",
                "paper": "blueprint",
                "stamp": False,
            })

        ndims = len(r.get("dimensions", [])) if isinstance(r, dict) else 0
        print("ok    %-18s (%2d dims) -> %s" % (part, ndims, os.path.basename(png_path)), flush=True)
        return png_path
    finally:
        cli.close()


def compile_pdf(pngs):
    """Assemble all landscape SolidCraft 2D sheets into docs/SHOP_DRAWINGS.pdf via headless Chrome."""
    html_path = os.path.join(OUT_DIR, "shop_drawings.html")
    pages = []
    for png in pngs:
        pages.append('<section class="sheet"><img src="file://%s"></section>' % png)
    html = """<!doctype html><html><head><meta charset="utf-8"><style>
@page { size: 297mm 210mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #fff; }
.sheet { width: 297mm; height: 210mm; page-break-after: always; display: flex;
         align-items: center; justify-content: center; overflow: hidden; }
.sheet:last-child { page-break-after: auto; }
.sheet img { width: 100%; height: 100%; object-fit: contain; display: block; }
</style></head><body>""" + "\n".join(pages) + "</body></html>"
    with open(html_path, "w") as f:
        f.write(html)
    subprocess.run([
        "google-chrome", "--headless", "--disable-gpu", "--no-sandbox",
        "--print-to-pdf-no-header", "--print-to-pdf=" + PDF_OUT,
        "file://" + html_path,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("wrote %s (%d sheets)" % (PDF_OUT, len(pngs)), flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pngs = []
    for spec in SHEETS:
        pngs.append(build_sheet(spec))
    # Also include the classic Prussian-blue blueprint of the General Arrangement as cover sheet!
    bp = os.path.join(OUT_DIR, "assembly_blueprint.png")
    if os.path.exists(bp):
        pngs.insert(0, bp)
    compile_pdf(pngs)


if __name__ == "__main__":
    main()
