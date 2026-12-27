"""Shared illustrated historical & mechanical section for the Option A (High-Mounted Walschaerts)
and Option B (Hackworth Radial) build guides: the 1842-1910 evolution of steam-engine reversing
valve gears, with crisp vector SVG kinematic diagrams."""


def history_page_1(active_variant):
    """Page 1 of the history spread: The problem of reversing a steam engine & 1842-1910 timeline
    with inline SVG schematics of Stephenson (1842), Hackworth (1859), and Walschaerts (1844/1870s)."""
    opt_a_badge = ' <span style="background:#c2261c;color:#fff;padding:1pt 4pt;border-radius:3pt;font-size:7pt">THIS ENGINE</span>' if active_variant == "A" else ""
    opt_b_badge = ' <span style="background:#c2261c;color:#fff;padding:1pt 4pt;border-radius:3pt;font-size:7pt">THIS ENGINE</span>' if active_variant == "B" else ""

    svg_stephenson = """
<svg viewBox="0 0 210 92" width="100%" font-family="Avenir Next, Helvetica" font-size="6.5">
  <rect x="0" y="0" width="210" height="92" rx="4" fill="#f7f8fa" stroke="#d5dae0" stroke-width="0.7"/>
  <!-- Crank & TWO eccentrics -->
  <circle cx="170" cy="54" r="18" fill="none" stroke="#9aa3ad" stroke-width="1" stroke-dasharray="2 2"/>
  <circle cx="170" cy="54" r="11" fill="#e6eaef" stroke="#454c54" stroke-width="1.2"/>
  <circle cx="170" cy="54" r="3" fill="#b88a28"/>
  <circle cx="170" cy="41" r="3" fill="#c2261c"/>
  <circle cx="170" cy="67" r="3" fill="#2f7fd0"/>
  <!-- Two eccentric rods to curved link -->
  <line x1="170" y1="41" x2="96" y2="30" stroke="#c2261c" stroke-width="1.8"/>
  <line x1="170" y1="67" x2="96" y2="74" stroke="#2f7fd0" stroke-width="1.8"/>
  <!-- Curved expansion link (moves UP & DOWN!) -->
  <path d="M 96 27 Q 104 52 96 77" fill="none" stroke="#3a4046" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M 96 29 Q 103 52 96 75" fill="none" stroke="#f7f8fa" stroke-width="2.5" stroke-linecap="round"/>
  <!-- Lifting hanger -->
  <line x1="99" y1="14" x2="99" y2="27" stroke="#b88a28" stroke-width="1.5" stroke-dasharray="2 1"/>
  <text x="104" y="16" fill="#7a5b14">lift link up/down</text>
  <!-- Die block & valve rod -->
  <rect x="94" y="47" width="8" height="8" rx="1.5" fill="#b88a28"/>
  <line x1="94" y1="51" x2="26" y2="51" stroke="#3a4046" stroke-width="2"/>
  <rect x="12" y="44" width="16" height="14" rx="2" fill="#d9a838" stroke="#6d5110" stroke-width="1"/>
  <text x="14" y="67" fill="#3a4046" font-weight="700">Valve</text>
  <text x="144" y="85" fill="#c2261c">2 eccentrics</text>
  <text x="78" y="86" fill="#3a4046">Curved link</text>
</svg>"""

    svg_hackworth = """
<svg viewBox="0 0 210 92" width="100%" font-family="Avenir Next, Helvetica" font-size="6.5">
  <rect x="0" y="0" width="210" height="92" rx="4" fill="#f7f8fa" stroke="#d5dae0" stroke-width="0.7"/>
  <!-- Crank + ONE in-phase eccentric -->
  <circle cx="168" cy="64" r="15" fill="none" stroke="#9aa3ad" stroke-width="1" stroke-dasharray="2 2"/>
  <circle cx="168" cy="64" r="3" fill="#b88a28"/>
  <line x1="168" y1="64" x2="180" y2="56" stroke="#6c757d" stroke-width="2.2"/>
  <circle cx="180" cy="56" r="3.2" fill="#c2261c"/>
  <!-- Tilted straight guide slot -->
  <line x1="146" y1="12" x2="176" y2="38" stroke="#c2261c" stroke-width="6.5" stroke-linecap="round"/>
  <line x1="148" y1="14" x2="174" y2="36" stroke="#f7f8fa" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="161" cy="25" r="3.5" fill="#b88a28" stroke="#5a430c" stroke-width="0.8"/>
  <!-- Eccentric rod up to slide block -->
  <line x1="180" y1="56" x2="161" y2="25" stroke="#454c54" stroke-width="2"/>
  <!-- Valve rod straight left to valve -->
  <line x1="161" y1="25" x2="28" y2="25" stroke="#3a4046" stroke-width="2"/>
  <rect x="12" y="18" width="16" height="14" rx="2" fill="#d9a838" stroke="#6d5110" stroke-width="1"/>
  <text x="14" y="42" fill="#3a4046" font-weight="700">Valve</text>
  <text x="90" y="18" fill="#c2261c" font-weight="700">Tilting straight slot</text>
  <text x="86" y="44" fill="#3a4046">1 eccentric, 3 moving parts!</text>
  <text x="136" y="86" fill="#454c54">Tilt ±24.5° to reverse</text>
</svg>"""

    svg_walschaerts = """
<svg viewBox="0 0 210 92" width="100%" font-family="Avenir Next, Helvetica" font-size="6.5">
  <rect x="0" y="0" width="210" height="92" rx="4" fill="#f7f8fa" stroke="#d5dae0" stroke-width="0.7"/>
  <!-- Crank + return crank -->
  <circle cx="170" cy="64" r="15" fill="none" stroke="#9aa3ad" stroke-width="1" stroke-dasharray="2 2"/>
  <circle cx="170" cy="64" r="3" fill="#b88a28"/>
  <line x1="170" y1="64" x2="181" y2="55" stroke="#6c757d" stroke-width="2.2"/>
  <line x1="181" y1="55" x2="173" y2="57" stroke="#2f7fd0" stroke-width="2"/>
  <circle cx="173" cy="57" r="2.8" fill="#2f7fd0"/>
  <!-- Eccentric rod to link tail -->
  <line x1="173" y1="57" x2="112" y2="63" stroke="#2f7fd0" stroke-width="1.8"/>
  <!-- High-mounted fixed-trunnion curved expansion link -->
  <path d="M 108 18 Q 116 37 108 56" fill="none" stroke="#454c54" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M 108 20 Q 115 37 108 54" fill="none" stroke="#f7f8fa" stroke-width="2.5" stroke-linecap="round"/>
  <line x1="108" y1="56" x2="112" y2="63" stroke="#454c54" stroke-width="3"/>
  <circle cx="112" cy="37" r="2.6" fill="#c2261c"/>
  <!-- Die block & horizontal radius rod -->
  <rect x="107" y="21" width="6.5" height="7" rx="1.2" fill="#b88a28"/>
  <line x1="107" y1="24.5" x2="28" y2="24.5" stroke="#3a4046" stroke-width="2"/>
  <!-- Reversing lever & lifting link -->
  <line x1="78" y1="10" x2="62" y2="10" stroke="#c2261c" stroke-width="2.2"/>
  <line x1="68" y1="10" x2="68" y2="24.5" stroke="#c2261c" stroke-width="1.5"/>
  <rect x="12" y="18" width="16" height="14" rx="2" fill="#d9a838" stroke="#6d5110" stroke-width="1"/>
  <text x="14" y="42" fill="#3a4046" font-weight="700">Valve</text>
  <text x="119" y="39" fill="#c2261c">Fixed pivot</text>
  <text x="48" y="84" fill="#3a4046">Move die above/below pivot to reverse</text>
</svg>"""

    return """
<p class="small">A double-acting steam engine needs its slide valve to run <b>90° ahead of the piston</b> to turn forward
(Ahead), and <b>90° behind the piston</b> to turn backward (Astern) — a clean <b>180° phase flip</b>! Between the
1840s and 1910s, railway and marine engineers invented dozens of ingenious linkages to flip that phase with one pull of a
lever, while also allowing partial "notching up" (shorter valve stroke, saving steam at cruising speed).</p>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8pt;margin:6pt 0">
  <div class="box" style="padding:6pt">
    <h3 style="margin-top:0">1 · Stephenson (1842)</h3>
    %s
    <p class="small" style="margin:4pt 0 0"><b>How it works:</b> Two separate eccentrics on the axle — one timed for Ahead, one
    for Astern — drive the top and bottom of a curved link. Lifting or lowering the link blends between them.</p>
    <p class="small muted" style="margin:3pt 0 0"><b>Trade-off:</b> Simple concept, but bulky between locomotive frames and heavy to lift.</p>
  </div>
  <div class="box" style="padding:6pt">
    <h3 style="margin-top:0">2 · Hackworth (1859)%s</h3>
    %s
    <p class="small" style="margin:4pt 0 0"><b>How it works:</b> Eliminates the second eccentric! One in-phase eccentric pushes a
    slide block up and down a <b>tilted straight slot</b>. Tilting the slot left or right turns vertical motion into forward or
    backward horizontal valve motion.</p>
    <p class="small muted" style="margin:3pt 0 0"><b>Trade-off:</b> Minimal parts (only 3 moving valve links!), crisp educational clarity; sliding friction increases at steep tilt.</p>
  </div>
  <div class="box" style="padding:6pt">
    <h3 style="margin-top:0">3 · Walschaerts (1844–1910s)%s</h3>
    %s
    <p class="small" style="margin:4pt 0 0"><b>How it works:</b> A single return crank rocks a curved expansion link on a
    <b>fixed pivot</b>. The top and bottom of the link always swing in opposite directions! Sliding the die block above or below
    the pivot reverses the valve.</p>
    <p class="small muted" style="margin:3pt 0 0"><b>Trade-off:</b> Mounted cleanly outside the frame, light to reverse, zero heavy lifting — became the world locomotive standard by 1910.</p>
  </div>
</div>

<div class="cols" style="margin-top:6pt">
  <div class="box tip" style="flex:1.1">
    <h3>Why two sister engines in this repo?</h3>
    <p class="small">Both <b>Option A (High-Mounted Walschaerts)</b> and <b>Option B (Hackworth Radial)</b> share the exact same
    bedplate, cylinder, bolt-on head cap, gasketed window, split-cap pillow blocks, and weighted flywheel — only the upper frame
    and valve gear change! Comparing them side by side lets you see how 19th-century engineers traded part count, geometry, and
    sliding friction to solve the exact same kinematic problem.</p>
  </div>
  <div class="box" style="flex:1">
    <h3>Ahead, Mid-gear, and Astern</h3>
    <ul class="small">
      <li><b>Ahead:</b> Valve leads piston by +90° — air enters behind the piston just as it leaves dead centre, driving the flywheel forward.</li>
      <li><b>Mid-gear (0°):</b> Die block sits at the pivot (Walschaerts) or guide slot stands vertical (Hackworth) — horizontal valve stroke drops to ~0 mm and the engine stops.</li>
      <li><b>Astern:</b> Valve lags piston by −90° (180° flip) — air pushes the opposite face of the piston and the flywheel reverses cleanly!</li>
    </ul>
  </div>
</div>
""" % (svg_stephenson, opt_b_badge, svg_hackworth, opt_a_badge, svg_walschaerts)
