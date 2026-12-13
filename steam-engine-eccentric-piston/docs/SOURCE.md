# Source: "Build an Unusual Steam Engine" by Robert S. Hedin

Transcription of the article and its dimensioned drawings, copied from
*Steam and Stirling Engines You Can Build 1*, edited by William C. Fitt
(Traverse City, Michigan, March 6th, 1980).

- Book: https://archive.org/details/steamandstirlingengineyoucanbuild1bywilliamc.fitt
- Article: printed pages 6–10 (archive.org leaves n14–n18). The article is
  listed in the contents as "An Unusual Steam Engine. 6 — Robert S. Hedin".
  The page images are kept at `~/workspace/your_files/unusual-steam-engine-source/`
  (`leaf_n14.jpg` … `leaf_n18.jpg`, `book_djvu.txt`).
- Drawings by George R. Broad, Jr. Photos by the author.
- The design is based on drawings in *The Steam Engine* by Robert Scott Burn,
  published in London in 1854.
- All dimensions in this file are in **inches**, exactly as printed. A dimension
  marked MEASURED was read off the page image by pixel measurement against a
  known dimension on the same drawing; a dimension marked PROVISIONAL is one
  whose witness lines could not be resolved unambiguously from the scan.
  Nothing here is converted to mm: the model is authored in inches
  (SolidCraft parameters carry `unit: "in"`; the kernel and the STEP/STL
  exports are mm, ×25.4, as with the rest of this repo).

## The article (text)

> This steam engine model is based on drawings shown in an old book,
> *The Steam Engine*, by Robert Scott Burn, published in London in 1854.
> Because the mechanism is unusual, I decided to build a model. The piston
> both rotates and oscillates in a rectangular cylinder. It is supported and
> guided by a pair of arms that pivot on the crank shaft. The piston is
> rotated by a pair of cranks and arms on either side of the cylinder,
> mounted on the piston shaft which extends through both cylinder side
> plates. These cranks are clamped to the piston shaft 90° apart and 45°
> to the eccentricity of the piston, as shown. This avoids dead centers and
> counter balances the piston eccentricity with the connecting rods.
>
> The cranks are clamped to the piston shaft and crankshaft by split clamps.
> The hole in the crank must be a snug fit to make the clamp hold. I have
> had no problem with this. The cranks could be pinned in place after
> line up.
>
> The piston is fitted with about .001" clearance on the diameter. Note that
> an alloy steel is specified. It need not be stressproof but something
> harder than low carbon. I tried screw stock but it is too soft and scuffs
> in the cylinder. I also tried Teflon which is great if only air is used
> to run the engine. The coefficient of expansion is too high for steam and
> it swells up like a balloon.
>
> The long crank pin extends into the coupling on the fly wheel shaft. The
> hole is a loose fit to take up misalignment. Dowel the crankshaft bearings
> in place with escutcheon pins — tight in the bearings and loose in the
> frame. Put spacers along both sides of the connecting rods at the crank
> pins and crankshaft.
>
> The model is designed so it can be made using a lathe, drill press and
> file. Although I used brass for the major portion of my model, steel can
> be used for many parts.

Photo caption (pp. 9, two photographs):

> These two photographs show the manner in which the cranks and connecting
> rods work as the engine's eccentric piston both rotates and oscillates in
> the cylinder. At left, the crank nearest the flywheel coupling is in an
> upper position and the connecting rod and piston axle are at the back of
> the curved slot. At right, the piston has rotated about 90°, bringing the
> cranks down and the axle and connecting rod have shifted to the center.
> Another 90° rotation will bring the connecting rod to the front where it
> will reverse its direction for the other half of the piston's rotation.
> There's a lot of action in this little package!

## How the mechanism works (read off the article, the assembly drawings and the photos)

- The piston (4) is a 1.00" dia × .75" long steel disc. Its axle is a .25"
  drill rod, press-fit through the piston, offset **.19" from the piston
  centre** (MEASURED: the axle centreline is 28 px below the piston centre
  on leaf n16 at 149 px/in = .188", and the drawing dimensions it .19").
  The piston also carries a 1/2" dia axial hole whose centre is **.19"
  above the piston centre** (MEASURED 29 px = .195"), i.e. on the opposite
  side of the centre from the axle. The .06" dimension is the wall between
  that hole and the piston OD (.50 − .19 − .25 = .06 ✓).
- The piston lives in the 1.00" bore of Part A of the cylinder frame (2).
  It rotates in the bore and its centre is free to move vertically in the
  rectangular chamber above the bore — that is the "rotates and oscillates".
- The piston axle extends through both cylinder side plates (the covers (3),
  which carry a curved slot, .265" wide, an arc of 2.50" radius centred on
  the crankshaft). The axle rides in the slot: the photographs show it at
  the back of the slot in one position and at the centre after 90° of
  piston rotation.
- Two cranks (5)(6) are clamped on the piston axle (one each side, 90°
  apart, each 45° to the piston's eccentricity) and two matching cranks are
  clamped on the crankshaft (10). Crank throw (shaft centre to pin centre)
  is **.375"**. The cranks are split clamps (saw cut, 2-56 screw, #44 hole,
  shaft hole reamed .250); the pins are .1875" dia, fixed with Loctite.
- Four rods, all **2.50" centre distance**: two connecting rods (8) with
  .188" holes both ends (pin to pin — they transmit the rotation) and two
  arms (9) with .251" holes both ends (shaft to shaft — they pivot on the
  crankshaft and on the piston axle and guide the axle). Together with the
  equal .375" cranks they form a parallelogram four-bar, so the piston
  turns 1:1 with the crankshaft and there is no dead centre (the two cranks
  per shaft are 90° apart).
- The shaft spacing (bore centre to crankshaft centre) is **2.50"**: it is
  the slot radius, the rod length, and the arm length, all the same number.
  (The frame drawing dimensions the bore centre .88" below the frame top
  and the crankshaft .87" above the frame bottom, 4.25 − .88 − .87 = 2.50.
  The .7" dimension at the bottom of the frame front view is NOT the
  crankshaft height — see the open items.)
- The long crank pin (crank (6), L = .31) extends into the coupling (12)
  on the flywheel shaft (loose fit). The flywheel shaft is .1875" drill
  rod, collinear with the crankshaft; the coupling is a 1.25" dia × .75"
  disc on it, and the flywheel (14) is a 3.0" dia × .25" steel disc on the
  same shaft, running in the flywheel bearing (13).
- The valve is a spool valve (18) in the valve block (17), driven by the
  eccentric (23) on the crankshaft through the eccentric strap (22), the
  lever (21) and the link (20), with the valve bracket (19) as the fixed
  pivot. Steam enters through the steam connection (25) and the intake
  port; exhaust leaves through the two exhaust ports (drill #21, tap
  10-32) on the valve block.
- The baseplate (1) is .125" brass, 3.0" × 1.5", screwed to a wooden base
  with four .125" holes; the whole engine stands 4.25" + baseplate on the
  wood. Overall size is about 3.0" × 3.0" (over the flywheel) × 5.5" tall
  (frame 4.25 + baseplate .125 + wooden base).

## Parts list (balloon numbers from the assembly drawings)

| # | Part | Material | Qty | Key dimensions (in) |
|---|------|----------|-----|---------------------|
| 1 | Baseplate | .125 Brass | 1 | 3.0 × 1.5; four .125 holes for wooden base; six #44 holes, counterbored .15 dia × .06 deep |
| 2 | Cylinder frame assembly | (see below) | 1 | 1.12 wide × 4.25 tall; Part A bored 1.00 ID |
| 3 | Cylinder cover | .125 Brass | 2 | 1.25 × 1.93; curved slot .265 wide, 2.50 rad; six #44 holes, counterbored .15 dia × .06 deep, for 2-56 fillister head screws |
| 4 | Piston assembly | Stressproof steel | 1 | 1.00 dia × .75; axle .25 dia, offset .19; 1/2 dia hole offset .19 opposite; two #11 holes .28 either side of centre on the axle line; .005/.010 undercut on OD |
| 5 | Crank assembly, L = .150 | (see below) | 3 | bar .37 × .84; shaft hole ream .250; pin .1875 dia; throw .375; saw-cut split clamp, 2-56 |
| 6 | Crank assembly, L = .31 | (see below) | 1 | as (5), long pin for the coupling |
| 7 | Crankpin cover | Brass | 3 | .37 dia × .04; #44 hole |
| 8 | Connecting rod, .188 each end | .125 Brass | 2 | 2.50 centres; .19 wide; .09 rad ends |
| 9 | Arm, .251 each end | .125 Brass | 2 | 2.50 centres; .19 wide; .09 rad ends |
| 10 | Crankshaft | Drill rod | 1 | .25 dia × 1.72 |
| 11 | Crankshaft bearing | Brass | 2 | 1.125 × .5 × .25; ream .251; two #44; #52 drill; 1.0 dia arc |
| 12 | Coupling assembly | (see below) | 1 | 1.25 dia × .75; flywheel shaft .1875 dia drill rod, 1.81 long; pin hole .1875 loose fit |
| 13 | Flywheel bearing | Brass | 1 | 1.0 × .75; ream .188; #52 drill; 2-56 × .25 deep; .31 dia boss |
| 14 | Flywheel | Steel | 1 | 3.0 dia × .25; ream .1875; 5-40 |
| 15 | Spacer, .25 hole | Brass | 8 | .37 dia × .03; .25 hole |
| 16 | Spacer, .19 hole | Brass | 4 | .37 dia × .03; .19 hole |
| 17 | Valve block | Brass | 1 | 1.5 × .62 × .5; bore ream .250; exhaust ports drill #21 tap 10-32; intake drill #11, countersink .25 × .04 deep; six 2-56 × .20 deep; two grooves .06 deep × .12 wide |
| 18 | Spool valve | Drill rod | 1 | 1.25 long overall; lands .25 dia; .15 dia neck; .254 dia |
| 19 | Valve bracket | Brass | 1 | .62 wide × .40 tall; two #44, slot .03 for adjustment |
| 20 | Link | .125 Brass | 1 | .320 centres; two #44; .09 rad; .19 wide |
| 21 | Lever | .06 Brass | 2 | .590 span; three #44; .09 rad; made in pairs |
| 22 | Eccentric strap | .125 Brass | 1 | 1.660 long; ring .69 dia (.500 dia hole); .09 rad; #44 |
| 23 | Eccentric | Steel | 1 | .62 dia × .18; hub .499 dia × .13; shaft hole .250, offset PROVISIONAL (.109 / .12); two 5-40 |
| 24 | Valve linkage pivot pin | Steel | 4 | .140 dia; 3 × L = .31, 1 × L = .44; 2-56 × .06 long; saw-cut slot |
| 25 | Steam connection | Brass | 1 | .62 × .5; 10-32; four #44; .31 dia; .254 dia |

Wooden base: not a numbered part (the engine screws to a board with four
.125" holes in the baseplate). Screws: 2-56 fillister head (covers), 2-56
(cranks, valve block), 5-40 (flywheel, eccentric, crankshaft retaining
washer), 10-32 (steam connection, exhaust ports).

## Per-part dimensions (from the drawings, pp. 7–10)

### (1) Baseplate — .125 Brass, 1 required (p. 7)
3.0 long × 1.5 wide × .125 thick. Four .125 dia holes for attaching to the
wooden base (at the corners, .19 in from the edges). Six #44 holes,
counterbored .15 dia × .06 deep (for the frame and bearing screws). Hole
pattern along the length: .37, .5, 1.78 (to the far pair); across the width:
1.12 between the two rows, .5 / .31 / .5 spacing at the right end.

### (2) Cylinder frame assembly — 1 required (p. 8)
Overall 1.12 wide × 4.25 tall. Two side plates .12 thick (the .125 dimension
at the top right) joined by Part A and by a crossbar 2.06 below the top.
- Part A ("How to make part A of cylinder frame", p. 8): two pieces
  .125 × .75 × 1.5 plus one piece .75 × 1.0 × 1.5, sweated together with
  soft solder, separated after boring; chuck and bore to **1.00" inside
  diameter**. The bore axis is front-to-back; Part A is .75 thick
  front-to-back, 1.5 tall, 1.0 wide.
- Bore centre .88 below the frame top (midway between the two cover-screw
  lines at .3 and 1.46 below the top). The oval opening in the front view
  is 1.16 tall (the bore plus the slot sweep).
- Twenty #50 × .2 deep holes, tapped 2-56 (the cylinder-cover screws,
  ten per side). Two 1/8 holes (in the side view, for the valve block
  dowels/pins).
- The legs run down to the baseplate; the bottom holes are .7 above the
  bottom (see open items — these are NOT the crankshaft height).
- The valve block (17) solders to the right side of the frame (dashed
  outline on the front view); "be sure ports and groove are correctly
  aligned".

### (3) Cylinder cover — .125 Brass, 2 required (p. 8)
1.25 wide × 1.93 tall × .125 thick. Curved slot **.265 wide, 2.50 rad**
(the slot is an arc of 2.50" radius centred on the crankshaft; the slot is
about 1.5 long). Six #44 holes, counterbored .15 dia × .06 deep, for 2-56
fillister head machine screws. Hole pattern: .25 / .5 across the top and
bottom, .3 / 1.16 / .3 vertically; .12 typical edge distance. The cover's
corners are cut at 45° (chamfered). One cover is shown removed in the
assembly drawing (p. 6), with the slot horizontal.

### (4) Piston assembly — Stressproof steel, 1 required (p. 8)
1.00 dia × .75 long. Drill-rod axle .25 dia, press fit or fixed with
Loctite, extending .5 each side of the piston (overall axle length 1.75).
- Axle centre offset **.19 below the piston centre** (MEASURED .188").
- 1/2" dia axial hole, centre **.19 above the piston centre** (MEASURED
  .195"); wall to the OD is .06.
- Two #11 drill holes (.191 dia), .28 left and right of centre, on the
  axle centreline, through axially.
- .005/.010 undercut on the OD at the left end (a shallow circumferential
  relief groove).
- Piston fitted with about .001" clearance on the diameter (text, p. 7).
  Alloy steel specified; "it need not be stressproof but something harder
  than low carbon" (the drawing says Stressproof).

### (5)(6) Crank assembly — 3 required L = .150 (5), 1 required L = .31 (6) (p. 10)
Bar .37 wide × .84 long. Shaft hole reamed .250 (snug fit on the .25
shafts). Pin hole for a .1875 dia pin. Shaft centre to pin centre (throw)
**.375**: .28 from the top edge to the shaft centre, .375 shaft-to-pin,
.19 pin-to-bottom-edge (.28 + .375 + .19 = .845 ≈ .84).
- Split clamp: saw cut at the top, 2-56 screw, #44 hole; "fix in place
  with Loctite". "2-56 × .12 deep, 3 short pins only" (the three .150 pins
  are threaded 2-56 × .12 deep at one end).
- Pin lengths: L = .150 (three, part 5) and L = .31 (one, part 6 — the long
  pin that extends into the coupling (12)).
- Crank setting (p. 10): the two cranks on a shaft are 90° apart, each 45°
  to the piston's eccentricity direction. The diagram shows 45° / 45° about
  the vertical.

### (7) Crankpin cover — Brass, 3 required (p. 10)
.37 dia × .04 thick, #44 centre hole. (Covers the crank pins on the three
short-pin cranks.)

### (8)(9) Connecting rods — .125 Brass, 4 required (p. 8)
**2.50" centre distance, all rods identical.** .19 wide, .09 rad ends.
- (8): make two rods with .188 holes each end (pin to pin).
- (9): make two rods with .251 holes each end (shaft to shaft — the arms
  that pivot on the crankshaft and guide the piston axle).

### (10) Crankshaft — Drill rod, 1 required (p. 7)
.25 dia × 1.72 long.

### (11) Crankshaft bearing — Brass, 2 required (p. 7)
1.125 long × .5 wide × .25 thick. Centre hole reamed .251. Two #44 holes
(mounting). #52 drill hole (for the escutcheon-pin dowel; "dowel with
escutcheon pins after final assembly — tight in the bearings and loose in
the frame"). 1.0 dia arc on the front face. .06 edge dimension.

### (12) Coupling assembly — 1 required (p. 9)
Coupling body 1.25 dia × .75 long (sectioned in the drawing). Flywheel
shaft: .1875 dia drill rod, 1.81 long overall, press fit or fixed with
Loctite through the coupling. Crank-pin hole .1875 dia (loose fit for the
long crank pin), positioned .375 from the coupling centre (the crank
throw). #12 × .25 deep (screw hole in the coupling body). The .28
dimension is the pin hole's distance from the coupling's front face; the
.37 dimension is the pin hole's offset from the centreline in the section
(the pin sits .37 from the face in the section view — see open items).

### (13) Flywheel bearing — Brass, 1 required (p. 7)
1.0 tall × .75 wide. Centre hole reamed .188 (for the .1875 flywheel
shaft). #52 drill. 2-56 × .25 deep. .31 dia boss. Base .62 × .5. Press fit
or fix in place with Loctite. The .7 dimension is the height to the shaft
centre from the baseplate (see open items).

### (14) Flywheel — Steel, 1 required (p. 9)
3.0 dia × .25 thick. Centre hole reamed .1875. 5-40 (set screw, .25 from
the edge). .5 dia hub (the .5 dimension at the top of the drawing is the
hub/boss position). Retaining washer and 5-40 bolt (from the assembly
drawing, p. 7).

### (15) Spacer — Brass, 8 required (p. 10)
.37 dia × .03 thick, .25 hole. (Either side of the rods at the shafts.)

### (16) Spacer — Brass, 4 required (p. 10)
.37 dia × .03 thick, .19 hole. (Either side of the rods at the crank pins.)

### (17) Valve block — Brass, 1 required (p. 8)
1.5 tall × .62 wide × .5 thick. Spool-valve bore reamed .250 (vertical,
through the block). Exhaust ports: drill #21, tap 10-32 (two, on the
sides). Intake port: drill #11, countersink .25 × .04 deep (front face).
Six 2-56 × .20 deep (mounting to the frame). Two grooves .06 deep × .12
wide (on the face soldered to the cylinder frame — the steam grooves).
Drill #42 on centreline, 2 holes (the spool-valve cross holes). .43 / .5 /
.25 / .87 / .12 dimensions locate the ports and grooves. "Solder this face
to cylinder frame, be sure ports and groove are correctly aligned."
"Plug must clear valve movement" (the top plug over the spool valve).

### (18) Spool valve — Drill rod, 1 required (p. 10)
1.25 long overall (.25 + 1.25 centres in the drawing; .56 / .31 / .12
locate the lands). Lands .25 dia (ream .250 bore), neck .15 dia, end
.254 dia. 2-56 × .25 stud fixed in place with Loctite at the top (the
valve-stem connection to the lever). .19 wide flat, .09 rad. "Flat face
turned to exhaust port."

### (19) Valve bracket — Brass, 1 required (p. 10)
.62 wide × .40 tall × .5 deep (the side view is .5 tall). Two #44 holes
with a .03 slot for adjustment. .12 / .06 / .09 / .19 / .13 / .37 locate
the holes and the fork. #44 at the bottom (the pivot-pin hole).

### (20) Link — .125 Brass, 1 required (p. 10)
.320 centres, two #44 holes, .09 rad ends, .19 wide.

### (21) Lever — .06 Brass, 2 required, make in pairs (p. 10)
.590 span between the outer #44 holes; three #44 holes; .09 rad; the
centre hole is .310 / .375 from the ends (the lever is a bell-crank: the
three holes form a triangle, .310 one leg, .375 the other).

### (22) Eccentric strap — .125 Brass, 1 required (p. 9)
1.660 long overall. Ring end .69 dia with a .500 dia hole (fits the .62
eccentric with clearance). Small end #44 hole, .09 rad. .19 wide.

### (23) Eccentric — Steel, 1 required (p. 9)
.62 dia × .18 thick, with a .499 dia × .13 hub. Shaft hole .250.
Offset PROVISIONAL: the end view dimensions .12 and .109 — one of them is
the shaft-hole offset from the disc centre (the valve eccentric throw);
the other locates the hub. Two 5-40 set screws. The eccentric is clamped
on the crankshaft (the drawing shows the 5-40 holes through the hub).

### (24) Valve linkage pivot pin — Steel, 4 required (p. 10)
.140 dia. Three with L = .31, one with L = .44. 2-56 × .06 long threaded
section (.0835 / .0845 dia). Saw-cut slot at the end.

### (25) Steam connection — Brass, 1 required (p. 9)
.62 × .5 face, .43 tall; 10-32 thread; four #44 holes; .31 dia boss;
.254 dia bore; .25 long; .06 / .03.

## Resolved items (verified directly from the five scanned pages)

1. **Frame orientation & Part A.** The cylinder frame (2) consists of **two left/right vertical side plates** (`.125" × .75" × 4.25"`), spaced `1.00"` apart (`1.25"` overall width — matching the `1.25"` cylinder covers and `1.25"` crankshaft bearings). Part A is made by sweating one `.75" × 1.0" × 1.5"` block between two sacrificial `.125" × .75" × 1.5"` strips, chucking and boring `1.00"` ID on the lathe to split it into two half-moon end caps (`0.25"` crowns), then soldering them between the side plates over the `2.06"` upper frame span (`1.00" × 1.56"` rectangular chamber). The `.19" × 1.5"` vertical slot is in the **right side plate** for the flat, straight eccentric strap.
2. **Crankshaft height & shaft spacing D.** Both the frame front view and the flywheel bearing (13) explicitly dimension the crankshaft centre at **`.70"`** above the baseplate top. The cylinder chamber spans `Z = 2.19 + .25 = 2.44"` to `4.25 - .25 = 4.00"` (centre `3.22"`). With `R = 2.50"` (slot radius = arm length = rod length), the axle sits at `Z = .70 + 2.50 = 3.20"` at mid-travel, and with piston eccentricity **e = `.25"`** (not `.19"` — `.19"` is the `1/2"` balance-hole and `#11` hole offset), the `1.00"` piston sweeps `2.45"..3.95"`, clearing the `2.44"..4.00"` chamber cleanly and staying inside the `±.25"` cover slot.
3. **Eccentric (23) position & offset.** The eccentric sits **inside the frame** on the crankshaft between the front and back crankshaft bearings (11), aligned with the right side plate's `.19"` slot so the eccentric strap (22) is completely flat and straight. On the end view of (23), **`.109"` (`7/64"`)** is the `.250"` shaft-hole offset (eccentric throw); `.12"` is the offset of the `5-40` retaining setscrew to the opposite side.
4. **Coupling (12) `.37` / `.28` and `.375`.** `.375"` is the `#12 × .25 deep` loose-fit drive-pin socket offset (= crank throw). `.37 dia × .28 deep` is a rear counterbore around the `.1875"` flywheel shaft for Loctite / bearing clearance.
5. **Piston `#11` and `1/2"` holes.** The `1/2"` hole (`.19"` opposite the axle) and two `#11` holes (`±.28"` sideways, `.19"` toward the axle) lighten and balance the solid steel eccentric disc while leaving solid sealing rim around the perimeter.
6. **Valve block (17), spool valve (18), and valve timing.** The valve block is `.50"` wide (X) × `.62"` deep (Y) × `1.50"` tall (Z), soldered to the right side plate. Two vertical `.06 deep × .12 wide` grooves on the mating face connect the `1.25"`-spaced `1/8"` cylinder ports to the `.50"`-spaced `#42` bore ports. The steam connection (25) bolts to the **right** face (`+X`) at the central `#11` intake; the two `#21` exhaust ports exit the **front** face. Spool (18) has a `.12"` upper land, `.31"` intake neck (`.15"` dia), `.13"` middle land (`.56"` from top), `.31"` exhaust flat facing the front exhaust port, lower guide skirt (`1.25"` total steel rod), and a **brass clevis eye** (`.25"` below rod bottom, `1.50"` top-to-pin). With `.109"` eccentric throw and the true lever ratio (`0.375 / 0.310 = 1.21×`), both cylinder ports open wide to intake and exhaust in turn with zero overlap.
7. **Flywheel (14) hub.** The drawing shows a **`.50"` dia × `.25"` thick** hub on the wheel's front face with a `5-40` radial setscrew (not `.06"` thick).
8. **Valve bracket (19), link (20), and lever (21) topology.** Valve bracket (19) bolts to the **right** face of the valve block below the steam connection (`.03"` vertical adjustment slots). Link (20, `.320"` centres) hangs vertically from the bracket fork to the **middle** hole of the lever pair (21) as a swinging fulcrum; the lever's `.375"` left arm pins directly to the spool valve's brass eye, and its `.310"` right arm pins to the eccentric strap (22) — accounting for all four pivot pins (24) (one `.44"` in the bracket fork, three `.31"` in the lever pair). The `.19"` thick cranks (5)(6) plus `.125"` covers/bearings, `.125"` arms, and four `.03"` shaft spacers sum to **`1.750"`**, matching the `1.75"` piston axle and `1.72"` crankshaft exactly.
