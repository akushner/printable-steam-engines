"""The pages of a model's build guide: a US Letter booklet with a picture for every step, laid out as
HTML and printed to PDF with Google Chrome.

A model's own guide.py writes the words and chooses the pages; what the pages are made of is here, so
that every model's guide looks the same:

    import guide_pages as gp
    gp.setup(MODEL, "Opposed Piston Engine")      the model's folder, and the title in every page's foot
    d = gp.load()                                   what the generator wrote, and where each part is
    doc = gp.Doc()
    doc.page(gp.band("Start here", "How it works") + ..., "How it works")
    gp.step_pages(doc, d, STEPS, numbers, ...)      two steps to a page, each with its picture
    gp.write_pdf(doc)                               docs/BUILD_GUIDE.pdf

The pictures come first: lib/guide_pictures.py draws them into scripts/build/guide/."""
import html
import json
import os
import re
import shutil
import struct
import subprocess

_MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME = (os.environ.get("CHROME")
          or (_MAC_CHROME if os.path.exists(_MAC_CHROME) else None)
          or shutil.which("google-chrome") or shutil.which("google-chrome-stable")
          or shutil.which("chromium") or shutil.which("chromium-browser")
          or _MAC_CHROME)
E = html.escape
MODEL = BUILD = IMG = PDF = TITLE = None


def SOURCE(name):
    return name


def setup(model, title, source=None):
    """Which model the guide is for.

    model    the model's folder (the one with scripts/, solidcraft/ and docs/)
    title    the model's name, as every page's foot gives it
    source   a function from a part's name to the name of the part it is a second print of
             (gov_arm_2 -> gov_arm), whose picture and title it then shares"""
    global MODEL, BUILD, IMG, PDF, TITLE, SOURCE
    MODEL = os.path.abspath(model)
    BUILD = os.path.join(MODEL, "scripts", "build")
    IMG = os.path.join(BUILD, "guide")
    PDF = os.path.join(MODEL, "docs", "BUILD_GUIDE.pdf")
    TITLE = title
    if source:
        SOURCE = source


# --- what the generator wrote -------------------------------------------------------------------------

def load(plate_sets=(("engine", "plates"),)):
    """The parts, the model, the plates and the assembly's bodies. plate_sets names each print project:
    (key, file name in build/ without its ending). The first one's filaments give the colour swatches."""
    d = {}
    with open(os.path.join(BUILD, "parts.txt")) as f:
        d["parts"] = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    d["title"] = {p[0]: p[1] for p in d["parts"]}
    d["kind"] = {p[0]: p[2] for p in d["parts"]}
    d["note"] = {p[0]: p[3] if len(p) > 3 else "" for p in d["parts"]}
    with open(os.path.join(BUILD, "model.json")) as f:
        d["model"] = json.load(f)
    for key, name in plate_sets:
        with open(os.path.join(BUILD, name + ".json")) as f:
            d[key] = json.load(f)
        d[key + "_plates"] = plates(os.path.join(BUILD, name + ".txt"))
    d["swatch"] = {f["name"]: f["colour"] for f in d[plate_sets[0][0]]["filaments"]}
    d["plastic"] = {f["name"]: f["type"] for f in d[plate_sets[0][0]]["filaments"]}       # "PLA", "PETG"
    with open(os.path.join(IMG, "occ.json")) as f:
        d["occ"] = json.load(f)
    return d


def plates(path):
    """The first printer's table in a plates report (the A1's: build.sh lists any other printer's after it)."""
    out, total = [], None
    with open(path) as f:
        for line in f:
            if total:
                break
            m = re.match(r"^(\d+)\s+(.+?)\s+\d+%\s+(\d+h\d+)\s+(\d+) g\s+(.*)$", line.rstrip())
            if m:
                out.append({"n": int(m.group(1)), "name": m.group(2), "time": m.group(3).replace("h", " h ") + " min",
                            "g": int(m.group(4)), "parts": m.group(5).split()})
            m = re.match(r"^\s+all (\d+)\s+(\d+h\d+)\s+(\d+) g", line)
            if m:
                total = {"plates": int(m.group(1)), "time": m.group(2).replace("h", " h ") + " min", "g": int(m.group(3))}
    return {"plates": out, "total": total}


def plates_strip(svg, names, cols=0):
    """A print project's plates side by side, each with its number and name under it. They are cut out
    of the picture that scripts/plates.py draws beside the project, whose own labels are too small to
    read once nine plates share a page. names: the plates' names, in order; cols: how many to a row."""
    with open(svg) as f:
        text = f.read()
    cells = []
    for i, m in enumerate(re.finditer(r'<g transform="translate\(\d+ \d+\) scale\(1 -1\)"([^>]*)>\s*'
                                      r'(<rect width="(\d+)" height="(\d+)".*?)</g>', text, re.S)):
        w, h = int(m.group(3)), int(m.group(4))
        cells.append('<div class="plate"><svg viewBox="0 0 %d %d"><g transform="translate(0 %d) scale(1 -1)"%s>%s</g></svg>'
                     '<div class="nm"><b>%d</b> %s</div></div>'
                     % (w, h, h, m.group(1), m.group(2), i + 1, E(names[i] if i < len(names) else "")))
    return ('<div class="plates" style="grid-template-columns:repeat(%d,1fr)">%s</div>'
            % (cols or len(cells), "".join(cells)))


def overall_size(d, leave_out=None):
    """The model's size in whole mm, [x, y, z], from where every body of the assembly is. leave_out(part
    name, body name) is true for what should not count, such as the screws that go down into a board."""
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o, v in d["occ"].items():
        for body, (a, b) in v["bodies"].items():
            if leave_out and leave_out(o, body):
                continue
            lo = [min(lo[i], a[i]) for i in range(3)]
            hi = [max(hi[i], b[i]) for i in range(3)]
    return [round(hi[i] - lo[i]) for i in range(3)]


def img(name):
    return "file://" + os.path.join(IMG, name)


def aspect(name):
    """Width over height of a PNG in the image folder."""
    with open(os.path.join(IMG, name), "rb") as f:
        w, h = struct.unpack(">II", f.read(24)[16:24])
    return w / h


def part_img(name):
    return img("parts/%s.png" % SOURCE(name))


def rod_icon(dia, length, longest=90.0):
    """A rod for the picture column of a hardware table. Every rod is drawn to one scale, so that a 4 mm rod
    looks thicker than a 3 mm one whatever their lengths. (A part's picture is scaled to fill its cell, which
    drew a short pin fatter than a long shaft.) The thickness is drawn larger than the length's scale, or the
    difference between 3 and 4 mm could not be seen."""
    w = max(34.0 * min(length, longest) / longest, 14.0)       # points; the cell is 0.5 in (36 pt) wide
    h = 2.5 * dia
    pad = 1.0                                                  # room round the outline, which is otherwise cut off
    return ('<svg width="%.1fpt" height="%.1fpt" viewBox="0 0 %.1f %.1f" style="overflow:visible;vertical-align:middle">'
            '<rect x="0.5" y="%.1f" width="%.1f" height="%.1f" rx="1.2" fill="#dfe3e6" stroke="#3a4046" '
            'stroke-width="0.5"/></svg>' % (w, h + 2 * pad, w, h + 2 * pad, pad, w - 1.0, h))


def table_picture(pic, height="0.35in"):
    """What goes in a hardware table's picture column: nothing, a part's picture by the part's name, or a
    drawing given as SVG (see rod_icon)."""
    if not pic:
        return ""
    if pic.startswith("<"):
        return pic
    return '<img src="%s" style="height:%s;max-width:0.5in">' % (part_img(pic), height)


def screw_spec(body):
    """'M3 x 8, front legs to base 2' -> ('M3 × 8', 'front legs to base')"""
    spec, use = body.split(", ", 1)
    use = re.sub(r" \d+$", "", use)
    return spec.replace(" x ", " × ").replace("countersunk", "countersunk"), use


def machine_screw(spec):
    return spec.startswith("M")


def fraction(text):
    """'#4 × 3/4 in' -> '#4 × ¾ in': an inch fraction as one character."""
    for a, b in (("3/4", "¾"), ("1/2", "½"), ("1/4", "¼")):
        text = text.replace(" %s in" % a, " %s in" % b)
    return text


def fastener_counts(model, keep=None, use=None):
    """The machine screws: {spec: [where each one goes]}, and how many washers go under them.

    keep(fastener) picks which of the model's fasteners count. use gives the words for where a screw
    goes: a dict from the fastener's own "use", or a function of the fastener. Screws that are not
    metric (wood screws for a board) are left to other_fasteners()."""
    screws, washers = {}, 0
    for f in model["fasteners"]:
        if (keep and not keep(f)) or not machine_screw(f["spec"]):
            continue
        spec = f["spec"].replace(" x ", " × ")
        screws.setdefault(spec, []).append(use(f) if callable(use) else (use or {}).get(f["use"], f["use"]))
        washers += int(f["washer"]) if "countersunk" not in f["spec"] else 0      # none under a countersunk head
    return screws, washers


def other_fasteners(model, keep=None):
    """The screws that are not machine screws: {spec: [where each one goes]}."""
    out = {}
    for f in model["fasteners"]:
        if (keep and not keep(f)) or machine_screw(f["spec"]):
            continue
        out.setdefault(f["spec"].replace(" x ", " × "), []).append(f["use"])
    return out


def screw_key(spec):
    """Sorts screws: button heads by length, then countersunk ones, then anything that is not an M3."""
    m = re.match(r"M3 × (\d+)( countersunk)?", spec)
    if not m:
        return (2, 0)
    return (bool(m.group(2)), int(m.group(1)))


# --- page pieces ----------------------------------------------------------------------------------------

CSS = """
@page { size: 8.5in 11in; margin: 0 }
* { box-sizing: border-box }
html, body { margin: 0; padding: 0 }
body { font-family: "Avenir Next", "Helvetica Neue", Helvetica, Arial, sans-serif; color: #24282d;
       font-size: 9.6pt; line-height: 1.38; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 8.5in; height: 11in; padding: 0.55in 0.6in 0.7in; position: relative; overflow: hidden;
        page-break-after: always; break-after: page }
.page:last-child { page-break-after: auto }
.foot { position: absolute; left: 0.6in; right: 0.6in; bottom: 0.35in; display: flex; justify-content: space-between;
        font-size: 7.5pt; color: #8a9097; border-top: 0.5pt solid #d5d9dc; padding-top: 4pt }
.foot b { color: #c2261c }
h1 { font-size: 22pt; margin: 0 0 6pt; letter-spacing: -0.3pt; font-weight: 700 }
h2 { font-size: 15pt; margin: 0 0 8pt; font-weight: 700; letter-spacing: -0.2pt }
h3 { font-size: 11pt; margin: 12pt 0 4pt; font-weight: 700 }
p { margin: 0 0 6pt }
.band { display: flex; align-items: baseline; gap: 10pt; border-bottom: 2.5pt solid #24282d; padding-bottom: 5pt;
        margin-bottom: 12pt }
.band .kicker { font-size: 8pt; text-transform: uppercase; letter-spacing: 1.4pt; color: #c2261c; font-weight: 700 }
.band h1 { margin: 0 }
.band.gov { border-color: #b08a14 } .band.gov .kicker { color: #9a7810 }
.muted { color: #6b737b }
.small { font-size: 8.4pt }
table { border-collapse: collapse; width: 100% }
th { text-align: left; font-size: 7.6pt; text-transform: uppercase; letter-spacing: 0.8pt; color: #6b737b;
     border-bottom: 1pt solid #24282d; padding: 3pt 5pt }
td { border-bottom: 0.5pt solid #dfe2e5; padding: 3pt 5pt; vertical-align: middle }
td.nw { white-space: nowrap }
td.q, th.q { text-align: right; font-weight: 700; white-space: nowrap }
.sw { display: inline-block; width: 9pt; height: 9pt; border-radius: 2pt; border: 0.5pt solid rgba(0,0,0,.35);
      vertical-align: -1pt; margin-right: 4pt }
.box { border: 1pt solid #d5d9dc; border-radius: 6pt; padding: 8pt 10pt; background: #f7f8f9 }
.box.warn { border-color: #e7b9b3; background: #fdf3f1 }
.box.tip { border-color: #e6d49b; background: #fdf9ec }
.box h3 { margin-top: 0 }
.cols { display: flex; gap: 16pt }
.cols > * { flex: 1 }
ul, ol { margin: 0 0 6pt; padding-left: 14pt }
li { margin-bottom: 2.5pt }
code { font-family: Menlo, monospace; font-size: 8pt; background: #eef0f2; padding: 0 2pt; border-radius: 2pt }

/* cover */
.cover { padding: 0; background: radial-gradient(ellipse at 50% 42%, #ffffff 0%, #eef0f2 55%, #d9dde1 100%) }
.cover .top { padding: 0.75in 0.7in 0 }
.cover .eyebrow { font-size: 9pt; letter-spacing: 3pt; text-transform: uppercase; color: #c2261c; font-weight: 700 }
.cover h1 { font-size: 40pt; line-height: 1.02; margin: 8pt 0 6pt; letter-spacing: -1pt }
.cover .sub { font-size: 13pt; color: #4a5158; max-width: 6in }
.cover .hero { position: absolute; left: 0.3in; right: 0.3in; top: 3.0in; bottom: 1.85in; display: flex; align-items: center; justify-content: center }
.cover .hero img { max-width: 100%; max-height: 100% }
.cover .facts { position: absolute; left: 0.7in; right: 0.7in; bottom: 0.95in; display: flex; gap: 10pt }
.cover .fact { flex: 1; background: rgba(255,255,255,.75); border-radius: 6pt; padding: 7pt 9pt;
               border: 0.5pt solid #cfd4d8 }
.cover .fact b { display: block; font-size: 14pt; color: #24282d; white-space: nowrap }
.cover .fact span { font-size: 7.6pt; color: #5d656c; text-transform: uppercase; letter-spacing: 0.8pt }
.cover .bottom { position: absolute; left: 0.7in; right: 0.7in; bottom: 0.45in; font-size: 8pt; color: #6b737b;
                 display: flex; justify-content: space-between }

.flow { position: absolute; left: 0.6in; right: 0.6in; bottom: 0.85in; display: flex; gap: 0 }
.flow div { flex: 1; background: #24282d; color: #fff; padding: 7pt 8pt 7pt 14pt; position: relative;
            clip-path: polygon(0 0, calc(100% - 9pt) 0, 100% 50%, calc(100% - 9pt) 100%, 0 100%, 9pt 50%) }
.flow div:first-child { clip-path: polygon(0 0, calc(100% - 9pt) 0, 100% 50%, calc(100% - 9pt) 100%, 0 100%); padding-left: 9pt }
.flow div:nth-child(even) { background: #c2261c }
.flow b { display: block; font-size: 9pt } .flow span { font-size: 7pt; opacity: .85 }

/* parts cards */
.grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 5pt }
.grid.g7 { grid-template-columns: repeat(7, 1fr) }
.card { border: 0.6pt solid #d5d9dc; border-radius: 5pt; padding: 4pt 4pt 5pt; text-align: center; position: relative;
        background: #fff; break-inside: avoid }
.card .pic { height: 0.47in; display: flex; align-items: center; justify-content: center }
.card .pic img { max-width: 100%; max-height: 0.47in }
.card .nm { font-size: 7pt; line-height: 1.12; margin-top: 2pt }
.plates { display: grid; gap: 7pt; margin-top: 8pt }
.plate svg { display: block; width: 100%; height: auto }
.plate .nm { font-size: 7pt; line-height: 1.15; margin-top: 2pt; color: #4b5257 }
.card .qty { position: absolute; top: 3pt; right: 4pt; font-weight: 800; font-size: 9pt }
.card .sw { position: absolute; top: 4pt; left: 4pt; margin: 0 }
.card .fil { position: absolute; top: 4pt; left: 16pt; font-size: 6.2pt; line-height: 9pt; font-weight: 700;
             letter-spacing: 0.4pt; color: #4b5257 }
.grid.typed .card { padding-top: 14pt }     /* the picture starts below the square, its word and the count */
.group { font-size: 8pt; text-transform: uppercase; letter-spacing: 1.2pt; font-weight: 700; color: #6b737b;
         margin: 8pt 0 4pt; border-bottom: 0.5pt solid #d5d9dc; padding-bottom: 2pt }

/* steps */
.step { display: flex; gap: 14pt; height: 4.6in; padding: 10pt 0 8pt; border-bottom: 0.75pt solid #d5d9dc }
.step:last-of-type { border-bottom: none }
.step .art { flex: 0 0 4.1in; display: flex; align-items: center; justify-content: center;
             background: linear-gradient(#fbfbfc, #f1f3f5); border-radius: 8pt; position: relative; padding: 6pt }
.step .art img { max-width: 100%; max-height: 100%; object-fit: contain;
                 -webkit-mask-image: linear-gradient(to right, transparent, #000 3%, #000 97%, transparent),
                                     linear-gradient(to bottom, transparent, #000 3%, #000 97%, transparent);
                 -webkit-mask-composite: source-in; mask-composite: intersect }
.step .txt { flex: 1; display: flex; flex-direction: column }
.step.wide { flex-direction: column; gap: 8pt }
.step.wide .art { flex: 0 0 2.75in; min-height: 0; overflow: hidden }
.step.wide .txt { flex-direction: row; gap: 14pt; min-height: 0 }
.step.wide .lead { flex: 0 0 2.6in }
.step.wide .body { flex: 1; display: flex; flex-direction: column }
.step.wide.solo { height: auto; min-height: 4.6in }
.num { display: inline-flex; width: 30pt; height: 30pt; border-radius: 15pt; background: #c2261c; color: #fff;
       font-weight: 800; font-size: 15pt; align-items: center; justify-content: center; flex: 0 0 auto }
.num.gov { background: #b08a14; font-size: 12pt }
.shead { display: flex; align-items: center; gap: 8pt; margin-bottom: 6pt }
.shead h2 { margin: 0; font-size: 13pt; line-height: 1.15 }
.need { display: flex; flex-wrap: wrap; gap: 4pt; margin-bottom: 7pt }
.chip { display: inline-flex; align-items: center; gap: 3pt; border: 0.6pt solid #cfd4d8; border-radius: 4pt;
        padding: 2pt 4pt; font-size: 7.4pt; background: #fff; line-height: 1.1 }
.chip img { height: 0.34in; max-width: 0.5in; object-fit: contain }
.chip b { font-size: 8.4pt }
.chip.hw { background: #f3f5f6 }
.step ol, .step ul { padding-left: 12pt }
.step li { margin-bottom: 3pt; font-size: 9.4pt; line-height: 1.32 }
.check { margin-top: auto; font-size: 8.2pt; color: #2d6a3e; background: #eef7f0; border-radius: 4pt; padding: 4pt 6pt }
.sect { font-size: 7.6pt; text-transform: uppercase; letter-spacing: 1.4pt; color: #6b737b; font-weight: 700 }

/* map */
.map { display: grid; grid-template-columns: repeat(6, 1fr); gap: 6pt }
.map .m { border: 0.6pt solid #d5d9dc; border-radius: 5pt; padding: 4pt; background: #fff; position: relative }
.map .m .pic { height: 1.3in; display: flex; align-items: center; justify-content: center }
.map .m img { max-width: 100%; max-height: 1.3in }
.map .m .t { font-size: 7.4pt; line-height: 1.15; margin-top: 2pt }
.map .m .n { position: absolute; top: 3pt; left: 4pt; font-weight: 800; color: #c2261c; font-size: 9pt }
.map .m .n.gov { color: #9a7810 }
.notes { margin-top: 14pt }
.notes .line { border-bottom: 0.6pt solid #cfd4d8; height: 0.3in }
.phase { grid-column: 1 / -1; font-size: 8pt; text-transform: uppercase; letter-spacing: 1.2pt; font-weight: 700;
         color: #24282d; margin-top: 4pt }
"""


class Doc:
    def __init__(self, css=""):
        self.pages = []         # (title for the contents or None, html)
        self.css = CSS + css

    def page(self, body, title=None, cls="", foot=True):
        n = len(self.pages) + 1
        footer = ('<div class="foot"><span>%s · Build guide</span><span><b>%d</b></span></div>' % (E(TITLE), n)
                  if foot else "")
        self.pages.append((title, '<section class="page %s">%s%s</section>' % (cls, body, footer)))
        return n

    def html(self):
        return ("<!doctype html><html><head><meta charset='utf-8'><title>%s build guide</title><style>%s</style>"
                "</head><body>%s</body></html>" % (E(TITLE), self.css, "".join(h for _, h in self.pages)))


def band(kicker, title, gov=False):
    """A page's heading. gov=True gives the second colour, for an optional part of the build."""
    return '<div class="band%s"><span class="kicker">%s</span><h1>%s</h1></div>' % (" gov" if gov else "", E(kicker), title)


def swatch(colour):
    return '<span class="sw" style="background:%s"></span>' % colour


def cards(items, cols=6):
    """A grid of parts: items are (colour, how many, picture, title) and, optionally, the kind of
    plastic ("PLA", "PETG"), which is printed beside the colour's square. A model whose parts are all
    one plastic can leave it out and say so once."""
    out = []
    typed = any(len(item) > 4 and item[4] for item in items)
    for item in items:
        colour, count, picture, title = item[:4]
        plastic = '<span class="fil">%s</span>' % E(item[4]) if len(item) > 4 and item[4] else ""
        out.append('<div class="card">%s%s<span class="qty">%d×</span><div class="pic"><img src="%s"></div>'
                   '<div class="nm">%s</div></div>' % (swatch(colour), plastic, count, picture, E(title)))
    return '<div class="grid%s%s">%s</div>' % (" g7" if cols == 7 else "", " typed" if typed else "", "".join(out))


# --- drawings at life size ---------------------------------------------------------------------------------

def screw_svg(spec, x, y):
    """A screw drawn life size, head up, at (x, y) mm: its top centre."""
    cs, L = screw_key(spec)
    parts = []
    if cs:
        parts.append('<path d="M %.2f %.2f h 6 l -1.5 1.65 h -3 z" fill="#c9ced3" stroke="#3a4046" stroke-width="0.2"/>'
                     % (x - 3, y))
        shank_top, length = y + 1.65, L - 1.65
    else:
        parts.append('<rect x="%.2f" y="%.2f" width="5.7" height="1.65" rx="0.8" fill="#c9ced3" stroke="#3a4046" '
                     'stroke-width="0.2"/>' % (x - 2.85, y))
        shank_top, length = y + 1.65, L
    parts.append('<rect x="%.2f" y="%.2f" width="3" height="%.2f" fill="#dfe3e6" stroke="#3a4046" stroke-width="0.2"/>'
                 % (x - 1.5, shank_top, length))
    for k in range(int(length / 0.5)):
        yy = shank_top + 0.4 + k * 0.5
        if yy < shank_top + length - 0.2:
            parts.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#7d848a" stroke-width="0.12"/>'
                         % (x - 1.5, yy, x + 1.5, yy + 0.25))
    return "".join(parts)


def screws_svg(specs, caption, washer=True, height=48):
    """Every screw in specs and a washer, side by side at life size; caption(spec) is the small line under each.
    washer=False leaves the washer out, for a model that has none. height is the drawing's, in mm: the usual
    one has room for a 30 mm screw, and a model whose screws are all short can give less."""
    W, H = 190, height
    s = ['<svg width="%dmm" height="%dmm" viewBox="0 0 %d %d" font-family="Avenir Next, Helvetica" font-size="2.6">'
         % (W, H, W, H)]
    x = 16
    for spec in specs:
        cs, L = screw_key(spec)
        s.append(screw_svg(spec, x, 6))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-weight="700" font-size="2.9">%s</text>'
                 % (x, 6 + L + 6, spec.replace(" countersunk", "")))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6b737b">%s%s</text>'
                 % (x, 6 + L + 9.5, "countersunk · " if cs else "", caption(spec)))
        x += 26
    if washer:      # from above
        s.append('<circle cx="%.1f" cy="12" r="3.5" fill="#dfe3e6" stroke="#3a4046" stroke-width="0.2"/>'
                 '<circle cx="%.1f" cy="12" r="1.6" fill="#fff" stroke="#3a4046" stroke-width="0.2"/>'
                 '<text x="%.1f" y="21" text-anchor="middle" font-weight="700" font-size="2.9">Washer</text>'
                 '<text x="%.1f" y="24.5" text-anchor="middle" fill="#6b737b">7 mm outside</text>' % (x, x, x, x))
    s.append('</svg>')
    return "".join(s)


def rods_svg(rods):
    """A cutting gauge: each rod as a bar of its own length with a red line at both ends.
    rods are (length, diameter, what it is, True for the second colour) and, optionally, a list of
    (from, length) stretches to shade on the bar, such as the flats to file on a shaft."""
    W2, row = 190, 7.5
    H2 = 12 + row * len(rods)
    r = ['<svg width="%dmm" height="%dmm" viewBox="0 0 %d %d" font-family="Avenir Next, Helvetica" font-size="2.8">'
         % (W2, H2, W2, H2)]
    x0 = 4
    for i, rod in enumerate(rods):
        L, dia, title, g = rod[:4]
        y = 6 + i * row
        r.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#c2261c" stroke-width="0.25"/>'
                 % (x0, y - 1.5, x0, y + dia + 1.5))
        r.append('<line x1="%g" y1="%.1f" x2="%g" y2="%.1f" stroke="#c2261c" stroke-width="0.25"/>'
                 % (x0 + L, y - 1.5, x0 + L, y + dia + 1.5))
        r.append('<rect x="%d" y="%.1f" width="%g" height="%d" rx="0.4" fill="%s" stroke="#3a4046" stroke-width="0.2"/>'
                 % (x0, y, L, dia, "#e8d9a6" if g else "#dfe3e6"))
        for a, n in (rod[4] if len(rod) > 4 else ()):
            r.append('<rect x="%g" y="%.1f" width="%g" height="%g" fill="#c2261c" opacity="0.55"/>' % (x0 + a, y, n, dia * 0.3))
        r.append('<text x="%g" y="%.1f"><tspan font-weight="700">Ø%d × %g mm</tspan> %s%s</text>'
                 % (x0 + L + 3, y + dia - 0.6, dia, L, E(title.lower()), ""))
    r.append('</svg>')
    return "".join(r)


def ruler_svg():
    """A 100 mm ruler, to check the page printed at its true size."""
    ruler = ['<svg width="100mm" height="9mm" viewBox="0 0 100 9" font-family="Avenir Next, Helvetica" font-size="2.6">'
             '<rect x="0" y="0" width="100" height="4" fill="none" stroke="#24282d" stroke-width="0.25"/>']
    for k in range(0, 101):
        hgt = 4 if k % 10 == 0 else 2.6 if k % 5 == 0 else 1.5
        ruler.append('<line x1="%.2f" y1="0" x2="%.2f" y2="%.2f" stroke="#24282d" stroke-width="0.15"/>' % (
            min(max(k, 0.1), 99.9), min(max(k, 0.1), 99.9), hgt))
    for k in range(0, 101, 10):
        ruler.append('<text x="%d" y="7.6" text-anchor="middle">%d</text>' % (min(max(k, 1.5), 98.5), k))
    ruler.append('</svg>')
    return "".join(ruler)


# --- the steps ------------------------------------------------------------------------------------------------

def need_list(d, steps, label, drawn=None):
    """For each step: the parts and hardware it uses for the first time, as chips.

    label(part name, d) is the name on a part's chip. A step's "extra" lists what is not in the model
    (grease, tape): (what, how many or how much); drawn(what) is true for an extra that the model
    already shows as a part, which then gets no chip of its own."""
    occ = d["occ"]
    seen, out = set(), {}
    fasteners = {}
    for f in d["model"]["fasteners"]:
        fasteners[(f["spec"].replace(" x ", " × "), f["use"])] = f["washer"]
    for step in steps:
        chips, screws, washers = [], {}, 0
        parts = {}
        for key in list(step["new"]) + list(step.get("also", ())):
            if key in occ:
                names = [(key, None)]
            else:
                names = [(o, key) for o in occ if key in occ[o]["bodies"]]
            for o, body in names:
                if o.endswith("_screws") or body:
                    bodies = [body] if body else list(occ[o]["bodies"])
                    for b in bodies:
                        if (o, b) in seen:
                            continue
                        seen.add((o, b))
                        spec, use = screw_spec(b)
                        screws[spec] = screws.get(spec, 0) + 1
                        washers += int(fasteners.get((spec, use)) or 0) if "countersunk" not in spec and machine_screw(spec) else 0
                    continue
                if o in seen:
                    continue
                seen.add(o)
                src = SOURCE(o)
                parts[src] = parts.get(src, 0) + 1
        for src, k in parts.items():
            chips.append('<span class="chip%s"><img src="%s"><b>%d×</b> %s</span>'
                         % (" hw" if d["kind"].get(src) == "hardware" else "", part_img(src), k, E(label(src, d))))
        for spec in sorted(screws, key=screw_key):
            chips.append('<span class="chip hw"><b>%d×</b> %s</span>' % (screws[spec], E(fraction(spec))))
        if washers:
            chips.append('<span class="chip hw"><b>%d×</b> washer</span>' % washers)
        for what, k in step.get("extra", []):
            if drawn and drawn(what):
                continue        # drawn from the model already
            chips.append('<span class="chip hw">%s</span>' % ("<b>%d×</b> %s" % (k, E(what)) if isinstance(k, int)
                                                            else "%s, %s" % (E(what), E(k))))
        out[step["id"]] = chips
    return out


def step_block(step, number, chips, check="", gov=False):
    """One step: its picture beside its number, title, what it needs and what to do."""
    items = "".join("<li>%s</li>" % t for t in step["text"])
    check = '<div class="check">✓ %s</div>' % E(check) if check else ""
    pic = "steps/%s.png" % step["id"]
    head = '<div class="shead"><span class="num%s">%s</span><h2>%s</h2></div><div class="need">%s</div>' % (
        " gov" if gov else "", number, E(step["title"]), "".join(chips))
    if aspect(pic) >= 1.7:      # a long, low picture: across the page, the words under it
        return ('<div class="step wide"><div class="art"><img src="%s"></div><div class="txt">'
                '<div class="lead">%s</div><div class="body"><ul>%s</ul>%s</div></div></div>'
                % (img(pic), head, items, check))
    return ('<div class="step"><div class="art"><img src="%s"></div><div class="txt">%s'
            '<ul>%s</ul>%s</div></div>' % (img(pic), head, items, check))


def step_pages(doc, steps, numbers, need, checks=None, gov=False, section="", tail=""):
    """The steps, two to a page. need is what need_list() made; checks maps a step's id to the line in
    its green box; tail is put under the last step when it has half a page to itself. Returns the first
    page's number."""
    first_page = None
    for i in range(0, len(steps), 2):
        blocks = [step_block(step, numbers[step["id"]], need[step["id"]], (checks or {}).get(step["id"], ""), gov)
                  for step in steps[i:i + 2]]
        head = '<div class="sect">%s</div>' % E(section)
        if len(blocks) == 1:        # alone on its page: a long, low step may take the room its words need
            blocks[0] = blocks[0].replace('<div class="step', '<div class="step solo', 1)
        n = doc.page(head + "".join(blocks) + (tail if len(blocks) == 1 else ""), None)
        first_page = first_page or n
    return first_page


# --- printing --------------------------------------------------------------------------------------------------

# Measures every page once it is laid out: how far its lowest thing is from the line above the page number,
# or from the strip of arrows (.flow) on a page that has one at its foot.
MEASURE = """<script>
window.addEventListener("load", function () {
  var out = [];
  document.querySelectorAll("section.page").forEach(function (page, i) {
    var foot = page.querySelector(".foot");
    var limit = foot ? foot.getBoundingClientRect().top - 3 : page.getBoundingClientRect().bottom;
    var flow = page.querySelector(".flow");
    if (flow) limit = Math.min(limit, flow.getBoundingClientRect().top - 3);
    var low = 0, words = "";
    page.querySelectorAll("*").forEach(function (el) {
      if (foot && (el === foot || foot.contains(el))) return;
      if (flow && (el === flow || flow.contains(el))) return;
      var b = el.getBoundingClientRect().bottom;
      if (b > low) { low = b; words = (el.textContent || "").replace(/\\s+/g, " ").trim().slice(-60); }
    });
    if (low > limit) out.push([i + 1, Math.round((low - limit) * 0.75), words]);
    page.querySelectorAll(".step").forEach(function (step) {
      var end = step.getBoundingClientRect().bottom, over = 0;
      step.querySelectorAll("*").forEach(function (el) {
        over = Math.max(over, el.getBoundingClientRect().bottom - end);
      });
      var h2 = step.querySelector("h2");
      if (over > 1) out.push([i + 1, Math.round(over * 0.75), "the step '" + (h2 ? h2.textContent : "") + "'"]);
    });
  });
  var pre = document.createElement("pre");
  pre.id = "overflow";
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
});
</script>"""


def chrome(*args):
    tmp = os.path.join(IMG, "chrome-profile")
    r = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-first-run",
                        "--user-data-dir=" + tmp, "--allow-file-access-from-files"] + list(args),
                       capture_output=True, text=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return r


def overflowing(path):
    """The pages whose content reaches the foot of the page, or runs off it: [(page, by how many points,
    its last words)]. A page cuts off what does not fit, without a word, so this is how to find out."""
    check = os.path.splitext(path)[0] + "_measure.html"
    with open(path) as f, open(check, "w") as g:
        g.write(f.read().replace("</body>", MEASURE + "</body>"))
    r = chrome("--virtual-time-budget=5000", "--dump-dom", "file://" + check)
    os.remove(check)
    m = re.search(r'<pre id="overflow">(.*?)</pre>', r.stdout, re.S)
    return json.loads(html.unescape(m.group(1))) if m else None


def write_pdf(doc, refs=None):
    """Write the pages to build/guide/guide.html and print them to docs/BUILD_GUIDE.pdf.
    refs replaces markers in the text, such as {plates}, with page numbers. Stops with an error, after
    writing the PDF, if a page has more on it than fits or a marker was left in the text."""
    out = doc.html()
    for k, v in (refs or {}).items():
        out = out.replace(k, str(v))
    path = os.path.join(IMG, "guide.html")
    with open(path, "w") as f:
        f.write(out)
    if not os.path.exists(CHROME):
        print("wrote %s; Google Chrome not found to print it (set CHROME)" % path)
        return
    r = chrome("--no-pdf-header-footer", "--print-to-pdf=" + PDF, "file://" + path)
    if not os.path.exists(PDF) or r.returncode != 0:
        raise SystemExit("Chrome did not print the guide:\n" + r.stderr[-1500:])
    print("wrote %s, %d pages" % (os.path.relpath(PDF, MODEL), len(doc.pages)))
    faults = []
    over = overflowing(path)
    if over is None:
        faults.append("could not measure the pages")
    for n, by, words in over or ():
        faults.append("page %d has %d pt too much on it: %s" % (n, by, words))
    for marker in sorted(set(re.findall(r"\{[a-z_]+\}", re.sub(r"<style>.*?</style>", "", out, flags=re.S)))):
        faults.append("the marker %s was left in the text" % marker)
    if faults:
        raise SystemExit("The guide needs looking at:\n  " + "\n  ".join(faults))
