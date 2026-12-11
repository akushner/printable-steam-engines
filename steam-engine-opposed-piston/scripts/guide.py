"""The printable build guide: docs/BUILD_GUIDE.pdf, a US Letter booklet with a picture for every step.

    python3 guide_render.py     the pictures, into build/guide/ (after build.sh)
    python3 guide.py            lays the pages out as HTML and prints them to PDF with Google Chrome

The parts, the screw counts, the plates, the engine's size and the life-size gauges are read from what
the generator wrote (build/parts.txt, build/model.json, build/plates.json and .txt) and from layout.py,
so they follow the design. The words follow docs/PRINT_AND_ASSEMBLY.md, step for step: the steps are in
guide_steps.py, the rest of the pages here. If one changes, change the other. What the pages are made
of (the style, the step blocks, the life-size drawings) is lib/guide_pages.py, which the other models'
guides use too."""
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
TITLE = "Opposed Piston Engine"
gp.setup(MODEL, TITLE, twin)

ROD = r"(\d) mm steel(?: or brass)? rod, ([\d.]+) mm long"      # how a part's note says it is cut from rod
LOOSE = [(50.0, "loose rod: it holds the crank while the valve is set"),     # the two 3 mm rods that are tools, not parts
         (20.0, "loose rod: it holds the valve disc")]

CSS = """
.map { grid-template-columns: repeat(8, 1fr); gap: 4pt }
.map .m { padding: 3pt } .map .m .pic { height: 0.7in } .map .m img { max-height: 0.7in }
.map .m .t { font-size: 6.6pt; line-height: 1.12; min-height: 15pt } .map .m .n { font-size: 8pt }
.phase { margin-top: 2pt }
.jobs td, .jobs th { padding: 2pt 5pt } .jobs td { font-size: 8.6pt; line-height: 1.24 }
.jobs td img { height: 0.32in; max-width: 0.46in; object-fit: contain; vertical-align: middle }
.num.gov { font-size: 10.5pt }
.half { padding: 12pt 0 0 }
"""


# --- what the generator wrote -------------------------------------------------------------------------

def where(f):
    """Where a screw goes, in the hardware list's words."""
    return {("foot", "column"): "foot to column", ("column", "cylinder block"): "cylinder block, from behind the column",
            ("column", "chest cover"): "chest cover, from the front of the column",
            ("crank_hub", "set screw on the shaft's flat"): "set screw in the crank hub",
            ("crank_web", "web to hub"): "crank web", ("crank_cap", "cap to web"): "crank cap",
            ("rod_cheek_r", "fork cheek"): "fork cheeks", ("rod_cheek_l", "fork cheek"): "fork cheeks",
            ("bushing_r", "arm pivot"): "arm pivots", ("bushing_l", "arm pivot"): "arm pivots",
            ("valve_driver", "set screw on the shaft"): "set screw in the valve driver",
            ("flywheel", "set screw on the shaft's flat"): "set screw in the flywheel"}[(f["host"], f["use"])]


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
    size = gp.overall_size(d, lambda part, body: body.startswith("#4"))     # without the screws down into a board
    body = """
<div class="top">
  <div class="eyebrow">Build guide · 3D-printed · runs on air</div>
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
        ("2 · Fit test", "plates 1 to 4 first"),
        ("3 · Prepare", "cut, drill, tap, rub"), ("4 · Assemble", "%d steps" % len(ENGINE)),
        ("5 · Set valve", "with two loose rods"), ("6 · Run", "on 3 to 10 kPa")])


def intro(doc, d, contents):
    toc = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), p) for t, p in contents)
    body = band("Start here", "How the engine works") + """
<div class="cols">
<div style="flex:1.2">
<img src="%s" style="width:100%%;max-height:3.15in;object-fit:contain;margin:-4pt 0 4pt">
<p>Two <b>pistons</b> face each other in one clear <b>cylinder</b>. The <b>valve</b> lets air into the
space between them, and the air pushes both outward, one to the left and one to the right, equally hard.</p>
<p>Each piston is joined by a short <b>piston rod</b> to the top of a tall <b>rocker arm</b>. The arm is a
lever. Its bottom end turns on a pivot on the foot, so when the piston pushes its top outward, its middle
moves outward too, half as far.</p>
<p>From the middle of each arm an <b>eccentric rod</b> runs inward to the <b>crank</b> on the front of the
shaft. The crank has two throws, on opposite sides of the shaft's centre, so both rods turn the shaft the
same way.</p>
<p>After half a turn the pistons are as far apart as they go. The valve, a brass-coloured disc that turns with the
shaft against the back of the column, shuts off the supply and lets the used air out. The red
<b>flywheel</b> keeps the shaft turning, the crank pulls the arms back in, and it starts again: one push
for each turn.</p>
<div class="box" style="margin-top:8pt"><h3>Not built yet</h3>
<p class="small">This guide was made from the computer model. Nobody has built this engine yet. If a step turns
out wrong, the model is what to trust: open <code>solidcraft/assembly.solidcraft</code>, or look at the pictures
in <code>snapshots/</code>.</p></div>
</div>
<div style="flex:1">
<div class="box"><h3>In this guide</h3><table class="small">%s</table></div>
<div class="box tip" style="margin-top:8pt"><h3>Reading the pictures</h3>
<ul class="small">
<li>Parts added in a step are drawn in their colours, pulled out a little, with an
<b style="color:#f26b1d">orange arrow</b> showing which way they go in.</li>
<li>Parts fitted in earlier steps are drawn <b>pale</b>.</li>
<li>The two loose rods that hold the crank and the valve while the valve is set are drawn
<b style="color:#2f7fd0">blue</b>. They come out again.</li>
<li><b>Left</b> and <b>right</b> are as you see them from the front of the engine, where the crank is. The
flywheel is at the back.</li>
</ul></div>
<div class="box warn" style="margin-top:8pt"><h3>Air only, and not much of it</h3>
<p class="small">PLA softens at about 60 °C: steam will ruin the engine. It wants 3 to 10 kPa of air, half a psi to a
psi and a half. Never more than about 20 kPa (3 psi): the tube halves are held in the block only by their
O-rings.</p></div>
</div>
</div>
<div class="flow">%s</div>
""" % (img("engine_front.png"), toc, flow(d))
    return doc.page(body, "How the engine works")


GROUPS = [
    ("Frame and cylinder", ["foot", "column", "cyl_block", "chest_cover", "barb"]),
    ("Pistons, arms and rods", ["piston_r", "piston_rod_r", "arm_r", "bushing_r", "ecc_rod_r", "rod_cheek_r"]),
    ("Crank, valve and flywheel", ["crank_hub", "crank_web", "crank_cap", "valve_disc", "valve_driver", "seal_washer",
                                   "flywheel", "tyre"]),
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
    body += ('<p class="muted small">Every part of the engine, with how many to print. The square and the word beside '
             'it are the filament the print project uses: its colour, and PLA or PETG. The colours are only a '
             'suggestion, except that the cylinder block and the chest cover should be clear, so that the pistons '
             'and the valve show through them. Clear PLA will do instead of clear PETG; then print the fit test\'s '
             'tube coupon in it too. Either plastic prints frosted, not clear like glass. The print project in '
             '<code>print/</code> has every part laid out on plates, one filament to a plate, two for the barb (page {plates}).</p>')
    for title, names in GROUPS:
        body += '<div class="group">%s</div>' % E(title) + cards(d, names)
    body += """<div class="box tip" style="margin-top:10pt"><b>Print the first four plates before the rest.</b>
Plate 1 is the hose barb. Plates 2, 3 and 4 are the fit test: small pieces that carry nearly every fit in the
engine, so that a size that is wrong for your printer and filament shows up in an hour and not at the end
(page {fit}).</div>"""
    return doc.page(body, "The printed parts")


# What the rods can be made of. The forces behind it are worked out in docs/DESIGN.md ("Which metal").
WHICH_METAL = """<div class="box tip small" style="margin-top:6pt"><b>Which metal for the rods?</b>
<b>Brass</b> is the easiest to saw and file, and strong enough for every rod here. <b>Steel</b> is stronger, which
matters only for the shaft, and only for long running near the 20 kPa limit. If you use it, choose mild steel, drill
rod (silver steel) or 303 stainless: a file will not cut a hardened shaft, and music wire is slow, hard work.
<b>Hard aluminium</b> (6061, 6082, 2011) is strong enough too, but soft aluminium bends: use only rod marked with
one of these. Buy <b>metric</b> rod and check it measures 3.00 and 4.00&nbsp;mm: 1/8&nbsp;in is too thick for the
3&nbsp;mm holes, and 5/32&nbsp;in a little thin for the bearings, which the 4&nbsp;mm rod must fit without shake.</div>"""


def hardware(doc, d):
    screws, washers = gp.fastener_counts(d["model"], use=where)
    rows = []
    for spec in sorted(screws, key=screw_key):
        uses = {}
        for u in screws[spec]:
            uses[u] = uses.get(u, 0) + 1
        rows.append((spec + " button head screw", len(screws[spec]),
                     ", ".join("%s%s" % (u, " (%d)" % k if k > 1 else "") for u, k in uses.items()), None))
    rows.append(("M3 washer, 7 mm outside", washers,
                 "under the block's and the cover's screws, the web's and the cap's, and the two arm pivots'", None))
    rows.append(("Ball bearing 624ZZ, 4 × 13 × 5", count(d, "624ZZ"), "the shaft", "bearing_front"))
    rows.append(("Ball bearing 687ZZ, 7 × 14 × 5", count(d, "687ZZ"), "the eccentric rods", "bearing_rod_r"))
    rows.append(("O-ring 30 × 2 (30 inside, 2 thick), nitrile rubber", count(d, "O-ring 30"),
                 "round each tube half, and under the chest cover", "oring_tube_r"))
    rows.append(("O-ring 22 × 2, nitrile rubber", count(d, "O-ring 22"), "between the column and the cylinder block",
                 "oring_block"))
    rows.append(("Clear acrylic tube, %g mm outside, %g inside" % (TUBE_OD, TUBE_ID),
                 "%d × %g mm" % (count(d, "Cylinder tube"), TUBE_HALF),
                 "the cylinder. The air compressor in this repository uses the same tube", "tube_r"))
    cut = rods(d)
    rows.append(("Metal rod Ø4", "%g mm" % sum(n * k for dia, n, what, k in cut if dia == 4), "the shaft",
                 gp.rod_icon(4, max(n for dia, n, what, k in cut if dia == 4))))
    three = [(n, what, k) for dia, n, what, k in cut if dia == 3]
    rows.append(("Metal rod Ø3", "about %d mm" % (10 * round((sum(n * k for n, what, k in three) + len(three) * 1.5) / 10 + 0.5)),
                 "; ".join("%s%g mm %s" % ("%d × " % k if k > 1 else "", n, what.split(":")[0] + ("s" if k > 1 else ""))
                           for n, what, k in three) + ". The loose rods hold the crank and the valve while the valve is set",
                 gp.rod_icon(3, max(n for n, what, k in three))))
    rows.append(("Stick-on steel wheel weights, 1/8 oz segments", "%d segments" % int(WEIGHTS),
                 "the flywheel's rim. Each is about 10.6 mm along the strip and 13.2 across. Leave them joined by "
                 "their tape", "flywheel_weights"))
    rows.append(("Soft hose, 5 to 6 mm bore", "", "from the air supply to the barb", None))
    rows.append(("Silicone grease, thin oil, PTFE tape", "", "the O-rings; the pins and the pistons; the barb's thread",
                 None))
    for spec, uses in gp.other_fasteners(d["model"]).items():
        rows.append((spec.replace("3/4 in", "¾ in"), len(uses), "only if you fix the engine to a board (step {board_step})",
                     None))
    tr = "".join('<tr><td style="width:0.55in;padding:1pt 5pt">%s</td><td style="padding:1pt 5pt"><b>%s</b><br><span class="muted small">%s</span></td>'
                 '<td class="q">%s</td></tr>' % (gp.table_picture(pic), E(t), E(w), q) for t, q, w, pic in rows)
    body = band("What you need · 2", "Hardware and supplies")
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
    # the repository's jigs folder, beside the engine's own, has a printed jig with a slot for this length
    s.append('<text x="%g" y="%g" fill="#6b737b">a jig for this cut: jigs/</text>' % (w + 5, 2 + h / 2 + 7))
    s.append('<text x="%g" y="%g" fill="#6b737b">in the repository; not tried</text>' % (w + 5, 2 + h / 2 + 11))
    s.append('</svg>')
    return "".join(s)


def gauges(doc, d):
    screws, _ = gp.fastener_counts(d["model"])
    specs = sorted(screws, key=screw_key)
    screws_svg = gp.screws_svg(specs, lambda spec: "%d needed" % len(screws[spec]))
    front, rear = HUB_SET_Y - SHAFT[0], SHAFT[1] - FLY_SET_Y          # each flat's middle, from its end of the shaft
    bars = []
    for dia, length, what, k in rods(d):
        flats = [(front - SHAFT_FLAT[1] / 2, SHAFT_FLAT[1]), (length - rear - SHAFT_FLAT[1] / 2, SHAFT_FLAT[1])] if dia == 4 else []
        if dia == 4:
            what += ": the left end here is the front, which goes into the crank hub"
        bars.append((length, dia, what + (" (cut %d)" % k if k > 1 else ""), False, flats))
    body = band("What you need · 3", "Life-size gauges")
    body += """<div class="box warn small" style="display:flex;gap:12pt;align-items:center">
<div style="flex:1"><b>Print this page at 100 %% (“Actual size”, no “fit to page”).</b> Then check it: the ruler
should measure exactly 100 mm. If it doesn't, the gauges are the wrong size.</div>
<div>%s</div></div>""" % gp.ruler_svg()
    body += ('<h3>Screws, drawn actual size</h3><p class="small muted">Lay a screw on its drawing to tell the '
             'lengths apart. They are measured under the head.</p>' + screws_svg)
    body += ('<h3>Rods and tube: cutting gauge</h3><p class="small muted">Lay the rod on its bar, mark it at the red '
             'line and cut. The red bands on the shaft are the two flats to file, both on the same side.</p>'
             + '<div style="position:relative">%s<div style="position:absolute;right:0;bottom:1mm">%s</div></div>'
             % (gp.rods_svg(bars), tube_svg()))
    body += """<div class="cols" style="margin-top:0">
<div class="box"><h3>Cutting the rods and the tube</h3><ul class="small">
<li><b>The shaft.</b> Take the sharp edge off both ends. File two flats on one side: each %g mm long and
%g mm deep (%g mm across the flat), with sloping ends, no sharp step. Their middles are %g mm from the front
end and %g mm from the rear end: so nearly alike that the shaft works either way round.</li>
<li><b>The pins.</b> Round their ends with a file, so that they start in their holes and cannot scratch.</li>
<li><b>The tube.</b> Saw it gently with a fine blade, turning it as you go. Square ends; half a millimetre
either way does not matter. Scrape the sharp edge off the inside of each end. File the outside edge of one end
of each piece to a small bevel: that end goes into the block, past the O-ring.</li></ul></div>
<div class="box" style="flex:0.85"><h3>Tools</h3><ul class="small">
<li>2 mm hex key, the ordinary L-shaped kind</li>
<li>Number drills #21, #22, #31 and #32, and a pin vice or a tap wrench to turn them by hand</li>
<li>M3 tap; a bottoming tap helps in blind holes</li>
<li>Caliper, fine saw, flat file, needle file, deburring tool</li>
<li>Abrasive paper, 400 and 800 grit, on glass or a mirror tile</li>
<li>Small pliers or a vice, to press pins and bearings</li>
<li>A 1/16 in drill and a screwdriver, for a board</li></ul></div></div>""" % (
        SHAFT_FLAT[1], SHAFT_FLAT[0], 4.0 - SHAFT_FLAT[0], front, rear)
    return doc.page(body, "Life-size gauges")


def filament_name(d, name):
    """A filament as the plate table names it: "Dark grey PLA", "Clear PETG". Brass here is a colour, not a plastic
    with metal in it, so the table says so."""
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
        what = ", ".join("%s%s" % ("%d\u00a0×\u00a0" % k if k > 1 else "", t[0].lower() + t[1:] if not t.startswith("Fit") else
                                   t[0].lower() + t[1:]) for t, k in tally.items())
        fils = sorted({made[n]["filament"] for n in names}, key=lambda f: -sum(1 for n in names if made[n]["filament"] == f))
        support = sorted({made[n]["support"] for n in names if made[n].get("support")})
        rows.append('<tr><td class="q">%d</td><td class="nw">%s<b>%s</b>%s</td><td class="small">%s</td><td class="q">%s</td>'
                    '<td class="q">%d g</td></tr>'
                    % (p["n"], swatch(d["swatch"][fils[0]]),
                       E(filament_name(d, fils[0])),
                       "".join(' <span class="muted small">+ %s support</span>' % E(s.replace("Clear ", "")) for s in support),
                       E(what[0].upper() + what[1:]), p["time"], p["g"]))
    t = pl["total"]
    rows.append('<tr><td></td><td><b>All %d plates</b></td><td class="small muted">Rows are rounded, so they may not add '
                'up exactly</td><td class="q">%s</td><td class="q">%d g</td></tr>' % (t["plates"], t["time"], t["g"]))
    body = band("Before you build · 1", "Printing the parts")
    body += """<p>Open <code>print/steam-engine-opposed-piston-A1.3mf</code> in Bambu Studio. Every part is already on
a plate, one filament to a plate (two for the barb), with all the settings below. Choose your own filament for each colour, then slice
and print one plate at a time. <b>Print plates 1 to 4 first</b>: the hose barb and the fit test (next page). Every
STL in <code>stl/</code> is already lying on the face it prints on, for any other slicer.</p>
<table><tr><th class="q">#</th><th>Filament</th><th>Parts</th><th class="q">Time</th><th class="q">Plastic</th></tr>%s</table>
<p class="small muted" style="margin-top:4pt">Times and weights are Bambu Studio's estimates for an A1 with the
0.4 mm nozzle. The plate the project calls Brass is brass-coloured PLA.</p>
<div class="cols" style="margin-top:8pt;align-items:flex-start">
<div class="box"><h3>Settings</h3><ul class="small">
<li>0.20 mm layers, three walls, 15 %% infill, no brim, except as below. The table gives each plate's
plastic.</li>
<li><b>Five walls and six top and bottom layers</b> for the cylinder block and the chest cover, so that they
hold air. The block also in 0.12 mm layers, for its O-ring grooves.</li>
<li><b>0.12 mm layers</b> for the pistons (four walls), the three crank discs, the valve disc, the seal
washer and the barb.</li>
<li><b>Solid (100 %% infill)</b> for the three crank discs, the valve disc, driver and seal washer, the eccentric
rods and their cheeks, the piston rods, the bushings, the barb and the flywheel.</li>
<li>Four walls and six bottom layers for the column, which prints on its back: that face is rubbed flat as
the valve's seat. Five walls for the rocker arms.</li>
<li>Each fit test piece is sliced as the part it stands for: the bearing plate as the crank, the pins bar as
the arms, the tube coupon as the cylinder block.</li></ul></div>
<div class="box"><h3>Supports</h3><ul class="small">
<li>None, except under the hose barb, which prints on its side: tree support, which leaves its bore
clear.</li>
<li>The barb's support has PETG top layers: PETG bonds poorly to PLA, so it should break away. That needs both
filaments loaded, so the barb has a plate of its own.</li>
<li>With one filament only, change the barb's own settings (beside Process, switch Global to Objects, pick the
barb): Support/raft interface to the barb's filament, Top Z distance 0.2 mm, Top interface spacing 0.5 mm,
Support/object xy distance 0.35 mm. Not tried.</li>
</ul>
<h3 style="margin-top:5pt">The two clear parts</h3><ul class="small">
<li>The project prints both in clear PETG, which the barb's support needs anyway. Clear PLA should hold air as
well: a print leaks by the gaps between its lines, and they depend more on how it is printed than on the
plastic.</li>
<li>With clear PLA, print the clear coupon (plate 2) in it too.</li>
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
         "30 × 2 O-ring in the ring's groove", "Go through with a firm push by hand and then stay put",
         "The ring that does gives <code>tube_groove_d</code>: %s" % dots(float(GROOVE_D), 0.2, 3)),
        ("bearing_front", "A 624 bearing in the pocket at the left end of the clear coupon and in the smaller pocket "
         "of the bearing plate; a 687 bearing in the plate's larger pocket", "Go in with firm thumb pressure or a "
         "gentle squeeze in a vice, stay in, and push out again through the hole behind",
         "<code>bearing_fit</code> 0.05 larger if too hard, 0.05 smaller if loose"),
        ("fit_test_bearings", "A 687 pressed over each of the three ribbed stubs on the bearing plate",
         "Need a firm press, and then not turn on the stub",
         "The stub that does gives <code>spigot_grip_d</code>: %s. To take the bearing off again, pull it straight "
         "off, prying gently under its outer ring from two opposite sides" % dots(float(GRIP), 0.1, 3)),
        ("fit_test_bushing", "The small bushing in each of the four eyes of the grey bar",
         "Turn freely, with no shake you can feel",
         "The eye that does gives <code>eye_d</code>: %s" % dots(float(EYE), 0.1, 4)),
        ("fit_test_pins", "A 3 mm rod in the hole marked P", "Need a firm press and stay put",
         "Loose: <code>rod3_press_d</code> 0.05 smaller. Too hard to press: 0.05 larger"),
        ("fit_test_pins", "The hole marked 31, drilled #31", "Let a 3 mm rod turn freely without shake",
         "The drill sets this fit. If the drill cuts nothing, the printed hole is too big: <code>rod3_pilot_d</code> "
         "0.1 smaller"),
        ("fit_test_pins", "The hole marked 22, drilled #22, and the hole marked 21, drilled #21",
         "The first grips the 4 mm rod, a push fit; the second lets it turn",
         "The drills set these fits too. If one cuts nothing: <code>rod4_pilot_d</code> 0.1 smaller"),
        ("fit_test_pins", "An M3 screw in the hole marked T, and one in the hole marked C",
         "The first cuts its own thread without splitting the bar; the second slides through",
         "Splits: <code>tap_d</code> 0.1 larger. Strips: 0.1 smaller. Tight in C: <code>clr_d</code> 0.1 larger"),
        ("barb", "The barb in the threaded socket at the right end of the clear coupon", "Screw in by hand", ""),
    ]


def fit_page(doc, d):
    rows = "".join('<tr><td style="width:0.5in"><img src="%s"></td><td>%s</td><td>%s</td><td class="small">%s</td></tr>'
                   % (part_img(p), E(a), E(b), c) for p, a, b, c in fit_rows())
    body = band("Before you build · 2", "The fit test")
    body += """<p>Plates 2, 3 and 4 carry nearly every fit in the engine (not the crank's lug slots: those are eased
with a needle file in step 8). Print them in the filaments you will use, with plate 1, check each fit, and only then
print the rest. In every row of dots, two dots is the size the engine's parts are drawn with.</p>
<table class="jobs"><tr><th></th><th>Try</th><th>It should</th><th>If it does not</th></tr>%s</table>
<div class="cols" style="margin-top:8pt">
<div class="box"><h3>If a size needs changing</h3><p class="small">Write it into a file called
<code>fits.json</code> in the model's folder, for example <code>{"piston_d": 25.95, "eye_d": 6.0}</code>, and run
<code>scripts/build.sh</code>. It makes every part and the print project again with your sizes. That needs
SolidCraft's command-line tool. Without it, a tight fit can be eased with abrasive paper or the next drill, but a
loose one needs a new print. A piston can still be printed at another size: in Bambu Studio, unlock uniform
scaling and scale it in X and Y only, not Z, by your size ÷ 25.9. For 25.95 that is 100.19 %%.</p></div>
<div class="box tip"><h3>The pistons matter most</h3><p class="small">When they are printed, try each in its own
tube half. Oil it lightly, hold the tube upright, close the bottom end with a finger and let the piston go from
the top. It should sink slowly on the air trapped under it, taking ten seconds or more to go 20 mm, and drop
freely when you take the finger away. If it sinks in two or three seconds it is too loose: print one 0.05 larger.
If it sticks, rub it round and round in a loop of 800 grit paper until it slides.</p></div>
</div>""" % rows
    return doc.page(body, "The fit test")


DRILL = [
    ("crank_hub", "Crank hub", "the shaft's bore, from the hub end. Stop when the drill's full width shows in the "
     "opening beside the spigot, about 12 mm in. Do not drill into the spigot", "#22"),
    ("flywheel", "Flywheel", "the shaft's bore, right through", "#22"),
    ("valve_disc", "Valve disc, valve driver, seal washer", "the shaft's bore", "#21"),
    ("piston_r", "Pistons (2)", "the wrist pin's hole, right across", "#31"),
    ("piston_rod_r", "Piston rods (2)", "the two holes in the eye", "#31"),
    ("piston_rod_r", "Piston rods (2)", "the one hole at the other end", "#32"),
    ("ecc_rod_r", "Eccentric rods (2), cheeks (2)", "the pin hole at the small end (not the screw hole beside it)",
     "#31"),
]
TAP = [
    ("cyl_block", "Cylinder block", "the four in its flat back, 8 mm deep"),
    ("chest_cover", "Chest cover", "the four in its rim, as deep as the tap will go (about 11 mm). The screw cuts the "
     "rest of the thread: turn it in gently the first time and back it out once"),
    ("crank_hub", "Crank hub", "the set screw's hole in the cone, and the hole through the hub beside the bore"),
    ("crank_web", "Crank web", "the hole through the middle of its spigot (tap it from the back of the disc)"),
    ("ecc_rod_r", "Eccentric rods (2)", "the hole through the block of the fork"),
    ("valve_driver", "Valve driver, flywheel", "the set screw's hole"),
]


def ready_page(doc, d):
    drill = "".join('<tr><td style="width:0.5in"><img src="%s"></td><td><b>%s</b></td><td>%s</td><td class="q">%s</td></tr>'
                    % (part_img(p), E(t), E(w), E(k)) for p, t, w, k in DRILL)
    tap = "".join('<tr><td style="width:0.5in"><img src="%s"></td><td><b>%s</b></td><td>%s</td></tr>'
                  % (part_img(p), E(t), E(w)) for p, t, w in TAP)
    body = band("Before you build · 3", "Getting the parts ready")
    body += """<p>Do all the drilling, tapping and rubbing before you start to put the engine together.</p>
<h3 style="margin-top:4pt">Drill by hand (a power drill melts the plastic), straight, clearing the chips often</h3>
<table class="jobs"><tr><th></th><th>Part</th><th>Hole</th><th class="q">Drill</th></tr>%s</table>
<h3>Tap M3</h3>
<table class="jobs"><tr><th></th><th>Part</th><th>Holes</th></tr>%s</table>
<p class="small muted" style="margin-top:3pt">The four holes in the foot and the column can be tapped too, or the
screws left to cut their own thread.</p>
<div class="box" style="margin-top:8pt"><h3>Rub flat</h3>
<div class="cols"><div>
<p class="small">On 400 and then 800 grit paper laid on glass, with a drop of water, moving the part in figures of
eight and turning it now and then. Wash the dust off afterwards. These three faces decide how much air the valve
wastes.</p></div>
<div style="flex:1.3"><ul class="small" style="margin:0">
<li>the <b>column's back face</b>. The part that matters is round the shaft's hole, where the disc turns (the
disc is %g mm across): rub until that part is evenly dull;</li>
<li>the <b>valve disc's face</b>, the one with the pocket in it, until it is dull all over;</li>
<li>the <b>seal washer's face</b> that lay on the bed.</li></ul></div></div></div>
<p class="small muted" style="margin-top:6pt">Then come six small jobs on the bench, before the engine goes
together: steps A to F, from page {bench}.</p>""" % (drill, tap, 2 * VALVE_R)
    return doc.page(body, "Getting the parts ready")


PHASES = [("On the bench first", "b_front"), ("The frame", "column"), ("The crank, on the bench", "shaft"),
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
    body += ('<p class="small muted">Six jobs on the bench, then the frame, the crank, the shaft and the valve, an arm '
             'and a piston on each side, and the flywheel. The yellow numbers are the valve setting, which is step '
             '14.</p>')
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
    "tubes": "Look through the clear block: each tube is home against its stop.",
    "rod_home": "The hub's set screw points straight up.",
    "arm": "The arm still swings freely on its bushing, with a little play front to back.",
    "run_in": "A flick carries the wheel round a turn or more, with no tight place, and the shaft has no play front "
              "to back that you can feel.",
}


def valve_pages(doc, need, numbers):
    """Section 6 of the written guide: two pages between steps 14 and 15."""
    head = '<div class="sect">Assembly · step 14 · setting the valve, from behind</div>'
    first = doc.page(head + "".join(gp.step_block(s, numbers[s["id"]], need[s["id"]], gov=True) for s in VALVE[:2]), None)
    notes = """<div class="half"><div class="cols">
<div style="flex:0.9"><img src="%s" style="width:100%%;max-height:3.9in;object-fit:contain"></div>
<div>
<div class="box"><h3>Why two rods</h3><p class="small">The valve has to open to the supply just after the pistons
are closest together, and nothing on the parts says where that is. The 50 mm rod holds the crank there; the 20 mm
rod holds the disc where it must then be. The engine then runs clockwise, seen from the front.</p></div>
<div class="box tip" style="margin-top:8pt"><h3>To run it the other way</h3><p class="small">Use the other
hole, the left-hand one as you see it from behind, and turn the disc and then the driver clockwise (seen from
behind) against the rod. The disc is its own
mirror image, so the timing is the same either way. The driver's screw then points to your right, a little below
level.</p></div>
<div class="box" style="margin-top:8pt"><h3>To set it again later</h3><p class="small">Take off the flywheel, the
chest cover (four screws from the front) and the seal washer. Turn the crank until the 50 mm rod goes through the
discs into the column. Loosen the driver's screw, slide the driver off the back of the shaft, and start again from
step 3 of the valve setting.</p></div>
</div></div></div>""" % img("valve.png")
    doc.page(head + gp.step_block(VALVE[2], numbers[VALVE[2]["id"]], need[VALVE[2]["id"]], gov=True) + notes, None)
    return first


RUNNING = """<div class="half"><div class="cols"><div>
<h2 style="margin-bottom:6pt">Running</h2>
<p>The engine wants 3 to 10 kPa: half a psi to a psi and a half. That is very little. You can blow it round by mouth
through the hose. The printed air compressor in this repository, with a soda bottle as a tank, is what it is sized
for. A workshop compressor needs a regulator turned right down and a needle valve after it.</p>
<p>Give the flywheel a flick the way the valve is set to run (clockwise seen from the front, or counter-clockwise
if you set it for the other way) as the air comes on.</p>
<p>It should run evenly from about 200 turns a minute upward, and will not run much slower than 100: below that
the flywheel cannot carry it through the half turn in which it gets no push.</p>
</div><div>
<div class="box warn"><h3>Not more than 20 kPa</h3><p class="small">Do not put more than about 20 kPa (3 psi) on
it: the tube halves are held in the block only by their O-rings.</p></div>
<div class="box tip" style="margin-top:8pt"><h3>If it will not run</h3><p class="small">The back page lists what to
look at: something rubbing, air leaking past the valve or the pistons, or the valve set for the other
direction.</p></div>
</div></div></div>"""


def back_page(doc):
    body = band("Quick reference", "Running your engine")
    body += """<div class="cols"><div>
<img src="%s" style="width:100%%;max-height:3.3in;object-fit:contain;margin-bottom:6pt">
<div class="box"><h3>Care</h3><ul class="small">
<li>Air only, never steam, and never more than about 20 kPa (3 psi). Keep it out of hot cars and sunny windows:
PLA softens at 60 °C.</li>
<li>A drop of thin oil now and then on each pin, on the two pivot bushings, on each piston, and on the valve's
face (through the barb).</li>
<li>The crank cap's screw is an M3 × 12 and no longer: a longer one reaches the rod behind it.</li></ul></div>
</div><div>
<div class="box"><h3>If it will not run</h3><ul class="small">
<li><b>Turn it by hand with no air.</b> A flick should carry it round a turn or more. If not, find what rubs.
Loosen one thing at a time: the cheeks' screws, the pivot screws, the cap. Look at the arms in their forks
(step 22). Check that the flywheel is not pressed hard against the rear bearing (step 24).</li>
<li><b>Listen for air</b> with the crank held still. Air hissing out of the front bearing's boss all the time
means the valve's faces are not flat, or the disc is held off its seat by the driver. Air from the back of the
chest cover means the seal washer is not seated. Air from the ends of the tubes means the pistons are too
loose.</li>
<li><b>It kicks back and stops.</b> The valve is set for the other direction, or the driver's screw has slipped.
Set it again (page {valve}).</li>
<li><b>It runs, then slows as it warms.</b> A piston is tight. Rub it down a little.</li>
<li><b>A tube half creeps outward.</b> Push it home. If it does it again, a small bead of clear silicone round
the mouth of the socket holds it, and peels off again.</li></ul></div>
<p class="small muted" style="margin-top:8pt">The engine and its linkage are Elmer Verburg's design, published in
<i>Steam and Stirling Engines You Can Build</i>, edited by William C. Fitt. This model is one and a half times
the size of his drawings. Its foot, column, rocker arms and rods follow them; its cylinder, valve, crank and
flywheel are new.</p>
<p class="small muted">Designs, STLs, print project, pictures and this guide: CC BY-NC-SA 4.0. Print them, change
them, share them, but don't sell them. Every file is made by the generator in <code>scripts/</code>; this guide
is <code>scripts/guide.py</code>.</p>
</div></div>
<div class="notes"><h3>Notes</h3>%s</div>""" % (img("engine_rear.png"), '<div class="line"></div>' * 9)
    return doc.page(body, "Quick reference")


def main():
    d = gp.load()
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
