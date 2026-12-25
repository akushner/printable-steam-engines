# Jigs

Printed tools for building the models in this repository. A jig is not part of any model, so the jigs
have this folder and a print project of their own, `print/jigs-A1.3mf`, with a plate for each jig.

| Jig | What it is for |
|---|---|
| [Tube cutting jig](#tube-cutting-jig) | cutting the clear 30 mm tube square and to length: 42 mm for the [air compressor](../air-compressor/), 35 mm for the [opposed piston engine](../steam-engine-opposed-piston/) |
| [Gasket templates](#gasket-templates) | cutting the [air compressor](../air-compressor/)'s valve sheet and tank gasket from rubber sheet |
| [Measuring sheet](#measuring-sheet) (paper) | measuring a small part, such as a sensor's circuit board, from a photo |

## Tube cutting jig

![The tube jig at work, with the near half of its arch cut away to show the pad under the screw](snapshots/tube_jig.png)

A block that holds the tube while a razor saw cuts it square and to length, and a small pad for its
screw to press on. The block is 75 × 71 × 53 mm. Both print without supports, on one plate: about
1 3/4 hours and 62 g of PLA by the slicer's estimate (they share the jigs' plate with the gasket
templates, which bring it to about 2 hours and 67 g). Neither has been printed or tried yet. The pad
is small: watch its first layer go down, and print it again if it comes loose.

The picture has the near half of the arch cut away, to show the orange pad under the screw. The
jig itself is whole there, as the picture from above shows.

The tube lies in a channel with a V-shaped floor, its end against a stop. Two slots, 0.5 mm wide,
cross the channel and guide the blade on both sides of the tube:

| Slot | From the stop | It cuts |
|---|---|---|
| marked **35 mm** | 35 mm | the opposed piston engine's two tube halves |
| marked **42** | 41.9 mm | the air compressor's cylinder, which its documents give as 42 mm, to the whole millimetre |

Each length is engraved beside its own slot, and the tube's size, 30 mm OD, on the other side of
the channel.

![The jig from above: the two slots and the engraving](snapshots/tube_jig_top.png)

The saw's stiff back comes down on the top of the channel's sides, 20 mm above the tube's middle,
and that stops the blade before it reaches the far wall of the tube. An M4 × 20 socket cap screw in
the arch beyond the slots keeps the tube from turning. It does not press on the tube itself: the pad
sits on the tube under the arch, curved side down, and the screw's tip sits in the cone in the pad's
top. The tube under the screw is not waste. Pushed up to the stop for the next cut, it ends up 20 to
28 mm from the end of the next piece, where a bare screw would leave its mark.

![The pad: the cone for the screw's tip on top, and curved underneath to sit on the tube](snapshots/tube_jig_pad.png)

You need a razor saw, one M4 × 20 socket cap screw, and four #4 flathead wood screws, 1/2" or
longer, with a board, or two clamps. The tube has to run right under the pad, to about 68 mm from
the stop, for the screw to hold it. So start with 75 mm of tube or more for the pump's one piece,
and 110 mm or more for the engine's two halves. A little more leaves some tube sticking out of the
jig to hold on the last cut.

- **The saw.** A razor saw with a stiff back and a blade thinner than the slots, such as one 0.25 mm
  (0.010") thick. The blade needs 8 mm or more below its back, and at 8 mm it takes eight cuts or
  more. One 3/4" deep cuts almost to the tube's middle each time. One 7/16" deep cuts through the
  wall for about a quarter of the way round.
- **Getting it ready.** Run an M4 tap through the hole in the arch, or let the screw cut its own
  thread. Then turn the screw back until its tip is up inside the arch, out of the tube's way. Hold
  the jig down: the wood screws through its corners into a board, or a clamp on each side. If a slot
  has printed too tight for the blade, saw down through it once.
- **Squaring the tube's end.** Slide the tube in from the open end until its end is a few
  millimetres past the slot you will use. Lay the pad on the tube between the longer slot and the
  arch, curved side down, and slide it along the tube under the arch until it is in the middle,
  with about 1 mm of the arch beyond each end of it (look in from both sides). Turn the screw down:
  it finds the cone. Tighten it gently, only enough to stop the tube turning. Saw right round as in
  "Cutting to length" below, from "Saw in the slot" on, but leave the tube's end where it is: do not
  let the tube slide along as you turn it. Then lift out the ring you cut off: left in the channel,
  it would keep the tube from reaching the stop, and the next piece would come out short.
- **Cutting to length.** Loosen the screw half a turn, push the squared end against the stop, and
  tighten the screw gently. Saw in the slot with your length beside it, with light strokes, until
  the saw's back touches down. Keep the blade against the side of the slot away from the stop each
  time: the end then comes out flat, and the piece a little long, which leaves room to smooth it.
  Loosen the screw half a turn, no more: its tip should then still be in the pad's cone, and keep
  the pad in its place. Turn the tube, keeping its end against the stop: about a third of a turn
  with the deeper blade, a fifth of a turn with the shallower one. Tighten the screw and saw again.
  Go on until the piece comes free: three cuts or more with the deeper blade, five or more with the
  shallower one. For the engine's second half, lift the first one out and go on from the start of
  this step: the end the saw left is already square, so do not square it again.
- **The piece** comes out up to a quarter of a millimetre longer than its slot is from the stop (the
  slot is 0.5 mm wide, the blade 0.25 mm): 41.9 to 42.15 mm, or 35 to 35.25 mm. Both are
  inside what the models allow: 40 to 42.5 mm for the pump's tube, and 34.5 to 35.5 mm for the
  engine's halves. Smooth the ends lightly and bevel one, as each model's guide says.

## Gasket templates

![The valve sheet's template from above: the two U slots, the stop holes at their ends, the four screw holes and the engraving](snapshots/valve_sheet_template.png)

Printed stand-ins for the paper templates in the air compressor's build guide, for cutting its valve
sheet and its tank gasket from solid rubber sheet (see the compressor's README, "A valve sheet cut
from rubber"). Both are 2 mm thick and print flat, engraving up, without supports. By themselves they
take about 20 minutes and 5 g of PLA. They have not been tried yet.

- **Valve sheet template**, 42 × 41 mm: the sheet's own outline and screw holes, a 1 mm slot for each
  tongue's U, and a 1.5 mm hole at each end of a U where the cut is to stop. The slots follow the
  middle of the printed sheet's slits. It is engraved VALVE SHEET at the back, and FRONT along the
  edge that goes to the front of the pump, by the tongues' roots.
- **Tank gasket template**, a ring 30 mm across with a 12.5 mm hole, engraved TANK GASKET.

To cut a valve sheet:

1. Lay the rubber on a cutting board and the template on it, engraving up. A strip of double-sided
   tape under the template, or a dab of glue stick, keeps it from creeping.
2. Mark the four screw holes and the four stop holes through the template with a fine pen. Punch
   the stop holes first if you have a punch that small: a cut that ends in a hole tears on less.
3. With a new blade in a craft knife, held upright, run it down each slot from the root end to the
   corner, round the tip, and back to the other root end: two or three light passes rather than one
   hard one. Keep the blade against the same side of the slot all the way round.
4. Cut round the outside of the template, the blade upright against its edge.
5. Punch the four screw holes (3 mm or 1/8 in), or cut a small cross for each. Each tongue must lift
   freely along its three cut sides: cut again where it holds.

The ring goes the same way: round its outside, then round its hole with the knife's point.

The sizes are read from the compressor's own plan (`scripts/layout.py`, and `tank.py` and `guide.py`
for the gasket and the stop holes), so after a change there, build the jigs again. To change the
slots' width, put `"jig_knife_slot"` in `fits.json` (see below).

## Measuring sheet

`print/paper/measuring-sheet.pdf` is one page of US Letter: a grid with lines 1 mm apart both ways,
numbered every 10 mm, and six black squares (markers) that a computer can find in a photo. It is for
measuring a small flat part, such as a circuit board, when the holder for it has to be drawn.

1. Print it at actual size (100 %, not "fit to page"). With a ruler, check that the 0 line to the
   100 line measures 100 mm, across the sheet and down it.
2. Lay the part flat in the middle. Take a photo from straight above, 40 to 50 cm away (zoom in a
   little rather than going closer), with all six squares in it.
3. `/opt/homebrew/bin/python3 scripts/measure_photo.py PHOTO.jpg` writes `PHOTO_flat.png`: the sheet
   seen from straight above, 10 pixels to the mm, so a part can be measured on it in mm. Add
   `--px-per-mm 40 --crop X0,Y0,X1,Y1` (in the grid's mm) to look closer at one place. It needs
   OpenCV, which Homebrew's Python has.

Anything standing up off the paper looks bigger in the photo, and is pushed outward from the photo's
middle: by about its height times its distance from the middle, divided by the camera's height. At
45 cm, a board's edge 1.6 mm up and 2 cm from the middle moves less than 0.1 mm; the top of a part
8 mm tall moves about 0.4 mm. So measure a part where it meets the paper, and take heights from a photo
from the side. On a test photo (tilted, blurred and squeezed into a JPEG), the markers agreed to
0.1 mm on average.

`scripts/measuring_sheet.py` makes the sheet again, with Google Chrome; `measuring-sheet.json` beside
it records where each marker is.

## Changing a jig, and adding one

The tube jig is `scripts/tube_jig.py`, and the gasket templates are `scripts/gasket_templates.py`. The tube's size and the two lengths are not written there: the
script reads them from the two models' own plans (`scripts/layout.py` in each model's folder), so the
jig follows the models. It does so only when it is built: after a change to either model's tube, run
`scripts/build.sh` here to make every file again, and `scripts/render.sh` for the pictures, and
bring this page's numbers up to date. The air compressor's build guide shows the jig too: make it
again afterwards. The build checks that each jig is one solid, that its STL is watertight and that
nothing overhangs that would print badly, and it remakes the print project. It needs SolidCraft's
command-line tool, and Bambu Studio for the print project.

To change the slots' width or the hole for the screw to suit your printer, write the new size into
a file called `fits.json` in this folder, for example `{"jig_slot": 0.6}` (the hole is `jig_tap_d`),
and run the build. It stops if the slots are made so wide that a piece could come out more than
half a millimetre too long.

A new jig is one more module in `scripts/` with a `build()` that makes it, added to `MODULES` in
`scripts/generate.py`. The build then gives it a design, a STEP file, an STL and a plate.
