"""Printable illustrated build guide: docs/BUILD_GUIDE.pdf (US Letter booklet with a SolidCraft picture
for every step, matching the format of the other steam engines in this repository).

    python3 guide_render.py                      render every picture into scripts/build/guide/
    CHROME=/usr/bin/google-chrome python3 guide.py   lay out HTML and print docs/BUILD_GUIDE.pdf

Reads build/parts.txt, build/model.json, build/plates.json (and build/plates.txt if .3mf plates have
been sliced), build/guide/occ.json, and layout.py so every count, dimension, and life-size gauge stays
in sync with the CAD model.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
sys.path.insert(0, HERE)

# Auto-detect Google Chrome on Linux if CHROME is not set
if not os.environ.get("CHROME"):
    for _cand in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if os.path.exists(_cand):
            os.environ["CHROME"] = _cand
            break

import guide_pages as gp  # noqa: E402
from guide_pages import Doc, E, band, img, part_img, screw_key, swatch  # noqa: E402
from guide_steps import BENCH, ENGINE, source  # noqa: E402
import layout as g  # noqa: E402

MODEL = os.path.dirname(HERE)
TITLE = "Eccentric-Piston Steam Engine (2× Imperial)"
gp.setup(MODEL, TITLE, source)

CSS = """
.map { grid-template-columns: repeat(6, 1fr); gap: 5pt }
.map .m { padding: 3pt } .map .m .pic { height: 0.88in } .map .m img { max-height: 0.88in }
.map .m .t { font-size: 7.0pt; line-height: 1.15; min-height: 18pt } .map .m .n { font-size: 8.5pt }
.phase { margin-top: 4pt }
.jobs td, .jobs th { padding: 2.5pt 5pt } .jobs td { font-size: 8.3pt; line-height: 1.22 }
.jobs td img { height: 0.34in; max-width: 0.48in; object-fit: contain; vertical-align: middle }
.grid { gap: 4.5pt }
.card { padding: 3.5pt } .card .pic { height: 0.54in } .card img { max-height: 0.54in }
.card .nm { font-size: 7.0pt; line-height: 1.14; min-height: 22pt }
.card .dim { display: block; font-size: 6.1pt; color: #5b6570; font-weight: 500; margin-top: 1pt }
.step.wide .art { max-height: 1.35in } .step.wide .art img { max-height: 1.35in }
.step.wide .lead { flex: 1.3 } .step.wide .chip { font-size: 7.0pt; padding: 1pt 4pt } .step.wide .chip img { height: 11pt }
.half { padding: 10pt 0 0 }
.dwg-hero { border: 0.6pt solid #cfd6dd; border-radius: 5pt; overflow: hidden; margin: 4pt 0 6pt; background: #143667 }
.dwg-hero img { width: 100%; display: block }
.dwg-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; margin-top: 4pt }
.dwg-tile { border: 0.6pt solid #cfd6dd; border-radius: 5pt; padding: 4pt; background: #fff }
.dwg-tile img { width: 100%; display: block; border-radius: 3pt }
.dwg-tile .cap { font-size: 7.4pt; color: #374151; margin-top: 3pt; text-align: center }
"""


def load_data():
    """Load generator outputs cleanly, working both before and after .3mf plate slicing."""
    build = os.path.join(MODEL, "scripts", "build")
    d = {}
    with open(os.path.join(build, "parts.txt")) as f:
        d["parts"] = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    d["title"] = {p[0]: p[1] for p in d["parts"]}
    d["kind"] = {p[0]: p[2] for p in d["parts"]}
    d["note"] = {p[0]: p[3] if len(p) > 3 else "" for p in d["parts"]}
    with open(os.path.join(build, "model.json")) as f:
        d["model"] = json.load(f)
    with open(os.path.join(build, "plates.json")) as f:
        d["engine"] = json.load(f)
    plates_txt = os.path.join(build, "plates.txt")
    d["engine_plates"] = gp.plates(plates_txt) if os.path.exists(plates_txt) else None
    d["swatch"] = {f["name"]: f["colour"] for f in d["engine"]["filaments"]}
    d["plastic"] = {f["name"]: f["type"] for f in d["engine"]["filaments"]}
    with open(os.path.join(build, "guide", "occ.json")) as f:
        d["occ"] = json.load(f)
    return d


def plain(title):
    if title.startswith("Crank, "):
        return "Crank bar"
    if title.startswith("Crankpin cap, "):
        return "Crankpin cap"
    if title.startswith("Crankshaft 685ZZ") or title.startswith("Arm 685ZZ") or title.startswith("Flywheel 685ZZ"):
        return "685ZZ bearing (5×11×5)"
    if title.startswith("Rod 624ZZ"):
        return "624ZZ bearing (4×13×5)"
    if title.startswith("Crank pin, shaft back"):
        return "Long drive pin"
    if title.startswith("Crank pin, "):
        return "Short crank pin"
    for sfx in (", front", ", back", ", shaft front", ", axle front", ", axle back",
                ", lever mid", ", spool eye", ", strap end"):
        if title.endswith(sfx):
            return title[:-len(sfx)]
    return title


# Concise key dimensions (imperial + mm) displayed directly on every printed part card!
PART_DIMS = {
    "sub_base": "4.25×9.38×3/8 in",
    "plaque": "3.46×0.96×0.08 in",
    "stand_front": "3.80×1.75×1/2 in",
    "baseplate": "3.00×6.38×1/4 in",
    "frame_left": "1.50×8.50×1/4 in",
    "frame_right": "1.50×8.50×1/4 in",
    "part_a_top": "Ø2.00 bore · 1.50 in",
    "part_a_bot": "Ø2.00 bore · 1.50 in",
    "cover_front": "2.50×3.86×1/4 in",
    "cover_back": "2.50×3.86×1/4 in",
    "bearing_front": "2.50×1.00 · 685ZZ",
    "flywheel_bearing": "1.25×2.01 · 2×685ZZ",
    "piston": "Ø2.00×1.48 in",
    "crank_shaft_front": "0.75 throw · Ø5/Ø4",
    "arm_front": "5.00 ctr · 2×685ZZ",
    "rod_front": "5.00 ctr · 2×624ZZ",
    "pin_cover": "Ø9.5×3.2 mm cap",
    "spacer_shaft": "Ø7.0×1.6 mm (685)",
    "spacer_pin": "Ø6.2×1.6 mm (624)",
    "coupling": "Ø2.50×1.50 in",
    "flywheel": "Ø5.76×1.00 in hub",
    "tyre": "Ø6.00×0.75 in",
    "valve_block": "1.00×1.25×3.00 in",
    "spool": "Ø0.49×3.19 in",
    "steam_connection": "1.25×1.00 · M8×1.25",
    "barb": "M7.6 · 5–6 mm hose",
    "bracket": "1.25×0.98×0.38 in",
    "link": "0.64 ctr × 1/4 in",
    "lever_front": "0.75/0.62×1/8 in",
    "strap": "3.32 ctr × 1/4 in",
    "eccentric": "Ø1.25 · 7/32 off",
    "fit_test": "6.20×2.60×0.30 in",
    "acrylic_jig": "2.50×3.86×6 mm",
}


def where(f):
    return {
        ("baseplate", "baseplate to stand screw"): "brass baseplate to Victorian legs",
        ("sub_base", "sub-base to stand screw"): "flat PLA sub-base to Victorian legs (flush)",
        ("cover_front", "cover screw"): "front cylinder cover",
        ("cover_back", "cover screw"): "back cylinder cover",
        ("bearing_front", "bearing screw"): "front crankshaft bearing",
        ("bearing_back", "bearing screw"): "back crankshaft bearing",
        ("crank_shaft_front", "crank set screw"): "crank bar tail set screws",
        ("crank_shaft_back", "crank set screw"): "crank bar tail set screws",
        ("crank_axle_front", "crank set screw"): "crank bar tail set screws",
        ("crank_axle_back", "crank set screw"): "crank bar tail set screws",
        ("eccentric", "eccentric set screw"): "eccentric disc set screw",
        ("coupling", "coupling set screw"): "coupling recessed set screw",
        ("flywheel", "flywheel set screw"): "flywheel hub set screw",
        ("bracket", "bracket screw"): "valve bracket",
        ("steam_connection", "steam connection screw"): "steam connection flange",
    }.get((f["host"], f["use"]), f["use"])


def brass_rods():
    """All brass rods to cut for the FDM build: (dia_mm, length_mm, short_label, qty)."""
    return [
        (5, 104.0, "flywheel shaft (runs in twin 685ZZ)", 1),
        (5, 86.0, "crankshaft & piston axle (685ZZ)", 2),
        (4, 27.0, "long rear drive pin (624ZZ -> coupling)", 1),
        (4, 19.0, "valve bracket fork pivot pin", 1),
        (4, 18.0, "short crank pins (624ZZ)", 3),
        (4, 16.0, "bell-crank lever pivot pins", 3),
        (3, 12.0, "crankshaft bearing alignment dowels", 4),
    ]


# --- Pages --------------------------------------------------------------------------------------------

def cover(doc, d, n_printed, n_screws):
    size = gp.overall_size(d)
    body = """
<div class="top">
  <div class="eyebrow">Build guide · 2× Imperial · 3D-printed &amp; machinable · runs on air</div>
  <h1>Eccentric-Piston<br>Steam Engine</h1>
  <div class="sub">Robert S. Hedin's 1980 “Unusual Steam Engine” (from Robert Scott Burn, London 1854),
  scaled 2× in clean imperial fractions on Victorian cast-iron stand legs with a 6 in weighted flywheel
  and clear front cylinder cover.</div>
</div>
<div class="hero"><img src="%s"></div>
<div class="facts">
  <div class="fact"><b>%d</b><span>printed pieces</span></div>
  <div class="fact"><b>12</b><span>685ZZ &amp; 624ZZ</span></div>
  <div class="fact"><b>%d × ⅛ oz</b><span>wheel weights</span></div>
  <div class="fact"><b>%d × %d × %d</b><span>mm overall</span></div>
</div>
<div class="bottom"><span>Air only for PLA (softens at 60 °C) · 2D Shop Drawings in docs/SHOP_DRAWINGS.pdf</span><span>CC BY-NC-SA 4.0</span></div>
""" % ((img("cover.png"), n_printed, int(g.WEIGHTS)) + tuple(size))
    doc.page(body, cls="cover", foot=False)


def flow():
    return "".join('<div><b>%s</b><span>%s</span></div>' % x for x in [
        ("1 · Fit test", "coupon + barb + jig"),
        ("2 · Print", "no supports (except barb)"),
        ("3 · Prepare", "cut rods, tap, lap spool"),
        ("4 · Bench", "steps A to D"),
        ("5 · Assemble", "steps 1 to 14"),
        ("6 · Run", "5–6 mm air hose"),
    ])


def intro(doc, d, contents):
    toc = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), p) for t, p in contents)
    body = band("Start here", "How the engine works") + """
<div class="cols">
<div style="flex:1.22">
<img src="%s" style="width:100%%;max-height:2.75in;object-fit:contain;margin:-4pt 0 4pt">
<p>The <b>piston</b> is a 2.00 in disc that both rotates and oscillates inside a rectangular chamber
(2.00 × 3.12 in). Its <b>5 mm brass axle</b> is offset 0.500 in from the piston's centre and rides in a
slim 0.250 in wide, 5.00 in radius curved slot in both cylinder covers.</p>
<p>Two ball-bearing <b>guide arms</b> (<b>685ZZ</b>) pivot on the 5 mm brass crankshaft to keep the axle centred
on the slot arc, while four identical phased <b>cranks</b> (90° apart front-to-back, 45° to the piston's
eccentricity), solid <b>4 mm brass crank pins</b>, and two ball-bearing <b>connecting rods</b> (<b>624ZZ</b>)
form a low-friction dual parallelogram drive with zero dead centres.</p>
<p>An <b>eccentric</b> inside the lower frame drives a flat straight <b>eccentric strap</b> out through
the right frame slot into a hanging <b>fulcrum link</b> and triangular <b>bell-crank lever pair</b>,
which slides the 1/2 in <b>spool valve</b> vertically to admit and exhaust air alternately above and
below the piston. The red 6 in <b>flywheel</b> carries 40 stick-on steel wheel weights (247 g total)
on twin <b>685ZZ</b> bearings for smooth low-speed running.</p>
<div class="box" style="margin-top:6pt"><h3>Two ways to build it + 2D Shop Drawings</h3>
<p class="small">Every base dimension is an exact <b>2× imperial fraction</b> (1/4 in plates, 2.00 in bore,
5.00 in rods, 6.00 in flywheel). Print it first on a Bambu Lab A1 with metric M3/M4 screws, 3/4/5 mm brass rod,
and your 685ZZ/624ZZ bearing kit — or machine it in metal using <code>FITS=../fits-metal.json</code> and the
dimensioned 2D shop drawings on pages {dwg} (and full 10-sheet <code>docs/SHOP_DRAWINGS.pdf</code>).</p></div>
</div>
<div style="flex:1">
<div class="box"><h3>In this guide</h3><table class="small">%s</table></div>
<div class="box tip" style="margin-top:8pt"><h3>Reading the pictures</h3>
<ul class="small">
<li>Parts added in each step are drawn in colour, pulled out along their assembly path, with an
<b style="color:#f26b1d">orange arrow</b> showing which way they go in.</li>
<li>Parts fitted in earlier steps are drawn <b>pale</b> (the clear front cylinder cover stays see-through).</li>
<li><b>Front</b> is the side with the clear cover; <b>back</b> is the coupling and red flywheel;
<b>right</b> is the valve block and hose barb.</li>
</ul></div>
<div class="box warn" style="margin-top:8pt"><h3>Air only in PLA</h3>
<p class="small">PLA softens around 60 °C — never run live steam through a printed engine. Connect a 5–6 mm
soft neoprene hose from the repo's printed air compressor (or a regulated supply at 0.5–3 psi / 3–20 kPa)
straight onto the screw-in brass hose barb.</p></div>
</div>
</div>
<div class="flow">%s</div>
""" % (img("engine_front.png"), toc, flow())
    return doc.page(body, "How the engine works")


GROUPS_1 = [
    ("Stand, base and frame", ["sub_base", "plaque", "stand_front", "baseplate",
                               "frame_left", "frame_right", "part_a_top", "part_a_bot",
                               "cover_front", "cover_back", "bearing_front", "flywheel_bearing"]),
    ("Piston, cranks, rods and flywheel", ["piston", "crank_shaft_front",
                                           "arm_front", "rod_front", "pin_cover",
                                           "spacer_shaft", "spacer_pin", "coupling",
                                           "flywheel", "tyre"]),
]
GROUPS_2 = [
    ("Valve gear and air connection", ["valve_block", "spool", "steam_connection", "barb",
                                       "bracket", "link", "lever_front", "strap", "eccentric"]),
    ("Print these first: fit test and 2 mm acrylic cover jig", ["fit_test", "acrylic_jig"]),
]


def _cards(d, names):
    """Render part cards with colour swatch, qty, SolidCraft thumbnail, title, AND key dimensions."""
    made = {p["name"]: p for p in d["engine"]["parts"]}
    out = []
    for n in names:
        if n not in made:
            continue
        k = made[n].get("count", 1)
        fil = made[n]["filament"]
        dim = PART_DIMS.get(n, "")
        title = plain(d["title"].get(n, n))
        out.append(
            '<div class="card">%s<span class="fil">%s</span><span class="qty">%d×</span>'
            '<div class="pic"><img src="%s"></div>'
            '<div class="nm">%s%s</div></div>'
            % (swatch(d["swatch"][fil]), E(d["plastic"][fil]), k, part_img(n), E(title),
               '<span class="dim">%s</span>' % E(dim) if dim else "")
        )
    return '<div class="grid typed">%s</div>' % "".join(out)


def printed_parts(doc, d):
    body = band("What you need · 1", "The printed parts")
    body += ('<p class="muted small">Every printed design, with the quantity needed and suggested filament. '
             'All STLs in <code>stl/</code> are already lying on their print face and print <b>without supports</b> '
             '(except <code>barb</code>, which prints on a hex flat with light support under its ridges so layers '
             'run lengthwise). For a crystal-clear cylinder window, cut <b>2 mm acrylic (Lucite)</b> using '
             '<code>acrylic_jig.stl</code> or the 1:1 paper template on page {acrylic}.</p>')
    for title, names in GROUPS_1:
        body += '<div class="group">%s</div>' % E(title) + _cards(d, names)
    p1 = doc.page(body, "The printed parts")

    body2 = band("What you need · 1 (continued)", "Valve gear, fit test & acrylic jig")
    for title, names in GROUPS_2:
        body2 += '<div class="group">%s</div>' % E(title) + _cards(d, names)
    body2 += """<div class="box tip" style="margin-top:10pt"><h3>Print the Fit Test plate first</h3>
<p class="small">Print <code>fit_test.stl</code>, <code>barb.stl</code>, and (if using 2 mm acrylic)
<code>acrylic_jig.stl</code> first in 0.12 mm layers, 100 %% infill. Verify every shaft, pivot pin, screw,
and the threaded M8 × 1.25 barb socket before committing filament to the main engine (page {fit}).</p></div>
<div class="box" style="margin-top:8pt"><h3>Imperial metal-shop path (Seneca Star 10 in lathe / mill)</h3>
<p class="small">Every base part uses standard imperial stock: 1/4 in brass flat bar for the frame plates,
covers, arms, rods, and strap; a 1-1/2 × 2 × 3 in brass block bored 2.000 in ID for the two Part A caps;
2 in steel bar for the piston; 1/2 in drill rod for the crankshaft, axle, and spool; 3/8 in drill rod for
crank pins and flywheel shaft; 1 × 1-1/4 × 3 in brass for the valve block; 2-1/2 in steel for the coupling;
and a solid 6 in steel or cast-iron flywheel. Run <code>FITS=../fits-metal.json ./build.sh</code> for tight
.001–.002 in clearances and imperial #6-32 / #8-32 / 5/32 in hardware bores.</p></div>"""
    doc.page(body2, "The printed parts")
    return p1


def hardware(doc, d):
    screws, _ = gp.fastener_counts(d["model"], use=where)
    # Add the unmodelled structural frame/baseplate M3 screws (documented in PRINT_AND_ASSEMBLY.md)
    extra_m3 = [
        ("M3 × 12", 8, "frame side plates into Part A top & bottom caps"),
        ("M3 × 12", 4, "baseplate underside into frame legs"),
        ("M3 × 12", 2, "baseplate underside into flywheel bearing"),
        ("M3 × 12 flat-head", 2, "inner right frame wall into valve block (flush)"),
    ]
    rows = []
    for spec in sorted(screws, key=screw_key):
        uses = {}
        for u in screws[spec]:
            uses[u] = uses.get(u, 0) + 1
        rows.append((spec + " socket-head cap screw", len(screws[spec]),
                     ", ".join("%s%s" % (u, " (%d)" % k if k > 1 else "") for u, k in uses.items()), None))
    for spec, qty, desc in extra_m3:
        rows.append((spec + " screw", qty, desc, None))
    rows.append(("685ZZ shielded ball bearings (5 × 11 × 5 mm)", "8 pcs",
                 "2 crankshaft bearings, 4 guide arms, 2 flywheel bearing (from your 693/623/624/685/687/627 kit)",
                 "brg_crank_front"))
    rows.append(("624ZZ shielded ball bearings (4 × 13 × 5 mm)", "4 pcs",
                 "connecting rod crank-pin ends, 2 per rod (from the same kit)",
                 "brg_rod_f_bot"))
    rows.append(("Brass rod Ø5 mm (main shafts)", "276 mm total",
                 "2 × 86 mm (crankshaft & piston axle), 1 × 104 mm (flywheel shaft) — run in 685ZZ bearings",
                 gp.rod_icon(5, 104)))
    rows.append(("Brass rod Ø4 mm (crank & valve pins)", "148 mm total",
                 "3 × 18 mm short crank pins, 1 × 27 mm drive pin, 1 × 19 mm bracket pin, 3 × 16 mm lever pins",
                 gp.rod_icon(4, 27)))
    rows.append(("Brass rod Ø3 mm (bearing dowels)", "48 mm total",
                 "4 × 12 mm crankshaft bearing alignment dowels (metal path: 1/8 in dowel pins)",
                 gp.rod_icon(3, 12)))
    rows.append(("Stick-on steel wheel weights, 1/8 oz segments", "%d segments" % int(g.WEIGHTS),
                 "5.0 oz / 142 g in the 6 in flywheel rim (1 strip of 24 + 16; leave joined on backing tape)",
                 "flywheel_weights"))
    rows.append(("Soft neoprene air hose, 5–6 mm ID", "as needed",
                 "pushes onto the screw-in M8 × 1.25 hose barb from the repo's air compressor", None))
    rows.append(("2 mm clear acrylic (Lucite) sheet (optional)", "70 × 105 mm",
                 "crystal-clear alternative to printed cover_front; cut & drill using acrylic_jig.stl (page {acrylic})",
                 None))
    rows.append(("Supplies", "", "CA glue (piston axle, crank pins & caps), PTFE tape (barb), light oil & silicone grease", None))

    tr = "".join(
        '<tr><td style="width:0.52in;padding:1.5pt 4pt">%s</td>'
        '<td style="padding:1.5pt 4pt"><b>%s</b><br><span class="muted small">%s</span></td>'
        '<td class="q nw">%s</td></tr>' % (gp.table_picture(pic), E(t), E(w), q)
        for t, q, w, pic in rows
    )
    body = band("What you need · 2", "Hardware and supplies")
    body += '<table>%s</table>' % tr
    return doc.page(body, "Hardware and supplies")


def screws_gauge_svg():
    """Life-size 1:1 SVG gauge for all M3 & M4 socket-head cap and flat-head countersunk screws."""
    # (label, dia_mm, length_mm, is_csk, caption)
    items = [
        ("M3 × 8",  3.0,  8.0, False, "4 (cranks)"),
        ("M3 × 10", 3.0, 10.0, False, "8 (valve/ecc/fly)"),
        ("M3 × 12", 3.0, 12.0, False, "30 (frame/base)"),
        ("M3 × 12", 3.0, 12.0, True,  "2 flat (valve)"),
        ("M3 × 20", 3.0, 20.0, False, "1 (coupling)"),
        ("M4 × 12", 4.0, 12.0, False, "4 (stand legs)"),
        ("M4 × 16", 4.0, 16.0, True,  "4 flat (sub-base)"),
    ]
    W, H = 190.0, 44.0
    s = ['<svg width="%.0fmm" height="%.0fmm" viewBox="0 0 %.0f %.0f" '
         'font-family="Avenir Next, Helvetica, sans-serif" font-size="2.4">' % (W, H, W, H)]
    xs = [14.0 + i * 27.0 for i in range(len(items))]
    y_top = 6.0
    for x, (lbl, d, L, csk, cap) in zip(xs, items):
        if csk:
            # ISO 10642 flat-head countersunk: length L is OVERALL from top of flush head to tip
            hd = 2.0 * d          # 6.0 mm (M3) / 8.0 mm (M4)
            hh = 0.55 * d         # 1.65 mm (M3) / 2.20 mm (M4)
            s.append('<path d="M %.2f %.2f h %.2f l %.2f %.2f h %.2f z" fill="#c9ced3" stroke="#3a4046" stroke-width="0.22"/>'
                     % (x - hd / 2, y_top, hd, -(hd - d) / 2, hh, -d))
            shank_y = y_top + hh
            shank_l = L - hh
            y_tip = y_top + L
        else:
            # ISO 4762 socket-head cap screw: length L is UNDER the head
            hd = 5.5 if d == 3.0 else 7.0
            hh = 3.0 if d == 3.0 else 4.0
            s.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="0.4" fill="#c9ced3" stroke="#3a4046" stroke-width="0.22"/>'
                     % (x - hd / 2, y_top, hd, hh))
            shank_y = y_top + hh
            shank_l = L
            y_tip = shank_y + shank_l
        # Threaded shank
        s.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#dfe3e6" stroke="#3a4046" stroke-width="0.22"/>'
                 % (x - d / 2, shank_y, d, shank_l))
        pitch = 0.5 if d == 3.0 else 0.7
        yy = shank_y + 0.45
        while yy < y_tip - 0.3:
            s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#7d848a" stroke-width="0.13"/>'
                     % (x - d / 2, yy, x + d / 2, yy + pitch * 0.45))
            yy += pitch
        # Crisp measurement ticks & labels below tip
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-weight="700" font-size="2.8">%s</text>'
                 % (x, y_tip + 4.8, lbl))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6b737b" font-size="2.2">%s</text>'
                 % (x, y_tip + 8.0, cap))
    s.append('</svg>')
    return "".join(s)


def gauges(doc, d):
    screws_svg = screws_gauge_svg()
    bars = [(ln, dia, "%s%s" % (what, " (cut %d)" % k if k > 1 else ""), False, [])
            for dia, ln, what, k in brass_rods()]
    body = band("What you need · 3", "Life-size screw & brass rod gauges")
    body += """<div class="box warn small" style="display:flex;gap:12pt;align-items:center">
<div style="flex:1"><b>Print at 100 %% (“Actual size”, never “Fit to page”).</b> Verify the ruler measures
exactly 100 mm before cutting rods or using the 1:1 acrylic template on the next page.</div>
<div>%s</div></div>""" % gp.ruler_svg()
    body += ('<h3>Metric cap &amp; flat-head screws, actual size</h3><p class="small muted">Lay screws against the '
             'drawings (cap screws are measured under the head; flat-head countersunk screws are measured overall).</p>'
             + screws_svg)
    body += ('<h3>Brass rod cutting gauges (5 mm, 4 mm and 3 mm), actual size</h3>'
             '<p class="small muted">Lay brass rod on each bar, mark at the red line, saw square, and break '
             'the sharp edges lightly with a file.</p>' + gp.rods_svg(bars))
    body += """<div class="box" style="margin-top:6pt"><h3>Tools</h3>
<p class="small">2 mm &amp; 2.5 mm hex keys, M3 &amp; M4 hand taps, fine saw &amp; needle files, caliper,
400/800 grit abrasive paper (for lapping the spool valve), CA glue/epoxy, and light oil.</p></div>"""
    return doc.page(body, "Life-size gauges")


def acrylic_template_svg():
    """Exact 1:1 life-size SVG cutting & drilling template for the 2 mm clear acrylic front cover."""
    w_mm = g.mm(g.COVER_W)           # 63.50 mm
    h_mm = g.mm(g.COVER_H)           # 98.044 mm
    pad = 12.0
    W, H = w_mm + 2 * pad, h_mm + 2 * pad
    cx = W / 2.0
    z_mid = g.Z_CHAMBER_MID
    z_lo, z_hi = z_mid - g.COVER_H / 2, z_mid + g.COVER_H / 2

    def pt(x_in, z_in):
        return (cx + g.mm(x_in), pad + g.mm(z_hi - z_in))

    hw, ch_x, ch_z = g.COVER_W / 2, 0.280, 0.580
    poly = [
        pt(-ch_x, z_hi), pt(ch_x, z_hi), pt(hw, z_hi - ch_z), pt(hw, z_lo + ch_z),
        pt(ch_x, z_lo), pt(-ch_x, z_lo), pt(-hw, z_lo + ch_z), pt(-hw, z_hi - ch_z),
    ]
    pts_str = " ".join("%.2f,%.2f" % p for p in poly)

    # Curved slot arc path (5.00 in radius about crankshaft at Z_CRANK = 1.400, +-8.80 deg, width 0.530 in)
    r_in = g.mm(float(g.ROD_L) - float(g.SLOT_W) / 2)
    r_out = g.mm(float(g.ROD_L) + float(g.SLOT_W) / 2)
    ox, oy = pt(0.0, float(g.Z_CRANK))
    half = math.radians(8.80)
    a0, a1 = -half, half
    p_o0 = (ox + r_out * math.sin(a0), oy - r_out * math.cos(a0))
    p_o1 = (ox + r_out * math.sin(a1), oy - r_out * math.cos(a1))
    p_i1 = (ox + r_in * math.sin(a1), oy - r_in * math.cos(a1))
    p_i0 = (ox + r_in * math.sin(a0), oy - r_in * math.cos(a0))
    r_end = g.mm(float(g.SLOT_W) / 2)
    slot_d = ("M %.2f %.2f A %.2f %.2f 0 0 1 %.2f %.2f "
              "A %.2f %.2f 0 0 1 %.2f %.2f "
              "A %.2f %.2f 0 0 0 %.2f %.2f "
              "A %.2f %.2f 0 0 1 %.2f %.2f Z") % (
        p_o0[0], p_o0[1], r_out, r_out, p_o1[0], p_o1[1],
        r_end, r_end, p_i1[0], p_i1[1],
        r_in, r_in, p_i0[0], p_i0[1],
        r_end, r_end, p_o0[0], p_o0[1],
    )

    z_top = float(g.FRAME_H) - 0.300
    z_up = z_top - 0.600
    z_dn = z_up - 2.320
    z_bot = z_dn - 0.600
    x_leg = (float(g.BORE_D) + float(g.SIDE_T)) / 2.0
    holes = [(0.0, z_top), (0.0, z_bot), (-x_leg, z_up), (x_leg, z_up), (-x_leg, z_dn), (x_leg, z_dn)]

    s = ['<svg width="%.2fmm" height="%.2fmm" viewBox="0 0 %.2f %.2f" '
         'font-family="Avenir Next, Helvetica, sans-serif" font-size="2.6">' % (W, H, W, H)]
    s.append('<polygon points="%s" fill="#eef7fb" stroke="#1e2328" stroke-width="0.35"/>' % pts_str)
    s.append('<path d="%s" fill="#ffffff" stroke="#c2261c" stroke-width="0.35"/>' % slot_d)
    for hx_in, hz_in in holes:
        hx, hy = pt(hx_in, hz_in)
        s.append('<circle cx="%.2f" cy="%.2f" r="1.65" fill="#ffffff" stroke="#c2261c" stroke-width="0.3"/>' % (hx, hy))
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#7d848a" stroke-width="0.18"/>' % (hx - 4, hy, hx + 4, hy))
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#7d848a" stroke-width="0.18"/>' % (hx, hy - 4, hx, hy + 4))
    # Dimension labels
    s.append('<text x="%.2f" y="7" text-anchor="middle" font-weight="700">2 mm Acrylic Cover · 1:1 Template (63.5 × 98.0 mm)</text>' % cx)
    s.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="#c2261c">6× Ø3.3 mm (M3) · Slot %.1f mm wide (0.250 in), R127 mm</text>' % (cx, H - 3, g.mm(float(g.SLOT_W))))
    s.append('</svg>')
    return "".join(s)


def acrylic_and_fit_page(doc, d):
    body = band("Before you build · 1", "2 mm Acrylic cover template & fit test")
    body += """<div class="cols" style="align-items:flex-start">
<div style="flex:0.95;text-align:center">
<div style="border:0.5pt solid #d8dde3;border-radius:6pt;padding:6pt;background:#fff">%s</div>
<p class="small muted" style="margin-top:4pt"><b>1:1 actual size</b> — print at 100 %% and glue lightly to
your 2 mm Lucite sheet, <b>or</b> clamp the 3D-printed <code>stl/acrylic_jig.stl</code> directly over the
sheet as a rigid drill &amp; scribe guide.</p>
<div class="box tip" style="text-align:left;margin-top:6pt"><h3>Stacking a 2 mm acrylic cover</h3>
<p class="small">The printed front cover is 0.250 in (6.35 mm) thick. When substituting 2 mm Lucite, add a
4.35 mm spacer washer stack on the front shaft/axle (or cut a 4.35 mm window bezel) so the front guide arm
and cranks stay in their exact axial planes.</p></div>
</div>
<div style="flex:1.15">
<h3 style="margin-top:0">Fit test plate (print first: <code>fit_test.stl</code> + <code>barb.stl</code>)</h3>
<p class="small">Print both at 0.12 mm layers, 100 %% infill, and verify every fit before printing the engine:</p>
<table class="jobs">
<tr><th>Feature</th><th>Should feel</th><th>Adjust in <code>fits.json</code></th></tr>
<tr><td><b>M8 × 1.25 barb socket</b></td><td><code>barb.stl</code> screws in smoothly by hand and seats on hex</td><td>Check flow / XY hole comp</td></tr>
<tr><td><b>Stepped 685ZZ pockets</b><br><span class="muted">11.05 / 11.10 / 11.20 mm</span></td><td>685ZZ (5×11×5) presses firmly with thumb or vice, zero slop</td><td><code>bearing_fit</code> (default 0.10 mm)</td></tr>
<tr><td><b>Stepped 624ZZ pockets</b><br><span class="muted">13.05 / 13.10 / 13.20 mm</span></td><td>624ZZ (4×13×5) presses flush into connecting rod ends</td><td><code>bearing_fit</code> (default 0.10 mm)</td></tr>
<tr><td><b>2.000 in piston bore</b></td><td>Calipers read 50.8 mm; piston slides cleanly without rock</td><td><code>bore_clear</code> (default 0.008 in)</td></tr>
<tr><td><b>0.250 in axle slot</b></td><td>5 mm brass axle glides cleanly with ~1.3 mm total clearance</td><td><code>slot_w</code> (default 0.250 in)</td></tr>
<tr><td><b>5 mm &amp; 4 mm rod bores</b></td><td>Snug push fit for brass shafts &amp; crank pins; 4 mm pivot spins freely</td><td><code>rod_press_fit</code> / <code>pin_fit_clear</code></td></tr>
<tr><td><b>1/2 in valve &amp; 3 mm dowel</b></td><td>Spool valve glides effortlessly; 3 mm brass dowel pushes snugly</td><td><code>spool_clear</code> / <code>dowel_d</code></td></tr>
<tr><td><b>M3 &amp; M4 tap / clr</b></td><td>Screws self-tap firmly without splitting; slide cleanly in clr</td><td><code>m3_tap</code>, <code>m3_clr</code>, <code>m4_tap</code></td></tr>
</table>
<div class="box" style="margin-top:6pt"><h3>Bambu Lab A1 · 4-colour AMS Lite plan</h3>
<ul class="small">
<li><b>Core 4-slot AMS load (all PLA):</b> <b>1. Brass/Gold</b> (frame, valve block, bearings, spacers, barb, plaque),
<b>2. Light grey</b> (piston, shafts, cranks, rods, arms, spool), <b>3. Black iron</b> (Victorian stand legs, coupling,
flywheel bearing), <b>4. Red</b> (6 in weighted flywheel &amp; tyre).</li>
<li><b>Base swap (optional):</b> swap 1 slot to <b>Walnut/Brown PLA</b> for the flat <code>sub_base</code> plate
(or print it in Black iron for a strict 4-spool build). Cut <code>cover_front</code> from <b>2 mm Lucite</b> so no
Clear PETG spool is needed (or print optional <code>cover_front.stl</code>).</li>
<li><b>Settings:</b> 0.20 mm layers, 4 walls, 25 %% infill, <b>no supports</b> (only <code>barb</code> uses light
same-filament support under its ridges). Use <b>0.12 mm / 100 %%</b> on piston, Part A, valve block, spool, barb,
plaque, fit test; add an outer brim to tall shafts &amp; spool.</li>
</ul></div>
</div>
</div>""" % acrylic_template_svg()
    return doc.page(body, "Acrylic template & fit test")


def ready_page(doc, d):
    body = band("Before you build · 2", "Getting the parts ready")
    body += """<p>Complete these quick bench preparations before step A so every joint spins with minimal friction.</p>
<div class="cols" style="margin-top:6pt">
<div class="box"><h3>1 · Tap M3 &amp; M4 holes</h3>
<ul class="small">
<li><b>Frame side plates (2):</b> tap the front/back edge holes (covers &amp; bearings) and bottom leg holes <b>M3</b>.</li>
<li><b>Part A caps (2):</b> tap the side holes and through cover hole <b>M3</b>.</li>
<li><b>Valve block:</b> tap 4 steam-connection holes, 2 bracket holes, and 2 frame-mount holes <b>M3</b>.</li>
<li><b>Crank bars (4), eccentric, coupling &amp; flywheel hub:</b> tap the radial set-screw holes <b>M3</b>
(and file tiny flats on the 5 mm brass shafts where each set screw seats).</li>
<li><b>Flywheel bearing &amp; Victorian legs (2):</b> tap flywheel bearing base holes <b>M3</b>; tap two top
and two bottom foot holes in each Victorian leg <b>M4</b>.</li>
</ul></div>
<div class="box"><h3>2 · Lap &amp; smooth running fits</h3>
<ul class="small">
<li><b>Spool valve in valve block:</b> this fit governs air leakage. Lightly wet-sand the spool lands with
600–800 grit paper until the oiled spool drops cleanly through the bore under its own weight with zero catch.</li>
<li><b>Eccentric piston in chamber:</b> lightly rub the piston's flat front &amp; back faces on 600 grit paper on
glass so it glides freely between the cylinder covers without pinching.</li>
<li><b>Brass shafts &amp; pins:</b> after sawing the 5 mm, 4 mm, and 3 mm brass rods to length, chamfer every cut
end lightly with a file so each rod slides smoothly into the 685ZZ and 624ZZ bearings without burrs.</li>
<li><b>Valve linkage:</b> confirm the 4 mm brass pins pivot freely in the strap, fulcrum link, and spool eye.</li>
</ul></div>
</div>
<div class="box tip" style="margin-top:10pt"><h3>Why every exterior edge is broken</h3>
<p class="small">Every human-touched exterior corner has a 45° chamfer or sand-cast curve while all mating
and air-sealing faces (cylinder bore walls, Part A faces, valve-block mating face, cover inner faces, bearing
seats, and stand mounting pads) remain dead flat. Do not sand across flat mating edges at an angle — keep
sealing faces crisp and square.</p></div>"""
    return doc.page(body, "Getting the parts ready")


PHASES = [
    ("Bench sub-assemblies (A–D)", "b_bearings"),
    ("Frame, Victorian stand & sub-base (1–3)", "frame_valve"),
    ("Crankshaft, piston & parallelogram drive (4–9)", "crank_ecc"),
    ("Coupling, weighted flywheel & valve gear (10–14)", "fly_brg"),
]


def map_page(doc, numbers):
    cells = []
    first = {sid: t for t, sid in PHASES}
    for step in BENCH + ENGINE:
        if step["id"] in first:
            cells.append('<div class="phase">%s</div>' % E(first[step["id"]]))
        cells.append('<div class="m"><span class="n">%s</span><div class="pic"><img src="%s"></div>'
                     '<div class="t">%s</div></div>'
                     % (numbers[step["id"]], img("steps/%s.png" % step["id"]), E(step["title"])))
    body = band("Assembly", "The build at a glance")
    body += '<p class="small muted">Four bench sub-assemblies (A–D), followed by fourteen assembly steps (1–14).</p>'
    body += '<div class="map">%s</div>' % "".join(cells)
    return doc.page(body, "The build at a glance")


def label(src, d):
    title = plain(d["title"].get(src, src))
    if d["kind"].get(src) == "hardware":
        note = d["note"].get(src, "")
        m = re.search(r"(\d) mm brass rod, ([\d.]+) mm", note)
        if m:
            return "%s Ø%s×%g" % (title, m.group(1), round(float(m.group(2))))
        if "wheel weights" in note:
            return "Wheel weights (%d)" % int(g.WEIGHTS)
    return title


def shop_drawing_pages(doc):
    """Two-page SolidCraft 2D orthographic shop drawing showcase (plus pointer to full 10-sheet PDF)."""
    dwg_dir = os.path.join(MODEL, "scripts", "build", "drawings")
    bp = "file://" + os.path.join(dwg_dir, "assembly_blueprint.png")
    body1 = band("2D Shop Drawings · 1", "General arrangement blueprint (third-angle)")
    body1 += """<p class="small muted">Generated directly from the SolidCraft CAD models in third-angle American
projection (dimensions in inches). See <code>docs/SHOP_DRAWINGS.pdf</code> for all 10 full-size printable landscape sheets
for your Seneca Falls Star 10 in lathe, mill, and drill press.</p>
<div class="dwg-hero"><img src="%s"></div>
<div class="cols" style="margin-top:4pt">
<div class="box"><h3 style="margin-top:0">Why pair 2D drawings with 3D STLs?</h3>
<p class="small">Isometric renders show <i>how parts assemble</i>; third-angle orthographic drawings show
<i>exact hidden bores, center marks, concentricity, and 3-decimal imperial dimensions</i> you can measure directly
with calipers on the print bench or set directly on lathe dials.</p></div>
<div class="box tip"><h3 style="margin-top:0">Dual FDM &amp; Metal workflow</h3>
<p class="small">These drawings reflect the exact 2× imperial engine geometry. For metal machining, run
<code>FITS=../fits-metal.json ./build.sh</code> and regenerate <code>shop_drawings.py</code> to switch
clearances from 0.008 in FDM down to 0.002 in metal (or swap 5 mm / 685ZZ for 1/4 in / R188).</p></div>
</div>""" % bp
    p1 = doc.page(body1, "2D Shop drawings")

    tiles = [
        ("piston.png", "DWG-01 · Eccentric Piston (Ø2.000 × 1.484 in, 0.500 in offset)"),
        ("valve_block.png", "DWG-04 · Valve Block (1.000 × 1.250 × 3.000 in, Ø0.500 bore)"),
        ("crank_shaft_front.png", "DWG-06 · Crank Bar (0.750 in throw, 5 mm shaft & 4 mm pin)"),
        ("flywheel_bearing.png", "DWG-08 · Arched Flywheel Bearing (twin 685ZZ pockets)"),
    ]
    grid = "".join(
        '<div class="dwg-tile"><img src="file://%s"><div class="cap">%s</div></div>'
        % (os.path.join(dwg_dir, fn), E(cap))
        for fn, cap in tiles
    )
    body2 = band("2D Shop Drawings · 2", "Key machined & critical part sheets")
    body2 += ('<p class="small muted">Selected SolidCraft 2D orthographic drawings with hidden lines, '
              'center marks, and shaded 3D reference views. Full-page A3/Letter sheets (plus Part A caps, '
              'frame plates, spool valve, and connecting rods) are in <code>docs/SHOP_DRAWINGS.pdf</code>.</p>'
              '<div class="dwg-grid">%s</div>' % grid)
    doc.page(body2, "2D Shop drawings")
    return p1


CHECKS = {
    "b_wheel": "All 40 weights lie flat on their facets; the red tyre seats flush against the front rim.",
    "frame_box": "Cylinder chamber measures 2.000 in wide; the two right-hand 1/4 in steam ports align straight through.",
    "bearings": "Crankshaft spins freely by hand; eccentric strap glides smoothly through the right frame slot.",
    "piston_in": "Piston glides smoothly top-to-bottom and rotates cleanly across the curved cover slots.",
    "rods": "Turn the crankshaft a full 360° — the piston orbits smoothly with zero dead centres and zero binding.",
    "flywheel": "A light flick carries the weighted flywheel smoothly around at least one full turn.",
    "levers": "Full turn of the flywheel moves the spool ~0.46 in symmetrically; upper port opens at TDC down-stroke.",
}


def back_page(doc):
    body = band("Quick reference", "Running & troubleshooting")
    body += """<div class="cols"><div>
<img src="%s" style="width:100%%;max-height:3.15in;object-fit:contain;margin-bottom:6pt">
<div class="box"><h3>Running on air</h3><ul class="small">
<li>Push a <b>5–6 mm soft neoprene hose</b> onto the brass hose barb (same fitting as the repo's printed air
compressor). Start at <b>0.5–1.5 psi (3–10 kPa)</b>; never exceed 3 psi on PLA.</li>
<li>Add a drop of light oil to the crankshaft bearings, flywheel bearing, spool valve bore, and piston chamber.</li>
<li>Give the 6 in weighted flywheel a gentle flick — the 40 steel weights (245 g) carry it smoothly at slow,
watchable RPM.</li>
<li><b>Air only for PLA:</b> keep away from steam and hot windows (PLA softens at 60 °C).</li>
</ul></div>
</div><div>
<div class="box"><h3>If it will not run</h3><ul class="small">
<li><b>Stiff when turned by hand:</b> disconnect the rods and test the crankshaft alone, then the piston in the
covers alone, then the valve linkage alone. Lightly sand any tight printed shaft Z-seam or crankpin bore.</li>
<li><b>Hisses continuously without turning:</b> check that the spool's exhaust flat faces <b>forward</b> toward
the exhaust ports, and confirm the thin silicone-grease seal between <code>frame_right</code> and
<code>valve_block</code> is tight.</li>
<li><b>Kicks back or stalls near dead centre:</b> re-verify crank phasing (front cranks 0°, back cranks 90°,
piston eccentricity 45°) and eccentric timing (upper port opens just as piston starts down-stroke at θ = 315°).</li>
<li><b>Uneven strokes:</b> loosen the two valve bracket M3 screws slightly and nudge the bracket up or down
within its ±0.060 in slots until both strokes feel equal.</li>
</ul></div>
<div class="box tip" style="margin-top:8pt"><h3>Open in SolidCraft Play mode</h3>
<p class="small">Open <code>solidcraft/assembly.solidcraft</code> in SolidCraft to inspect any joint or run
the 1-DOF closed-loop <b>Running</b> motion study interactively.</p></div>
<p class="small muted" style="margin-top:6pt">Based on Robert S. Hedin's “Build an Unusual Steam Engine”
(<i>Steam and Stirling Engines You Can Build 1</i>, ed. William C. Fitt, 1980, pp. 6–10; from Robert Scott
Burn, <i>The Steam Engine</i>, London 1854), scaled 2× in imperial units. Designs &amp; guide: CC BY-NC-SA 4.0.</p>
</div></div>
<div class="notes"><h3>Build notes</h3>%s</div>""" % (img("engine_rear.png"), '<div class="line"></div>' * 6)
    return doc.page(body, "Quick reference")


def main():
    d = load_data()
    printed = [p for p in d["engine"]["parts"] if p["name"] not in ("fit_test", "acrylic_jig")]
    n_printed = sum(p.get("count", 1) for p in printed)
    screws, _ = gp.fastener_counts(d["model"])
    n_screws = sum(len(v) for v in screws.values()) + 16   # +16 frame/baseplate structural M3 screws
    numbers = {s["id"]: "ABCDEFGH"[i] for i, s in enumerate(BENCH)}
    numbers.update({s["id"]: str(i + 1) for i, s in enumerate(ENGINE)})
    need = gp.need_list(d, BENCH + ENGINE, label)

    pages = {}
    for _ in range(2):
        doc = Doc(CSS)
        cover(doc, d, n_printed, n_screws)
        contents = [(t, pages.get(t, "")) for t in (
            "The printed parts", "Hardware and supplies", "Life-size gauges",
            "Acrylic template & fit test", "Getting the parts ready",
            "The build at a glance", "Bench sub-assemblies", "Assembly",
            "2D Shop drawings", "Quick reference",
        )]
        intro(doc, d, contents)
        pages["The printed parts"] = printed_parts(doc, d)
        pages["Hardware and supplies"] = hardware(doc, d)
        pages["Life-size gauges"] = gauges(doc, d)
        pages["Acrylic template & fit test"] = acrylic_and_fit_page(doc, d)
        pages["Getting the parts ready"] = ready_page(doc, d)
        pages["The build at a glance"] = map_page(doc, numbers)
        pages["Bench sub-assemblies"] = gp.step_pages(
            doc, BENCH, numbers, need, CHECKS, section="On the bench first · steps A to D")
        pages["Assembly"] = gp.step_pages(
            doc, ENGINE, numbers, need, CHECKS, section="Assembly · steps 1 to 14")
        pages["2D Shop drawings"] = shop_drawing_pages(doc)
        pages["Quick reference"] = back_page(doc)

    refs = {"{fit}": pages["Acrylic template & fit test"],
            "{acrylic}": pages["Acrylic template & fit test"],
            "{dwg}": pages["2D Shop drawings"]}
    gp.write_pdf(doc, refs)


if __name__ == "__main__":
    main()
