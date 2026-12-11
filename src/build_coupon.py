"""H0 hinge coupon: python vhs-parts-case/build_coupon.py  -> stl/hinge_coupon_{base,lid,pinholes}.stl (pinholes = plain block, parallel holes) + images/hinge_coupon.png

Scaffold
  Purpose   P (params.py hinge block) -> three printable parts: a base coupon and a lid coupon that are ONE hinge
            zone (zone 0) cut from the spine, plus a pin-hole test block (plain prism, six parallel blind holes 1.9 .. 2.4).
            The user prints them and settles the knuckle fit and the pin hole sizes (TASKS.md H0, "Hand the user").
  Interface coupon_base(P, fillets=True) -> Part   assembly frame, closed pose with the lid coupon
            coupon_lid(P, fillets=True)  -> Part   assembly frame
            coupon_tab(P, fillets=True)  -> (Part, [label cutters])   its own frame (spine face y = 0, z = 0 at the wall top)
            to_print_base / to_print_lid / to_print_tab(part) -> print orientation, on z = 0
            main() runs check() on each part (stage 1 sharp + strict, stage 2 filleted + 3 %) and exports.
  State     none
  Flow      base: spine-wall block + foot (one extruded profile) - base_pockets + base_knuckles + base_gussets
                  - pin_holes_base.   lid: plate + spine rim profile - lid_pockets + lid_knuckles - pin_holes_lid.
            pinholes: prism - six parallel teardrop holes (1.9 .. 2.4) - labels engraved on the top face.
  Failure   check() not PASS -> exit 1, nothing from that stage is kept as final.
  Dimensions  everything from params.py. x range of the coupons: zone 0 head knuckle's outer face (x = lo, head_room 0,
            see params.py cp_head_room) .. zone end + cp_tail. Base prints floor down (block bottom z = -cp_wall_h on
            the bed); lid prints outer face down; tab like the base.
  Fillets   base/lid blocks: 0.4 chamfer on the bed-face perimeter, taken on the plain extruded block before the cuts
            (lid: the three outer edges; its y = 0 back edge is a knuckle / notch edge). Hinge feature chamfers:
            hinge.py. The pin-hole block: bed 0.4, top 0.5.
  Sharp     the parting-plane top of the wall block (z = 0: datum), pocket edges, knuckle gap faces (hinge.py).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import (Align, Box, Axis, BuildPart, BuildSketch, Locations, Plane, Polygon, Pos, Rot, Text, FontStyle, chamfer,
                       extrude)
from check import check
from features import teardrop_hole

import hinge as H
from params import P, hinge as hinge_p, lid_h as lid_h_p
from predict_hinge import coupon_predictions

STL = HERE.parent / "stl"
IMG = HERE.parent / "images"
OUT = HERE.parent / "build"
FONT = dict(font="DejaVu Sans", font_style=FontStyle.BOLD)


def _prism(pts, x0, x1):
    """Polygon in (y, z) extruded along x from x0 to x1."""
    with BuildPart() as bp:
        with BuildSketch(Plane.YZ.offset(x0)):
            Polygon(*pts, align=None)
        extrude(amount=x1 - x0)
    return bp.part


def _bed_chamfer(part, face_edges, c):
    return chamfer(face_edges, c)


def _zone0(P):
    z = hinge_p(P)["zones"][0]
    s = H.segments(P, z)
    assert s["dir"] > 0, "coupon assumes zone 0 has its head at the low-x end"
    return z, s


def coupon_base(P=P, fillets=True, holes=None):
    z, s = _zone0(P)
    x0, x1 = z["lo"] - P["cp_head_room"], z["hi"] + P["cp_tail"]
    wh, dep, sw = P["cp_wall_h"], P["cp_depth"], P["spine_wall"]
    prof = [(0, -wh), (dep, -wh), (dep, -wh + P["floor"]), (sw, -wh + P["floor"]), (sw, 0), (0, 0)]
    block = _prism(prof, x0, x1)
    if fillets:
        block = chamfer(block.faces().sort_by(Axis.Z)[0].edges(), P["chamfer"])
    part = block - H.base_pockets(P, [0])
    part = part + H.base_knuckles(P, [0], fillets) + H.base_gussets(P, [0], fillets)
    return part - (holes or H.pin_holes_base)(P, [0])


def coupon_lid(P=P, fillets=True, holes=None):
    z, s = _zone0(P)
    x0, x1 = z["lo"] - P["cp_head_room"], z["hi"] + P["cp_tail"]
    LH, dep, sw = lid_h_p(P), P["cp_depth"], P["spine_wall"]
    prof = [(0, 0), (sw, 0), (sw, P["rim_h"]), (dep, P["rim_h"]), (dep, LH), (0, LH)]
    block = _prism(prof, x0, x1)
    if fillets:     # bed face = the z = lid_h face; chamfer its three outer edges, not the y = 0 back edge
        top = block.faces().sort_by(Axis.Z)[-1]
        block = chamfer([e for e in top.edges() if abs(e.center().Y) > 1e-6], P["chamfer"])
    part = block - H.lid_pockets(P, [0])
    part = part + H.lid_knuckles(P, [0], fillets)
    return part - (holes or H.pin_holes_lid)(P, [0])


def _label(txt, x, y, z_top, size, depth):
    with BuildPart() as t:
        with BuildSketch(Plane.XY.offset(z_top)):
            with Locations((x, y)):
                Text(txt, font_size=size, **FONT)
        extrude(amount=-depth)
    return t.part


def coupon_tab(P=P, fillets=True):
    """Pin-hole test block (rev 3): a plain rectangular prism, x = blind knuckle length, with the six holes parallel and side
    by side in y (axes along x, centred at z = h/2, open at x = 0). Same blind depth (kn_press) / closed end as the real knuckle: 1.9 / 2.0 / 2.1 press fit, 2.2 / 2.3 / 2.4 free turning.
    Returns (part, label cutters)."""
    kb = hinge_p(P)["kn_blind"]
    depth = P["kn_press"]
    n, pitch, margin, h = len(P["tab_holes"]), P["tab_pitch"], P["tab_margin"], P["tab_h"]
    W = (n - 1) * pitch + 2 * margin
    with BuildPart() as bp:
        Box(kb, W, h, align=(Align.MIN, Align.MIN, Align.MIN))
    part = bp.part
    if fillets:     # bed face 0.4, up-facing top edges 0.5 (rule 5), taken before the holes and labels
        part = chamfer(part.faces().sort_by(Axis.Z)[0].edges(), P["chamfer"])
        part = chamfer(part.faces().sort_by(Axis.Z)[-1].edges(), 0.5)
    ys = [margin + i * pitch for i in range(n)]
    for y, d in zip(ys, P["tab_holes"]):
        part = part - teardrop_hole("X", y, h / 2, d, -H.PILOT_OVERCUT, depth)
    cutters = [_label(f"{d:g}", kb / 2, y, h, P["tab_label_size"], P["engrave"]) for y, d in zip(ys, P["tab_holes"])]
    for c_ in cutters:
        part = part - c_
    return part, cutters


def to_print_base(part, P=P):
    return Pos(0, 0, P["cp_wall_h"]) * part


def to_print_lid(part, P=P):
    return Pos(0, P["cp_depth"], lid_h_p(P)) * Rot(X=180) * part


def to_print_tab(part, P=P):
    return part      # already on z = 0, holes horizontal, tips toward +z


def predictions(P=P):
    """Stage-1 predictions from predict_hinge.py (shapely sections). The tab's engraving is subtracted by the caller."""
    return coupon_predictions(P, hinge_p(P))


def _preview(parts, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import trimesh
    from build123d import export_stl
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(15, 5))
    for i, (title, part, color) in enumerate(parts):
        p = OUT / f"_prev_{i}.stl"
        export_stl(part, str(p), tolerance=0.02, angular_tolerance=0.2)
        m = trimesh.load(str(p), force="mesh")
        ax = fig.add_subplot(1, len(parts), i + 1, projection="3d")
        tri = m.triangles
        n = m.face_normals
        shade = np.clip(0.35 + 0.65 * np.abs(n @ np.array([0.4, -0.5, 0.75]) / np.linalg.norm([0.4, -0.5, 0.75])), 0, 1)
        col = np.array(matplotlib.colors.to_rgb(color))[None, :] * shade[:, None]
        ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolors="none"))
        lo, hi = m.bounds
        c, r = (lo + hi) / 2, (hi - lo).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=28, azim=-55); ax.set_title(title, fontsize=10); ax.set_axis_off()
    IMG.mkdir(exist_ok=True)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def main():
    pred = predictions()
    OUT.mkdir(exist_ok=True); STL.mkdir(exist_ok=True)
    ok = True
    final = {}
    for stage, fil, tol, out_dir in (("stage1", False, None, OUT), ("stage2", True, 0.03, STL)):
        base, lid = coupon_base(P, fil), coupon_lid(P, fil)
        tab, labels = coupon_tab(P, fil)
        tab_vol = pred["tab"]["volume"] - sum(c.volume for c in labels)
        jobs = (("base", to_print_base(base), pred["base"]["volume"], pred["base"]["bbox"], None),
                ("lid", to_print_lid(lid), pred["lid"]["volume"], pred["lid"]["bbox"], None),
                ("pinholes", to_print_tab(tab), tab_vol, pred["tab"]["bbox"],
                 (P["tab_h"] - P["engrave"] - 0.05, P["tab_h"] + 0.05)))
        for name, part, vol, bb, ign in jobs:
            p = dict(bbox=bb, volume=vol, bodies=1)
            if tol:
                p["volume_tol"] = tol
            nm = f"hinge_coupon_{name}" if stage == "stage2" else f"hinge_coupon_{name}_{stage}"
            rep = check(part, p, name=nm, out_dir=out_dir, thin_ignore_z=ign, preview=(stage == "stage2"))
            ok &= rep["status"] == "PASS"
        if stage == "stage2":
            final = {"base": to_print_base(base), "lid": to_print_lid(lid), "tab": to_print_tab(tab)}
    _preview([("base coupon (print orientation)", final["base"], "#3b6ea8"),
              ("lid coupon (print orientation)", final["lid"], "#c0793a"),
              ("pin-hole block 1.9 .. 2.4", final["tab"], "#4a9a6a")], IMG / "hinge_coupon.png")
    print("coupons OK" if ok else "coupons: FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
