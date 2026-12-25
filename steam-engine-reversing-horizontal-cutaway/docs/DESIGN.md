# Design

How the engine works, how it is laid out, why each choice was made, and how the
result was checked. Dimensions are millimetres. The viewer stands in front of
the engine: X runs along it (cylinder at −X, crankshaft at X = 0), Y runs front
to back, Z is up from the table. Heights written "above the axis" are measured
from the crankshaft and cylinder centre-line, which is 70 mm above the table.

![Front view](../snapshots/front.png)

## The reference

The model follows a classic kind of classroom demonstration engine, a metal
sectioned engine about 356 mm long that several educational suppliers sell.
The starting point was photographs and a video of one of them, the Eisco
PH0483. Nothing was taken from any maker's drawings, and this project has no
connection with Eisco or any other supplier. What marks the type:

- A long, low, tapered plinth with an oblong well in the middle of its top.
- A sectioned cylinder block on four thin splayed legs at the left, with a
  glass plate larger than the casting screwed over the cut face. The block is
  stepped: a narrow valve chest on top of a wider cylinder.
- Two slim bars running from the cylinder to the crankshaft bearing, the
  crosshead sliding between them.
- A red flywheel and a red connecting rod; everything else grey or bright.
- A valve gear made of flat bright links standing in front of the frame, with
  a hand lever and a notched quadrant at the far right.

At full size such an engine has a crank radius of about 23 mm, a flywheel
about as tall as the cylinder block, and a base about 100 mm deep. This model
is 0.73 of that, the largest size whose base still fits the A1's 256 mm plate
(on the diagonal).

What makes these engines look light is that nothing is thicker than its job
needs: the frame is two bars, the links are strips, the cylinder block is only
as deep as half a bore plus a wall. This design keeps to that.

## How it works

Air under pressure (on a real engine, steam) fills the **steam chest**, a box
on top of the cylinder. The floor of the chest is flat and has three slots in
it. The outer two, the **ports**, lead down to the two ends of the cylinder; the
middle one is the **exhaust**, open to the room.

The **slide valve** is a small block that slides to and fro on that floor. It is
hollow underneath. When it moves to the right it uncovers the left port: air
from the chest rushes into the left end of the cylinder and pushes the
**piston** to the right. At the same time the valve's hollow joins the right
port to the exhaust, so the air on the other side of the piston can get out.
Half a turn later the valve has moved to the left and everything swaps over.

The piston pushes and pulls the **crosshead**, which slides between two guide
bars so that the piston rod stays straight. The **connecting rod** joins the
crosshead to the **crank**, and turns the to-and-fro into round-and-round.
Twice a turn the connecting rod and the crank lie in a straight line (the dead
centres), where pushing does nothing; the **flywheel**'s momentum carries the
engine past them.

The valve has to be driven by the engine itself, a quarter of a turn ahead of
the piston: when the piston reaches the end of its stroke, the valve should be
in the middle of its travel, just about to let air in behind it. A second,
smaller crank does that. Here it is a **return crank** on the end of the crank
pin, set 90° ahead of the main crank, and its throw is the **eccentric**.

To run the engine backwards, the valve must lead the piston by a quarter turn
the other way. That is what **link motion** does. The eccentric rocks a curved,
slotted **expansion link** about a fixed pivot, the **trunnion**. A **die block**
sliding in the slot drives the valve. With the die near one end of the slot the
valve copies the link's rocking one way; near the other end it gets the same
motion reversed; and with the die at the trunnion, which does not move, the
valve stands still and the engine stops. A hand **lever** moves the die.

`scripts/kin.py` solves all of this as geometry: for any crank angle and
lever position, where every pin is, how far the valve has moved, and by how
many degrees it leads the piston.

## Cylinder and valve

![Cylinder](../snapshots/cylinder.png)

The block is cut 3 mm in front of the cylinder axis, not on it. That keeps
the whole 4 mm piston rod behind the window (2 mm clear acrylic, or a printed
one) and lets the glands be complete bushes with one flat. The piston is a
disc with the same flat; the window closes the bore.

- Bore 24, stroke 34, piston 11 long, 2.5 mm clear at each end of the stroke.
  The ports are 2.2 wide, so the piston never covers them.
- Port face 30 mm above the axis. Two steam ports 2.2 wide with 2.6 bridges,
  exhaust port 4.4 wide between them, all 10 mm deep into the block.
- The passages curve from the ports to the ends of the bore, as on the
  demonstration engines. The exhaust drops into a round pocket and leaves
  through the back.
- The D valve is 14 long with a 9.6 cavity: exactly as long as the ports are
  far apart, so it has no lap and admits air for the full stroke. A
  demonstration engine on a few kilopascals wants every bit of that.
- The valve is not fixed to its spindle. A small driver block pressed on the
  3 mm spindle sits in a notch in the valve and pushes it along. The spindle
  itself lies in a step in the valve that is open to the front and to the
  top: there is nothing above the spindle for it to lift the valve by, so
  the valve stays down on the port face however the spindle sits.
- The spindle has no guide but its gland, so the gland is a bush 12 mm long.
  The spindle cannot tilt more than a degree in it.
- Each of the three ports has a lintel across its mouth, against the window:
  1.6 mm deep (1/16 in) and 1.2 mm high, flush with the port face. A valve leg
  is exactly as wide as a steam port, and at the end of its travel it lies
  wholly over the exhaust port, so without them the front of a leg had nothing
  under it and dropped into a port as it crossed (the first printed engine
  caught there). With them, a leg crossing any port rests on the lintel at the
  front and on the 2 mm of port face behind the port. The air passes behind the
  lintel, through 84 % of the port's depth, and the passage still shows below it.
- The valve's exhaust cavity shows in section at the window but stops 1.2 mm
  short of the valve's back face, so air in the chest cannot pass round the
  back of the valve straight to the exhaust.
- The mouth of the bore is 23.2 wide at the cut and the piston is 23.8. The
  two lips are eased by 0.33 mm so the piston drops in, but only along the
  14 mm at the head end where the piston stands at dead centre. Along the
  rest of the stroke the bore wraps the piston with no way past it.

### The stand

The demonstration engines stand the cylinder on two cast trestles, each a
top bar with two thin splayed legs. The first design copied that: two leg
frames, each leg 3 × 4.6 mm, meeting a top bar three times as thick at sharp
corners. Cast iron takes that; printed PLA did not, and a leg cracked at its
top when the engine was handled.

So the stand is now one arched piece, the cylinder's full 19 mm depth. Seen
from the front its legs splay as before, but they sweep into the top on 8 mm
curves and flare into the feet on 4 and 6 mm curves, with no sharp inside
corner anywhere. A window through each end, along the engine, leaves a front
and a rear leg there, each 4.5 mm deep and 5.1 mm across the leg, so that
seen from an angle it still stands on four legs. Each of those is 1.7 times the old leg's
section, and two to two and a half times as strong in bending, before the
sharp corners are counted. It prints lying on its front face, so every layer runs along
the legs, the strong way; printed standing up, the layers would run across
them. The windows are pointed front and back, 45° each side, so their tops
print without a bridge. Its screws are where the two frames' were, so the
base did not change.

### What keeps the air in

Nothing in this engine has a seal. Three things do the work.

**Pressure seats the valve, twice.** The air in the chest presses on the
whole back and top of the valve, while its hollow is open to the exhaust. At
3 kPa that is about 0.45 N holding it on the port face, forty times its
weight. The same is true front to back: the hollow shows at the window but
is closed at the back, so the chest pushes the valve forward against the
window, and the window closes the hollow. The valve has 0.2 mm of room to
move forward and do it.

**The piston relies on a close gap.** Air through a thin gap goes with the
cube of its height, and inversely with its length. The piston is Ø23.8 in a
Ø24 bore, 0.1 mm clear all round and from the window, and 11 mm long. With
0.2 mm and 8 mm it would pass roughly six times as much.

**Grease closes what is left.** A film of silicone grease on the piston, the
valve and the lands of the cut face fills the layer lines and seals the
window to the casting.

Estimated leakage at 3 kPa, dry, in litres per second:

| Path | With looser, shorter fits | As designed |
|---|---|---|
| Past the piston | about 0.5 (0.2 mm gap, 8 long) | 0.09 (0.1 mm gap, 11 long) |
| Valve front to window | about 0.1 if it stood 0.2 off | near none once seated |
| Piston rod gland (half of each turn) | 0.03 | 0.03 |
| Valve spindle gland | 0.035 (3.9 long) | 0.011 (11.9 long) |
| Total | about 0.7 | about 0.13 |

The engine itself uses 19 cm³ of air a turn, 0.04 l/s at 120 rpm. Lungs give
a litre a second for a few seconds; a tyre inflator gives 0.17 to 0.2 l/s
(10 to 12 l/min) and no more, whatever pressure it could reach. The looser
fits would leave such a pump holding a few tenths of a kilopascal: not enough
to turn the engine. As designed it holds about 3 kPa dry, and more with
grease. These are estimates from the drawn gaps; a print adds its own
roughness, which is why the fit test includes a slice of the bore.

## Frame and pedestals

The frame is one 5 mm plate lying in the plane of the piston rod. At the
cylinder it turns into a flange, screwed to the cylinder's end. At the other
end it is a ring that sits on a boss of the front bearing pedestal, so the
pedestal locates the frame and the shaft runs in the pedestal's bearing alone.

The ring alone held the frame up and down but not front to back, so the frame
was a 160 mm cantilever off the cylinder in its thinnest direction. On the
first printed engine it flexed easily, and the motion bracket, which is
screwed to the frame, swung with it. So the front pedestal has an arm that
reaches 26.5 mm toward the cylinder behind the frame's spine, and an M3 × 10
from the front ties the frame to it. The screw is 27 mm from the shaft, so its
head and washer clear the crank web turning in front of the frame. The arm's
face is also the stop the frame slides back against when it goes on.

A printed shaft turning in a printed bore, with about 1.5 N on it, would cost
roughly a fifth of the work a steady breath can do. So the crankshaft runs in
two ball bearings: a 687ZZ in the front pedestal and a 624ZZ in the rear one.
The pedestal heads are 9.6 mm in radius to hold them. The front pocket faces
the print bed, so behind the bearing it narrows as a 45° cone rather than a
flat roof, and prints without support. The rear bearing stands 0.8 mm out of
its pedestal, so that only its inner ring touches the turning hub. Behind
each pocket is a hole wider than the bearing's inner ring and narrower than
its outer ring: 10 mm right through the front pedestal, 8 mm through the back
of the rear one. To get a bearing out, push a drill shank through that hole
(8 mm or 5/16 in for the 687, 5 mm or 7/32 in for the 624). It presses on the
inner ring and the bearing comes out. So the bearings can be kept when a pedestal is reprinted.

Each pedestal stands on the flat top of the base and is held by two M3 × 12
screws from below, 11 mm apart, so it cannot twist. There are no pockets. The
base prints upside down, so a pocket's floor would hang over the air and print
as a stringy bridge. The screw holes leave a little play. So put the screws in
loosely, push the shaft through both bearings, check that the wheel spins
freely, and only then tighten all four. The front pedestal is also set by its
round boss in the frame. Once the wheel is in the front bearing, the rear
pedestal can only come on along the shaft's axis. It slides on from behind,
over the flat top.

**Corner lugs.** A cast engine bed is bolted down by lugs at its corners. This
base has one at each bottom corner, so it can be screwed to a wooden board
with four #4 × ¾" flathead wood screws. On a board, the engine and the pump
cannot walk or bounce. Each corner sweeps out on a curve of 16 mm radius into
a 45° slope. The slope ends in an upright edge 4.8 mm tall, with a 1.5 mm
round along its top. A lug reaches 7 mm past the base's bottom edge. With
10 mm, the base would not fit across the A1's plate. The screw passes through a
3.4 mm hole, and its head sits in a round recess on a 45° seat, with 4.8 mm of
plastic under it. The screw's own head is 82°, which is too flat to print.
Nothing on a lug slopes flatter than 45° as the base prints upside down, so it
needs no support.

## Crosshead, crank and flywheel

The lower guide bar stops short. The crosshead, an H-shaped slipper that
grips both bars, is offered up under the upper bar in that gap and slid onto
the lower one. The connecting rod carries the wrist pin as part of itself;
the pin passes through the crosshead and takes a screw and washer at the
back, so nothing stands proud at the front where the valve gear swings.
The pin is 10.8 mm long and prints upright. In the first design its screw
cut its thread in a hole 9 mm deep inside the pin, and screwing it in snapped
the pin off at its root. Now an M3 × 16 slides down a 3.4 mm hole through
the whole pin and cuts its thread in the rod's eye behind it, 4.7 mm of it.
The twist of screwing in goes into the eye, the washer only squeezes the pin
along its length, and the steel screw stiffens the pin from inside.

The crank is overhung, as on the demonstration engines: flywheel and shaft are
one print, between the two pedestals. The shaft is Ø6.95 where it passes
through the front bearing, so it slides in. Next to its shoulder, three ribs
1 mm wide and 7.15 mm across grip the bearing's inner ring. A printed shaft
comes out a little small, and thinner ribs print as nothing. The rear bearing
runs on a 15 mm piece of the 4 mm rod that the piston rod is cut from, pressed
into the back of the hub. The crank web is keyed on the front end of the shaft
with two flats and a countersunk screw. The return crank is keyed the same way
on the end of the crank pin.

**A weighted flywheel.** The wheel is 100 mm across, and its rim carries one
whole strip of stick-on steel weights, the 1/8 oz (3.5 g) segments sold for
balancing motorcycle wheels. A strip holds 24 segments, each 10.55 mm long,
13.24 mm wide and 3.6 mm thick, on a tape that brings them to 4.5 mm. Strips
measure 255 to 256 mm, so a segment takes 10.63 to 10.67 mm of strip.

Wrapped round a circle with the steel facing out, a strip closes on itself
when its tape lies about 40.7 mm from the axis, and the segments' outer
corners then come to 45.5 mm, inside the 100 mm wheel with room for a sleeve.
So the rim has a channel with a floor of 24 flats, one under each segment,
so that a rigid segment sits flat instead of rocking on a curve. Each flat is
10.72 mm long, a little more than the longest strip's pitch: a 256 mm strip
leaves a gap of 1.3 mm where its ends meet, a 255 mm one 2.3 mm. Peel the
paper off, wrap the strip round the floor, and the tape holds it while the
sleeve goes on.

Single segments in pockets were the other way. Cut apart, a segment's long
side can lie round the rim, and the wheel needs no widening, but the walls
between pockets leave room for only 17: less steel than now, at the same
radius. Long side across the rim, 21 fit, but in a wheel as wide as the
strip's. A whole strip puts the most steel round the rim, with no cutting and
no walls:

| Weights round a 100 mm wheel | Steel | Inertia of the steel |
|---|---|---|
| 18 M6 nuts in pockets (`--nuts`) | 45 g | 0.85 × 10⁻⁴ kg·m² |
| 17 segments, long side round the rim | 60 g | 1.17 × 10⁻⁴ kg·m² |
| 21 segments, long side across the rim | 74 g | 1.46 × 10⁻⁴ kg·m² |
| One strip of 24 | 85 g | 1.59 × 10⁻⁴ kg·m² |

The channel is open at the front, so the wheel prints on its back with no
support at all. The sleeve has a lip, 0.8 mm thick, that closes the front:
the sleeve slides on from the front until the lip meets the rim, and presses
over ribs on a wall behind the strip. The strip's width needs 13.5 mm across
the rim, so the wheel is 15.5 mm wide, lip included, where it was 14; the
rear pedestal is 1.5 mm thinner, 5.5 mm, to make room, with its back face
where it was.

The strip's size and pitch are set in one place, so that another brand only
means measuring one and building with `./build.sh --weights WxLxT --pitch P`.
Not everyone has wheel weights, and M6 nuts are sold everywhere, so
`./build.sh --nuts` draws the same wheel with hexagonal pockets for eighteen
of them instead; `stl/flywheel-for-m6-nuts.stl` and
`stl/fit_test_bearings-for-m6-nuts.stl` are that version, ready to print.
Those pockets are closed in front, and each pocket's roof is a 10 mm bridge;
the project puts support in them whose top layers are PETG, which bonds poorly
to PLA, so that the support should break out of the closed pocket.

A line stands 0.6 mm proud along the front of one spoke, so that a strobe
can time the wheel; it is seen through the wheel, and it prints on top of the
spoke. It used to cross the rim's front, but that is now the sleeve's lip,
which prints face down.

| | A plain printed wheel, 72 mm | 76 mm, twelve M6 nuts | This wheel, eighteen M6 nuts | This wheel, a strip of 24 wheel weights |
|---|---|---|---|---|
| Mass as it runs | 29 g | 66 g | 101 g | 127 g |
| Moment of inertia | 2.4 × 10⁻⁵ kg·m² | 6.1 × 10⁻⁵ kg·m² | 1.8 × 10⁻⁴ kg·m² | 2.3 × 10⁻⁴ kg·m² |

Inertia sets the slowest speed the wheel can carry the engine over the dead
centres, which goes as one over its square root, and how much the speed
wavers within each turn, which goes as one over the inertia itself. With a
3 kPa breath, and friction guessed at 1.5 mN·m with bearings, the slowest
speed falls from about 70 rpm for the plain wheel to about 11 for this one.
The friction figures are guesses, so read this as "markedly slower and
steadier", not as a prediction. A steadier wheel also helps the governor: the
slower the engine's speed changes, the less it overshoots.

**The slot.** The wheel's axis is 40 mm above the base's top, so a 100 mm
wheel dips 10 mm into the base. It turns in a slot through the top, between
the two pedestals, 5 mm clear of the rim all round. Under the top, a wall each
side of the slot runs down to the bottom of the base, and a floor joins them.
A slot open underneath acted like a tuning fork: printed, its two sides
pulled in by over a millimetre as the plastic cooled, and the wheel rubbed.
The floor's top is a V, 45° each side, so when the base prints upside down it
is a pointed roof and needs no support. Anything that falls in lies in the V,
well below the wheel. The slot comes out through the base's end above the
floor, so a belt's lower run can still leave the wheel that way. Each wall
runs into the base's sloping end wall.
The rear wall has a gap from bottom to top, so a key still reaches the rear
pedestal's two screws. The slot is 18.15 mm wide. The wheel has 1.65 mm to
its front edge and 1.0 mm to its back one, which is level with the rear
pedestal's face. The slot's end through the top is square: a curved end would
leave a thin edge of the top hanging in the air while the base prints, and
Bambu Studio refuses it.

**Power take-off.** The sleeve is the belt pulley. It is 4.1 mm thick with a
90° V groove 2.2 mm deep, in line with the governor's pulley, which takes a rubber band or a
round belt up to 2 mm. A 2 mm belt lies level with the rim, so it clears the
slot as the wheel does. The groove is on the rim and not on a separate small
pulley because what a model engine usually drives, a dynamo, wants speed: a
98 mm pitch circle against the 8 mm of `pto_pulley` on the driven shaft is a
step-up of twelve to one. The strip's ring sets how far out the weights sit,
so the sleeve takes what is left of the radius.

## Valve gear

![Valve gear](../snapshots/valve_gear.png)

The gear is a link motion driven by a single return crank, worked out from
first principles in `scripts/kin.py`:

1. A **return crank** on the end of the crank pin carries a small pin 5 mm
   from the shaft centre, 97.3° ahead of the crank. This is the eccentric.
2. The **eccentric rod** (77.6 long) rocks the **expansion link** about a
   fixed **trunnion** by ±22°.
3. The link has a curved slot. A **die block** in the slot is carried on the
   end of the **radius rod**, whose other end drives the valve spindle. The
   slot's radius equals the radius rod's length (66.4), so in mid gear the die
   sits on the trunnion and the valve stands still however the engine turns.
4. The **reversing lever** moves a **reach rod**, which turns the **weigh
   shaft**; an arm on the weigh shaft raises or lowers the radius rod through
   a **lifting link**. Die above the trunnion: the engine runs one way. Below:
   the other.

The trunnion lies inside the sweep of the connecting rod, so it cannot be
held from behind. A bracket standing on two posts reaches round the front of
the gear to hold it, as the bent strip does on the demonstration engines.
It is 4.5 mm thick, half as thick again as a link, about three times as stiff
against bending toward the viewer. It grows toward the viewer, where nothing
moves. Round the trunnion and the weigh shaft a counterbore takes each screw
and washer down to where a link's face would be, so those two pins stay short.

What holds the die block: a square step runs round the front of the slot and
the die has a flange in it, so the die cannot come out through the back of
the link. The radius rod's 5 mm pin runs right through the die, and an M3 × 6
and a washer in its end hold the die on it: the washer bears on the pin's end,
0.2 mm clear of the die. So the link is caught between the die's flange in
front and the radius rod behind, and neither the die nor the link can come
away, however the parts bend. The screw's thread runs through the pin and on
into the rod behind it, so screwing it in does not twist the pin alone. The
die stands 0.35 mm out of the back of the link, so the radius rod bears on the
die and not on the link.

The screw head and washer stand 2.15 mm in front of the link, and in mid gear
the die passes under the trunnion pad. So the pad is a short bar across the
link, standing on the rims either side of the step, with a tunnel 2.6 mm high
along the slot under it; its roof, 2.8 mm thick, carries the trunnion pin, and
the motion bracket stands just in front of the roof. The pad is only 7.5 mm
long along the slot, so that at the ends of the slot the die is clear of it:
there the die drops straight in from the front, and there its screw goes in.
Both were checked in CAD, the die dropped in at each end and slid under the
pad, and a washer-sized cylinder run in along the screw's path, against
controls that must touch. The slot and the die are 1 mm wider than at first
(7.2 and 7.0) to hold a 5 mm pin with a screw in it: a 4 mm pin with a 2.6 mm
hole would split, as the wrist pin broke.

The first design had the flange at the back, in a slot that flared toward the
back. On the first printed engine the die came out of the back of the link
when the valve caught: the slot was open that way, and the pin was in the die
only 2.2 mm. The play in the pivots between the bracket and the radius rod,
and the bracket bending, add up to about that much. The step is square rather
than sloping: a slope would push the die toward the radius rod whenever the
link pushed it sideways. It also prints without overhangs: the link prints
back down, so the step is open upward, and the die prints flange down. Along the slot, the
die is wherever the radius rod puts it, and the radius rod hangs from the
lever through the lifting link, the weigh shaft and the reach rod. So the
lever's detent holds the die. In the end holes the die stands 6 mm from the
middle of the slot and slips 0.6 mm either way as the engine turns; the slot
gives it 7.8 mm, where the die's end meets the slot's end. That is the stop
if the lever is pushed past an end hole, about 3° further on.

The flywheel's rim covers the back of the lever joint, so both ends of the
reach rod are pivots like the rest: a boss through the eye, and a screw and
washer from the front.

The assembly carries both stops as joint limits, so dragging a part there ends
where the print does: the `Reversing lever` joint runs from one end hole to
the other, and `Die in slot` from one end of the slot to the other.

### Numbers

| Gear | Lever | Die from trunnion | Valve travel | Valve leads piston by |
|---|---|---|---|---|
| Ahead | 64.3° | +6.0 … +6.9 | −2.80 … +2.80 | +89.9° |
| Stop | 75.0° | 0.0 | 0.00 | — |
| Astern | 84.6° | −5.9 … −6.6 | −3.03 … +2.82 | −90.1° |

Two things were found on the way and are worth knowing if the gear is changed:

- With the trunnion set behind the slot, the die slid 4–6 mm in the slot
  every turn and the two gears gave different valve travel. Putting the
  trunnion on the slot's centre-line cured it. That is why the link has a pad
  bridging the slot at the trunnion, and why the radius rod runs behind the
  link.
- A lifting link hanging straight down still let the die slip in ahead gear.
  Leaning it 15° and choosing the weigh shaft position by search brought the
  slip under 1 mm in both gears.

## Depth

Everything in front of the frame is a 3 mm link in one of six layers, half a
millimetre apart. The reversing rods are behind the frame, out of the way.

| Y | Layer | What is in it |
|---|---|---|
| +30.5 … +36 | | rear pedestal (its bearing stands out to +29.7) |
| +14 … +29.5 | | flywheel |
| +6.5 … +9.5 | B2 | reach rod |
| +3 … +11.5 | | front pedestal |
| +3 … +6 | B1 | reversing lever, rear arm of the weigh shaft |
| −2.5 … +2.5 | | **frame**, crosshead |
| −7.5 … −3 | | crank web |
| −11 … −8 | | connecting rod |
| −14.5 … −11.5 | L3 | return crank, radius rod, lifting arm |
| −18 … −15 | L4 | expansion link and die block, lifting link |
| −22.5 … −19.5 | L5 | eccentric rod |
| −23.4 … −18 | | the trunnion pad: a tunnel −20.6 … −18 for the die block's screw, under a roof |
| −28.1 … −23.6 | L6 | motion bracket (4.5 mm; the trunnion and weigh shaft screws sit in counterbores) |

Each part has its bosses and pins on one side only, so it prints flat on the
other.

## Joints and fits

| Joint | Fit |
|---|---|
| Pivot | Ø5.5 printed boss in a Ø5.8 eye. The boss stands 0.2 proud of the eye; an M3 screw and a Ø7 washer in its end keep the link on without pinching it |
| Keyed fits | Round pin with two flats in a matching hole: 0.15 clearance |
| Front bearing | 687ZZ in a Ø14.1 pocket, with a Ø10 hole behind it to push it out. The printed shaft is Ø6.95 and slides through; three ribs 1 mm wide and 7.15 across (`shaft_grip_d`) grip the inner ring |
| Rear bearing | 624ZZ in a Ø13.1 pocket, with a Ø8 hole behind it to push it out, on a 4 mm metal pin pressed into the hub (Ø3.95, `gov_press_d`) |
| Flywheel tyre | The sleeve over the weights: Ø91.8 bore over a Ø91.5 wall behind the strip; 24 ribs, reaching 0.1 into the bore, take up the clearance |
| Weight channel | 13.5 across the rim for a 13.24 mm strip, on 24 flats 10.72 long; the segments' corners stay 0.3 under the tyre. With `--nuts`: hexagonal pockets 10.2 across the flats for M6 nuts |
| Crosshead | 0.15 above and below each bar, 0.2 at the sides |
| Piston | Ø23.8 in Ø24, 11 long; the flat stands 0.1 off the window. Both follow `piston_gap` |
| Die block | 7.0 in a 7.2 slot; its front flange 8.8 in a step 9.2 wide and 1.2 deep, 0.1 clear front and back. The radius rod's 5.0 pin in a 5.2 hole, held by an M3 × 6 and a washer on the pin's end |
| Metal rods | Every 4 mm rod that is pressed in (piston, crosshead, tail pin, the governor's) goes into Ø3.95 (`gov_press_d`); the 3 mm spindle into the driver's Ø2.9 (`rod3_press_d`); glands 0.2 larger |
| Valve knuckle | Slides on the spindle (Ø3.1) and is clamped by a screw from above: this is the valve adjustment |
| Screws | M3 into a Ø2.6 hole forms its own thread; Ø3.4 where it passes through |

The reversing lever has a cone on its face that drops into one of three holes
in the quadrant. The lever is thin enough to spring over between them. The
first printed lever crept out of its hole: its cone was 0.9 mm tall, and with
the lever standing 0.5 mm off the frame it reached only 0.4 mm into the hole,
and loosely. Now the cone is 3.0 mm across and 1.5 mm tall, at 30° from its
axis, so it reaches 1.0 mm into the hole, and the lever has to spring back
that far to leave it: about two and a half times the push it took before. At
the frame's face the cone is 2.42 mm across in a 2.45 mm hole, so it sits on
the hole's edge with no rattle; a printed hole comes out a little small, which
gives it a slight preload. Bent back 1 mm between holes, the lever's PLA works
at about 14 MPa, well inside what it takes, and the grip needs only about 4 N
to change gear.

The rods carry very little. The piston rod takes the push on the piston along
its length, about 0.3 N for each kPa (the bore is cut open for the window, so
the air pushes on less than a whole 24 mm circle). The tail pin carries part
of the wheel's weight and of that push: a few newtons while the engine runs,
and under 20 newtons even if it stalls with the inflator's stop at 0.7 bar,
the highest that `PRINT_AND_ASSEMBLY.md` allows. So the rods need not be
steel: brass, which is far easier to saw and file by hand, is strong enough,
and so is hard aluminium (6061, 6082 or 2011). Soft aluminium wire would be
strong enough too, but it bends in the hand and will not stay straight. What
matters is that the rod is metric, to size and straight: the 4 mm rod has to
slide into the 624 bearing.

Fits differ from printer to printer, so `scripts/fit_test.py` makes
four small coupons that carry every one of them. The pins piece has the pivot
boss, the keyed pin, a socket for each pressed rod (4 mm and 3 mm), and three
holes for the governor's turning rods. The link has four eyes for the boss.
The bearing piece has both pockets and three ribbed stubs for the 687. The
bore piece is a slice of the cylinder to try the piston in. Where a fit is
tried at several sizes, 0.1 mm apart, each size is marked with dots, and two
dots is always the size the parts are drawn with. The nut version adds one
nut pocket. Put the sizes that fit in `fits.json` and build again.

## The governor

![The governor](../snapshots/governor.png)

A governor is how a mill engine kept its speed without anyone watching it. This
one is driven from the engine, its balls fly out as the engine speeds up, and
as they rise they open a valve that lets some of the engine's air escape.

**How the head balances.** Two arms hang from pins on a cap at the top of a
spindle, each with a ball on its end. A link from partway down each arm runs to
a sleeve that slides on the spindle. Spun, each ball wants to go straight on,
and the arm has to pull it round: the faster the spin, the harder the pull and
the further out the ball swings, until gravity, pulling it back down and in,
balances the spin. For a ball alone, tan θ = ω²r/g, where θ is the arm's angle
from hanging straight down and r is how far the ball is from the spindle. The
balls' rise lifts the sleeve, and the sleeve's height is the governor's
answer.

The arms' pins are 10 mm out from the spindle, not on it. That widens the
range of speed over which the balls move, so the climb is easier to watch.
`scripts/gov_kin.py` does the sums with every moving part counted (the
weight of the sleeve, its collar and its share of the valve's lever hangs on
the links and raises every speed a little):

| Arm angle | Spindle speed | Balls alone | Sleeve lift |
|---|---|---|---|
| 25° (at rest) | 130 rpm | 125 rpm | 0 |
| 35° | 144 rpm | 138 rpm | 2.5 mm |
| 45° | 159 rpm | 153 rpm | 5.5 mm |
| 55° (against the cap) | 180 rpm | 173 rpm | 9.0 mm |

The balls are 16 mm stainless steel ones, 16.7 g each. Each sits in a clamp
of two printed halves, split on the arm's plane: a ring round the ball with a
tab along the arm, the cavity the ball's own shape, so that the ball shows
through both faces and cannot fall out. One M3 screw through the tab and the
arm's end holds the halves together. With its clamp a ball weighs 20.5 g,
three and a half times the 22 mm printed balls of the first design, and that
weight is what lets the head be small: arms 40 mm from pin to ball, links 22
mm from 16 mm down the arm to pins 9 mm out on the sleeve. At rest each arm
leans against a stop on the cap at 25°; at 55° the sleeve meets the cap's
tube. The clamp's tab has to stay clear of the link's eye, which is what sets
the arm's length; at full swing the clamps sweep a circle 52.8 mm in radius.

**The drive.** A belt from the flywheel's groove turns a lay shaft that runs
front to back beside the stand, and a pair of bevel gears, 16 teeth to 32,
turns the spindle. The gears halve the speed so that the pulley can be small:
for the spindle to turn with the engine, the pulley would otherwise have to be
as big as the flywheel. Nobody knows yet how fast this engine runs, so the
pulley has three grooves:

| Groove | Pitch | Spindle per engine turn | Balls rise from | Fully out at |
|---|---|---|---|---|
| Front | 44 mm | 1.11 | 117 rpm | 162 rpm |
| Middle | 37 mm | 1.32 | 98 rpm | 136 rpm |
| Back | 31 mm | 1.58 | 82 rpm | 114 rpm |

The belt runs in whichever suits the engine; it is drawn in the middle one.
Each groove is the flywheel's 90° V, 2.2 mm deep, for a 2 mm round belt. The
path round the wheel and the pulley is 450 to 467 mm, depending on the
groove: a 2 mm coil-spring belt of the kind sold for model steam engines,
joined at about 430 mm, stretches enough to run in any of them.

**Where it stands.** Behind the frame, between the flywheel and the
cylinder, where it can be seen from behind next to the parts it governs.
There the balls have to clear two tall things: the cylinder (118 mm high,
ending at x −162) and the weigh shaft and reach rod (113 mm high, from x
−76.5). The spindle stands midway between them, at x −119. Along the engine
that leaves 43 mm either side, too little for the balls to swing round in,
so the spindle stands back from the engine as well: 58 mm behind the piston
rod, just behind the base. Seen from above, the clamps' circle then stays 7
mm from the cylinder's corner and 12 mm from the weigh shaft, and at full
swing, the only time they reach over the frame, they are well above it.

The spindle's place is set by the drive. The belt runs straight back from
the flywheel's groove to a pulley in the same plane, on a lay shaft that runs
away from the engine: through a bearing block standing on the base's back
edge, then to the pinion. A bevel pinion's wide end lies 20 mm from the point
where the two shafts cross, so the spindle stands 20 mm behind it. The arm
pins are 150 mm up, high enough that the balls pass over the pulley and the
belt when they swing toward the engine. The belt's lower run leaves the
flywheel low in its slot and climbs to the pulley through the gap where the
slot meets the oblong well, so the base needed no new opening.

The spill valve, its lever and the stand's side plate are on the
cylinder's side of the spindle. The engine's air goes in at the cylinder's
far end, so from there the hose from the valve to the engine is short, and
the pump's hose comes in beside it.

A stand on its own would tip and turn: the belt pulls the pulley toward the
flywheel. The stand's foot lies on the base's top behind the oblong well and
is screwed down into two bosses under it, beside the bearing block. Behind the
base the side plate steps down the base's sloping back and ends in a second
foot on the table, under the spindle. The belt's pull is well under a newton,
which two screws hold easily. The stand is one part, printed on its side
plate.

**The bevel gears.** A straight bevel gear's teeth are cones: every line along
a tooth runs to the point where the two shafts' axes cross. `lib/gears.py`
draws the outline at a tooth's wide end the classic way (the back cone laid
out flat is a spur gear with more teeth, whose involute teeth are easy to
draw), and the gear is a loft from that outline to a copy of it scaled toward
the apex, which makes every surface one of those cones. Module 1.25 at the
wide end, 20° pressure angle, teeth 6 mm long, 0.15 mm taken off each tooth
for backlash. Put together in CAD and turned through a whole tooth, the pair
never touches and the gap between them stays at 0.10 to 0.11 mm: an even gap
is what teeth that roll on each other properly give. Both print on the back of their
teeth. The large gear has nothing behind its teeth: near their wide end the
pinion's tips rise above that plane.

**Friction.** The governor takes its power from an engine that makes very
little (about 9.5 mN·m on average at 3 kPa). The lay shaft and the spindle are
4 mm metal rods turning in printed holes. The spindle stands in a footstep,
its end in a shallow printed socket, so its weight (about 65 g with
everything on it, most of it the steel balls) rubs at a radius of 1 or 2 mm:
about 0.3 mN·m at the crankshaft. The belt costs more. Its tension presses the lay shaft against
its bearing: a band pulled to 0.25 N each side costs about 0.7 mN·m at the
crankshaft. Altogether that is about a tenth of what the engine makes, most of
it the belt's doing. So the belt should be just taut enough not to slip.

![How the spill valve works](spill_valve.svg)

**The spill valve.** A tyre inflator pushes a fixed flow, about 0.2 l/s, and
all of it goes through the engine or leaks out of it. The engine's speed is
whatever that flow gives: pinching the tube only makes the pump push harder.
So the way to slow the engine is to let part of the flow escape before it
gets there. On a light load the engine would otherwise race: by the sums
below, to about 500 rpm.

The air goes through the valve's body on its way to the engine: in through
one barb underneath, out through the other. Inside, the two barbs and the
nozzle share one passage, so the valve would work either way round, but the
body is marked I (from the pump) and O (to the engine), with O the barb
nearer the engine's inlet. On top of the body is a nozzle,
3 mm bore. A lever lies across it, and the lever's flat underside is the pad
that closes it. The lever pivots on a 4 mm rod between two cheeks of the
body, 11 mm beyond the nozzle. Its other end, 47 mm from the pivot, is a fork
either side of the sleeve, and a round pin on each arm of the fork runs in a
groove round a collar under the sleeve. The sleeve rises, the fork rises
with it, and the pad comes off the nozzle by 0.23 mm for every millimetre the
sleeve climbs. Fully open is 0.75 mm, a quarter of the bore: from there on,
the ring of gap round the nozzle's rim passes more than the bore can.

Why this kind of valve. A governor is weak: a push of 10 mN on the sleeve
shifts this one's speed by about 0.8 %, since the balls' weight there comes
to about 610 mN. A valve that slides in a bore, a spool or a butterfly, needs a gap to
move in, and a gap leaks: at 3 kPa a 0.1 mm gap round a 6 mm spool would
pass about 0.09 l/s, half the pump, with the valve shut. A pad on a nozzle
has no gap when it is shut, and it needs no force to move but what the air
puts on it. That is 3 kPa on the bore, 21 mN, pushing the pad open, which the
lever brings down to 5 mN at the sleeve. At rest the governor's weight, 610
mN at the fork, presses the pad onto the nozzle with about 2.6 N. Pneumatic
instruments have sensed position with this "flapper and nozzle" for a
century.

The pins are round because the lever tilts as it rises, up to 11°: a flat
prong across the groove would jam at once, a round pin is the same height
whichever way it turns. The groove's lower face, which lifts the pins, is
flat and printed as a top face. The upper face only pushes them down at rest,
and it is a 45° cone so that the collar prints without support; the collar
is a part of its own, glued on a spigot under the sleeve, because no groove
prints upright without one face overhanging. The two barbs screw into the body, an M8 × 1.25 thread in the
body and a 7.6 mm one on the barb, since printed threads need more room than
cut ones. The engine's own inlet barb is the same, screwed into a boss on
the cylinder's head end: round, 12 mm across (just more than the barb's
hexagon across its corners), standing out 6 mm so that the thread has room. A
barb prints lying on its side, so that its layers run along it
and a knock cannot split them apart; the support under it has PETG for its
top layers, which bonds poorly to PLA, so that the support should break away.
It is tree support: the slicer's normal support, as the project first had it,
also filled the 3 mm bore from end to end. The barb prints in 0.12 mm layers,
because lying down its thread and its ridges are built in layer steps. It is
not finer still because every layer with PETG in it costs a change of
filament: at 0.08 mm the engine's barb plate takes 1 h 26 min in place of
an hour. The valve body is screwed to
the stand through a slot. Sliding it up until the pad meets the nozzle with
the arms at rest closes the valve; sliding it further makes the valve open
later and the engine run faster.

What the sums say it holds, on the pump, with the belt in the middle groove:

| Load | Engine without governor | With governor | Arms | Valve open |
|---|---|---|---|---|
| 2 mN·m | 546 rpm | 112 rpm | 38° | 0.81 mm |
| 4 mN·m | 460 rpm | 106 rpm | 33° | 0.43 mm |
| 8 mN·m | 288 rpm | 101 rpm | 28° | 0.16 mm |
| 12 mN·m | 116 rpm | 98 rpm | 25° | shut |

The load is everything the engine turns, its own friction included; the
engine makes about 9.5 mN·m at 3 kPa. These come from the leakage and work
figures earlier in this document and from the nozzle's flow, so they are a
shape, not a promise: the speed sags by about a tenth from no load to full.

**How it was checked.** In the assembly the belt and the gears are motion
links: the lay shaft turns with the crank at the pulleys' ratio and the
spindle at half the lay shaft's speed. The lever turns on its rod, and the
point between its pins is held on the plane midway up the groove, which is
all the groove asks of the pins. Before the engine's own sweep,
`scripts/verify.py` swings the arms from rest to the stop in four steps, at
eight turns of the engine, with the reversing lever ahead and astern (64
poses). The sleeve's rise and the lever's turn agree with `gov_kin.py` to
0.0001 mm and 0.0001°, the two balls stay level with each other, and nothing
interferes: not the balls with the cylinder, the valve gear or the valve,
and not the clamps with the links. In the engine's sweep the
gears turn with the crank all the way round and stay 0.10 mm apart.

## How it was checked

`scripts/verify.py` opens the SolidCraft assembly, where every joint of the
real engine is a joint in the model. For twelve crank positions at each of
five lever positions (the three detents and the two halfway points the gear
passes through when it is reversed) it:

- sets the lever, holds it as the detent would, and turns only the crank;
- compares where the crosshead and the valve end up with `kin.py`;
- checks every body against every other for interference, with every screw
  and washer (40 screws on the engine, counting the four wood screws in the
  base's lugs, and 13 on the governor), the bearings and the 24 weights
  modelled;
- lists any two parts that are not jointed to each other and pass closer than
  0.45 mm.

Result: the two models agree to 0.0001 mm in all 60 poses. Nothing
interferes except the intended press fits (the rods and pins pressed into
printed holes, the ribs under the tyre and in the bearing), the two clamp
screws, and modelled threads that touch by a few hundredths of a cubic
millimetre. The closest unjointed approach is the bevel gears, 0.10 mm apart as drawn; elsewhere it is the 0.5 mm between layers.
A finer run, every 6° of crank at each of the five lever positions (300
poses), gave the same result.

`../scripts/report.py` confirms each printed part is a single solid, that its
STL is watertight, and gives its size as it lies on the bed. It earned its
place: it found two spots where a round hole just touched a flat face, leaving
a wall of no thickness that an interference check cannot see.

`../scripts/overhangs.py` turns each printed part the way it lies on the plate
and asks SolidCraft for every face that hangs over by more than 45°. A flat
face looking down, or a sideways hole or round more than 8 mm across, stops
the build. Small holes, threads and 45° cones pass. Faces that print well
anyway, such as a short bridge, are listed in `scripts/overhangs_ok.txt`, each
with its reason. Its first run found the tyre lying lip up, with its thin lip
hanging over the air; now it prints lip down.

## Parameters and names in the SolidCraft files

The generator does not write bare numbers into the designs. A value such as
"the front face of layer 4" is carried through the Python as a number together
with the expression it came from, and written into a feature as that expression
(`y_l4_front - y_l6_back - 0.2`). Each design is given the parameters its own
features use and the ones those are derived from, so the chain is complete in
every file.

- Depth is fully parametric. Plane offsets, extrusion distances and hole
  depths are expressions of the stack: `frame_t`, `layer_gap`, `link_t`,
  `web_t`, `pad_room`, `pad_tunnel`, `pad_roof`, `bracket_t`.
- Round features sized by a fit carry a diameter dimension on `pin_d`, `eye_d`,
  `tap_d`, `clr_d`, `bearing_fit`, `piston_gap`, `gov_press_d`, `rod3_press_d`,
  `gov_run_d` or `shaft_grip_d`.
- Repeats are pattern features with a count parameter (`spokes`, `weights`).
- Outlines are not parametric. They are lines and arcs at coordinates the
  generator computed. Making one parametric means constraining and dimensioning
  its sketch by hand, part by part; most link shapes also depend on the
  valve-gear solution, which a parameter table cannot recompute.

`../scripts/params_check.py` changes each base parameter in each built design
in turn and confirms the part rebuilds as one body.

Sketches are named after the feature they feed, with the word "sketch" added,
because SolidCraft lists sketches on their own and wants names unique across
sketches and features.

## What has not been checked

- Some parts have been printed and tried: the bearing coupon set the shaft's
  grip at 7.15 mm, and a printed base showed that an open slot closes up. The
  rest of the fits are ordinary allowances for a 0.4 mm nozzle. Print the
  fit-test coupons first. If a fit is off, put the size that fits in
  `fits.json` in the model's folder, for example `{"eye_d": 5.9}`, and build
  again. The fits are `pin_d`, `eye_d`, `tap_d`, `clr_d`, `bearing_fit`,
  `piston_gap`, `shaft_grip_d`, `gov_press_d`, `rod3_press_d` and `gov_run_d`.
- The governor's speeds assume the engine runs at 100 to 180 rpm, which is a
  guess; hence the three grooves. Its friction figures are estimates too.
- The speeds the spill valve holds are steady-state sums. Nothing in them says
  whether the governor settles or hunts, overshooting up and down: the head
  has no dashpot, and only friction damps it. Nor is it known how well a
  printed pad seals on a printed nozzle; a smear of grease will help.
- Whether it runs on breath or a small pump depends on friction and leakage
  that CAD does not show. The leakage figures under "What keeps the air in"
  are estimates. The design does what it can: no lap, short passages, a light
  gear, a close and long piston, a valve that pressure seats, and a flywheel
  printed solid.
