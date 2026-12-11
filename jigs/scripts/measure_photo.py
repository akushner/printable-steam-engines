"""Flatten a photo of the measuring sheet into a true-scale picture of it, to measure a part in mm.

    /opt/homebrew/bin/python3 measure_photo.py PHOTO [--px-per-mm 10] [--crop X0,Y0,X1,Y1]

Needs OpenCV with its ArUco module (Homebrew's python3 has it). Finds the sheet's markers (any four
corners will do: one marker is enough, more is better), works out how the photo is tilted, and writes
PHOTO_flat.png: the sheet seen from straight above, PX pixels to the mm, with its top-left corner at the
grid's 0, 0. So a point at pixel (u, v) is at (u / PX, v / PX) mm on the grid, plus the crop's corner.

--crop takes a region in grid mm, to look closer at the part (try --px-per-mm 40).

It prints how well the markers agree with each other, in mm, and says to take the photo again if they
disagree by more than half a millimetre: the photo is blurred, the sheet is not flat, or the camera's lens
bends the picture. It cannot tell whether the sheet was printed at the wrong size:
check the 100 mm with a ruler, as the sheet says.

Parallax: anything standing up off the paper is drawn bigger and pushed outward from the middle of the
photo, by about its height times its distance from the middle, divided by the camera's height. Measure a
part where it touches the paper."""
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "print", "paper", "measuring-sheet.json")
GOOD = 0.5          # mm: markers that disagree by more than this make a photo not worth measuring


def main(argv):
    if not argv or argv[0].startswith("-"):
        raise SystemExit(__doc__.split("\n\n")[1])
    photo, px, crop = argv[0], 10.0, None
    rest = argv[1:]
    while rest:
        flag = rest.pop(0)
        if flag == "--px-per-mm":
            px = float(rest.pop(0))
        elif flag == "--crop":
            crop = [float(v) for v in rest.pop(0).split(",")]
        else:
            raise SystemExit("measure_photo.py: unknown option %s" % flag)
    with open(SHEET) as f:
        sheet = json.load(f)
    image = cv2.imread(photo)
    if image is None:
        raise SystemExit("could not read %s" % photo)
    finder = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50),
                                     cv2.aruco.DetectorParameters())
    found, ids, _ = finder.detectMarkers(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY))
    known = sheet["marker_corners"]
    photo_pts, sheet_pts, names = [], [], []
    for c, i in zip(found, [] if ids is None else ids.flatten()):
        if str(int(i)) in known:
            photo_pts += c.reshape(4, 2).tolist()
            sheet_pts += known[str(int(i))]
            names.append(int(i))
    if not names:
        raise SystemExit("no markers of the measuring sheet found in %s" % photo)
    photo_pts, sheet_pts = np.float32(photo_pts), np.float32(sheet_pts)
    to_sheet, _ = cv2.findHomography(photo_pts, sheet_pts, 0)
    back = cv2.perspectiveTransform(photo_pts.reshape(-1, 1, 2), to_sheet).reshape(-1, 2)
    error = np.linalg.norm(back - sheet_pts, axis=1)
    side = np.linalg.norm(photo_pts[1] - photo_pts[0])
    print("markers found: %s (of %d)" % (" ".join(map(str, sorted(names))), len(known)))
    print("how well they agree: mean %.2f mm, worst %.2f mm" % (error.mean(), error.max()))
    worst = {m: error[4 * k:4 * k + 4].max() for k, m in enumerate(names)}
    print("worst corner of each marker: " + ", ".join("%d: %.2f" % (m, worst[m]) for m in sorted(worst)))
    if error.max() > GOOD:
        print("TAKE IT AGAIN: the markers disagree by more than %.1f mm. Usually the photo is blurred (hold "
              "still, more light), or the sheet is not lying flat, or a marker is at the very edge of the "
              "photo." % GOOD)
    print("the photo has about %.1f pixels to the mm" % (side / sheet["marker_size"]))
    x0, y0, x1, y1 = crop or (0.0, 0.0, sheet["grid"][0], sheet["grid"][1])
    move = np.array([[px, 0, -x0 * px], [0, px, -y0 * px], [0, 0, 1]], dtype=np.float64)
    size = (int(round((x1 - x0) * px)), int(round((y1 - y0) * px)))
    flat = cv2.warpPerspective(image, move @ to_sheet, size, flags=cv2.INTER_CUBIC)
    out = os.path.splitext(photo)[0] + "_flat.png"
    cv2.imwrite(out, flat)
    print("wrote %s: %d x %d pixels, %g to the mm, its corner at grid (%g, %g) mm" % (out, size[0], size[1], px, x0, y0))


if __name__ == "__main__":
    main(sys.argv[1:])
