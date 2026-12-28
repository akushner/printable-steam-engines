"""The printable build guide (v2): docs/BUILD_GUIDE.pdf, a US Letter booklet with a picture for every step.

    python3 guide_render.py     the pictures, into build/guide/ (after build.sh)
    python3 guide.py            lays the pages out as HTML and prints them to PDF with Google Chrome

The parts, the screw counts, the plates, the engine's size and the life-size gauges are read from what
the generator wrote (build/parts.txt, build/model.json, build/plates.json and print/...-A1.txt) and from
layout.py, so they follow the design. The steps are in guide_steps.py, the rest of the pages here. What
the pages are made of (the style, the step blocks, the life-size drawings) is lib/guide_pages.py."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pages as gp  # noqa: E402
from guide_pages import Doc, E, band, img, part_img, screw_key, swatch  # noqa: E402
from guide_steps import BENCH, ENGINE, VALVE, twin  # noqa: E402
from layout import (EYE, FLY_SET_Y, GRIP, GROOVE_D, HUB_SET_Y, SHAFT, SHAFT_FLAT, TUBE_HALF, TUBE_ID, TUBE_OD,  # noqa: E402
                    VALVE_R, WEIGHTS)

MODEL = os.path.dirname(HERE)
TITLE = "Opposed Piston Engine (v2)"
gp.setup(MODEL, TITLE, twin)

ROD = r"(\d) mm steel(?: or brass)? rod, ([\d.]+) mm long"      # how a part's note says it is cut from rod
LOOSE = [(50.0, "loose rod: it holds the crank while the valve is set"),     # the two 3 mm rods that are tools, not parts
         (20.0, "loose rod: it holds the valve disc")]

CSS = """
.map { grid-template-columns: repeat(8, 1fr); gap: 4pt }
.map .m { padding: 3pt } .map .m .pic { height: 0.7in } .map .m img { max-height: 0.7in }
.map .m .t { font-size: 6.6pt; line-height: 1.12; min-height: 15pt } .map .m .n { font-size: 8pt }
.phase { margin-top: 2pt }
.jobs td, .jobs th { padding: 2pt 5pt } .jobs td { font-size: 8.4pt; line-height: 1.24 }
.jobs td img { height: 0.30in; max-width: 0.46in; object-fit: contain; vertical-align: middle }
.num.gov { font-size: 10.5pt }
.half { padding: 12pt 0 0 }
.step.wide .lead { flex: 0 0 2.9in }
"""


# --- what the generator wrote -------------------------------------------------------------------------

def where(f):
    """Where a screw goes, in the hardware list's words."""
    return {
        ("foot", "column right buttress"): "column rear A-frame buttresses",
        ("foot", "column left buttress"): "column rear A-frame buttresses",
        ("column", "column front to foot"): "column front pads to foot",
        ("column", "cylinder block"): "cylinder block, from behind the column",
        ("tube_retainer_r", "right tube retainer top"): "tube retainers, top & bottom",
        ("tube_retainer_r", "right tube retainer bottom"): "tube retainers, top & bottom",
        ("tube_retainer_l", "left tube retainer top"): "tube retainers, top & bottom",
        ("tube_retainer_l", "left tube retainer bottom"): "tube retainers, top & bottom",
        ("crank_hub", "set screw on the shaft's flat"): "crank hub shaft clamp",
        ("crank_web", "web to hub"): "crank web to hub",
        ("crank_cap", "cap to web"): "crank cap to web",
        ("rod_cheek_r", "fork cheek"): "fork cheeks",
        ("rod_cheek_l", "fork cheek"): "fork cheeks",
        ("bushing_r", "arm pivot"): "arm pivots",
        ("bushing_l", "arm pivot"): "arm pivots",
        ("valve_driver", "set screw on the shaft"): "valve driver shaft clamp",
        ("chest_cover", "chest cover to column"): "chest cover, from behind",
        ("flywheel", "set screw on the shaft's flat"): "flywheel 32° angled shaft clamp",
    }[(f["host"], f["use"])]


def plain(title):
    """A part's title without its side: both sides are the same print."""
    return title.replace(", right", "").replace(", left", "")


def rods(d):
    """Every piece of rod to cut: (diameter, length, what it is, how many), longest first."""
    out = {}
    for name, title, kind, note in d["parts"]:
        m = re.match(ROD, note)
        if m and kind == "hardware":
            key = (int(m.group(1)), float(m.group(2)), plain(title).lower())
            out[key] = out.get(key, 0) + 1
    for length, what in LOOSE:
        out[(3, length, what)] = 1
    return sorted(((dia, length, what, k) for (dia, length, what), k in out.items()), key=lambda r: (-r[0], -r[1]))


def count(d, word):
    """How many hardware parts have this word in their title."""
    return sum(1 for name, title, kind, note in d["parts"] if kind == "hardware" and word in title)


# --- the pages ----------------------------------------------------------------------------------------

def cover(doc, d, n_printed, n_screws):
    total = d["engine_plates"]["total"]
    size = gp.overall_size(d, lambda part, body: body.startswith("#6"))     # without the screws down into a board
    body = """
<div class="top">
  <div class="eyebrow">Build guide · v2 · 100%% support-free · runs on air</div>
  <h1>Opposed Piston<br>Engine</h1>
  <div class="sub">Two pistons face each other in one clear cylinder. Watch them meet, and watch the valve turn
  in its clear chest, while the engine runs.</div>
</div>
<div class="hero"><img src="%s"></div>
<div class="facts">
  <div class="fact"><b>%d</b><span>printed parts</span></div>
  <div class="fact"><b>%d</b><span>M3 screws</span></div>
  <div class="fact"><b>%s</b><span>printing, %d plates</span></div>
  <div class="fact"><b>%d × %d × %d</b><span>mm</span></div>
</div>
<div class="bottom"><span>Air only: never steam. PLA softens at 60 °C.</span><span>CC BY-NC-SA 4.0</span></div>
""" % ((img("cover.png"), n_printed, n_screws, total["time"].replace(" min", "m").replace(" h ", "h "), total["plates"])
       + tuple(size))
    doc.page(body, cls="cover", foot=False)


def flow(d):
    total = d["engine_plates"]["total"]
    return "".join('<div><b>%s</b><span>%s</span></div>' % x for x in [
        ("1 · Print", "%s, %d plates" % (total["time"], total["plates"])),
        ("2 · Fit test", "plates 1 to 3 first"),
        ("3 · Prepare", "cut, tap, lap"), ("4 · Assemble", "%d steps" % len(ENGINE)),
        ("5 · Set valve", "with two rods & shim"), ("6 · Run", "on 3 to 10 kPa")])


def intro(doc, d, contents):
    toc = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), p) for t, p in contents)
    body = band("Start here", "How the engine works") + """
<div class="cols">
<div style="flex:1.2">
<img src="%s" style="width:100%%;max-height:3.05in;object-fit:contain;margin:-4pt 0 4pt">
<p>Two <b>pistons</b> face each other in one clear <b>cylinder</b>. The <b>valve</b> lets air into the
space between them, and the air pushes both outward, one to the left and one to the right, equally hard.</p>
<p>Each piston is joined by a short <b>piston rod</b> to the top of a tall <b>rocker arm</b>. The arm is a
lever. Its bottom end turns on a pivot on the foot, so when the piston pushes its top outward, its middle
moves outward too, half as far.</p>
<p>From the middle of each arm an <b>eccentric rod</b> runs inward to the <b>crank</b> on the front of the
shaft. The crank has two throws, on opposite sides of the shaft's centre, so both rods turn the shaft the
same way.</p>
<p>After half a turn the pistons are as far apart as they go. The valve, a brass-coloured disc that turns with the
shaft against the back of the column, shuts off the supply and lets the used air out. The 97 mm red
<b>flywheel</b> carries 24 wheel weights to keep the shaft turning smoothly at low pressure.</p>
<div class="box" style="margin-top:6pt"><h3>What's new in v2</h3>
<p class="small">100 %% support-free prints, positive brass tube retainers, twin rear A-frame column buttresses,
captive M3 hex nuts on all three shaft clamps (zero wire-gauge drills, zero loose M3 washers), a rear-bolted clear
chest cover for 10-second valve access, a 0.24 mm printed valve shim, and a 97 mm / 24-weight flywheel with a 32°
rear-angled clamp.</p></div>
</div>
<div style="flex:1">
<div class="box"><h3>In this guide</h3><table class="small">%s</table></div>
<div class="box tip" style="margin-top:8pt"><h3>Reading the pictures</h3>
<ul class="small">
<li>Parts added in a step are drawn in their colours, pulled out a little, with an
<b style="color:#f26b1d">orange arrow</b> showing which way they go in.</li>
<li>Parts fitted in earlier steps are drawn <b>pale</b>.</li>
<li>The two loose timing rods are drawn <b style="color:#2f7fd0">blue</b>, and the temporary 0.24 mm float shim
is drawn <b style="color:#b08a14">yellow</b>. All three come out before running.</li>
<li><b>Left</b> and <b>right</b> are as you see them from the front of the engine, where the crank is. The
flywheel is at the back.</li>
</ul></div>
<div class="box warn" style="margin-top:8pt"><h3>Air only — gentle pressure</h3>
<p class="small">PLA softens at about 60 °C: steam will ruin the engine. It wants only 3 to 10 kPa of air
(0.5 to 1.5 psi) and typically starts under 1 psi. Although the brass retainers positively lock the acrylic tubes
past 100 kPa, gentle air (under 20 kPa / 3 psi) is best for smooth, quiet running.</p></div>
</div>
</div>
<div class="flow">%s</div>
""" % (img("engine_front.png"), toc, flow(d))
    return doc.page(body, "How the engine works")


GROUPS = [
    ("Frame and cylinder", ["foot", "column", "cyl_block", "tube_retainer_r", "chest_cover", "barb"]),
    ("Pistons, arms and rods", ["piston_r", "piston_rod_r", "arm_r", "bushing_r", "ecc_rod_r", "rod_cheek_r"]),
    ("Crank, valve and flywheel", ["crank_hub", "crank_web", "crank_cap", "valve_disc", "valve_driver", "seal_washer",
                                   "valve_shim", "flywheel", "tyre"]),
    ("Print these first: the fit test", ["fit_test_tube", "fit_test_pins", "fit_test_bearings", "fit_test_piston_1",
                                         "fit_test_bushing"]),
]
FIT_NAME = {"fit_test_tube": "Fit test: tube coupon", "fit_test_pins": "Fit test: pins bar",
            "fit_test_bearings": "Fit test: bearing plate", "fit_test_piston_1": "Fit test: piston slugs",
            "fit_test_piston_2": "Fit test: piston slugs", "fit_test_piston_3": "Fit test: piston slugs",
            "fit_test_piston_4": "Fit test: piston slugs", "fit_test_bushing": "Fit test: bushing"}


def name_of(d, n):
    return FIT_NAME.get(n, plain(d["title"].get(n, n)))


def cards(d, names):
    made = {p["name"]: p for p in d["engine"]["parts"]}
    slugs = sum(1 for n in made if n.startswith("fit_test_piston_"))
    items = []
    for n in names:
        k = slugs if n == "fit_test_piston_1" else made[n].get("count", 1)
        items.append((d["swatch"][made[n]["filament"]], k, part_img(n), name_of(d, n), d["plastic"][made[n]["filament"]]))
    return gp.cards(items)


def printed_parts(doc, d):
    body = band("What you need · 1", "The printed parts")
    body += ('<p class="muted small">Every part of the v2 engine is <b>100 %% support-free</b> and prints flat. The '
             'square and word beside each part show the filament used in the single-colour-per-plate A1 project '
             '(page {plates}). The cylinder block and chest cover should be clear (PETG or PLA) so you can watch the '
             'pistons and valve; all other colours are up to you. Clear plastic prints frosted, not glass-clear.</p>')
    for title, names in GROUPS:
        body += '<div class="group">%s</div>' % E(title) + cards(d, names)
    body += """<div class="box tip" style="margin-top:8pt"><b>Print the first three plates before the rest.</b>
Plates 1, 2 and 3 are the fit test: small coupons that check nearly every critical fit in the engine so any
printer-specific tolerance tweak shows up in an hour rather than at final assembly (page {fit}).</div>"""
    return doc.page(body, "The printed parts")


WHICH_METAL = """<div class="box tip small" style="margin-top:6pt"><b>Which metal for the rods?</b>
<b>Brass</b> is easiest to saw and file and strong enough for every rod here. <b>Mild steel</b>, drill rod (silver
steel) or 303 stainless also work well for the 4 mm shaft (avoid hardened shafting or music wire, which resist a
file). <b>Hard aluminium</b> (6061, 6082, 2011) works too, but avoid soft hardware-store aluminium. Buy <b>metric</b>
rod measuring 3.00 and 4.00&nbsp;mm: 1/8&nbsp;in is too thick for 3&nbsp;mm holes and 5/32&nbsp;in is undersized in
the 624ZZ bearings.</div>"""


def hardware(doc, d):
    screws, washers = gp.fastener_counts(d["model"], use=where)
    rows = []
    for spec in sorted(screws, key=screw_key):
        uses = {}
        for u in screws[spec]:
            uses[u] = uses.get(u, 0) + 1
        rows.append((spec + " button head screw", len(screws[spec]),
                     ", ".join("%s%s" % (u, " (%d)" % k if k > 1 else "") for u, k in uses.items()), None))
    rows.append(("M3 hex nut (5.5 mm across flats)", 3,
                 "captive slots in crank hub, valve driver, and flywheel (zero stripped PLA threads)", None))
    if washers:
        rows.append(("M3 washer, 7 mm outside", washers, "under screws", None))
    rows.append(("Ball bearing 624ZZ, 4 × 13 × 5", count(d, "624ZZ"), "front (column) and rear (chest cover) shaft bearings",
                 "bearing_front"))
    rows.append(("Ball bearing 687ZZ, 7 × 14 × 5", count(d, "687ZZ"), "eccentric rod big ends", "bearing_rod_r"))
    rows.append(("O-ring 30 × 2 (30 inside, 2 thick), nitrile rubber", count(d, "O-ring 30"),
                 "left & right acrylic tubes (2), and chest cover groove (1)", "oring_tube_r"))
    rows.append(("O-ring 22 × 2, nitrile rubber", count(d, "O-ring 22"), "air transfer seal between column and cylinder block",
                 "oring_block"))
    rows.append(("Clear acrylic tube, %g mm outside, %g inside" % (TUBE_OD, TUBE_ID),
                 "%d × %g mm" % (count(d, "Cylinder tube"), TUBE_HALF),
                 "the cylinder (nothing drilled in acrylic — clamped by tube retainers). Shared with the air compressor", "tube_r"))
    cut = rods(d)
    rows.append(("Metal rod Ø4", "%g mm" % sum(n * k for dia, n, what, k in cut if dia == 4), "main crankshaft",
                 gp.rod_icon(4, max(n for dia, n, what, k in cut if dia == 4))))
    three = [(n, what, k) for dia, n, what, k in cut if dia == 3]
    rows.append(("Metal rod Ø3", "about %d mm" % (10 * round((sum(n * k for n, what, k in three) + len(three) * 1.5) / 10 + 0.5)),
                 "; ".join("%s%g mm %s" % ("%d × " % k if k > 1 else "", n, what.split(":")[0] + ("s" if k > 1 else ""))
                           for n, what, k in three) + ". The loose rods lock crank and valve while setting timing",
                 gp.rod_icon(3, max(n for n, what, k in three))))
    rows.append(("Stick-on steel wheel weights, 1/8 oz segments", "%d segments" % int(WEIGHTS),
                 "97 mm flywheel rim channel (10.6 × 13.2 × 4.5 mm segments, uncut on their tape)", "flywheel_weights"))
    rows.append(("Soft hose (5–6 mm bore) + optional brass M8 × 1.25 barb", "",
                 "air supply to chest cover (use the included support-free printed barb or any bought brass M8 × 1.25 barb)", None))
    rows.append(("Silicone grease, thin oil, PTFE tape", "", "O-rings & pistons; pins & bearings; hose barb thread", None))
    for spec, uses in gp.other_fasteners(d["model"]).items():
        rows.append((spec.replace("3/4 in", "¾ in"), len(uses), "optional: four corners of foot, if mounting to a board (step {board_step})",
                     None))
    tr = "".join('<tr><td style="width:0.55in;padding:1pt 5pt">%s</td><td style="padding:1pt 5pt"><b>%s</b><br><span class="muted small">%s</span></td>'
                 '<td class="q">%s</td></tr>' % (gp.table_picture(pic), E(t), E(w), q) for t, q, w, pic in rows)
    body = band("What you need · 2", "Hardware and supplies")
    body += ('<p class="small muted" style="margin-bottom:4pt">v2 consolidates all fasteners to just <b>3 M3 lengths</b> '
             '(M3×8, M3×12, M3×20) and <b>3 captive M3 hex nuts</b> — zero loose M3 washers needed.</p>')
    body += '<table>%s</table>' % tr
    body += WHICH_METAL
    return doc.page(body, "Hardware and supplies")


def tube_svg():
    """One tube half at life size, seen from the side, as a cutting gauge."""
    w, h, wall = float(TUBE_HALF), float(TUBE_OD), (TUBE_OD - TUBE_ID) / 2
    s = ['<svg width="%gmm" height="%gmm" viewBox="0 0 %g %g" font-family="Avenir Next, Helvetica" font-size="2.8">'
         % (w + 44, h + 4, w + 44, h + 4)]
    s.append('<rect x="2" y="2" width="%g" height="%g" fill="#eef7fb" stroke="#3a4046" stroke-width="0.25"/>' % (w, h))
    for y in (2 + wall, 2 + h - wall):
        s.append('<line x1="2" y1="%g" x2="%g" y2="%g" stroke="#7d848a" stroke-width="0.15" stroke-dasharray="1 0.8"/>'
                 % (y, 2 + w, y))
    for x in (2, 2 + w):
        s.append('<line x1="%g" y1="0.5" x2="%g" y2="%g" stroke="#c2261c" stroke-width="0.25"/>' % (x, x, h + 3.5))
    s.append('<text x="%g" y="%g" font-weight="700">%g mm long</text>' % (w + 5, 2 + h / 2 - 5, w))
    s.append('<text x="%g" y="%g">tube half (cut 2)</text>' % (w + 5, 2 + h / 2 - 1))
    s.append('<text x="%g" y="%g" fill="#6b737b">%g outside, %g inside</text>' % (w + 5, 2 + h / 2 + 3, TUBE_OD, TUBE_ID))
    s.append('<text x="%g" y="%g" fill="#6b737b">cutting jig in jigs/</text>' % (w + 5, 2 + h / 2 + 7))
    s.append('</svg>')
    return "".join(s)


def gauges(doc, d):
    screws, _ = gp.fastener_counts(d["model"])
    specs = sorted(screws, key=screw_key)
    screws_svg = gp.screws_svg(specs, lambda spec: "%d needed" % len(screws[spec]), washer=False, height=38)
    front, rear = HUB_SET_Y - SHAFT[0], SHAFT[1] - FLY_SET_Y          # each flat's middle, from its end of the shaft
    bars = []
    for dia, length, what, k in rods(d):
        flats = [(front - SHAFT_FLAT[1] / 2, SHAFT_FLAT[1]), (length - rear - SHAFT_FLAT[1] / 2, SHAFT_FLAT[1])] if dia == 4 else []
        if dia == 4:
            what += ": left end is the front (crank hub)"
        bars.append((length, dia, what + (" (cut %d)" % k if k > 1 else ""), False, flats))
    body = band("What you need · 3", "Life-size gauges")
    body += """<div class="box warn small" style="display:flex;gap:12pt;align-items:center">
<div style="flex:1"><b>Print this page at 100 %% (“Actual size”, no “fit to page”).</b> Then check it: the ruler
should measure exactly 100 mm. If it doesn't, the gauges are the wrong size.</div>
<div>%s</div></div>""" % gp.ruler_svg()
    body += ('<h3>Screws, drawn actual size</h3><p class="small muted">Only three M3 lengths are needed (plus 3 standard '
             'M3 hex nuts, 5.5 mm across flats, and zero M3 washers). Lay a screw on its drawing to tell them apart.</p>'
             + screws_svg)
    body += ('<h3>Rods and tube: cutting gauge</h3><p class="small muted">Lay the rod on its bar, mark it at the red '
             'line and cut. The red bands on the shaft are the two flats to file, both on the same side.</p>'
             + '<div style="position:relative">%s<div style="position:absolute;right:0;bottom:1mm">%s</div></div>'
             % (gp.rods_svg(bars), tube_svg()))
    body += """<div class="cols" style="margin-top:4pt">
<div class="box"><h3>Cutting the rods and the tube</h3><ul class="small">
<li><b>The shaft (Ø4 × 70 mm).</b> Chamfer both ends lightly. File two flats on the same side: each %g mm long and
%g mm deep (%g mm across the flat), centred %.1f mm from the front end and %.1f mm from the rear end.</li>
<li><b>The 3 mm pins.</b> Round their ends with a file so they start cleanly in their holes and cannot scratch the
acrylic tubes.</li>
<li><b>The acrylic tube.</b> Saw gently with a fine blade, rotating as you cut. Deburr the inside edges cleanly and
add a small bevel on the outside edge of one end of each piece (the end that slides past the O-ring).</li></ul></div>
<div class="box" style="flex:0.85"><h3>Tools</h3><ul class="small">
<li>2 mm hex key (L-key or straight hex driver)</li>
<li>M3 tap (a bottoming tap helps in blind holes)</li>
<li>Optional 3.0 mm drill bit in a pin vice (only to chase tight pin holes — no wire-gauge #21/#22 drills needed!)</li>
<li>Caliper, fine saw, flat file, needle file, deburring tool</li>
<li>Wet abrasive paper, 400 and 800 grit, on glass or a mirror tile</li>
<li>Small pliers or vice (to press pins and bearings)</li>
<li>3/32 in drill & screwdriver, if mounting to a board</li></ul></div></div>""" % (
        SHAFT_FLAT[1], SHAFT_FLAT[0], 4.0 - SHAFT_FLAT[0], front, rear)
    return doc.page(body, "Life-size gauges")


def filament_name(d, name):
    """A filament as the plate table names it: "Dark grey PLA", "Clear PETG"."""
    plastic = d["plastic"][name]
    if plastic in name:
        return name
    return "%s %s" % ("Brass-coloured" if name == "Brass" else name, plastic)


def printing_page(doc, d):
    pl = d["engine_plates"]
    made = {p["name"]: p for p in d["engine"]["parts"]}
    rows = []
    for p in pl["plates"]:
        names = [n for n in p["parts"] if not re.match(r"\(\d+\)$", n)]
        tally = {}
        for n in names:
            tally[name_of(d, n)] = tally.get(name_of(d, n), 0) + 1
        what = ", ".join("%s%s" % ("%d\u00a0×\u00a0" % k if k > 1 else "", t[0].lower() + t[1:]) for t, k in tally.items())
        fils = sorted({made[n]["filament"] for n in names}, key=lambda f: -sum(1 for n in names if made[n]["filament"] == f))
        rows.append('<tr><td class="q">%d</td><td class="nw">%s<b>%s</b></td><td class="small">%s</td><td class="q">%s</td>'
                    '<td class="q">%d g</td></tr>'
                    % (p["n"], swatch(d["swatch"][fils[0]]),
                       E(filament_name(d, fils[0])),
                       E(what[0].upper() + what[1:]), p["time"], p["g"]))
    t = pl["total"]
    rows.append('<tr><td></td><td><b>All %d plates</b></td><td class="small muted">Rows are rounded, so they may not add '
                'up exactly</td><td class="q">%s</td><td class="q">%d g</td></tr>' % (t["plates"], t["time"], t["g"]))
    body = band("Before you build · 1", "Printing the parts")
    body += """<p>Open <code>print/steam-engine-opposed-piston-A1.3mf</code> in Bambu Studio (one filament per plate,
8 plates). For faster printing, two more packs are included in <code>print/</code>:
<code>-packed-A1.3mf</code> (4 plates, 11 h 39 m) and <code>-P3C-mixed.3mf</code> (4 multi-colour plates, 11 h 16 m).
<b>Print plates 1 to 3 first</b> (the fit test, next page). Every STL in <code>stl/</code> is already oriented flat on
its print face.</p>
<table><tr><th class="q">#</th><th>Filament</th><th>Parts</th><th class="q">Time</th><th class="q">Plastic</th></tr>%s</table>
<p class="small muted" style="margin-top:4pt">Times and weights above are Bambu Studio's estimates for an A1 with a
0.4 mm nozzle. The plate called Brass is brass-coloured PLA.</p>
<div class="cols" style="margin-top:8pt;align-items:flex-start">
<div class="box"><h3>Settings</h3><ul class="small">
<li>0.20 mm layers, three walls, 15 %% infill, no brim, except as below.</li>
<li><b>0.12 mm layers, 5 walls, 6 top/bottom layers</b> for both clear parts (cylinder block and chest cover) so
they hold air and match the clear fit-test coupon.</li>
<li><b>0.12 mm layers</b> for the pistons (4 walls), the three crank discs, valve disc, seal washer, 0.24 mm valve
shim (2 layers), and hose barb.</li>
<li><b>Solid (100 %% infill)</b> for tube retainers, crank discs, valve parts, shim, eccentric rods & cheeks,
piston rods, bushings, hose barb, and flywheel.</li>
<li>4 walls & 25 %% infill for the foot; 4 walls & 6 bottom layers for the column (lapped valve seat); 5 walls for
the rocker arms.</li></ul></div>
<div class="box"><h3>100 %% support-free</h3><ul class="small">
<li><b>Zero supports anywhere.</b> Every part — including the flat-faceted hose barb, blind double-D crank pockets,
rear chest-cover counterbores, and 32° angled flywheel clamp — prints directly on the bed with no supports.</li>
<li>The barb's deep 8.5 mm M8 × 1.25 socket in the chest cover also accepts any bought brass M8 × 1.25 barb.</li>
</ul>
<h3 style="margin-top:6pt">The two clear parts</h3><ul class="small">
<li>The project prints both in clear PETG, though clear PLA holds air equally well (airtightness depends on wall
count and layer height).</li>
<li>If using clear PLA, print plate 1 (the clear fit-test coupon) in the same clear PLA first.</li>
</ul></div></div>
%s
""" % ("".join(rows), gp.plates_strip(os.path.join(MODEL, "print", "steam-engine-opposed-piston-A1.svg"),
                                      [p["name"] for p in pl["plates"]]))
    return doc.page(body, "Printing the parts")


def dots(base, step, n):
    """'one dot is 5.8, two dots 5.9, ...': n sizes a step apart, the second of them the size the parts have."""
    words = ["one dot is", "two dots", "three dots", "four dots"]

    def size(x):
        s = "%.2f" % x
        return s[:-1] if s.endswith("0") else s

    return ", ".join("%s %s" % (words[k], size(base + step * (k - 1))) for k in range(n))


def fit_rows():
    return [
        ("fit_test_piston_1", "Each of the four piston slugs, dropped square into a clean tube half held upright",
         "The largest one that slides right through under its own weight, from either end, is your piston size. The "
         "slugs are marked inside with their diameters",
         "Set <code>piston_d</code> to that slug's number. If none slides, set it 0.2 smaller and print the four "
         "again; if even the four-dot one slides, 0.2 larger"),
        ("fit_test_tube", "The tube pushed through each of the three rings of the clear coupon, with a greased "
         "30 × 2 O-ring in the ring's groove", "Go through with a firm push by hand with an airtight seal",
         "The ring that does gives <code>tube_groove_d</code>: %s" % dots(float(GROOVE_D), 0.2, 3)),
        ("bearing_front", "A 624 bearing in the pocket at the left end of the clear coupon and in the smaller pocket "
         "of the bearing plate; a 687 bearing in the plate's larger pocket", "Go in with firm thumb pressure or a "
         "gentle squeeze in a vice, stay in, and push out again through the hole behind",
         "<code>bearing_fit</code> 0.05 larger if too hard, 0.05 smaller if loose"),
        ("fit_test_bearings", "A 687 pressed over each of the three ribbed stubs on the bearing plate",
         "Need a firm press, and then not turn on the stub",
         "The stub that does gives <code>spigot_grip_d</code>: %s. To remove the bearing, pry straight off under "
         "its outer ring from opposite sides" % dots(float(GRIP), 0.1, 3)),
        ("fit_test_bushing", "The small bushing in each of the four eyes of the grey bar",
         "Turn freely, with no shake you can feel",
         "The eye that does gives <code>eye_d</code>: %s" % dots(float(EYE), 0.1, 4)),
        ("fit_test_pins", "A 3 mm rod in hole P, and a 3 mm rod in hole 31",
         "P needs a firm press and stays put; 31 turns smoothly without shake (chase with a 3.0 mm bit if tight)",
         "Press hole: <code>rod3_press_d</code> ±0.05. Running hole: <code>rod3_pilot_d</code> ±0.05"),
        ("fit_test_pins", "A 4 mm rod in holes 22 and 21",
         "Slips cleanly into 22 (clamped by captive M3 nuts) and turns freely in 21 (valve disc & seal washer)",
         "Clamp bore: <code>rod4_clamp_d</code> ±0.05. Free bore: <code>rod4_pilot_d</code> ±0.05"),
        ("fit_test_pins", "An M3 screw in hole T, and one in hole C",
         "T cuts/holds a crisp thread without splitting; C lets the screw slide freely through",
         "Splits: <code>tap_d</code> 0.1 larger. Strips: 0.1 smaller. Tight in C: <code>clr_d</code> 0.1 larger"),
        ("barb", "Your M8 × 1.25 barb (printed or brass) in the threaded socket at the right end of the clear coupon",
         "Screws in smoothly by hand (seals with a turn of PTFE tape)", ""),
    ]


def fit_page(doc, d):
    rows = "".join('<tr><td style="width:0.5in"><img src="%s"></td><td>%s</td><td>%s</td><td class="small">%s</td></tr>'
                   % (part_img(p), E(a), E(b), c) for p, a, b, c in fit_rows())
    body = band("Before you build · 2", "The fit test")
    body += """<p>Plates 1, 2 and 3 carry nearly every fit in the engine. Print them first in the filaments you will
use, check each fit below, and only then print plates 4 to 8. In every row of dots, two dots is the nominal size
the engine's parts are drawn with.</p>
<table class="jobs"><tr><th></th><th>Try</th><th>It should</th><th>If it does not</th></tr>%s</table>
<div class="cols" style="margin-top:8pt">
<div class="box"><h3>If a size needs changing</h3><p class="small">Write it into <code>fits.json</code> in the
model's folder, for example <code>{"piston_d": 25.95, "eye_d": 6.0}</code>, and run <code>scripts/build.sh</code>.
It rebuilds every part and print project with your sizes (requires <code>solidcraft-cli</code>). Without it, a
piston can still be tuned in Bambu Studio: unlock uniform scaling and scale X and Y only (not Z) by your target
size ÷ 25.9 (e.g., 100.19 %% for 25.95 mm).</p></div>
<div class="box tip"><h3>The pistons matter most</h3><p class="small">When printed, test each piston in its own
tube half. Oil it lightly, hold the tube upright, close the bottom with a finger and drop the piston from the top.
It should sink slowly on trapped air (10+ seconds to drop 20 mm) and fall freely when you lift your finger. If it
drops in 2–3 seconds, print 0.05 mm larger; if it sticks, polish round and round in a loop of 800-grit paper.</p></div>
</div>""" % rows
    return doc.page(body, "The fit test")


TAP = [
    ("cyl_block", "Cylinder block", "8 holes: the four in its flat back (8 mm deep) and the four on its top and bottom "
     "faces (9 mm deep) for the brass tube retainers"),
    ("column", "Column", "6 holes: the four in its back face (for the rear-bolted chest cover) and the two in its left "
     "and right flanks (for the foot's A-frame buttresses)"),
    ("crank_hub", "Crank hub", "1 hole: the web screw hole beside the bore (the shaft set screw uses a captive M3 hex "
     "nut — do not tap it)"),
    ("crank_web", "Crank web", "1 hole: the cap screw hole through the middle of its front spigot (tap from the back)"),
    ("ecc_rod_r", "Eccentric rods (2)", "1 hole each: the fork cheek screw hole through the block of the fork"),
    ("foot", "Foot (optional)", "4 holes: two on top for the column front pads, and two in the front edge for the arm "
     "pivots — tap them M3 or let the screws cut their own threads"),
]


def ready_page(doc, d):
    tap = "".join('<tr><td style="width:0.5in"><img src="%s"></td><td><b>%s</b></td><td>%s</td></tr>'
                  % (part_img(p), E(t), E(w)) for p, t, w in TAP)
    body = band("Before you build · 3", "Getting the parts ready")
    body += """<p>Do all tapping, lapping and bearing prep before assembling the engine. Thanks to v2's captive M3
hex nuts and tuned bores, <b>no wire-gauge (#21/#22/#31/#32) drills are needed</b> — simply chase any tight 3 mm
pin hole lightly by hand with a 3.0 mm drill bit (pistons, piston-rod eyes, eccentric rods, fork cheeks).</p>
<h3>Tap M3 (by hand, straight, backing out often to clear chips)</h3>
<table class="jobs"><tr><th></th><th>Part</th><th>Holes</th></tr>%s</table>
<p class="small muted" style="margin-top:3pt">Notice that the chest cover, valve driver and flywheel need <b>no
tapping</b>: the cover bolts through clearance holes into the column, and the driver and flywheel use captive M3
hex nuts.</p>
<div class="box" style="margin-top:8pt"><h3>Lap the valve faces flat</h3>
<div class="cols"><div>
<p class="small">Wet-sand on 400-grit and then 800-grit abrasive paper laid flat on glass or a mirror tile, using
figure-of-eight strokes and rotating the part often. Rinse clean and dry thoroughly. Flatness here decides how
little air the valve wastes.</p></div>
<div style="flex:1.3"><ul class="small" style="margin:0">
<li>the <b>column's back face</b> around the shaft hole, where the %g mm valve disc turns, until evenly satin-dull;</li>
<li>the <b>valve disc's front face</b> (the side with the exhaust pocket), until evenly dull all over;</li>
<li>the <b>seal washer's bed face</b>, a few light passes to remove any first-layer ridge.</li></ul></div></div></div>
<div class="box tip" style="margin-top:8pt"><h3>Optional: flush bearings for ultra-low starting pressure</h3>
<p class="small">For the lowest starting pressure (3–5 kPa / under 1 psi), flush the thick factory grease out of all
four ball bearings (2 × 624ZZ, 2 × 687ZZ) with isopropyl alcohol, spin dry, and add one drop of thin sewing-machine
oil to each.</p></div>
<p class="small muted" style="margin-top:6pt">Then do the six quick sub-assemblies on the bench: steps A to F,
starting on page {bench}.</p>""" % (tap, 2 * VALVE_R)
    return doc.page(body, "Getting the parts ready")


PHASES = [("On the bench first", "b_front"), ("The frame and cylinder", "column"), ("The crank, on the bench", "shaft"),
          ("Shaft and valve", "crank_in"), ("Arms and pistons, one side and then the other", "bushing"),
          ("Finishing", "align")]


def map_page(doc, numbers):
    cells = []
    first = {sid: t for t, sid in PHASES}
    for step in BENCH + ENGINE[:14] + VALVE + ENGINE[14:]:
        if step["id"] in first:
            cells.append('<div class="phase">%s</div>' % E(first[step["id"]]))
        cells.append('<div class="m"><span class="n%s">%s</span><div class="pic"><img src="%s"></div><div class="t">%s'
                     '</div></div>' % (" gov" if step in VALVE else "", numbers[step["id"]],
                                       img("steps/%s.png" % step["id"]), E(step["title"])))
    body = band("Assembly", "The build at a glance")
    body += ('<p class="small muted">Six sub-assemblies on the bench, then the frame & clamped cylinder, the crank, '
             'shaft & valve, both arms & pistons, and the 97 mm flywheel. Yellow numbers are valve timing (step 14).</p>')
    body += '<div class="map">%s</div>' % "".join(cells)
    return doc.page(body, "The build at a glance")


def label(src, d):
    """The name on a part's chip in a step."""
    title = plain(d["title"][src])
    if d["kind"].get(src) == "hardware":
        m = re.match(ROD, d["note"].get(src, ""))
        if m:
            return "%s Ø%s × %g" % (title, m.group(1), float(m.group(2)))
        for word, short in (("624ZZ", "624ZZ bearing"), ("687ZZ", "687ZZ bearing"), ("O-ring 30", "O-ring 30 × 2"),
                            ("O-ring 22", "O-ring 22 × 2"), ("Cylinder tube", "Tube half"),
                            ("Flywheel weights", "Wheel weights, %d" % int(WEIGHTS))):
            if title.startswith(word) or word in title:
                return short
    return title


CHECKS = {
    "tubes": "Look through the clear block: both acrylic tubes are seated home against their stops.",
    "retainers": "Both brass retainers hug the tube ends cleanly; neither tube can budge outward.",
    "rod_home": "The crank hub's set screw points straight up.",
    "arm": "The arm swings freely on its proud bushing shoulder with a trace of front-to-back play.",
    "run_in": "A flick carries the 97 mm wheel cleanly round a turn or more with no tight spot or shaft play.",
}


def valve_pages(doc, need, numbers):
    """Two yellow-banded pages between steps 14 and 15."""
    head = '<div class="sect">Assembly · step 14 · setting the valve, from behind</div>'
    first = doc.page(head + "".join(gp.step_block(s, numbers[s["id"]], need[s["id"]], gov=True) for s in VALVE[:2]), None)
    notes = """<div class="half"><div class="cols">
<div style="flex:0.9"><img src="%s" style="width:100%%;max-height:3.9in;object-fit:contain"></div>
<div>
<div class="box"><h3>Why two rods and a shim</h3><p class="small">The valve must open just past inner dead centre.
The 50 mm rod locks the crank there, the 20 mm rod holds the valve disc at opening, and the printed 0.24 mm shim
sets a tiny axial float so supply air seats the disc flat without the driver pinching it. The engine then runs
clockwise seen from the front.</p></div>
<div class="box tip" style="margin-top:8pt"><h3>To run it the other way</h3><p class="small">Stand the 20 mm rod in
the left-hand timing hole (seen from behind) and turn both disc and driver clockwise against the rod. The disc is
symmetric, so timing is identical in reverse.</p></div>
<div class="box" style="margin-top:8pt"><h3>10-second re-timing later</h3><p class="small">Loosen the flywheel's 32°
rear-angled screw with a straight hex key, slide the wheel off, and unbolt the four rear <b>M3 × 20</b> chest-cover
screws — zero disturbance to the cranktrain or pistons! Slip the 50 mm rod home, loosen the driver's M3 × 8 screw,
and repeat from step 3·4.</p></div>
</div></div></div>""" % img("valve.png")
    doc.page(head + gp.step_block(VALVE[2], numbers[VALVE[2]["id"]], need[VALVE[2]["id"]], gov=True) + notes, None)
    return first


RUNNING = """<div class="half"><div class="cols"><div>
<h2 style="margin-bottom:6pt">Running</h2>
<p>Connect a 5–6 mm soft hose from an air pump or regulated supply set to <b>3 to 10 kPa (0.5 to 1.5 psi)</b>.
Because the O-ring-sealed acrylic tubes and lapped rotary valve leak almost nothing, the v2 engine typically starts
cleanly under 1 psi — you can even blow it round by mouth! The printed air compressor in this repository, with a
soda bottle as a tank, is an ideal match.</p>
<p>Give the 97 mm flywheel a gentle flick in the timed direction (clockwise seen from the front) as the air comes
on. With 24 rim weights (2.4× higher inertia than v1), it ticks over smoothly at low RPM.</p>
</div><div>
<div class="box warn"><h3>Air only — never steam</h3><p class="small">PLA softens around 60 °C, so never run on live
steam. Keep supply pressure gentle (3–20 kPa / 0.5–3 psi): higher pressure is unnecessary and only increases valve
drag.</p></div>
<div class="box tip" style="margin-top:8pt"><h3>If it will not run</h3><p class="small">Check the troubleshooting
list on the back page: binding linkage, valve flatness/float, or timing direction.</p></div>
</div></div></div>"""


def back_page(doc):
    body = band("Quick reference", "Running your engine")
    body += """<div class="cols"><div>
<img src="%s" style="width:100%%;max-height:3.3in;object-fit:contain;margin-bottom:6pt">
<div class="box"><h3>Care</h3><ul class="small">
<li>Air only, never steam. Keep out of hot cars and sunny windows: PLA softens at 60 °C.</li>
<li>A drop of thin oil now and then on each pin, both pivot bushings, both pistons, and on the valve face (down the
hose barb).</li>
<li>All three shaft clamps (crank hub, valve driver, flywheel) use captive M3 hex nuts — tighten firmly without
worrying about stripping PLA threads.</li></ul></div>
</div><div>
<div class="box"><h3>If it will not run</h3><ul class="small">
<li><b>Turn it by hand with no air.</b> A flick should carry the 97 mm flywheel round a turn or more. If it binds,
loosen one thing at a time: the flywheel clamp (back it off a hair from the rear bearing), fork cheeks, or pivot
screws.</li>
<li><b>Listen for air</b> with the crank held still. Steady hissing out the front bearing vents means the valve
faces need more lapping, or the 0.24 mm shim was left in / the driver is pinching the disc. Air out the rear
bearing means the seal washer needs a smear of grease. Air past the tubes means the pistons are loose.</li>
<li><b>It kicks back and stops.</b> The valve is timed for the opposite direction or the driver slipped. Pull the
flywheel and rear-bolted chest cover to re-time in seconds (page {valve}).</li>
<li><b>It runs, then slows as it warms.</b> A piston is slightly tight — polish it gently in 800-grit paper.</li>
</ul></div>
<p class="small muted" style="margin-top:8pt">The linkage is based on Elmer Verburg's <i>Opposed Piston Steam
Engine</i> in <i>Steam and Stirling Engines You Can Build</i> (1.5× scale), redesigned for 100 %% support-free 3D
printing and low-pressure air operation.</p>
<p class="small muted">Designs, STLs, print projects, pictures and this guide: CC BY-NC-SA 4.0. Every file is made
by the generator in <code>scripts/</code>; this guide is <code>scripts/guide.py</code>.</p>
</div></div>
<div class="notes"><h3>Notes</h3>%s</div>""" % (img("engine_rear.png"), '<div class="line"></div>' * 9)
    return doc.page(body, "Quick reference")


def main():
    d = gp.load()
    # Fall back to tracked print/steam-engine-opposed-piston-A1.txt if build/plates.txt lacks Bambu Studio output
    if not d["engine_plates"]["total"]:
        d["engine_plates"] = gp.plates(os.path.join(MODEL, "print", "steam-engine-opposed-piston-A1.txt"))
    printed = [p for p in d["engine"]["parts"] if not p["name"].startswith("fit_test")]
    n_printed = sum(p.get("count", 1) for p in printed)
    screws, _ = gp.fastener_counts(d["model"])
    n_screws = sum(len(v) for v in screws.values())
    numbers = {s["id"]: "ABCDEFGH"[i] for i, s in enumerate(BENCH)}
    numbers.update({s["id"]: str(i + 1) for i, s in enumerate(ENGINE)})
    numbers.update({s["id"]: s["number"] for s in VALVE})
    need = gp.need_list(d, BENCH + ENGINE[:14] + VALVE + ENGINE[14:], label)

    # two passes: the first finds the page numbers the contents and cross-references need
    pages = {}
    for _ in range(2):
        doc = Doc(CSS)
        cover(doc, d, n_printed, n_screws)
        contents = [(t, pages.get(t, "")) for t in ("The printed parts", "Hardware and supplies", "Life-size gauges",
                                                     "Printing the parts", "The fit test", "Getting the parts ready",
                                                     "The build at a glance", "On the bench: steps A to F",
                                                     "Assembly: steps 1 to %d" % len(ENGINE), "Setting the valve",
                                                     "Running", "Quick reference")]
        intro(doc, d, contents)
        pages["The printed parts"] = printed_parts(doc, d)
        pages["Hardware and supplies"] = hardware(doc, d)
        pages["Life-size gauges"] = gauges(doc, d)
        pages["Printing the parts"] = printing_page(doc, d)
        pages["The fit test"] = fit_page(doc, d)
        pages["Getting the parts ready"] = ready_page(doc, d)
        pages["The build at a glance"] = map_page(doc, numbers)
        pages["On the bench: steps A to F"] = gp.step_pages(doc, BENCH, numbers, need, CHECKS,
                                                             section="Getting ready · on the bench")
        pages["Assembly: steps 1 to %d" % len(ENGINE)] = gp.step_pages(doc, ENGINE[:14], numbers, need, CHECKS,
                                                                        section="Assembly")
        pages["Setting the valve"] = valve_pages(doc, need, numbers)
        gp.step_pages(doc, ENGINE[14:], numbers, need, CHECKS, section="Assembly", tail=RUNNING)
        pages["Running"] = len(doc.pages)
        pages["Quick reference"] = back_page(doc)
    gp.write_pdf(doc, {"{plates}": pages["Printing the parts"], "{fit}": pages["The fit test"],
                       "{bench}": pages["On the bench: steps A to F"], "{valve}": pages["Setting the valve"],
                       "{board_step}": numbers["board"]})


if __name__ == "__main__":
    main()
