"""Write SolidCraft designs from Python.

A model's generator describes each part as a Part: sketches, extrusions, holes and patterns, named
for what they make. Part.write turns that into a SolidCraft command script, build/<name>.json, which
`solidcraft-cli run` builds into a design, a STEP file and (for a printed part) an STL lying on its
print face.

Sizes that should stay editable are parameters. A value worked out from parameters is a Sym, which
carries the expression it came from, so the finished design says "y_l4_front - 0.2", not "-18.2".

Before the first part is written, call start() with the folder for the scripts and the colours.
"""
import json
import math
import os

import geo

BUILD = None         # folder the command scripts go into
COLOURS = {}         # appearance name -> colour, e.g. "red": "#c2261c"

PARAMS = {}          # name -> definition, in the order they must be added to a design
PARTS = []           # (name, title, print note, hardware?) in build order
LOOK = {}            # part -> the appearance it was given
OWNER = {}           # body name -> part it belongs to
FASTENERS = []       # every screw and nut, placed: drives the hardware bodies and the parts list
SCREWED = []         # (host part, its screws): they move together in the assembly
COPIES = {}          # part -> the part it is a second one of (same print, placed elsewhere): printed from that one's STL


def start(build, colours):
    global BUILD
    BUILD = build
    COLOURS.update(colours)
    os.makedirs(build, exist_ok=True)


# -------------------------------------------------------------- parameters
def _num(x):
    return ("%.4f" % x).rstrip("0").rstrip(".") or "0"


class Sym:
    """A length that remembers how it follows from named parameters.

    Arithmetic with numbers and other Syms keeps both the value and an expression SolidCraft can
    evaluate, so a feature field written from it ("y_l4_front - y_l6_back - 0.2") follows the design's
    own parameters. Anything an expression cannot carry (a product of two lengths, a square root)
    quietly becomes a plain number.
    """
    __slots__ = ("v", "e", "names", "prec")

    def __init__(self, v, e, names, prec=3):
        self.v, self.e, self.names, self.prec = float(v), e, frozenset(names), prec

    def at(self, need):
        return self.e if self.prec >= need else "(%s)" % self.e

    def __float__(self):
        return self.v

    def __int__(self):
        return int(round(self.v))

    def __repr__(self):
        return "Sym(%s = %s)" % (self.e, _num(self.v))

    def __add__(self, o):
        if isinstance(o, Sym):
            return Sym(self.v + o.v, "%s + %s" % (self.at(1), o.at(1)), self.names | o.names, 1)
        o = float(o)
        if o == 0:
            return self
        return Sym(self.v + o, "%s %s %s" % (self.at(1), "+" if o > 0 else "-", _num(abs(o))), self.names, 1)

    __radd__ = __add__

    def __sub__(self, o):
        if isinstance(o, Sym):
            return Sym(self.v - o.v, "%s - %s" % (self.at(1), o.at(2)), self.names | o.names, 1)
        return self + (-float(o))

    def __rsub__(self, o):
        o = float(o)
        if o == 0:
            return -self
        return Sym(o - self.v, "%s - %s" % (_num(o), self.at(2)), self.names, 1)

    def __neg__(self):
        return Sym(-self.v, "-%s" % self.at(3), self.names, 1)

    def __mul__(self, o):
        if isinstance(o, Sym):
            return self.v * o.v
        o = float(o)
        if o < 0:
            return -(self * (-o))
        return Sym(self.v * o, "%s * %s" % (self.at(2), _num(o)), self.names, 2)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, Sym):
            return self.v / o.v
        o = float(o)
        if o < 0:
            return -(self / (-o))
        return Sym(self.v / o, "%s / %s" % (self.at(2), _num(o)), self.names, 2)

    def __rtruediv__(self, o):
        return float(o) / self.v

    def __abs__(self):
        return self if self.v >= 0 else -self

    def __round__(self, n=None):
        return round(self.v, n)

    def __lt__(self, o):
        return self.v < float(o)

    def __le__(self, o):
        return self.v <= float(o)

    def __gt__(self, o):
        return self.v > float(o)

    def __ge__(self, o):
        return self.v >= float(o)

    def __eq__(self, o):
        return self.v == float(o)

    def __hash__(self):
        return hash(self.v)


def _load_fits():
    """Your own values for any parameters, from a JSON file: {"eye_d": 6.0, ...}. The file is the one named
    by $FITS, or else fits.json in the model's folder (the one above scripts/), if there is one. Each value
    in it replaces the number the scripts give that parameter, so a different printer or filament needs
    only its own file."""
    path = os.environ.get("FITS")
    if not path:
        import sys
        main = os.path.abspath(sys.argv[0]) if sys.argv and sys.argv[0] else os.path.join(os.getcwd(), "x")
        path = os.path.join(os.path.dirname(os.path.dirname(main)), "fits.json")
        if not os.path.exists(path):
            return None, {}
    with open(path) as f:
        fits = json.load(f)
    for k, v in fits.items():
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise SystemExit("%s: %s must be a number, not %r" % (path, k, v))
    return path, fits


FITS_FILE, FITS = _load_fits()


def check_fits():
    """Stop if the fits file names a parameter that doesn't exist, a typing slip that would otherwise be
    ignored, and say which values it changed. Call it once every part has been described."""
    if not FITS:
        return
    unknown = sorted(set(FITS) - set(PARAMS))
    if unknown:
        raise SystemExit("%s: no parameter called %s (the parameters are listed in each design, and in the "
                         "README)" % (FITS_FILE, ", ".join(unknown)))
    print("fits from %s: %s" % (FITS_FILE, ", ".join("%s %g" % kv for kv in sorted(FITS.items()))))


def param(name, value, comment, unit="mm"):
    """Declare a design parameter: a number, or an expression of parameters declared before it.

    Each SolidCraft design is given the parameters its own features use (and the ones those are
    derived from), so the file can be edited on its own. A number given for it in the fits file
    (see _load_fits) is used in place of the one here.
    """
    if name in FITS:
        value = FITS[name]
    if isinstance(value, Sym):
        PARAMS[name] = {"expression": value.e, "deps": sorted(value.names), "comment": comment, "unit": None}
        v = value.v
    else:
        PARAMS[name] = {"expression": _num(value) + (" mm" if unit == "mm" else ""), "deps": [],
                        "comment": comment, "unit": None if unit == "mm" else unit}
        v = value
    return Sym(v, name, [name])


def r4(v):
    v = round(float(v), 4)
    return 0.0 if v == 0 else v


def spec_length(spec):
    """A screw's length in mm from its spec: "M3 x 8" is 8, "#4 x 3/4 in ..." is 19.05."""
    words = spec.split(" x ", 1)[1].split()
    num, den = (words[0].split("/") + ["1"])[:2]
    length = float(num) / float(den)
    return length * 25.4 if len(words) > 1 and words[1] in ("in", "inch", '"') else length


def fastener(host, use, spec, pos, out, washer=True, kind="screw"):
    """Register a screw head (or nut) sitting at pos with its top pointing along out.

    washer: how many M3 washers go under the head (False for none, True for one). pos is then the face the
    first washer lies on, and the screw reaches its length less the washers below that."""
    FASTENERS.append({"host": host, "use": use, "spec": spec, "pos": tuple(float(v) for v in pos), "out": out,
                      "washer": int(washer), "kind": kind})


# -------------------------------------------------------------- one design
class Part:
    """One SolidCraft design: a list of commands, written to build/<name>.json."""

    def __init__(self, name, title, colour, opacity=None, hardware=False):
        self.name, self.title, self.colour = name, title, colour
        self.opacity, self.hardware = opacity, hardware
        self.cmds = []
        self.plane = "XZ"
        self.made = False
        self.used = set()        # parameters this design's features refer to
        self.taken = set()       # feature and sketch names: SolidCraft wants them unique
        self.circles = 0         # circles drawn in the open sketch (their ids are c1, c2, ...)

    # -- values ------------------------------------------------------------
    def X(self, v):
        """A feature field: the expression when v follows from parameters, else the plain number."""
        if isinstance(v, Sym):
            self.used |= v.names
            return v.e
        return r4(v)

    def _conv(self, v):
        if isinstance(v, Sym):
            return self.X(v)
        if isinstance(v, (list, tuple)):
            return [self._conv(x) for x in v]
        if isinstance(v, dict):
            return {k: self._conv(x) for k, x in v.items()}
        return v

    def _name(self, name):
        """A feature name not used yet. Its sketch is called '<name> sketch'."""
        n, k = name, 1
        while n in self.taken:
            k += 1
            n = "%s %d" % (name, k)
        self.taken.update((n, n + " sketch"))
        return n

    # -- sketching ---------------------------------------------------------
    def _m(self, p):
        if self.plane == "XZ":
            return [r4(p[0]), r4(-p[1])]
        return [r4(p[0]), r4(p[1])]

    def _sketch(self, plane, offset, name):
        self.plane = plane
        self.circles = 0
        self.cmds.append({"command": "sketch.create",
                          "params": {"plane": plane, "offset": self.X(offset), "name": name + " sketch"}})

    def _loop(self, segs):
        run = []
        for s in segs:
            if s[0] == "L":
                if not run:
                    run = [self._m(s[1])]
                run.append(self._m(s[2]))
            else:
                if run:
                    self.cmds.append({"command": "sketch.line", "params": {"points": run}})
                    run = []
                self.cmds.append({"command": "sketch.arc.three_point",
                                  "params": {"start": self._m(s[1]), "through": self._m(s[2]),
                                             "end": self._m(s[3])}})
        if run:
            self.cmds.append({"command": "sketch.line", "params": {"points": run}})

    def _circle(self, c, d):
        """A circle; when its diameter is a parameter, a dimension ties it to that parameter."""
        self.circles += 1
        self.cmds.append({"command": "sketch.circle.center",
                          "params": {"center": self._m(c), "diameter": r4(d)}})
        if isinstance(d, Sym):
            self.cmds.append({"command": "sketch.dimension",
                              "params": {"entities": ["c%d" % self.circles], "type": "diameter",
                                         "value": self.X(d)}})

    def _extrude(self, dist, op, name, direction, extra=None):
        self.cmds.append({"command": "sketch.finish", "params": {}})
        p = {"operation": op, "direction": direction, "name": name}
        if dist is None:
            p["through_all"] = True
        else:
            p["distance"] = self.X(dist)
        if op == "new":
            p["body_name"] = self.title
        if extra:
            p.update(extra)
        self.cmds.append({"command": "solid.extrude", "params": p})

    def _op(self):
        if self.made:
            return "join"
        self.made = True
        return "new"

    # -- features ----------------------------------------------------------
    def prism(self, plane, offset, loops, dist, name, direction="positive", holes=(), extra=None, body=None):
        """Extrude a closed outline, or a dict of named outlines. Each outline is its own sketch and
        feature, so one lying inside another adds to it instead of cutting a hole in it. With body,
        it makes a body of its own by that name, to be worked on (rounded, say) and then combined
        with the part's."""
        if not isinstance(loops, dict):
            loops = {name: loops}
        for i, (nm, lp) in enumerate(loops.items()):
            nm = self._name(nm)
            self._sketch(plane, offset, nm)
            self._loop(lp)
            if i == 0:
                for c, d in holes:
                    self._circle(c, d)
            if body:
                self._extrude(dist, "new", nm, direction, dict(extra or {}, body_name=body))
            else:
                self._extrude(dist, self._op(), nm, direction, extra)

    def disc(self, plane, offset, c, d, dist, name, direction="positive", hole=None, taper=None):
        name = self._name(name)
        self._sketch(plane, offset, name)
        self._circle(c, d)
        if hole:
            self._circle(c, hole)
        self._extrude(dist, self._op(), name, direction, {"taper": taper} if taper is not None else None)

    def cut(self, plane, offset, loops, dist, name, direction="positive", extra=None):
        if loops and isinstance(loops[0][0], str):
            loops = [loops]
        name = self._name(name)
        self._sketch(plane, offset, name)
        for lp in loops:
            self._loop(lp)
        self._extrude(dist, "cut", name, direction, extra)

    def hole(self, plane, offset, centres, d, depth, name, direction="positive", taper=None):
        if centres and not isinstance(centres[0], (list, tuple)):
            centres = [centres]
        name = self._name(name)
        self._sketch(plane, offset, name)
        for c in centres:
            self._circle(c, d)
        self._extrude(depth, "cut", name, direction, {"taper": taper} if taper is not None else None)

    def revolve(self, plane, offset, profile, axis, name, angle=None, angle2=None, body=None):
        """Turn a closed profile about an axis lying in its sketch plane: all the way round, or by angle
        degrees toward the sketch's normal and angle2 back the other way. With body, it makes a body of its
        own by that name, to be worked on and then combined with the part's."""
        name = self._name(name)
        self._sketch(plane, offset, name)
        self._loop(profile)
        self.raw("sketch.finish")
        op = "new" if body else self._op()
        params = {"axis": axis, "operation": op, "name": name}
        if body:
            params["body_name"] = body
        if angle is not None:
            params["angle"] = angle
        if angle2 is not None:
            params["angle2"] = angle2
        if op == "new" and not body:
            params["body_name"] = self.title
        self.raw("solid.revolve", **params)

    def loft(self, plane, sections, name):
        """A solid through closed outlines lying in parallel sketches: sections are (offset, [points])."""
        name = self._name(name)
        refs = []
        for k, (offset, pts) in enumerate(sections):
            sk = "%s section %d" % (name, k + 1)
            self.taken.add(sk)
            self.plane, self.circles = plane, 0
            self.cmds.append({"command": "sketch.create", "params": {"plane": plane, "offset": self.X(offset), "name": sk}})
            self.cmds.append({"command": "sketch.line", "params": {"points": [self._m(p) for p in pts] + [self._m(pts[0])]}})
            self.cmds.append({"command": "sketch.finish", "params": {}})
            refs.append({"sketch": sk})
        op = self._op()
        params = {"sections": refs, "operation": op, "name": name}
        if op == "new":
            params["body_name"] = self.title
        self.raw("solid.loft", **params)

    def thread(self, at, designation, name):
        """A modelled screw thread on the round face at `at`, outside or inside: an ISO designation such as
        M8x1.25. A printed pair wants clearance, so the outside one can be given a smaller size, M7.6x1.25."""
        self.raw("solid.thread", face=[r4(v) for v in at], designation=designation, modeled=True,
                 name=self._name(name))

    def pattern(self, feature, count, axis, name):
        """Repeat a feature round an axis; count may be a parameter, and the pattern then follows it."""
        self.raw("solid.pattern.circular", features=[feature], axis=axis, count=count, name=self._name(name))

    def flats(self, offset, c, r, across, ang, dist, name, direction="negative"):
        """Cut two flats on a round pin (a double-D key), flats parallel to ang degrees."""
        a = math.radians(ang)
        d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        loops = []
        for sg in (1.0, -1.0):
            i0, i1, ext = sg * across / 2, sg * (r + 1.5), r + 1.5
            pts = [(c[0] + n[0] * i0 - d[0] * ext, c[1] + n[1] * i0 - d[1] * ext),
                   (c[0] + n[0] * i0 + d[0] * ext, c[1] + n[1] * i0 + d[1] * ext),
                   (c[0] + n[0] * i1 + d[0] * ext, c[1] + n[1] * i1 + d[1] * ext),
                   (c[0] + n[0] * i1 - d[0] * ext, c[1] + n[1] * i1 - d[1] * ext)]
            loops.append(geo.rounded(pts, 0.0))
        self.cut("XZ", offset, loops, dist, name, direction)

    def raw(self, command, **params):
        self.cmds.append({"command": command, "params": self._conv(params)})

    # -- output ------------------------------------------------------------
    def parameters(self):
        """parameters.add commands for everything this design uses, each after what it is derived from."""
        need, todo = set(), list(self.used)
        while todo:
            n = todo.pop()
            if n not in need:
                need.add(n)
                todo.extend(PARAMS[n]["deps"])
        out = []
        for n, d in PARAMS.items():
            if n in need:
                p = {"name": n, "expression": d["expression"], "comment": d["comment"]}
                if d["unit"] is not None:
                    p["unit"] = d["unit"]
                out.append({"command": "parameters.add", "params": p})
        return out

    def save(self):
        with open(os.path.join(BUILD, self.name + ".json"), "w") as f:
            json.dump({"commands": self.parameters() + self.cmds}, f, indent=1)

    def write(self, print_point=None, note="", copy_of=None):
        """Finish the design. A printed part gives a point on the face it prints on; its STL goes to stl/.

        copy_of: this is a second one of that part, placed elsewhere; it is printed from that part's STL."""
        look = {"bodies": [self.title], "color": COLOURS[self.colour], "name": self.colour}
        if self.opacity is not None:
            look["opacity"] = self.opacity
        self.raw("appearance.assign", **look)
        if copy_of:
            COPIES[self.name] = copy_of
        elif print_point is not None and not self.hardware:
            self.raw("body.print_face", body=self.title, point=[r4(v) for v in print_point])
            self.raw("file.export_stl", path="../../stl/%s.stl" % self.name,
                     lay_on_print_faces=True, chord=0.01)
        self.save()
        PARTS.append((self.name, self.title, note, self.hardware))
        LOOK[self.name] = self.colour
        OWNER[self.title] = self.name


# -------------------------------------------------------------- the screws
AXES = {0: ("YZ", (1, 2)), 1: ("XZ", (0, 2)), 2: ("XY", (0, 1))}
WASHER = (7.0, 0.5)
HEAD = (5.7, 1.65)          # ISO 7380 button head
NUT = (5.5, 4.0)            # nyloc: across flats, height


def hardware(colour="steel"):
    """One design of screws per host part, so they ride with it in the assembly and in the clash check."""
    hosts = []
    for f in FASTENERS:
        if f["host"] not in hosts:
            hosts.append(f["host"])
    for host in hosts:
        p = Part(host + "_screws", "", colour, hardware=True)
        titles = []
        for i, f in enumerate([f for f in FASTENERS if f["host"] == host]):
            ox, oy, oz = (float(v) for v in f["out"])
            olen = math.sqrt(ox * ox + oy * oy + oz * oz)
            ux, uy, uz = ox / olen, oy / olen, oz / olen
            cardinal = max(abs(ux), abs(uy), abs(uz)) > 0.9999
            if cardinal:
                k = max(range(3), key=lambda j: abs(f["out"][j]))
                sgn = 1.0 if f["out"][k] > 0 else -1.0
                plane, (u, v) = AXES[k]
                c, off = (f["pos"][u], f["pos"][v]), f["pos"][k]
                out, into = ("positive", "negative") if sgn > 0 else ("negative", "positive")
            else:
                sgn = 1.0
                plane, c, off, out, into = "XY", (0.0, 0.0), 0.0, "positive", "negative"
            p.title = "%s, %s" % (f["spec"], f["use"])
            if p.title in titles or p.title in OWNER:      # a number makes it unique, in every design
                base, k = p.title, 1 + sum(t.startswith(p.title) for t in titles)
                while "%s %d" % (base, k) in titles or "%s %d" % (base, k) in OWNER:
                    k += 1
                p.title = "%s %d" % (base, k)
            p.made = False
            titles.append(p.title)
            if f["kind"] == "nut":
                hexagon = [geo.polar(c, NUT[0] / math.sqrt(3.0), 60.0 * j) for j in range(6)]
                p.prism(plane, off, geo.rounded(hexagon, 0.0), NUT[1], "Nut", out, holes=[(c, 3.0)])
            else:
                length = spec_length(f["spec"])
                if f["kind"] == "flush":
                    p.disc(plane, off, c, 5.6, 1.3, "Countersunk head", into, taper=-45.0)
                else:
                    h0 = off
                    if f["washer"]:
                        p.disc(plane, off, c, WASHER[0], WASHER[1] * f["washer"], "Washer", out)
                        h0 = off + sgn * WASHER[1] * f["washer"]
                    p.disc(plane, h0, c, HEAD[0], HEAD[1], "Head", out)
                p.disc(plane, h0 if f["kind"] != "flush" else off, c, 2.5, length, "Shank", into)
            if not cardinal:
                ax_len = math.hypot(uy, ux)
                if ax_len > 1e-6:
                    ang_deg = math.degrees(math.acos(max(-1.0, min(1.0, uz))))
                    p.raw("solid.move", bodies=[p.title], angle=r4(ang_deg),
                          axis=[r4(-uy / ax_len), r4(ux / ax_len), 0.0],
                          origin=[0.0, 0.0, 0.0], name="Orient fastener")
                p.raw("solid.move", bodies=[p.title],
                      translate=[r4(f["pos"][0]), r4(f["pos"][1]), r4(f["pos"][2])],
                      name="Place fastener")
        p.raw("appearance.assign", bodies=titles, color=COLOURS[colour], name=colour)
        p.save()
        PARTS.append((p.name, "Screws on the %s" % host.replace("_", " "), "", True))
        OWNER.update({t: p.name for t in titles})
        SCREWED.append((host, p.name))
