"""Pictures for the build guide, drawn by solidcraft-cli from the saved assembly and part designs.

    python3 guide_render.py            every picture the guide needs, into build/guide/
    python3 guide_render.py legs crank only those steps (by id), to try a camera

A step's picture shows what the step adds in its own colours, each part pulled out along the way it
goes in, with an orange arrow pointing home, and the parts fitted earlier drawn pale. Nothing is
saved back into the designs: the moves and the arrows live only in the script each picture runs.

The steps are in guide_steps.py. The drawing itself is lib/guide_pictures.py, which the other models'
guides use too."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pictures as gp  # noqa: E402
from guide_steps import ENGINE, GOVERNOR  # noqa: E402


def source(name):
    """A second copy of a part (gov_arm_2) is printed from the first one's file."""
    return name[:-2] if name.endswith("_2") else name


# --- the whole-engine pictures --------------------------------------------------------------------------

def heroes(occ):
    """(name, script, camera, w, h)"""
    # the screws that go down into a board are left out of every one: the engine is drawn standing free
    eng = gp.hidden(occ, lambda o: o.startswith("gov_") or o == "base_screws")
    all_ = gp.hidden(occ, lambda o: o == "base_screws")
    return [
        ("cover", all_, {"target": [-100, 14, 70], "yaw": -0.52, "pitch": 0.3, "distance": 330}, 2400, 1500),
        ("engine_front", eng, {"target": [-97, 0, 66], "yaw": -0.42, "pitch": 0.26, "distance": 280}, 2000, 1150),
        ("engine_rear", eng, {"target": [-97, 8, 64], "yaw": 2.65, "pitch": 0.3, "distance": 280}, 2000, 1150),
        ("with_governor_rear", all_, {"target": [-95, 18, 74], "yaw": 2.55, "pitch": 0.3, "distance": 340}, 2000, 1150),
        ("governor", all_, {"target": [-122, 45, 98], "yaw": 2.5, "pitch": 0.22, "distance": 200}, 1400, 1300),
        ("cylinder_front", eng, {"target": [-188, 0, 84], "yaw": 0, "pitch": 0, "distance": 100}, 1300, 1150),
        ("valve_gear", eng, {"target": [-62, -6, 86], "yaw": -0.35, "pitch": 0.22, "distance": 160}, 1700, 1100),
        # the rear pedestal slid back out of its slot, the way it comes out to fit a belt
        ("drive", eng + gp.slid(occ, ["pedestal_rear", "bearing_rear", "pedestal_rear_screws"], [0, 40, 0]),
         {"target": [0, 34, 62], "yaw": -2.35, "pitch": 0.3, "distance": 230}, 1600, 1150),
    ]


if __name__ == "__main__":
    gp.setup(os.path.dirname(HERE), manifests=("plates.json", "plates_governor.json"), source=source)
    gp.main(ENGINE + GOVERNOR, heroes)
