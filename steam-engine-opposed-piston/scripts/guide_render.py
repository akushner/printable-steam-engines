"""Pictures for the build guide, drawn by solidcraft-cli from the saved assembly and part designs.

    python3 guide_render.py             every picture the guide needs, into build/guide/ (after build.sh)
    python3 guide_render.py web cap     only those steps (by id), to try a camera
    python3 guide_render.py heroes      only the pictures of the whole engine; "parts": only the parts

The steps, with the way each part is drawn pulled out, are in guide_steps.py. The drawing itself is
lib/guide_pictures.py, which the other models use too."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pictures as gp     # noqa: E402
from guide_steps import STEPS, twin     # noqa: E402

# The clear parts stay see-through when they are drawn pale, so that what is inside them shows
CLEAR = {"cyl_block": 0.4, "tube_r": 0.3, "tube_l": 0.3, "chest_cover": 0.4}


def heroes(occ):
    """(name, script, camera, width, height): the engine whole. None shows the screws for a board."""
    plain = gp.hidden(occ, lambda o: o == "foot_screws")
    no_wheel = gp.hidden(occ, lambda o: o in ("foot_screws", "flywheel", "tyre", "flywheel_weights", "flywheel_screws"))
    return [
        ("cover", plain, {"target": [0, 6, 66], "yaw": -0.5, "pitch": 0.25, "distance": 240}, 2100, 1900),
        ("engine_front", plain, {"target": [0, 4, 66], "yaw": -0.3, "pitch": 0.16, "distance": 240}, 1900, 1800),
        ("engine_rear", plain, {"target": [0, 10, 64], "yaw": 2.55, "pitch": 0.28, "distance": 245}, 1900, 1700),
        ("cylinder", plain, {"target": [0, -20, 112], "yaw": -0.35, "pitch": 0.3, "distance": 155}, 1700, 1000),
        ("crank", plain, {"target": [0, -20, 60], "yaw": -0.75, "pitch": 0.2, "distance": 120}, 1500, 1150),
        ("valve", no_wheel, {"target": [0, 22, 60], "yaw": 2.75, "pitch": 0.15, "distance": 155}, 1500, 1500),
    ]


if __name__ == "__main__":
    gp.setup(os.path.dirname(HERE), source=twin, clear=CLEAR)
    gp.main(STEPS, heroes)
