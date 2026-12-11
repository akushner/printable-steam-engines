"""Pictures for the build guide, drawn by solidcraft-cli from the part designs.

    python3 guide_render.py             every picture the guide needs, into build/guide/ (after build.sh)
    python3 guide_render.py tube head   only those steps (by id), to try a camera
    python3 guide_render.py heroes      only the pictures of the whole pump; "parts": only the parts;
                                        "jig": only the tube jig's

The steps, with the way each part is drawn pulled out, are in guide_steps.py. The drawing itself is
lib/guide_pictures.py, which the other models use too.

The pump's own assembly leaves out the tank's fitting, which sits on a bottle and not on the pump. The
guide shows that being put together as well, so its pictures are drawn from an assembly of their own,
build/guide/assembly.solidcraft: every part of the pump and of the tank's fitting, each where it was
modelled (the fitting is modelled off to the pump's right). Only the tank's nut is moved: up the stem
to where it sits once it is tight against a bottle's cap. Nothing in solidcraft/ is changed."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pictures as gp     # noqa: E402
from guide_steps import NUT_UP, STEPS, TANK, twin     # noqa: E402

MODEL = os.path.dirname(HERE)
GUIDE = os.path.join(HERE, "build", "guide")
ASSEMBLY = (os.path.join(GUIDE, "assembly.json"), os.path.join(GUIDE, "assembly.solidcraft"))

# The clear parts stay see-through when they are drawn pale, so that what is inside them shows
CLEAR = {"tube": 0.3, "foot": 0.5, "head": 0.5, "head_cover": 0.5, "tank_manifold": 0.5}


def assembly():
    """Write and build the guide's own assembly: the pump's parts, then the tank's."""
    with open(os.path.join(HERE, "build", "assembly.json")) as f:
        names = [c["params"]["name"] for c in json.load(f)["commands"] if c["command"] == "component.insert_design"]
    script, design = ASSEMBLY
    os.makedirs(GUIDE, exist_ok=True)
    cmds = []
    for n in names + TANK:
        params = {"path": os.path.join(MODEL, "solidcraft", n + ".solidcraft"), "name": n, "parent": "root"}
        if n == "tank_nut":
            params["translate"] = [0.0, 0.0, NUT_UP]
        cmds.append({"command": "component.insert_design", "params": params})
    with open(script, "w") as f:
        json.dump({"commands": cmds}, f, indent=1)
    if os.path.exists(design):      # saved over, the old one would be left behind as a .bak
        os.remove(design)
    r = subprocess.run([gp.CLI, "run", script, "--save", design, "--quiet"], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("the guide's assembly did not build:\n" + (r.stdout + r.stderr)[-1500:])


def all_fitted(occ):
    """Stop if a body of the assembly is fitted by no step: its picture would leave it out without a word,
    and so would the list of what the step needs. A screw added to the model is the likely case."""
    fitted = set()
    for step in STEPS:
        for key in step["new"]:
            fitted.update(gp.resolve(occ, key))
    missing = sorted("%s: %s" % (o, b) for o in occ for b in occ[o]["bodies"] if (o, b) not in fitted)
    if missing:
        raise SystemExit("no step in guide_steps.py fits these:\n  " + "\n  ".join(missing))


def heroes(occ):
    """(name, script, camera, width, height): the pump whole, without the tank's fitting and without
    the screws under the base."""
    plain = gp.hidden(occ, lambda o: o in TANK or o == "base_screws")
    return [
        ("cover", plain, {"target": [0, 10, 80], "yaw": -0.55, "pitch": 0.28, "distance": 330}, 1900, 2100),
        ("pump_front", plain, {"target": [0, 10, 80], "yaw": -0.4, "pitch": 0.2, "distance": 330}, 1700, 1900),
        ("pump_rear", plain, {"target": [0, 14, 78], "yaw": 2.5, "pitch": 0.3, "distance": 330}, 1800, 1900),
    ]


def jig():
    """The tube jig at work, for the page of gauges. The jig is not the pump's: it is in the repository's
    jigs folder, whose own script draws it, and writes jig.json beside the picture: what the page says of
    the jig in numbers."""
    out = os.path.join(GUIDE, "jig.png")
    r = subprocess.run([sys.executable, "-B", os.path.join(MODEL, "..", "jigs", "scripts", "tube_jig_picture.py"), out,
                        str(round(1300 * gp.SCALE)), str(round(1000 * gp.SCALE)), "--transparent", "--facts"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("the tube jig's picture failed (run jigs/scripts/build.sh first):\n" + (r.stdout + r.stderr)[-1200:])
    gp.crop(out, round(24 * gp.SCALE))
    print("ok   ", os.path.relpath(out, GUIDE))


if __name__ == "__main__":
    assembly()
    gp.setup(MODEL, source=twin, clear=CLEAR, assembly=ASSEMBLY)
    gp.main(STEPS, heroes, check=all_fitted)
    if not sys.argv[1:] or "jig" in sys.argv[1:]:
        jig()
