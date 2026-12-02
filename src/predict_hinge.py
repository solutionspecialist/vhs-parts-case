"""H0 predictions from 2-D (y, z) section areas times x lengths. shapely only: NO build123d import, so the
numbers do not come from the model they check (same idea as predict.py in S4). The arithmetic is also written out
by hand in test_hinge.py's docstring.

Section (y, z) shapes, all from params.py (axis at (hinge_y, hinge_z) = (-1.5, 0), r 4.0, pocket r 4.5, lid_h 3.65):
  K   knuckle: disc r knuckle_r cut flat at z = lid_h                      area 49.4947
  G   gusset: polygon (0,-7.157) (-4.328,-2.828) (-1.5,0) (0,0)           area 17.6103 (the 0.5 reach into the wall adds nothing: it lies in W)
  W   spine wall block y [0, 3.8], z [-10, 0]
  F   foot y [3.8, 15], z [-10, -8.35]
  PL  lid plate y [0, 15], z [2.0, 3.65];  RIM  lid spine rim y [0, 3.8], z [0, 2.0]
"""
import math

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

QS = 256            # quarter segments per circle: area error ~ 1e-5 relative


def teardrop_area(d):
    """r^2 (1 + 3 pi / 4): circle plus the 45 deg tip (same closed form as features.teardrop_area)."""
    r = d / 2
    return r * r * (1 + 3 * math.pi / 4)


def sections(P, hinge):
    hy, hz, kr, pr = P["hinge_y"], P["hinge_z"], P["knuckle_r"], hinge["pocket_r"]
    LH, SW = P["plate"] + P["rim_h"], P["spine_wall"]
    wall_h, depth = P["cp_wall_h"], P["cp_depth"]
    circ = lambda r: Point(hy, hz).buffer(r, quad_segs=QS)
    K = circ(kr).intersection(box(-20, -20, 20, LH))
    s = kr / math.sqrt(2)
    G = Polygon([(0, hy + hz - kr * math.sqrt(2)), (hy - s, hz - s), (hy, hz), (0, 0)])
    W = box(0, -wall_h, SW, 0)
    F = box(SW, -wall_h, depth, -wall_h + P["floor"])
    PL, RIM = box(0, P["rim_h"], depth, LH), box(0, 0, SW, P["rim_h"])
    C = circ(pr)
    out = {"K": K, "G": G, "W": W, "F": F, "PL": PL, "RIM": RIM}
    out["Bk"] = unary_union([W, F, K, G])                     # base section at a knuckle
    out["Bp"] = unary_union([W.difference(C), F])             # base section at a lid knuckle (pocket)
    out["Bw"] = unary_union([W, F])                           # base, no hinge feature
    out["Lw"] = unary_union([PL, RIM])                        # lid, no hinge feature
    out["Lp"] = out["Lw"].difference(C)                       # lid notch at a base knuckle
    out["Lk"] = unary_union([out["Lw"], K])                   # lid at its knuckle
    return out


def coupon_predictions(P, hinge):
    """Stage-1 (sharp) volumes and print-frame bboxes of the three coupon parts. Engraving is NOT included in
    the tab: the caller subtracts the text solids' volume (as _tooling/coupon.py does)."""
    S = sections(P, hinge)
    t_c, t_p = teardrop_area(P["pin_clear"]), teardrop_area(P["pin_press"])   # lid free hole, base press holes
    g = P["kn_gap"]
    kh, kl = P["kn_head"], P["kn_lid"]
    kb = hinge["kn_blind"]
    depth_p = P["kn_press"]
    tail, head_room = P["cp_tail"], P["cp_head_room"]
    if head_room != 0.0:
        raise ValueError("coupon_predictions assumes cp_head_room = 0: the block starts at the head knuckle's outer face")
    # x lengths along the base coupon, from the head knuckle's outer face
    base_v = (kh * S["Bk"].area - kh * t_p                       # head knuckle, press hole through it
              + (2 * g + kl) * S["Bp"].area                      # pocket around the lid knuckle
              + kb * S["Bk"].area - depth_p * t_p                # blind knuckle, press hole 9.0 deep
              + tail * S["Bw"].area)                             # plain block tail
    lid_v = ((kh + g) * S["Lp"].area + kl * S["Lk"].area - kl * t_c
             + (g + kb + g) * S["Lp"].area + (tail - g) * S["Lw"].area)
    depth, wall_h, LH = P["cp_depth"], P["cp_wall_h"], P["plate"] + P["rim_h"]
    length = kh + 2 * g + kl + kb + tail
    ymin = P["hinge_y"] - P["knuckle_r"]
    zbot = P["hinge_z"] - P["knuckle_r"]
    base_bb = (length, depth - ymin, wall_h + LH)
    lid_bb = (length, depth - ymin, LH - zbot)
    # pilot block (rev 2): kb long (x), W wide (y), h tall (z), n parallel blind teardrop holes, depth kn_press
    n, pitch, margin, h = len(P["tab_holes"]), P["tab_pitch"], P["tab_margin"], P["tab_h"]
    W = (n - 1) * pitch + 2 * margin
    tab_v = kb * W * h - depth_p * sum(teardrop_area(d) for d in P["tab_holes"])
    tab_bb = (kb, W, h)
    return {"S": S, "base": dict(volume=base_v, bbox=base_bb), "lid": dict(volume=lid_v, bbox=lid_bb),
            "tab": dict(volume=tab_v, bbox=tab_bb), "length": length}


def first_contact(base_sec, lid_sec, hinge_yz, step=1.0, max_deg=240.0):
    """Smallest opening angle (deg, lid front rotating up about the axis) at which the two (y, z) sections overlap,
    and the largest overlap area for 0..180 deg."""
    first, worst, a = None, 0.0, 0.0
    while a <= max_deg + 1e-9:
        v = base_sec.intersection(affinity.rotate(lid_sec, a, origin=hinge_yz)).area
        if a <= 180 and v > worst:
            worst = v
        if v > 1e-6 and first is None:
            first = a
        a += step
    return first, worst


def sweep_predictions(P, hinge, step=1.0):
    """Pairs of (base, lid) sections that face each other along the coupon's x axis, with their first contact."""
    S = sections(P, hinge)
    pairs = {"head knuckle (Bk|Lp)": (S["Bk"], S["Lp"]), "pocket gaps (Bp|Lp)": (S["Bp"], S["Lp"]),
             "lid knuckle (Bp|Lk)": (S["Bp"], S["Lk"]), "blind knuckle (Bk|Lp)": (S["Bk"], S["Lp"]),
             "no hinge feature (Bw|Lw)": (S["Bw"], S["Lw"])}
    hyz = (P["hinge_y"], P["hinge_z"])
    return {k: first_contact(b, l, hyz, step) for k, (b, l) in pairs.items()}
