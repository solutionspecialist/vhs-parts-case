"""Stage-1 (sharp, strict) predictions for base and lid from 2-D footprints. shapely + layout.py only:
no build123d, so a prediction never comes from the model it checks.

Scaffold
  Purpose   P, layout (, grooves) -> {"volume", "bbox"} in the print frame, fillets off
  Interface predict_base(P, layout, grip=True) / predict_lid(P, layout, grooves) -> dict(volume, bbox)
  Rules     base = L D base_h - W H (base_h - floor)                         shell, W H = interior
                 + A_div (base_h - floor + engaged)                          divider footprint union, full height
                 - n_wall_ends c div_t engaged                               wall ends stop c short above z = 0
                 - grip_w grip_d grip_h                                      S6a recess (grip=True)
            lid  = L D plate + (L D - W H) rim_h        shell
                 + A_rib rim_h                                               rib footprint, clipped to the lid cavity
            A_rib: 1.2 wide strips outside each groove rect, minus the union of all groove rects.
  Failure   none (inputs come from solve()/grooves())
"""
from shapely.geometry import box as sbox
from shapely.ops import unary_union

EPS = 0.01


def _base_h(P):
    return P["T"] - P["plate"] - P["rim_h"]


def _lid_h(P):
    return P["plate"] + P["rim_h"]


def _interior(P):
    return P["L"] - 2 * P["wall"], P["D"] - P["spine_wall"] - P["wall"]


def predict_base(P, layout, grip=True):
    W, H = _interior(P)
    bh, floor, top, c = _base_h(P), P["floor"], P["engaged"], P["c"]
    vol = P["L"] * P["D"] * bh - W * H * (bh - floor)
    divs = layout.dividers if layout is not None else []
    if divs:
        vol += unary_union([sbox(*d.rect) for d in divs]).area * (bh - floor + top)
        for d in divs:
            x0, y0, x1, y1 = d.rect
            if d.runs == "y":
                ends = (y0 < EPS) + (abs(y1 - H) < EPS)
                thick = x1 - x0
            else:
                ends = (x0 < EPS) + (abs(x1 - W) < EPS)
                thick = y1 - y0
            vol -= ends * c * thick * top
    if grip:
        vol -= P["grip_w"] * P["grip_d"] * P["grip_h"]
    return dict(volume=vol, bbox=(P["L"], P["D"], bh + (top if divs else 0.0)))


def rib_area(P, layout, grooves):
    """Rib footprint area (mm2). Interior frame; clipped to the lid cavity (= base interior since D8 = 3.8)."""
    if layout is None or not grooves:
        return 0.0
    W, H = _interior(P)
    t = P["rib_t"]
    runs = {d.path: d.runs for d in layout.dividers}
    ribs, grs = [], []
    for g in grooves:
        x0, y0, x1, y1 = g.rect
        grs.append(sbox(x0, y0, x1, y1))
        if runs[g.path] == "x":
            ribs += [sbox(x0, y0 - t, x1, y0), sbox(x0, y1, x1, y1 + t)]
        else:
            ribs += [sbox(x0 - t, y0, x0, y1), sbox(x1, y0, x1 + t, y1)]
    cav = sbox(0, 0, W, H)
    return unary_union(ribs).difference(unary_union(grs)).intersection(cav).area


def predict_lid(P, layout, grooves):
    L, D, w = P["L"], P["D"], P["wall"]
    Wi, Hi = _interior(P)   # D8: lid cavity = base interior
    shell = L * D * P["plate"] + (L * D - Wi * Hi) * P["rim_h"]
    return dict(volume=shell + rib_area(P, layout, grooves) * P["rim_h"], bbox=(L, D, _lid_h(P)))
