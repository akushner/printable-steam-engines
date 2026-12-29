"""Bedside device holder plan: Pixel 9 Pro XL + Pixel 10 Pro XL (in overmolded cases)
plus modular Samsung Galaxy Tab S11 (11") dock and wood-screw drill template.

World axes:
  X = across the bedstand face (left to right)
  Y = out from the wooden bedstand wall (+Y = toward the room/front, Y = 0 = bedstand face)
  Z = up from the print bed (Z = 0 = cradle bottom resting on print bed!)

All dimensions are parametric so exact caliper values (especially for the Tab S11 case)
can be adjusted in one place and rebuilt cleanly.
"""
import math

import geo
from solidcraft import OWNER, PARTS, Part, Sym, fastener, param, r4, spec_length  # noqa: F401

# ------------------------------------------------------------------ Device dimensions (with overmolded cases)
# Pixel 9 Pro XL & Pixel 10 Pro XL bare: 76.6 x 162.8 x 8.5 mm
# With rugged/overmolded case (e.g. OtterBox / Spigen Tough Armor): ~82.5 x 168 x 14.5 mm
PHONE_BAY_W = param("phone_bay_w", 86.0, "internal width per phone bay (fits Pixel 9/10 Pro XL in overmolded case)")
PHONE_BAY_D = param("phone_bay_d", 17.5, "internal depth per phone bay (fits rugged overmolded case + camera bar)")
PHONE_H_TOTAL = 168.0
CRADLE_H = param("cradle_h", 56.0, "cradle height (~1/3 of 168 mm cased phone -> 2/3 visible!)")

# Front vertical charging-cord gap (v2: widened from 18 mm -> 32 mm for effortless USB-C plug-in + driver access!)
CORD_GAP_W = param("cord_gap_w", 32.0, "wide vertical front slot (32 mm / 1.26 in) for plugging in USB-C cord & straight driver access")
FLOOR_SLOT_W = param("floor_slot_w", 30.0, "open floor slot beneath USB-C port so cord drops cleanly through")

# Structural walls & mounting
BACK_WALL_T = param("back_wall_t", 6.0, "back mounting flange thickness against wooden bedstand")
SIDE_WALL_T = param("side_wall_t", 4.5, "outer side wall thickness")
DIVIDER_T = param("divider_t", 5.0, "center divider wall between Pixel 9 and Pixel 10 bays")
FRONT_WALL_T = param("front_wall_t", 4.0, "front retaining lip thickness")
FLOOR_T = param("floor_t", 5.0, "bottom floor thickness supporting phone weight")
BAY_PITCH_X = float(PHONE_BAY_W) + float(DIVIDER_T)
DUAL_W = 2.0 * float(PHONE_BAY_W) + 2.0 * float(SIDE_WALL_T) + float(DIVIDER_T)
DUAL_D = float(BACK_WALL_T) + float(PHONE_BAY_D) + float(FRONT_WALL_T)

# #6 x 1" flathead wood screws into wooden bedstand (per user review: #6, not #8/#12;
# shank 3.5 mm -> 3.9 mm clearance, flat head up to ~8.4 mm -> 8.4 mm countersink)
WOOD_SCREW_CLR = 3.9
WOOD_SCREW_HEAD = 8.4
WOOD_SCREW_PILOT = 2.8  # 7/64 in pilot for #6 in bedstand wood (drill template guides)
DUAL_SCREW_Z_HI = 42.0   # both HI & LO sit directly inside each bay's open 32 mm front gap -> 100% straight screwdriver access!
DUAL_SCREW_Z_LO = 19.0

# Samsung Galaxy Tab S11 (11") bare: 253.8 x 165.3 x 5.5 mm
# Portrait orientation in case (measured ~190 x 20 mm!) held by bottom 1/3 (~58 mm tall)
TAB_BAY_W = param("tab_bay_w", 190.0, "internal width for Samsung Galaxy Tab S11 (portrait in case)")
TAB_BAY_D = param("tab_bay_d", 20.0, "internal depth for Tab S11 in protective case")
TAB_CRADLE_H = param("tab_cradle_h", 58.0, "bottom ~1/3 height for Tab S11")
TAB_CORD_GAP_W = param("tab_cord_gap_w", 30.0, "front USB-C charging slot for Tab S11")
TAB_W = float(TAB_BAY_W) + 2.0 * float(SIDE_WALL_T)
TAB_D = float(BACK_WALL_T) + float(TAB_BAY_D) + float(FRONT_WALL_T)

# Optional front USB-C cord-keeper clip (parks 2 USB-C plugs at fingertip reach)
CLIP_W = 44.0
CLIP_D = 16.0
CLIP_H = 14.0
CABLE_SLOT_NECK = 3.6
CABLE_BORE_D = 5.6

COLOURS = {
    "slate": "#4f5966",
    "warm_grey": "#8d96a0",
    "accent": "#2b7a78",
    "brass": "#c9a227",
}
