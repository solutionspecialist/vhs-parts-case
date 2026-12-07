"""Filament-pin hinge coupon (roadmap Track A, round 2): python src/build_pin_hinge_coupon.py
-> stl/pin_hinge_coupon_{base,lid}.stl

Scaffold
  Purpose   The H0 hinge coupon (one hinge zone, build_coupon.py) with the filament-pin holes: fp_base_hole THROUGH both
            base knuckles with a countersink in each outer face, fp_lid_hole through the lid knuckle. The user assembles
            it with a ~35 mm PLA pin, melts both heads, and cycle-tests it.
  Interface reuses build_coupon.coupon_base / coupon_lid (holes=...) and to_print_*; predictions from
            predict_hinge.coupon_predictions_fp (shapely only, no build123d).
  State     none
  Flow      stage 1 (sharp, strict volume) and stage 2 (chamfered, 3 %) for base and lid, then functional checks on the
            sharp assembly-frame parts: countersink present at both base faces, spine wall past the far face un-nicked,
            a 1.70 pin (thickest measured filament) clear of base and lid along the axis in the closed pose.
  Failure   any check not PASS / OK -> exit 1.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import Align, Box, Cylinder, Pos, Rot
from shapely.geometry import Point, box
from check import check

import build_coupon as BC
import hinge as H
from params import P, hinge as hinge_p
from predict_hinge import QS, _teardrop_poly, coupon_predictions_fp, sections

STL = HERE.parent / "stl"
OUT = HERE.parent / "build"
SLAB = 0.1


def _slab(x0, t=SLAB):
    return Pos(x0, -30, -30) * Box(t, 60, 60, align=(Align.MIN, Align.MIN, Align.MIN))


def functional(base, lid):
    """Expected values from shapely sections; measured from the B-rep. Returns (ok, rows)."""
    hg = hinge_p(P)
    S = sections(P, hg)
    z = hg["zones"][0]
    s = H.segments(P, z)
    assert s["dir"] > 0
    head_face, far_face = s["head"][0], s["outer_blind"]
    hy, hz, R = P["hinge_y"], P["hinge_z"], P["fp_csk_d"] / 2
    td = _teardrop_poly(hy, hz, P["fp_base_hole"] / 2)
    void = Point(hy, hz).buffer(R - SLAB / 2, quad_segs=QS).intersection(box(-50, -50, 0, 50)).union(td).area
    rows, ok = [], True

    def row(name, exp, got, tol):
        nonlocal ok
        good = abs(got - exp) <= tol
        ok &= good
        rows.append(f"  {name}: expected {exp:.3f}, measured {got:.3f}  {'OK' if good else 'MISMATCH'}")

    exp_face = SLAB * (S["Bk"].area - void)
    row("base solid in 0.1 slab at the head face (countersink cut)", exp_face, (base & _slab(head_face)).volume, 0.02 * exp_face)
    row("base solid in 0.1 slab at the far face (countersink cut)", exp_face, (base & _slab(far_face - SLAB)).volume, 0.02 * exp_face)
    exp_tail = SLAB * S["Bw"].area
    row("spine wall in 0.1 slab just past the far face (no nick)", exp_tail, (base & _slab(far_face)).volume, 0.002 * exp_tail)
    pin = Pos((head_face + far_face) / 2, hy, hz) * (Rot(Y=90) * Cylinder(0.85, far_face - head_face))
    for nm, part in (("base", base), ("lid", lid)):
        inter = part & pin
        row(f"1.70 pin along the axis overlapping the {nm} (mm3)", 0.0, inter.volume if inter is not None else 0.0, 1e-3)
    # control, so the pin test cannot pass vacuously: a 2.0 rod (> the 1.85 base hole) must hit both base knuckles.
    # Expected overlap = (circle r1.0 - teardrop r0.925 section) x (head + far knuckle length), less the countersunk ends.
    rod = Pos((head_face + far_face) / 2, hy, hz) * (Rot(Y=90) * Cylinder(1.0, far_face - head_face))
    ring = Point(hy, hz).buffer(1.0, quad_segs=QS).difference(td).area
    # the countersink clears the rod's ring wherever its radius R - t >= 1.0, i.e. the first R - 1.0 of each end
    exp_rod = ring * (P["kn_head"] + hg["kn_blind"] - 2 * (R - 1.0))
    got_rod = (base & rod).volume
    row("control: 2.0 rod overlapping the base (mm3)", exp_rod, got_rod, 0.02 * exp_rod)
    return ok, rows


def main():
    pred = coupon_predictions_fp(P, hinge_p(P))
    for k in ("base", "lid"):
        bb = pred[k]["bbox"]
        print(f"prediction {k}: bbox {bb[0]:.2f} x {bb[1]:.2f} x {bb[2]:.2f}, volume {pred[k]['volume']:.1f} mm3")
    print(f"prediction: pin length between the outer faces {pred['pin_len']:.1f} mm (+ ~1.5 mm melt each end)")
    OUT.mkdir(exist_ok=True); STL.mkdir(exist_ok=True)
    ok = True
    for stage, fil, tol, out_dir in (("stage1", False, None, OUT), ("stage2", True, 0.03, STL)):
        base = BC.coupon_base(P, fil, holes=H.pin_holes_base_fp)
        lid = BC.coupon_lid(P, fil, holes=H.pin_holes_lid_fp)
        for name, part in (("base", BC.to_print_base(base)), ("lid", BC.to_print_lid(lid))):
            p = dict(bbox=pred[name]["bbox"], volume=pred[name]["volume"], bodies=1)
            if tol:
                p["volume_tol"] = tol
            nm = f"pin_hinge_coupon_{name}" + ("" if stage == "stage2" else "_stage1")
            rep = check(part, p, name=nm, out_dir=out_dir, preview=False)
            ok &= rep["status"] == "PASS"
        if stage == "stage1":
            fok, rows = functional(base, lid)
            print("\n".join(rows))
            ok &= fok
    print("pin hinge coupon OK" if ok else "pin hinge coupon: FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
