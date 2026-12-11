"""Filament-pin test block: python src/build_pin_coupon.py -> stl/pin_coupon_block.stl + images/pin_coupon_block.png

Scaffold
  Purpose   P (params.py fp_* block) -> one printable block that settles the filament hinge pin (roadmap item 1):
            which hole turns freely on the pin (-> lid knuckle), which is snug but slides (-> base knuckles), and
            whether a melted head fills a countersink flush and leaves the pin turning.
  Interface pin_block(P, fillets=True) -> (Part, [label cutters])   print orientation, on z = 0
            predict(P) -> dict(bbox, volume)   stage-1 prediction, hand-derived (teardrop formula + shapely slices
                                               for the countersinks); the caller subtracts the label cutters
            main() runs check() twice (stage 1 sharp + strict, stage 2 chamfered + 3 %) and exports stage 2.
  State     none (pure functions of P)
  Flow      box  x = kn_lid (the real lid-knuckle bearing length), y = 8 pitch + 2 margin, z = fp_h
            -> [stage 2: chamfer bed edges 0.4, top edges 0.5]
            -> per hole: teardrop through hole along x at (y_i, fp_h / 2), tip +z (prints like the real knuckle holes)
                         + 45 deg countersink cone at x = 0 and at x = length (diameter fp_csk_d at the face)
            -> engrave the size on the top face over each hole, text running along x.
  Failure   check() not PASS -> exit 1; the stage-2 STL is only written by a passing check.
  Fillets   bed face perimeter 0.4 chamfer, top face perimeter 0.5 chamfer (rule 5), taken on the plain box before
            the holes. Countersink rims stay sharp: they are the feature under test.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import (Align, Axis, Box, BuildPart, BuildSketch, Cone, FontStyle, Locations, Plane, Pos, Rot, Text,
                       chamfer, extrude)
from shapely.geometry import Point, Polygon as SPoly
from check import check
from features import teardrop_hole

from params import P

STL = HERE.parent / "stl"
IMG = HERE.parent / "images"
OUT = HERE.parent / "build"
FONT = dict(font="DejaVu Sans", font_style=FontStyle.BOLD)
CSK_OVERCUT = 0.5      # the cone cutter starts this far outside the face (radius grows 1:1), so the rim is exact
HOLE_OVERCUT = 1.0     # the hole cutter runs this far past each face


def dims(P=P):
    n = len(P["fp_holes"])
    L = P["kn_lid"]                                     # DERIVED: same bearing length as the real lid knuckle
    W = (n - 1) * P["fp_pitch"] + 2 * P["fp_margin"]
    ys = [P["fp_margin"] + i * P["fp_pitch"] for i in range(n)]
    return L, W, P["fp_h"], ys


def _csk(x_face, inward, y, z, P):
    """45 deg countersink cutter at the face x = x_face, opening outward, apex inward (inward = +1 or -1)."""
    r0 = P["fp_csk_d"] / 2 + CSK_OVERCUT
    cone = Cone(bottom_radius=r0, top_radius=0.0, height=r0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Cone axis is +Z with its base at z = 0: turn it so the axis points along +x (or -x), base just outside the face
    rot = Rot(Y=90) if inward > 0 else Rot(Y=-90)
    return Pos(x_face - inward * CSK_OVERCUT, y, z) * rot * cone


def _label(txt, x, y, z_top, size, depth):
    with BuildPart() as t:
        with BuildSketch(Plane.XY.offset(z_top)):
            with Locations((x, y)):
                Text(txt, font_size=size, **FONT)
        extrude(amount=-depth)
    return t.part


def pin_block(P=P, fillets=True):
    L, W, h, ys = dims(P)
    with BuildPart() as bp:
        Box(L, W, h, align=(Align.MIN, Align.MIN, Align.MIN))
    part = bp.part
    if fillets:
        part = chamfer(part.faces().sort_by(Axis.Z)[0].edges(), P["chamfer"])
        part = chamfer(part.faces().sort_by(Axis.Z)[-1].edges(), 0.5)
    zc = h / 2
    for y, d in zip(ys, P["fp_holes"]):
        part = part - teardrop_hole("X", y, zc, d, -HOLE_OVERCUT, L + HOLE_OVERCUT)
        part = part - _csk(0.0, +1, y, zc, P)
        part = part - _csk(L, -1, y, zc, P)
    cutters = [_label(f"{d:.2f}", L / 2, y, h, P["fp_label_size"], P["engrave"]) for y, d in zip(ys, P["fp_holes"])]
    for c_ in cutters:
        part = part - c_
    return part, cutters


def _teardrop_poly(r, n=720):
    k = r / math.sqrt(2)
    circle = Point(0, 0).buffer(r, quad_segs=n // 4)
    return circle.union(SPoly([(-k, k), (k, k), (0, r * math.sqrt(2))]))


def predict(P=P, steps=600):
    """Stage-1 (sharp) volume before engraving: box - teardrop through holes - countersink extras.
    Teardrop section is exact (r^2 (1 + 3 pi / 4)). The countersink extra is integrated over depth t from the face:
    section(t) = circle(R - t) U teardrop, extra(t) = area(section) - area(teardrop), Simpson's rule, both faces."""
    L, W, h, ys = dims(P)
    R = P["fp_csk_d"] / 2
    vol = L * W * h
    for d in P["fp_holes"]:
        r = d / 2
        vol -= r * r * (1 + 3 * math.pi / 4) * L
        td = _teardrop_poly(r)
        a_td = td.area
        t_end = R - r                     # the cone radius falls below the hole radius here: no extra beyond
        if t_end <= 0:
            continue
        m = steps if steps % 2 == 0 else steps + 1
        hstep = t_end / m

        def extra(t):
            rc = R - t
            if rc <= r:
                return 0.0
            return Point(0, 0).buffer(rc, quad_segs=180).union(td).area - a_td

        s = extra(0) + extra(t_end) + sum((4 if i % 2 else 2) * extra(i * hstep) for i in range(1, m))
        vol -= 2 * s * hstep / 3         # two faces
    return dict(bbox=(L, W, h), volume=vol)


def face_voids(part, P=P, t=0.1):
    """Countersink check, both faces: solid volume in a slab t thick at each end face vs the prediction
    slab - sum over holes of area(circle(R - t/2) U teardrop) * t (midpoint rule; the section shrinks 1:1 with depth).
    Missing countersinks on one face move this by ~18 %, far outside the 2 % tolerance."""
    L, W, h, ys = dims(P)
    R = P["fp_csk_d"] / 2
    void = sum(Point(0, 0).buffer(R - t / 2, quad_segs=180).union(_teardrop_poly(d / 2)).area * t for d in P["fp_holes"])
    expected = t * W * h - void
    rows, ok = [], True
    for name, x0 in (("x = 0 face", 0.0), ("x = L face", L - t)):
        with BuildPart() as s:
            Pos(x0, 0, 0) * Box(t, W, h, align=(Align.MIN, Align.MIN, Align.MIN))
        got = (part & s.part).volume
        good = abs(got - expected) <= 0.02 * expected
        ok &= good
        rows.append(f"  countersinks, {name}: expected solid {expected:.2f} mm3, measured {got:.2f}  {'OK' if good else 'MISMATCH'}")
    return ok, rows


def main():
    pred = predict()
    L, W, h, ys = dims()
    print(f"prediction: bbox {L:.1f} x {W:.1f} x {h:.1f}, volume before engraving {pred['volume']:.1f} mm3")
    OUT.mkdir(exist_ok=True); STL.mkdir(exist_ok=True)
    ok = True
    for stage, fil, tol, out_dir in (("stage1", False, None, OUT), ("stage2", True, 0.03, STL)):
        part, labels = pin_block(P, fil)
        p = dict(bbox=pred["bbox"], volume=pred["volume"] - sum(c.volume for c in labels), bodies=1)
        if tol:
            p["volume_tol"] = tol
        nm = "pin_coupon_block" if stage == "stage2" else "pin_coupon_block_stage1"
        rep = check(part, p, name=nm, out_dir=out_dir, thin_ignore_z=(h - P["engrave"] - 0.05, h + 0.05),
                    preview=(stage == "stage2"))
        ok &= rep["status"] == "PASS"
        if stage == "stage1":
            fok, rows = face_voids(part)
            print("\n".join(rows))
            ok &= fok
    print("pin coupon OK" if ok else "pin coupon: FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
