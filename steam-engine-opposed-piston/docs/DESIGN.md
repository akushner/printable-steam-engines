# Design

How the engine works, where it comes from, why each part is the way it is, and how the result was
checked. Dimensions are millimetres. The viewer stands in front of the engine: X runs across it, Y runs
front to back (the front is negative), Z is up from the board. The shaft runs front to back through
X = 0, 59.5 above the board. The column's front face is Y = 0: everything that moves is in front of
it, the valve and the flywheel are behind.

![Front view](../snapshots/front.png)

## The reference

The engine is Elmer Verburg's "Opposed Piston Steam Engine", one of the designs in *Steam and
Stirling Engines You Can Build*, a book of plans for home machinists edited by William C. Fitt. He
took the idea from an opposed-piston, swing-beam diesel that he had read about in 1977, and made a
model of it that needs no castings. His engine has a 1/2 inch bore, stands 3 5/16 inches tall, and
runs on a few psi of air; he often used 15 psi (about 100 kPa).

What marks it:

- One cylinder across the top of a plain upright column, open at both ends, with a piston working in
  each end. The air comes in at the middle, between the pistons, and pushes them apart.
- Two long rocker arms standing either side, pivoted on the foot. Each piston pushes the top of one.
- A rod from the middle of each arm to one of two eccentrics on the shaft, set opposite one another.
  So the pistons always move in opposite ways, and their pushes on the frame cancel.
- A stack of three thin discs on the front of the shaft, with the two rods between them.
- A small flywheel behind the column.

This model keeps that linkage exactly, one and a half times the size: 38.1 mm for each inch on the
drawings. That scale makes the thinnest parts thick enough to print, and lets the engine use what
the other models in this repository already use: 3 and 4 mm rod, small ball bearings, M3 screws,
the clear tube of the air compressor's cylinder. The book's drawings are not reproduced here. The sizes
of the linkage are, and they are his.

| | The book | This model |
|---|---|---|
| Pivots apart | 2 1/8 in | 80.96 |
| Arm, pivot to middle pin, and middle pin to top pin | 1 3/8 in | 52.39 |
| Throw of each eccentric | 1/8 in | 4.76 |
| Rod from crank to arm | 1 3/16 in | 45.24 |
| Rod from arm to piston | 49/64 in | 29.17 |
| Stroke of each piston | 1/2 in | 19.09 |
| Bore | 1/2 in | 26 |
| Flywheel | 2 in | 76 |

## How it works

Start with the two **pistons** close together in the middle of the **cylinder**. The **valve** lets
air into the space between them. The air pushes both pistons outward, one to the left and one to the
right, equally hard.

A piston's end face is its **crown**. The moment when the two crowns are closest is the **inner dead
centre**, and crank angles are counted from it.

Each piston is joined by a short **piston rod** to the top of a **rocker arm**. The arm is a lever. Its
bottom end turns on a **pivot** on the foot, so when the piston pushes its top outward, its middle
moves outward too, half as far.

From the middle of each arm an **eccentric rod** runs inward to the **crank** on the front of the
shaft. The crank has two **throws**: two pins that stand a little off the shaft's centre, on opposite
sides of it. Pulling on a rod turns its throw round the shaft. The right arm's rod works one throw and
the left arm's rod the other, and because the throws are opposite, both rods turn the shaft the same
way.

After half a turn the pistons are as far apart as they go. The valve now shuts off the supply and
opens the space between the pistons to the outside air. The **flywheel** on the back of the shaft keeps
it turning, the crank pulls the arms back in, and the pistons push the used air out. Then it starts
again. There is one push for each turn of the shaft.

Because a piston moves twice as far as the middle of its arm, and the middle of the arm moves twice the
throw in half a turn, each piston's stroke is four times the throw: 19 mm from a crank of less than 5.

## What had to change

The book's engine is aluminium and brass, turned and reamed to close fits, and he often ran it on
15 psi. This one is printed plastic, and it has to run on the 3 to 10 kPa (half a psi to a psi and a
half) that the other models here run on, from the printed compressor (or by mouth, or a workshop
compressor turned right down). At 3 kPa the air pushes each piston with 1.6 N: about the weight of a
large apple. Two things then decide whether the engine
turns at all: how much of that push is lost to rubbing, and how much of the air leaks away. Almost
every change follows from those two.

| | The book | This model | Why |
|---|---|---|---|
| Cylinder | an aluminium block, reamed 1/2 in | a bought clear tube, 26 bore, in a printed block | twice the push; a printed bore is not round or smooth enough |
| Pistons | brass, a close fit | printed, plain, picked to fit from a row of test sizes | the same idea; no rings, which would rub |
| Valve | two flats on the shaft, turning in its bearing | a disc on the back of the column, pressed on its seat by the air | a 4 mm rod has no room for flats; a seated disc leaks far less than a turning fit |
| Exhaust | through the hollow shaft, and two holes under the cylinder | forward round the shaft, out of the front bearing's boss | the rod cannot be bored; the two holes would spill supply air |
| Eccentrics | two discs in straps | two crank pins in ball bearings | a printed strap would rub away most of the work |
| Shaft | 1/4 in, in a brass bearing | a 4 mm rod in two ball bearings | what the other models use |
| Rod forks | one piece with the rod | the eccentric rods' are two pieces, screwed; the piston rods' are closed loops | a fork cannot print lying flat, and an open one pulls in as it cools |
| Flywheel | 2 in, metal, with a heavy rim | 76 mm, printed, with steel wheel weights under a sleeve | plastic alone is too light |

## Cylinder and pistons

**The bore.** The push on a piston goes as the square of the bore, and the air that leaks past it only
as the bore, so a larger bore wins twice. The book's bore at this scale would be 19 mm. The clear
acrylic tube already used for the compressor's cylinder is 26 inside, which nearly doubles the push
(531 mm² against 285), and it is rounder and smoother than any printed hole. It also lets you watch
the two pistons meet.

**Two halves, no holes.** The air has to get into the middle of the cylinder. The obvious way is to
drill holes round the middle of the tube, but thin acrylic cracks easily under a drill, and a cracked
tube ends the build. So the tube is cut in two instead, which takes only a fine saw. Each half is 35
long and pushes into a socket in the **cylinder block**, up to a stop. Between the two stops the block
is bored 27, a little more than the tube: that short space is where the crowns meet at the inner dead
centre, and five 3.2 mm holes through the block's back let the air in and out of it (40 mm²). The
pistons never leave their own half, so the two halves do not have to line up exactly.

**Sealing the tube.** A 30 × 2 O-ring in a groove in each socket seals the tube and holds it: the
groove's bottom is 33.2 across, which squeezes the ring by a fifth. The fit test has rings with the
groove at three sizes. The block prints standing on one end, so that the sockets and grooves come out
round; what would be a flat roof in that position is a 45 degree cone instead (over each groove, and
over the lower socket, where the cone is also the tube's stop).

**Sealing the block.** The block is held to the column by four screws from behind, so nothing shows on
it from the front. A 22 × 2 O-ring seals the joint. It lies in a long, narrow groove in the column's
face, shaped like a running track, because a round groove for that ring would be wider than the
block.

**Clear, and which plastic.** The block and the chest cover are printed clear so that the crowns
meeting in the middle, and the valve disc in its chest, show through them. The print project uses
clear PETG for both, because the barb's support already needs that filament. Neither plastic is
known to hold air better in a print. Through the solid plastic, five walls of either kind let
through far less than a millionth of a litre a second at 20 kPa: nothing compared with the 0.02
litres a second that leak past the pistons even at 3 kPa. What lets air through a print is the gaps
between its lines, and those depend far more on how it is printed than on the plastic: enough walls,
enough plastic laid down, and seams that do not line up. Published comparisons of printed PLA and
PETG do not agree on which leaks less. So clear PLA should do as well, though that is on the list at
the end of what is not proven. If the block is printed in clear PLA, the clear fit-test coupon has
to be printed in it too, because the two plastics do not shrink alike. Printed clear plastic of
either kind comes out frosted, not clear like glass.

**The pistons** are plain cylinders 21.4 long, as in the book, with its four grooves. They are
0.05 mm smaller in radius than the tube. Leakage through a gap goes as the cube of the gap, so 0.05
leaks an eighth of what 0.1 would: this is the one fit in the engine that matters most, and bought
tube varies, which is why the fit test has pistons in four sizes to try. A piston that sinks slowly
through an upright tube under its own weight, with a finger over the other end, is right. There are no
piston rings. An O-ring that seals would drag with several newtons, more than the air's whole push.

The crown's edge has a small chamfer, because the first layers on the bed spread a little and would
otherwise be the widest part. The slot in the back takes the end of the piston rod and keeps it in
the middle. The slot is much taller than the rod needs when the engine runs (the rod tilts 3.4°
then): while a piston is being put into its tube with its arm swung out of the way, the rod has to
tilt as much as 13°, and the slot allows 15°.

The wrist pin is a piece of 3 mm rod, pressed into the piston rod and turning in the piston. It is
4 mm shorter than the piston is wide. It is pushed in until both its ends are about 2 mm below the
piston's surface, and the press fit in the rod keeps it there, so it cannot reach the tube. A pin
left level with the surface on one side would scratch the tube, which is why the pin is short and
the build guide says how far to push it.

**Room at the middle.** At the inner dead centre the two crowns are 5 mm apart, each level with the end
of its tube. In the book they come within 1.2 mm of one another. A rod printed a little short moves a
crown by twice the error, and the dead space costs almost nothing at this pressure (the air in it is
compressed and expanded, not thrown away), so the model gives itself room.

## Crank, rods and arms

**Why not eccentrics.** An eccentric is a disc mounted off-centre on the shaft, turning inside a ring
on the end of the rod. It rubs at the disc's rim, a long way from the centre, to move the rod only as
far as the throw. For this engine's throw of 4.8 mm, a printed disc 20 mm across in a printed ring
would lose between four and nine tenths of the work to friction, depending on how well it is oiled.
A ball bearing loses almost nothing. But a bearing cannot go round the shaft and be 4.8 mm off its
centre: the smallest that would clear the shaft is far too big.

**The crank.** So each throw is a short pin, the **spigot**, standing 4.8 mm off-centre on a disc, and
the rod's big end holds a 687 ball bearing (7 × 14 × 5) that runs on it. There are three discs, as in
the book's stack:

- the **hub**, on the shaft's front end, with the rear spigot;
- the **web**, which sits on that spigot's end and carries the front spigot on its other face;
- the **cap**, which closes the front.

The web cannot be reached from the shaft at all, because the rear rod's bearing is in the way, so it
is held through the middle of that bearing. Two flat-sided lugs on the end of the hub's spigot push
into a slot in the web and stop it turning; a screw goes through the web and the hollow spigot into
the hub. The cap is held to the web's spigot the same way. Each spigot has three ribs, 7.15 across,
that the bearing's inner ring presses over; between the ribs it is 6.8, clear of the bore.

What a screw clamps is the bearing's inner ring, between small raised lands on the discs either
side of it. The lands touch nothing else, and the spigot inside the ring stops a tenth of a
millimetre short of the next disc, so the screw never pulls on a spigot. That matters because a
printed part is weakest when its layers are pulled apart.

The lugs are a close fit in their slot (3.2 in 3.3), because they are all that fixes the angle
between the two throws. While a screw is tightened, a 3 mm rod through a hole in the discs lines them
up; the same rod, pushed on into the column, holds the crank still to set the valve.

The hub is pressed on the shaft and locked by a screw onto a flat filed on the shaft. Its back is a
45 degree cone, so that it prints standing on its end.

**The rods** from crank to arm are flat bars with the bearing pressed into a ring at one end. The
book's rods end in forks that step sideways (a joggle), cut from thicker metal, so that the fork
straddles the arm. A joggled fork cannot be printed lying flat, and standing the rod on edge would
put the bearing's pocket on its side, where it would not print round. So each fork is made of three
things:
the rod's own end on one side of the arm, a loose **cheek** on the other, and a block on the rod that
the cheek screws to. A 3 mm pin is pressed into the arm and turns in the rod and the cheek. The two
rods are the same print. The right arm's rod lies behind its arm and the left arm's in front, as in
the book.

A rod is 4 thick and its bearing 5 wide, so something has to say where the bearing sits in it. The
bearing is pressed in until it is level with the face the rod was printed on, which is the face
away from the arm. Laying the bearing on the bench and pushing the rod down over it does exactly
that. The rear rod then clears the hub's disc by 0.6 and the web by 1.0; the front rod clears the cap
by 0.6 and the web by 1.6.

**The rocker arms** are the book's: 11.9 wide, full width from the pivot up to the middle hole, then
cut away on the inside to half width, with a round eye at the top that hooks in toward the cylinder.
The cut-away is what lets the arm stand upright beside the end of the tube. The model's taper reaches
half width a little sooner than the book's, 16 mm below the top hole instead of 10, to give 3 mm of
room at the tube's end. Each arm turns on a printed bushing that is screwed to the front of the foot.
The bushing is 0.2 longer than the arm is thick, so the screw clamps the bushing and not the arm.

**The piston rods** are also the book's flat bars, printed on edge. The book's has an open fork round
the top of the arm. A printed fork's two sides pull together as the plastic cools, so here a thin tie
joins them beyond the arm's round end, and the fork becomes a closed eye. The pin is pressed into the
arm and turns in the eye.

**Room in the forks.** The arms stand on the foot. The rods hang from the crank and the cylinder,
which are both on the column. So how well an arm sits in the middle of its two forks depends on
where the column sits on the foot, front to back, and that is two screws in clearance holes. So each
piston rod's eye leaves half a millimetre either side of its arm, and each eccentric rod's fork half
a millimetre at the cheek and 1.1 at the rod's own side. The column's screws are tightened once the
arms are in, with the arms standing in the middle of the piston rods' eyes.

All the pins are cut from 3 mm rod. The holes they turn in are printed small and drilled to size
with a #31 drill (3.05 mm), because a drilled hole is rounder and smoother than a printed one.

## Valve

**The book's valve** is the shaft itself. Two flats are cut on it where it passes through its brass
bearing. As it turns, one flat joins the supply to a passage that leads up to the cylinder, and half a
turn later the other joins that passage to a hole down the middle of the shaft, which is the exhaust.
It is a lovely piece of economy, and it cannot be copied here: a 4 mm rod has no room for flats or for
a hole down its middle, and a turning fit loose enough to print leaks more air than the compressor
makes.

**A disc on a flat seat** does the same job and seals far better. The back face of the column is the
seat. It has one opening for the cylinder, the **port**, a short curved slot straight above the shaft,
and the hole the shaft passes through, which is made wide (8 mm) so that the used air can leave
forward round the shaft. A brass-coloured disc lies on that face and turns with the shaft, inside a
clear chest that is kept full of air from the supply. The disc has:

- a **notch**, cut right through it from near the middle to the rim. While the notch is over the port,
  air from the chest goes down the port to the cylinder;
- a **recess**, a pocket 3 mm deep in the face that lies on the seat, joined to a ring cut as deep
  round the shaft's hole. While the recess is over the port, the cylinder is joined to the shaft's
  hole, and the used air leaves.

The air in the chest presses the disc on its seat, harder the higher the pressure, so the seal looks
after itself. The disc is not fixed to the shaft: it floats on it, free to lift two tenths of a
millimetre and to tilt a little, so that it can lie flat. A **driver** behind it, locked to the shaft
by a screw, turns it by two pegs in two holes in its back.

Both faces are rubbed flat on fine abrasive paper on a sheet of glass. A gap of 0.02 mm between them
leaks almost nothing; 0.05 would leak a third of the compressor's output. The face must never be
greased, which would make it drag; a drop of thin oil is right.

**Timing.** The crank angle is counted from the inner dead centre, where the pistons are together.

| | from | to |
|---|---|---|
| Air in | 5° | 165° |
| Closed | 165° | 175° |
| Air out | 175° | 355° |
| Closed | 355° | 5° |

This is close to the timing worked out from the book's drawings (8° to 172°, and 188° to 352°). The
air is let in for almost the whole outward stroke. Cutting it off early, which saves steam in a
full-size engine, does harm here: at a few kPa the trapped air has nothing to expand with, and by
the end of the stroke the pistons would be pulling against a vacuum. The port is 50° wide and lies
between radii 5.9 and 9.9, so the notch is 110° wide and the recess 130°.

**Setting it** needs no measuring. A 3 mm rod pushed through a hole in the three crank discs into a
hole in the column holds the crank at the inner dead centre. A second short rod stands in a hole in
the seat. The disc is turned forward until the trailing edge of its notch stops against that rod,
and the driver's screw is tightened. Both rods come out again.

**Either way round.** Going round the disc there is the notch, a solid part 60° wide, the recess, and
another solid part 60° wide. Because the two solid parts are equal, the disc is its own mirror image,
and it can be set for either direction. The seat has two holes for the second rod, one each side.
Set with the rod in the left-hand one (seen from behind) and the disc turned up against it the other
way, the valve's timing is the same for the other direction, and the engine should run backward.
(The book's engine runs one way only.)

**How much air gets through.** At 3 kPa a narrow place costs a large part of the pressure. So every
opening the air passes on its way in and out was made at least 25 mm², all but the first two: the
hose barb's bore, and the hole straight under it.

| | mm² |
|---|---|
| Hose barb's bore, 4 mm | 12.6 |
| Hole from the barb's socket into the chest, 5 mm | 19.6 |
| Notch over the port, and the port | 27.6 |
| Passage up the column | 46 |
| From the passage into the slot in the column's face | 54 |
| Five holes in the cylinder block | 40 |
| Recess over the port | 27.6 |
| Round the shaft, through the column | 37.7 |
| Under the front bearing, to the two slots in its boss | 28 |

The barb is the narrow place. Its bore is 4 mm where the other models' barbs are 3, and it is as large
as the hose allows. Keep the hose from the supply short and fat.

**No holes under the cylinder.** The book's engine has two extra exhaust holes in the bottom of the
cylinder, which the pistons uncover near the end of the stroke, and its builder found it ran much
better with them. That is probably because his valve's exhaust passage, through the shaft, is
narrow. Here the exhaust passage is wide, and with the air still coming in until 165° such holes
would blow supply air straight out for the last part of every stroke.

## Shaft and bearings

The shaft is a piece of 4 mm rod, in two 624 ball bearings (4 × 13 × 5). The front bearing is
pressed into a boss on the front of the column, which stands where the book's bearing flange does.
The rear one is pressed into the back of the chest cover, from outside.

Two things on the shaft touch the bearings: the crank hub, in front of the front bearing, and the
flywheel's hub, behind the rear one. Each has a small raised land that touches only the bearing's
inner ring, which turns with it. Between them they hold the shaft endways: the flywheel is pushed up
gently, with the crank held back, until there is just no slack, and then locked. Without that the
shaft could creep forward, and the rods' forks would rub on the arms.

The shaft leaves the air chest through the cover's back. A hole that fitted the shaft closely enough
to seal would have to be drilled dead in line with both bearings, so the seal is a separate small
**washer** instead. It floats on the shaft inside the chest, a close turning fit (drilled #21,
4.04 mm), and the air presses it flat against the chest's floor, over a much wider hole. It finds its
own centre. That wide hole is also how the rear bearing is pushed out again.

The hub and the flywheel are each locked by a screw onto a flat filed on the shaft. A screw on a round
shaft holds by friction alone, and the crank hub carries the engine's whole torque in pulses; if it
slipped, the valve would lose its timing. The valve's driver, which only has to turn the disc, is
locked on the round shaft, so that it can be set to any angle.

**Which metal.** The shaft and the pins are called metal rod, not steel, because the forces are
small: brass, which is far easier to saw and file by hand, is strong enough. These are the forces.
Each eccentric rod pulls on the crank with about 1.06 N for each kPa, twice the push on a piston,
because the arm is a lever. The two rods pull opposite ways, and their bearings are 10 mm apart
along the crank. So besides turning the shaft they bend it, with about 11 N·mm for each kPa: about
as much as the greatest torque. The bend stays pointing the same way while the shaft turns in it, so
most of the metal round the shaft is bent to and fro once a turn.

The place that feels this most is the front flat, where the shaft is thinnest and carries the bend
and the twist together. The stress there is about 27 MPa at 10 kPa, and twice that at 20 kPa, the
most the engine should ever be given, because the tube halves are held in the block only by their
O-rings. (1 MPa is one newton on each square millimetre of metal.) The pins carry less: 26 MPa at
most, at 20 kPa.

A metal gives way in two ways. Loaded too hard, even once, it bends for good. Bent to and fro a
hundred million times or more, it tires and cracks at a lower stress than that. These are handbook
figures for both, in MPa:

| Rod | Bends for good at about | Tires at about |
|---|---|---|
| Brass, as sold for models | 170 to 300 | 100 to 140 |
| Hard aluminium (6061, 6082, 2011) | 240 to 300 | 95 to 125 |
| Mild steel, 303 stainless | 230 to 370 | 220 to 240 |
| Soft aluminium (wire, 1050, 1100) | 30 | 30 |

So nothing bends for good: even at 20 kPa every metal in the table except soft aluminium has three
to seven times what it needs. Tiring comes closer. A step at the end of a filed flat can double the
stress beside it, and metal as filed tires sooner than the polished test pieces the handbooks'
figures come from. Counting both, brass and hard aluminium have about twice what they need at 10 kPa
to run for as long as you like, and steel has four times. At 20 kPa steel still has about twice, and
brass and aluminium have little to spare: they should not be run for days on end at the limit. These
figures err on the safe side. The air pushes only from 5° to 165° of each turn, and all that time
the middle of each flat stays on the same side of the bend, so the flats, where the steps are, are
bent mostly one way, not to and fro. Even so, the flats' ends are filed to slope gently, so that
there is no sharp step. Soft aluminium would not last: above about 5 kPa the shaft would tire at its
flats, by 10 kPa it is close to bending for good, and the set screws would dent it.

Three things matter more than which metal. The rod has to be metric and to size: a 624 bearing's
bore is 3.992 to 4.000 mm, and rod sold as 4 mm can be a few hundredths either side. It has to be
straight. And steel has to be a kind that a file cuts easily: not a hardened shaft, which a file
will not cut, nor music wire, which is slow, hard work.

## Frame

**The column** is the book's, 47.6 wide and 14.3 thick, with its top level with the top of the
cylinder block. It prints lying on its back, so the valve's seat is the face that was on the bed. The
air's passage from the port up to the cylinder is inside it. A flat-roofed tunnel would sag when
printed, so the passage's roof is a gable. At the top a tall narrow slot opens out of the front face
and feeds the row of holes in the cylinder block.

The used air comes forward through the wide hole round the shaft. Under the front bearing it spreads
into a shallow pocket and leaves sideways through a slot in each side of the boss.

**The foot** is the book's too, 95 × 48 × 14, printed upside down. A low lug grows out of each side
for a wood screw, so the engine can be fixed to a board. Two screws from underneath hold the column.
The arms' pivots are in its front edge, half way up, as in the book.

## Flywheel

The engine pushes for less than half of each turn, from 5° to 165°. For the rest it coasts, and for
part of that it has to push the used air out. A flywheel carries it round.

The book's wheel is a 2 inch metal wheel with a heavy rim, a thin web and a hub. Plastic is six
times lighter than steel, so a printed wheel of that shape stores far less. This wheel, like the
first engine's, therefore carries steel where it does most good, at the rim: eighteen segments cut
from a strip of stick-on wheel weights (the kind a tyre shop sticks inside a wheel rim to balance
it). They stay joined by their tape and lie in a channel round the rim. The channel's floor is a
ring of eighteen flats, so every segment lies flat and the ring closes on itself, which is what
keeps the wheel in balance. A printed sleeve, the **tyre**, slides over them from the front. Its lip
hides the weights and holds them in, and eighteen small ribs on the wheel grip it.

The wheel is 76 mm across and 16 wide. With its weights it comes to about 90 g, 64 g of it steel
sitting 30 to 35 mm from the centre. Its moment of inertia, which says how hard a wheel is to speed
up or slow down, is 9.2 × 10⁻⁵ kg·m². That is about one and a half times what a solid plastic disc
of the same size would have, and about a quarter of a steel one.

It has six thin straight spokes at the back and a hub 16 mm across. The spokes are not only for
looks. The screw that locks the wheel to the shaft stands straight out of the hub, in front of the
spokes, and the gap between two spokes is how a hex key reaches it from behind: the key's short leg
goes in, and its long leg comes out at the back.

The hub's front has a small raised land that meets the rear bearing's inner ring (see Shaft and
bearings).

## Depth

Front to back, everything has to fit between its neighbours. These are the faces along the shaft, in
millimetres from the column's front face (the front is negative):

| | from | to |
|---|---|---|
| Crank cap | -34.4 | -32.4 |
| Front rod's bearing (it works the left arm) | -31.8 | -26.8 |
| Crank web | -26.2 | -21.8 |
| Rocker arms, and the cylinder's axis at -24.3 | -26.7 | -21.9 |
| Rear rod's bearing (it works the right arm) | -21.8 | -16.8 |
| Crank hub's disc | -16.2 | -13.7 |
| Crank hub's cone and neck | -13.7 | -5.0 |
| Front shaft bearing, in the column's boss | -5.0 | 0 |
| Column | 0 | 14.3 |
| Valve disc | 14.3 | 19.3 |
| Valve driver | 19.5 | 25.5 |
| Seal washer | 26.0 | 28.0 |
| Chest cover (its back wall is from 28.0) | 14.3 | 36.2 |
| Rear shaft bearing, in the cover's back | 31.5 | 36.5 |
| Flywheel (its land starts at 36.5) | 37.1 | 53.1 |
| Shaft | -16.2 | 53.1 |
| Foot | -21.5 | 26.1 |

The two rods' bearings are 10 mm apart, centre to centre, and the arms stand exactly half way between
them. That is why the web is 4.4 thick: 10, less a bearing's width of 5, less the 0.6 step that holds
the front bearing off the web's face.

## Fits and hand work

A printed hole is never quite round, and it comes out a little smaller than drawn. So every hole that
a rod has to fit is printed small and then drilled to size by hand. The drills are number
drills, which come in steps fine enough to choose a fit:

| Drill | Size | Where | The fit |
|---|---|---|---|
| #21 | 4.04 | valve disc, valve driver, seal washer | turns or slides on the 4 mm shaft |
| #22 | 3.99 | crank hub, flywheel | a push fit on the shaft |
| #31 | 3.05 | pistons, piston rods' eyes, eccentric rods' small ends, cheeks | a 3 mm pin turns in it |
| #32 | 2.95 | the piston rods' other end | a 3 mm pin presses into it |

The arms' holes are not drilled. They print upright: the fit test finds the size that a 3 mm pin
presses into, for the middle and top holes (2.9 as drawn), and the size of the pivot eye that turns
on the bushing (5.9).

Screws cut their own thread in a 2.6 mm hole, or the hole can be tapped M3 first. Tapping is worth
doing for the three set screws, for the cap's screw (which has only 3.9 mm of thread to hold by) and
for the eight holes in the two clear parts, where a self-cut thread could crack the plastic.

Other hand work:

- **The shaft** gets two flats, filed on the same side, for the crank hub's and the flywheel's screws.
  Each is 7 long and 0.4 deep, so the rod measures 3.6 across it. The screws' seats are cut a
  millimetre lower than they need to be, so a screw that is a little short, or a flat that is a little
  deep, still clamps.
- **The valve's two faces** are rubbed flat on fine abrasive paper on glass: the back of the column
  and the face of the disc.
- **The tube** is cut into two pieces 35 long, with the ends square and the sharp edges taken off.
- **The pins** are cut from 3 mm rod and their ends rounded.
- **The crank's two lug slots** are drawn a tenth of a millimetre wider than the lugs. If the lugs
  will not push in, the slot is eased with a needle file. This is the one fit that the fit test has
  no piece for.

The fits that matter most can be tried before anything large is printed. The fit test has four piston
slugs 0.05 apart, three O-ring grooves, three crank spigots, four pivot eyes, both bearing pockets
and one of each hole. `docs/PRINT_AND_ASSEMBLY.md` says how each should feel.

## The numbers

These are worked out, not measured. No engine has been built yet. A newton (N) is about the weight
of a small apple. A torque of 1 N·mm is one newton pushing 1 mm from the shaft's centre, and a
millijoule (mJ) is the work one newton does in pushing through 1 mm.

| | |
|---|---|
| Bore and stroke | 26 × 19.1 mm, twice |
| Swept volume | 20.3 cm³ a turn |
| Push on each piston | 0.53 N for each kPa: 1.6 N at 3 kPa, 5.3 N at 10 |
| Work in one turn, before losses | 20 mJ for each kPa: 61 mJ at 3 kPa |
| Torque, averaged over a turn, before losses | 3.2 N·mm for each kPa: 9.7 N·mm at 3 kPa |
| Greatest torque in the turn | 10 N·mm for each kPa: 31 N·mm at 3 kPa |
| Pull on each eccentric rod | about 1.06 N for each kPa: 3.2 N at 3 kPa, 10.6 N at 10 |
| The two rods bend the shaft with | up to 11 N·mm for each kPa: 34 N·mm at 3 kPa |
| Air used | 20.3 cm³ a turn, plus leaks |
| Arms lean | 0 to 10.5° outward, never inward |
| Piston rods tilt | 3.4° at most |

Estimates that depend on how well it is made:

- **Friction** is about 2 N·mm at 3 kPa, the valve disc being the largest part. That leaves most of
  the 9.7 N·mm.
- **Leaks** past the two pistons are about 0.02 litres a second at 3 kPa if the gap is the 0.05 mm
  drawn. At 0.1 mm they would be eight times that: more than half of what the compressor can make.
- **Speed.** On 0.15 to 0.19 litres of air a second it should turn at 350 to 450 turns a minute
  with nothing to drive. The printed compressor can move up to 0.28 at its full speed (worked out,
  not measured), and could drive it faster. It should keep turning down to 1 or 2 kPa.
- **Slowest speed.** Below about 100 turns a minute the wheel does not hold enough to carry the engine
  through the half turn with no push, and it stops. Above 200 it should run evenly.

**The space that is not swept** is large: 6.4 cm³ between the crowns and in the passages, against
20.3 swept. In an engine that expands its steam, that would waste a third of it. Here it costs about
one part in a hundred, because at 3 kPa the air is squeezed by only 3 %: filling 6.4 cm³ takes
0.2 cm³ of extra air.

## Smaller departures from the book

Besides the changes in the table near the top, and the pins all being 3 mm rod, these sizes are not
the book's times one and a half:

- **The column** is 117.6 tall where the book's would be 111.9. Its top is level with the top of the
  cylinder block, as in the book, and the block is taller because it holds a wider tube.
- **The column stands 21.5 behind the foot's front edge**, not 11.9. The crank stack in front of it is
  deeper, because there is a ball bearing between each pair of discs. The foot is the book's size.
- **The crank discs** are 32 across (33.3), and 2.5, 4.4 and 2.0 thick (1.2), to carry the lands the
  bearings sit on.
- **The eccentric rods** are 8 wide at the crank end, narrowing to 7, and 4 thick (9.5 and 4.8), with
  a ring 19.5 across for the bearing where the book has a strap.
- **The piston rods' eyes** are 10.4 wide with a 5.8 slot (9.5 and 5.0), to give the arm room.
- **The wrist pin** is 8.8 behind the crown, not at the middle of the piston (10.7), because the
  crowns stop 5 mm apart instead of 1.2. The inner pair of grooves moved toward the ends with it.
- **The arm's neck** begins 16 below the top hole (about 10), to clear the end of the tube.
- **The piston grooves** are V's 0.5 deep (0.2), so that they print.
- **The flywheel** is 16 wide (19), with spokes where the book's has a web.

## How it was checked

- **The linkage.** `layout.py` works out where every pin is at any crank angle. A second calculation,
  written separately from the book's dimensions, gives the same positions.
- **The motion.** The built parts are put together in SolidCraft with a joint at every pin, and the
  crank is turned through a whole turn in 24 steps. At each step the solver's piston positions are
  compared with `layout.py` (they agree to 0.0000 mm), every pair of bodies is tested for overlap
  (none), and every pair of parts that are not jointed to one another is measured (none comes within
  0.45 mm). `scripts/verify.py` does this in every build.
- **The parts.** Every printed part is one closed solid and its STL has no open edge. Every part is
  checked, the way up it prints, for faces that would sag without support; three small ones are
  accepted by name in `scripts/overhangs_ok.txt`.
- **The valve.** Its timing was measured from the built shapes, by sweeping the disc over the port in
  small steps and testing which openings overlap: air in from 5° to 165°, out from 175° to 355°, and
  never both. The same sweep with the disc set for the other direction gives the same figures.
- **The print project.** Bambu Studio sliced every plate, and each part was found where it was put.
- **A second look.** The front half (frame, cylinder, crank and arms) was then gone through again
  from four sides: how it prints, the order it goes together in, its arithmetic, and whether it
  would work. Among other things, the pistons could not have been put into the tubes in the order
  first planned, nothing settled where a bearing sat in its rod or how deep a wrist pin went, and
  the set screws only just reached the shaft.
- **A third look.** Last, the whole model and its documents were gone through once more: the valve,
  the chest and the flywheel, the build guide step by step against the built parts, and the figures
  in these documents against the scripts and the book. That found, among other things, that
  pushing the flywheel on as the guide first said would have dragged the shaft forward, and that
  the valve's seat was a thin skin over hollow infill.

Every fault found in those two looks was checked a second time before it was acted on, and those
that held are fixed.

## What has not been checked

Nothing here has been printed or run. In particular:

- whether a printed piston can really be made to fit a bought tube within 0.05 mm, and how much the
  tube itself varies;
- how flat the valve's two faces come out after rubbing, which decides how much the valve leaks;
- the friction and leak figures above, which are estimates;
- how firmly a greased O-ring holds a tube half. The air pushes each half outward with only 0.5 N at
  3 kPa, and a ring should grip with ten times that, but nothing else holds it;
- threads cut in the clear parts; how well the clear parts hold air, printed in clear PLA or in
  clear PETG; and how much shows through them;
- how long a brass or an aluminium shaft lasts. The figures under "Which metal" are worked out from
  handbook strengths, not tested;
- running backward, which has been checked only on the computer;
- the wheel weights' size. The rim is made for strips measured on the first engine (segments 10.6 mm
  along the strip), and another make may differ;
- how well the tyre grips its ribs, and how the crank's lugs fit their slots;
- how the engine behaves above 10 kPa. It is not made for the book's 15 psi.
