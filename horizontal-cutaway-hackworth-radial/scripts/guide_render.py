"""Render all step pictures, hero shots, and part thumbnails for Option B's BUILD_GUIDE.pdf.

    python3 guide_render.py             render everything into build/guide/
    python3 guide_render.py stand guide render specific steps by id
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pictures as gp  # noqa: E402
from guide_steps import STEPS  # noqa: E402

CLEAR = {"glass": 0.25}


def heroes(occ):
    plain = gp.hidden(occ, lambda o: o == "base_screws")
    return [
        ("cover", plain, {"target": [-78, 10, 76], "yaw": -0.42, "pitch": 0.28, "distance": 255}, 2100, 1450),
        ("engine_front", plain, {"target": [-78, 0, 82], "yaw": 0.0, "pitch": 0.04, "distance": 265}, 1900, 1200),
        ("engine_rear", plain, {"target": [-78, 10, 76], "yaw": 2.65, "pitch": 0.28, "distance": 255}, 1900, 1200),
        ("valve_gear", plain, {"target": [-46, -6, 100], "yaw": -0.25, "pitch": 0.18, "distance": 155}, 1600, 1100),
        ("cylinder", plain, {"target": [-160, 0, 86], "yaw": -0.32, "pitch": 0.18, "distance": 130}, 1500, 1150),
    ]


if __name__ == "__main__":
    gp.setup(os.path.dirname(HERE), clear=CLEAR)
    gp.main(STEPS, heroes)
