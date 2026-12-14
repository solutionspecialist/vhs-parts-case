# Design notes

Why the case is built the way it is, including what was tried and dropped. Dimensions live in `src/params.py`, not
here, and each carries a tag: `MEASURED` (taken from the cabinet or a print), `USER` (decided by the owner),
`ASSUMED` (a starting guess) or `DERIVED` (computed from others).

## Goal

A parts case about the size of a VHS tape in its cardboard sleeve (a bare cassette is 187 × 103 × 25 mm; a plastic
clamshell box is about 200 × 120 × 30 mm and does not fit this cabinet's slots). Cases stand spine-down (hinge side)
on the two floor bumps, long edge down, in the slots of a two-drawer thrift-store VHS cabinet. A few at first, more added later, each
with its own divider layout.

## Fit

One slot was measured: 193 × 110 × 28.5 mm, with floor bumps 15 mm long and 6 mm tall at each end. The case outline is
a plain rectangle, 192.4 × 103.7 × 27.9 mm, standing on the bump tops. The hinge is the only thing allowed outside that
envelope: it protrudes 5.5 mm below the spine into the 6 mm gap between the bumps. All of the printed cases fit every
slot of the cabinet: snug, not tight.

**Other cabinets.** A case file gives the inside size of any box-shaped space, in any order, plus the layout
(`src/casefile.py`); one file describes one case, so sharing it shares exactly that case. The
longest measurement sets the length, the shortest the thickness. The hinge always takes 6.0 mm (5.5 protrusion plus
0.5 clearance) out of the middle one, so the case and its hinge fit the box whichever face the hinge ends up on. That
keeps the hinge where it was proven and means a drawer, rack or slot all need the same three numbers. Nothing about
floor bumps is modelled. A space with a gap along one edge, like this cabinet, can count the gap in its height if the
hinge goes into it; that is the user's call, and the README explains it. The prebuilt size is exactly that case:
110 is measured to the slot floor, so the default STLs did not change.

Considered and dropped while designing the case file (2026-12-08): bump settings with the case turned over for low
bumps (more to explain than it saves), a separate printer file for pin settings (one file is
simpler; pin type and a single hole adjustment are in the case file as `pin` and `hole_adjust`), and moving the pivot inside the case for flat floors (see "Hinge fully inside
the envelope" under Rejected). Sizes are not snapped to the layer grid; the slicer rounds the base height if needed.

Minimums, below which a case file is refused (`params.minimums()`): length 176.8 (the outer latch beam must stay
5 mm clear of the end wall; the prebuilt case has 12.8; 182.8 before the beams went from 28 to 22 mm), height 24.2 (one 18 mm pocket), thickness 12.46 (the base must
reach below the hinge gussets plus the floor). A case at all three minimums was built and passed every check (rebuilt 2026-12-11 for the 22 mm beams); none
has been printed.

## Shell

- Base tray plus lid. Floor and lid plate are both 1.65 mm (8 layers on a 0.25 mm first layer plus 0.2 mm layers),
  printed solid with 5 top shells.
- Front and end walls are 2.4 mm, full length, on both parts. The thickness makes room for the rabbet lip. The spine
  wall is 3.8 mm so the hinge pockets stay inside it.
- Stiffness: the printed empty case's lid and base are both stiff enough. No stiffening ribs.
- Dividers are printed with the base. The lid grooves are formed between raised ribs (not cut into the lid), mirroring
  the dividers, with chamfered openings, so the pockets can be closed against each other.
- Material: PETG. It is tougher for the snap and the knuckles and softens at about 75 to 80 °C. It is less stiff than
  PLA.

## Hinge

Two zones at the Bessel points, about 43 mm in from each end, so the lid sags least. Knuckles of radius 4 sit on the
parting plane with the pin 1.5 mm behind the spine. The base knuckles sit on 45° gussets so they print without supports,
and the lid face of the knuckles is cut flat. The other part has radius-4.5 pockets (0.5 mm radial relief) for the
knuckles to turn in.

- **Pins (default since 2026-12-06): filament.** One pin per zone of 1.75 mm PLA, fed straight off the spool through the
  closed hinge and cut flush at both ends (31.6 mm face to face), through
  both base knuckles (1.85 mm, friction) and the lid knuckle (1.95 mm, turns freely), with 3.6 mm countersinks at both
  outer faces for optional melted heads. Sizes from a pin block (1.65 to 2.05 mm in 0.05 steps) with filament measured
  at 1.60 to 1.70 mm: 1.85 is the first hole the pin goes all the way into, 1.95 spins freely. A hinge coupon took about
  100 open-and-close cycles with no pin movement, flush-cut and with no heads, and a full `empty` case printed with
  filament pins closes, latches and fits the cabinet slot (2026-12-10). Not tested: a pin cut from a 1.60 mm thin spot,
  long-term creep, heat. `hole_adjust` in a case file moves every hole by the same amount, read off the pin block.
- **Pins (option): steel.** One 2 × 30 mm stainless dowel per zone. It passes through a base knuckle (press fit), the lid knuckle (turns
  freely on the pin) and ends in a second base knuckle (blind, press fit; the pin bottoms there and sits flush at the
  insertion end). Once pressed in it cannot be removed: a cracked knuckle means reprinting that part. (The filament pin
  goes through, so it can be pushed out with a spare piece of filament.)
- **Hole sizes** (tested with a pin-hole block): 1.9 mm press needs great effort (too much for the small knuckles), 2.0
  holds (pliers to remove), 2.1 slips out by hand, 2.2 turns free. Chosen: 2.0 for the press holes, 2.3 for the lid
  (margin for the separate lid part's alignment). A coupon hinge with those sizes turns well and is sturdy.
- **No stop.** On a desk, the desk stops the lid at about 191°. Off an edge, the lid hits a base gusset at about 198°.

## Registration and latch

- **Rabbet lip** on the front and both ends; the hinge locates the spine side. The base keeps a 1.0 mm inner tongue up to
  the parting plane. The lid's 1.2 mm outer lip hangs 3.0 mm over it with a 0.2 mm gap.
- **Latch**, combined with the lip: four slit-cut spring beams in the base tongue (22 mm long, fixed at both ends,
  flexing along the layers). Each has a snap bump that clicks into a window in the lid's lip. 45° opening and 30° closing
  ramps. It opens by lifting at the grip, like a VHS clamshell. The design load is up to 1 kg upside down with a 10 to 15 N
  opening pull. These figures are design targets, not measurements.
- **Why slits:** with 2.4 mm walls the whole wall is too stiff a spring. The bump overlap needed for about 12 N would be
  roughly 0.05 to 0.1 mm, below print error. The slits give each bump its own softer spring, so the overlap can be 0.5 mm.
- **Bump height 0.8 mm, beams 22 mm (2026-12-11).** History: the first print used a 0.6 mm bump and 28 mm beams and was
  slightly light; 0.7 mm (overlap 0.5) felt firm empty, but a `big_plus_six` case holding 69 stainless 10-24 × 1½" screws
  (about 390 g) fell open when held upside down. The beams were shortened to 22 mm (about 2× stiffer) and the bump raised
  to 0.8 mm (overlap 0.6). Printed as `three_lanes` with the same 390 g of screws: holds upside down and only opens with a
  real shake; still opens easily by pressing the front wall. The lid windows are cut 0.1 mm below the bump, so the closed
  latch sits about 0.07 mm preloaded. The model estimates about 37 N opening and 21 N closing, but the old latch's failure
  suggests the model is about 2× optimistic (it treats the front wall as rigid, and the wall visibly flexes), so treat
  those as upper bounds. Peak beam strain about 1.5 %.
- **Divider rule (R8):** a hinge-to-latch divider that would meet the front wall within a beam's span (plus 3 mm) stops
  1.0 mm short of it. Otherwise a divider would fill the 0.4 mm slit under the beam, and a divider behind the beam would
  brace it, so the latch force would depend on the layout. The 1.0 mm is the beam's 0.5 mm inward deflection plus 0.5 mm
  of margin. The cost is that the pockets are open at those gaps.
- **Opening:** a fingernail recess in the base front face, just under the lip's bottom edge. Labels stick on the front
  face; no recess is needed.

## Layouts

A layout is a split tree (`cols`, `rows`, `grid`; sizes in mm, `fr(n)` ratio or `REST`). The first child sits at the spine
or the left end. Left means seen from above with the hinge toward you; with the hinge away from you, the first
column is on the right, an easy mistake when drawing a map of a case. Overfull and underfull layouts are errors;
pockets under 18 mm warn. The lid grooves for dividers parallel to the hinge are widened by sweeping the divider through the lid's closing arc.

## What every build checks

Predicted against measured volumes (hand-derived, shapely only), one body per part, divider heights and gaps, the
latch slit zone staying empty, the closed overlap (the latch preload only), and the lid swept 0 to 205° against the base
(the first contact other than the latch must stay at about 199°). A build exports nothing unless every check passes.

## Rejected

- **Magnets:** they grab magnetic contents (screws, steel leads), and bare faces chip.
- **Bought cases plus printed inserts:** suits many identical cases; this is a few custom ones.
- **PLA case:** matte PLA is brittle for the snap and knuckles, and PLA was uncalibrated.
- **Friction-rim closure:** wears loose.
- **Living hinge:** polypropylene is impractical to print, and PETG fatigues.
- **Full-length pin:** holes misalign over 190 mm.
- **M3 screw pins:** briefly chosen, then replaced by dowels: a smooth pin instead of the lid turning on a thread, and
  no screw head.
- **1.75 mm filament pins:** first dropped as weaker than steel and needing a melted head. Revisited and adopted as
  the default (see Pins above): friction alone holds a flush-cut pin in a 1.85 mm hole.
- **Hinge fully inside the envelope:** needs an 8 mm spine wall plus a full-length cut in the base for the lid's swing.
- **Recessed screw heads (r4.5 hinge):** costs 1 mm of depth just to hide the heads.
- **Brass rod:** more work than this needs.
- **Ramp snap sized to hold 1 kg with margin:** holding force equals opening force, so it would be too stiff to open by
  fingernail. The lip latch is still a ramp snap, but sized to a 10 to 15 N opening pull.
- **Barrel bolts or quarter-turn cams on the ends:** superseded by the lip latch (no extra parts).
- **Wall-as-spring latch without slits:** the force would be set by print error.
- **Label recess, test slice, lid stiffeners:** not needed after the first full print.

## Credit

The hinge approach was informed by a GPL-2.0 storage box from Printables, used as a reference for the general design
only. Nothing was copied: no files or geometry from it are in this repository, and the hinge was modelled from scratch
from generic functional choices.

## Working notes

`docs/dev-notes/TASKS.md` is the original working task list from the private repository where this started. Commit hashes
in it refer to that repository, and it mentions reference files that are not included here.
