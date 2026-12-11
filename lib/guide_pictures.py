"""Pictures for a model's build guide, drawn by solidcraft-cli from its saved assembly and part designs.

A model's own guide_render.py says which model it is and hands over its steps:

    import guide_pictures as gp
    gp.setup(MODEL)                     the model's folder; setup() lists what else can be said
    gp.main(STEPS, heroes)              heroes(occ) -> [(name, script, camera, width, height)], the
                                        pictures of the whole model

    python3 guide_render.py             every picture the guide needs, into scripts/build/guide/
    python3 guide_render.py legs crank  only those steps (by id), to try a camera
    python3 guide_render.py heroes      only the pictures of the whole model; "parts": only the parts

A step's picture shows what the step adds in its own colours, each part pulled out along the way it
goes in, with an orange arrow pointing home, and the parts fitted earlier drawn pale. Nothing is
saved back into the designs: the moves and the arrows live only in the script each picture runs.

A step is a dict (a model keeps them in its guide_steps.py):

    id      the picture's file name, and the word that draws only this picture
    new     {name: move}: what the step adds, by its name in the assembly (a part, such as
            "crank_web") or by one body's name (a single screw: "M3 x 8, wrist pin"), with how far it
            is drawn pulled out, [dx, dy, dz] in mm. [0, 0, 0] draws it in place
    at      what the step works on: "engine" (the default), or a name of your own for a group put
            together on the bench. A later step mounts the group by naming its parts again
    also    names of parts the step fits as well but its picture leaves out (the same job done again
            on the other side); also_at is the group they then belong to (default: the step's own)
    only    names: of the parts fitted so far, draw only these
    hide    names: parts fitted so far that this picture leaves out
    via     {name: move}: for a new part that goes in at one place and is then slid to its own (a piston
            dropped in at the end of its bore): where its arrow points, measured from the part's place
    pale    False draws the parts fitted earlier in their own colours too (a step that only checks)
    cam     {target, yaw, pitch, distance}: the camera, in mm and radians
    tools   things to draw that are not parts of the model, such as a loose rod that holds the crank
            while the valve is set. Each is {name, base, axis, radius, height} (a round rod),
            {name, corner, size} (a block) or {name, commands, box} (any other shape: the commands
            that make a body of that name where it belongs, and the box it fills there, as
            ([x, y, z], [x, y, z])), with an optional move (drawn pulled out, with an arrow, like a
            part), via (as for a part) and color
    arrows  extra arrows, each (from, to) in world mm, for a move the rule above cannot draw
    no_arrow    names of new parts that are drawn pulled out but get no arrow of their own, because
            one given in arrows says it better. Other parts' arrows still stop short of them
"""
import json
import math
import os
import struct
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor

CLI = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
PALE = os.environ.get("GUIDE_PALE", "#e6e8eb")        # parts fitted in earlier steps
PALE_OPACITY = os.environ.get("GUIDE_PALE_OPACITY", "")
NEW_STEEL = os.environ.get("GUIDE_NEW_STEEL", "#a3adb7")   # a new light-grey part, darkened to stand out from the pale ones
ARROW = "#f26b1d"
TOOL = "#2f7fd0"                                      # a loose rod or strip that is not part of the model
STEP_W, STEP_H = 1500, 960
QUALITY = os.environ.get("GUIDE_QUALITY", "fine")      # "normal" and GUIDE_SCALE=0.5 make quick drafts
SCALE = float(os.environ.get("GUIDE_SCALE", "1"))

HERE = MODEL = OUT = ASM = ASM_SCRIPT = None
MANIFESTS = ("plates.json",)
CLEAR = {}


def SOURCE(name):
    return name


def setup(model, manifests=("plates.json",), source=None, clear=None, assembly=None):
    """Which model the pictures are of.

    model       the model's folder (the one with scripts/, solidcraft/ and docs/)
    manifests   the plate lists in scripts/build/ that say which filament each part prints in
    source      a function from a part's name to the name of the part it is a second print of
                (gov_arm_2 -> gov_arm); parts printed once map to themselves
    clear       {part name: opacity}: see-through parts, which stay see-through when drawn pale
    assembly    (script, design): another assembly to draw from, as the script that made it and the
                design it saved, for a guide that shows parts the model's own assembly leaves out.
                Without it: scripts/build/assembly.json and solidcraft/assembly.solidcraft
    """
    global HERE, MODEL, OUT, ASM, ASM_SCRIPT, MANIFESTS, SOURCE, CLEAR
    MODEL = os.path.abspath(model)
    HERE = os.path.join(MODEL, "scripts")
    OUT = os.path.join(HERE, "build", "guide")
    ASM_SCRIPT, ASM = assembly or (os.path.join(HERE, "build", "assembly.json"),
                                   os.path.join(MODEL, "solidcraft", "assembly.solidcraft"))
    MANIFESTS = tuple(manifests)
    SOURCE = source or (lambda name: name)
    CLEAR = dict(clear or {})
    if hasattr(light, "names"):
        del light.names


# --- the assembly: each inserted part, its bodies and where they are ---------------------------------

def occurrences():
    with open(ASM_SCRIPT) as f:
        names = [c["params"]["name"] for c in json.load(f)["commands"] if c["command"] == "component.insert_design"]
    ask = os.path.join(OUT, "ask.json")
    with open(ask, "w") as f:
        json.dump({"commands": [{"command": "occurrence.properties", "params": {"occurrence": n}} for n in names]}, f)
    res = json.loads(subprocess.run([CLI, "run", ask, "--in", ASM, "--results", "--quiet"],
                                    capture_output=True, text=True, check=True).stdout)
    occ = {}
    for n, r in zip(names, res):
        occ[n] = {"path": r["path"], "bodies": {b["name"]: (b["bbox"]["min"], b["bbox"]["max"]) for b in r["bodies"]}}
    # the page layout reads this to tell which part each screw named in a step belongs to
    with open(os.path.join(OUT, "occ.json"), "w") as f:
        json.dump(occ, f, indent=0)
    return occ


def resolve(occ, key):
    """A step's key -> [(occurrence, body)]: every body of an occurrence, or the one body of that name."""
    if key in occ:
        return [(key, b) for b in occ[key]["bodies"]]
    found = [(o, key) for o in occ if key in occ[o]["bodies"]]
    if not found:
        raise SystemExit("guide step names %r, which is neither a part nor a body of the assembly" % key)
    return found


# --- arrows -------------------------------------------------------------------------------------------

def union(boxes):
    lo = [min(b[0][i] for b in boxes) for i in range(3)]
    hi = [max(b[1][i] for b in boxes) for i in range(3)]
    return lo, hi


def touch(a, b, tol=2.0):
    return all(a[0][i] - tol <= b[1][i] and b[0][i] - tol <= a[1][i] for i in range(3))


def arrows(items, scale, quiet=()):
    """items: [(move, bbox)] -> [(start, end)], one arrow per cluster of touching bodies that move together.
    The arrow fills the gap between where the part is drawn and where it goes, pointing home. quiet: the
    indexes of the items that get no arrow of their own; another's arrow still stops short of them."""
    quiet = set(quiet)
    clusters = []           # [move, boxes, quiet?]: quiet bodies cluster among themselves only
    for i, (mv, box) in enumerate(items):
        if math.hypot(*mv) < 1e-6:
            continue
        for c in clusters:
            if c[0] == mv and c[2] == (i in quiet) and any(touch(box, b) for b in c[1]):
                c[1].append(box)
                break
        else:
            clusters.append([mv, [box], i in quiet])
    # clusters that grew to touch each other merge
    merged = True
    while merged:
        merged = False
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                if (clusters[i][0] == clusters[j][0] and clusters[i][2] == clusters[j][2]
                        and touch(union(clusters[i][1]), union(clusters[j][1]))):
                    clusters[i][1] += clusters.pop(j)[1]
                    merged = True
                    break
            if merged:
                break
    out = []
    for mv, boxes, silent in clusters:
        if silent:
            continue
        lo, hi = union(boxes)
        n = math.hypot(*mv)
        d = [m / n for m in mv]
        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        h = sum(abs(d[i]) * (hi[i] - lo[i]) / 2 for i in range(3))
        gap = n - 2 * h
        if gap < 7 * scale:
            continue
        pad = min(2.5 * scale, gap * 0.12)
        start = [c[i] + d[i] * (n - h - pad) for i in range(3)]
        end = [c[i] + d[i] * (h + pad) for i in range(3)]
        # stop short of a part that is drawn pulled out across the arrow's path (a screw's arrow ends at
        # the part it goes through, where that part is drawn, not behind it)
        for mv2, boxes2, _ in clusters:
            if boxes2 is boxes:
                continue
            lo2, hi2 = union(boxes2)
            t = entry(start, end, [lo2[i] + mv2[i] for i in range(3)], [hi2[i] + mv2[i] for i in range(3)])
            if t is not None:
                L = math.dist(start, end)
                t = max(0.0, t - pad / L)
                end = [start[i] + (end[i] - start[i]) * t for i in range(3)]
        if math.dist(start, end) >= 7 * scale:
            out.append((start, end))
    return out


def entry(s, e, lo, hi):
    """Where the segment s-e first enters the box lo-hi, as a fraction of its length; None if it misses
    or starts inside."""
    t0, t1 = 0.0, 1.0
    for i in range(3):
        dv = e[i] - s[i]
        if abs(dv) < 1e-9:
            if s[i] < lo[i] or s[i] > hi[i]:
                return None
            continue
        a, b = (lo[i] - s[i]) / dv, (hi[i] - s[i]) / dv
        a, b = min(a, b), max(a, b)
        t0, t1 = max(t0, a), min(t1, b)
        if t0 > t1:
            return None
    return t0 if t0 > 0 else None


def arrow_cmds(segs, scale):
    cmds, names = [], []
    head, shaft_r, head_r = 6.5 * scale, 0.95 * scale, 2.7 * scale
    for i, (s, e) in enumerate(segs):
        L = math.dist(s, e)
        d = [(e[k] - s[k]) / L for k in range(3)]      # toward home
        name = "Guide arrow %d" % i
        if L > head + 0.5:
            cmds.append({"command": "solid.cylinder", "params": {
                "radius": round(shaft_r, 3), "height": round(L - head + 0.3, 3), "base": [round(x, 3) for x in s],
                "axis": [round(x, 5) for x in d], "body_name": name, "operation": "new_body"}})
            names.append(name)
        cmds.append({"command": "solid.cone", "params": {
            "radius": round(head_r, 3), "height": round(min(head, L), 3),
            "base": [round(e[k] - d[k] * min(head, L), 3) for k in range(3)],
            "axis": [round(x, 5) for x in d], "body_name": name + " head", "operation": "new_body"}})
        names.append(name + " head")
    return cmds, names


# --- things drawn that are not parts ---------------------------------------------------------------------

def tool_cmds(tool):
    """The commands that draw a tool where its step shows it, and its box at home (for the arrow)."""
    mv = tool.get("move", [0.0, 0.0, 0.0])
    if "commands" in tool:      # any shape: made where it belongs, then moved out as a part is
        cmds = list(tool["commands"])
        if math.hypot(*mv) > 1e-6:
            cmds.append({"command": "solid.move", "params": {"bodies": [tool["name"]], "translate": list(mv)}})
        return cmds, tuple(list(corner) for corner in tool["box"])
    if "radius" in tool:
        n = math.hypot(*tool["axis"])
        a = [x / n for x in tool["axis"]]
        b, r, h = tool["base"], tool["radius"], tool["height"]
        ends = (b, [b[i] + a[i] * h for i in range(3)])
        reach = [r * math.sqrt(max(0.0, 1.0 - a[i] * a[i])) for i in range(3)]
        box = ([min(e[i] for e in ends) - reach[i] for i in range(3)], [max(e[i] for e in ends) + reach[i] for i in range(3)])
        cmd = {"command": "solid.cylinder", "params": {
            "radius": round(r, 3), "height": round(h, 3), "base": [round(b[i] + mv[i], 3) for i in range(3)],
            "axis": [round(x, 5) for x in a], "body_name": tool["name"], "operation": "new_body"}}
    else:
        c, s = tool["corner"], tool["size"]
        box = (list(c), [c[i] + s[i] for i in range(3)])
        cmd = {"command": "solid.box", "params": {
            "corner": [round(c[i] + mv[i], 3) for i in range(3)], "length": round(s[0], 3), "width": round(s[1], 3),
            "height": round(s[2], 3), "body_name": tool["name"], "operation": "new_body"}}
    return [cmd], box


# --- one picture ---------------------------------------------------------------------------------------

def snapshot(script, out, camera, w, h, bodies=(), transparent=True, quality=None):
    path = os.path.splitext(out)[0] + ".json"       # beside the picture: a step and a whole-model picture may share a name
    with open(path, "w") as f:
        json.dump({"commands": script}, f, indent=0)
    cmd = [CLI, "snapshot", path, "--in", ASM, "--out", out, "--camera", json.dumps(camera),
           "--width", str(round(w * SCALE)), "--height", str(round(h * SCALE)), "--no-grid", "--no-axes",
           "--quality", quality or QUALITY]
    if transparent:
        cmd.append("--transparent")
    for b in bodies:
        cmd += ["--body", b]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("snapshot %s failed:\n%s" % (out, (r.stdout + r.stderr)[-1500:]))
    if transparent:
        crop(out, round(24 * SCALE))
    return out


def light(o):
    """Is this part light grey (printed in light grey, or steel hardware)? Those are darkened when new."""
    if not hasattr(light, "names"):
        light.names = set()
        for m in MANIFESTS:
            with open(os.path.join(HERE, "build", m)) as f:
                light.names |= {p["name"] for p in json.load(f)["parts"] if p["filament"] == "Light grey"}
        with open(os.path.join(HERE, "build", "parts.txt")) as f:
            light.names |= {line.split("\t")[0] for line in f if line.split("\t")[2] == "hardware"}
    base = SOURCE(o)
    return o in light.names or base in light.names


def step_shots(occ, steps):
    """Each step's script, camera and body looks, in build order."""
    # Where each part is: a step works on the engine, or on a group put together on the bench (the
    # cylinder, the wheel, the governor...) that a later step mounts. A step shows its own group.
    fitted = {}             # group -> {(occurrence, body)}
    shots = []
    for step in steps:
        at = step.get("at", "engine")
        new = {}
        for key, mv in step["new"].items():
            for ob in resolve(occ, key):
                new[ob] = mv
        also = set()
        for key in step.get("also", ()):
            also.update(resolve(occ, key))
        only = None
        if "only" in step:
            only = set()
            for key in step["only"]:
                only.update(resolve(occ, key))
        left_out = set()
        for key in step.get("hide", ()):
            left_out.update(resolve(occ, key))
        via = {}
        for key, w in step.get("via", {}).items():
            for ob in resolve(occ, key):
                via[ob] = w
        quiet = set()
        for key in step.get("no_arrow", ()):
            quiet.update(resolve(occ, key))
        if quiet - set(new):
            raise SystemExit("guide step %r: no_arrow names what the step does not add: %s"
                             % (step["id"], sorted(b for _, b in quiet - set(new))))
        here = fitted.setdefault(at, set())
        shown = {ob for ob in here | set(new)
                 if ob in new or ((only is None or ob in only) and ob not in left_out)}
        script, looks = [], []
        hide = [occ[o]["path"] for o in occ if not any(oo == o for oo, _ in shown)]
        if hide:
            script.append({"command": "browser.visibility", "params": {"visible": False, "paths": hide}})
        later = {}          # screws of a later step, in a group that is shown
        for o in occ:
            for b in occ[o]["bodies"]:
                ob = (o, b)
                if ob not in shown and any(oo == o for oo, _ in shown):
                    later.setdefault(o, []).append(b)
                elif ob in shown and ob not in new and step.get("pale", True):
                    opacity = str(CLEAR[o]) if o in CLEAR else PALE_OPACITY
                    looks.append("%s:color=%s%s" % (b, PALE, ",opacity=" + opacity if opacity else ""))
        for o, bodies in later.items():
            script.append({"command": "component.activate", "params": {"component": o, "occurrence": o}})
            script.append({"command": "browser.visibility", "params": {"visible": False, "items": bodies}})
        for (o, b), mv in new.items():
            if light(o) and math.hypot(*mv) > 1e-6:
                looks.append("%s:color=%s" % (b, NEW_STEEL))
        # move the new parts out, one component at a time
        by_occ = {}
        for (o, b), mv in new.items():
            if math.hypot(*mv) > 1e-6:
                by_occ.setdefault(o, {}).setdefault(tuple(mv), []).append(b)
        for o, moves in by_occ.items():
            script.append({"command": "component.activate", "params": {"component": o, "occurrence": o}})
            for mv, bodies in moves.items():
                script.append({"command": "solid.move", "params": {"bodies": bodies, "translate": list(mv)}})
        if by_occ or later:
            script.append({"command": "component.activate", "params": {"component": "root"}})
        scale = step["cam"]["distance"] / 200.0
        moved, silent = [], []
        for (o, b), mv in new.items():
            box, w = occ[o]["bodies"][b], via.get((o, b))
            if w:       # the arrow points to where the part goes in, not to where it ends up
                box = ([box[0][i] + w[i] for i in range(3)], [box[1][i] + w[i] for i in range(3)])
                mv = [mv[i] - w[i] for i in range(3)]
            if (o, b) in quiet:
                silent.append(len(moved))
            moved.append((mv, box))
        for tool in step.get("tools", ()):
            cmds, box = tool_cmds(tool)
            script += cmds
            looks.append("%s:color=%s" % (tool["name"], tool.get("color", TOOL)))
            mv, w = tool.get("move", [0.0, 0.0, 0.0]), tool.get("via")
            if w:       # as for a part: the arrow points to where the tool goes in
                box = ([box[0][i] + w[i] for i in range(3)], [box[1][i] + w[i] for i in range(3)])
                mv = [mv[i] - w[i] for i in range(3)]
            moved.append((mv, box))
        segs = arrows(moved, scale, silent) + [tuple(a) for a in step.get("arrows", ())]
        cmds, names = arrow_cmds(segs, scale)
        script += cmds
        looks += ["%s:color=%s" % (n, ARROW) for n in names]
        shots.append((step["id"], script, step["cam"], looks))
        for group in fitted.values():
            group -= set(new) | also
        here |= set(new)
        fitted.setdefault(step.get("also_at", at), set()).update(also)
    return shots


# --- PNG cropping, for the parts' pictures (no imaging library needed) --------------------------------

def png_read(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, w = 8, b"", 0
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            assert depth == 8 and ctype == 6, "expects 8-bit RGBA"
        elif kind == b"IDAT":
            idat += body
        pos += 12 + n
    raw = zlib.decompress(idat)
    stride, bpp = w * 4, 4
    rows, prev = [], bytearray(stride)
    for y in range(h):
        ft = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return w, h, rows


def png_write(path, w, h, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xffffffff)
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def crop(path, margin=8):
    w, h, rows = png_read(path)
    ys = [y for y in range(h) if any(rows[y][3::4])]
    if not ys:
        return
    xs_lo, xs_hi = w, 0
    for y in ys:
        alpha = rows[y][3::4]
        lo = next(i for i, a in enumerate(alpha) if a)
        hi = w - 1 - next(i for i, a in enumerate(reversed(alpha)) if a)
        xs_lo, xs_hi = min(xs_lo, lo), max(xs_hi, hi)
    x0, x1 = max(0, xs_lo - margin), min(w, xs_hi + 1 + margin)
    y0, y1 = max(0, ys[0] - margin), min(h, ys[-1] + 1 + margin)
    png_write(path, x1 - x0, y1 - y0, [r[x0 * 4:x1 * 4] for r in rows[y0:y1]])


def part_shot(name, out):
    """A printed or bought part on its own, in its colour, from the usual corner."""
    design = os.path.join(MODEL, "solidcraft", name + ".solidcraft")
    cmd = [CLI, "snapshot", design, "--out", out, "--view", "iso", "--width", "700", "--height", "700",
           "--no-grid", "--no-axes", "--transparent", "--quality", QUALITY]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("snapshot of %s failed:\n%s" % (name, (r.stdout + r.stderr)[-800:]))
    crop(out)
    return out


# --- help for the pictures of the whole model ----------------------------------------------------------

def hidden(occ, test):
    """Script lines that hide every part whose name passes the test."""
    return [{"command": "browser.visibility", "params": {"visible": False,
                                                         "paths": [occ[o]["path"] for o in occ if test(o)]}}]


def slid(occ, names, mv):
    """Script lines that move whole occurrences by mv, for a picture."""
    out = []
    for o in names:
        out.append({"command": "component.activate", "params": {"component": o, "occurrence": o}})
        out.append({"command": "solid.move", "params": {"bodies": list(occ[o]["bodies"]), "translate": mv}})
    out.append({"command": "component.activate", "params": {"component": "root"}})
    return out


def main(steps, heroes, argv=None, check=None):
    """Draw the pictures. check(occ), if given, is a guide's own test of its steps, run on the assembly's
    parts before anything is drawn."""
    os.makedirs(os.path.join(OUT, "steps"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    occ = occurrences()
    if check:
        check(occ)
    want = set(sys.argv[1:] if argv is None else argv)
    jobs = []
    for sid, script, cam, looks in step_shots(occ, steps):
        if not want or sid in want:
            jobs.append(lambda s=sid, sc=script, c=cam, lk=looks: snapshot(
                sc, os.path.join(OUT, "steps", s + ".png"), c, STEP_W, STEP_H, lk))
    for name, script, cam, w, h in heroes(occ):
        if not want or "heroes" in want or name in want:
            jobs.append(lambda n=name, sc=script, c=cam, w=w, h=h: snapshot(
                sc, os.path.join(OUT, n + ".png"), c, w, h))
    if not want or "parts" in want:
        with open(os.path.join(HERE, "build", "parts.txt")) as f:
            names = [line.split("\t")[0] for line in f if line.split("\t")[2] in ("print", "hardware")]
        for n in names:
            if n.endswith("_screws"):
                continue
            jobs.append(lambda n=n: part_shot(n, os.path.join(OUT, "parts", n + ".png")))
    with ThreadPoolExecutor(max_workers=int(os.environ.get("GUIDE_JOBS", "4"))) as ex:
        for out in ex.map(lambda j: j(), jobs):
            print("ok   ", os.path.relpath(out, OUT))
