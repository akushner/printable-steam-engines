"""Render every SolidCraft picture needed by docs/BUILD_GUIDE.pdf into scripts/build/guide/.

    python3 guide_render.py             every picture (heroes, part thumbnails, all 18 steps)
    python3 guide_render.py b_wheel     only specific step(s) by id
    python3 guide_render.py heroes      only the hero views; "parts" for part thumbnails only
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
import guide_pictures as gp  # noqa: E402
from guide_steps import STEPS, source  # noqa: E402

CLEAR = {"cover_front": 0.35}


def heroes(occ):
    """Hero pictures of the assembled 2x Eccentric-Piston Steam Engine on its Victorian stand & sub-base."""
    plain = gp.hidden(occ, lambda o: o == "sub_base_screws")
    return [
        ("cover", plain, {"target": [14, 60, 74], "yaw": -0.62, "pitch": 0.22, "distance": 495}, 2100, 1850),
        ("engine_front", plain, {"target": [16, 20, 76], "yaw": -0.18, "pitch": 0.14, "distance": 495}, 1900, 1800),
        ("engine_rear", plain, {"target": [14, 72, 74], "yaw": 2.48, "pitch": 0.26, "distance": 510}, 1900, 1700),
        ("valve", plain, {"target": [54, 24, 122], "yaw": -0.45, "pitch": 0.16, "distance": 285}, 1500, 1500),
    ]


if __name__ == "__main__":
    gp.setup(os.path.dirname(HERE), source=source, clear=CLEAR)
    gp.main(STEPS, heroes)
