"""The printable build guide: docs/BUILD_GUIDE.pdf, a US Letter booklet with a picture for every step.

    python3 guide_render.py     the pictures, into build/guide/ (after build.sh)
    python3 guide.py            lays the pages out as HTML and prints them to PDF with Google Chrome

The parts lists, the hardware counts, the plates and the window template are read from what the
generator wrote (build/parts.txt, build/model.json, build/plates*.json and .txt, cylinder.py), so they
follow the design. The words of each step are in guide_steps.py. What the pages are made of (the style,
the step blocks, the life-size drawings) is lib/guide_pages.py, which the other models' guides use too."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pages as gp  # noqa: E402
from cylinder import CLR, GLASS_CORNERS, GLASS_OUTLINE, GLASS_SCREWS  # noqa: E402
from guide_pages import Doc, E, band, img, part_img, screw_key, swatch  # noqa: E402
from guide_steps import ENGINE, GOVERNOR, STILL  # noqa: E402

MODEL = os.path.dirname(HERE)
TITLE = "Reversing Horizontal Steam Engine"


def source(name):
    """A second copy of a part (gov_arm_2) is printed from the first one's file."""
    return name[:-2] if name.endswith("_2") else name


gp.setup(MODEL, TITLE, source)


# --- what the generator wrote -------------------------------------------------------------------------

def load():
    """The engine's print project and the governor's, with the rest of what the generator wrote."""
    return gp.load((("engine", "plates"), ("gov", "plates_governor")))


USE = {"glass": "window", "web on shaft": "crank web on shaft", "valve spindle clamp": "valve rod clamp",
       "trunnion": "expansion link's pivot", "radius rod": "radius rod on knuckle"}


ROD = r"(\d) mm steel(?: or brass)? rod, (\d+) mm long"      # how a part's note says it is cut from rod


def fastener_counts(model, governor):
    """The M3 screws of the engine, or of the governor: where each goes, and how many washers."""
    return gp.fastener_counts(model, lambda f: f["host"].startswith("gov_") == governor, USE)


# --- the pages ----------------------------------------------------------------------------------------

def cover(doc, d, n_printed, n_screws):
    total = d["engine_plates"]["total"]
    # the engine alone, standing free: without the governor and the screws that go down into a board
    size = gp.overall_size(d, lambda part, body: part.startswith("gov_") or part == "base_screws")
    body = """
<div class="top">
  <div class="eyebrow">Build guide · 3D-printed · runs on air</div>
  <h1>Reversing Horizontal<br>Steam Engine</h1>
  <div class="sub">A cut-away working model with link-motion reversing gear and an optional flyball governor.
  Watch the piston and the slide valve through the window while it runs.</div>
</div>
<div class="hero"><img src="%s"></div>
<div class="facts">
  <div class="fact"><b>%d</b><span>printed parts</span></div>
  <div class="fact"><b>%d</b><span>M3 screws</span></div>
  <div class="fact"><b>%s</b><span>printing, %d plates</span></div>
  <div class="fact"><b>%d × %d × %d</b><span>mm, engine</span></div>
</div>
<div class="bottom"><span>Air only: never steam. PLA softens at 60 °C.</span><span>CC BY-NC-SA 4.0</span></div>
""" % ((img("cover.png"), n_printed, n_screws, total["time"].replace(" min", "m").replace(" h ", "h "), total["plates"])
       + tuple(size))
    doc.page(body, cls="cover", foot=False)


def flow(d):
    """The strip along the foot of the first page: the build in six stages."""
    total = d["engine_plates"]["total"]
    h, m = re.match(r"(\d+) h (\d+) min", total["time"]).groups()
    return "".join('<div><b>%s</b><span>%s</span></div>' % x for x in [
        ("1 · Print", "about %d hours, %d plates" % (round(int(h) + int(m) / 60), total["plates"])),
        ("2 · Fit test", "check every fit first"),
        ("3 · Prepare", "cut the rods and the window"), ("4 · Assemble", "%d steps, about 2 hours" % len(ENGINE)),
        ("5 · Set valve", "centre it in the window"), ("6 · Run", "on gentle air")])


def intro(doc, d, contents):
    toc = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), p) for t, p in contents)
    body = band("Start here", "How the engine works") + """
<div class="cols">
<div style="flex:1.35">
<img src="%s" style="width:100%%;margin:-4pt 0 6pt">
<p>Air from a pump comes in at the <b>barb</b> on the left end of the cylinder and fills the <b>valve chest</b>.
The brass-coloured <b>slide valve</b> slides back and forth over three ports. It lets air into one end of the cylinder
while the other end breathes out, then swaps them over, so the <b>piston</b> is pushed one way and then the other.</p>
<p>The <b>piston rod</b> and the black <b>crosshead</b> slide along the guide bars. The red <b>connecting rod</b>
turns that push and pull into the turning of the <b>crank</b> and the heavy <b>flywheel</b>, which carries the
engine past the two points where the piston can't push.</p>
<p>The flywheel also works the valve. A small <b>return crank</b> rocks the curved <b>expansion link</b>
through the <b>eccentric rod</b>, and the <b>radius rod</b> carries that rocking to the valve. The
<b>reversing lever</b> slides the radius rod's end up or down the link: at one end the engine runs ahead, at
the other it runs backwards, and in the middle the valve hardly moves and the engine stops.</p>
</div>
<div style="flex:1">
<div class="box"><h3>In this guide</h3><table class="small">%s</table></div>
<div class="box tip" style="margin-top:10pt"><h3>Reading the pictures</h3>
<ul class="small">
<li>Parts added in a step are drawn in their colours, pulled out a little, with an
<b style="color:#f26b1d">orange arrow</b> showing which way they go in.</li>
<li>Parts fitted in earlier steps are drawn <b>pale</b>.</li>
<li><b>Left</b>, <b>right</b>, <b>front</b> and <b>back</b> are as you face the engine with the window
toward you and the cylinder on the left.</li>
</ul></div>
<div class="box warn" style="margin-top:10pt"><h3>Air only</h3>
<p class="small">PLA softens at about 60 °C: steam will ruin the engine. A few kilopascals of air are plenty.
Never connect it to an air line without a regulator turned right down.</p></div>
</div>
</div>
<div class="flow">%s</div>
""" % (img("engine_front.png"), toc, flow(d))
    return doc.page(body, "How the engine works")


ENGINE_GROUPS = [
    ("Cylinder and valve", ["cylinder", "legs_front", "legs_rear", "barb", "piston", "gland_piston", "valve", "valve_driver",
                            "gland_valve", "valve_knuckle"]),
    ("Base, frame and flywheel", ["base", "frame", "pedestal_front", "pedestal_rear", "flywheel", "flywheel_tyre",
                                  "crosshead", "conrod", "crank_web", "return_crank"]),
    ("Valve gear and reversing", ["bracket", "link", "die_block", "ecc_rod", "radius_rod", "lifting_link", "lifting_arm",
                                  "weigh_shaft", "reach_rod", "lever"]),
    ("Print these too", ["fit_test_pins", "fit_test_link", "fit_test_bearings", "fit_test_bore", "thread_test", "glass",
                         "pto_pulley"]),
]
EXTRA_NOTE = {"glass": "Window drill guide", "pto_pulley": "Belt pulley (optional)", "thread_test": "Thread test",
              "fit_test_pins": "Fit test: pins", "fit_test_link": "Fit test: link", "fit_test_bearings": "Fit test: bearings",
              "fit_test_bore": "Fit test: bore"}


def cards(d, names, manifest, cols=6):
    count = {p["name"]: p.get("count", 1) for p in manifest["parts"]}
    fil = {p["name"]: p["filament"] for p in manifest["parts"]}
    items = []
    for n in names:
        colour = d["swatch"].get(fil.get(n, ""), "#cccccc")
        if n == "glass":
            colour = "#ffffff"
        title = EXTRA_NOTE.get(n, d["title"][n].replace("Governor ", ""))
        title = title[0].upper() + title[1:]
        plastic = "" if n == "glass" else d["plastic"].get(fil.get(n, ""), "")     # the drill guide: any plastic
        items.append((colour, count.get(n, 1), part_img(n), title, plastic))
    return gp.cards(items, cols)


def printed_parts(doc, d):
    body = band("What you need · 1", "The printed parts")
    body += ('<p class="muted small">Every part of the engine, with how many to print. The square and the word beside '
             'it are the filament the print project uses: its colour and its plastic, PLA for every part. The colours '
             'are only a suggestion. Every part but the window drill guide is on a plate in '
             '<code>print/</code>, one filament to a plate, and PETG as well under the barb (page %s).</p>') % "{plates}"
    plist = {p["name"] for p in d["engine"]["parts"]}
    for title, names in ENGINE_GROUPS:
        body += '<div class="group">%s</div>' % E(title) + cards(d, [n for n in names if n in plist or n == "glass"],
                                                                     d["engine"])
    body += """<div class="box tip small" style="margin-top:8pt"><b>Print the window as a drill guide.</b> The real
window is cut from 2 mm clear acrylic. Print <code>stl/glass.stl</code> (it is not in the print project) in any
colour, and use it to mark and drill the acrylic (page {window}). Print the fit-test coupons first
(page {fit}).</div>"""
    return doc.page(body, "The printed parts")


def metal(note):
    """A rod's note as the page prints it. The model calls every rod steel; brass is strong enough too."""
    note = re.sub(r"steel(?: or brass)? rod", "metal rod", note)
    return note[0].upper() + note[1:]


def hardware(doc, d):
    screws, washers = fastener_counts(d["model"], governor=False)
    rows = []
    for spec in sorted(screws, key=screw_key):
        uses = {}
        for u in screws[spec]:
            uses[u] = uses.get(u, 0) + 1
        where = ", ".join("%s%s" % (u, " (%d)" % k if k > 1 else "") for u, k in uses.items())
        rows.append((spec + (" button head" if "countersunk" not in spec else "") + " screw", len(screws[spec]),
                     where, None))
    rows.append(("M3 washer, 7 mm outside", washers, "under every pivot screw and the screws that come up through the base",
                 None))
    for spec, uses in gp.other_fasteners(d["model"], lambda f: not f["host"].startswith("gov_")).items():
        rows.append((gp.fraction(spec), len(uses),
                     "optional: one through the lug at each corner of the base, into a wooden board about 300 × 130 mm "
                     "and at least 16 mm thick (step {board_step})", None))
    hw = [p for p in d["parts"] if p[2] == "hardware" and not p[0].endswith("_screws") and not p[0].startswith("gov_")]
    for name, title, kind, note in hw:
        if name == "flywheel_weights":
            rows.append(("Stick-on steel wheel weights, 1/8 oz (13.24 × 10.55 mm)", "1 strip",
                         "one strip of 24, in the flywheel's rim. Sold for balancing motorcycle wheels", name))
        else:
            rod = re.match(ROD, note)
            rows.append((metal(note), 1, title.lower() if not title.startswith("Bearing") else
                         ("front pedestal" if "687" in title else "rear pedestal"),
                         gp.rod_icon(int(rod.group(1)), int(rod.group(2))) if rod else name))
    rows.append(("Clear acrylic sheet, 2 mm, at least 65 × 76 mm", 1, "the window (page {window})", None))
    rows.append(("Soft tube, 5–6 mm bore", "", "from the pump to the inlet barb", None))
    rows.append(("Silicone grease, and thin oil", "", "grease for the piston, the valve and the window's face; "
                 "oil for the rods and the bearings", None))
    rows.append(("PTFE thread tape", "", "a turn round the inlet barb's thread", None))
    rows.append(("Rubber band or round belt, up to 2 mm", "optional", "to drive something from the flywheel", None))
    tr = "".join('<tr><td style="width:0.55in;padding:2pt 5pt">%s</td><td style="padding:2pt 5pt"><b>%s</b><br><span class="muted small">%s</span></td>'
                 '<td class="q">%s</td></tr>' % (gp.table_picture(pic, "0.36in"), E(t), E(w), q) for t, q, w, pic in rows)
    body = band("What you need · 2", "Hardware and supplies")
    body += '<table>%s</table>' % tr
    return doc.page(body, "Hardware and supplies")


def gauges(doc, d):
    eng, _ = fastener_counts(d["model"], False)
    gov, _ = fastener_counts(d["model"], True)
    specs = sorted(set(eng) | set(gov), key=screw_key)
    screws_svg = gp.screws_svg(specs, lambda spec: "%d engine%s" % (
        len(eng.get(spec, [])), " · %d gov." % len(gov[spec]) if spec in gov else ""))

    rods = []
    for p in d["parts"]:
        m = re.match(ROD, p[3] if len(p) > 3 else "")
        if m:
            rods.append((int(m.group(2)), int(m.group(1)), p[1], p[0].startswith("gov_")))
    rods.sort(key=lambda r: (r[3], -r[0]))
    rods_svg = gp.rods_svg(rods)
    ruler = gp.ruler_svg()

    body = band("What you need · 3", "Life-size gauges")
    body += """<div class="box warn small" style="display:flex;gap:12pt;align-items:center">
<div style="flex:1"><b>Print this page at 100 %% (“Actual size”, no “fit to page”).</b> Then check it: the ruler
should measure exactly 100 mm. If it doesn't, the gauges and the window template are the wrong size.</div>
<div>%s</div></div>""" % ruler
    body += '<h3>Screws, drawn actual size</h3><p class="small muted">Lay a screw on its drawing to tell the ' \
            'lengths apart. Button-head lengths are measured under the head, countersunk ones overall.</p>' + screws_svg
    body += '<h3>Rods: cutting gauge</h3><p class="small muted">Lay the rod on its bar, mark it at the red line and ' \
            'cut. File the burr off each end so it starts cleanly in its hole. Grey rods are the engine\'s, ' \
            'yellow ones the governor\'s.</p>' + rods_svg
    body += """<div class="cols" style="margin-top:8pt">
<div class="box"><h3>Tools</h3><ul class="small">
<li>2 mm hex key (or a screwdriver for your screws)</li><li>10 mm spanner, for the barb</li>
<li>Fine file, fine abrasive paper and a sharp knife</li><li>Pliers, and a small hacksaw or rotary tool to cut the rods</li>
<li>Drill with 3.4 mm and 2 mm bits (or #29 and 5/64 in); a 3.2 mm (1/8 in) bit to ease the valve gland</li>
<li>Superglue, in case a pressed fit comes out loose</li>
<li>A screwdriver and a 1/16 in drill, if you screw the engine to a board</li></ul></div>
<div class="box"><h3>Good to know</h3><ul class="small">
<li>No heat-set inserts: the screws cut their own thread.</li>
<li>Button heads look best and are what the clearances were checked with. Socket heads also fit.</li>
<li>For the freest wheel, wash the grease out of the bearings and add a drop of thin oil.</li>
<li>The rods carry little load and need not be steel: brass is the easiest to saw and file, and hard aluminium
(6061, 6082 or 2011) works too, but not soft aluminium wire, which will not stay straight. Buy metric rod and
measure it: the 4 mm rod has to slide into the 624 bearing.</li></ul></div></div>"""
    return doc.page(body, "Life-size gauges")


def window_page(doc, d):
    xs = [p[0] for p in GLASS_OUTLINE]
    zs = [p[1] for p in GLASS_OUTLINE]
    x0, z0, wid, hgt = min(xs), min(zs), max(xs) - min(xs), max(zs) - min(zs)
    clr = float(CLR)
    m = 12
    W, H = wid + 2 * m + 22, hgt + 2 * m

    def P(x, z):          # model (x, z) -> svg (mm), z up
        return (x - x0 + m, (z0 + hgt) - z + m)

    pts = [P(*p) for p in GLASS_OUTLINE]
    path = "M " + " L ".join("%.2f %.2f" % p for p in pts) + " Z"
    s = ['<svg width="%.1fmm" height="%.1fmm" viewBox="0 0 %.1f %.1f" font-family="Avenir Next, Helvetica" '
         'font-size="2.8">' % (W, H, W, H)]
    s.append('<path d="%s" fill="#eef7fb" stroke="#24282d" stroke-width="0.35"/>' % path)
    for (x, z) in GLASS_SCREWS:
        cx, cy = P(x, z)
        s.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fff" stroke="#c2261c" stroke-width="0.3"/>'
                 % (cx, cy, clr / 2))
        s.append('<path d="M %.2f %.2f h %.2f M %.2f %.2f v %.2f" stroke="#c2261c" stroke-width="0.18"/>'
                 % (cx - 4, cy, 8, cx, cy - 4, 8))
        lx, lz = x - x0, z - z0
        s.append('<text x="%.2f" y="%.2f" fill="#6b737b" font-size="2.3" text-anchor="middle">%.1f, %.1f</text>'
                 % (cx, cy + (6 if lz > hgt / 2 else -4.5), lx, lz))
    # dimensions
    bx, by = P(x0, z0)
    s.append('<path d="M %.2f %.2f v 6 M %.2f %.2f v 6 M %.2f %.2f h %.2f" stroke="#6b737b" stroke-width="0.2"/>'
             % (bx, by + 2, bx + wid, by + 2, bx, by + 6, wid))
    s.append('<text x="%.2f" y="%.2f" text-anchor="middle">%g mm</text>' % (bx + wid / 2, by + 10.5, wid))
    tx = bx + wid
    s.append('<path d="M %.2f %.2f h 6 M %.2f %.2f h 6 M %.2f %.2f v %.2f" stroke="#6b737b" stroke-width="0.2"/>'
             % (tx + 2, by, tx + 2, by - hgt, tx + 6, by, -hgt))
    s.append('<text x="%.2f" y="%.2f">%g mm</text>' % (tx + 8, by - hgt / 2, hgt))
    cut = GLASS_OUTLINE[2][1] - GLASS_OUTLINE[3][1]
    s.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="#6b737b" font-size="2.4">top corners cut %g mm at 45°'
             '</text>' % (bx + wid / 2, by - hgt + 6, abs(cut)))
    s.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-weight="700" fill="#2b6f8e">WINDOW · 2 mm clear acrylic'
             '</text>' % (bx + wid / 2, by - hgt / 2 + 10))
    s.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="#2b6f8e" font-size="2.4">drill the four holes '
             'Ø%.1f mm</text>' % (bx + wid / 2, by - hgt / 2 + 14, clr))
    s.append('</svg>')
    body = band("What you need · 4", "Cutting and drilling the window")
    body += """<div class="cols"><div style="flex:1.1">
<div style="text-align:center;margin:4pt 0 10pt">%s</div>
<p class="small muted" style="text-align:center">Actual size when printed at 100 %%: check the ruler on page {gauges}.
Hole positions are in mm from the bottom-left corner.</p>
</div><div>
<h3 style="margin-top:0">Best: use the printed guide</h3>
<ol class="small">
<li>Print <code>glass.stl</code> (it is the window itself, 2 mm thick) in any colour.</li>
<li>Leave the protective film on the acrylic. Clamp or tape the printed guide on it, square to an edge.</li>
<li>Drill each hole through the guide: a 2 mm (5/64 in) pilot first, then 3.4 mm (a #29 drill). Go slowly with
light pressure, and back the acrylic with scrap wood so it doesn't chip as the drill breaks through.</li>
<li>Scribe round the guide's edges with a sharp knife, a few firm passes, then snap the acrylic over a table
edge. Cut the two corners the same way, or file them.</li>
<li>Smooth the edges with a file and fine paper. Peel the film off at the end.</li>
</ol>
<h3>Or use this page</h3>
<p class="small">Cut out the template, stick it on the acrylic's film with glue stick or tape, centre-punch
each cross lightly and drill as above.</p>
<div class="box warn small" style="margin-top:8pt">Acrylic cracks if a screw is tightened hard. In
step {window_step} the four window screws are only snugged.</div>
<p class="small muted" style="margin-top:8pt">No acrylic? Print <code>glass.stl</code> in clear PETG or clear
PLA with 100 %% infill, slowly. You will see less through it.</p>
</div></div>
<div class="box" style="display:flex;gap:12pt;align-items:center;margin-top:10pt">
<img src="%s" style="height:2.6in;max-width:3.6in;object-fit:contain">
<div class="small"><h3 style="margin-top:0">Where it goes</h3>The window is the last part of the engine to go on (step {window_step}). It
closes the cut-away face of the cylinder, so it has to sit flat and seal: a thin film of silicone grease under it
does that. The holes are a little bigger than the screws, which pass through them into the cylinder.</div></div>
""" % ("".join(s), img("steps/window.png"))
    return doc.page(body, "Cutting the window")


def printing_page(doc, d):
    pl = d["engine_plates"]
    fil = {p["name"]: p["filament"] for p in d["engine"]["parts"]}
    under = {p["name"]: p["support"] for p in d["engine"]["parts"] if p.get("support")}   # a second filament, for support
    rows = []
    for p in pl["plates"]:
        colour = p["name"].split(",")[0].replace(" 1 of 2", "").replace(" 2 of 2", "")
        c = d["swatch"].get(colour) or d["swatch"].get(fil.get(p["parts"][0], ""), "#ccc")
        names = []
        for n in p["parts"]:
            base = n.split(" (")[0]
            names.append(EXTRA_NOTE.get(base, d["title"].get(base, base)))
        extra = sorted({d["plastic"][under[n.split(" (")[0]]] for n in p["parts"] if n.split(" (")[0] in under})
        rows.append('<tr><td class="q">%d</td><td class="nw">%s<b>%s</b>%s</td><td class="small">%s</td><td class="q">%s</td>'
                    '<td class="q">%d g</td></tr>'
                    % (p["n"], swatch(c), E(p["name"]), "".join(' <span class="muted small">+ %s support</span>' % E(s) for s in extra),
                       E(", ".join(names)), p["time"], p["g"]))
    t = pl["total"]
    rows.append('<tr><td></td><td><b>All %d plates</b></td><td class="small muted">Rows are rounded, so they may not add '
                'up exactly</td><td class="q">%s</td><td class="q">%d g</td></tr>' % (t["plates"], t["time"], t["g"]))
    body = band("Before you build · 1", "Printing the parts")
    body += """<p>Open <code>print/steam-engine-reversing-horizontal-cutaway-A1.3mf</code> in Bambu Studio (2.9 or
later). Every part except the window drill guide (<code>glass.stl</code>, page {window}) is already on a plate,
one filament to a plate (the barb's needs PETG as well), with all the settings below. Choose your own
filament for each colour, then slice and print one plate at a time. <b>Print plate 1, the fit test,
first</b> (next page). Every STL in <code>stl/</code> is already lying on the face it prints on, for any
other slicer. <code>scripts/plates.py --printer</code> lays the plates out for other printers.</p>
<table><tr><th class="q">#</th><th>Plate</th><th>Parts</th><th class="q">Time</th><th class="q">Plastic</th></tr>%s</table>
<p class="small muted" style="margin-top:4pt">Times and weights are Bambu Studio's estimates for an A1 with the
0.4 mm nozzle. Every part is PLA (the barb's support also needs PETG: see Supports). Brass is brass-coloured
PLA, and the barb's plate is printed in it too.</p>
<div class="cols" style="margin-top:8pt">
<div class="box"><h3>Settings</h3><ul class="small">
<li>0.20 mm layers, PLA, three walls, 15 %% infill.</li>
<li><b>Flywheel and tyre at 100 %% infill</b>: weight in the rim carries the engine round.</li>
<li><b>Cylinder at 0.12 mm layers</b> with ironing on the top face: that face seals against the window.</li>
<li><b>Barb and thread test at 0.12 mm layers</b> and 100 %% infill: the barb lies on its side, so its thread
and ridges are built in layer steps.</li>
<li>A 5 mm brim on the tall thin parts: weigh shaft, valve knuckle, crosshead, valve-rod gland.</li>
<li>The base only fits the 256 mm plate turned 45°: leave it centred, no brim, no skirt.</li></ul></div>
<div class="box"><h3>Supports</h3><ul class="small">
<li>None, except under the inlet barb, which prints on its side, and under the round boss of the cylinder
(from the bed only). The flywheel for nuts needs it in its pockets as well.</li>
<li>The barb's is tree support, which leaves its bore clear. Its top layers are PETG, which bonds poorly to
PLA, so the support should break away. Load PETG in the slot the project calls <i>Clear</i>.</li>
<li>With one filament only, change the barb's own settings (beside Process, switch Global to Objects, pick the
barb): Support/raft interface to the barb's filament, Top Z distance 0.2 mm, Top interface spacing 0.5 mm,
Support/object xy distance 0.35 mm. Not tried.</li>
<li>When plate 2 is done, screw the barb into the thread test: it should go in by hand without wobble.</li>
</ul></div></div>
%s
""" % ("".join(rows), gp.plates_strip(os.path.join(MODEL, "print", "steam-engine-reversing-horizontal-cutaway-A1.svg"),
                                      [p["name"] for p in pl["plates"]]))
    return doc.page(body, "Printing the parts")


FIT_ROWS = [
    ("fit_test_link", "The link's four round eyes on the short boss (one to four dots), with a drop of oil",
     "turns under its own weight from level, with barely any shake. Use the eye with fewest dots that does; "
     "two dots is what the parts have"),
    ("fit_test_pins", "An M3 screw in the hole in that boss", "cuts its thread without splitting the boss"),
    ("fit_test_link", "The link's flatted hole on the flatted pin", "slides on by hand and doesn't twist"),
    ("fit_test_pins", "The 4 mm rod in the tall socket, the 3 mm rod in the short one", "needs a firm push and stays put"),
    ("fit_test_pins", "The 4 mm rod through the three holes at the end (one to three dots), for the governor",
     "turns and slides with no force and only a little shake. Use the fewest dots that does; two dots is what "
     "the governor has"),
    ("fit_test_bearings", "The 687 bearing in the larger pocket, the 624 in the smaller",
     "presses in with a thumb and stays; pushes out again through the hole behind"),
    ("fit_test_bearings", "The 687 over each of the three ribbed stubs (one, two and three dots)",
     "slides over the plain end, then needs a firm press over the ribs and won't turn on them. Use the one "
     "with fewest dots that does; two dots is what the flywheel has"),
    ("fit_test_bore", "The piston, dropped flat side up into the bore slice's eased half, then pushed along",
     "drops in without force and slides the whole length under a light push, with no shake you can see"),
]


def fit_page(doc, d):
    rows = "".join('<tr><td style="width:0.6in"><img src="%s" style="height:0.42in;max-width:0.55in"></td><td>%s</td>'
                   '<td class="small">%s</td></tr>' % (part_img(p), E(a), E(b)) for p, a, b in FIT_ROWS)
    body = band("Before you build · 2", "The fit test")
    body += """<p>Plate 1 takes about an hour and carries every fit in the engine: the pivots, the rod sockets, the
bearings and the piston in a slice of the cylinder's bore. Print it in the filaments you will use, check each
fit, and only then print the rest.</p>
<table><tr><th></th><th>Try</th><th>It should</th></tr>%s</table>
<div class="cols" style="margin-top:10pt">
<div class="box"><h3>If a fit is wrong</h3><p class="small">Each row of dots is 0.1 mm a step, and two
dots is the size the parts have. If another one was best, put its size in a file <code>fits.json</code> in the
engine's folder, for example <code>{"eye_d": 5.9}</code> if the three-dot eye was best (5.8 + 0.1). The names are
<code>eye_d</code> (the eyes), <code>gov_run_d</code> (the rod holes), <code>shaft_grip_d</code> (the
ribbed stubs), <code>bearing_fit</code>, <code>gov_press_d</code>, <code>rod3_press_d</code>, <code>tap_d</code> and
<code>clr_d</code>. Run <code>scripts/build.sh</code> to make every part again, and print the fit test
again: its two dots are now your size. The README says more.</p></div>
<div class="box"><h3>The piston</h3><p class="small">It is drawn 0.1 mm clear of the bore. If it's tight,
rub its round face on fine abrasive paper laid flat until it slides. If it won't go in at all, or rattles,
change <code>piston_gap</code> by 0.05 and print only the piston again: the bore stays as it is.</p></div>
</div>
<div class="box tip" style="margin-top:10pt"><h3>Before you put it together</h3><ul class="small">
<li>Clear any strings of plastic from the eyes and slots. Don't ream them unless the fit test said so.</li>
<li>Run each screw once into its own hole and out again: it cuts the thread while the part is easy to hold.</li>
<li>Try each link on its boss. It must turn under its own weight.</li></ul></div>
""" % rows
    return doc.page(body, "The fit test")


PHASES = [("The cylinder, on the bench", "legs"), ("The flywheel, and both halves onto the base", "bearings"),
          ("The moving parts, from the crank outward, then the window, and a board if you like", "crank")]


def map_page(doc, numbers):
    cells = []
    first = {sid: t for t, sid in PHASES}
    for step in ENGINE:
        if step["id"] in first:
            cells.append('<div class="phase">%s</div>' % E(first[step["id"]]))
        cells.append('<div class="m"><span class="n">%s</span><div class="pic"><img src="%s"></div><div class="t">%s'
                     '</div></div>' % (numbers[step["id"]], img("steps/%s.png" % step["id"]), E(step["title"])))
    body = band("Assembly", "The build at a glance")
    body += ('<p class="small muted">The cylinder and the flywheel are put together on the bench first, then '
             'mounted on the base, then the moving parts go on from the crank outward. About two hours.</p>')
    body += '<div class="map">%s</div>' % "".join(cells)
    return doc.page(body, "The build at a glance")


def label(src, d):
    """The name on a part's chip in a step."""
    label = d["title"][src].replace("Governor ", "")
    label = label[0].upper() + label[1:]
    if src == "glass":
        label = "Window (acrylic)"
    if d["kind"].get(src) == "hardware":
        label = {"flywheel_weights": "Wheel weights, 1 strip", "bearing_front": "687ZZ bearing",
                 "bearing_rear": "624ZZ bearing"}.get(src, label)
        m = re.match(ROD, d["note"].get(src, ""))
        if m:
            label = "Rod Ø%s × %s" % (m.group(1), m.group(2))
        if "steel ball" in d["title"][src]:
            label = "Steel ball 16 mm"
    return label


def drawn(what):
    """An extra that the model already shows as a part: it gets a chip from the model, not a second one."""
    return "rod" in what or "bearing" in what.lower() or "wheel weights" in what or "steel ball" in what


CHECKS = {
    "valve": "The valve must stay loose on its face: lift it and it drops back.",
    "rear_ped": "Spin the wheel: it should coast for a long time.",
    "return_crank": "Turn the wheel: the piston travels the bore and stops 2.5 mm short of each end.",
    "g_spindle": "Turn the pulley: the spindle turns smoothly, with a little play between the teeth.",
    "g_balls": "Lift one ball: the other rises with it and the sleeve slides up. Let go: all drops back.",
}


def step_pages(doc, d, steps, numbers, gov=False, section="", tail=""):
    return gp.step_pages(doc, steps, numbers, gp.need_list(d, steps, label, drawn), CHECKS, gov, section, tail)


# under the last step of the engine, which has half a page to itself
TOGETHER = """<div class="box tip" style="margin-top:14pt"><h3>The engine is together</h3>
<p class="small" style="margin:0">Turn the flywheel by hand: it should go round freely, with the lever in any of its
three holes. Next, set the valve and run it: page {valve_page}. To drive something with it, see page {drive_page}.
The governor is optional and starts on page {gov_page}.</p></div>"""


def valve_page(doc):
    body = band("Assembly · finishing", "Setting the valve and running")
    body += """<div class="cols"><div>
<img src="%s" style="width:100%%;margin-bottom:6pt">
<h3 style="margin-top:0">Setting the valve</h3><ol>
<li>Put the lever in the <b>middle hole</b>. Turn the wheel: the valve must stand still. If it creeps, the
lever's cone isn't sitting in the hole.</li>
<li>Look through the window. The valve should cover both steam ports equally. If it sits to one side,
loosen the screw on top of the knuckle, slide the rod until it does, and tighten the screw again.</li>
<li>Move the lever to an <b>end hole</b> and turn the wheel by hand. Each port should open fully, and by the
same amount, as the piston leaves that end.</li></ol>
</div><div>
<img src="%s" style="width:100%%;margin-bottom:6pt">
<h3 style="margin-top:0">Running</h3><ul>
<li>A drop of thin oil on the piston rod, the valve rod and the crosshead bars. The printed pivots run dry.</li>
<li><b>Lever in the hole furthest from the cylinder:</b> the top of the wheel runs away from the cylinder.
<b>Nearest hole:</b> the other way. <b>Middle hole:</b> stop.</li>
<li>Push the tube onto the inlet barb, blow steadily and flick the wheel the right way. A few kilopascals
are enough if the engine turns freely.</li>
<li>On a tyre inflator: set its automatic stop as low as it goes, and never above 0.7 bar (10 psi), before
you connect it. If the engine stalls, the pump then stops instead of blowing the window off.</li></ul>
<div class="box small" style="margin-top:6pt"><b>It won't run?</b> Take the tube off and spin the wheel: it
should coast for several turns. If not, find the tight joint (most often a pivot screw driven so far that its
washer pinches the link) and free it. If it hisses and won't turn, look at the piston fit, the grease under
the window, and whether the valve is free to sit on its face.</div>
</div></div>""" % (img("valve_gear.png"), img("cylinder_front.png"))
    return doc.page(body, "Setting the valve and running")


def extras_page(doc):
    body = band("Assembly · extras", "Driving something from the engine")
    body += """<div class="cols"><div>
<p>The groove round the flywheel is a belt pulley. It takes a rubber band or a round belt up to 2 mm thick.</p>
<ul>
<li>An endless belt goes on over the tail pin, so the rear pedestal has to come out of the way. If the engine is
on a board, unscrew it from the board first. Then take out the pedestal's two screws from under the base, slide it
straight back along the base, hang the belt in the groove and slide the
pedestal home again. Put its two screws back loosely, ease it back a hair so that the bearing doesn't press on the
hub, spin the wheel, then tighten them. Nothing else comes apart.</li>
<li><code>pto_pulley.stl</code> is a 10 mm pulley with the same groove, a press fit on a 2 mm motor shaft. The
small pulley turns twelve times for each turn of the engine.</li>
<li>Line the driven pulley up with the groove, 20 mm behind the piston rod's centre line, and keep the belt just
taut: tension is friction, and the engine has little to spare.</li>
<li>Stand the driven machine to the right of the wheel or above it, with its shaft at least 25 mm above the
table.</li></ul>
</div><div>
<h3 style="margin-top:0">Lighting an LED</h3>
<p>A small motor turned by the belt is a dynamo: turned at half its rated speed it gives about half its
rated voltage. A red LED lights from about 1.8 V, a white one from about 2.8 V.</p>
<ul><li>At 150 rpm on the engine the pulley turns at 1,800 rpm. A motor rated 6 V at 3,000 rpm (the kind
sold for solar models) gives over 3 V there; a fast 3 V toy motor won't.</li>
<li>Pick a motor that turns smoothly, with no steps you can feel. A stepper motor's detents are too much
for this engine.</li>
<li>An LED only conducts one way: if it stays dark, swap its leads or run the engine the other way.</li></ul>
<div class="box tip small" style="margin-top:8pt"><b>A strobe shows the speed.</b> The raised line on the
front of one spoke is there for it: touch its top with white paint. When the strobe's flash rate matches the
wheel, the line stands still. It also stands still at a half and a third of the speed, so start high and come
down to the first rate that freezes it.</div>
</div></div>
<div class="box" style="display:flex;gap:14pt;align-items:center;margin-top:12pt">
<img src="%s" style="width:4.3in;max-height:3.4in;object-fit:contain">
<div><h3 style="margin-top:0">Fitting a belt</h3><p class="small">The rear pedestal is drawn slid back along
the base, the way it comes out to hang an endless belt in the flywheel's groove. The tail pin that it carries
sticks out of the hub's back. Slide the pedestal home over the pin again and refit its two screws from below.
If the engine was on a board, screw it back down.</p></div>
</div>""" % img("drive.png")
    return doc.page(body, "Driving something")


GOV_PARTS = ["gov_stand", "gov_pulley", "gov_pinion", "gov_gear", "gov_cap", "gov_sleeve", "gov_collar", "gov_arm",
             "gov_link", "gov_ball", "gov_ball_cap", "gov_lever", "gov_valve", "gov_barb"]


def gov_intro(doc, d):
    screws, washers = fastener_counts(d["model"], governor=True)
    rows = []
    for spec in sorted(screws, key=screw_key):
        rows.append((spec + " button head screw", len(screws[spec])))
    rows.append(("M3 washer, 7 mm outside", washers))
    bought = [(metal(p[3]), 2 if "steel ball" in p[1] else 1) for p in d["parts"]
              if p[0].startswith("gov_") and p[2] == "hardware" and not p[0].endswith("_screws") and not p[0].endswith("_2")]
    rows += sorted(bought, key=lambda row: "rod" not in row[0])        # the rods together, then the balls
    rows += [("Spring belt 2 mm (join at about 430 mm), or a round belt cut to about 420 mm", 1),
             ("Soft tube, 5–6 mm bore", "1 more length"), ("Superglue, PTFE tape", "")]
    tr = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), q) for t, q in rows)
    pl = d["gov_plates"]["total"]
    body = band("Optional", "The flyball governor", gov=True)
    body += """<div class="box tip" style="margin-bottom:8pt"><b>Didn't print the governor?</b> You're done:
the engine runs without it. Skip to the back page.</div>
<div class="cols"><div style="flex:1.05"><img src="%s" style="width:100%%"></div><div>
<p>The governor stands behind the engine and is driven by a belt from the flywheel's groove. The faster the
engine runs, the further its two steel balls fly out. As they rise, a lever lifts off the nozzle of a small
valve that the engine's air passes through, letting some of it escape, so the engine settles at a steady
speed whatever it is driving.</p>
<p>It is its own print project: <code>print/…-governor-A1.3mf</code>, %d plates, about %s and %d g. The
barbs print on their side with PETG-topped supports, like the engine's barb.</p>
<table class="small">%s</table></div></div>
<div class="group">Printed parts</div>%s""" % (img("governor.png"), pl["plates"], pl["time"], pl["g"], tr,
                                               cards(d, GOV_PARTS, d["gov"], cols=7))
    return doc.page(body, "The governor (optional)")


def gov_setup(doc):
    body = band("Governor · finishing", "Belt, air and setting the governor", gov=True)
    body += """<img src="%s" style="width:100%%;max-height:3.6in;object-fit:contain;margin-bottom:6pt">
<div class="cols"><div><ol>
<li><b>Belt.</b> If the engine is on a board, unscrew it first. Take the engine's rear pedestal out (two screws
under the base), hang the belt in the flywheel's groove, and slide the pedestal home over the tail pin. Put its two
screws back loosely, ease it back a hair so that its bearing doesn't press on the hub, spin the wheel, then tighten
them (as in step {ped_step}). Screw the engine back onto its board, if it had one. Then take the belt round the
governor's pulley, in the middle groove. Keep it just taut enough not to slip: its pull is most of what the governor
costs the engine.</li>
<li><b>Air.</b> Put the pump's tube on the valve's barb marked <b>I</b>, and a short tube from the barb marked
<b>O</b> to the engine's inlet barb.</li>
<li><b>Valve.</b> With the balls at rest, slide the valve's body up until the lever sits on the nozzle and the
arms just lift off their stops, then tighten its two screws. Blow into the pump's tube: no air should leave the
nozzle, and lifting a ball should let it out. A smear of silicone grease on the nozzle's rim helps it seal.</li>
</ol></div><div>
<h3 style="margin-top:0">Running with the governor</h3>
<p>Below about 98 rpm the balls stay down and the valve stays shut. As the engine passes that they lift and the
valve opens, and on a small pump the engine should settle between about 98 and 112 rpm.</p>
<ul><li>Faster: slide the valve's body further up.</li>
<li>Much slower or faster: move the belt. The balls lift between about 82 and 114 rpm on the back (smallest)
groove, 98 and 136 on the middle one, and 117 and 162 on the front one.</li>
<li>Balls bobbing up and down instead of settling? A quarter turn more on one arm's pivot screw adds a little
friction, which calms it.</li></ul>
<p class="small muted">These speeds come from the design's sums. Check them with a strobe on the spoke's line.</p>
</div></div>""" % img("with_governor_rear.png")
    return doc.page(body, "Setting up the governor")


def back_page(doc):
    body = band("Quick reference", "Running your engine")
    body += """<div class="cols"><div>
<img src="%s" style="width:100%%;margin-bottom:8pt">
<table>
<tr><th>Lever</th><th>The engine</th></tr>
<tr><td>Hole furthest from the cylinder</td><td>runs ahead: the top of the wheel moves away from the cylinder</td></tr>
<tr><td>Middle hole</td><td>stops</td></tr>
<tr><td>Hole nearest the cylinder</td><td>runs astern: the other way</td></tr></table>
</div><div>
<div class="box"><h3>Care</h3><ul class="small">
<li>Air only, never steam; keep it out of hot cars and sunny windows (PLA softens at 60 °C).</li>
<li>A drop of thin oil on the piston rod, valve rod and crosshead bars now and then; grease under the window
when you take it off.</li>
<li>Pivots run dry. If one squeaks, check its screw isn't pinching the washer.</li></ul></div>
<div class="box" style="margin-top:8pt"><h3>Troubleshooting</h3><ul class="small">
<li><b>Won't turn by hand freely:</b> a pivot screw is too tight, or the rear pedestal presses the hub.</li>
<li><b>Hisses, won't start:</b> piston fit, grease under the window, valve not sitting on its face.</li>
<li><b>Runs one way only:</b> re-centre the valve (Setting the valve, step 2).</li>
<li><b>Stops at one point each turn:</b> more air, or check the weights are all in the rim.</li></ul></div>
<p class="small muted" style="margin-top:10pt">Designs, STLs, print projects, pictures and this guide:
CC BY-NC-SA 4.0. Print them, change them, share them, but don't sell them. Every file is made by the
generator in <code>scripts/</code>; this guide is <code>scripts/guide.py</code>.</p>
</div></div>
<div class="notes"><h3>Notes</h3>%s</div>""" % (img("engine_rear.png"), '<div class="line"></div>' * 12)
    return doc.page(body, "Quick reference")


def main():
    d = load()
    printed = [p for p in d["engine"]["parts"] if not p.get("optional")
               and not p["name"].startswith("fit_test") and p["name"] not in ("thread_test", "pto_pulley")]
    n_printed = sum(p.get("count", 1) for p in printed)
    screws, _ = fastener_counts(d["model"], False)
    n_screws = sum(len(v) for v in screws.values())
    numbers = {s["id"]: str(i + 1) for i, s in enumerate(ENGINE)}
    numbers.update({s["id"]: "G%d" % (i + 1) for i, s in enumerate(GOVERNOR)})

    # two passes: the first finds the page numbers the contents and cross-references need
    pages = {}
    for _ in range(2):
        doc = Doc()
        cover(doc, d, n_printed, n_screws)
        contents = [(t, pages.get(t, "")) for t in ("The printed parts", "Hardware and supplies", "Life-size gauges",
                                                     "Cutting the window", "Printing the parts", "The fit test",
                                                     "The build at a glance", "Assembly steps",
                                                     "Setting the valve and running", "Driving something",
                                                     "The governor (optional)", "Quick reference")]
        intro(doc, d, contents)
        pages["The printed parts"] = printed_parts(doc, d)
        pages["Hardware and supplies"] = hardware(doc, d)
        pages["Life-size gauges"] = gauges(doc, d)
        pages["Cutting the window"] = window_page(doc, d)
        pages["Printing the parts"] = printing_page(doc, d)
        pages["The fit test"] = fit_page(doc, d)
        pages["The build at a glance"] = map_page(doc, numbers)
        pages["Assembly steps"] = step_pages(doc, d, ENGINE, numbers, section="Assembly · the engine", tail=TOGETHER)
        pages["Setting the valve and running"] = valve_page(doc)
        pages["Driving something"] = extras_page(doc)
        pages["The governor (optional)"] = gov_intro(doc, d)
        step_pages(doc, d, GOVERNOR, numbers, gov=True, section="Optional · the governor")
        pages["Belt"] = gov_setup(doc)
        pages["Quick reference"] = back_page(doc)
    gp.write_pdf(doc, {"{plates}": pages["Printing the parts"], "{window}": pages["Cutting the window"],
                       "{fit}": pages["The fit test"], "{gauges}": pages["Life-size gauges"],
                       "{window_step}": numbers["window"], "{board_step}": numbers["board"],
                       "{valve_page}": pages["Setting the valve and running"], "{drive_page}": pages["Driving something"],
                       "{gov_page}": pages["The governor (optional)"], "{belt_page}": pages.get("Belt", ""),
                       "{ped_step}": numbers["rear_ped"]})


if __name__ == "__main__":
    main()
