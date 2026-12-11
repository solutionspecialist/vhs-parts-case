"""Parameters for the VHS parts case. One dict, P. Nothing else defines dimensions.

Every value is tagged MEASURED, ESTIMATED (from ...), DERIVED (from ...) or ASSUMED. All mm.
Slicer settings that go with these values (not dimensions): print solid, top shells 5.

Size: the case, hinge included, fits a box-shaped space slot_w x slot_h x slot_t (casefile.py loads other sizes from a
case file; see README "Fit"). The hinge sticks out past the spine, so it takes hinge_allow out of slot_h.
Default space (user, 2026-11-25, one slot of the Add'n Stac cabinet): 193 x 110 x 28.5. That slot has a 6 mm bump at
each end of its floor; the case stands spine-down on the bump tops and the hinge sits in the gap between them, so the
110 is measured to the slot floor (the bottom of the gap the hinge goes into).
"""

P = {
    # --- space the case fits in (casefile.py overrides these from a case file) ---
    "slot_w": 193.0,       # MEASURED  space length -> L
    "slot_h": 110.0,       # MEASURED  space height, hinge included (here: slot floor between the bumps to the top) -> D
    "slot_t": 28.5,        # MEASURED  space thickness -> T
    "slot_fit": 0.3,       # ASSUMED   model clearance per side to the slot (printed outer contours also come
                           #           out ~0.18/side under: clearances.md, desk-grommet ring -> ~0.5/side in x/y)

    # --- outer envelope (closed pair, hinge excluded). Only the hinge protrudes beyond it, by hinge()["protrude"]. ---
    "L": 192.4,            # DERIVED  slot_w - 2 * slot_fit; x, along the spine
    "D": 103.7,            # DERIVED  slot_h - hinge_allow - slot_fit; y, spine -> front
    "T": 27.9,             # DERIVED  slot_t - 2 * slot_fit; z. Default: base 24.25 + lid 3.65, both on the 0.25 + 0.2n grid
                           #          (other sizes are not snapped to the grid: user 2026-12-08)

    # --- shell ---
    "wall": 2.4,           # USER 2026-11-30: front and end walls 2.4, full length, base and lid rim (was 1.6 ASSUMED):
                           #          room for the rabbet lip (tongue 1.0 | gap 0.2 | lip 1.2). The spine wall is spine_wall.
    "floor": 1.65,         # ASSUMED  base floor (user 2026-11-25: = lid plate; 8 layers on the 0.25 + 0.2n grid)
    "plate": 1.65,         # ASSUMED  lid plate (user 2026-11-25: = floor; 8 layers)
    "rim_h": 2.0,          # ASSUMED  lid rim height below the plate = groove_depth: the groove floor is the plate underside
    "corner_r": 3.0,       # ASSUMED  outer vertical corner radius (inner = corner_r - wall)
    "scoop_r": 1.5,        # ASSUMED  (agent, S2) floor scoop (inside fillet) radius, wall/divider meets floor (rule 5: 1-1.25 x 1.2 divider)
    "chamfer": 0.4,        # ASSUMED  bed-face edge chamfer (design-rules.md rule 5: 0.4-0.5)

    # --- dividers and grooves (used from S2 on; layout.py inputs) ---
    "div_t": 1.2,          # ASSUMED  divider thickness
    "engaged": 1.6,        # ASSUMED  divider top height above the parting plane (1.5 -> 1.6 on 2026-11-25 to give groove_gap)
    "groove_depth": 2.0,   # ASSUMED  lid groove depth
    "min_pocket": 18.0,    # ASSUMED  pocket-width warning threshold
    "groove_gap": 0.4,     # ASSUMED  required gap divider top -> groove floor (user 2026-11-25); = groove_depth - engaged
    "rib_t": 1.2,          # ASSUMED (agent, S3) lid groove rib thickness, one rib on each side of every groove

    # --- grip recess (S6a): fingernail pocket in the base front face just below the parting plane ---
    "grip_w": 20.0,        # ASSUMED (reviewer, S6a) along x
    "grip_h": 3.0,         # ASSUMED (reviewer, S6a) down from z = 0
    "grip_d": 0.8,         # ASSUMED (reviewer, S6a) into the 1.6 front wall: leaves 0.8 (2 lines)
    "grip_r": 0.8,         # ASSUMED (agent, S6a) vertical corner radius at the pocket floor; spec said 1.0 but the pocket is only 0.8 deep, so 0.8 is the largest that fits

    # --- hinge (H). Design A3' + 2 x 30 stainless dowel pins, decided by the user 2026-11-27 (was M3 x 25 screws) (TASKS.md, H). ---
    # The case stands spine (y = 0) DOWN on the bump tops; the hinge sits in the bump gap below the spine.
    # Axis along x. "USER" = the user's decision (not measured); values from the GPL reference hinge are
    # not yet test-printed.
    "hinge_y": -1.5,       # ASSUMED  USER (A3'): pivot 1.5 behind the spine face
    "hinge_z": 0.0,        # ASSUMED  USER (A3'): pivot on the parting plane
    "knuckle_r": 4.0,      # ASSUMED  USER (A3'): knuckle outer radius, as the GPL reference
    "knuckle_relief": 0.5, # ASSUMED  USER (A3'): radial gap knuckle -> pocket in the other part (GPL reference; untested)
    "spine_wall": 3.8,     # DERIVED  pocket reaches pocket_r + hinge_y = 3.0 into the wall + 0.8 (2 lines) left.
                           #          Base spine wall only; the other walls stay `wall`. NOT YET USED by base/lid (task H1a).
    "hinge_floor_clear": 0.5,  # ASSUMED  clearance hinge -> the space's wall on the hinge side (default: slot floor between the bumps)
    "zones": 2,            # ASSUMED  USER: two hinge zones
    "zone_c": 0.2232,      # ASSUMED  (reviewer) zone centres at 0.2232 L from each end (Bessel points: least lid sag)
    # pin: 2 x 30 stainless dowel (user ordered 2026-11-27; replaces the M3 x 25 screw). No head, no thread. Order along
    # x from the insertion end: base knuckle (press fit) | lid knuckle (free turning) | base knuckle (blind, press fit).
    # The pin is pushed in from the head knuckle's outer face until it bottoms, so it sits flush there.
    "pin_d": 2.0,          # ASSUMED  USER hardware ordered: 2 mm dowel (nominal: measure with calipers; hardened ground or rod unknown)
    "pin_len": 30.0,       # ASSUMED  USER hardware ordered: 30 mm (a first order said 33; the user corrected it to 30)
    "pin_press": 2.0,      # MEASURED (user, H0 block 2026-11-30): 2.0 holds, pliers to remove. 1.9 goes in only with
                           #          great effort, too much force for the small knuckles. 2.1 comes out by hand.
    "pin_clear": 2.3,      # USER 2026-11-30: 2.2 already turns free in the block; 2.3 chosen for alignment margin across
                           #          the separate lid part. Confirmed in the H0 coupon hinge (turns well).
    # knuckle lengths along x: CONFIRMED by the H0 coupon print (user 2026-11-30: turns freely, sturdy, "would have to
    # try hard to break"). Values unchanged; the stop angle and axial play were not reported separately.
    "kn_head": 5.0,        # CONFIRMED (H0) base knuckle on the head side
    "kn_gap": 0.2,         # CONFIRMED (H0) axial gap each side of the lid knuckle (= c, the MEASURED flat slip fit; not tested rotating)
    "kn_lid": 15.6,        # CONFIRMED (H0) lid knuckle: gets all the extra length (pin 30 vs the old screw 25): bearing + root strength (user ok 2026-11-27)
    "kn_press": 9.0,       # CONFIRMED (H0) press depth in the blind knuckle: the pin bottoms here (pin_len = head + 2 gaps + lid + press)
    "kn_end": 1.6,         # CONFIRMED (H0) closed end wall of the blind knuckle

    # --- H0 hinge coupon (build_coupon.py). Spec: TASKS.md H0. ---
    "cp_head_room": 0.0,   # ASSUMED (agent, H0) coupon blocks start at the head knuckle's outer face. TASKS.md says 6.0
                           #          "room for the proud head", but the head (D 5.5, 1.5 behind the spine face) overlaps the
                           #          spine wall / lid rim by 1.25 there: see the hand-back. 0 leaves the head in free air.
    "cp_tail": 4.0,        # ASSUMED (reviewer, H0 spec) coupon block continues this far past the zone's far end
    "cp_wall_h": 10.0,     # ASSUMED (reviewer, H0 spec) coupon base spine wall block z = -cp_wall_h .. 0
    "cp_depth": 15.0,      # ASSUMED (reviewer, H0 spec) coupon base foot / lid plate reach in y
    "tab_holes": (1.9, 2.0, 2.1, 2.2, 2.3, 2.4),   # ASSUMED (agent, H0 rev 3) hole diameters to test: first three press fit, last three free turning
    "tab_pitch": 7.0,      # ASSUMED (agent, H0 rev 3) hole pitch in y; 7.0 - 2.4 leaves 4.6 between the widest holes
    "tab_margin": 4.0,     # ASSUMED (agent, H0 rev 3) block margin beside the outer holes in y (width = 5 pitch + 2 margin = 43)
    "tab_h": 8.0,          # ASSUMED (agent, H0 rev 2) block height; hole axes at h/2: walls 2.8 below / 2.2 above the 2.4 tip
    "tab_label_size": 4.0, # ASSUMED (agent, H0) engraved label font size (on the top face over each hole)
    "engrave": 0.4,        # ASSUMED  engraving depth, 2 layers (design-rules: 0.4-0.6)

    # --- filament-pin test block (build_pin_coupon.py, roadmap item 1). Decided with the user 2026-12-06: PLA pin,
    #     countersunk melted head at both ends, test block first, hinge coupon after. ---
    "fp_filament": (1.60, 1.70),  # MEASURED (user, calipers 2026-12-06) PLA pin filament, min/max along the strand
    "fp_holes": (1.65, 1.70, 1.75, 1.80, 1.85, 1.90, 1.95, 2.00, 2.05),  # USER 2026-12-06 (agent shifted the roadmap's
                           #          1.60-1.95 up 0.05 for the measured filament): snug-slide and free-turn sizes to pick
    "fp_pitch": 6.0,       # ASSUMED (agent) hole pitch in y: 6.0 - csk 3.6 leaves 2.4 between countersinks at the faces
    "fp_margin": 4.0,      # ASSUMED (agent) block margin beside the outer holes in y (width = 8 pitch + 2 margin = 56)
    "fp_h": 8.0,           # ASSUMED (agent) block height = knuckle diameter (2 x knuckle_r); hole axes at h/2
    "fp_csk_d": 3.6,       # ASSUMED (agent) countersink diameter at the face; leaves 2.2 radial wall in an r4 knuckle
                           #          and 1.85 to the knuckle flat at lid_h 3.65
    "fp_csk_angle": 90.0,  # ASSUMED (agent) included angle: 45 deg walls print without support
    "fp_label_size": 3.0,  # ASSUMED (agent) engraved label font size; text runs along x over each hole
    "fp_base_hole": 1.85,  # MEASURED (user, pin block 2026-12-06): first size the 1.60-1.70 PLA goes all the way into;
                           #          turns with drag. Base knuckles (head + far end): the pin threads, no rattle
    "fp_lid_hole": 1.95,   # MEASURED (user, pin block 2026-12-06): spins pretty freely. Lid knuckle (the bearing)
                           # USER 2026-12-06 (hinge coupon): a flush-cut, UNHEADED pin holds by friction in 1.85; ~100+ cycles
                           #          uncounted, no movement seen; user calls it confirmed. Heads are an optional fallback, so
                           #          the countersinks stay (USER). Not tested: a 1.60 thin-spot pin, long-term creep / heat.

    # --- hinge pin type (roadmap item 1). Selects the hole set in base() / lid(); everything else is identical. ---
    "pin": "filament",     # USER 2026-12-06: "filament" (default: PLA filament pin, fp_base_hole through both base knuckles
                           #          + countersinks, fp_lid_hole in the lid) or "steel" (2 x 30 dowel: pin_press, blind far
                           #          knuckle, pin_clear in the lid). The two hole sets are NOT interchangeable: a 2.0 dowel
                           #          does not fit 1.85 / 1.95. Becomes a cabinet config-file field in Track B (user).

    # --- rabbet lip (D6) + latch (N), decided with the user 2026-11-30 (mentor's concept: lip + bumps, wall as spring;
    #     changed to slit spring beams after the stiffness estimate: TASKS.md N). Front + both ends; none on the spine. ---
    "lip_h": 3.0,          # USER 2026-11-30 (proposed by agent): lid lip hangs this far below the parting plane
    "lip_t": 1.2,          # USER 2026-11-30 (proposed by agent): lid lip thickness, outer band of the 2.4 wall
    "lip_y0": 3.0,         # ASSUMED (agent, N) lid lip on the ends starts at y = 3.0 (= corner_r: past the spine-corner
                           #          arc, where the lip would thin to a sliver); base end step starts c earlier (2.8)
    "latch_dx": (-70.0, -30.0, 30.0, 70.0),   # ASSUMED (agent, N) beam centres relative to L/2: >= 48 apart, clear of the grip
    "beam_l": 22.0,        # USER 2026-12-10 (was 28): stiffer beam for a firmer latch (k ~ 1/L^3, about 2x); bridge 22 <= 30 OK
    "slit_h": 0.4,         # ASSUMED (agent, N) horizontal slit under each beam (2 layers); beam height = lip_h + c - slit_h
    "snap_h": 0.8,         # USER 2026-12-10 (was 0.7; 0.6 before 2026-12-01): overlap 0.5 -> 0.6, keeps r8_gap 1.0 legal; interference = snap_h - c
    "win_snap_h": 0.7,     # USER 2026-12-10: window cut 0.1 below the bump, keeping the ~0.07 mm closed preload of the tested 0.7/0.6 pair.
                           #          (was 0.6: cut for the printed v1 lid; that lid is not part of any new print).
    "snap_l": 8.0,         # ASSUMED (agent, N) snap bump length along x, centred on the beam
    "snap_crest": 0.3,     # ASSUMED (agent, N) flat crest of the snap bump (z)
    "r8_gap": 1.0,         # ASSUMED (agent, R8) a divider that meets a latch beam stops this far short of the front wall:
                           #          beam deflects interference (0.5) inward, + 0.5 margin
    "r8_margin": 3.0,      # ASSUMED (agent, R8) "meets a beam" = divider within this far of the beam's 28 span, in x
    "ramp_open": 45.0,     # USER 2026-11-30 (agent proposal) bump's lower face, deg from vertical (opening; <= 45 overhang rule)
    "ramp_close": 30.0,    # USER 2026-11-30 (agent proposal) bump's upper face, deg from vertical (closing)
    "win_cx": 0.3,         # ASSUMED (agent, N) window clearance to the bump each side in x
    "win_cz": 0.2,         # ASSUMED (agent, N) window lower edge this far below the bump's lower face WHERE THE LIP FACE IS
                           #          (y_lip, c out from the tongue): closed vertical play 0.2, nothing flexed
    "lead_in": 0.4,        # ASSUMED (agent, N) 45 deg lead-in chamfer on the lid lip's inner bottom edge
    "E_petg": 2000.0,      # ESTIMATED (generic printed PETG modulus, MPa; not measured) - force estimates only
    "mu": 0.3,             # ASSUMED  PETG on PETG friction, force estimates only

    # --- fits ---
    "c": 0.20,             # MEASURED  PETG slip fit per side, 0.20 Accurate, flow 0.93 (clearances.md)
}

def hinge_allow(P=P):
    """Room the hinge takes out of slot_h: how far it sticks out past the spine, plus its clearance (6.0)."""
    return P["knuckle_r"] - P["hinge_y"] + P["hinge_floor_clear"]


def envelope(P=P):
    """(L, D, T) for the space slot_w x slot_h x slot_t. The one place these formulas live."""
    f = P["slot_fit"]
    return (P["slot_w"] - 2 * f, P["slot_h"] - hinge_allow(P) - f, P["slot_t"] - 2 * f)


# Size minimums (agent, 2026-12-08). Below these the geometry stops making sense; casefile.py refuses them.
#   L: the outer latch beam ends at L/2 + max|latch_dx| + beam_l/2 and must stay LATCH_ANCHOR clear of the inner end-wall
#      face. The default leaves 9.8 there (printed, latch firm); LATCH_ANCHOR = 5.0 is ASSUMED (about half of that).
#   D: the interior (D - spine_wall - wall) must hold at least one min_pocket pocket.
#   T: the base must reach below the hinge gussets' foot on the spine face (z = hinge_y - knuckle_r * sqrt2 = -7.16)
#      plus the floor; the lid is plate + rim_h.
LATCH_ANCHOR = 5.0


def minimums(P=P):
    """Smallest case (L, D, T) that casefile.py accepts. See the note above."""
    import math
    L = 2 * (max(abs(d) for d in P["latch_dx"]) + P["beam_l"] / 2 + P["wall"] + LATCH_ANCHOR)
    D = P["spine_wall"] + P["wall"] + P["min_pocket"]
    T = -(P["hinge_y"] - P["knuckle_r"] * math.sqrt(2)) + P["floor"] + P["plate"] + P["rim_h"]
    return (L, D, T)


assert envelope(P) == (P["L"], P["D"], P["T"]), "default L, D, T literals must equal the formulas exactly (byte-identical STLs)"
P["grip_x"] = P["L"] / 2   # ASSUMED (reviewer, S6a) recess centre along x
assert abs(P["groove_depth"] - P["engaged"] - P["groove_gap"]) < 1e-9, "groove_depth - engaged must equal groove_gap"
assert abs(P["rim_h"] - P["groove_depth"]) < 1e-9, "groove floor is the plate underside: rim_h == groove_depth"

assert P["pin"] in ("filament", "steel"), "pin must be 'filament' or 'steel'"

# filament-pin block
assert abs(P["fp_csk_angle"] - 90.0) < 1e-9, "build_pin_coupon.py builds the countersink as a 45 deg cone"
assert P["fp_pitch"] - P["fp_csk_d"] >= 2 * 0.8, "countersinks leave < 2 perimeters between them"

# hinge relations (H)
assert abs(P["kn_head"] + 2 * P["kn_gap"] + P["kn_lid"] + P["kn_press"] - P["pin_len"]) < 1e-9, \
    "pin length = head knuckle + 2 gaps + lid knuckle + press depth (the pin bottoms in the blind hole)"
assert P["knuckle_r"] + P["knuckle_relief"] + P["hinge_y"] <= P["spine_wall"] - 0.8 + 1e-9, "pocket leaves < 0.8 of spine wall"
assert P["hinge_z"] == 0.0 and P["hinge_y"] <= 0.0, "A3' needs the pivot on the parting plane, at or behind the spine face"

# lip / latch relations (N)
assert P["wall"] - P["lip_t"] - P["c"] >= 0.8 - 1e-9, "tongue < 0.8 (2 lines)"
assert P["lip_t"] >= 0.8 and P["snap_h"] > P["c"], "lip < 0.8, or the snap bump does not reach past the gap"
assert P["ramp_open"] <= 45.0 + 1e-9, "opening ramp is down-facing in print: <= 45 deg from vertical"
assert P["beam_l"] <= 30.0, "slit roof is a bridge: <= 30 MEASURED OK"
assert P["r8_gap"] >= P["snap_h"] - P["c"] + 0.4 - 1e-9, "R8 gap must exceed the beam's inward deflection by 0.4"

def latch(P=P):
    """Derived lip/latch numbers (assembly frame). Tongue = base inner band above the step; lip = lid outer band below z = 0."""
    import math
    tongue_t = P["wall"] - P["lip_t"] - P["c"]
    step_z = -(P["lip_h"] + P["c"])                      # base outer band cut down to here; lid seats on the tongue top (z = 0)
    beam_hz = -step_z - P["slit_h"]                      # beam height (z)
    lo_z = P["snap_h"] / math.tan(math.radians(P["ramp_open"]))     # z extent of the lower (opening) face
    up_z = P["snap_h"] / math.tan(math.radians(P["ramp_close"]))    # z extent of the upper (closing) face
    bump_z0 = -(lo_z + P["snap_crest"] + up_z)          # bump bottom; its upper face ends at z = 0 on the tongue top
    xs = [P["L"] / 2 + dx for dx in P["latch_dx"]]
    # lid window: derived from win_snap_h (the printed lid's bump), not snap_h, so the lid geometry does not move
    w_lo = P["win_snap_h"] / math.tan(math.radians(P["ramp_open"]))
    w_up = P["win_snap_h"] / math.tan(math.radians(P["ramp_close"]))
    win_z0 = -(w_lo + P["snap_crest"] + w_up) + P["c"] * w_lo / P["win_snap_h"] - P["win_cz"]
    return {"tongue_t": tongue_t, "step_z": step_z, "beam_hz": beam_hz, "lo_z": lo_z, "up_z": up_z,
            "bump_z0": bump_z0, "win_z0": win_z0, "xs": xs,
            "y_tongue": P["D"] - P["lip_t"] - P["c"],    # tongue outer face (front)
            "y_lip": P["D"] - P["lip_t"],                # lip inner face (front)
            "interference": P["snap_h"] - P["c"]}


def latch_release_deg(P=P):
    """Lid opening angle (deg) at which the lip stops overlapping the snap bumps (check_divided swing prediction).
    The lip's inner corner above the lead-in (z = -(lip_h - lead_in)) must rise past the bump's closing face where it
    meets the lip face (z = -c / tan(ramp_close)): that height over its radius from the hinge axis. 1.24 at D = 103.7."""
    import math
    dz = (P["lip_h"] - P["lead_in"]) - P["c"] / math.tan(math.radians(P["ramp_close"]))
    return math.degrees(dz / ((P["D"] - P["lip_t"]) - P["hinge_y"]))


def hinge(P=P):
    """Derived hinge numbers (assembly frame), so tasks share one definition."""
    pocket_r = P["knuckle_r"] + P["knuckle_relief"]
    kn_blind = P["kn_press"] + P["kn_end"]
    zone_len = P["kn_head"] + 2 * P["kn_gap"] + P["kn_lid"] + kn_blind
    protrude = P["knuckle_r"] - P["hinge_y"]                        # below the spine face (y < 0)
    centres = [P["zone_c"] * P["L"], (1 - P["zone_c"]) * P["L"]]
    # each zone: insertion end toward the nearer case end, so the pin can be pushed in from beyond the zone
    zones = []
    for i, xc in enumerate(centres):
        lo, hi = xc - zone_len / 2, xc + zone_len / 2
        head_end = lo if i == 0 else hi
        zones.append({"lo": lo, "hi": hi, "head_x": head_end})     # head_x = the insertion end (pin flush there)
    assert 0.0 <= zones[0]["lo"] and zones[0]["hi"] < zones[1]["lo"] and zones[1]["hi"] <= P["L"], "hinge zones overlap or leave the case"
    return {"pocket_r": pocket_r, "kn_blind": kn_blind, "zone_len": zone_len, "protrude": protrude,
            "zones": zones}


def interior_origin(P=P):
    """Assembly-frame (x, y) of the interior frame's origin: the interior corner nearest the left end and the spine.
    x = wall; y = spine_wall (the base's spine wall is thicker than the other three, H1a)."""
    return (P["wall"], P["spine_wall"])


def interior(P=P):
    """Clear interior size (W, H) of the base, for layout.solve(): W along x, H along y.
    The interior frame's origin is interior_origin(P) in the assembly frame."""
    return (P["L"] - 2 * P["wall"], P["D"] - P["spine_wall"] - P["wall"])


def latch_spans(P=P):
    """R8: x-ranges (interior frame) a divider must not reach the front wall inside: each beam +- r8_margin."""
    ox = interior_origin(P)[0]
    h = P["beam_l"] / 2 + P["r8_margin"]
    return [(xc - h - ox, xc + h - ox) for xc in latch(P)["xs"]]


def to_assembly(P, rect):
    """Rectangle (x0, y0, x1, y1) in the interior frame -> assembly frame."""
    ox, oy = interior_origin(P)
    x0, y0, x1, y1 = rect
    return (x0 + ox, y0 + oy, x1 + ox, y1 + oy)


def to_interior(P, rect):
    """Rectangle (x0, y0, x1, y1) in the assembly frame -> interior frame."""
    ox, oy = interior_origin(P)
    x0, y0, x1, y1 = rect
    return (x0 - ox, y0 - oy, x1 - ox, y1 - oy)


def base_h(P=P):
    """Base height: the closed pair is T tall, the lid takes plate + rim_h of it."""
    return P["T"] - P["plate"] - P["rim_h"]


def lid_h(P=P):
    return P["plate"] + P["rim_h"]
