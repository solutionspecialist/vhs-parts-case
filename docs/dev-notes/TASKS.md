> Historical working notes from the private repository where this project started. Commit hashes refer to that
> repository, paths like `vhs-parts-case/` are now `src/`, and reference files mentioned here are not included.
> The current design rationale is in `docs/DESIGN.md`.

# VHS parts case: build tasks

Work breakdown for the parametric case. Tasks marked **READY** can be handed to an agent now.
Tasks marked **BLOCKED** wait on a design decision listed at the bottom; don't start them.
Design record: Notion page "VHS Cabinet Parts Cases". This file is the code-side contract.

## Status (2026-11-30, after the H0 test print) - read this first
**Done:** S1 (shells), S2 (dividers, floor scoops), resize to the measured cabinet slot, divider end gap, H1a (spine wall 3.8, 2026-11-29), S3 (lid groove ribs, 2026-11-29), S6a (grip recess, 2026-11-29), S4 (layouts, predict, build CLI, 2026-11-29), **H0 (2026-11-30)**.
Hinge design (H): A3' + 2 x 30 stainless dowel pins (replaced the M3 x 25 screws 2026-11-27), two zones, no stop.
Values in `params.py` (`hinge()`), spec below. D5 is REVERSED: the case stands **spine (hinge) DOWN**.
**H0 results (user, 2026-11-30):** pin-hole block: 1.9 press needs great effort (too much for the small knuckles), 2.0 holds
(pliers to remove), 2.1 comes out by hand; 2.2 turns free. Set `pin_press` 2.0 (MEASURED), `pin_clear` 2.3 (USER, margin for
lid-part alignment). Coupon hinge printed and assembled with those sizes: turns well, sturdy ("would have to try hard to
break"). Knuckle lengths CONFIRMED. Stop angle (~199 predicted) and axial play not reported separately.
**Test case v1 BUILT 2026-11-30 (main session, user request): `build_case.py empty` + `check_case.py` ALL OK.**
H1b (hinge into base/lid), D6 (rabbet lip, front + ends) and N (slit-beam snap latch) are in `base()` / `lid()` behind
`hinge=True, lip=True`; walls 2.4 (USER). Predictions `predict_case.py` (shapely only). STLs `stl/case_empty_{base,lid}.stl`.
PRINTED 2026-12-01 (user): assembled, works, "a win". Latch force on the edge of acceptable; user wants a
little more (next round: snap_h 0.6 -> 0.7, interference 0.4 -> 0.5, ~+25 %; not yet decided). Slits / upside-down / slot fit
not reported individually. Not built yet: the same features for layouts with dividers (R8, below), S5 for the other
layouts, S6b, S7. The S1-S4 tests run on `test_support.P_V0` (frozen 1.6 walls, no hinge/lip, hand-derived values) and still pass.
2026-12-02 tidy-up: the old `build.py` (v0 CLI) and the v0 STLs/previews (`empty`, `grid_2x3`, `mixed_demo`) were deleted;
`build_case.py` is the only build CLI (it now holds the preview helper). `P_V0` moved from params.py to `test_support.py`.
**Next session (user 2026-12-01):** 1) latch force: snap_h 0.6 -> 0.7 (USER: starting point; base-only reprint);
2) R8 + rebuild the divider layouts on the v1 shell (+ S5 rows); 3) tidy up: DONE 2026-12-02 (see above).
**Tests, all must print ALL OK before and after every task:**
`python vhs-parts-case/test_layout.py`, `test_shells.py`, `test_dividers.py`, plus the test file each task adds.
Setup: `pip install --break-system-packages -q -r _tooling/requirements.txt`, then `python _tooling/selftest.py`.
Scratch output goes to `vhs-parts-case/build/` (gitignored).

### Decisions and who made them
Provenance matters: an agent's choice is ASSUMED until the user reviews it. Keep these lists honest.

**User (2026-11-25):**
- Cabinet slot MEASURED (one slot): 193 wide x 110 tall x 28.5 thick, floor bump at each end 15 long x
  6 tall, full thickness. The case stands in it on its spine or front face.
- Option A: the case stands **on the bump tops** (like a VHS tape). The outline stays a plain rectangle,
  no notches. Envelope 192.4 x 103.7 x 27.9 (`params.py` shows the derivation and asserts it).
- Base 24.25 + lid 3.65 = 27.9; both heights are on the 0.25 + 0.2n layer grid.
- Floor = lid plate = 1.65 (8 layers), printed solid, top shells 5.
- Gap divider top -> groove floor 0.4 (`groove_gap`): `engaged` 1.6, `groove_depth` = `rim_h` 2.0 (the groove
  floor is the lid plate underside). `params.py` asserts both relations.
- No stiffening ribs yet (D2 deferred until the empty case is printed and judged).
- ~~D5: spine up~~ REVERSED 2026-11-26 (see below).
- D6: a minor lid registration lip is wanted (designed with H, since both live in the rim walls).

**User (2026-11-26/27, hinge session; `HINGE_HANDOFF.md` has the reasoning):**
- **D5 reversed: spine DOWN.** The case drops into the slot from above and stands on its spine on the two bump
  tops. The hinge sits in the 6 mm gap between the bumps and may protrude below the spine face there (budget:
  `hinge()["protrude"]` <= bump_h - hinge_floor_clear = 5.5; x within [15.3, 177.1]). The front face (y = D) is
  up and visible: label (S6b) and grip (S6a) on the front face. The slot side walls are NOT full height, so the
  slot does not hold the lid shut: the latch (N) must.
- Spine-down on a desk: rests on the knuckles and the lid falls open unless latched. Accepted, not typical use;
  the case lies base-down on a desk.
- Bumps have rounded edges; bump_l 15 is to the furthest face, so the rounding lies inside it.
- **H = A3'**: knuckle r 4.0 on the parting plane, pivot 1.5 behind the spine face, pocket r 4.5 in the other
  part, base spine wall 3.8. Knuckles cut flat at the lid outer face plane. Split stays 24.25 / 3.65.
- **Pin: 2 x 30 stainless dowel** (user ordered it 2026-11-27, replacing the M3 x 25 screw; first said 33, corrected
  to 30). **Press fit in both base end knuckles, lid knuckle turns freely.** Pushed in from the head knuckle's outer
  face until it bottoms in the blind hole (blind end closed 1.6, so it cannot walk out; a pressed-in pin cannot be
  punched out later). Zone grew 27.6 -> 31.6, all of the extra into the lid knuckle (11.6 -> 15.6; user ok: wider
  lid root and bearing; the layer-line risk is press-fit hoop stress splitting the knuckle along layers at the hole
  sides, so use the lightest press that holds, test block decides; fallback: looser hole + a drop of CA glue).
  Hole sizes `pin_press` 2.0 / `pin_clear` 2.3 are ASSUMED until the H0 test block is printed (1.9 / 2.0 / 2.1 press,
  2.2 / 2.3 / 2.4 free). Pin diameter nominal: measure it; hardened or rod unknown. The teardrop shape gives a
  press fit less contact than a round hole: if a pin will not hold, test round-top holes next.
- **Two zones. No stop.** Opening anything from ~100 to past 180 is fine.
- Knuckle lengths and the pilot size: settled by the H0 test print (values in `P` are ASSUMED until then).
- Durability ("durable but not invincible", reviewer's wording, not objected to): survives thousands of cycles,
  the lid dropped onto its rest position, carrying by the lid, an occasional rough push past open. Need not
  survive a drop onto a hard floor while open, or a sideways wrench.
- The latch (N) must hold the lid shut with the case upside down and full, and shut in the cabinet.

**Review, approved by the user (2026-11-25):**
- Above z = 0, a divider end at a housing wall stops `c` (0.2) short of the interior face. The lid has no
  registration lip, so a flush end would catch the rim on any sideways shift. Below z = 0 the end still
  reaches 0.1 into the wall (one body). `test_dividers.py` checks the gap at every wall end.

**Agent / reviewer choices, ASSUMED, not yet reviewed by the user:**
- `scoop_r` 1.5; scoop strips stop `corner_r - wall` (1.4) short of the rounded housing corners (S2 agent).
- `slot_fit` 0.3 per side to the slot (reviewer). Printed outer contours shrink ~0.18/side more, so expect
  ~0.5/side in x and y, ~0.3/side in z.
- S6a grip recess geometry (below).
- `zone_c` 0.2232: hinge zone centres at the Bessel points (least sag of a lid supported at two points);
  heads face the nearer case end so a driver reaches them from beyond the end (reviewer, H).
- `hinge_floor_clear` 0.5, `hinge_bump_clear` 0.3 (reviewer, handoff).

### Constraints that came with the slot (every task)
- **Nothing may protrude beyond L x D x T.** The slot leaves ~0.5 mm per side. Applies to hinge knuckles,
  latch parts and anything else added later.
- The SPINE face stands on the bumps, touching them only in the end zones x in [0, 15] and [L - 15, L].
  The hinge is the only thing allowed past the envelope: below the spine face, inside the bump gap, within
  `hinge()`'s budget. Every other face stays inside L x D x T.

## Read first (every task, every agent)
1. Session setup and workflow: the `3d-print-design` skill. If you don't have it, follow
   `_tooling/references/toolchain.md`, `design-rules.md`, `clearances.md` and `repo.md` directly.
2. `vhs-parts-case/layout.py` (done): split-tree layout -> pocket, divider and groove rectangles.
3. Rules that bite on this project:
   - Every part goes through `check()` with a hand-computed volume, bbox and body count
     (stage 1 without fillets, strict; stage 2 filleted, `volume_tol=0.03`). Write the prediction
     BEFORE building, in the test file's docstring with the arithmetic shown. A MISMATCH means stop and
     find out whether the model or the prediction is wrong. Never tweak a dimension to make numbers agree.
   - Fillets and chamfers by default (design-rules.md rule 5). Vertical fillets go in the 2-D
     footprint before extruding, not as kernel fillets on a finished boolean body.
   - Never invent a dimension. If you need one that is not in `P`, add it to `P` tagged
     `# ASSUMED (agent, <task>)` and list it in your hand-back. Do not file your own choices under
     "User" in the decision lists above.
   - If a spec here contradicts the geometry, stop and report it. Don't pick a reading silently.
   - Commit to `wip/vhs-parts-case` only and push (`git -c push.negotiate=true push`). Never push to
     `main`, never open a PR. Update the Status block at the top when you finish a task.

## Shared contract

### Frames
- **Assembly frame** (all modelling): x along the 192.4 mm length, 0 at the left outer face.
  y from the spine (hinge side) to the front, 0 at the spine outer face. z up, **z = 0 at the
  parting plane** (where the lid meets the base when closed). Base is below z = 0, lid above.
- **Interior frame** (`layout.py`): the same axes, with origin at the interior corner
  (x = wall, y = spine_wall after H1a). x_assembly = x_interior + wall, y_assembly = y_interior + spine_wall (use `to_assembly` / `to_interior`). z is shared.
  **Anything passed into `layout.py` (e.g. the hinge axis) must be converted to the interior frame first,
  and every rectangle coming out converted back.**
- **Print frame** (export only): base floor-down; lid outer face down (ribs up). Both on z = 0.
  Each part module returns the assembly-frame solid. `build.py` alone applies the print transform
  (the same transforms as `to_print()` in `test_shells.py`).

### Parameters
`vhs-parts-case/params.py` holds one dict `P`, every value tagged `# MEASURED`, `# DERIVED (from ...)`,
`# ESTIMATED (from ...)` or `# ASSUMED`. Nothing else defines dimensions.

### Module layout
```
vhs-parts-case/
  params.py         P dict                                                     done
  layout.py         split-tree engine                                          done
  base.py           base(P, layout, fillets=True) -> Part                      (S1, S2 done; S6a, N, H)
  lid.py            lid(P, layout, grooves, fillets=True) -> Part              (S1 done; S3, N, H)
  layouts.py        LAYOUTS = {"name": tree, ...}                               (S4)
  predict.py        volume formulas, shapely footprints x heights (no build123d)(S4)
  build.py          CLI: python build.py <layout> [--slice] -> stl/, preview   (S4, S7)
  check.py          functional checks: seated, gaps, swing, slot fit           (S5)
  test_*.py         one acceptance file per task
```
Each feature is its own function (`_dividers`, `_groove_ribs`, `_grip_recess`, ...) called from
`base()`/`lid()`.

---

## S1: Params, base shell, lid shell. DONE
Shells with r3 vertical corners (concentric inner r1.4), 0.4 bed-face chamfer, sharp parting faces.
`test_shells.py`. Resized 2026-11-25 to 192.4 x 103.7 x 27.9; predictions re-derived by hand.

## S2: Dividers in the base. DONE
`_dividers`, `_scoops`. `test_dividers.py` (grid 2x3 and the mixed layout; pocket sizes; scoop profile;
wall-end gap c above z = 0).

## S3: Lid groove ribs. DONE 2026-11-29 (`test_grooves.py` ALL OK; lid grid_2x3 sharp 36 593.02, rib_t 1.2 assumed; spine-side rib ends free, lid spine rim 1.6 vs base 3.8 = D8)
**Goal:** `_groove_ribs(P, layout)` in `lid.py`: the lid half of the divider joint.
- **Interior frame after H1a:** y origin = `spine_wall`, x origin = `wall`. Use the converter H1a adds; the
  line below is from before H1a.
- Grooves: `layout.grooves(lay, hinge_y=P["hinge_y"] - P["wall"], hinge_z=P["hinge_z"], engaged=P["engaged"],
  groove_depth=P["groove_depth"], c=P["c"], divider_depth=base_h(P) - P["floor"])`. Note the hinge is
  converted to the interior frame and `divider_depth` is the real 22.6, not the default 25. Convert each
  returned rect back to the assembly frame (+ wall).
- Ribs: for each groove, two ribs of thickness `P["rib_t"]` (add it: 1.2, `# ASSUMED (agent, S3)`), one
  hugging each long side of the groove rect, on the outside of it, running the groove's full length.
  z from 0 (parting plane) up into the plate: to `rim_h` + 0.1. A rib end at a housing wall reaches
  0.1 into the lid rim (one body).
- Crossings and T-joins: subtract every groove rect from the union of all ribs, so no rib blocks any
  groove. Do this in 2-D (footprints) before extruding.
- Chamfer the groove mouth: the two rib edges at z = 0 that face the groove, 0.4 x 45 deg (lead-in).
  Rib outer edges stay sharp (state why in the docstring, or chamfer them too: your call, say which).
- `layout is None` or no dividers: the lid is unchanged from S1.
**Accept (`test_grooves.py`):**
- `check()` PASS stage 1 and 2 on grid_2x3 and the mixed layout, 1 body. Hand volume (stage 1) =
  S1 lid + (rib footprint area inside the lid cavity) x rim_h. The 0.1 into the plate and the rim adds
  nothing (already solid). Work the grid_2x3 footprint out by hand, arithmetic shown, including the
  widened groove of the x-running divider (take the widening from `grooves()`, state it).
- Closed state, both layouts, printed expected vs measured, per divider:
  groove floor z = 2.000 (plate underside); divider top -> groove floor = 0.400;
  side gap divider face -> rib face >= c (perpendicular dividers: exactly c; parallel: c + widening on
  the side the swing widened); wall-end gap = c (from S2).
- base ∩ lid volume = 0 for both layouts, closed.
**Out of scope:** stiffening ribs with no divider under them (D2), the swing check (S5).

## S6a: Grip recess (fingernail lift). DONE 2026-11-29; v1 position under the lip OK as is (user 2026-12-01) (`test_grip.py` ALL OK; grip_r 0.8 not 1.0: the pocket is only 0.8 deep; base() now takes grip=True)
**Goal:** `_grip_recess(P)` in `base.py`: a shallow pocket in the base's **front outer face** (y = D)
just below the parting plane, so the lid's front rim edge overhangs it and a fingernail gets under the lid.
- Add to `P`, all `# ASSUMED (reviewer, S6a)`: `grip_w` 20 (along x), `grip_h` 3.0 (down from z = 0),
  `grip_d` 0.8 (into the 1.6 wall: leaves 0.8 = 2 lines, the printing-rules minimum), `grip_x` = L/2 centre.
- Pocket: x in [grip_x - grip_w/2, grip_x + grip_w/2], y in [D - grip_d, D], z in [-grip_h, 0]. Its two
  vertical end corners get r 1.0 in the 2-D footprint (rule 5). Its floor at z = -grip_h is up-facing in
  print orientation: no overhang. Nothing in the lid changes.
- Assert: the remaining wall behind the recess is >= 0.8 everywhere, and the recess doesn't reach any
  divider stub or scoop (a divider stub enters the wall only 0.1 from the inside, so it can't, but test it).
**Accept (`test_grip.py`):** `check()` PASS on the base, empty and grid_2x3. Removed volume = hand value
(20 x 3.0 x 0.8 minus the two corner fillet slivers, arithmetic shown). Measured wall behind it = 0.800.
**Note for N:** the latch must stay clear of this recess, or move it. Say so in N's spec.

## S4: Layout registry, volume formulas, CLI, export. DONE 2026-11-29 (`test_predict.py` ALL OK; `build.py empty|grid_2x3|mixed_demo` all PASS; overfull exits 1 with "over by")
**Goal:** a command that turns a named layout into print-ready STLs, with checks.
- `layouts.py`: `LAYOUTS` with `empty` (= `REST`: one pocket, no dividers, no grooves), `grid_2x3`,
  `mixed_demo` (the mixed tree from `test_dividers.py`). `empty` must build cleanly with zero grooves.
  `empty` is the D2 flex-test print.
- `predict.py`: `predict_base(P, lay)` and `predict_lid(P, lay, grooves)` -> stage-1 volume and bbox, from
  2-D footprints (shapely, already pinned) x heights. No build123d import: the prediction must not come
  from the model it checks. Its results must equal the hand values in `test_shells.py`, `test_dividers.py`,
  `test_grooves.py`, `test_grip.py` (assert that in `test_predict.py`).
- `build.py <name>`: solve the layout (print its warnings), build base + lid, run `check()` on both
  (stage 1 strict and stage 2 tolerant, predictions from `predict.py`), export `stl/<name>_base.stl` and
  `stl/<name>_lid.stl` in print orientation, save one combined preview PNG in `images/`. Unknown name:
  list the valid names, exit 1. LayoutError: print the message, exit 1, export nothing. Any check not
  PASS: exit 1, export nothing.
**Accept:** all three layouts export. A deliberately overfull layout exits 1 with the "over by" message.
Pocket-width warnings appear in the console. Report the print-frame bbox of each part.

## S5: Functional checks. READY (after S4)
**Goal:** `check.py <name>` (and importable), expected values derived by hand and printed beside measured:
1. Seated: base ∩ lid volume = 0. Per divider: top -> groove floor 0.400, side gaps >= c, wall-end gap c.
2. Swing: rotate the lid about the axis along x at (`hinge_y`, `hinge_z`) = (-1.5, 0), lid opening front-up,
   0 to 240 deg in 0.5 deg steps. Report base ∩ lid volume per angle and the first contact.
   Expected, from a 2-D sweep of the A3' sections (hinge session, shapely, before any 3-D model):
   0 from 0 to 180 deg everywhere; first contact at ~198 deg in the base-knuckle zones (lid back edge on the
   base gusset, ~4.5 from the pin); in the lid-knuckle zones not before ~235 deg. With the base floor-down on
   a desk (desk plane z = -24.25) the lid's far edge reaches the desk first, at ~191.4 deg. There is no
   designed stop (user). A contact before 180 is a geometry finding: report it, do not patch it.
3. Slot fit: model the cabinet slot from `slot_w/h/t` with the two `bump_l x bump_h` floor bumps. Place the
   closed case **spine down** on the bump tops, centred in x and z. Expected: case ∩ slot = 0; gaps x 0.3 each
   end, z 0.3 each side, top 0.3, bump tops 0.000 (contact on the spine face only); hinge -> slot floor >= 0.5;
   hinge x clearance to each bump >= 0.3, also with the case pushed 0.3 to either end.
4. Envelope: closed-pair bbox = L x D x T, except the hinge, which stays inside its budget box
   x [15.3, 177.1], y [-5.5, 0], z [-24.25, 3.65] (no heads now).
5. In the slot the lid is not held shut (walls not full height): no row; the latch (N) adds one.
6. A table of pockets (path, size, warning) from the layout.
**Accept:** runs on `empty`, `grid_2x3`, `mixed_demo`. Exits 1 on any MISMATCH.
**Out of scope:** snap deflection (added with N). Run it before H1b (no knuckles: rows 2 and 4 trivially
pass) and again after H1b.

## S6b: Label recess. DROPPED (user 2026-12-01: plenty of room to label the v1 case as is)
A shallow pocket for a label-maker tape on the base's **front face** (D5 reversed: front up, visible). Width
tape + 0.5 (D3), depth 0.3, length `label_len` (ASSUMED 120). It must stay clear of the S6a grip recess and the
latch (N): place it after N, or move the grip. Depth 0.3 in a 1.6 wall leaves 1.3.

## H: Hinge. DESIGNED (A3' + M3 x 25); built in H0, H1a, H1b
Numbers: `params.py` hinge block and `hinge(P)`. Frames as above; the hinge axis is along x at
(y, z) = (`hinge_y`, `hinge_z`) = (-1.5, 0).

**Geometry (per zone, two zones; `hinge()["zones"]` gives lo/hi, the head end and the head's outer face):**
- Knuckles: cylinders r `knuckle_r` 4.0 about the axis, **cut flat at z = lid_h (3.65)**, the lid outer face
  plane (a full r 4 would stand 0.35 proud of the envelope). In the base the flat is also the base knuckle's top.
- Along x from the insertion end: base knuckle `kn_head` 5.0 | gap `kn_gap` 0.2 | lid knuckle `kn_lid` 15.6 | gap 0.2 |
  base knuckle `kn_blind` = kn_press 9.0 + kn_end 1.6 = 10.6. Zone 31.6; the pin sits flush at the insertion end
  (no head). Insertion ends face the nearer case end. Assert in `params.py`: 5.0 + 0.4 + 15.6 + 9.0 = 30 = pin_len.
- Holes (`features.teardrop_hole`, axis "X", tip toward +Z **in print orientation**: +z for the base, -z for
  the lid, which prints face-down): head knuckle `pin_press` 2.0 through; lid knuckle `pin_clear` 2.3 through
  (turns on the pin); blind knuckle `pin_press` 2.0 from its inner face, depth kn_press 9.0, leaving kn_end 1.6
  closed. Teardrop tips 1.41 / 1.63 from the centre: far from the knuckle flat and the round side.
- Base knuckles sit on a **45 deg gusset**: the region between the spine face (y = 0) and the line tangent to the
  knuckle at 225 deg, y + z = hinge_y - knuckle_r*sqrt2 = -7.16 (meets the spine face at z = -7.16), over each
  base knuckle's x range only. Prints without support; joins the wall within each layer (the strong direction).
- Lid knuckle: joined to the lid through the lid's back edge (it overlaps y in [0, 2.5], z in [0, 3.65]).
  Its lower half (z < 0) is stacked on that in print: the layer-weak root. Watch it in H0.
- Pockets (r `pocket_r` 4.5 about the axis, over the other part's knuckle x range +- kn_gap):
  - in the base at each lid knuckle: cuts the spine wall to y = 3.0 (0.8 left of 3.8) and down to z = -4.5;
  - in the lid at each base knuckle: cuts the lid's back edge, through the lid face (4.5 > 3.65): a notch.
- Spine wall: base `spine_wall` 3.8 over the full length and height (H1a). Lid spine rim: D8.
- Fillet/chamfer plan (rule 5): knuckle end faces 0.3 chamfer on the outer edge (not the gap faces: they are
  the axial datum); gusset outer edges 0.5 chamfer; pocket edges sharp (clearance). The knuckle flat follows
  the face it lies in: on the lid it is part of the bed face (0.4 bed chamfer on its edges, like the rest of
  that face); on the base it is the knuckle's up-facing top in print: 0.5 chamfer on its edges (rule 5).

**Behaviour table (confirmed by the user 2026-11-26; H4 removed, slot walls not full height):**
H1 seated in the slot: only the bump tops touch; hinge -> slot floor >= 0.5. H2 hinge x inside [15.3, 177.1],
>= 0.3 to each bump with the case shifted 0.3. H3 hinge z inside [-24.25, 3.65]. H5 drops in and lifts out
without snagging. H6 base down on a desk: lid closed by its weight; lip (D6) limits slide to c. H7 spine down on
a desk: rests on knuckles, falls open unless latched (accepted). H8 upside down: the latch holds it; the screws
carry lid + contents in shear. H9 base ∩ lid = 0 from 0 to 180 deg (S5). H10 opens >= 100 (reaches 180). H11 the
lid's back edge swings ~5.5 behind the spine while opening (outside the cabinet only). H12 no stop: desk at
~191 deg; off a desk edge, gusset contact at ~198 deg, 4.5 from the pin (a lever: see durability). H14 the pin
stays in (press fit in the base end knuckles, never turned by the lid). H15 turns freely through the sweep. H16 no supports;
teardrop holes; overhangs <= 45; bridge check passes. H17 durability as defined in the decisions.

## H0: Hinge coupon. DONE 2026-11-30 (rev 3 printed and approved by the user; results in Status)
Rev 3 (user changed the pin to a 2 x 30 dowel): the spec text below is the original M3 version; where it differs, rev 3
rules: zone 31.6 (lid knuckle 15.6), coupons 35.6 long, press / free holes, `pin_holes_base` / `pin_holes_lid` in
`hinge.py`, and `hinge_coupon_pinholes.stl` = a 10.6 x 43 x 8 block with six parallel blind holes, 1.9 / 2.0 / 2.1 (press)
and 2.2 / 2.3 / 2.4 (free turning), 9.0 deep, labels on top. Rows measured = expected in `test_hinge.py` (gaps 0.200,
radial 0.500, wall 0.800, protrusion 5.500, top 3.650, hole depth 9.0 / closed end 1.6, pin path 30.0); swing 0 overlap
to 180, first contact 199 deg. Judged warnings: lid knuckle overhang ~66 deg for its first ~0.7 mm in print (small,
anchored); 36 deg feather edge where the lid notch meets the bed face; 0.8 spine wall at the pocket (by design).
Print: the three STLs, push the 2 x 30 pin into the base coupon's head knuckle until it bottoms, check the lid turns
freely and the pin does not back out; press a pin 9 mm into each test-block hole and note which hold without cracking.
Original (M3) spec follows.
**Goal:** `hinge.py` with the hinge features as functions of `P`, and `build_coupon.py` making two printable
coupon parts that are one full hinge zone (zone 0) cut from the spine, plus a pilot-hole tab.
- `hinge.py`: `base_knuckles(P)`, `base_gussets(P)`, `lid_knuckles(P)` (solids to union), `base_pockets(P)`,
  `lid_pockets(P)`, `screw_holes_base(P)`, `screw_holes_lid(P)` (cutters). Assembly frame, all zones; each takes
  an optional `zones=` list. Everything from `params.py`; no new numbers without a `P` entry tagged
  `# ASSUMED (agent, H0)`.
- Coupon base: x = zone 0 [lo - 6, hi + 4] (the head side gets room for the proud head), spine wall block
  y [0, spine_wall], z [-10, 0], plus a foot y [spine_wall, 15], z [-10, -8.35] (floor-thick) so it stands;
  union knuckles + gussets, subtract pockets + holes. Prints floor-down (z = -10 on the bed).
- Coupon lid: same x; plate y [0, 15], z [2.0, 3.65]; spine rim y [0, 3.8], z [0, 2.0] (D8 default); union the
  lid knuckle, subtract pockets + holes. Prints face-down.
- Pilot tab: three standalone base-knuckle replicas (each r 4 on its gusset, on a 10 x 30 x 2 foot), blind
  teardrop pilots 2.5 / 2.7 / 2.9, depth 9.0, value engraved 0.4 deep on the foot top beside each.
- Fillet/chamfer plan from H applies; 0.4 bed-face chamfer on the coupon blocks.
**Accept (`test_hinge.py`):** `check()` PASS on the three parts (stage 1 strict with hand volumes, arithmetic in
the docstring; teardrop areas via `features.teardrop_area`). Closed: coupon base ∩ coupon lid = 0. Measured vs
expected: knuckle axial gaps 0.200 each side of the lid knuckle; pocket radial gap 0.500; spine wall behind
the pocket 0.800; protrusion below y = 0: 5.500; hinge top z = 3.650; blind pilot depth 9.0, closed end 1.6;
screw path head face -> pilot bottom = 25 + kn_tip = 26.0 (25 of screw + 1.0 spare). Swing 0-180 (1 deg):
intersection 0; first contact ~198 deg (as S5). Export STLs in print orientation + one preview.
**Hand the user:** the print, then assembly with an M3 x 25: drive it snug, swing 0 -> 180 -> back 20 times,
feel the axial play, try 5 in/out cycles of the screw in each pilot size, lever the lid lightly at 180.
Record: free/tight/binding, play, which pilot holds without cracking, any whitening at the lid knuckle root.

## H1a: Spine wall 3.8. DONE 2026-11-29 (`test_shells.py`, `test_dividers.py` ALL OK; base sharp 63 510.15, grid_2x3 74 641.79)
Done as specified: `interior_origin(P)`, `interior(P)` = 189.2 x 98.3, `to_assembly` / `to_interior` converters in `params.py`; inner
corners r 1.4 at all four. The lid is unchanged (its spine rim stays 1.6 until D8 is decided).
`P["spine_wall"]` replaces `wall` for the base's spine wall (y in [0, spine_wall]) only; the other three base
walls stay `wall`. Interior frame y origin becomes spine_wall: add `interior_origin(P)` to `params.py`, make
`interior()` use it, and convert everything that assumes `(wall, wall)` (base, lid, tests). Inner vertical
corners at the spine side: keep the concentric rule (inner r = corner_r - wall would go negative against a 3.8
wall): use inner r 1.4 at all four inner corners, outer r 3 unchanged, and say so in the docstring.
Lid spine rim: D8. Re-derive the hand volumes in `test_shells.py` and `test_dividers.py` (arithmetic shown);
both must print ALL OK. Divider ends at the spine wall: same c rule, at the new face.

## H1b: Hinge into base and lid. READY (H0 approved 2026-11-30)
Call the `hinge.py` functions from `base()` / `lid()` (`_hinge(P)`); update `P` with the H0 results (knuckle fit,
pin hole sizes) tagged MEASURED; add hinge rows to `test_shells.py` predictions; re-run S5. The pockets must not reach a
divider stub or scoop at the spine wall (assert it; D4 is moot: no bosses with a 3.8 wall).

## N + D6: Rabbet lip + latch. BUILT for the test case 2026-11-30 (`build_case.py`, `check_case.py`)
Decided with the user 2026-11-29/30. Mentor's concept (user 2026-11-30): rabbet lip + bumps, the wall as the spring, open
at the grip like a VHS clamshell. Changed after the stiffness estimate (main session): a 2.4 wall as the spring would need
~0.05-0.1 interference for ~12 N (below print error), so each bump gets a slit spring beam (user chose this). A continuous
ridge on the base was dropped (any ridge > the 0.2 gap rubs the whole lip): bumps on the beams snap into windows in the lip.
- Load: 1 kg max (user) -> ~5 N static at the front, designed for ~10 N. Opening 10-15 N at the grip accepted (user).
- Rabbet (USER): base tongue 1.0 inner | gap 0.2 | lid lip 1.2 outer; lip hangs 3.0; base step at -3.2 (lid seats on the
  tongue top). Front + both ends; the ends' lip starts at y 3.0 (agent: past the spine-corner arc). Grip recess moved under
  the step (z -6.2 .. -3.2), so a fingertip gets under the lip edge.
- Latch (agent values, ASSUMED): 4 beams 28 long (bridge) x 2.8 tall x 1.0 thick, centres L/2 +- 30, +- 70 (clear of the
  grip); slit 0.4; bump 0.6 (interference 0.4), 8 long, crest 0.3, ramps 45 open / 30 close; window 8.6 wide, lower edge
  0.2 below the bump face at the lip face (closed play 0.2). Lead-in 0.4 on the lip's inner bottom edge.
- ESTIMATES (E 2000, mu 0.3 not measured): 1.6 N per beam to deflect, ~12 N to open, ~7 N to close, strain 0.6 %.
- R8 (USER 2026-11-30): dividers stop short of the front wall's latch band so the spring is the same in every layout.
  BUILT 2026-12-01: `layout.keep_clear_front` + `params.latch_spans` (r8_gap 1.0, r8_margin 3.0, both ASSUMED); only dividers that
  reach the front wall within a beam span +- margin are shortened. `check_divided.py` checks the result (slit zone empty, gaps, swing).
  build_case.py takes a layout name or NAME "expr"; `thirds` = cols(REST, REST, REST) is the first divided case.
- Test-print questions: does the slit stay open (bridge sag could fuse it: then the beam cannot flex)? Open/close force,
  hold upside down with ~1 kg, sideways play, slot fit with the hinge in the bump gap.

### Original N brief (before 2026-11-29)
Main session. Must hold the lid shut upside down with the case full, and in the cabinet (spine down, slot
walls not full height: the lid is ~2 deg past balance and falls open otherwise). Flush on the front face or the
ends; inside the envelope; clear of S6a and S6b. Earlier idea (front skirt, horizontal finger flexing along
layer lines, relaxed when closed, strain calculation, snap-deflection row in `check.py`) is a starting point only.

## S7: Test slice. DROPPED 2026-12-01 (the full v1 case was printed instead; nothing left for a slice to test)
`build.py <name> --slice`: crop base + lid to a 40 mm section at the left end (full D and T), including the
latch if it lies there. The hinge pin-hole row it used to carry is now H0's pilot tab. Hand volumes for the crop.

---

## Open decisions (user)
- **D1** RESOLVED (user 2026-11-27): hinge A3' + 2 x 30 dowel (was M3 x 25), two zones, no stop (H). Latch: N's own session.
- **D2** Stiffening ribs where there's no divider under them. RESOLVED: NOT NEEDED (user 2026-12-01, v1 print: lid and
  base both stiff enough).
- **D3** MOOT (S6b dropped 2026-12-01).
- **D4** MOOT: the 3.8 spine wall holds the pockets; no bosses, so no pocket/boss keep-outs.
- **D5** REVERSED (user 2026-11-26): spine DOWN on the bumps, front up.
- **D6** Registration lip: RESOLVED 2026-11-30 (rabbet, see N + D6). Was OPEN. Only the front and the two ends need it (the hinge locates the spine side).
  Options from the hinge session: E1 lid skirt dropping inside the base walls (divider ends need a notch at the
  top, they stop only c from the wall); E2 rabbet in the wall thickness (dividers untouched; 0.8 per half, the
  minimum); E3 short tabs at the front corners only (least conflict, weakest); E4 tongue-and-groove like the
  GPL reference (needs a ~3.6 rim, flared inward here: same divider conflict as E1 unless walls thicken).
- **D7** v1 case fits the slots perfectly (user 2026-12-01). Was: `slot_fit` 0.3 is from one slot. Measure two or three more at their narrowest before the final print.
  The hinge budget (5.5 below the spine) also rests on one bump_h reading of 6.0.
- **D8** Lid spine rim thickness, RESOLVED (user 2026-11-29): 3.8 = spine wall, on both parts. Applied to lid.py/predict.py; lid shell 35 627.64.
  It sets where the lid's pockets break through and how the lid rim meets the base spine wall top.
- **Licence** (resolved with the user 2026-11-27): the GPL-2.0 Printables designs were a reference only. No files
  or geometry are copied; the hinge is modelled from scratch from generic functional choices. Credit the source
  as a courtesy if the project is published. `source/gpl-storage-box/` was deleted from the tree 2026-12-02 (user).
  The STEP files still exist in this branch's history (commits b16d4e8, 19a6818, e2fd4cf): squash-merge to main and delete the
  wip branch before the repo goes public (redistributing them needs the GPL notice + credit). Author/link: nice to have, not a blocker.
