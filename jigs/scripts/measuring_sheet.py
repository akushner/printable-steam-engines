"""A paper sheet for measuring a small part from a photo: a 1 mm grid, and markers a computer can find.

    python3 measuring_sheet.py          writes ../print/paper/measuring-sheet.pdf and measuring-sheet.json

Print it on US Letter at actual size (100 %, no "fit to page"), lay the part flat in the middle and take
a photo from straight above with all the markers in it. measure_photo.py then finds the markers, flattens
the photo to a true-scale picture of the sheet, and writes it out, so the part can be measured in mm.

The grid's lines are 1 mm apart both ways, numbered every 10 mm from its top-left corner: those are the
coordinates measure_photo.py uses (x to the right, y down the page). The markers are ArUco DICT_4X4_50
ids 10 to 15, so that they are not taken for the contour gauge's (ids 0 to 3). The .json beside the PDF
records where each marker's corners are, in the grid's mm.

Made with Google Chrome, like the guides (set CHROME if it is somewhere else)."""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lib"))
from guide_pages import CHROME          # noqa: E402

OUT = os.path.join(HERE, "..", "print", "paper")
BUILD = os.path.join(HERE, "build")
PAGE = (215.9, 279.4)           # US Letter, mm
GRID = (190.0, 240.0)           # the grid: width, height
G0 = ((PAGE[0] - GRID[0]) / 2, 19.7)    # its top-left corner on the page
MARK = 18.0                     # a marker's black square
CELL = MARK / 6                 # one of its cells; one cell of white goes round it too
INSET = 2.0                     # from the grid's edge to the marker's white surround
# inner 4 x 4 cells of each marker, row by row, 1 = white (from cv2.aruco.generateImageMarker)
IDS = {10: "1111100110010001", 11: "0001000110100111", 12: "0000111010110111",
       13: "0010101000001111", 14: "0010010010110001", 15: "0010011000111110"}


def places():
    """Where each marker's black square starts, in grid mm: the four corners and halfway down each side."""
    lo = INSET + CELL
    right, bottom = GRID[0] - lo - MARK, GRID[1] - lo - MARK
    mid = (GRID[1] - MARK) / 2
    return {10: (lo, lo), 11: (right, lo), 12: (right, mid), 13: (right, bottom), 14: (lo, bottom), 15: (lo, mid)}


def svg():
    out = []
    add = out.append
    gx, gy = G0

    def line(x1, y1, x2, y2, colour, width):
        add('<line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="%s" stroke-width="%.2f"/>'
            % (gx + x1, gy + y1, gx + x2, gy + y2, colour, width))

    def text(x, y, s, size=2.6, anchor="middle", weight="400", colour="#1d4f8c"):
        add('<text x="%.3f" y="%.3f" font-size="%.2f" text-anchor="%s" font-weight="%s" fill="%s" '
            'font-family="Helvetica, Arial, sans-serif">%s</text>' % (x, y, size, anchor, weight, colour, s))

    add('<rect x="0" y="0" width="%.1f" height="%.1f" fill="#ffffff"/>' % PAGE)
    for axis, n in ((0, int(GRID[0])), (1, int(GRID[1]))):
        for k in range(n + 1):
            colour, width = ("#2f6db5", 0.25) if k % 10 == 0 else ("#8fb6e0", 0.15) if k % 5 == 0 else ("#d3e3f3", 0.08)
            if axis == 0:
                line(k, 0, k, GRID[1], colour, width)
            else:
                line(0, k, GRID[0], k, colour, width)
    for k in range(0, int(GRID[0]) + 1, 10):        # numbers along the top and the bottom
        big = k % 50 == 0
        text(gx + k, gy - 1.6, k, 3.0 if big else 2.4, weight="700" if big else "400")
        text(gx + k, gy + GRID[1] + 3.6, k, 3.0 if big else 2.4, weight="700" if big else "400")
    for k in range(0, int(GRID[1]) + 1, 10):        # and down both sides
        big = k % 50 == 0
        size, weight = (3.0, "700") if big else (2.4, "400")
        text(gx - 1.2, gy + k + 0.9, k, size, "end", weight)
        text(gx + GRID[0] + 1.2, gy + k + 0.9, k, size, "start", weight)

    corners = {}
    for mid, (x0, y0) in places().items():
        corners[mid] = [[round(x, 3), round(y, 3)] for x, y in
                        ((x0, y0), (x0 + MARK, y0), (x0 + MARK, y0 + MARK), (x0, y0 + MARK))]   # ArUco order
        add('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="#ffffff"/>'
            % (gx + x0 - CELL, gy + y0 - CELL, MARK + 2 * CELL, MARK + 2 * CELL))
        add('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="#000000"/>' % (gx + x0, gy + y0, MARK, MARK))
        for k, bit in enumerate(IDS[mid]):
            if bit == "1":
                r, q = divmod(k, 4)
                add('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="#ffffff"/>'
                    % (gx + x0 + (q + 1) * CELL, gy + y0 + (r + 1) * CELL, CELL + 0.01, CELL + 0.01))

    text(PAGE[0] / 2, 9.0, "MEASURING SHEET: 1 mm grid", 4.2, weight="700", colour="#222222")
    text(PAGE[0] / 2, 14.0, "Print at actual size (100 %). Lay the part flat in the middle. Photo from straight "
         "above, 40 to 50 cm away, with all six black squares in it.", 2.6, colour="#444444")
    text(PAGE[0] / 2, gy + GRID[1] + 9.0, "Check the print: from the 0 line to the 100 line must measure "
         "100 mm with a ruler, across the sheet and down it.", 2.6, colour="#444444")
    body = "\n".join(out)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.1f %.1f">\n'
            '%s\n</svg>\n' % (PAGE[0], PAGE[1], PAGE[0], PAGE[1], body)), corners


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    picture, corners = svg()
    html = os.path.join(BUILD, "measuring-sheet.html")
    with open(html, "w") as f:
        f.write('<!doctype html><html><head><meta charset="utf-8"><style>@page { size: letter; margin: 0 } '
                'html, body { margin: 0 } svg { display: block }</style></head><body>%s</body></html>' % picture)
    pdf = os.path.join(OUT, "measuring-sheet.pdf")
    profile = os.path.join(BUILD, "chrome-profile")
    r = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-first-run",
                        "--user-data-dir=" + profile, "--no-pdf-header-footer",
                        "--print-to-pdf=" + pdf, "file://" + html], capture_output=True, text=True)
    shutil.rmtree(profile, ignore_errors=True)
    if r.returncode != 0 or not os.path.exists(pdf):
        raise SystemExit("Chrome did not print the sheet:\n" + r.stderr[-1500:])
    with open(os.path.join(OUT, "measuring-sheet.json"), "w") as f:
        json.dump({"about": "measuring-sheet.pdf: grid mm from its top-left corner, x right, y down",
                   "grid": GRID, "aruco_dictionary": "DICT_4X4_50", "marker_size": MARK,
                   "marker_corners": {str(k): v for k, v in sorted(corners.items())}}, f, indent=1)
        f.write("\n")
    print("wrote", os.path.relpath(pdf))


if __name__ == "__main__":
    main()
