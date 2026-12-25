# Instructions of 12 December 2026, and what was done

## The instructions

On 12 December 2026, after building the reversing engine
(`steam-engine-reversing-horizontal-cutaway/`) from a full set of printed parts:

> let's revisit the printable-steam-engines, particularly the reversing engine. I finally had all the
> parts so I put it together this evening and there's some bugs...
>
> * the slide valve gets caught in the steam ports as it traverses over them (notice, its "legs" are the
>   same size as the ports so tend to flop down into the ports -- which brings us to the next issue.
>   wondering if the steam ports had PLA bridging over the portion closest to the lucite plate whether
>   the valve would slide more easily over that section (I think if it will make it slighly more
>   difficult for someone to understand the steam ports, but if the bridging was 1/16" or so, it would
>   smooth out the travel, but not be obtrusive (you might have other better ideas))
> * the die block isn't captured in the expansion link (is that really the right name for that piece --
>   do you have examples from other models that you can point to?) so when the sliding valve gets
>   caught, the die block pops out of the expansion link.  Is there a way to make that mechanism more
>   robust?
> * connecting rod pin is sized a bit too small for the 3mm screws - when I screwed in the M3x8, the pin
>   broke off and I had to be more careful with its replacement (used a M3 tap on it first carefully
>   and then it screwed in fine, but wondering if that part should be more robust.
> * The frame piece is very flexy -- I think possibly because it isn't really attached to anything on
>   the flywheel side, just fits over the front pedestal. How about this... if the front pedestal had a
>   protrusion on the piston side, then the frame could screw into the the pedestal and would flex less
>   -- the 'motion bracket' part flexes a lot which I don't think helps anything in the linkage train
>   (like the die block).
>
> I think you have enough to explore.
>
> Also, once you fix this, take a look at the assembly and make it play a continuous animation -- the
> entire assembly should have the piston reciprocating through its range of motion showing how
> everything else reacts (or if you have to drive the animation it from the flywheel, that's fine also
> -- as long as I can see the running animation).
>
> Also, save these instructions and your resulting analysis as an Instruction_20261212.md in the top
> level of the printable_steam_engine repo --

A follow-up the same evening, about the cylinder's legs:

> Take a look at the legs -- I think they were coppied from a metal model, but PLA printed at those
> angles (sharp edges near the top portion) are fragile and already cracked one when I was too ruff with
> it (my fault - I used crazyglue to fix it), but I think if they had more sweeping angles at the top of
> the legs, they'd be stronger -- and for FDM printing, not sure of the value of having two separate
> pieces, but then I think you get into support. I think that you could come up with something more
> elegant.

## Analysis and changes

All of this is in `steam-engine-reversing-horizontal-cutaway/`. The generator was changed, every part
rebuilt with SolidCraft 0.63, and the derived files remade: the print projects, the snapshots and
animations, `docs/BUILD_GUIDE.pdf`, the two `-for-m6-nuts` STLs, and the numbers in the README,
`docs/DESIGN.md` and `docs/PRINT_AND_ASSEMBLY.md`.

### 1. The slide valve catching in the ports

**Cause.** The three ports were cut straight through to the window. A valve leg is 2.2 mm wide, the
same as a steam port. At the end of its travel a leg lies wholly over the 4.4 mm exhaust port. Behind
each port there is a 2 mm strip of port face for the back of a leg to rest on, but the front of a leg,
next to the window, had nothing under it. So it dropped into whichever port it was crossing, and its
leading edge caught on the far side.

**Fix: the bridging suggested in the instructions, at 1/16 in.** Each of the three ports now has a
lintel across its mouth against the window: 1.6 mm deep, 1.2 mm high, its top flush with the port face
(`LINTEL` in `cylinder.py`). A leg crossing any port now rests on the lintel at the front and on the
port face behind the port. The air goes behind the lintel, through 84 % of the port's depth. Through
the window you see a thin bar across the top of each port, with the passage still showing below it.
Each lintel is a 2.2 or 4.4 mm bridge in the last eight layers of the cylinder, which prints cut face
up. Those are short spans, and they are listed in `overhangs_ok.txt`.

Considered and not done: chamfering the valve's or the ports' edges. That would make the valve ride
up over a step, but it would also open every port a little early, toward both the steam and the
exhaust (negative lap), so air would blow straight through at each end of the stroke. The lintels
remove the cause instead.

### 2. The die block coming out of the expansion link

**The name.** "Expansion link" is the standard name. This engine's valve gear is the Walschaerts
arrangement without its combination lever: a return crank, an eccentric rod, a slotted link rocking on
a fixed trunnion, a die block driving a radius rod, and a lifting link, lifting arm, weigh shaft
(Walschaerts calls it the reverse shaft) and reach rod worked by a reversing lever. Wikipedia's
Walschaerts valve gear article labels those same parts "expansion link" and "radius bar" (radius rod),
and says the die slot is "an arc of a circle of radius equal to the length of the radius rod", as it
is here. It also calls the die block "captive" in the expansion link, which is the property this
engine lacked. https://en.wikipedia.org/wiki/Walschaerts_valve_gear . The Stephenson link motion
article calls its slotted link "a vertical slotted link": https://en.wikipedia.org/wiki/Stephenson_valve_gear .

**Cause.** The die's flange was at the back of the link, in a slot that flared toward the back. So the
die could not leave through the front, but nothing stopped it leaving through the back. The radius
rod's pin was in the die only 2.2 mm deep, and nothing held it there. The pivots between the motion bracket and the radius rod
each have a few tenths of a millimetre of end play. They add up, the radius rod's free end magnifies
them, and the bracket and frame bend (item 4). Together that comes to about 2 mm, so a jammed valve
was enough to pull the link and die off the pin.

**First fix, withdrawn.** The first version moved the flange to a square step at the front and relied on
the trunnion pad in front and a deeper pin (3.15 mm). Two questions about it showed it was wrong: the
die could not be put in. Its flange was 8.8 mm long, and the open stretch of step beside the pad was
6.3 mm, and the flange was wider than the slot, so it could not come from the back either. The
clash sweep checks the engine assembled, not the way a part goes in, so it did not see this. And the
pin was still held only by its depth.

**What was built instead: a screw on the pin, and a tunnel under the pad** (the idea in the
follow-up question; `valve_gear.py`, `layout.py`):
- The radius rod's pin is 5 mm and runs right through the die. An **M3 × 6** and a washer in its end
  hold the die on: the washer bears on the pin's end, 0.2 mm clear of the die. The die's front
  flange, in the square step, stops the link moving forward, and the radius rod behind it stops it
  moving back. The link is caught between them, and neither the die nor the link can come away
  however the parts bend. The screw's thread runs through the pin into the rod behind it.
- The slot and the die are 1 mm wider (7.2 and 7.0): a 4 mm pin with a 2.6 mm hole in it would split,
  the wrist pin's failure again.
- Behind the radius rod there is no room for anything (the connecting rod sweeps 0.5 mm behind it),
  so the screw comes from the front, and its head and washer stand 2.15 mm proud. The eccentric rod's
  tail eye, which comes within 10 mm of the die in astern, clears them by 1.7 mm. The trunnion pad
  is the obstacle: in mid gear the die passes under it. So the pad is now a short bar across the
  link (7.5 mm along the slot), standing on the rims either side of the step, with a tunnel 2.6 mm
  high under it along the slot. Its 2.8 mm roof carries the trunnion pin. The motion bracket moved
  forward to stand just in front of the roof, and the trunnion's screw hole stops 0.2 mm short of the
  tunnel.
- **How it goes together.** The pad is short, so at either end of the slot the die is clear of it:
  there the die drops straight in from the front and the screw goes in. The flange is no longer than
  the die, and the slot is 0.5 mm longer than before, to allow this. This was checked in CAD, on
  the link and the die alone. At both ends of the slot, the die was dropped in from 8 mm in front in
  8 steps and then slid to mid gear in 4 steps, and a cylinder as wide as the washer was run along
  the screw's path. All 26 poses are clear. Two controls that must touch did touch: the die dropped
  straight in at mid gear (12 mm³) and the screw's path at mid gear (163 mm³).
- One more M3 × 6 and washer: 36 screws and 22 washers.

### 3. The wrist pin breaking

**Cause.** The pin is 5.5 mm across and 10.8 mm long, and it prints upright, so its layers are thin
discs. The M3 × 8 cut its own thread in a 2.6 mm hole 9 mm deep, all of it inside the pin. The twist
of forming that thread acted on the pin's layers, and it broke at its root. Tapping the hole first,
as was done, removes most of that twist, which is why the replacement survived.

**Fix (`crank.py`).** The screw is now an **M3 × 16**. It slides down a 3.4 mm hole through the whole
pin and cuts its thread 4.7 mm into the connecting rod's eye behind the pin, which is solid and flat.
Now the twist of screwing in goes into the eye, and the washer only squeezes the pin along its length,
which is the direction it is strongest in. The steel screw then runs down the middle of the pin as a
core, so even a cracked pin stays together. The guide says to run an M3 tap into the eye first, as was
done here. The hardware list changes: one M3 × 8 fewer, one M3 × 16 more.

The other printed pivot bosses are short (about 3.4 mm), and their screw holes run on into the body of
their part, so they do not have this problem.

### 4. The frame and the motion bracket flexing

**Cause.** The analysis in the instructions is right. At the flywheel end the frame was only a ring
over the pedestal's boss. That held it up and down, but nothing held it toward or away from the viewer,
so for its whole length it was a 160 mm cantilever off the cylinder flange, in its thinnest direction
(5 mm). The motion bracket is screwed to the middle of the frame and carries the trunnion out in front
of everything, so the trunnion swung with the frame. The bracket, a 3 mm plate standing on two posts,
also bent on its own.

**Fix:**
- **The pedestal arm suggested in the instructions** (`frame.py`). The front pedestal now has an arm
  reaching 26.5 mm toward the cylinder behind the frame's spine, with its face against the frame's
  back. An **M3 × 10** and a washer, from the front through the frame, screw into it. The screw is
  27 mm from the shaft, so its head and washer clear the crank web turning in front of the frame (an
  assert in the generator checks this). From the front the arm is hidden behind the frame. The arm's
  face is also a stop: the frame now slides back onto the boss until it meets the arm, which sets
  where it goes. The frame is now held at both ends, which should make it far stiffer toward the
  viewer; it has not been measured.
- **A thicker motion bracket** (`layout.py`, `valve_gear.py`). The new parameter `bracket_t` is
  4.5 mm (it was a link's 3 mm), which makes the bracket about 3.4 times as stiff against bending toward
  the viewer. It grows toward the viewer, where nothing moves. The trunnion's and the weigh shaft's
  screws and washers sit in 1.5 mm counterbores, so those two pins and their screws stay as they were.

### 5. The cylinder's legs

**Cause.** The analysis in the follow-up is right: the legs were copied from cast practice. There were
two leg frames, each a top bar 9 mm deep with two legs only 3 × 4.6 mm, and each leg met the bar at a
sharp corner in its outline *and* a sharp step in depth (9 mm down to 3 mm). Cast iron shrugs that off;
printed PLA cracks at such a corner.

**Fix: one arched stand** (`stand()` in `cylinder.py`, part `legs`; `legs_front` and `legs_rear` are gone).
- **One piece, the cylinder's full 19 mm depth.** Seen from the front, the legs splay as before (10 mm
  out in 14.5 mm of height), but they sweep into the top on 8 mm curves (the shoulders of the arch) and
  flare into the feet on 4 mm (inside) and 6 mm (outside) curves. No sharp inside corner is left.
- **Still four legs.** A window through each end, along the engine, leaves a front and a rear leg
  4.5 mm deep and 5.1 mm across (square to the leg). That is about 1.7 times the old leg's section, and
  1.8 to 2.5 times as strong in bending, depending on the direction, before counting the sharp corners
  that are gone.
- **Prints on its front face, no supports.** On its face every layer runs along the legs, which is the
  strong way. Printed standing up (one piece, no support needed, which was the worry about one piece),
  the layers would run across the legs: the weak way, as on the wrist pin. The windows are pointed front
  and back at 45°, so their tops print without a bridge.
- **The screws stay where they were** (four M3 × 10 up into the cylinder through the crown of the arch,
  four M3 × 8 up through the base into the feet), so the base did not change. One part fewer:
  30 printed parts.
- The first build of it had the four clearance holes in the crown cut downward, into the arch, instead of
  up through the crown. The interference sweep caught it (each screw 19.6 mm³ into the stand), and it
  was fixed.

A further request the same evening: "speaking of the reversing lever, I wonder if you could make the
detent a bit more positive (deeper pin and detent?) since I do see it move in the model I printed."

### 6. The reversing lever's detent

**Cause.** The lever's cone was 2.4 mm across and 0.9 mm tall. The lever stands 0.5 mm off the
frame, so only 0.4 mm of it reached into the 2.2 mm hole, and loosely: at the frame's face it was only
1.8 mm across. It rattled about 0.2 mm, and the lever only had to spring back 0.4 mm to walk out.

**Fix** (`DETENT_PIP` and `DETENT_HOLE` in `layout.py`): a cone 3.0 mm across and 1.5 mm tall (still
30° from its axis) in holes 2.45 mm across. It reaches 1.0 mm into the hole, so the lever has to
spring back 1 mm to leave: about two and a half times the push. At the frame's face it is 2.42 mm
across, so it sits on the hole's edge without rattling, and a printed hole, coming out a little
small, gives a slight preload. Bent 1 mm between holes, the lever's PLA works at about 14 MPa, and
the grip needs about 4 N to change gear (estimates). Reprint `lever` and `frame`.

**On the stutter seen when spinning the wheel in the model:** turning the crank in 15° steps, the die
slides 0.9 mm along the slot and back each turn, smoothly (the most between steps is 0.22 mm), with the
lever held or free (a free lever drifts 0.6°). That slide is real and designed. Any jerk seen while
dragging the wheel in the app is most likely the solver catching up frame by frame; a motion study
plays smoothly. A close-up animation of the link and die was made to show it.

### 7. A continuous animation

- `assembly.solidcraft` has a new motion study, **Running**, listed first: four turns of the crank
  ahead at 5° a step, the lever in the ahead hole, the governor's balls part way out. It ends exactly
  where it starts, so on a loop it plays without a jump. The other studies (Ahead, Astern, Reversing,
  Governor) are still there. It is driven from the flywheel: a slider-crank driven from the piston
  stalls at the dead centres. Checked with `motion.plot`: it plays all four turns with no stops, the
  crosshead covers its stroke (33.5 of 34 mm at 20° samples, which step over the dead centres) and the
  valve ±2.8 mm, and the last pose matches the first.
- `snapshots/running.gif` and `running.mp4` show the whole assembly, governor included, running four
  turns. A GIF repeats forever, and the README shows it. `render.sh` makes them.

### Checks

- `verify.py`: the assembly agrees with `kin.py` to 0.0001 mm in all 60 poses, and the governor's
  64 poses agree with `gov_kin.py`. Nothing interferes apart from the intended press fits.
  - The first run caught the modelled M3 × 16 reaching 0.5 mm past the bottom of its hole, because the
    model measures a screw from the washer's underside. The hole was deepened to stop 0.4 mm short of
    the rod's front face. The real screw's tip stops 0.9 mm short.
  - New close approach: the die's back is 0.15 mm in front of the radius rod (as designed).
- `report.py`: every printed part is one solid with a watertight STL.
- `overhangs.py`: clean, after five new short bridges were looked at and listed (three lintels, two
  counterbore floors). One old entry's coordinate was updated: SolidCraft 0.63 reports that face
  2.2 mm from where 0.57 did.
- Print projects: the engine is 8 plates, 10 h 47 min, 256 g (was 10 h 39 min, 253 g). With the
  governor: 13 h 52 min, 327 g. The governor alone is unchanged.

### Found along the way: SolidCraft 0.63 and the base

The committed `base.solidcraft` no longer opens in SolidCraft 0.63: its lug-end round now fails ("SMLib
fillet ... not a closed solid"), so the assembly refused to link it. On 0.63 the generator's probe
can't round the lug ends at any strip height, with or without tangent propagation, so the rebuilt
base has the generator's fallback: lugs with sharp ends. The slopes, the edge round and the screw
seats are unchanged. When a SolidCraft release fixes the fillet, a rebuild brings the rounded ends
back without any code change. Every other part was rebuilt with 0.63 too, so that all of them open in
the current version.

### What to print again

Changed parts: `cylinder`, `link`, `die_block`, `radius_rod`, `bracket`, `conrod`, `pedestal_front`,
`frame`, `lever` (the deeper detent cone), `weigh_shaft` and `lifting_arm` (their journal and hub are
longer, for the bracket's new place), and the new one-piece stand `legs` in place of `legs_front` and `legs_rear`. The other STLs were
remade by 0.63, but their shapes did not change, apart from the base's sharp lug ends. Hardware: an
M3 × 16 for the wrist pin, an M3 × 10 and a washer for the frame, and an M3 × 6 and a washer for the
die block.
