"""Stage-1 (sharp) predictions for the complete case (hinge + rabbet lip + latch), layout `empty`.
shapely + math only: NO build123d import, so the numbers do not come from the model they check.

Arithmetic (P values, 2026-11-30; printed by `python predict_case.py`):
  base
    shell   L D base_h - W H (base_h - floor)          W, H = interior (wall 2.4, spine 3.8): 187.6 x 97.5
    hinge   per zone: + A(K u G - Wsec) (kn_head + kn_blind)      K knuckle disc r4 cut flat at z = lid_h
                      - A(C n Wsec) (kn_lid + 2 kn_gap)           C pocket disc r4.5; Wsec spine wall y[0,3.8] z[-base_h,0]
                      - A_td(pin_press) (kn_head + kn_press)      steel: teardrop, fully inside knuckle + gusset
                      - A_td(fp_base_hole) (kn_head + kn_blind) - 2 csk_extra   filament (pin = "filament", default):
                                                                  through both knuckles + countersink at each outer face
    rabbet  - [L (D - y0) - (L - 2 b)(D - b - y0)] (lip_h + c)   b = lip_t + c = 1.4, y0 = lip_y0 - c = 2.8 (rectangles: sharp)
    slits   - n beam_l tongue_t slit_h
    bumps   + n snap_l A_bump      A_bump = snap_h (snap_crest + (lo_z + up_z) / 2)   (the 0.05 embed adds nothing)
    grip    - grip_w grip_d grip_h  (below the step: solid wall)
  lid
    shell   L D plate + (L D - W H) rim_h                (D8: lid cavity = base interior)
    lip     + [L (D - lip_y0) - (L - 2 t)(D - t - lip_y0)] lip_h      t = lip_t
    windows - n (snap_l + 2 win_cx) lip_t (-win_z0)    win_z0 = bump_z0 + c lo_z / snap_h - win_cz = -1.939
    hinge   per zone: + A(K - Lsec) kn_lid - A(C n Lsec)(kn_head + kn_blind + 4 kn_gap) - A_td(pin_clear | fp_lid_hole) kn_lid
            Lsec = plate y[0,D] z[rim_h, lid_h] u spine rim y[0, spine_wall] z[0, rim_h]
  bbox (print frame): base L x (D + protrude) x (base_h + lid_h): the base knuckles reach z = lid_h;
                      lid  L x (D + protrude) x (lid_h + knuckle_r): the lid knuckle hangs to z = -knuckle_r (below the lip).
"""
import math

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

QS = 256


def teardrop_area(d):
    r = d / 2
    return r * r * (1 + 3 * math.pi / 4)


def _sections(P):
    hy, hz, kr = P["hinge_y"], P["hinge_z"], P["knuckle_r"]
    pr = kr + P["knuckle_relief"]
    bh, LH = P["T"] - P["plate"] - P["rim_h"], P["plate"] + P["rim_h"]
    circ = lambda r: Point(hy, hz).buffer(r, quad_segs=QS)
    K = circ(kr).intersection(box(-20, -40, 20, LH))
    s = kr / math.sqrt(2)
    G = Polygon([(0, hy + hz - kr * math.sqrt(2)), (hy - s, hz - s), (hy, hz), (0, 0)])
    W = box(0, -bh, P["spine_wall"], 0)
    Lsec = unary_union([box(0, P["rim_h"], P["D"], LH), box(0, 0, P["spine_wall"], P["rim_h"])])
    return dict(K=K, G=G, W=W, C=circ(pr), Lsec=Lsec)


def predict_case(P):
    import params
    k, h = params.latch(P), params.hinge(P)
    L, D = P["L"], P["D"]
    bh, LH = params.base_h(P), params.lid_h(P)
    W, H = params.interior(P)
    S = _sections(P)
    nz, n = len(h["zones"]), len(k["xs"])
    g = P["kn_gap"]
    r = {}
    # base
    r["b_shell"] = L * D * bh - W * H * (bh - P["floor"])
    r["b_knuckles"] = nz * unary_union([S["K"], S["G"]]).difference(S["W"]).area * (P["kn_head"] + h["kn_blind"])
    r["b_pockets"] = -nz * S["C"].intersection(S["W"]).area * (P["kn_lid"] + 2 * g)
    if P["pin"] == "filament":   # through both base knuckles (kn_head + kn_blind) + a clipped countersink at each outer face
        from predict_hinge import csk_extra
        r["b_holes"] = -nz * (teardrop_area(P["fp_base_hole"]) * (P["kn_head"] + h["kn_blind"])
                              + 2 * csk_extra(P, P["fp_base_hole"]))
    else:                        # steel: press through the head knuckle + blind press depth in the far knuckle
        r["b_holes"] = -nz * teardrop_area(P["pin_press"]) * (P["kn_head"] + P["kn_press"])
    b, y0 = P["lip_t"] + P["c"], P["lip_y0"] - P["c"]
    r["b_rabbet"] = -(L * (D - y0) - (L - 2 * b) * (D - b - y0)) * (-k["step_z"])
    r["b_slits"] = -n * P["beam_l"] * k["tongue_t"] * P["slit_h"]
    a_bump = P["snap_h"] * (P["snap_crest"] + (k["lo_z"] + k["up_z"]) / 2)
    r["b_bumps"] = n * P["snap_l"] * a_bump
    r["b_grip"] = -P["grip_w"] * P["grip_d"] * P["grip_h"]
    # lid
    t = P["lip_t"]
    r["l_shell"] = L * D * P["plate"] + (L * D - W * H) * P["rim_h"]
    r["l_lip"] = (L * (D - P["lip_y0"]) - (L - 2 * t) * (D - t - P["lip_y0"])) * P["lip_h"]
    r["l_windows"] = -n * (P["snap_l"] + 2 * P["win_cx"]) * t * (-k["win_z0"])
    r["l_knuckle"] = nz * S["K"].difference(S["Lsec"]).area * P["kn_lid"]
    r["l_pockets"] = -nz * S["C"].intersection(S["Lsec"]).area * (P["kn_head"] + h["kn_blind"] + 4 * g)
    r["l_hole"] = -nz * teardrop_area(P["fp_lid_hole"] if P["pin"] == "filament" else P["pin_clear"]) * P["kn_lid"]
    base = sum(v for kk, v in r.items() if kk.startswith("b_"))
    lid = sum(v for kk, v in r.items() if kk.startswith("l_"))
    pr = h["protrude"]
    return dict(terms=r, a_bump=a_bump,
                base=dict(volume=base, bbox=(L, D + pr, bh + LH)),
                lid=dict(volume=lid, bbox=(L, D + pr, LH + P["knuckle_r"])))


def predict_divided(P, layout, grooves):
    """predict_case + dividers and lid ribs, on the v1 shell (stage 1, sharp). shapely + math only.
    Added terms (interior frame, rectangles from solve() after R8):
      dividers  + A_div (base_h - floor + engaged) - n_wall_ends c t engaged
                A_div = union of the divider rects; wall end = a divider end on a housing wall; a free (R8) end touches
                nothing and is not trimmed. The 0.1 reach into a wall adds nothing (it is inside the wall).
      ribs      + A_rib rim_h     rib footprint: 1.2 wide strips outside each groove rect, minus all groove rects,
                clipped to the lid cavity (= base interior)
    """
    import params
    from predict import rib_area
    base_pred = predict_case(P)
    W, H = params.interior(P)
    bh, top, c = params.base_h(P), P["engaged"], P["c"]
    divs = layout.dividers if layout is not None else []
    dv = 0.0
    if divs:
        dv = unary_union([box(*d.rect) for d in divs]).area * (bh - P["floor"] + top)
        for d in divs:
            x0, y0, x1, y1 = d.rect
            if d.runs == "y":
                ends = (y0 < 0.01 and not d.free[0]) + (abs(y1 - H) < 0.01 and not d.free[1])
                thick = x1 - x0
            else:
                ends = (x0 < 0.01 and not d.free[0]) + (abs(x1 - W) < 0.01 and not d.free[1])
                thick = y1 - y0
            dv -= ends * c * thick * top
    rv = rib_area(P, layout, grooves) * P["rim_h"]
    out = dict(base_pred)
    out["terms"] = dict(base_pred["terms"], b_dividers=dv, l_ribs=rv)
    out["base"] = dict(base_pred["base"], volume=base_pred["base"]["volume"] + dv)
    out["lid"] = dict(base_pred["lid"], volume=base_pred["lid"]["volume"] + rv)
    return out


def forces(P):
    """Latch force ESTIMATES (not geometry checks): beam fixed both ends, centre load. E and mu are not measured."""
    import params
    k = params.latch(P)
    b, t, Lb, i = k["beam_hz"], k["tongue_t"], P["beam_l"], k["interference"]
    I = b * t ** 3 / 12
    kb = 192 * P["E_petg"] * I / Lb ** 3
    F = kb * i
    fac = lambda a: (P["mu"] + math.tan(math.radians(a))) / (1 - P["mu"] * math.tan(math.radians(a)))
    n = len(k["xs"])
    return dict(k_beam=kb, F_deflect=F, open_total=n * F * fac(P["ramp_open"]),
                close_total=n * F * fac(P["ramp_close"]), strain=12 * i * t / Lb ** 2)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from params import P
    p = predict_case(P)
    for kk, v in p["terms"].items():
        print(f"  {kk:11s} {v:12.3f}")
    print(f"A_bump {p['a_bump']:.4f}")
    print("base", round(p["base"]["volume"], 3), p["base"]["bbox"])
    print("lid ", round(p["lid"]["volume"], 3), p["lid"]["bbox"])
    print({kk: round(v, 3) for kk, v in forces(P).items()})
