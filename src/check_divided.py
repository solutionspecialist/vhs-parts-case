"""Functional checks for every case (with or without dividers), on the SHARP (stage-1) parts. Called by build_case.py; run() returns True when
every row is OK. Expected values are derived by hand from P, before any run (P 2026-12-01: wall 2.4, spine 3.8, engaged 1.6,
rim_h 2.0, c 0.2, r8_gap 1.0):

  per divider (assembly frame, X0..X1 = interior x + wall, Y0..Y1 = interior y + spine_wall)
    top             divider max z = engaged = 1.6
    groove gap      lid plate underside (z = rim_h = 2.0) - divider top = groove_gap = 0.4
    side gaps       divider face -> rib face, both sides = c = 0.2
    spine end       (a divider that touches the spine) above z = 0 it starts c off the spine face: min y = spine_wall + c = 4.0
    front end       (a divider that reaches the front wall) free (R8): max y = Y1 (H - r8_gap + spine_wall); the solid in front
                    of it, up to the wall, is 0 mm3; not free: above z = 0 it stops c short of the wall: max y = D - wall - c
                    (a divider that ends on another divider is flush with it: no row, the volume prediction covers it)
  bump on beam    the bump's lowest point stays on the spring beam: bump_z0 >= -beam_hz (2.8). At snap_h 0.8 it is -2.49;
                  above snap_h ~0.915 it runs into the slit (the 2026-12-11 +0.3 failure). Rows run with no dividers too.
  latch           slit zone of each beam (the cut: x beam +-14, y 101.2..102.4, z -3.2..-2.8) holds 0.000 mm3 of solid:
                  no divider bridges the slit
  bodies          base 1, lid 1
  closed          base n lid = the latch preload alone: 4 snap_l 0.5 d^2, d = win_z0 - (bump_z0 + c) (0.085 at snap_h 0.7);
                  the ribs and dividers add nothing
  swing           lid about the hinge axis: overlap only at the 4 bumps up to latch_release_deg(P) (1.24 deg at the default
                  D; more for a shorter case: the lip corner sits closer to the axis), none then, first other contact
                  ~199 deg (the empty case's value; a divider or rib must not change it)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build123d import Box, Pos, Rot

from params import P, interior, interior_origin, latch, latch_release_deg


def run(lay, grooves, b, l):
    """b, l: sharp base and lid (assembly frame, closed). lay: the layout after R8. Returns True when all rows are OK."""
    bad = []

    def row(label, expected, measured, tol=0.01):
        ok = measured is not None and abs(expected - measured) <= tol
        if not ok:
            bad.append(label)
        m = "None" if measured is None else f"{measured:.3f}"
        print(f"{'OK      ' if ok else 'MISMATCH'} {label}: expected {expected:.3f} | measured {m}")

    def box(x0, y0, z0, x1, y1, z1):
        return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

    def probe(part, *a):
        hit = part & box(*a)
        return None if hit.volume < 1e-9 else hit.bounding_box()

    def vol(part, *a):
        return (part & box(*a)).volume

    ox, oy = interior_origin(P)
    k = latch(P)
    D, w, c = P["D"], P["wall"], P["c"]
    print("--- case: functional checks (sharp) ---")
    row("base bodies", 1, len(b.solids()), 0)
    row("lid bodies", 1, len(l.solids()), 0)
    row("bump bottom on the beam (>= -beam_hz)", 0.0, min(0.0, k["bump_z0"] + k["beam_hz"]), 1e-6)
    d_pre = k["win_z0"] - (k["bump_z0"] + c)
    row("closed: base n lid (latch preload only)", 4 * P["snap_l"] * 0.5 * d_pre ** 2 if d_pre > 0 else 0.0, (b & l).volume)
    for i, xc in enumerate(k["xs"]):
        row(f"beam {i} slit zone solid (mm3)", 0.0, vol(b, xc - P["beam_l"] / 2, k["y_tongue"] - k["tongue_t"] - 0.1, k["step_z"],
                                                          xc + P["beam_l"] / 2, k["y_tongue"] + 0.1, k["step_z"] + P["slit_h"]))
    for d in lay.dividers:
        x0, y0, x1, y1 = d.rect
        X0, Y0, X1, Y1 = x0 + ox, y0 + oy, x1 + ox, y1 + oy
        n = "divider " + ".".join(str(i) for i in d.path)
        if d.runs != "y":
            print(f"  {n}: runs along x; the geometry rows below are for y-running dividers only (swing row covers it)")
            continue
        ym = (Y0 + Y1) / 2
        top = probe(b, X0, ym - 5, -1, X1, ym + 5, 3).max.Z
        row(f"{n} top z", P["engaged"], top)
        xm = (X0 + X1) / 2
        plate = probe(l, xm - 0.3, ym - 5, 0, xm + 0.3, ym + 5, 3).min.Z
        row(f"{n} groove gap (plate underside - top)", P["groove_gap"], plate - top)
        left = probe(l, X0 - 1.5, ym - 5, 0.05, X0, ym + 5, 1.95)
        right = probe(l, X1, ym - 5, 0.05, X1 + 1.5, ym + 5, 1.95)
        row(f"{n} gap to left rib", c, None if left is None else X0 - left.max.X)
        row(f"{n} gap to right rib", c, None if right is None else right.min.X - X1)
        H = interior(P)[1]
        if y0 < 0.01:   # touches the spine wall. Probe from y = 3.0: the hinge knuckles reach y = 2.5 at the same x
            row(f"{n} spine end above z = 0 (min y)", oy + c, probe(b, X0, oy - 0.8, 0.05, X1, 20, 3).min.Y)
        if abs(y1 - H) < 0.01 and d.free[1]:
            row(f"{n} free front end (max y)", Y1, probe(b, X0, Y0 + 0.5, -20, X1, D - w - 0.01, 3).max.Y)   # interior only: the wall is solid
            row(f"{n} solid between its end and the front wall (mm3)", 0.0, vol(b, X0, Y1 + 0.01, -20, X1, D - w - 0.01, 3))
        elif abs(y1 - H) < 0.01:
            row(f"{n} front end above z = 0 (max y)", D - w - c, probe(b, X0, Y0 + 0.5, 0.05, X1, D - w - 0.01, 3).max.Y)
        # an end on another divider is flush with it: covered by the volume prediction and the one-body check

    print("--- swing (0 to 205 deg) ---")
    hy, hz = P["hinge_y"], P["hinge_z"]
    rel = latch_release_deg(P)
    fine = int(math.ceil((rel + 1.0) / 0.2))                 # 0.2 deg steps until 1 deg past the predicted release
    angles = [i * 0.2 for i in range(0, fine + 1)] + [a for a in range(4, 181, 4) if a > fine * 0.2] + list(range(184, 206, 1))
    latch_band, first_other = [], None
    for a in angles:
        x = b & (Pos(0, hy, hz) * Rot(X=a) * Pos(0, -hy, -hz) * l)
        v = x.volume
        if v < 1e-4:
            continue
        near = all(any(abs(s.center().X - xc) < P["snap_l"] / 2 + 0.5 for xc in k["xs"]) and s.center().Y > k["y_tongue"] - 0.1
                   for s in x.solids())
        if near and a < rel + 1.0:
            latch_band.append(a)
        elif first_other is None:
            first_other = a
    row("latch overlap ends (deg)", rel, max(latch_band) if latch_band else None, 0.3)
    row("first contact other than the latch (deg)", 199.0, first_other, 2.0)

    print("functional checks: ALL OK" if not bad else f"functional checks: MISMATCH in {bad}")
    return not bad
