"""Hinge features (task H, A3' + 2 x 30 dowel pin). Assembly frame: x along the spine, y spine -> front,
z up, z = 0 at the parting plane. The hinge axis runs along x at (y, z) = (hinge_y, hinge_z) = (-1.5, 0).

Scaffold
  Purpose   P -> solids to UNION into the base / lid, and cutters to SUBTRACT from them, for every hinge zone.
            Nothing here builds a shell; base() / lid() (H1b) and build_coupon.py (H0) call these.
  Interface base_knuckles(P, zones=None, fillets=True) -> Part   solid (union)
            base_gussets(P, zones=None, fillets=True)  -> Part   solid (union)
            lid_knuckles(P, zones=None, fillets=True)  -> Part   solid (union)
            base_pockets(P, zones=None)                -> Part   cutter (subtract from the base)
            lid_pockets(P, zones=None)                 -> Part   cutter (subtract from the lid)
            pin_holes_base(P, zones=None)              -> Part   cutter (press hole through the head knuckle + blind press hole)
            pin_holes_lid(P, zones=None)               -> Part   cutter (free-turning hole through the lid knuckle)
            segments(P, zone) -> dict of x intervals (see below)
            zones = list of indices into params.hinge(P)["zones"] (None = all). Every function returns one Part
            (all requested zones fused), in the assembly frame.
  State     none (pure functions of P)
  Flow      per zone, x intervals from the head end:  head knuckle [0, kn_head] (base) | gap kn_gap |
            lid knuckle (kn_lid) | gap kn_gap | blind knuckle (kn_blind, base). "Head end" is zone["head_x"]:
            lo (+x direction) for the zone nearer x = 0, hi (-x direction) for the other.
            knuckle = cylinder r knuckle_r about the axis, cut flat at z = lid_h (the lid outer face plane).
            gusset  = (y, z) polygon between the spine face and the 45 deg line tangent to the knuckle at 225 deg
                      (y + z = hinge_y - knuckle_r*sqrt2), over a base knuckle's x range, reaching 0.5 into the wall.
            pocket  = cylinder r pocket_r (= knuckle_r + knuckle_relief) over the OTHER part's knuckle x range +- kn_gap.
            holes   = teardrop_hole axis X: press holes in the base, free hole in the lid; base tip +z; lid tip -z (the lid prints face down; mirrored about z = hinge_z).
  Failure   ValueError on a zone index out of range.
  Fillets   (rule 5; `fillets=False` builds the sharp stage-1 geometry for the strict volume check)
            base knuckle: outer end face 0.3 chamfer (the face the pin sits flush with / the free end); the long
              edges of the up-facing flat 0.5 chamfer (print: up-facing top edge).
            base gusset: 0.5 chamfer on the 45 deg face's edge at the OUTER end.
            lid knuckle: the flat lies in the lid's bed face: 0.4 chamfer on its exposed (-y) long edge. The +y long
              edge merges into the lid plate (a chamfer would leave a groove).
            Stay sharp: gap end faces of every knuckle (axial datum, 0.2 clearance); pocket edges (clearance, and
              the notch edge at the lid face is a 36 deg wedge: a chamfer would remove it); x-end edges of the lid
              knuckle flat (they bound the gap faces).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import (Axis, Box, BuildPart, BuildSketch, Cylinder, Part, Plane, Polygon, Pos, Rot, chamfer,
                       extrude, mirror)
from features import teardrop_hole
from params import P as _P, hinge as _hinge, lid_h as _lid_h

SQ2 = math.sqrt(2.0)
GUSSET_INTO_WALL = 0.5     # gusset polygon reaches this far into the spine wall so the union is one body
HOLE_OVERCUT = 0.1         # lid-hole cutter extends this far past the lid knuckle faces (into the pocket void)
HEAD_OVERCUT = 1.0         # the head knuckle's press-hole cutter extends this far past its outer face (pin insertion side)
PILOT_OVERCUT = 0.5        # pilot cutter starts this far inside the pocket void in front of the blind knuckle's open face
CH_END, CH_GUSSET, CH_FLAT, CH_BED = 0.3, 0.5, 0.5, 0.4   # chamfers, see Fillets above


def _zone_list(P, zones):
    Z = _hinge(P)["zones"]
    idx = range(len(Z)) if zones is None else zones
    out = []
    for i in idx:
        if not 0 <= i < len(Z):
            raise ValueError(f"hinge zone index {i} out of range 0..{len(Z) - 1}")
        out.append(Z[i])
    return out


def segments(P, zone):
    """x intervals (sorted lo < hi) of one zone, from params. Keys: dir (+1: head at lo, -1: head at hi),
    head / lid / blind (the three knuckles), pocket_base (in the base, around the lid knuckle),
    pocket_lid_head / pocket_lid_blind (in the lid, around the two base knuckles)."""
    g, d = P["kn_gap"], (1 if zone["head_x"] == zone["lo"] else -1)
    kb = P["kn_press"] + P["kn_end"]
    a = {"head": (0.0, P["kn_head"]),
         "lid": (P["kn_head"] + g, P["kn_head"] + g + P["kn_lid"]),
         "blind": (P["kn_head"] + 2 * g + P["kn_lid"], P["kn_head"] + 2 * g + P["kn_lid"] + kb)}

    def at(span):    # offsets from the head end -> absolute x interval
        x0, x1 = zone["head_x"] + d * span[0], zone["head_x"] + d * span[1]
        return (min(x0, x1), max(x0, x1))

    seg = {k: at(v) for k, v in a.items()}
    pad = lambda iv: (iv[0] - g, iv[1] + g)
    seg["pocket_base"] = pad(seg["lid"])
    seg["pocket_lid_head"] = pad(seg["head"])
    seg["pocket_lid_blind"] = pad(seg["blind"])
    seg["dir"] = d
    seg["inner_blind"] = zone["head_x"] + d * a["blind"][0]     # the blind knuckle's open face (x)
    seg["outer_blind"] = zone["head_x"] + d * a["blind"][1]     # its closed outer end (x)
    return seg


def _fuse(parts):
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


def _cyl_x(P, r, x0, x1):
    return Pos((x0 + x1) / 2, P["hinge_y"], P["hinge_z"]) * (Rot(Y=90) * Cylinder(r, x1 - x0))


def _flat_knuckle(P, x0, x1):
    """Cylinder r knuckle_r about the axis over x0..x1, cut flat at z = lid_h."""
    clip = Pos((x0 + x1) / 2, P["hinge_y"], _lid_h(P) - 10.0) * Box(x1 - x0 + 2.0, 20.0, 20.0)   # z up to lid_h
    return _cyl_x(P, P["knuckle_r"], x0, x1) & clip


def _flat_long_edges(P, solid):
    return [e for e in solid.edges().filter_by(Axis.X) if abs(e.center().Z - _lid_h(P)) < 1e-6]


def _end_face_edges(solid, x_out):
    faces = [f for f in solid.faces().filter_by(Axis.X)]
    f = min(faces, key=lambda f: abs(f.center().X - x_out))
    return f.edges()


def _base_knuckle(P, x0, x1, x_out, fillets):
    k = _flat_knuckle(P, x0, x1)
    if fillets:
        k = chamfer(_flat_long_edges(P, k), CH_FLAT)
        k = chamfer(_end_face_edges(k, x_out), CH_END)
    return k


def base_knuckles(P=_P, zones=None, fillets=True):
    """Head and blind knuckles of the base, flat at lid_h. The outer end (head: at head_x; blind: its closed end)
    gets the 0.3 chamfer; the faces toward the lid knuckle stay sharp."""
    out = []
    for z in _zone_list(P, zones):
        s = segments(P, z)
        out.append(_base_knuckle(P, *s["head"], z["head_x"], fillets))
        out.append(_base_knuckle(P, *s["blind"], s["outer_blind"], fillets))
    return _fuse(out)


def _gusset_prism(P, x0, x1, x_out, fillets):
    hy, hz, r = P["hinge_y"], P["hinge_z"], P["knuckle_r"]
    t = r / SQ2
    pts = [(GUSSET_INTO_WALL, hy - r * SQ2), (0.0, hy - r * SQ2),     # (y, z): wall at the 45 deg line's foot
           (hy - t, hz - t), (hy, hz), (GUSSET_INTO_WALL, hz)]
    with BuildPart() as bp:
        with BuildSketch(Plane.YZ.offset(x0)):
            Polygon(*pts, align=None)
        extrude(amount=x1 - x0)
    g = bp.part
    if fillets:     # 0.5 chamfer on the outer-end edge of the 45 deg face (outer-end face edge with y + z = hinge_y - r*sqrt2)
        line = hy - r * SQ2 + hz
        f = min([f for f in g.faces().filter_by(Axis.X)], key=lambda f: abs(f.center().X - x_out))
        edge = [e for e in f.edges() if abs(e.center().Y + e.center().Z - line) < 1e-6
                and e.length > r]    # the sloped edge (the other edges on the line's y + z are not longer than r)
        g = chamfer(edge, CH_GUSSET)
    return g


def base_gussets(P=_P, zones=None, fillets=True):
    """45 deg gussets under both base knuckles of each zone (print without support; join the spine wall)."""
    out = []
    for z in _zone_list(P, zones):
        s = segments(P, z)
        out.append(_gusset_prism(P, *s["head"], z["head_x"], fillets))
        out.append(_gusset_prism(P, *s["blind"], s["outer_blind"], fillets))
    return _fuse(out)


def lid_knuckles(P=_P, zones=None, fillets=True):
    """The lid knuckle of each zone, flat at lid_h. It joins the lid through the lid's back edge (y 0 .. knuckle_r + hinge_y)."""
    out = []
    for z in _zone_list(P, zones):
        k = _flat_knuckle(P, *segments(P, z)["lid"])
        if fillets:     # 0.4 chamfer on the flat's -y long edge only (the +y edge merges into the lid plate)
            edges = [e for e in _flat_long_edges(P, k) if e.center().Y < P["hinge_y"]]
            k = chamfer(edges, CH_BED)
        out.append(k)
    return _fuse(out)


def base_pockets(P=_P, zones=None):
    """r pocket_r cutters in the base over each lid knuckle's x range +- kn_gap (cuts the spine wall to
    y = hinge_y + pocket_r = 3.0, down to z = -pocket_r)."""
    r = _hinge(P)["pocket_r"]
    return _fuse([_cyl_x(P, r, *segments(P, z)["pocket_base"]) for z in _zone_list(P, zones)])


def lid_pockets(P=_P, zones=None):
    """r pocket_r cutters in the lid over each base knuckle's x range +- kn_gap (a notch through the lid's back edge)."""
    r = _hinge(P)["pocket_r"]
    out = []
    for z in _zone_list(P, zones):
        s = segments(P, z)
        out += [_cyl_x(P, r, *s["pocket_lid_head"]), _cyl_x(P, r, *s["pocket_lid_blind"])]
    return _fuse(out)


def pin_holes_base(P=_P, zones=None):
    """Head knuckle: press teardrop pin_press through its full length, extended HEAD_OVERCUT past the outer face
    (the pin goes in there and sits flush). Blind knuckle: press teardrop pin_press from its open face, depth kn_press
    (the pin bottoms there), leaving kn_end closed. Tip toward +z."""
    out = []
    for z in _zone_list(P, zones):
        s = segments(P, z)
        d = s["dir"]
        h0, h1 = s["head"]
        out_end = (h0 - HEAD_OVERCUT) if d > 0 else (h1 + HEAD_OVERCUT)
        in_end = (h1 + HOLE_OVERCUT) if d > 0 else (h0 - HOLE_OVERCUT)
        out.append(teardrop_hole("X", P["hinge_y"], P["hinge_z"], P["pin_press"], out_end, in_end))
        xi = s["inner_blind"]
        out.append(teardrop_hole("X", P["hinge_y"], P["hinge_z"], P["pin_press"],
                                 xi - d * PILOT_OVERCUT, xi + d * P["kn_press"]))
    return _fuse(out)


CSK_OVERCUT = 0.5   # filament-pin countersink cutter starts this far outside the face (45 deg: radius grows 1:1)


def _csk_cutter(P, x_face, inward):
    """45 deg countersink, diameter fp_csk_d at the knuckle's outer face x_face, apex inward (inward = +1: toward +x).
    Clipped to y <= 0 (the spine face plane): the axis is 1.5 outside the spine, so a 3.6 cone reaches 0.3 past it,
    and the spine wall continues beyond both knuckle ends on the real case; unclipped it would nick that wall."""
    r0 = P["fp_csk_d"] / 2 + CSK_OVERCUT
    from build123d import Align, Cone
    cone = Cone(bottom_radius=r0, top_radius=0.0, height=r0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cone = Pos(x_face - inward * CSK_OVERCUT, P["hinge_y"], P["hinge_z"]) * ((Rot(Y=90) if inward > 0 else Rot(Y=-90)) * cone)
    half = Pos(x_face, -25.0, 0.0) * Box(20.0, 50.0, 50.0)        # y in [-50, 0], x +-10 around the face
    return cone & half


def pin_holes_base_fp(P=_P, zones=None):
    """Filament pin (PLA, countersunk melted head at both ends): teardrop fp_base_hole THROUGH the head knuckle and
    through the far (formerly blind) knuckle over its full length kn_blind, each extended HEAD_OVERCUT past the outer
    face, plus a countersink in both outer faces. Tip toward +z (the base prints floor down)."""
    out = []
    for z in _zone_list(P, zones):
        s = segments(P, z)
        d = s["dir"]
        h0, h1 = s["head"]
        b0, b1 = s["blind"]
        head_out = h0 if d > 0 else h1
        far_out = s["outer_blind"]
        out.append(teardrop_hole("X", P["hinge_y"], P["hinge_z"], P["fp_base_hole"],
                                 head_out - d * HEAD_OVERCUT, (h1 if d > 0 else h0) + d * HOLE_OVERCUT))
        out.append(teardrop_hole("X", P["hinge_y"], P["hinge_z"], P["fp_base_hole"],
                                 s["inner_blind"] - d * PILOT_OVERCUT, far_out + d * HEAD_OVERCUT))
        out.append(_csk_cutter(P, head_out, d))
        out.append(_csk_cutter(P, far_out, -d))
    return _fuse(out)


def pin_holes_lid_fp(P=_P, zones=None):
    """Free-turning teardrop fp_lid_hole through each lid knuckle, tip toward -z (the lid prints outer face down)."""
    out = []
    for z in _zone_list(P, zones):
        x0, x1 = segments(P, z)["lid"]
        c = teardrop_hole("X", P["hinge_y"], P["hinge_z"], P["fp_lid_hole"], x0 - HOLE_OVERCUT, x1 + HOLE_OVERCUT)
        out.append(mirror(c, about=Plane.XY.offset(P["hinge_z"])))
    return _fuse(out)


def pin_holes_lid(P=_P, zones=None):
    """Free-turning teardrop pin_clear through each lid knuckle, tip toward -z (the lid prints outer face down)."""
    out = []
    for z in _zone_list(P, zones):
        x0, x1 = segments(P, z)["lid"]
        c = teardrop_hole("X", P["hinge_y"], P["hinge_z"], P["pin_clear"], x0 - HOLE_OVERCUT, x1 + HOLE_OVERCUT)
        out.append(mirror(c, about=Plane.XY.offset(P["hinge_z"])))
    return _fuse(out)


def pin_cutters(P=_P, zones=None):
    """(base cutter, lid cutter) for the pin type P["pin"]: "filament" -> pin_holes_base_fp / pin_holes_lid_fp,
    "steel" -> pin_holes_base / pin_holes_lid. ValueError on anything else."""
    if P["pin"] == "filament":
        return pin_holes_base_fp(P, zones), pin_holes_lid_fp(P, zones)
    if P["pin"] == "steel":
        return pin_holes_base(P, zones), pin_holes_lid(P, zones)
    raise ValueError(f"unknown pin type {P['pin']!r}: use 'filament' or 'steel'")
