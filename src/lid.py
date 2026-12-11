"""Lid: plate plus perimeter rim hanging down to z = 0. Assembly frame, z from 0 up to lid_h.

Scaffold
  Purpose   P, layout, grooves -> lid solid, same footprint as the base; closed pair = L x D x T
  Interface lid(P, layout=None, grooves=None, fillets=True) -> build123d Part, assembly frame.
            groove_list(P, layout) -> list[layout.Groove] (interior frame): the one definition of the groove rects
            (hinge converted to the interior frame, divider_depth the real base_h - floor).
            rib_footprint(P, layout, grooves) -> shapely geometry, assembly frame: the rib footprint (no CAD).
  State     none (pure function)
  Flow      outer prism (z 0 .. lid_h) -> chamfer outer face perimeter -> subtract cavity (z 0 .. rim_h)
            -> + groove ribs (_groove_ribs).
  Ribs      (S3) per groove, two ribs of thickness rib_t hugging the long sides OUTSIDE the groove rect, over the
            groove's full length. 2-D first: union of all ribs minus the union of ALL groove rects (so no rib
            blocks a groove at a crossing or T-join), clipped to the lid cavity. A rib end that lies on the lid
            cavity boundary (a housing wall) is extended 0.1 into the rim (one body). Prism z 0 .. rim_h + 0.1
            (the 0.1 sinks into the plate). Rib ends at the spine side now reach 0.1 into the 3.8 spine rim too
            (D8 decided 2026-11-29: lid spine rim = spine_wall 3.8, same as the base).
  Hinge     (H1b) hinge=True: + hinge.lid_knuckles, - lid_pockets - the lid pin hole for P["pin"] (hinge.pin_cutters), all zones.
  Lip       (D6, lip=True) outer band lip_t (1.2) of the front and both end rims, hanging from z = 0 down to -lip_h
            (-3.0); ends from y = lip_y0 (3.0) to the front. Inner face c (0.2) off the base tongue; inner front corners
            r = corner_r - lip_t = 1.8 (concentric). Its bottom sits c above the base step (the lid seats on the tongue).
  Windows   (N, lip=True) per beam centre: a window through the front lip, snap_l + 2 win_cx wide, from win_z0 (0.2
            below the closed snap bump) up to z = 0. Its lower edge is the catch. In print (lid face down) the bar
            below the window (0.86 tall) is a bridge of 8.6.
  Failure   ValueError if wall leaves no cavity
  Fillets   same footprint radii as the base; 0.4 chamfer on the plate's outer-face perimeter
            (the lid prints outer face down, so that is its bed edge). Groove mouth: the rib's bottom edges
            (z = 0) that face a groove get a 0.4 x 45 deg lead-in chamfer. Rib outer edges and rib ends stay
            sharp: nothing mates there (rib tips are free ends, top of the print).
            Lip: 0.4 x 45 deg lead-in on its inner bottom edge (front and ends), so it finds the tongue.
  Sharp     lip outer bottom edge (the fingernail edge at the grip; also the visible parting line); window edges
            (the lower edge is the catch face, the rest clearance); lip end faces at y = lip_y0.
            rim bottom at z = 0 (parting face: datum/stop against the base); plate-rim inside joint
            (rim is only rim_h = 2.0 tall: a fillet of 1-1.25 x wall would swallow most of it, and
            the groove floor is this plate underside).
"""
from build123d import BuildPart, BuildSketch, Mode, Plane, Polygon, Pos, chamfer, extrude
from shapely.geometry import box as sbox
from shapely.ops import unary_union

import layout as _layout
from base import footprint_prism
from params import P as _P, base_h as _base_h, interior_origin as _origin, lid_h as _lid_h, to_assembly as _to_asm

RIB_OVERLAP = 0.1      # rib end reach into the lid rim, and rib top reach into the plate
EPS = 0.01
CH_MOUTH = 0.4


def groove_list(P, layout):
    """Groove rects (interior frame) for every divider. Empty when there is no layout or no divider."""
    if layout is None or not layout.dividers:
        return []
    oy = _origin(P)[1]
    return _layout.grooves(layout, P["hinge_y"] - oy, P["hinge_z"], P["engaged"], P["groove_depth"], P["c"],
                           divider_depth=_base_h(P) - P["floor"])


def _ribs_and_grooves(P, layout, grooves):
    """(rib rectangles, groove rectangles) in the assembly frame. Ribs already extended into the rim."""
    t, w = P["rib_t"], P["wall"]
    cav = (w, P["spine_wall"], P["L"] - w, P["D"] - w)   # lid cavity (assembly frame), = base interior (D8 = 3.8)
    runs = {d.path: d.runs for d in layout.dividers}
    ribs, grs = [], []
    for g in grooves:
        x0, y0, x1, y1 = _to_asm(P, g.rect)
        grs.append((x0, y0, x1, y1))
        if runs[g.path] == "x":      # groove runs along x: ribs on its y sides
            cand = [(x0, y0 - t, x1, y0), (x0, y1, x1, y1 + t)]
        else:                        # runs along y: ribs on its x sides
            cand = [(x0 - t, y0, x0, y1), (x1, y0, x1 + t, y1)]
        for rx0, ry0, rx1, ry1 in cand:
            if abs(rx0 - cav[0]) < EPS: rx0 -= RIB_OVERLAP
            if abs(rx1 - cav[2]) < EPS: rx1 += RIB_OVERLAP
            if abs(ry0 - cav[1]) < EPS: ry0 -= RIB_OVERLAP
            if abs(ry1 - cav[3]) < EPS: ry1 += RIB_OVERLAP
            ribs.append((rx0, ry0, rx1, ry1))
    return ribs, grs, cav


def rib_footprint(P, layout, grooves):
    """Rib footprint (shapely, assembly frame) clipped to the lid cavity. The 0.1 into the rim is NOT included:
    this is the area that adds volume."""
    if not grooves:
        return unary_union([])
    ribs, grs, cav = _ribs_and_grooves(P, layout, grooves)
    foot = unary_union([sbox(*r) for r in ribs]).difference(unary_union([sbox(*g) for g in grs]))
    return foot.intersection(sbox(*cav))


def _groove_ribs(P, layout, grooves, fillets):
    if not grooves:
        return None
    ribs, grs, cav = _ribs_and_grooves(P, layout, grooves)
    ext = sbox(cav[0] - RIB_OVERLAP, cav[1] - RIB_OVERLAP, cav[2] + RIB_OVERLAP, cav[3] + RIB_OVERLAP)
    gu = unary_union([sbox(*g) for g in grs])
    foot = unary_union([sbox(*r) for r in ribs]).difference(gu).intersection(ext)
    polys = list(foot.geoms) if hasattr(foot, "geoms") else [foot]
    h = P["rim_h"] + RIB_OVERLAP
    out = None
    for poly in polys:
        if poly.area < 1e-6:
            continue
        with BuildPart() as bp:
            with BuildSketch(Plane.XY):
                Polygon(*list(poly.exterior.coords)[:-1], align=None)
                for hole in poly.interiors:   # ribs that fully enclose a pocket leave a hole; without this it fills solid
                    Polygon(*list(hole.coords)[:-1], align=None, mode=Mode.SUBTRACT)
            extrude(amount=h)
        solid = bp.part
        if fillets:   # lead-in on the bottom edges that face a groove
            mids = []
            cs = list(poly.exterior.coords)
            for (ax, ay), (bx, by) in zip(cs[:-1], cs[1:]):
                from shapely.geometry import LineString
                seg = LineString([(ax, ay), (bx, by)])
                if seg.length > 1e-6 and seg.distance(gu.boundary) < 1e-6 and seg.intersection(gu.boundary).length > 0.999 * seg.length:
                    mids.append(((ax + bx) / 2, (ay + by) / 2))
            edges = [e for e in solid.edges() if abs(e.center().Z) < 1e-6
                     and any(abs(e.center().X - mx) < 1e-4 and abs(e.center().Y - my) < 1e-4 for mx, my in mids)]
            if edges:
                solid = chamfer(edges, CH_MOUTH)
        out = solid if out is None else out + solid
    return out


def _lip(P, fillets):
    """The lid lip ring (front + ends), with the lead-in chamfer when fillets."""
    from build123d import Box, Pos as _Pos
    from base import _box
    L, D, t, h = P["L"], P["D"], P["lip_t"], P["lip_h"]
    outer = footprint_prism(L, D, P["corner_r"], 0, 0, -h, h, fillets)
    inner = footprint_prism(L - 2 * t, D - t + 5.0, max(P["corner_r"] - t, 0.0), t, -5.0, -h - 1.0, h + 2.0, fillets)
    ring = (outer - inner) & _box(-1.0, P["lip_y0"], -h - 1.0, L + 1.0, D + 1.0, 1.0)
    if fillets and P["lead_in"] > 0:
        def inner_edge(e):
            c = e.center()
            return abs(c.Z + h) < 1e-6 and min(c.X, L - c.X, D - c.Y) > 1.0
        edges = [e for e in ring.edges() if inner_edge(e)]
        ring = chamfer(edges, P["lead_in"])
    return ring


def _windows(P):
    from base import _box
    from params import latch as _latch
    k = _latch(P)
    hw = P["snap_l"] / 2 + P["win_cx"]
    return [_box(xc - hw, k["y_lip"] - 0.1, k["win_z0"], xc + hw, P["D"] + 0.1, 0.0) for xc in k["xs"]]


def lid(P=_P, layout=None, grooves=None, fillets=True, hinge=False, lip=False):
    L, D, wall, rim_h = P["L"], P["D"], P["wall"], P["rim_h"]
    h = _lid_h(P)
    if L <= 2 * wall or D <= P["spine_wall"] + wall:
        raise ValueError("lid: wall leaves no cavity")
    r_out = P["corner_r"]
    r_in = max(r_out - wall, 0.0)

    body = footprint_prism(L, D, r_out, 0, 0, 0, h, fillets)
    if fillets:   # outer-face perimeter chamfer
        top = body.faces().sort_by(lambda f: f.center().Z)[-1]
        body = chamfer(top.edges(), P["chamfer"])
    sw = P["spine_wall"]
    cavity = footprint_prism(L - 2 * wall, D - sw - wall, r_in, wall, sw, 0, rim_h, fillets)
    part = body - cavity
    ribs = _groove_ribs(P, layout, grooves, fillets)
    if ribs is not None:
        part = part + ribs
    if lip:
        part = part + _lip(P, fillets)
        for w in _windows(P):
            part = part - w
    if hinge:
        import hinge as H
        part = part + H.lid_knuckles(P, fillets=fillets)
        part = part - H.lid_pockets(P) - H.pin_cutters(P)[1]
    return part
