"""Printable US Letter build guide for Option B — Hackworth Radial Horizontal Cutaway Engine:

    python3 guide_render.py     render all step illustrations, hero shots & part thumbnails
    python3 guide.py            build HTML and print docs/BUILD_GUIDE.pdf via Google Chrome
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pages as gp  # noqa: E402
import valve_gear_history as vgh  # noqa: E402
from guide_pages import Doc, E, band, img, part_img, screw_key, swatch  # noqa: E402
from guide_steps import STEPS  # noqa: E402
from layout import CLAMP5, EYE, PISTON_ROD_LEN, RUN4, SHAFT_Y, VALVE_SPINDLE_LEN, WEIGHTS, WIN_X, WIN_Z  # noqa: E402

MODEL = os.path.dirname(HERE)
MODEL_NAME = os.path.basename(MODEL)
TITLE = "Hackworth Radial Horizontal Steam Engine"
gp.setup(MODEL, TITLE)

CSS = """
.map { grid-template-columns: repeat(7, 1fr); gap: 4pt }
.map .m { padding: 3pt } .map .m .pic { height: 0.66in } .map .m img { max-height: 0.66in }
.map .m .t { font-size: 6.5pt; line-height: 1.12; min-height: 15pt } .map .m .n { font-size: 8pt }
.plates { gap: 4pt }
.step { padding: 6pt 0 5pt }
.step .art { flex: 0 0 3.35in }
.step h2 { font-size: 11.2pt; margin: 0 0 4pt }
.step .txt p { font-size: 8.3pt; line-height: 1.28; margin: 0 0 3.5pt }
.chips { gap: 2.5pt; margin-bottom: 4pt }
.chip { padding: 1pt 3.5pt; font-size: 7pt }
.chip img { height: 13pt; max-width: 20pt }
.step.wide .art { flex: 0 0 2.3in }
.step.wide .lead { flex: 0 0 2.95in }
"""


def load():
    d = {}
    with open(os.path.join(gp.BUILD, "parts.txt")) as f:
        d["parts"] = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    d["title"] = {p[0]: p[1] for p in d["parts"]}
    d["kind"] = {p[0]: p[2] for p in d["parts"]}
    d["note"] = {p[0]: p[3] if len(p) > 3 else "" for p in d["parts"]}
    with open(os.path.join(gp.BUILD, "model.json")) as f:
        d["model"] = json.load(f)
    with open(os.path.join(gp.BUILD, "plates.json")) as f:
        d["engine"] = json.load(f)
    d["engine_plates"] = gp.plates(os.path.join(MODEL, "print", "%s-A1.txt" % MODEL_NAME))
    d["swatch"] = {f["name"]: f["colour"] for f in d["engine"]["filaments"]}
    d["plastic"] = {f["name"]: f["type"] for f in d["engine"]["filaments"]}
    with open(os.path.join(gp.IMG, "occ.json")) as f:
        d["occ"] = json.load(f)
    return d


def cover(doc, d, n_printed, n_screws):
    total = d["engine_plates"]["total"]
    size = gp.overall_size(d, lambda part, body: part == "base_screws")
    body = """
<div class="top">
  <div class="eyebrow">Build guide · Option B · 3D-printed · 100%% support-free · runs on air</div>
  <h1>Hackworth Radial<br>Horizontal Steam Engine</h1>
  <div class="sub">An ultra-clean educational cut-away working model with John Wesley Hackworth's 1859 radial
  reversing gear — just three moving valve-gear parts! Tilt the straight red guide slot to reverse the
  engine smoothly while watching the piston and slide valve through the window.</div>
</div>
<div class="hero"><img src="%s"></div>
<div class="facts">
  <div class="fact"><b>%d</b><span>printed parts</span></div>
  <div class="fact"><b>%d</b><span>M3 screws (3 sizes)</span></div>
  <div class="fact"><b>%s</b><span>A1 printing (%d plates)</span></div>
  <div class="fact"><b>%d × %d × %d</b><span>mm, engine</span></div>
</div>
<div class="bottom"><span>Air only: never steam. PLA softens at 60 °C.</span><span>CC BY-NC-SA 4.0</span></div>
""" % ((img("cover.png"), n_printed, n_screws,
        total["time"].replace(" min", "m").replace(" h ", "h "), total["plates"]) + tuple(size))
    doc.page(body, cls="cover", foot=False)


def flow(d):
    total = d["engine_plates"]["total"]
    return "".join('<div><b>%s</b><span>%s</span></div>' % x for x in [
        ("1 · Fit test", "print Plate 1 first"),
        ("2 · Print", "%s, %d plates" % (total["time"].replace(" min", "m").replace(" h ", "h "), total["plates"])),
        ("3 · Cut rods", "use bench-stop jig"),
        ("4 · Assemble", "%d steps, ~75 min" % len(STEPS)),
        ("5 · Set valve", "centre in window"),
        ("6 · Run", "on gentle air")])


def intro(doc, d, contents):
    toc = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), p) for t, p in contents)
    body = band("Start here", "How the engine works") + """
<div class="cols">
<div style="flex:1.3">
<img src="%s" style="width:100%%;margin:-2pt 0 6pt">
<p>Gentle air enters through the <b>M8 × 1.25 barb</b> on the bolt-on left <b>cylinder cap</b> and fills the
<b>steam chest</b>. The brass-coloured <b>slide valve</b> glides across three bridged ports, pushing the
<b>piston</b> back and forth to spin the heavy weighted <b>flywheel</b> on twin <b>685ZZ ball bearings</b>.</p>
<p>What makes <b>Option B (Hackworth Radial)</b> a marvel of mechanical elegance is its reversing gear: instead of
rocking links, weigh shafts, and lifting hangers, a single <b>eccentric arm</b> drives a brass <b>slide block</b>
up and down inside a <b>tilting straight red guide slot</b> mounted right on top of the portal arch!</p>
<p>When the red guide stands vertical (<b>Mid-gear, 0°</b>), the slide block only moves up and down and the valve
stays still. Tilt the guide <b>+24.5° (Ahead)</b> and upward motion pushes the valve right; tilt it <b>−24.5°
(Astern)</b> and the exact same upward motion pushes the valve left — an instant 180° phase flip with only
<b>three moving valve-gear parts</b>!</p>
</div>
<div style="flex:1">
<div class="box"><h3>In this guide</h3><table class="small">%s</table></div>
<div class="box tip" style="margin-top:8pt"><h3>Reading the pictures</h3>
<ul class="small">
<li>Parts added in each step appear in full colour, pulled out with an <b style="color:#f26b1d">orange arrow</b>
showing insertion direction.</li>
<li>Previously assembled parts are drawn <b>pale</b>.</li>
<li><b>Front</b> is the clear acrylic window side; <b>Left</b> is the cylinder end; <b>Right</b> is the flywheel end.</li>
</ul></div>
<div class="box warn" style="margin-top:8pt"><h3>Air only — never steam</h3>
<p class="small">PLA softens near 60 °C. A small 12 V air pump or regulated low-pressure line (3–15 kPa /
0.5–2 psi) is plenty to spin the engine briskly.</p></div>
</div>
</div>
<div class="flow">%s</div>
""" % (img("engine_front.png"), toc, flow(d))
    return doc.page(body, "How the engine works")


def history_page(doc):
    body = band("Engineering heritage · 1842–1910", "Evolution of steam-engine reversing valve gear")
    body += vgh.history_page_1("B")
    return doc.page(body, "Evolution of reversing valve gear")


GROUPS = [
    ("Cylinder, gaskets and window", ["cylinder", "cylinder_cap", "legs", "window_frame", "piston", "valve",
                                      "valve_driver", "valve_knuckle", "gland_piston", "gland_valve",
                                      "head_gasket", "window_gasket", "barb"]),
    ("Base, portal frame, pillow blocks and cranktrain", ["base", "plaque", "frame", "pedestal_front", "cap_front",
                                                          "pedestal_rear", "cap_rear", "flywheel", "flywheel_tyre",
                                                          "front_spacer", "crosshead", "conrod", "crank_web", "return_crank"]),
    ("Hackworth radial valve gear (only 4 parts!)", ["guide", "slide_block", "ecc_rod", "valve_rod"]),
    ("Calibration plate, rod stop and gasket templates", ["fit_gauge", "rod_stop", "fit_pin", "fit_bore",
                                                          "window_gasket_template", "head_gasket_template", "pto_pulley"]),
]


def cards(d, names):
    made = {p["name"]: p for p in d["engine"]["parts"]}
    items = []
    for n in names:
        if n not in made:
            continue
        fil = made[n]["filament"]
        title = d["title"].get(n, n)
        items.append((d["swatch"].get(fil, "#cccccc"), made[n].get("count", 1), part_img(n),
                      title[0].upper() + title[1:], d["plastic"].get(fil, "")))
    return gp.cards(items, cols=7)


def printed_parts(doc, d):
    body = band("What you need · 1", "The printed parts")
    body += ('<p class="muted small">Every printed part is <b>100%% support-free</b> and already oriented flat on its '
             'bed face in <code>stl/</code>. Print the <b>Fit test &amp; templates</b> plates first to dial in your exact '
             'printer clearances before printing the main engine (page {fit}).</p>')
    for title, names in GROUPS:
        body += '<div class="group">%s</div>' % E(title) + cards(d, names)
    return doc.page(body, "The printed parts")


def hardware(doc, d):
    screws, washers = gp.fastener_counts(d["model"])
    rows = []
    for spec in sorted(screws, key=screw_key):
        uses = {}
        for u in screws[spec]:
            uses[u] = uses.get(u, 0) + 1
        rows.append((spec + " button head screw", len(screws[spec]),
                     ", ".join("%s%s" % (u, " (%d)" % k if k > 1 else "") for u, k in uses.items()), None))
    rows.extend([
        ("M3 washer (7 mm across)", washers, "under the heads that hold a moving rod on, and two behind the reversing guide", None),
        ("M3 hex nut (5.5 mm across flats)", 3, "captive pockets in flywheel hub, crank web, and valve knuckle", None),
        ("Ball bearing 685ZZ (5 × 11 × 5 mm)", 2, "identical front and rear split-cap pillow blocks", "bearing_front"),
        ("Brass rod Ø5 × 50 mm", 1, "continuous crankshaft (cut using fit_gauge + rod_stop in 50 mm slot)", gp.rod_icon(5, 50)),
        ("Brass rod Ø4 × 75 mm", 1, "piston rod (cut using fit_gauge permanent 75 mm stop)", gp.rod_icon(4, 75)),
        ("Brass rod Ø4 × 62 mm", 1, "valve spindle (cut using fit_gauge + rod_stop in 62 mm slot)", gp.rod_icon(4, 62)),
        ("Clear acrylic sheet, 2 mm thick, 56 × 65 mm", 1, "plain uncut rectangle — zero holes to drill, zero angled corners!", None),
        ("Strip of 24 × 1/8 oz stick-on wheel weights", 1, "wraps whole around the 24-flat flywheel channel (10.55 × 13.24 × 4.5 mm segments)", "flywheel_weights"),
        ("M8 × 1.25 hose barb (brass or printed) + 6 mm ID silicone hose", 1, "threads into bolt-on cylinder head cap; PTFE tape seals thread", None),
        ("2 mm polyurethane round belt (optional)", "1 loop", "fits the flywheel tyre V-groove to drive the optional Watt governor or a dynamo", None),
        ("#6 × ¾ in flathead wood screws (optional)", 4, "corners of base, if mounting the engine onto a wooden display board", None),
    ])
    tr = "".join('<tr><td style="width:0.52in;padding:2pt 5pt">%s</td><td style="padding:2pt 5pt"><b>%s</b><br>'
                 '<span class="muted small">%s</span></td><td class="q">%s</td></tr>'
                 % (gp.table_picture(pic), E(t), E(w), q) for t, q, w, pic in rows)
    body = band("What you need · 2", "Hardware and supplies")
    body += '<table>%s</table>' % tr
    body += """<div class="box tip small" style="margin-top:8pt"><b>Only three M3 screw lengths, and don't leave out the washers.</b>
An M3 head (5.7 mm) is smaller than the eyes it has to hold on (5.75 to 6.35 mm). Every pivot boss stands 0.35–0.40 mm proud of its link so tightening an M3 screw bottoms cleanly on the boss shoulder
without ever pinching the link. All holes are self-tapping (Ø2.6 mm) in PLA.</div>"""
    return doc.page(body, "Hardware and supplies")


def window_svg():
    w = float(WIN_X[1] - WIN_X[0])
    h = float(WIN_Z[1] - WIN_Z[0])
    return (
        '<svg width="%gmm" height="%gmm" viewBox="0 0 %g %g" font-family="Avenir Next, Helvetica" font-size="3.0">'
        '<rect x="1" y="1" width="%g" height="%g" fill="#eef7fb" stroke="#c2261c" stroke-width="0.35"/>'
        '<text x="%g" y="%g" text-anchor="middle" font-weight="700" fill="#2c333a">Acrylic Window</text>'
        '<text x="%g" y="%g" text-anchor="middle" fill="#525b65">%g × %g × 2 mm</text>'
        '<text x="%g" y="%g" text-anchor="middle" fill="#6b737b" font-size="2.5">Plain rectangle — no holes!</text>'
        '</svg>'
    ) % (w + 2, h + 2, w + 2, h + 2, w, h, w / 2 + 1, h / 2 - 2, w / 2 + 1, h / 2 + 3, w, h, w / 2 + 1, h / 2 + 8)


def gauges(doc, d):
    screws, _ = gp.fastener_counts(d["model"])
    specs = sorted(screws, key=screw_key)
    screws_svg = gp.screws_svg(specs, lambda spec: "%d needed" % len(screws[spec]))
    bars = [
        (float(PISTON_ROD_LEN), 4, "piston rod (Ø4 × 75 mm brass)", False, []),
        (float(VALVE_SPINDLE_LEN), 4, "valve spindle (Ø4 × 62 mm brass)", False, []),
        (float(SHAFT_Y[1] - SHAFT_Y[0]), 5, "crankshaft (Ø5 × 50 mm brass)", False, []),
    ]
    body = band("What you need · 3", "Life-size gauges (1:1)")
    body += """<div class="box warn small" style="display:flex;gap:12pt;align-items:center">
<div style="flex:1"><b>Print this page at 100 %% (“Actual size”).</b> Verify the ruler measures exactly 100 mm.
(Even better: the printed <b>fit_gauge</b> + drop-in <b>rod_stop</b> on Plate 1 measures every screw and rod physically!)</div>
<div>%s</div></div>""" % gp.ruler_svg()
    body += '<h3>M3 screws, actual size</h3>' + screws_svg
    body += ('<div class="cols" style="margin-top:6pt;align-items:flex-start">'
             '<div style="flex:1.2"><h3>Brass rods (Ø4 &amp; Ø5 mm)</h3>%s'
             '<div class="box small" style="margin-top:6pt"><h3>Tools needed</h3><ul>'
             '<li>2 mm hex key (standard straight L-key reaches every screw!)</li>'
             '<li>Razor saw or oscillating saw + fine flat file to deburr rod ends</li>'
             '<li>Utility knife &amp; punch (only if hand-cutting gaskets instead of TPU)</li>'
             '<li>Thin oil, silicone grease, PTFE tape, and a drop of CA glue</li></ul></div></div>'
             '<div style="flex:0.85"><h3>Acrylic window (actual size)</h3>%s</div></div>'
             % (gp.rods_svg(bars), window_svg()))
    return doc.page(body, "Life-size gauges")


def printing_page(doc, d):
    pl = d["engine_plates"]
    made = {p["name"]: p for p in d["engine"]["parts"]}
    rows = []
    for p in pl["plates"]:
        names = [n for n in p["parts"] if not re.match(r"\(\d+\)$", n)]
        what = ", ".join(d["title"].get(n, n).lower() for n in names)
        fils = sorted({made[n]["filament"] for n in names if n in made})
        f0 = fils[0] if fils else "Steel grey"
        rows.append('<tr><td class="q">%d</td><td class="nw">%s<b>%s</b></td><td class="small">%s</td>'
                    '<td class="q">%s</td><td class="q">%d g</td></tr>'
                    % (p["n"], swatch(d["swatch"].get(f0, "#999")), E(p["name"]),
                       E(what[0].upper() + what[1:]), p["time"], p["g"]))
    t = pl["total"]
    rows.append('<tr><td></td><td><b>All %d plates (A1 color pack)</b></td><td class="small muted">Also in print/: '
                '6-plate P3C-mixed &amp; 3-plate packed-A1 prototype pack</td><td class="q">%s</td><td class="q">%d g</td></tr>'
                % (t["plates"], t["time"], t["g"]))
    body = band("Before you build · 1", "Printing the parts")
    body += """<p class="small">Three ready-to-slice Bambu Studio projects live in <code>print/</code>:
<b>A1</b> (9 plates, 1 colour per plate, shown below), <b>P3C-mixed</b> (6 multi-colour plates), and
<b>packed-A1</b> (3 densely packed single-colour prototype plates, ~12 h 15 m). Every single part prints
<b>100 %% support-free</b> with zero PETG interface needed.</p>
<table><tr><th class="q">#</th><th>Plate</th><th>Parts</th><th class="q">Time</th><th class="q">Plastic</th></tr>%s</table>
%s
""" % ("".join(rows), gp.plates_strip(os.path.join(MODEL, "print", "%s-A1.svg" % MODEL_NAME),
                                      [p["name"] for p in pl["plates"]], cols=5))
    return doc.page(body, "Printing the parts")


def fit_page(doc, d):
    body = band("Before you build · 2", "Zero-reamer fit test & bench-stop rod jig")
    body += """<p class="small">Print the <b>Fit test &amp; templates</b> plates first (~2 h, 67 g). Every critical clearance is
tested physically with graded holes engraved with their exact diameters — if a neighbouring step feels smoother on your
printer, put that number in <code>fits.json</code> and run <code>./build.sh</code> instead of fighting tight holes with a reamer!</p>
<table>
  <tr><th>Feature</th><th>What to test</th><th>Target feel &amp; <code>fits.json</code> key</th></tr>
  <tr><td><b>EYE row</b> + loose <code>fit_pin</code></td>
      <td>Pick up <code>fit_pin</code> and spin it in all 4 engraved diameters around %.2f mm.</td>
      <td>Spins effortlessly with zero rattle → set <code>eye_d</code>.</td></tr>
  <tr><td><b>5C &amp; 4R rows</b></td>
      <td>Test your 5 mm brass shaft in <code>5C</code> (around %.2f mm) and 4 mm rod in <code>4R</code> (around %.2f mm).</td>
      <td>5C slides snugly for clamping (<code>rod5_clamp_d</code>); 4R glides freely (<code>rod4_run_d</code>).</td></tr>
  <tr><td><b>685ZZ pockets</b></td>
      <td>Press a 685ZZ bearing into <code>-.08</code>, <code>685ZZ</code>, and <code>+.08</code>; push out from behind.</td>
      <td>Firm thumb press, zero play → adjust <code>bearing_fit</code>.</td></tr>
  <tr><td><b><code>fit_bore</code> + <code>piston</code></b></td>
      <td>Drop Plate 1's <code>piston</code> (flat face aligned) straight through the 0.12 mm cutaway test ring.</td>
      <td>Glides smoothly under light finger push → adjust <code>piston_gap</code>.</td></tr>
  <tr><td><b>Front V-grooves</b></td>
      <td>Lay any M3 × 8, M3 × 12, M3 × 16, or #6 × ¾ in screw perpendicular to the front edge.</td>
      <td>Hook head against front edge to verify length; slides straight off with a fingertip!</td></tr>
  <tr><td><b>Back rod V-trough + <code>rod_stop</code></b></td>
      <td>Lay stock 4 mm or 5 mm brass rod in the open-ended 90° V-trough exiting off the right edge.</td>
      <td><b>75 mm:</b> push left against permanent end wall. <b>62 &amp; 50 mm:</b> drop the T-shaped <code>rod_stop</code> into the 62 or 50 slot, push rod firmly left, and score flush against the right edge of the block!</td></tr>
  <tr><td><b>Gasket templates</b></td>
      <td>Skip TPU by tracing <code>window_gasket_template</code> &amp; <code>head_gasket_template</code> onto thin rubber/card.</td>
      <td>Cut inner window opening through the 4 knife slots, then snip the tiny bridges; punch 5 head bolts + inlet.</td></tr>
</table>
""" % (float(EYE), float(CLAMP5), float(RUN4))
    return doc.page(body, "Fit test and rod scoring jig")


def timing_and_running(doc):
    body = band("Finishing up", "Setting the valve, running, and optional governor")
    body += """
<div class="cols">
<div style="flex:1.15">
<div class="box"><h3>1 · Setting the valve timing (2 minutes)</h3>
<ol class="small">
  <li>Snap the red <b>tilting Hackworth guide</b> straight vertical into <b>Mid-gear (0°)</b>.</li>
  <li>Spin the flywheel a full turn: the brass slide block rides straight up and down the vertical slot while the
      valve rod stays nearly stationary.</li>
  <li>With the <b>valve knuckle</b> clamp screw slightly loose, slide the 4 mm valve spindle left or right until the
      brass slide valve sits <b>dead centred over the middle exhaust port</b>, covering both outer steam ports equally.</li>
  <li>Tighten the <b>M3 × 8</b> valve knuckle clamp screw firmly onto the captive M3 nut.</li>
  <li>Tilt the red guide to <b>Ahead (+24.5°)</b> and spin the flywheel by hand: when the piston is at left dead centre,
      the left port just begins to open. Tilt to <b>Astern (−24.5°)</b>: the right port opens instead!</li>
</ol></div>

<div class="box tip" style="margin-top:8pt"><h3>2 · First run on gentle air</h3>
<ul class="small">
  <li>Connect a 6 mm ID soft silicone hose from a gentle air pump (or regulated air line turned down to 3–10 kPa /
      0.5–1.5 psi) to the M8 × 1.25 inlet barb.</li>
  <li>Snap the guide to <b>Ahead</b>, apply gentle air, and give the flywheel a light flick if needed.</li>
  <li>Swing the red guide smoothly across <b>Mid-gear</b> (stops) to <b>Astern</b> — watch how effortlessly the
      straight tilted slot reverses the whole engine!</li>
</ul></div>
</div>

<div style="flex:1">
<img src="%s" style="width:100%%;margin-bottom:6pt">
<div class="box"><h3>3 · Adding the modular Watt Flyball Governor</h3>
<p class="small">The rear top deck of your bedplate already includes two standard tapped <b>M3 governor mounting
bosses</b> (28 mm apart), and your 5 mm brass crankshaft projects behind the rear bearing.</p>
<p class="small">Build the standalone <code>governors/watt-flyball/</code> module, slip its PTO belt pulley onto the
rear shaft tail (or drive it off the flywheel's 2 mm PU belt groove!), bolt the governor stand to the rear bosses, and
route the air hose through the governor's spool throttle valve!</p></div>

<div class="box warn" style="margin-top:8pt"><h3>Troubleshooting</h3>
<ul class="small">
  <li><b>Slide block feels sticky:</b> Add a tiny smear of silicone grease inside the red guide slot and verify
      <code>EYE</code> clearances on <code>fit_gauge</code>.</li>
  <li><b>Runs one way only:</b> Valve isn't centred on the middle exhaust port — loosen valve knuckle and re-centre.</li>
  <li><b>Hisses heavily / low torque:</b> Verify the acrylic sits <i>directly</i> on the greased cylinder face (cushion gasket <i>in front</i> of glass), check the head cap is dead coplanar with the cylinder face, and grease the piston's labyrinth grooves + valve front face.</li>
</ul></div>
</div>
</div>
""" % img("valve_gear.png")
    return doc.page(body, "Setting the valve and running")


def main():
    d = load()
    n_printed = sum(1 for _, _, k, _ in d["parts"] if k == "print")
    screws, _ = gp.fastener_counts(d["model"])
    n_screws = sum(len(v) for v in screws.values())

    doc = Doc(CSS)
    toc = []

    def build_all(contents):
        doc.pages.clear()
        cover(doc, d, n_printed, n_screws)
        refs = {}
        p_intro = intro(doc, d, contents)
        p_hist = history_page(doc)
        p_parts = printed_parts(doc, d)
        p_hw = hardware(doc, d)
        p_gauges = gauges(doc, d)
        p_print = printing_page(doc, d)
        p_fit = fit_page(doc, d)
        refs["{plates}"] = p_print
        refs["{fit}"] = p_fit
        need = gp.need_list(d, STEPS, lambda n, d: d["title"].get(n, n))
        numbers = {s["id"]: i + 1 for i, s in enumerate(STEPS)}
        p_asm = gp.step_pages(doc, STEPS, numbers, need, section="Assembly")
        p_run = timing_and_running(doc)
        return [
            ("How the engine works", p_intro),
            ("Evolution of reversing valve gear (1842–1910)", p_hist),
            ("The printed parts", p_parts),
            ("Hardware and supplies", p_hw),
            ("Life-size gauges (1:1)", p_gauges),
            ("Printing the parts", p_print),
            ("Fit test & bench-stop rod jig", p_fit),
            ("Step-by-step assembly (%d steps)" % len(STEPS), p_asm),
            ("Setting the valve, running & governor", p_run),
        ], refs

    toc, _ = build_all([("—", "")] * 9)
    toc, refs = build_all(toc)
    gp.write_pdf(doc, refs)


if __name__ == "__main__":
    main()
