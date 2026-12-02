"""Functional checks for the complete case (build_case.py, layout empty). Run: python vhs-parts-case/check_case.py

Expected values, derived by hand BEFORE running (P 2026-11-30; latch() gives the derived numbers):
  closed      base n lid = 0
  gaps        lip inner face 102.5 - tongue outer face 102.3 = 0.200 (front); end: lip x 1.2 -> tongue x 1.4 = 0.200
              lip bottom -3.0 - step -3.2 = 0.200; lip end y 3.0 - end step end y 2.8 = 0.200
  snap        closed: window lower edge win_z0 = -1.939 + 0.2 (45 deg face, c out at the lip face) - 0.2 = -1.939;
              bump lower face at the lip face (y 102.5) -1.739 - window edge -1.939 = 0.200 (nothing flexed);
              bump crest y = 102.3 + 0.6 = 102.9 sits 0.4 into the 1.2 lip window
              lid lifted 1.0 (bar beside the crest): overlap only at the 4 bumps, y depth 0.6 - 0.2 = 0.400
  swing       about (hinge_y, hinge_z) = (-1.5, 0), front up. Overlap only at the bumps while the bar passes them:
              from ~0.11 deg (bar lifts its 0.2 clearance, radius ~104.0) to ~1.24 deg: the lip's inner corner above the
              0.4 lead-in (102.5, -2.6) must rise past the bump's closing face at y 102.5 (-0.346): 2.254 / 104.0 rad.
              (First prediction said 1.46: it ignored the lead-in chamfer. 2026-11-30.) Nothing else 2 .. 180 deg.
              First non-latch contact ~199 deg (H0 coupon: gusset). Base floor-down on a desk (z = -24.25): lid outer
              face edge (rel y 105.2, z 3.65) reaches it at ~191 deg.
  envelope    closed pair: x [0, 192.4], z [-24.25, 3.65], y max 103.7; below y = 0 only the hinge: x [27.144, 165.256]
              (zones at 0.2232 L +- 15.8) inside [15.3, 177.1]; y min -5.5 (budget 5.5)
  grip        base front face at the grip, z -4: y max = D - grip_d = 102.9 (0.8 under the lip's 1.2 bottom face)
Latch force numbers are ESTIMATES (E, mu not measured) and are printed, not checked.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import Box, Pos, Rot

from build_case import parts
from params import P, latch
from predict_case import forces

bad = []


def row(label, expected, measured, tol=0.01):
    ok = measured is not None and abs(expected - measured) <= tol
    if not ok:
        bad.append(label)
    m = "None" if measured is None else f"{measured:.3f}"
    print(f"{'OK      ' if ok else 'MISMATCH'} {label}: expected {expected:.3f} | measured {m}")


def probe(part, x0, y0, z0, x1, y1, z1):
    hit = part & (Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0))
    return None if hit.volume < 1e-9 else hit.bounding_box()


def vol(a):
    return a.volume if a is not None else 0.0


def rotated(lid, deg):
    hy, hz = P["hinge_y"], P["hinge_z"]
    return Pos(0, hy, hz) * Rot(X=deg) * Pos(0, -hy, -hz) * lid


k = latch(P)
b, l = parts(True)
D, L = P["D"], P["L"]

print("--- closed ---")
# closed overlap = the bump preload: 4 beams x snap_l x triangle (45 deg face), leg d = win_z0 - (bump_z0 + c) = 0.073 -> 4*8*0.5*d^2 = 0.085
_d = k["win_z0"] - (k["bump_z0"] + P["c"])
row("base n lid volume (bump preload only)", 4 * P["snap_l"] * 0.5 * _d * _d if _d > 0 else 0.0, vol(b & l), 0.01)
row("front gap lip - tongue (x 100, z -1.5)", 0.2, probe(l, 99, 101, -1.6, 101, D, -1.4).min.Y - probe(b, 99, 101, -1.6, 101, D, -1.4).max.Y)
row("end gap lip - tongue (y 50, z -1.5)", 0.2, probe(b, 0, 49, -1.6, 3, 51, -1.4).min.X - probe(l, 0, 49, -1.6, 3, 51, -1.4).max.X)
row("lip bottom - step (x 145, y 103.3)", 0.2, probe(l, 144, 103.2, -5, 146, 103.4, 0).min.Z - probe(b, 144, 103.2, -5, 146, 103.4, 0).max.Z)
row("lip end - end step end (x 0.6, z -1.5)", 0.2, probe(l, 0.5, 0, -1.6, 0.7, 10, -1.4).min.Y - probe(b, 0.5, 0, -1.6, 0.7, 10, -1.4).max.Y)
for i, xc in enumerate(k["xs"]):
    bump = probe(b, xc - 5, k["y_tongue"] + 1e-3, -3, xc + 5, D, 0.5)
    face = probe(b, xc - 1, k["y_lip"], -3, xc + 1, k["y_lip"] + 0.01, 0.5)      # bump lower face at the lip face
    bar = probe(l, xc - 3, k["y_lip"], -3.1, xc + 3, D, 0)
    # snap_h 0.7 vs the printed 0.6 window: bump face at the lip face = bump_z0 + c = -2.012, edge -1.939 -> -0.073
    # (bump pokes 0.073 below the window edge = closed preload; was +0.2 play at 0.6)
    row(f"beam {i} closed: bump face at lip face - window lower edge", k["bump_z0"] + P["c"] - k["win_z0"], face.min.Z - bar.max.Z, 0.02)
    row(f"beam {i} bump crest y", k["y_tongue"] + P["snap_h"], bump.max.Y)

print("--- mid-insertion: lid lifted 1.0 ---")
inter = b & (Pos(0, 0, 1.0) * l)
bb = inter.bounding_box()
row("overlap y depth at the bumps", k["interference"], bb.max.Y - bb.min.Y)
xs_ok = all(any(abs(s.center().X - xc) < P["snap_l"] / 2 + 0.01 for xc in k["xs"]) for s in inter.solids())
row("overlap only at the 4 bumps (1 = yes)", 1.0, 1.0 if xs_ok and len(inter.solids()) == 4 else 0.0)

print("--- swing ---")
latch_band, first_other, latch_max = [], None, 0.0
angles = [i * 0.1 for i in range(0, 21)] + list(range(4, 181, 4)) + list(range(184, 206, 1))
for a in angles:
    x = b & rotated(l, a)
    v = vol(x)
    if v < 1e-4:
        continue
    near_bumps = all(any(abs(s.center().X - xc) < P["snap_l"] / 2 + 0.5 for xc in k["xs"]) and s.center().Y > k["y_tongue"] - 0.1
                     for s in x.solids())
    if near_bumps and a < 5:
        latch_band.append(a)
        latch_max = max(latch_max, v)
    elif first_other is None:
        first_other = a
row("latch overlap starts (deg, 0.1 steps; 0.0 = preloaded closed)", 0.0 if _d > 0 else 0.11, min(latch_band) if latch_band else None, 0.1)
row("latch overlap ends (deg, 0.1 steps)", 1.24, max(latch_band) if latch_band else None, 0.1)
row("first other contact (deg, 1 deg steps past 184)", 199.0, first_other, 2.0)
hy = P["hinge_y"]
desk = None
for a10 in range(1800, 2000):
    a = math.radians(a10 / 10)
    y_rel, z_rel = D - hy, P["plate"] + P["rim_h"]
    if y_rel * math.sin(a) + z_rel * math.cos(a) < -(P["T"] - P["plate"] - P["rim_h"]):
        desk = a10 / 10
        break
row("lid face edge reaches the desk (deg, analytic)", 191.0, desk, 1.5)

print("--- envelope / slot ---")
pair = (b + l).bounding_box()
row("x min", 0.0, pair.min.X); row("x max", L, pair.max.X)
row("z min", -(P["T"] - P["plate"] - P["rim_h"]), pair.min.Z); row("z max", P["plate"] + P["rim_h"], pair.max.Z)
row("y max", D, pair.max.Y)
behind = probe(b + l, -1, -10, -30, L + 1, -1e-3, 10)
row("below spine: x min", 27.144, behind.min.X); row("below spine: x max", 165.256, behind.max.X)
row("below spine: y min (budget 5.5)", -5.5, behind.min.Y)
row("grip: base y max at z -4", D - P["grip_d"], probe(b, P["grip_x"] - 2, 100, -4.1, P["grip_x"] + 2, D + 1, -3.9).max.Y)

print("--- latch estimates (NOT checks: E and mu are not measured) ---")
f = forces(P)
print(f"  beam k {f['k_beam']:.2f} N/mm, deflect {f['F_deflect']:.2f} N/beam at 0.4, open ~{f['open_total']:.1f} N, "
      f"close ~{f['close_total']:.1f} N (4 beams), strain {100 * f['strain']:.2f} %")
print("ALL OK" if not bad else f"MISMATCH in: {bad}")
sys.exit(1 if bad else 0)
