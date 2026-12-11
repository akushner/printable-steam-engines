"""The tube jig's pictures.

    python3 tube_jig_picture.py ../snapshots/tube_jig.png 1400 1100         the jig at work
    python3 tube_jig_picture.py ../snapshots/tube_jig_pad.png 800 520 --pad     the pad by itself
    python3 tube_jig_picture.py OUT.png 1300 1000 --transparent --facts     for a model's build guide

The jig at work: the jig's design with a length of tube in it, a razor saw part-way through a cut in the
longer slot, the pad on the tube and the clamp screw down on it. The pad sits under the arch, where it
could not be seen, so the picture has the near half of the arch cut away, and drawn faintly where it was.
The design itself is not changed. The saw is drawn as a blade 4 1/2 in long, as thick and as deep under
its stiff back as the deepest blade the jig is made for, and see-through, so that the engraving behind
it shows.

--transparent leaves the background out, for a guide's page. --facts writes OUT.json beside the picture:
the numbers a guide's words about the jig need, so that a guide does not have to type them.

render.sh draws the jig at work and the pad this way, and the top view with the CLI. Run after build.sh,
which makes the designs."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
# The picture's numbers have to be the designs' own. build.sh notes the fits it built them with: those are
# used here, whatever FITS says now (a model's guide may be run with the model's fits).
USED = os.path.join(HERE, "build", "fits_used")
if os.path.exists(USED):
    with open(USED) as f:
        used = f.read().strip()
    if used:
        os.environ["FITS"] = used
    else:
        os.environ.pop("FITS", None)
import tube_jig as jig          # noqa: E402

BLADE = (jig.BLADE_T, 114.0, jig.BLADE_DEEP)    # thick, long, deep under the back
TEETH = 9.0                             # where the picture has the blade's edge, above the tube's axis
STOCK = 115.0                           # the length of tube drawn
PAD_COLOUR = "#e8862e"
# from far enough round to the front, and high enough, for neither the arch nor the saw to hide the engraving
CAMERA = {"target": [jig.J[0] + 42.0, jig.J[1], 28.0], "yaw": -0.4, "pitch": 0.72, "distance": 185}
LOOKS = ["Tube:color=#cfe8f3,opacity=0.45", "Saw blade:color=#c9ced3,opacity=0.35", "Saw back:color=#b08d3c",
         "Clamp screw:color=#3a3d42", "Clamp screw head:color=#3a3d42", "Tube jig pad:color=" + PAD_COLOUR,
         "Arch, cut away:color=#c8ccd0,opacity=0.2"]
DESIGN = os.path.join(HERE, "..", "solidcraft", "tube_jig.solidcraft")
PAD = os.path.join(HERE, "..", "solidcraft", "tube_jig_pad.solidcraft")     # modelled where it works


def cylinder(name, radius, height, base, axis):
    return {"command": "solid.cylinder", "params": {"radius": radius, "height": height, "base": base, "axis": axis,
                                                    "body_name": name, "operation": "new_body"}}


def box(name, corner, size):
    return {"command": "solid.box", "params": {"corner": corner, "length": size[0], "width": size[1], "height": size[2],
                                               "body_name": name, "operation": "new_body"}}


def cut(target, tool):
    return {"command": "solid.combine", "params": {"target": target, "tools": [tool], "operation": "cut"}}


def keep(target, tool):
    """What the target shares with the tool; the tool stays as it is."""
    return {"command": "solid.combine", "params": {"target": target, "tools": [tool], "operation": "intersect",
                                                   "keep_tools": True}}


def commands():
    """The tube, lying against the stop; the saw, in the longer slot; the pad, and the screw down in its
    cone; and the near half of the arch taken away, from where its roof begins to the block's end, to show
    them. What is taken away is drawn again as a faint body of its own, so that the cut is not taken for
    the jig's real shape."""
    x0, yc = jig.J
    zc = jig.AXIS_Z
    edge = zc + TEETH
    slot = float(jig.SLOT)
    seat = zc + jig.R_TUBE + jig.PAD_T - jig.TIP_DOWN        # where the screw's end sits, a little way into the cone
    side = jig.R_TUBE + jig.CLEAR                            # the channel's sides, from the axis
    arch = jig.CUT_X + slot + jig.ARCH[0]                    # where the arch begins
    eaves = zc + jig.ROOF - side                             # where the arch's roof meets the channel's sides
    away = (jig.WASTE - jig.ARCH[0] + 1.0, side + jig.WALL + 1.0, jig.ARCH_TOP + 1.0 - (eaves - zc))
    return [{"command": "component.insert_design", "params": {"path": PAD, "name": "tube_jig_pad", "parent": "root"}},
            {"command": "component.activate", "params": {"component": "root"}},
            # a hair inside the cut on three sides: the kernel refuses faces that lie exactly on one another
            box("Arch, cut away", [arch + 0.02, yc - away[1], eaves + 0.02], (away[0], away[1] - 0.02, away[2])),
            keep("Arch, cut away", "Tube cutting jig"),
            box("Cut away", [arch, yc - away[1], eaves], away), cut("Tube cutting jig", "Cut away"),
            cylinder("Tube", jig.R_TUBE, STOCK, [x0, yc, zc], [1, 0, 0]),
            cylinder("Tube bore", jig.TUBE_ID / 2, STOCK + 2.0, [x0 - 1.0, yc, zc], [1, 0, 0]), cut("Tube", "Tube bore"),
            box("Saw blade", [jig.CUT_X + (slot - BLADE[0]) / 2, yc - BLADE[1] / 2, edge], BLADE),
            box("Saw back", [jig.CUT_X + slot / 2 - 1.15, yc - BLADE[1] / 2, edge + BLADE[2]], (2.3, BLADE[1], 6.0)),
            cylinder("Clamp screw", 2.0, jig.SCREW, [jig.SCREW_X, yc, seat], [0, 0, 1]),
            cylinder("Clamp screw head", 3.5, 4.0, [jig.SCREW_X, yc, seat + jig.SCREW], [0, 0, 1])]


def snapshot(args, out, camera, width, height, transparent, looks):
    cmd = [os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli"), "snapshot"] + args + [
        "--out", out, "--camera", json.dumps(camera), "--width", str(width), "--height", str(height),
        "--no-grid", "--no-axes"]
    if transparent:
        cmd += ["--transparent", "--quality", "fine"]
    for look in looks:
        cmd += ["--body", look]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("the tube jig's picture failed (were the designs built from these numbers? run build.sh "
                         "again):\n" + (r.stdout + r.stderr)[-1500:])
    return out


def draw(out, width, height, transparent=False):
    """The jig at work."""
    script = os.path.join(HERE, "build", "tube_jig_picture.json")
    os.makedirs(os.path.dirname(script), exist_ok=True)     # a fresh copy of the repository has no build folder
    with open(script, "w") as f:
        json.dump({"commands": commands()}, f, indent=1)
    return snapshot([script, "--in", DESIGN], out, CAMERA, width, height, transparent, LOOKS)


def draw_pad(out, width, height, transparent=False):
    """The pad by itself, from above: the cone for the screw's end on top, and the curve that sits on the tube."""
    low = jig.AXIS_Z + (jig.R_TUBE ** 2 - jig.PAD_HALF ** 2) ** 0.5     # where its edges meet the tube
    top = jig.AXIS_Z + jig.R_TUBE + jig.PAD_T
    camera = {"target": [jig.SCREW_X, jig.J[1], round(0.5 * (low + top), 2)], "yaw": -0.55, "pitch": 0.5, "distance": 36}
    return snapshot([PAD], out, camera, width, height, transparent, ["Tube jig pad:color=" + PAD_COLOUR])


def facts(out):
    """What a guide says about the jig: what is engraved at the longer slot, and how much tube to start with
    for the pump's one piece."""
    with open(os.path.splitext(out)[0] + ".json", "w") as f:
        json.dump({"marked": jig.LONG_WORDS, "stock": jig.STOCK_LONG}, f)


if __name__ == "__main__":
    if len(sys.argv) < 4 or not (sys.argv[2].isdigit() and sys.argv[3].isdigit()):
        raise SystemExit(__doc__.split("\n\n")[1])
    flags = set(sys.argv[4:])
    unknown = flags - {"--transparent", "--pad", "--facts"}
    if unknown:
        raise SystemExit("tube_jig_picture.py: unknown option %s" % " ".join(sorted(unknown)))
    (draw_pad if "--pad" in flags else draw)(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), "--transparent" in flags)
    if "--facts" in flags:
        facts(sys.argv[1])
