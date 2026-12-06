"""H0 acceptance: hinge features and coupons. Run: python vhs-parts-case/test_hinge.py

Predictions are written HERE, from params.py and 2-D (y, z) section areas (predict_hinge.py, shapely, no
build123d), BEFORE the model was run. Axis (y, z) = (-1.5, 0); knuckle r 4.0 cut flat at z = lid_h = 3.65;
pocket r 4.5; spine_wall 3.8; wall block z -10..0; foot y 3.8..15, z -10..-8.35; lid plate y 0..15, z 2.0..3.65,
rim y 0..3.8, z 0..2.0. Pin 2 x 30 (rev 3, user 2026-11-27: replaces the M3 x 25): zone 31.6 = 5.0 + 0.2 + 15.6 + 0.2 + 10.6.
Zone 0: lo = 0.2232 * 192.4 - 15.8 = 27.14368, hi = lo + 31.6 (inside the bump-gap range [15.3, 177.1]).

Section areas (mm^2):
  K  = pi 16 - segment(r 4, h 0.35) = 50.2655 - 0.7708 = 49.4947      (disc, flat at 3.65)
  G  = quad (0,-7.157) (-4.328,-2.828) (-1.5,0) (0,0)           = 17.6103
  W  = 3.8 * 10 = 38.0     F = 11.2 * 1.65 = 18.48      PL = 15 * 1.65 = 24.75     RIM = 3.8 * 2.0 = 7.6
  Bk (base at a knuckle)   = W + F + (K u G outside W) = 104.7355
  Bp (base at lid knuckle) = (W - circle r 4.5) + F    = 47.1986     (the pocket takes 9.2814 of the wall)
  Bw = W + F = 56.48        Lw = PL + RIM = 32.35
  Lp (lid notch at a base knuckle) = Lw - circle r 4.5 = 23.4429     Lk (lid at its knuckle) = Lw u K = 75.1386
  teardrop areas r^2 (1 + 3 pi / 4): d 1.9 -> 3.0290; 2.0 -> 3.3562 (press); 2.1 -> 3.7002; 2.2 -> 4.0610;
             2.3 -> 4.4386 (lid, free turning); 2.4 -> 4.8329

Stage 1 (sharp, strict 0.5 %), volumes = sum of (x length * section area) - holes:
  base coupon, x from the head knuckle's outer face (length 35.6):
    head knuckle  5.0 * Bk - 5.0 * 3.3562            = 523.678 - 16.781  =  506.897
    pocket        (0.2 + 15.6 + 0.2) = 16.0 * Bp     =                      755.178
    blind knuckle 10.6 * Bk - 9.0 (kn_press) * 3.3562 = 1110.196 - 30.206 = 1079.990
    tail          4.0 * Bw                           =                      225.920
    total = 2567.99   bbox (print) 35.6 x 20.5 x 13.65   (y -5.5 .. 15; z -10 .. 3.65)
  lid coupon (length 35.6):
    head notch    (5.0 + 0.2) = 5.2 * Lp             =  121.903
    lid knuckle   15.6 * Lk - 15.6 * 4.4386          = 1172.162 - 69.242 = 1102.920
    blind notch   (0.2 + 10.6 + 0.2) = 11.0 * Lp     =  257.872
    tail          (4.0 - 0.2) = 3.8 * Lw             =  122.930
    total = 1605.63   bbox (print) 35.6 x 20.5 x 7.65   (z -4 .. 3.65 flips to 0 .. 7.65)
  pin-hole block (rev 3): plain prism 10.6 (x) x 43 (y) x 8 (z), six parallel blind teardrop holes along x,
             pitch 7, margin 4, axes at z = 4, open at x = 0, 9.0 deep (1.6 closed end):
    10.6 * 43 * 8 - 9.0 * (3.0290 + 3.3562 + 3.7002 + 4.0610 + 4.4386 + 4.8329) = 3646.4 - 210.76 = 3435.64
    minus the engraved label volumes (taken from the text solids); bbox 10.6 x 43 x 8
    teardrop tip of the 2.4 hole at z = 4 + 1.70 = 5.70: 2.3 of top wall, 2.8 of bottom wall.
Stage 2 (filleted): the same predictions with volume_tol 0.03.
Closed pose (assembly frame), functional rows, expected beside measured (tolerance 0.01 unless noted):
  base & lid volume 0; axial gap each side of the lid knuckle 0.200; pocket radial gap 0.500 (r 4.5 - r 4.0);
  spine wall behind the pocket 3.8 - (hinge_y + 4.5 = 3.0) = 0.800; protrusion below y = 0: 4.0 + 1.5 = 5.500;
  hinge top z = 3.650; blind hole open face -> bottom depth 9.000, closed end 1.600; head face -> hole bottom
  pin_len = 5.0 + 0.2 + 15.6 + 0.2 + 9.0 = 30.000 (the pin bottoms); teardrop tips (r * sqrt2 - 0.15 from the axis): base
  toward +z (void at +z, material at -z), lid reversed.
Swing, 0 .. 240 deg in 1 deg steps (lid front rotating up): overlap 0 for 0 .. 180. First contact from the 2-D sweep of the
  same sections (predict_hinge.sweep_predictions): head / blind knuckle zones 199 (lid back edge on the gusset),
  lid-knuckle zone and the pocket gaps 236, plain wall 225, so the coupon's first contact is 199 (+-1) deg.
"""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import Box, Pos, Rot
from check import check
from params import P, hinge as hinge_p
from predict_hinge import coupon_predictions, sweep_predictions, teardrop_area
import hinge as H
import build_coupon as BC

OUT = HERE / "build"
bad = []
Z0, S0 = hinge_p(P)["zones"][0], None
S0 = H.segments(P, Z0)
LO = Z0["lo"]


def row(label, expected, measured, tol=0.01):
    ok = abs(expected - measured) <= tol
    if not ok:
        bad.append(label)
    print(f"{'OK      ' if ok else 'MISMATCH'} {label}: expected {expected:.3f} | measured {measured:.3f}")


def probe_x(part, y, z, x0=None, x1=None, w=0.2):
    """x intervals [(lo, hi), ...] of the material of `part` along the line (y, z), thin box w x w."""
    x0 = LO - 5 if x0 is None else x0
    x1 = LO + 40 if x1 is None else x1
    hit = part & (Pos((x0 + x1) / 2, y, z) * Box(x1 - x0, w, w))
    out = []
    for s in hit.solids():
        bb = s.bounding_box()
        out.append((bb.min.X, bb.max.X))
    return sorted(out)


def has_material(part, x, y, z, w=0.1):
    hit = part & (Pos(x, y, z) * Box(w, w, w))
    return hit is not None and len(hit.solids()) > 0 and hit.volume > 0.5 * w ** 3


def slab_volume(part, x, dx=0.1):
    return (part & (Pos(x, 0, 0) * Box(dx, 200, 200))).volume


pred = coupon_predictions(P, hinge_p(P))
statuses = {}
results = {}
for stage, fil, tol in (("stage1", False, None), ("stage2", True, 0.03)):
    base, lid = BC.coupon_base(P, fil), BC.coupon_lid(P, fil)
    tab, labels = BC.coupon_tab(P, fil)
    results[stage] = (base, lid, tab)
    tab_pred = pred["tab"]["volume"] - sum(c.volume for c in labels)
    jobs = (("base", BC.to_print_base(base), pred["base"]["volume"], pred["base"]["bbox"], None),
            ("lid", BC.to_print_lid(lid), pred["lid"]["volume"], pred["lid"]["bbox"], None),
            ("pinholes", BC.to_print_tab(tab), tab_pred, pred["tab"]["bbox"],
             (P["tab_h"] - P["engrave"] - 0.05, P["tab_h"] + 0.05)))
    for name, part, vol, bb, ign in jobs:
        p = dict(bbox=bb, volume=vol, bodies=1)
        if tol:
            p["volume_tol"] = tol
        print(f"--- {stage} {name} ---")
        rep = check(part, p, name=f"test_{name}_{stage}", out_dir=OUT, thin_ignore_z=ign, preview=False)
        if rep["status"] != "PASS":
            bad.append(f"{stage} {name} check {rep['status']}")

base, lid, tab = results["stage2"]
print("--- closed pose (stage 2, filleted) ---")
ov = base & lid
row("base & lid overlap volume", 0.0, ov.volume if ov is not None and ov.solids() else 0.0, tol=1e-3)

# axial gaps: line probe at (y, z) = (-3.6, 0): inside every knuckle (r 2.1 from the axis), outside the clearance hole (r 1.7)
bk = probe_x(base, -3.6, 0.0)
lk = probe_x(lid, -3.6, 0.0)
print("base knuckles along the probe:", [(round(a, 3), round(b, 3)) for a, b in bk], " lid:", [(round(a, 3), round(b, 3)) for a, b in lk])
row("head knuckle length", P["kn_head"], bk[0][1] - bk[0][0])
row("lid knuckle length", P["kn_lid"], lk[0][1] - lk[0][0])
row("axial gap, head side", P["kn_gap"], lk[0][0] - bk[0][1])
row("axial gap, blind side", P["kn_gap"], bk[1][0] - lk[0][1])
row("blind knuckle length", hinge_p(P)["kn_blind"], bk[1][1] - bk[1][0])

# radial gap: lid knuckle's lower half vs the base, mid-slab of the lid knuckle
mid0, mid1 = S0["lid"][0] + 2.0, S0["lid"][1] - 2.0
slab = Pos((mid0 + mid1) / 2, 0, 0) * Box(mid1 - mid0, 100, 100)
lid_low = (lid & slab) & (Pos(0, 0, -10) * Box(500, 100, 20))        # knuckle part below the parting plane
row("pocket radial gap (lid knuckle r 4.0 vs pocket r 4.5)", hinge_p(P)["pocket_r"] - P["knuckle_r"],
    lid_low.distance_to(base & slab), tol=0.02)

# spine wall left behind the pocket
xm = (S0["lid"][0] + S0["lid"][1]) / 2
hit = base & (Pos(xm, 0, -0.02) * Box(0.2, 40, 0.04))
bb = hit.bounding_box()
row("spine wall behind the pocket", P["spine_wall"] - (P["hinge_y"] + hinge_p(P)["pocket_r"]), bb.max.Y - bb.min.Y, tol=0.01)

bbb, bbl = base.bounding_box(), lid.bounding_box()
row("protrusion below y = 0 (base)", hinge_p(P)["protrude"], -bbb.min.Y)
row("protrusion below y = 0 (lid)", hinge_p(P)["protrude"], -bbl.min.Y)
row("hinge top z (base)", 3.65, bbb.max.Z)
row("hinge top z (lid)", 3.65, bbl.max.Z)
row("lid knuckle lowest z = hinge_z - knuckle_r", -4.0, bbl.min.Z)

# pin path along the axis
ax = probe_x(base, P["hinge_y"], P["hinge_z"], x0=LO - 5, x1=LO + 40, w=0.1)
head_face = bk[0][0]
print("base material along the axis:", [(round(a, 3), round(b, 3)) for a, b in ax])
row("blind hole depth (open face -> bottom)", P["kn_press"], ax[0][0] - S0["inner_blind"])
row("blind hole closed end", P["kn_end"], ax[0][1] - ax[0][0])
row("pin path: head face -> hole bottom = pin length", P["pin_len"], ax[0][0] - head_face)
row("head face is the head knuckle's outer face (x = lo)", LO, head_face)

# hole sizes: slab volume = dx * (section area - teardrop area)
dx = 0.1
xh = S0["head"][0] + 2.0
row("head knuckle slab volume (press hole)", dx * (pred["S"]["Bk"].area - teardrop_area(P["pin_press"])),
    slab_volume(base, xh, dx), tol=0.005 * dx * 100)
row("lid knuckle slab volume (free-turning hole)", dx * (pred["S"]["Lk"].area - teardrop_area(P["pin_clear"])),
    slab_volume(lid, xm, dx), tol=0.005 * dx * 100)
# pin-hole block: the six holes side by side. Slab at x = 4 (z < 7.5 keeps the label strokes out):
# expected = dx * (W * 7.5 - sum of teardrop areas)
n = len(P["tab_holes"])
Wt = (n - 1) * P["tab_pitch"] + 2 * P["tab_margin"]
slab = tab & (Pos(4.0, Wt / 2, 3.75) * Box(dx, Wt + 10, 7.5))
row("pin-hole block slab volume (6 holes, z < 7.5)", dx * (Wt * 7.5 - sum(teardrop_area(d) for d in P["tab_holes"])), slab.volume,
    tol=0.005 * dx * Wt * 7.5)
for i, d in enumerate(P["tab_holes"]):
    y = P["tab_margin"] + i * P["tab_pitch"]
    hit = tab & (Pos(5.5, y, P["tab_h"] / 2) * Box(11.0, 0.1, 0.1))
    bbh = hit.bounding_box()
    row(f"hole {d} closed end", P["kn_end"], bbh.max.X - bbh.min.X)
    row(f"hole {d} depth", P["kn_press"], bbh.min.X)
    void_tip = not has_material(tab, 3.0, y, P["tab_h"] / 2 + d / 2 * 2 ** 0.5 - 0.15)   # just inside the tip
    row_ok = void_tip
    if not row_ok:
        bad.append(f"hole {d} tip direction")
    print(f"{'OK      ' if row_ok else 'MISMATCH'} hole {d} tip toward +z: expected void | measured {'void' if void_tip else 'material'}")

# teardrop tips: base toward +z, lid toward -z (the lid prints face down). Probe r * sqrt2 - 0.15 from the axis:
# inside the tip (void) on the tip side, in material on the flat side.
print("--- teardrop orientation (void = no material) ---")
tip = lambda d: d / 2 * 2 ** 0.5 - 0.15
for name, part, xx, ztip, expect_void in (
        ("base head hole, tip +z", base, xh, tip(P["pin_press"]), True), ("base head hole, flat side -z", base, xh, -tip(P["pin_press"]), False),
        ("lid hole, tip -z", lid, xm, -tip(P["pin_clear"]), True), ("lid hole, flat side +z", lid, xm, tip(P["pin_clear"]), False)):
    mat = has_material(part, xx, P["hinge_y"], ztip)
    ok = (not mat) == expect_void
    if not ok:
        bad.append(name)
    print(f"{'OK      ' if ok else 'MISMATCH'} {name}: expected {'void' if expect_void else 'material'} | measured {'material' if mat else 'void'}")

# swing sweep (3-D), 1 deg steps
print("--- swing 0 .. 240 deg (3-D, stage 2) ---")
exp_first = {k: v[0] for k, v in sweep_predictions(P, hinge_p(P)).items()}
print("2-D predictions (first contact deg):", exp_first)
hy, hz = P["hinge_y"], P["hinge_z"]
first, worst0_180, t0 = None, 0.0, time.time()
for a in range(0, 241):
    moved = Pos(0, hy, hz) * Rot(X=a) * Pos(0, -hy, -hz) * lid
    inter = base & moved
    v = inter.volume if inter is not None and inter.solids() else 0.0
    if a <= 180:
        worst0_180 = max(worst0_180, v)
    elif first is None and v > 1e-4:
        first = a
    if first is None and v > 1e-4:
        first = a
print(f"3-D sweep took {time.time() - t0:.0f} s")
row("max overlap volume 0 .. 180 deg", 0.0, worst0_180, tol=1e-3)
row("first contact (deg)", min(exp_first.values()), float(first if first is not None else -1), tol=1.0)

print("\nALL OK" if not bad else f"\nFAILED: {bad}")
sys.exit(1 if bad else 0)
