"""The printable build guide: docs/BUILD_GUIDE.pdf, a US Letter booklet with a picture for every step.

    python3 guide_render.py     the pictures, into build/guide/ (after build.sh)
    python3 guide.py            lays the pages out as HTML and prints them to PDF with Google Chrome

The parts, the screw counts, the plates, the pump's size and the life-size gauges are read from what
the generator wrote (build/parts.txt, build/model.json, build/plates.json and .txt) and from layout.py,
so they follow the design. The words follow the README, step for step: the steps are in guide_steps.py,
the rest of the pages here. If one changes, change the other. What the pages are made of (the style, the
step blocks, the life-size drawings) is lib/guide_pages.py, which the other models' guides use too."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pages as gp  # noqa: E402
from guide_pages import Doc, E, band, img, part_img, screw_key, swatch  # noqa: E402
from guide_steps import (BASE_SCREWS, BUTTON_H, CAP_DRILL, COVER_SCREW_BODIES, FOOT_SCREWS, GAUGE, GAUGE_MM,  # noqa: E402
                         HEAD_RING, HEAD_SCREWS, M3_NUT, MOTOR_SCREWS, NUMBER, PEG_DRILL, PISTON_RING, STEPS, TANK,
                         WRIST_PIN, size, twin)
from frame import BASE  # noqa: E402
from layout import (BARB_HEX, BARB_RIDGES, BLOCK_X, BLOCK_Y, BODY_D, BODY_L, CLR, COLOURS, COVER, COVER_SCREWS,  # noqa: E402
                    COVER_T, DISC_FRONT, DISC_HUB, DISC_RIM, FOOT, L, GEAR_D, GEAR_L, GROOVE_DEPTH, HEAD, HEAD_GROOVE_Z, LAND,
                    MOTOR_OFFSET, MOTOR_PCD, BOSS_D, BOSS_H, FRAME_T, SHAFT_L, PIN_DOWN, PIN_TDC, PISTON_D, PISTON_LEN, PORT, PORT_X, R, ROD_T,
                    SHAFT_BORE, SHAFT_D, SHAFT_KEY, SLIT, TONGUE, TDC_GAP, TUBE_GAP, TUBE_ID, TUBE_LEN, TUBE_OD, VALVE_T, Y_FRAME,
                    Y_MOTOR, YC, ZA, ZB, Z_TUBE, wrist_z)
from running_gear import DISC_D, SET_SCREW, SET_Y  # noqa: E402
from tank import CAP_HOLE, PUCK_D  # noqa: E402

MODEL = os.path.dirname(HERE)
TITLE = "Air Compressor"
gp.setup(MODEL, TITLE, twin)

PROJECT = "print/air-compressor-A1.3mf"
JIGS = "jigs/"                  # the repository's folder of jigs, beside the pump's own: the tube jig is there
SWEPT = math.pi / 4 * (TUBE_ID / 10) ** 2 * (2 * R / 10)        # cm3 a turn
MOTOR_RPM = 1000                # the motor's speed with nothing to turn, as it is sold
# The motor the pump was built with, as its seller rates it: a 1:3 gearbox, and at its rated load this torque
# (kgf·cm) and this current (A). Sellers' names for it change, so the guide gives its figures, not its name.
MOTOR_RATIO, MOTOR_TORQUE, MOTOR_AMPS = 3, 0.15, 0.35
STRONG_TORQUE = 0.6             # the rated torque to look for in a stronger motor: above the air's average at 20 kPa
SUPPLY_A, FUSE_A, WIRE_AWG = 1, 1, 22   # the supply's current, the slow-blow fuse in its + wire, the hookup wire
G_CM = 0.0980665                # newton metres in a kgf·cm
STRONG_SUPPLY_A = 2             # and the supply and the fuse for the stronger motor
assert SUPPLY_A >= 2 * MOTOR_AMPS and FUSE_A >= 2 * MOTOR_AMPS, "the supply and the fuse must carry the motor's current"


def crank_torque(kpa):
    """What the air asks of the motor at a tank pressure (kPa above the room's), in kgf·cm: averaged over a turn,
    and at the hardest point of the turn. The air is squeezed slowly enough to keep its temperature, the valves
    open with no push and nothing leaks; the clearance over the piston at the top lets its air out again on the
    way down. Friction is left out: it adds to both."""
    area = math.pi / 4 * (TUBE_ID / 1000) ** 2          # m2
    clear = area * TDC_GAP / 1000                       # m3 left over the piston at the top
    room, tank = AIR * 1000, (AIR + kpa) * 1000        # Pa

    def up(deg):                                        # the wrist pin's height over the shaft, mm
        a = math.radians(deg)
        return R * math.cos(a) + math.sqrt(L * L - (R * math.sin(a)) ** 2)

    def vol(deg):
        return clear + area * (up(0) - up(deg)) / 1000

    full, n, ask = vol(180), 3600, []
    for i in range(n):
        deg = 360.0 * i / n                             # 0 at the top; 0 to 180 the way down
        p = max(tank * clear / vol(deg), room) if deg < 180 else min(room * full / vol(deg), tank)
        lever = (up(deg + 0.01) - up(deg - 0.01)) / math.radians(0.02) / 1000     # m the piston rises a radian
        ask.append((p - room) * area * lever)
    return sum(ask) / n / G_CM, max(ask) / G_CM
RING_THIN, RING_THICK = 1.8, 2.5        # the O-ring thicknesses sold next below and next above the 2 mm the pump uses
# the grooves are as deep as the thinner ring is thick: it fills them without being squeezed, as the words say
assert abs(RING_THIN - GROOVE_DEPTH) < 0.05, "the words say a %g mm O-ring just fills its groove" % RING_THIN
UNSQUEEZED = "it fills its groove without being squeezed, so it may leak"

# The tube's length. The guide gives the model's to the whole millimetre, and the lengths that still work.
# Short: the tube's top must stay above the cylinder head's O-ring, and above the piston's O-ring when the
# piston is at the top. Long: the tube's end must stay clear of the head's inside face, with a little to spare
# for a cut that is not quite square, or the head does not come down to its screws.
TUBE_CUT = round(TUBE_LEN)
TUBE_SHORT = 2.0                # how much shorter than the model's a tube may be
TUBE_SPARE = 0.4                # what the longest tube the guide allows leaves under the head's inside face
TUBE_MIN, TUBE_MAX = math.ceil(TUBE_LEN - TUBE_SHORT), TUBE_LEN + TUBE_GAP - TUBE_SPARE
assert Z_TUBE[1] - TUBE_SHORT > max(HEAD_GROOVE_Z, PIN_TDC + PIN_DOWN - LAND) + 0.5, "a tube that short lets an O-ring out"
assert TUBE_MIN + 1 <= TUBE_CUT <= TUBE_MAX - 0.4, "the length the guide gives is too near the ends of what works"

CSS = """
.map { grid-template-columns: repeat(6, 1fr); gap: 5pt }
.map .m .pic { height: 1.02in } .map .m img { max-height: 1.02in }
.map .m .t { font-size: 7.2pt; line-height: 1.14; min-height: 17pt }
.phase { margin-top: 3pt }
.jobs td, .jobs th { padding: 4pt 6pt } .jobs td { font-size: 9pt; line-height: 1.28 }
.jobs td img { height: 0.5in; max-width: 0.6in; object-fit: contain; vertical-align: middle }
.half { padding: 12pt 0 0 }
.toc td { padding-top: 0.8pt; padding-bottom: 0.8pt }
code { white-space: nowrap }
"""

# A number stays on one line with its unit, and a size such as "M3 × 8" in one piece
UNITS = "mm|cm³|cm|in|kPa|psi|A|V|g|h|min|rpm|litres|%"


def keep_together(html):
    """The page with a no-break space between each number and its unit, and round each ×. Only the words
    are changed, not what is inside a tag."""
    def fix(words):
        # not after a screw's size: the "in" of "an M3 × 8 in the three holes" is a word, not inches
        words = re.sub(r"(?<!× \d)(?<!× \d\d)(?<=[\d¼½¾⅛⅜⅝⅞]) (?=(?:%s)(?![A-Za-z]))" % UNITS, "\u00a0", words)
        return words.replace(" × ", "\u00a0×\u00a0")
    return "".join(piece if piece.startswith("<") else fix(piece) for piece in re.split(r"(<[^>]*>)", html))

# What the guide calls each printed part: the model's titles, but for the feet under the base (the
# model's "Foot" is too like the cylinder's foot) and the barbs, of which one print serves three places.
NAMES = {"foot_pad": "Foot pad", "barb": "Hose barb"}


def name_of(d, n):
    n = twin(n)
    return NAMES.get(n, d["title"].get(n, n))


# --- what the generator wrote -------------------------------------------------------------------------

def where(f):
    """Where a screw goes, in the hardware list's words."""
    return {("frame", "motor"): "motor to frame", ("frame", "head"): "cylinder head, from behind the frame",
            ("frame", "foot"): "cylinder foot, from behind the frame", ("base", "frame"): "frame to base, from below",
            ("crank_disc", "set screw on the shaft's flat"): "set screw in the crank disc",
            ("crank_disc", "crank pin"): "crank pin (step {step_pin})",
            ("piston", "wrist pin"): "wrist pin, through the piston (step {step_piston})",
            ("head_cover", "cover to head"): "head cover"}[(f["host"], f["use"])]


def pump_only(part, body=""):
    """Is this body part of the pump as it stands on the table? Not the tank's fitting, which is modelled
    beside it, and not the screws that go down into a board."""
    return part not in TANK and not body.startswith("#8")


def count(d, word):
    """How many hardware parts have this word in their title."""
    return sum(1 for name, title, kind, note in d["parts"] if kind == "hardware" and word in title)


def fit_plate(d):
    """The number of the plate that holds the fit test."""
    return next(p["n"] for p in d["engine_plates"]["plates"] if "fit_test" in p["parts"])


def ring(size, thick):
    """An O-ring of another thickness for the same place: "30 × 2", 1.8 -> "30 × 1.8"."""
    return "%s × %g" % (size.split(" × ")[0], thick)


def minutes(time):
    """'9 h 33 min' -> '9h 33m', for the cover."""
    return time.replace(" min", "m").replace(" h ", "h ")


# --- the pages ----------------------------------------------------------------------------------------

def cover(doc, d, n_printed, n_screws):
    total = d["engine_plates"]["total"]
    size = gp.overall_size(d, lambda part, body: not pump_only(part, body))
    body = """
<div class="top">
  <div class="eyebrow">Build guide · 3D-printed · 12 V</div>
  <h1>Air Compressor</h1>
  <div class="sub">A small piston pump that gives the printable steam engines their air. A motor turns a crank, and
  a piston goes up and down in a clear tube, where you can watch it work.</div>
</div>
<div class="hero"><img src="%s"></div>
<div class="facts">
  <div class="fact"><b>%d</b><span>printed parts, and a fit test</span></div>
  <div class="fact"><b>%d</b><span>M3 screws</span></div>
  <div class="fact"><b>%s</b><span>printing, %d plates</span></div>
  <div class="fact"><b>%d × %d × %d</b><span>mm, with its barb and foot pads</span></div>
</div>
<div class="bottom"><span>Low pressure only: stop it at 20 kPa (3 psi). It is not a tyre pump.</span><span>CC BY-NC-SA 4.0</span></div>
""" % ((img("cover.png"), n_printed, n_screws, minutes(total["time"]), total["plates"]) + tuple(size))
    doc.page(body, cls="cover", foot=False)


def flow(d, pages):
    total = d["engine_plates"]["total"]
    pump = sum(1 for s in STEPS if s.get("at") != "tank")
    assert all(s.get("at") == "tank" for s in STEPS[pump:]), "the tank's steps are no longer the last ones"
    return "".join('<div><b>%s</b><span>%s</span></div>' % x for x in [
        ("1 · Fit test", "plate %d: pages %s, %s" % (fit_plate(d), pages.get("Printing the parts", ""),
                                                    pages.get("The fit test", ""))),
        ("2 · Print", "the other %d plates" % (total["plates"] - 1)),
        ("3 · Get ready", "pages %s and %s" % (pages.get("Life-size gauges", ""), pages.get("The fit test", ""))),
        ("4 · Assemble", "steps 1 to %d" % pump),
        ("5 · Tank", "steps %d to %d" % (pump + 1, len(STEPS))),
        ("6 · Run", "pages %s and %s" % (pages.get("Connecting it up", ""), pages.get("Running your pump", "")))])


def intro(doc, d, contents, pages):
    toc = "".join('<tr><td>%s</td><td class="q">%s</td></tr>' % (E(t), p) for t, p in contents)
    body = band("Start here", "How the pump works") + """
<div class="cols">
<div style="flex:1.2">
<img src="%s" style="width:100%%;max-height:3.3in;object-fit:contain;margin:-4pt 0 4pt">
<p>A 12 V <b>gearmotor</b> behind the frame turns the red <b>crank disc</b> on its own shaft. The
<b>connecting rod</b> joins a pin half-way out on the disc to the <b>piston</b>, so each turn of the disc moves
the piston once down and once up in the clear <b>tube</b>.</p>
<p>On the way down the piston makes room in the tube, and air comes in through the <b>inlet valve</b>. On the
way up it pushes that air out through the <b>outlet valve</b> to the hose barb on top.</p>
<p>Both valves are <b>reeds</b>: tongues cut on three sides in one thin sheet of soft plastic, which lies between
the <b>cylinder head</b> and the <b>head cover</b>. Each tongue lies over a hole. Air going the right way lifts it and gets
past. Air trying to go back presses it shut.</p>
<p>The disc is the flywheel too: four pockets in its back hold eight 1/8 oz stick-on steel wheel weights (two stacked per pocket) for balance and smoother torque.</p>
<p>The piston sweeps %.1f cm³ each turn. The motor turns up to %d times a minute, so the pump can move at most
%.2f litres of air a second, and less once it has pressure to work against. It is made for a little pressure and a
steady flow, which is what the steam engines in this collection want. A soda bottle between the pump and the
engine smooths the flow out (page {running}).</p>
</div>
<div style="flex:1">
<div class="box"><h3>In this guide</h3><table class="small toc">%s</table></div>
<div class="box tip" style="margin-top:8pt"><h3>Reading the pictures</h3>
<ul class="small">
<li>Parts added in a step are drawn in their colours, pulled out a little, with an
<b style="color:#f26b1d">orange arrow</b> showing which way they go in.</li>
<li>Parts fitted in earlier steps are drawn <b>pale</b>.</li>
<li><b style="color:#2f7fd0">Blue</b> things are not parts of the pump: the bottle's cap, cut in half to show
its inside, and a drill used as a gauge.</li>
<li><b>Left</b> and <b>right</b> are as seen from the front, where the crank disc is. The motor is at the back. A
few pictures look from behind or from below: their steps say so.</li>
</ul></div>
<div class="box warn" style="margin-top:8pt"><h3>Low pressure only</h3>
<p class="small">The pump is made for 3 to 10 kPa: half a psi to a psi and a half. Stop it at 20 kPa (3 psi). The
motor may stall before that, and a strong one may not (page {running}). A stalled motor gets hot: switch it off. It is not a tyre
pump.</p></div>
<div class="box" style="margin-top:8pt"><h3>Drawn from the computer model</h3>
<p class="small">This guide was made from the computer model, before a whole pump had been built from it. If a
step turns out wrong, the model is what to trust: open <code>solidcraft/assembly.solidcraft</code>, or look at
the pictures in <code>snapshots/</code>.</p></div>
</div>
</div>
<div class="flow">%s</div>
""" % (img("pump_front.png"), SWEPT, MOTOR_RPM, math.floor(SWEPT * MOTOR_RPM / 60 / 10) / 100, toc, flow(d, pages))
    assert abs(R - DISC_D / 4) < 1.0, "the crank pin is no longer half-way out on the disc: the words above say it is"
    return doc.page(body, "How the pump works")


GROUPS = [
    ("Frame", ["frame", "base", "foot_pad"]),
    ("What turns and slides", ["crank_disc", "conrod", "pin_washer", "piston"]),
    ("Cylinder", ["foot", "head", "valve_sheet", "head_cover", "barb"]),
    ("The tank's fitting", ["tank_manifold", "tank_gasket", "tank_nut", "sensor_barb"]),
    ("Print this first / barb tests", ["fit_test", "barb_cradle", "barb_flat", "barb_45"]),
]


def cards(d, names):
    made = {p["name"]: p for p in d["engine"]["parts"]}
    return gp.cards([(d["swatch"][made[n]["filament"]], made[n].get("count", 1), part_img(n), name_of(d, n),
                      d["plastic"][made[n]["filament"]]) for n in names])


def printed_parts(doc, d):
    body = band("What you need · 1", "The printed parts")
    body += ('<p class="muted small">Every printed part, with how many to print. The square and the word beside it are '
             'the filament the print project uses: its colour, and PLA, PETG or TPU. The colours are only a '
             'suggestion. The kind of plastic matters more: PETG for the frame and the base, to be safe, because the '
             'frame touches the motor, which can get warm (not measured); clear for the cylinder foot, the cylinder '
             'head and the head cover, so that you can watch the valves; and soft TPU 95A for the valve sheet, the gasket and the foot pads. Of the three hose barbs, one '
             'goes on the pump and two on the tank. The print project in <code>print/</code> has every part laid out '
             'on plates, one filament to a plate (the barbs\' plate needs two): page {plates}.</p>')
    for title, names in GROUPS:
        body += '<div class="group">%s</div>' % E(title) + cards(d, names)
    body += """<div class="box tip" style="margin-top:10pt"><b>Print plate %d before the rest.</b> It is the fit test:
one small block with the three fits that matter most, so that a size that is wrong for your printer and filament
shows up in an hour and not at the end (page {fit}).</div>""" % fit_plate(d)
    return doc.page(body, "The printed parts")


def ring_icon(inside):
    """An O-ring, for the hardware table's picture column: a larger ring for a larger O-ring."""
    r = 4.0 + inside / 5.0
    return ('<svg width="30pt" height="24pt" viewBox="-15 -12 30 24" style="vertical-align:middle">'
            '<circle r="%.1f" fill="none" stroke="#2b2d30" stroke-width="2.2"/></svg>' % r)


def hardware(doc, d, numbers):
    screws, washers = gp.fastener_counts(d["model"], use=where)
    assert washers == 0, "the model has washers now: give them a row here, and a drawing on the gauges page"
    nuts = sum(n for step in STEPS for what, n in step.get("extra", ()) if what == "M3 nut")
    # How far the shaft must stand out of the gearbox's face: past the set screw, and not past the disc's front,
    # where the connecting rod swings by
    shaft = (math.ceil(Y_MOTOR - SET_Y + float(CLR) / 2), math.floor(Y_MOTOR - DISC_FRONT))
    assert shaft[0] <= SHAFT_L <= shaft[1], "the model's own shaft is outside the lengths the hardware list allows"
    # The disc's hole is D-shaped right through, and its hub stops a gauge's thickness in front of the frame: the
    # shaft's flat must begin no further out than that, and the raised ring must end short of it
    hub = float(FRAME_T) + GAUGE[1]             # the hub's back, from the gearbox's face, set with the gauge
    flat, ring = math.floor(hub + 0.05), math.floor(hub - 0.5)
    assert BOSS_H <= min(flat, ring), "the model's own motor is outside what the hardware list allows"
    rows = [("Gearmotor, 12 V, %d rpm" % MOTOR_RPM, 1,
             "a round %g mm gearbox; a %g mm D-shaped shaft %g mm off the gearbox's centre, standing %d to %d mm "
             "out of the gearbox's face, its flat reaching back to within %d mm of that face; a raised ring round "
             "the shaft, no wider than %g mm and no taller than %d mm; six M3 holes on a %g mm circle. Sellers' "
             "names for it change: go by these sizes. Built with one geared 1:%d, rated %g kgf·cm at %g A; a "
             "stronger one fits too (page {reference})"
             % (GEAR_D, SHAFT_D, MOTOR_OFFSET, shaft[0], shaft[1], flat, BOSS_D, ring, MOTOR_PCD, MOTOR_RATIO,
                MOTOR_TORQUE, MOTOR_AMPS), "motor")]
    for spec in sorted(screws, key=screw_key):
        uses = {}
        for u in screws[spec]:
            uses[u] = uses.get(u, 0) + 1
        rows.append((spec + " button head screw", len(screws[spec]),
                     ", ".join("%s%s" % (u, " (%d)" % k if k > 1 else "") for u, k in uses.items()), None))
    rows.append(("M3 nut, plain", nuts, "in the crank disc: one for the crank pin, one for the set screw. A plain nut "
                 "is %g mm thick; a lock nut will not go into the set screw's slot" % M3_NUT[1], None))
    rows.append(("Ball bearing 623ZZ, 3 × 10 × 4", count(d, "623ZZ"), "the connecting rod's two eyes", "bearing_big"))
    inside, thick = PISTON_RING.split(" × ")
    rows.append(("O-ring %s (%s inside, %s thick), nitrile rubber" % (PISTON_RING, inside, thick), 1, "round the piston",
                 ring_icon(float(inside))))
    rows.append(("O-ring %s, nitrile rubber" % HEAD_RING, 1, "in the cylinder head, round the top of the tube",
                 ring_icon(float(HEAD_RING.split(" × ")[0]))))
    rows.append(("Clear acrylic tube, %g mm outside, %g inside" % (TUBE_OD, TUBE_ID), "%d mm" % TUBE_CUT,
                 "the cylinder. Cut it to length with its ends square and smooth (page {gauges})", "tube"))
    rows.append(("Soda bottle, 1 to 2 litres, with its cap", 1, "the tank: it evens out the pump's puffs (page "
                 "{running})", None))
    rows.append(("Stick-on wheel weights, 1/8 oz", 8,
                 "10.55 × 13.24 × 4.5 mm: two stacked in each of the crank disc's four back pockets", None))
    rows.append(("Soft silicone hose, 6 mm (1/4 in) ID", "2 pieces", "pump to tank, and tank to engine: as long as each run needs", None))
    rows.append(("Silicone tube, 2.5 to 3 mm wide inside", "", "from the tank's sensor barb to a pressure sensor. Until "
                 "you have one, a short piece folded over closes the barb", None))
    rows.append(("Silicone grease, PTFE tape", "", "the O-rings and the inside of the tube; the barbs' threads", None))
    rows.append(("12 V DC supply, %d A or more; a switch; a fuse; wire" % SUPPLY_A, "",
                 "a %d A slow-blow fuse (T%dA, 5 × 20 mm) in an inline holder, and %d AWG stranded wire, red and black: "
                 "see “Power” on page {running}" % (FUSE_A, FUSE_A, WIRE_AWG), None))
    for spec, uses in gp.other_fasteners(d["model"]).items():
        rows.append((gp.fraction(spec), len(uses), "only if you fix the pump to a board (step %s)" % numbers["board"],
                     None))
    tr = "".join('<tr><td style="width:0.55in;padding:1.2pt 5pt">%s</td><td style="padding:1.2pt 5pt"><b>%s</b><br><span class="muted small">%s</span></td>'
                 '<td class="q">%s</td></tr>' % (gp.table_picture(pic), E(t), E(w), q) for t, q, w, pic in rows)
    body = band("What you need · 2", "Hardware and supplies")
    body += '<table>%s</table>' % tr
    # the hub's gap to the two heads it passes over, as modelled. The gauge of the disc's step sets it a little
    # smaller, and guide_steps.py checks that it stays clear
    assert 0.3 <= -DISC_HUB - BUTTON_H < 0.6, "the words below say about half a millimetre"
    body += """<div class="box tip small" style="margin-top:5pt"><b>Button heads.</b> The crank disc's hub, the thick
middle round its hole for the shaft, turns about half a millimetre in front of the heads of the motor's top two
screws. A taller head, such as a socket cap screw's, would touch it.</div>
<div class="box small" style="margin-top:5pt"><b>Running it from a controller.</b> A microcontroller board with
a pressure sensor is to stop the motor at 20 kPa (not in this folder yet). Until then, switch it yourself, and keep
the outlet open: to the tank and a running engine, or to the open air.</div>"""
    return doc.page(body, "Hardware and supplies")


def tube_svg():
    """The tube at life size, seen from the side, as a cutting gauge."""
    w, h, wall = TUBE_CUT, float(TUBE_OD), (TUBE_OD - TUBE_ID) / 2
    s = ['<svg width="%gmm" height="%gmm" viewBox="0 0 %g %g" font-family="Avenir Next, Helvetica" font-size="2.8">'
         % (w + 48, h + 4, w + 48, h + 4)]
    s.append('<rect x="2" y="2" width="%g" height="%g" fill="#eef7fb" stroke="#3a4046" stroke-width="0.25"/>' % (w, h))
    for y in (2 + wall, 2 + h - wall):
        s.append('<line x1="2" y1="%g" x2="%g" y2="%g" stroke="#7d848a" stroke-width="0.15" stroke-dasharray="1 0.8"/>'
                 % (y, 2 + w, y))
    for x in (2, 2 + w):
        s.append('<line x1="%g" y1="0.5" x2="%g" y2="%g" stroke="#c2261c" stroke-width="0.25"/>' % (x, x, h + 3.5))
    s.append('<text x="%g" y="%g" font-weight="700">%g mm long</text>' % (w + 5, 2 + h / 2 - 3, w))
    s.append('<text x="%g" y="%g">the tube: one piece</text>' % (w + 5, 2 + h / 2 + 1))
    s.append('<text x="%g" y="%g" fill="#6b737b">%g outside, %g inside</text>' % (w + 5, 2 + h / 2 + 5, TUBE_OD, TUBE_ID))
    s.append('</svg>')
    return "".join(s)


def gauges(doc, d, numbers):
    screws, _ = gp.fastener_counts(d["model"])
    specs = sorted(screws, key=screw_key)
    # the drawing is only as tall as the longest screw and the two lines under it need
    screws_svg = gp.screws_svg(specs, lambda spec: "%d needed" % len(screws[spec]), washer=False,
                               height=6 + max(screw_key(spec)[1] for spec in specs) + 12)
    body = band("What you need · 3", "Life-size gauges")
    body += """<div class="box warn small" style="display:flex;gap:12pt;align-items:center">
<div style="flex:1"><b>Print this guide at 100 %% (“Actual size”, no “fit to page”).</b> This page, the valve
sheet's drawing in step %s and the rubber sheet's on page {rubber} are life-size. Then check: the ruler should measure exactly 100 mm. If it doesn't, they
are the wrong size.</div>
<div>%s</div></div>""" % (numbers["sheet"], gp.ruler_svg())
    body += ('<h3>Screws, drawn actual size</h3><p class="small muted">Lay a screw on its drawing to tell the '
             'lengths apart. They are measured under the head.</p>' + screws_svg)
    # the jig's picture, and what is engraved at its slot and how much tube it needs, as its own script gave them
    if not all(os.path.exists(os.path.join(gp.IMG, name)) for name in ("jig.png", "jig.json")):
        raise SystemExit("build/guide/jig.png or jig.json is missing: run jigs/scripts/build.sh, then guide_render.py jig")
    with open(os.path.join(gp.IMG, "jig.json")) as f:
        jig = json.load(f)
    assert jig["marked"] == "%d" % TUBE_CUT, ("build/guide/jig.json says the jig's slot is marked %r, and the guide cuts the "
                                              "tube %d mm long: run jigs/scripts/build.sh, then guide_render.py jig"
                                              % (jig["marked"], TUBE_CUT))
    body += ('<h3>The tube: cutting gauge</h3><p class="small muted">Lay the tube on its drawing with one end on one '
             'red line, mark it at the other red line, and cut.</p>'
             '<div style="display:flex;gap:12pt;align-items:center"><div>%s</div>'
             '<div class="box small" style="flex:1;display:flex;gap:8pt;align-items:center">'
             '<img src="%s" style="height:1.25in"><div><b>Or print the tube jig.</b> It holds the tube against a stop '
             'while a razor saw runs in the slot marked %s. A screw on a printed pad keeps the tube from turning (the '
             'arch is drawn cut open). It needs %d mm of tube or more. Its README is in <code>%s</code>, beside the '
             'pump\'s own folder. Not tried yet.</div></div></div>'
             % (tube_svg(), img("jig.png"), jig["marked"], jig["stock"], JIGS))
    body += """<div class="cols" style="margin-top:10pt">
<div class="box"><h3>Cutting the tube</h3><ul class="small">
<li>Anything from %d to %.1f mm long works: aim for %d. The cylinder head seals round the outside of the tube and
not on its end, so a little short does no harm. A longer tube may keep the head from coming down to its
screws.</li>
<li>To mark it right round, wrap a strip of paper with a straight edge round the tube at your mark, so that the
edge meets itself, and draw along it.</li>
<li>Saw gently with a fine blade, turning the tube as you go, with the cut just on the short side of the
line.</li>
<li>Stand the tube on end on a flat table. If it rocks or shows a gap, rub that end on abrasive paper laid flat
until it does not. Then scrape the sharp edge off the inside of both ends, so that it cannot cut the piston's
O-ring as the tube slides over it.</li>
<li>File the outside edge of one end to a small bevel. That end goes up, into the cylinder head, past the
O-ring there.</li></ul></div>
<div class="box" style="flex:0.85"><h3>Tools</h3><ul class="small">
<li>2 mm hex key, the ordinary L-shaped kind: it turns every M3 screw</li>
<li>A %s drill: its shank is the gauge in step %s (a second %s hex key will do)</li>
<li>Fine saw, flat file, abrasive paper (400 grit), a fine marker, and a deburring tool or a sharp knife</li>
<li>A drill, with a %s bit and one or two smaller ones to start with, for the bottle's cap</li>
<li>A %g mm spanner and needle-nose pliers, for the barbs</li>
<li>A soldering iron or two clip leads, for the motor</li>
<li>For a board: a 3/32 in drill (7/64 in for oak), a %s drill for the printed foot pads, and a screwdriver</li></ul></div></div>""" % (
        TUBE_MIN, TUBE_MAX, TUBE_CUT, GAUGE[0], numbers["gear_on"], GAUGE_MM, CAP_DRILL, BARB_HEX, PEG_DRILL)
    assert abs(GAUGE[1] - 2.0) < 0.05, "the tools list offers a second 2 mm hex key in place of the gauge"
    return doc.page(body, "Life-size gauges")


def filament_name(d, name):
    """A filament as the plate table names it: "Grey PETG", "Red PLA". Brass here is a colour, not a plastic
    with metal in it, so the table says so."""
    plastic = d["plastic"][name]
    if plastic in name:
        return name
    return "%s %s" % ("Brass-coloured" if name == "Brass" else name, plastic)


def settings_check(d):
    """The settings box on the printing page is words. Stop if the print project's own settings, part by
    part, no longer say the same."""
    made = {p["name"]: p["settings"] for p in d["engine"]["parts"]}

    def having(**settings):
        return {n for n, st in made.items() if all(st.get(k) == v for k, v in settings.items())}

    def any_of(key):
        return {n for n, st in made.items() if key in st}

    walled, stiff, sheets, barbs = {"frame", "base", "foot", "head", "head_cover", "tank_manifold", "fit_test"}, \
        {"frame", "base"}, {"valve_sheet", "tank_gasket"}, {"barb", "sensor_barb"}
    barb_tests = {"barb_cradle", "barb_flat", "barb_45"}
    for words, got, want in (
            ("five walls and six top and bottom layers",
             having(wall_loops="5", top_shell_layers="6", bottom_shell_layers="6"), walled),
            ("five walls or four walls (piston)",
             any_of("wall_loops") | any_of("top_shell_layers") | any_of("bottom_shell_layers"), walled | {"piston"}),
            ("40% infill", having(sparse_infill_density="40%"), stiff),
            ("25% infill (piston)", having(sparse_infill_density="25%"), {"piston"}),
            ("solid", having(sparse_infill_density="100%"),
             {"crank_disc", "conrod", "pin_washer", "tank_manifold", "tank_nut", "foot_pad"} | barbs | barb_tests | sheets),
            ("solid, 40% or 25% infill", any_of("sparse_infill_density"),
             having(sparse_infill_density="100%") | stiff | {"piston"}),
            ("0.12 mm layers", having(layer_height="0.12"), {"piston"} | barbs | barb_tests),
            ("0.2 mm layers, the first too", having(layer_height="0.2", initial_layer_print_height="0.2"), sheets),
            ("0.12 or 0.2 mm layers", any_of("layer_height"), {"piston"} | barbs | barb_tests | sheets),
            ("tree support under the barbs", having(enable_support="1", support_type="tree(auto)"), barbs),
            ("no support but under the barbs", any_of("enable_support"), barbs)):
        assert got == want, "the printing page's boxes say %r for %s, the print project for %s" % (
            words, sorted(want), sorted(got))
    first = {"wall_loops": "3", "sparse_infill_density": "15%", "brim_type": "no_brim"}
    assert d["engine"]["defaults"] == first, "the settings box's first line says %s, the print project %s" % (
        first, d["engine"]["defaults"])


def printing_page(doc, d):
    settings_check(d)
    pl = d["engine_plates"]
    made = {p["name"]: p for p in d["engine"]["parts"]}
    rows, captions = [], []
    for p in pl["plates"]:
        names = [n for n in p["parts"] if not re.match(r"\(\d+\)$", n)]
        tally = {}
        for n in names:
            tally[name_of(d, n)] = tally.get(name_of(d, n), 0) + 1
        what = ", ".join("%s%s" % ("%d × " % k if k > 1 else "", t[0].lower() + t[1:]) for t, k in tally.items())
        fils = sorted({made[n]["filament"] for n in names}, key=lambda f: -sum(1 for n in names if made[n]["filament"] == f))
        support = sorted({made[n]["support"] for n in names if made[n].get("support")})
        captions.append(filament_name(d, fils[0]))
        rows.append('<tr><td class="q">%d</td><td class="nw">%s<b>%s</b>%s</td><td class="small">%s</td><td class="q">%s</td>'
                    '<td class="q">%d g</td></tr>'
                    % (p["n"], swatch(d["swatch"][fils[0]]), E(filament_name(d, fils[0])),
                       "".join(' <span class="muted small">+ %s support</span>' % E(s.replace("Clear ", "")) for s in support),
                       E(what[0].upper() + what[1:]), p["time"], p["g"]))
    t = pl["total"]
    rows.append('<tr><td></td><td><b>All %d plates</b></td><td class="small muted">Times are cut to the whole minute '
                'and weights rounded, so the rows do not add up exactly</td><td class="q">%s</td><td class="q">%d g</td></tr>'
                % (t["plates"], t["time"], t["g"]))
    barbs = next(p["n"] for p in pl["plates"] if "barb" in p["parts"])
    # the valve sheet: how thick its layers are, and how many of them it is
    layer = float(made["valve_sheet"]["settings"]["layer_height"])
    layers = round(float(VALVE_T) / layer)
    assert abs(layers * layer - float(VALVE_T)) < 0.01, "the valve sheet is not a whole number of %g mm layers" % layer
    body = band("Before you build · 1", "Printing the parts")
    body += """<p>The folders this guide names are in the pump's own folder (all but <code>%s</code>, page
{gauges}): the guide is in its <code>docs/</code>. Open <code>%s</code> in Bambu Studio. Every part is already on a plate, one filament to a plate
(two for the barbs), with all the settings below. Choose your own filament for each colour, then slice and print
one plate at a time. <b>Print plate %d first</b>: it is the fit test (next page). Every STL in <code>stl/</code> is
already lying on the face it prints on, for any other slicer.</p>
<table><tr><th class="q">#</th><th>Filament</th><th>Parts</th><th class="q">Time</th><th class="q">Plastic</th></tr>%s</table>
<p class="small muted" style="margin-top:4pt">Times and weights are Bambu Studio's estimates for an A1 with the
0.4 mm nozzle. The plate the project calls Brass is brass-coloured PLA.</p>
<div class="cols" style="margin-top:8pt;align-items:flex-start">
<div class="box"><h3>Settings</h3><ul class="small">
<li>0.20 mm layers, three walls, 15 %% infill, no brim, except as below. The table gives each plate's
plastic.</li>
<li><b>Five walls and six top and bottom layers</b> for the cylinder head, the head cover and the tank manifold,
so that they hold air; the cylinder foot and the fit test print the same way. The <b>frame and base</b> use the
same shells with <b>40 %% infill</b>, so the frame stays stiff under load.</li>
<li><b>Solid (100 %% infill)</b> for the crank disc, connecting rod, pin washers, barbs (and barb test prints),
tank manifold, tank nut, and foot pads. The <b>piston</b> prints with 4 walls and 25 %% infill to keep it light.</li>
<li><b>0.12 mm layers</b> for the piston and the barbs.</li>
<li>The <b>valve sheet</b> and the tank gasket: solid, in %g mm layers, the first layer too. The sheet is %d
layers, %g mm. No TPU yet? Cut them from rubber (page {rubber}).</li></ul></div>
<div class="box"><h3>Supports</h3><ul class="small">
<li>None, except under the four barbs, which print on their sides: tree support, which leaves their bores
clear.</li>
<li>The barbs' support has PETG top layers: PETG bonds poorly to PLA, so it should break away. That needs both
filaments loaded, so the barbs have plate %d to themselves.</li>
<li>With one filament only, change the barbs' own settings (beside Process, switch Global to Objects, pick the
barbs): Support/raft interface to the barbs' filament, Top Z distance 0.2 mm, Top interface spacing 0.5 mm,
Support/object xy distance 0.35 mm. Not tried.</li>
</ul></div></div>
%s
""" % (JIGS, PROJECT, fit_plate(d), "".join(rows), layer, layers, float(VALVE_T), barbs,
       gp.plates_strip(os.path.join(MODEL, "print", "air-compressor-A1.svg"), captions))
    return doc.page(body, "Printing the parts")


def fit_rows():
    return [
        ("tube", "The tube, pushed into the big round socket, with a greased %s O-ring in the socket's groove" % HEAD_RING,
         "Go in with a firm push, and not pull out without one",
         "Loose: the O-ring is not squeezed enough. Try one %g mm thick (%s); it may be too tight. Too tight to push "
         "in by hand: try one %g mm thick (%s); %s. Neither has been tried"
         % (RING_THICK, ring(HEAD_RING, RING_THICK), RING_THIN, ring(HEAD_RING, RING_THIN), UNSQUEEZED)),
        ("motor", "The motor's shaft in the smaller, D-shaped hole on the tab", "Slide in without forcing, and not "
         "turn in the hole",
         "Too tight to slide in: make <code>shaft_bore_d</code> (the round part, %g mm) and <code>shaft_key</code> "
         "(across the flat, %g mm) 0.05 larger. It turns in the hole: make <code>shaft_key</code> 0.05 smaller"
         % (float(SHAFT_BORE), float(SHAFT_KEY))),
        ("bearing_big", "A 623 bearing in the larger hole on the tab", "Press in with firm thumb pressure, and stay in",
         "Too hard to press in: make <code>bearing_fit</code> 0.05 larger. Loose: 0.05 smaller. The rod's two pockets "
         "are this size"),
    ]


def fit_page(doc, d, numbers):
    # how far the motor's screws reach into the motor: their length, less what they pass through to its face
    reach = float(size(MOTOR_SCREWS).split(" × ")[1]) - (Y_MOTOR - Y_FRAME[0])
    rows = "".join('<tr><td style="width:0.65in"><img src="%s"></td><td>%s</td><td>%s</td><td class="small">%s</td></tr>'
                   % (part_img(p), E(a), E(b), c) for p, a, b, c in fit_rows())
    body = band("Before you build · 2", "The fit test")
    body += """<div class="cols" style="align-items:center;margin-bottom:6pt">
<div style="flex:0 0 1.5in"><img src="%s" style="width:100%%;max-height:1.4in;object-fit:contain"></div>
<div><p>Plate %d is one small clear block. It carries the three fits that decide whether the pump works: the tube
in the cylinder head, the crank disc on the motor's shaft, and a bearing in the rod. Print it, try the three fits,
and only then print the rest.</p>
<p class="small">The project prints it in the cylinder head's clear PETG. The crank disc and the rod are PLA, which may come
out a little different: to be sure of the shaft and the bearing, print the block once more in that PLA. Whether
the difference matters has not been tried.</p></div></div>
<table class="jobs"><tr><th></th><th>Try</th><th>It should</th><th>If it does not</th></tr>%s</table>
<div class="cols" style="margin-top:10pt">
<div class="box"><h3>If a size needs changing</h3><p class="small">Do not edit the scripts. Write the new size into
a file called <code>fits.json</code> in the model's folder, for example
<code>{"tube_socket_d": 30.3, "shaft_bore_d": 6.2}</code>, and run <code>scripts/build.sh</code>. It makes every
part and the print project again with your sizes, and stops if a name is wrong. That needs SolidCraft's
command-line tool. Without it, the bearing's pocket, or the round part of the shaft's hole, can be eased with a
small round file, and the flat with a flat needle file. A hole that is too large cannot be mended by hand.</p></div>
<div class="box tip"><h3>One fit the test cannot show</h3><p class="small">The piston in the tube. When both are
ready, put the O-ring on the piston, grease it, and slide the piston through the tube by hand. It should move
smoothly with a light, even drag. If it is hard to move, the O-ring is squeezed too much: see page {reference}. Then
take the O-ring off again: it goes on in step %s.</p></div>
</div>
<h3 style="margin-top:14pt">Getting the parts ready</h3>
<div class="cols">
<div><ul class="small">
<li><b>The barbs.</b> Break the support off all four, and look through each one: its bore must be clear from
end to end.</li>
<li><b>The valve sheet.</b> Each tongue must be cut free on three sides and bend easily. Cut any threads of
plastic left across the slits with a sharp knife.</li>
<li><b>The tube.</b> Cut it and smooth its ends (page {gauges}).</li></ul></div>
<div><ul class="small">
<li><b>Screw holes.</b> The screws cut their own threads in the plastic: an %s in the %s holes under the
frame's ledge (the thick strip along its bottom), an %s in the %s holes in the back of the cylinder foot, the %s in
the back of the cylinder head and the one inside the piston, and an %s in the %s holes in the top of the cylinder
head. It is easier to run the screw into each hole once now, with the part in your hand, than to cut the thread
while holding the pump together. Turn it in until it stops, without forcing it, and take it out again. An M3 tap
does the same job.</li>
<li><b>The motor.</b> Try an %s in one of the %s holes in its face by hand. It must go in %g mm or more:
that is how far the screws reach through the frame. If the holes are shallower, file the ends of the %s screws
shorter by the difference.</li></ul></div>
</div>""" % (part_img("fit_test"), fit_plate(d), rows, numbers["tube"],
             size(BASE_SCREWS), NUMBER[len(BASE_SCREWS)], size(FOOT_SCREWS), NUMBER[len(FOOT_SCREWS)],
             NUMBER[len(HEAD_SCREWS)], size(COVER_SCREW_BODIES), NUMBER[len(COVER_SCREW_BODIES)],
             size(MOTOR_SCREWS), NUMBER[len(MOTOR_SCREWS)], reach, NUMBER[len(MOTOR_SCREWS)])
    assert size(FOOT_SCREWS) == size(HEAD_SCREWS) == size(WRIST_PIN), "the words above give these three one size"
    return doc.page(body, "The fit test")


def sheet_svg():
    """The valve sheet at life size, seen from above by someone at the front of the pump: the frame's
    side at the top, the front at the bottom. From layout.py's numbers, as cylinder.py cuts it."""
    w, h = 2 * BLOCK_X, BLOCK_Y[0] - BLOCK_Y[1]
    left, top = 12.5, 4.6       # room each side for a word, and no more: the drawing must fit the step's column

    def at(x, y):       # the model's (x, y), in mm, to the drawing's
        return left + BLOCK_X + x, top + (BLOCK_Y[0] - y)

    out = ['<svg width="%gmm" height="%gmm" viewBox="0 0 %g %g" font-family="Avenir Next, Helvetica" font-size="2.6">'
           % (w + 2 * left, h + 2 * top, w + 2 * left, h + 2 * top)]
    out.append('<rect x="%g" y="%g" width="%g" height="%g" rx="3" fill="#4a4e54" stroke="#24282d" stroke-width="0.25"/>'
               % (left, top, w, h))
    for x, y in COVER_SCREWS:
        out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fff" stroke="#24282d" stroke-width="0.2"/>'
                   % (at(x, y) + (float(CLR) / 2,)))
    half, root, tip = TONGUE
    for xc in (-PORT_X, PORT_X):
        a, b, yr, yt, c = xc - half, xc + half, YC + root, YC + tip, SLIT
        cut = [(a - c, yr), (a - c, yt + c), (b + c, yt + c), (b + c, yr), (b, yr), (b, yt), (a, yt), (a, yr)]
        out.append('<polygon points="%s" fill="#fff"/>' % " ".join("%.2f,%.2f" % at(x, y) for x, y in cut))
        x0, y0 = at(xc - PORT[0], YC + PORT[1])
        out.append('<rect x="%.2f" y="%.2f" width="%g" height="%g" rx="1.5" fill="none" stroke="#c9ced3" stroke-width="0.2" '
                   'stroke-dasharray="0.8 0.6"/>' % (x0, y0, 2 * PORT[0], 2 * PORT[1]))
        # the port in the head (inlet) or the cover (outlet) that this tongue lies over
        out.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="#c9ced3" font-size="2">hole</text>'
                   % (x0 + PORT[0], y0 + PORT[1] + 0.7))
        x, y = at(xc, yr - 2.6)
        out.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="#fff" font-weight="700" font-size="2.3">root</text>'
                   % (x, y))
    x, y = at(0, BLOCK_Y[0])
    out.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-weight="700">the frame is on this side</text>' % (x, y - 1.8))
    x, y = at(0, BLOCK_Y[1])
    out.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-weight="700">front of the pump</text>' % (x, y + 3.6))
    x, y = at(-BLOCK_X, YC)
    out.append('<text x="%.2f" y="%.2f" text-anchor="end" fill="#6b737b">inlet</text>' % (x - 1.5, y + 1))
    x, y = at(BLOCK_X, YC)
    out.append('<text x="%.2f" y="%.2f" fill="#6b737b">outlet</text>' % (x + 1.5, y + 1))
    out.append('</svg>')
    return "".join(out)


# --- the valve sheet and the tank gasket cut by hand from rubber, until TPU can be printed ------------------

GASKET_D = PUCK_D - 2.0         # the tank gasket, as tank.py makes it
STOP_HOLE = 1.5                 # a punched hole at each end of a tongue's cut: a cut that ends in a hole tears on less
RUBBER_T = (1.0, 1.6)           # the rubber sheets the guide names, mm: 1 mm (or 1/32 in), and 1/16 in to try next
COVER_SCREW_LEN = 16.0          # the head cover's screws
COVER_SCREW_SEAT = COVER_T - 6.0  # how far below the cover's top their heads sit, as cylinder.py cuts the recesses
# the thickest sheet must leave the cover's screws twice their width of thread in the head
assert COVER_SCREW_LEN - (COVER_T - COVER_SCREW_SEAT) - max(RUBBER_T) >= 6.0, "a 1/16 in rubber sheet is too thick"


def rubber_svg():
    """The valve sheet twice (one to spare) and the tank gasket, at life size, as lines to cut along. Seen from
    above, as in step 12: the frame's side at the top. Each tongue's cut runs down the middle of the printed sheet's
    slit, and ends at a small round hole, to punch if you can. From layout.py's and tank.py's numbers."""
    w, h, gap = 2 * BLOCK_X, BLOCK_Y[0] - BLOCK_Y[1], 14.0
    top = 7.0
    gx = 2 * (w + gap) + GASKET_D / 2 + 2.0          # the gasket's centre
    width, height = gx + GASKET_D / 2 + 2.0, top + h + 9.0
    out = ['<svg width="%gmm" height="%gmm" viewBox="0 0 %g %g" font-family="Avenir Next, Helvetica" font-size="2.6">'
           % (width, height, width, height)]
    ink, red, faint = "#24282d", "#c2261c", "#aeb4ba"
    for k, title in enumerate(("Valve sheet", "Valve sheet (spare)")):
        left = 2.0 + k * (w + gap)

        def at(x, y):
            return left + BLOCK_X + x, top + (BLOCK_Y[0] - y)

        out.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-weight="700">%s</text>'
                   % (left + w / 2, top - 3.4, title))
        out.append('<rect x="%g" y="%g" width="%g" height="%g" rx="3" fill="none" stroke="%s" stroke-width="0.25"/>'
                   % (left, top, w, h, ink))
        for x, y in COVER_SCREWS:
            cx, cy = at(x, y)
            out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="%s" stroke-width="0.2"/>'
                       '<path d="M%.2f %.2fh2M%.2f %.2fv2" stroke="%s" stroke-width="0.12"/>'
                       % (cx, cy, float(CLR) / 2, ink, cx - 1, cy, cx, cy - 1, ink))
        half, root, tip = TONGUE
        for xc in (-PORT_X, PORT_X):
            a, b, yr, yt = xc - half - SLIT / 2, xc + half + SLIT / 2, YC + root, YC + tip + SLIT / 2
            x0, y0 = at(xc - PORT[0], YC + PORT[1])
            out.append('<rect x="%.2f" y="%.2f" width="%g" height="%g" rx="1.5" fill="none" stroke="%s" '
                       'stroke-width="0.15" stroke-dasharray="0.8 0.6"/>' % (x0, y0, 2 * PORT[0], 2 * PORT[1], faint))
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="0.3"/>'
                       % (" ".join("%.2f,%.2f" % at(x, y) for x, y in ((a, yr), (a, yt), (b, yt), (b, yr))), red))
            for x in (a, b):
                out.append('<circle cx="%.2f" cy="%.2f" r="%g" fill="none" stroke="%s" stroke-width="0.15"/>'
                           % (at(x, yr) + (STOP_HOLE / 2, red)))
            x, y = at(xc, yr)
            out.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="%s" font-size="2">root</text>'
                       % (x, y - 1.2, ink))
            x, y = at(xc, YC + PORT[1] + 1.2)
            out.append('<text x="%.2f" y="%.2f" text-anchor="middle" fill="%s" font-size="2">%s</text>'
                       % (x, y - 2.6, faint, "inlet" if xc < 0 else "outlet"))
        x, y = at(0, BLOCK_Y[1])
        out.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-size="2.2" fill="#6b737b">front of the pump</text>'
                   % (x, y + 3.2))
    cy = top + h / 2
    out.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-weight="700">Tank gasket</text>' % (gx, top - 3.4))
    out.append('<circle cx="%.2f" cy="%.2f" r="%g" fill="none" stroke="%s" stroke-width="0.25"/>'
               % (gx, cy, GASKET_D / 2, ink))
    out.append('<circle cx="%.2f" cy="%.2f" r="%g" fill="none" stroke="%s" stroke-width="0.25"/>'
               % (gx, cy, CAP_HOLE / 2, ink))
    out.append('</svg>')
    return "".join(out)


def rubber_page(doc, d, numbers):
    t1, t2 = RUBBER_T
    spec = {f["spec"] for f in d["model"]["fasteners"] if f["use"] == "cover to head"}
    assert spec == {"M3 x %g" % COVER_SCREW_LEN}, "the head cover's screws are %s now: is a rubber sheet still thin enough?" % spec
    body = band("No TPU yet?", "A valve sheet cut from rubber")
    body += """<p>Until you can print TPU, cut the valve sheet and the tank gasket from a sheet of rubber, and stick
four small rubber bumpers under the base in place of the printed foot pads. Nothing printed changes: the rubber
lies where the printed sheet would, and with a sheet up to %g mm thick the head cover's screws still reach well
into the cylinder head. Later, print the sheet in TPU and try it in place of the rubber.</p>
<div class="cols" style="align-items:flex-start">
<div class="box"><h3>What to buy</h3><ul class="small">
<li><b>Solid rubber sheet, about 60 Shore A</b> (sellers say 60A, or medium soft). EPDM is a usual rubber for
flap valves; neoprene, nitrile or natural rubber will do too.</li>
<li><b>%g mm, or 1/32 in, thick.</b> By sums with typical figures for rubber that hard, a %g mm sheet bends about
as easily as the printed one, and 1/32 in more easily (not measured). A 1/16 in (%g mm) sheet is stiffer: try it
next if the pump gives little air.</li>
<li>Not foam or sponge rubber, not a sheet with a sticky back or a cloth layer inside, not cork or fibre gasket
sheet, and not silicone: sellers' figures give it the least resistance to tearing once it is cut.</li></ul></div>
<div class="box"><h3>Cutting it</h3><ol class="small">
<li>Print this page at 100 %% and check the ruler: it must measure 100 mm.</li>
<li>Cut out a drawing a little outside its outline, and stick it to the rubber with a glue stick or tape.</li>
<li>If you have a leather punch with a tube this small, punch the small circles at the ends of each red U first: a
cut that ends in a hole is less likely to tear on.</li>
<li>Cut each U through the paper with a new razor blade or craft knife, on a board, against a steel rule: each
side in one firm stroke, into the corners.</li>
<li>Cut round the outline with scissors. Punch the four holes (3 mm or 1/8 in), or cut a small cross for each.</li>
<li>Peel the paper off. Each tongue must lift freely along its three cut sides: cut again where it holds. No
grease on it.</li>
<li>Lay it on as in step %s, the roots toward the front. Either face may be up.</li></ol></div>
</div>
<div style="display:flex;gap:10pt;align-items:center;margin-top:8pt">%s<div class="small muted">The tank gasket
has a %g mm hole: cut it with the knife's point, or punch it.</div></div>
<div style="margin-top:8pt">%s</div>
<div class="cols" style="margin-top:10pt;align-items:flex-start">
<div class="box small"><b>The foot pads.</b> Stick four rubber bumpers, about 12 mm across, under the base near its
corners. Their pegs' holes stay empty.</div>
<div class="box tip small"><b>Later, in TPU.</b> Print the valve sheet and the tank gasket (page {plates}) and put
the printed sheet in place of the rubber one. To tell which works better, run the same engine from each, the
supply set the same, and see which runs faster.</div></div>
""" % (t2, t1, t1, t2, numbers["sheet"], gp.ruler_svg(), CAP_HOLE, rubber_svg())
    return doc.page(body, "A valve sheet cut from rubber")


# What a step's block holds beyond its words in guide_steps.py: a drawing, as one more item of its list
DRAWINGS = {"sheet": lambda: "From above, at its true size:<br>" + sheet_svg()}


def with_drawings(steps):
    return [dict(step, text=step["text"] + [DRAWINGS[step["id"]]()]) if step["id"] in DRAWINGS else step for step in steps]


PHASES = [("The frame", "base"), ("On the bench: what turns and slides", "rod"), ("Onto the frame", "gear_on"),
          ("The cylinder head and its valves", "head"), ("The tank's fitting", "tank")]


def map_page(doc, numbers):
    cells = []
    first = {sid: t for t, sid in PHASES}
    for step in STEPS:
        if step["id"] in first:
            cells.append('<div class="phase">%s</div>' % E(first[step["id"]]))
        cells.append('<div class="m"><span class="n">%s</span><div class="pic"><img src="%s"></div><div class="t">%s'
                     '</div></div>' % (numbers[step["id"]], img("steps/%s.png" % step["id"]), E(step["title"])))
    body = band("Assembly", "The build at a glance")
    body += ('<p class="small muted">The frame and the motor first. Then, on the bench, everything that turns and '
             'slides, which goes onto the motor\'s shaft in one piece. Then the cylinder foot, the tube, the cylinder '
             'head and the valves. The tank\'s fitting is last.</p>')
    body += '<div class="map">%s</div>' % "".join(cells)
    return doc.page(body, "The build at a glance")


def label(src, d):
    """The name on a part's chip in a step."""
    title = name_of(d, src)
    for word, short in (("623ZZ", "623ZZ bearing"), ("Cylinder tube", "Tube")):
        if word in title:
            return short
    return title


CHECKS = {
    "rod": "Each bearing is level with the rod on both sides.",
    "piston": "The rod swings freely in the piston.",
    "pin": "The rod swings freely on the pin.",
    "gear_on": "Hold the piston up and turn the disc once round by hand: it must not touch the heads of the motor's "
               "screws behind it.",
    "tube": "Turned by hand, the disc moves the piston all the way up and down.",
    "head": "The top of the cylinder head is level with the top of the frame.",
    "head_cover": "The head cover's edges are level with the cylinder head's all round.",
    "turn": "The disc turns freely, and the set screw is tight.",
}

# --- how the pump, the bottle and an engine are joined ---------------------------------------------------

AIR = 101.3                     # the air's pressure in the room, kPa
ENGINE_FLOW = 0.2               # litres of air a second the collection's engines are made for (their own documents)


def puff(litres):
    """How much one turn's air lifts the pressure in a bottle of this size, in kPa, if none is taken out
    meanwhile: from the gentlest case (the air keeps its temperature) to the sharpest (it has no time to cool)."""
    gentle = AIR * SWEPT / (litres * 1000.0)
    return gentle, 1.4 * gentle


def connections_svg(standalone=False):
    """The pump from its left side, drawn from the model's own sizes, with its supply, the bottle and an
    engine: what joins to what. The bottle and the engine are not to scale. standalone=True gives a file
    of its own, for the README."""
    s, x0, ground = 0.27, 66.0, 50.0            # millimetres on the page for one of the pump's; where y = 0 and z = 0 are

    def X(y):
        return x0 - y * s                       # the pump's front is to the right

    def Z(z):
        return ground - z * s

    def box(y0, y1, z0, z1, fill, stroke="#3a4046", more=""):
        return ('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="0.2" %s/>'
                % (min(X(y0), X(y1)), min(Z(z0), Z(z1)), abs(X(y0) - X(y1)), abs(Z(z0) - Z(z1)), fill, stroke, more))

    blue, pale, ink, hose = "#2f7fd0", "#eaf3fc", "#23272b", "#77858f"
    c = COLOURS
    gear_z = ZA - MOTOR_OFFSET
    crown = wrist_z() + PIN_DOWN
    barb_top = COVER[1] + 4.0 + BARB_RIDGES[-1][0]
    out = []
    # the pump
    out.append(box(BASE[0][1], BASE[1][1], 0.0, ZB, c["iron"]))
    out.append(box(Y_MOTOR + GEAR_L, Y_MOTOR + GEAR_L + BODY_L, gear_z - BODY_D / 2, gear_z + BODY_D / 2, c["motor"], more='rx="0.6"'))
    out.append(box(Y_MOTOR, Y_MOTOR + GEAR_L, gear_z - GEAR_D / 2, gear_z + GEAR_D / 2, c["motor"]))
    out.append(box(Y_FRAME[0], Y_FRAME[1], ZB, HEAD[1], c["iron"]))
    out.append(box(DISC_FRONT, DISC_RIM, ZA - DISC_D / 2, ZA + DISC_D / 2, c["red"], more='rx="0.5"'))
    out.append(box(YC - TUBE_OD / 2, YC + TUBE_OD / 2, Z_TUBE[0], Z_TUBE[1], c["glass"], "#7fa8bd"))
    out.append(box(YC - float(PISTON_D) / 2, YC + float(PISTON_D) / 2, crown - PISTON_LEN, crown, c["steel"], "#8b9399"))
    out.append(box(YC - float(ROD_T) / 2, YC + float(ROD_T) / 2, ZA, wrist_z(), c["steel"], "#8b9399"))
    for z0, z1 in (FOOT, HEAD, COVER):
        out.append(box(BLOCK_Y[0], BLOCK_Y[1], z0, z1, c["clear"], "#7fa8bd"))
    out.append(box(YC - BARB_HEX / 2, YC + BARB_HEX / 2, COVER[1], COVER[1] + 4.0, c["brass"], "#8a6f17"))
    out.append(box(YC - 3.0, YC + 3.0, COVER[1] + 4.0, barb_top, c["brass"], "#8a6f17"))
    pump_x, pump_top = X(YC), Z(barb_top)
    motor_x = X(Y_MOTOR + GEAR_L + BODY_L)
    wire = (Z(gear_z + 6.0), Z(gear_z - 6.0))
    # the supply, a switch in one wire
    out.append('<rect x="3" y="%.2f" width="27" height="13" rx="1.5" fill="%s" stroke="%s" stroke-width="0.35"/>'
               % (wire[0] - 4.5, pale, blue))
    out.append('<text x="16.5" y="%.2f" text-anchor="middle" font-weight="700">12 V supply</text>' % (wire[0] + 1.4))
    out.append('<text x="16.5" y="%.2f" text-anchor="middle" font-size="2.6" fill="#4d555c">2 A or more</text>' % (wire[0] + 5.4))
    out.append('<path d="M30 %.2f H35.5 M40.5 %.2f H%.2f M30 %.2f H%.2f" stroke="%s" stroke-width="0.45" fill="none"/>'
               % (wire[0], wire[0], motor_x, wire[1], motor_x, ink))
    out.append('<path d="M35.5 %.2f L40.2 %.2f" stroke="%s" stroke-width="0.45"/>' % (wire[0], wire[0] - 2.3, ink))
    out.append("".join('<circle cx="%g" cy="%.2f" r="0.6" fill="%s"/>' % (x, wire[0], ink) for x in (35.5, 40.5)))
    out.append('<text x="38" y="%.2f" text-anchor="middle" font-size="2.6" fill="#4d555c">switch</text>' % (wire[0] - 3.6))
    # the bottle, with the fitting through its cap: the small sensor barb and the two hose barbs
    bx = 114.0
    out.append('<path d="M%g 50 V27 Q%g 22.5 %g 21 V17.4 H%g V21 Q%g 22.5 %g 27 V50 Z" fill="%s" stroke="%s" '
               'stroke-width="0.35"/>' % (bx - 9, bx - 9, bx - 2.6, bx + 2.6, bx + 9, bx + 9, pale, blue))
    out.append('<rect x="%g" y="15.6" width="8" height="3.6" rx="0.5" fill="%s" stroke="%s" stroke-width="0.35"/>' % (bx - 4, pale, blue))
    out.append('<rect x="%g" y="12.6" width="10" height="3" rx="0.4" fill="%s" stroke="#7fa8bd" stroke-width="0.2"/>' % (bx - 5, c["clear"]))
    barbs = {"sensor": bx - 3.4, "in": bx, "out": bx + 3.4}
    for name, x in barbs.items():
        w, h = (0.9, 2.6) if name == "sensor" else (1.6, 4.4)
        out.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="#8a6f17" stroke-width="0.2"/>'
                   % (x - w / 2, 12.6 - h, w, h, c["brass"]))
    # the sensor barb's short tube, folded over
    out.append('<path d="M%.2f 10.4 V7.9 Q%.2f 6.5 %.2f 7.2 L%.2f 9.2" stroke="%s" stroke-width="0.9" fill="none" '
               'stroke-linecap="round"/>' % (barbs["sensor"], barbs["sensor"], barbs["sensor"] - 1.3, barbs["sensor"] - 1.7, hose))
    # an engine
    ex = 150.0
    out.append('<rect x="%g" y="47" width="34" height="3" fill="%s" stroke="%s" stroke-width="0.35"/>' % (ex, pale, blue))
    out.append('<rect x="%g" y="38.5" width="13" height="8.5" fill="%s" stroke="%s" stroke-width="0.35"/>' % (ex + 3, pale, blue))
    out.append('<rect x="%g" y="34" width="9" height="4.5" fill="%s" stroke="%s" stroke-width="0.35"/>' % (ex + 5, pale, blue))
    engine_x = ex + 9.5
    out.append('<rect x="%.2f" y="29.6" width="1.6" height="4.4" fill="%s" stroke="%s" stroke-width="0.3"/>' % (engine_x - 0.8, pale, blue))
    out.append('<path d="M%g 47 L%g 37.5 L%g 47 Z" fill="%s" stroke="%s" stroke-width="0.35"/>' % (ex + 21, ex + 25, ex + 29, pale, blue))
    out.append('<circle cx="%g" cy="37.5" r="9" fill="none" stroke="%s" stroke-width="1.1"/>' % (ex + 25, blue))
    out.append('<path d="M%g 28.5 V46.5 M%g 37.5 H%g" stroke="%s" stroke-width="0.4"/>' % (ex + 25, ex + 16, ex + 34, blue))
    out.append('<circle cx="%g" cy="37.5" r="1.4" fill="%s" stroke="%s" stroke-width="0.35"/>' % (ex + 25, pale, blue))
    out.append('<path d="M%g 42.5 L%g 40.5" stroke="%s" stroke-width="0.6"/>' % (ex + 16, ex + 22, blue))
    # the two hoses, each with an arrow the way the air goes
    def run(p0, p1, p2, p3):
        mid = [(p0[k] + 3 * p1[k] + 3 * p2[k] + p3[k]) / 8.0 for k in (0, 1)]
        way = [0.75 * (p1[k] - p0[k]) + 1.5 * (p2[k] - p1[k]) + 0.75 * (p3[k] - p2[k]) for k in (0, 1)]
        turn = math.degrees(math.atan2(way[1], way[0]))
        return ('<path d="M%.2f %.2f C%.2f %.2f %.2f %.2f %.2f %.2f" stroke="%s" stroke-width="1.5" fill="none" '
                'stroke-linecap="round"/><path d="M-2 -1.9 L2.2 0 L-2 1.9 Z" fill="%s" transform="translate(%.2f %.2f) '
                'rotate(%.1f)"/>' % (p0 + p1 + p2 + p3 + (hose, hose, mid[0], mid[1], turn)))
    out.append(run((pump_x, pump_top + 2.5), (pump_x, 0.0), (barbs["in"], 0.0), (barbs["in"], 9.6)))
    out.append(run((barbs["out"], 9.6), (barbs["out"], 0.5), (engine_x, 4.0), (engine_x, 31.0)))
    # air into the pump, through the hole in the head cover's top (drawn beside the barb: from this side the
    # two are in line)
    ax, top = X(YC) + 3.8, Z(COVER[1])
    out.append('<path d="M%.2f %.2f V%.2f" stroke="%s" stroke-width="0.45"/><path d="M%.2f %.2f l-1.1 -2.2 h2.2 Z" fill="%s"/>'
               % (ax, top - 4.2, top - 2.0, ink, ax, top - 0.3, ink))
    out.append('<text x="%.2f" y="%.2f" font-size="2.6" fill="#4d555c">air in</text>' % (ax + 1.8, top - 1.5))
    # the names
    out.append('<text x="%.2f" y="54.6" text-anchor="middle"><tspan font-weight="700">the pump</tspan>'
               '<tspan font-size="2.6" fill="#4d555c">, from its left side</tspan></text>' % (0.5 * (X(BASE[0][1]) + X(BASE[1][1]))))
    out.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-size="2.6" fill="#4d555c">motor</text>'
               % (X(Y_MOTOR + GEAR_L + BODY_L / 2), Z(gear_z + GEAR_D / 2) - 1.2))
    out.append('<text x="%g" y="54.6" text-anchor="middle" font-weight="700">soda bottle: the tank</text>' % bx)
    out.append('<text x="%g" y="54.6" text-anchor="middle" font-weight="700">an engine</text>' % (ex + 17))
    out.append('<text x="95" y="7.4" text-anchor="middle" font-size="2.6" fill="#4d555c">hose</text>')
    out.append('<text x="140" y="11.2" text-anchor="middle" font-size="2.6" fill="#4d555c">hose</text>')
    out.append('<text font-size="2.6" fill="#4d555c" text-anchor="end"><tspan x="%.2f" y="17.2">sensor barb, closed</tspan>'
               '<tspan x="%.2f" y="20.5">with a folded tube</tspan></text>' % (bx - 10.5, bx - 10.5))
    out.append('<path d="M%.2f 14.4 L%.2f 10.6" stroke="#4d555c" stroke-width="0.25"/>' % (bx - 10.2, barbs["sensor"] - 1.6))
    out.append('<text font-size="2.6" fill="#4d555c" text-anchor="end"><tspan x="%.2f" y="29.3">the engine&#8217;s</tspan>'
               '<tspan x="%.2f" y="32.6">hose barb</tspan></text>' % (engine_x - 2.2, engine_x - 2.2))
    head = ('<svg xmlns="http://www.w3.org/2000/svg" width="930" height="282" viewBox="0 0 186 56.4" ' if standalone
            else '<svg width="185mm" height="56.1mm" viewBox="0 0 186 56.4" style="max-width:100%" ')
    back = '<rect width="186" height="56.4" fill="#ffffff"/>' if standalone else ""
    return (head + 'font-family="Avenir Next, Helvetica, Arial, sans-serif" font-size="3" fill="%s">' % ink + back
            + "".join(out) + "</svg>")


def connect():
    """Under the last step: what joins to what."""
    return """<div class="half" style="padding-top:8pt">
<h2 style="margin-bottom:2pt">Connecting it up</h2>
<div style="text-align:center">%s</div>
<div class="cols" style="margin-top:4pt"><div>
<p>Push a hose from the pump's hose barb onto one of the tank's two hose barbs, and the engine's hose onto the
other: either barb will do for either hose. With the reversing engine's governor, the hose from the tank goes onto
the spill valve's barb marked I, and a short hose joins its barb marked O to the engine (see that engine's
guide).</p>
</div><div>
<p>The small sensor barb is for a pressure sensor's silicone tube. Until you have a sensor, close it: push a short
piece of the silicone tube onto it and fold the tube over.</p>
<p>Air comes into the pump through the small hole in the head cover's top, beside the barb: leave it open.</p>
</div></div></div>""" % connections_svg()


def keeps_up():
    """The tank pressure, in whole kPa, up to which the air asks no more than the motor's rated torque, averaged
    over a turn."""
    kpa = 1
    while crank_torque(kpa + 1)[0] <= MOTOR_TORQUE:
        kpa += 1
    assert 3 <= kpa < 10, "the words say the motor keeps up at the low end of the pump's pressures, not at 10 kPa"
    return kpa


def running_page(doc):
    full = SWEPT * MOTOR_RPM / 60 / 1000            # litres a second at the motor's full speed
    assert full > ENGINE_FLOW, "the words say the pump can give more air than an engine wants"
    for litres, about in ((1, 2), (2, 1)):
        gentle, sharp = puff(litres)
        assert gentle - 0.3 <= about <= sharp + 0.3, "one puff no longer lifts a %d litre bottle by about %d kPa" % (litres, about)
    body = band("Running", "Running your pump")
    body += """<div class="cols"><div>
<img src="%s" style="width:100%%;max-height:2.7in;object-fit:contain;margin-bottom:6pt">
<div class="box"><h3>Power</h3><p class="small">The motor wants 12 V DC. The one the pump was built with draws %g A
at its rated load, so a supply that gives %d A or more will do. Join the supply's + to one of the motor's two tabs
through a %d A slow-blow fuse (T%dA), close to the supply, and a switch; join its − to the other tab. Use %d AWG
wire, the pair twisted together. Either way round will do: the pump works the same whichever way the disc turns.
The fuse blows at once on a short, but it may not blow when the motor stalls: then switch it off yourself.</p>
<p class="small">If your supply can be turned down, start at 6 V or so. On 12 V you should hear the reeds click and
feel air at the barb. Until you have a pressure sensor, you cannot see the pressure. Run the pump only into the
tank with an engine running from it, or into the open air, and switch it off if the motor slows.</p></div>
</div><div>
<div class="box warn"><h3>Stop it at 20 kPa</h3><p class="small">The pump is made for 3 to 10 kPa. Stop it at
20 kPa (3 psi): the opposed piston engine should not be given more. Averaged over a turn, the air asks the motor
for about %.2f kgf·cm at 5 kPa, %.2f at 10 and %.2f at 20 (worked out; friction adds more). The motor the pump was
built with is rated %g kgf·cm: it should keep up to about %d kPa, slow down above that, and may stall before
20 kPa. A stronger motor may not stall at all (page {reference}). A controller should cut the motor off at 20 kPa.</p>
<p class="small"><b>If the engine stops, switch the pump off at once.</b> The pump goes on pushing air into the
bottle, and nothing stops the pressure rising until the motor stalls, which a strong motor may not do until well
past 20 kPa. A stalled motor gets hot: switch it off at once.</p></div>
<div class="box" style="margin-top:8pt"><h3>What the bottle is for</h3><p class="small">The pump gives its air in
puffs, one each turn, %.0f cm³ at a time. Straight down a hose, each puff would reach the engine as a jolt. A puff
into the bottle lifts the pressure much less: by about 2 kPa at most in a 1 litre bottle and about 1 kPa in a
2 litre one, while the engines run on 3 to 10 kPa. So the engine gets a steadier pressure, and the bigger bottle
gives the steadier pressure: use a 2 litre one if you have it. (Worked out, not measured.)</p>
<p class="small">The bottle is not a store of air, and it needs no regulator: the pressure settles where the engine
takes air as fast as the pump gives it. Without a governor, the engine's speed follows the pump: to slow it, turn
the supply down. If it cannot be turned down, let some air out through a T-piece with a small valve on its side
branch (see the reversing engine's guide; not tried here). Do not pinch the hose: that does not slow the engine,
it only raises the pressure in the bottle.</p>
<p class="small">The reversing engine's governor holds its speed by letting the spare air out, but by its own sums
only up to a point: at this pump's full speed and a light load it cannot (worked out, not tried).</p></div>
<div class="box tip" style="margin-top:8pt"><h3>Will it run an engine?</h3><p class="small">It should. The engines
in this collection are made for about %g litres of air a second, and at the motor's full speed this pump moves at
most %.2f. That may be more than an engine wants: with a light load it would then run fast. So if your supply can
be turned down, start low. All of this is worked out: nobody has tried it yet.</p></div>
</div></div>""" % (img("pump_rear.png"), MOTOR_AMPS, SUPPLY_A, FUSE_A, FUSE_A, WIRE_AWG,
                   crank_torque(5)[0], crank_torque(10)[0], crank_torque(20)[0], MOTOR_TORQUE, keeps_up(),
                   SWEPT, ENGINE_FLOW, math.floor(full * 100) / 100)
    return doc.page(body, "Running your pump")


ORIGINAL = ("cndewil", "(Mostly) 3D printed Air Compressor / Vacuum Pump",
            "https://www.printables.com/model/1175682-mostly-3d-printed-air-compressor-vacuum-pump")


def back_page(doc, d, numbers):
    set_screw = next(f["spec"] for f in d["model"]["fasteners"] if f["use"].startswith("set screw")).replace(" x ", " × ")
    assert set_screw == "M3 × %g" % SET_SCREW, "model.json has an %s set screw, running_gear.py an M3 × %g: run build.sh" % (
        set_screw, SET_SCREW)
    assert STRONG_TORQUE > crank_torque(20)[0] + 0.05, "a stronger motor must give more than the air asks at 20 kPa"
    body = band("Quick reference", "Care, faults and changes")
    body += """<div class="cols"><div>
<div class="box"><h3>Care</h3><ul class="small">
<li>Low pressure only: 3 to 10 kPa, and never more than 20 kPa (3 psi).</li>
<li>Keep a little silicone grease on the piston's O-ring and the inside of the tube.</li>
<li>If the pump stands on a board, a long thin screwdriver still reaches the four wood screws straight down
(step %s).</li></ul></div>
<div class="box" style="margin-top:8pt"><h3>If it will not pump</h3><ul class="small">
<li><b>No air.</b> Check that the valve sheet and the head cover are the right way round: the tongues' roots to
the front, the barb on the right (steps %s and %s).</li>
<li><b>Little air.</b> Look for a leak at the cylinder head's O-ring, or at the head cover's screws: tighten them
evenly. The small hole in the head cover's top is the air's way in: it must stay open.</li>
<li><b>Hard to turn.</b> The disc may not be where the rod runs straight: set it again first (step %s). If the
piston alone is hard to push through the tube (page {fit}), its O-ring is squeezed too much: grease it, or try
one %g mm thick (%s): %s. Not tried.</li>
<li><b>The disc creeps along the shaft.</b> Tighten the set screw. It should be an %s: a shorter one may not
reach the shaft's flat.</li></ul></div>
</div><div>
<div class="box"><h3>Changing it</h3><p class="small">To change a fit, use
<code>fits.json</code> (page {fit}). To change the design, the numbers are in <code>scripts/layout.py</code>: the
motor, the crank, the tube, the O-rings and the valves. Run <code>scripts/build.sh</code> to make every file
again. After a change to the tube, also run <code>build.sh</code> and <code>render.sh</code> in <code>%s</code>:
the tube jig is made to fit this pump's tube. Then make this guide again. The build turns the pump through a whole turn to check that no parts run into each other, and checks every
printed part for a roof that would sag without support.</p></div>
<div class="box" style="margin-top:8pt"><h3>A stronger motor</h3><p class="small">One with the sizes in the
hardware list, 12 V and %d rpm with nothing to turn (a slower one gives too little air), rated %g kgf·cm or more:
more than the air asks for at 20 kPa, averaged over a turn. Give it a %d A supply and a T%dA fuse. It may not
stall at all, so a controller must stop it at 20 kPa.</p></div>
<div class="box" style="margin-top:8pt"><h3>Where the idea came from</h3><p class="small">The pump began as a
remake of %s's “%s”, on Printables (model %s). Thank you, %s. This one is drawn afresh for the engines in this
collection.</p></div>
<p class="small muted" style="margin-top:8pt">Designs, STLs, print project, pictures and this guide: CC BY-NC-SA
4.0. Print them, change them, share them, but don't sell them. Every file is made by the generator in
<code>scripts/</code>; this guide is <code>scripts/guide.py</code>.</p>
</div></div>
<div class="notes"><h3>Notes</h3>%s</div>""" % (numbers["board"], numbers["sheet"],
                                              numbers["head_cover"], numbers["turn"], RING_THIN,
                                              ring(PISTON_RING, RING_THIN), UNSQUEEZED, set_screw, JIGS + "scripts/",
                                              MOTOR_RPM, STRONG_TORQUE, STRONG_SUPPLY_A, STRONG_SUPPLY_A,
                                              ORIGINAL[0], ORIGINAL[1], ORIGINAL[2].split("/model/")[1].split("-")[0],
                                              ORIGINAL[0], '<div class="line"></div>' * 8)
    return doc.page(body, "Quick reference")


def main():
    d = gp.load()
    printed = [p for p in d["engine"]["parts"] if not p["name"].startswith("fit_test")]
    n_printed = sum(p.get("count", 1) for p in printed)
    screws, _ = gp.fastener_counts(d["model"])
    n_screws = sum(len(v) for v in screws.values())
    numbers = {s["id"]: str(i + 1) for i, s in enumerate(STEPS)}
    need = gp.need_list(d, STEPS, label)
    # the motor's shaft is a part of its own in the model, so that it turns with the disc: not a thing to pick up
    need = {k: [c for c in chips if "parts/motor_shaft.png" not in c] for k, chips in need.items()}
    # what is keyed by a step's id, or lists the printed parts by hand, must still match
    ids = {s["id"] for s in STEPS}
    for what, keys in (("PHASES", [sid for _, sid in PHASES]), ("CHECKS", CHECKS), ("DRAWINGS", DRAWINGS)):
        assert set(keys) <= ids, "%s names a step that guide_steps.py does not have: %s" % (what, sorted(set(keys) - ids))
    grouped, made = [n for _, names in GROUPS for n in names], [p["name"] for p in d["engine"]["parts"]]
    assert sorted(grouped) == sorted(made), "GROUPS must list each printed part once: it lacks %s, and has %s too many" % (
        sorted(set(made) - set(grouped)), sorted(n for n in set(grouped) if n not in made or grouped.count(n) > 1))

    # two passes: the first finds the page numbers the contents and cross-references need
    pages = {}
    steps = "Assembly: steps 1 to %d" % len(STEPS)
    for _ in range(2):
        doc = Doc(CSS)
        cover(doc, d, n_printed, n_screws)
        contents = [(t, pages.get(t, "")) for t in ("The printed parts", "Hardware and supplies", "Life-size gauges",
                                                     "Printing the parts", "The fit test", "A valve sheet cut from rubber",
                                                     "The build at a glance",
                                                     steps, "Connecting it up", "Running your pump",
                                                     "Quick reference")]
        intro(doc, d, contents, pages)
        pages["The printed parts"] = printed_parts(doc, d)
        pages["Hardware and supplies"] = hardware(doc, d, numbers)
        pages["Life-size gauges"] = gauges(doc, d, numbers)
        pages["Printing the parts"] = printing_page(doc, d)
        pages["The fit test"] = fit_page(doc, d, numbers)
        pages["A valve sheet cut from rubber"] = rubber_page(doc, d, numbers)
        pages["The build at a glance"] = map_page(doc, numbers)
        alone = len(STEPS) % 2 == 1         # the last step has a page to itself: what joins to what goes under it
        pages[steps] = gp.step_pages(doc, with_drawings(STEPS), numbers, need, CHECKS, section="Assembly",
                                     tail=connect() if alone else "")
        if not alone:
            doc.page('<div class="sect">Assembly</div>' + connect(), None)
        pages["Connecting it up"] = len(doc.pages)
        pages["Running your pump"] = running_page(doc)
        pages["Quick reference"] = back_page(doc, d, numbers)
    doc.pages = [(title, keep_together(html)) for title, html in doc.pages]
    # markers in the words: {plates} and the like for a page's number, {step_<id>} for a step's
    with open(os.path.join(MODEL, "docs", "connections.svg"), "w") as f:      # the README shows it too
        f.write(connections_svg(standalone=True) + "\n")
    gp.write_pdf(doc, {"{plates}": pages["Printing the parts"], "{fit}": pages["The fit test"],
                       "{gauges}": pages["Life-size gauges"], "{running}": pages["Running your pump"],
                       "{reference}": pages["Quick reference"],
                       "{rubber}": pages["A valve sheet cut from rubber"],
                       **{"{step_%s}" % sid: n for sid, n in numbers.items()}})


if __name__ == "__main__":
    main()
