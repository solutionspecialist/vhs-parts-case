"""Base: open-top tray. Assembly frame (x along spine, y spine->front, z up, z = 0 at parting plane).

Scaffold
  Purpose   P, layout -> tray solid, z from -base_h to 0, footprint (0,0)..(L,D)
  Interface base(P, layout, fillets=True) -> build123d Part, assembly frame. layout unused until S2.
  State     none (pure function)
  Flow      outer prism -> bed-edge chamfer -> subtract cavity (floor top .. z = 0)
  Dividers  _dividers(P, layout): box per layout.Divider from floor top to z = +engaged. Ends reach 0.1 into
            the neighbour: below z = 0 into a wall, any height into a parent divider. Above z = 0 a
            wall-end stops c (0.2) short of the interior face, clear of the lid rim.
  Scoops    _scoops(P, layout): per pocket side, strip solid (R x R box minus quarter cylinder) along the
            floor. Wall-wall pocket corners (rounded, r = corner_r - wall) get none: strips stop r_in short.
            Stage 1 (fillets=False) has no scoops.
  Spine     (H1a) the spine wall (y 0 .. spine_wall = 3.8) is thicker than the other three walls (wall 1.6). The
            interior frame's origin is interior_origin(P) = (wall, spine_wall); interior(P) = (L - 2 wall,
            D - spine_wall - wall). Inner vertical corners keep r = corner_r - wall = 1.4 at all four corners
            (concentric with the outer r 3 only on the three thin walls; against the 3.8 wall an inner r
            corner_r - spine_wall would be negative), outer r 3 unchanged.
  Grip      (S6a) _grip_recess(P, fillets): pocket grip_w x grip_d x grip_h in the front face below z = 0;
            lid rim overhangs it so a fingernail gets under the lid. base(..., grip=False) omits it.
  Hinge     (H1b) hinge=True: + hinge.base_knuckles + base_gussets, - base_pockets - the base pin holes for P["pin"]
            (hinge.pin_cutters: filament = through holes + countersinks, steel = press + blind), all zones.
  Rabbet    (D6, lip=True) the outer band (lip_t + c = 1.4) of the front and both end walls is cut down to
            step_z = -(lip_h + c) = -3.2, leaving the inner 1.0 tongue up to z = 0 (the lid seats on its top: datum).
            End walls from y = lip_y0 - c (2.8) to the front; the spine wall is untouched (the hinge locates that side).
  Latch     (N, lip=True) per beam centre x in latch()["xs"]: a horizontal slit (slit_h, beam_l long, through the
            tongue) at the step, so the tongue above it is a beam fixed at both ends that flexes in y (within layers);
            a snap bump on the beam's outer face, snap_l long at the beam centre: section (y, z) rises from the tongue
            top at z = 0 at ramp_close (30 deg from vertical) to the crest snap_h out, crest snap_crest, then back at
            ramp_open (45 deg) to bump_z0. It snaps into a window in the lid lip (lid.py).
  Failure   ValueError if wall/floor leave no cavity
  Fillets   outer vertical corners r = corner_r and inner corners r = corner_r - wall, in the 2-D
            footprint (concentric, so the wall stays 1.6 round the corner);
            0.4 chamfer on the bottom perimeter (bed face).
            Tongue front corners r = corner_r - (lip_t + c) = 1.6 (concentric with the outer r 3).
  Sharp     top rim at z = 0 (parting face: datum/stop against the lid); floor-wall inside joint
            (the S2 scoop strips cover walls as well as dividers). Tongue top outer edge (datum; the bump's closing
            ramp starts on it). Step outer edge at y = D (a chamfer would open a visible groove at the parting line).
            Slit edges (clearance). Snap bump x-ends (8 long, 0.6 tall: a chamfer would shorten the catch).
"""
from build123d import Align, Box, Cylinder, Pos, Rot, RectangleRounded, extrude, chamfer, fillet

from params import base_h as _base_h, interior_origin as _origin, latch as _latch

_MIN = (Align.MIN, Align.MIN, Align.MIN)


def footprint_prism(w, d, r, x0, y0, z0, h, fillets):
    """Prism over a w x d rectangle with lower-left corner (x0, y0), vertical corner radius r."""
    if fillets and r > 1e-6:
        face = RectangleRounded(w, d, r)
        return Pos(x0 + w / 2, y0 + d / 2, z0) * extrude(face, amount=h)
    return Pos(x0, y0, z0) * Box(w, d, h, align=_MIN)


EPS = 0.01
OVERLAP = 0.1       # divider / strip end reach into the neighbour so the union is one body
EMBED = 0.05        # strip sinks this far into the wall or floor it sits on


def _box(x0, y0, z0, x1, y1, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=_MIN)


def _floor_top(P):
    return -_base_h(P) + P["floor"]


def _dividers(P, layout):
    """Divider solids in the assembly frame (interior coords + interior_origin)."""
    if layout is None:
        return []
    ox, oy = _origin(P)
    zf, top, o, c = _floor_top(P), P["engaged"], OVERLAP, P["c"]
    W, H = layout.W, layout.H
    out = []
    for d in layout.dividers:
        x0, y0, x1, y1 = d.rect
        X0, Y0, X1, Y1 = x0 + ox, y0 + oy, x1 + ox, y1 + oy
        out.append(_box(X0, Y0, zf, X1, Y1, 0))                  # below the parting plane: full length
        # above it: a wall end stops c short of the interior face, i.e. of the lid rim (the lid has no
        # registration lip yet, so a flush end would catch the rim on any sideways shift)
        if d.runs == "y":
            out.append(_box(X0, Y0 + (c if y0 < EPS else 0), 0, X1, Y1 - (c if abs(y1 - H) < EPS else 0), top))
        else:
            out.append(_box(X0 + (c if x0 < EPS else 0), Y0, 0, X1 - (c if abs(x1 - W) < EPS else 0), Y1, top))
        if d.runs == "y":    # runs along Y; ends at y0 / y1
            ends = [(y0 < EPS, d.free[0], _box(X0, Y0 - o, zf, X1, Y0, 0), _box(X0, Y0 - o, zf, X1, Y0, top)),
                    (abs(y1 - H) < EPS, d.free[1], _box(X0, Y1, zf, X1, Y1 + o, 0), _box(X0, Y1, zf, X1, Y1 + o, top))]
        else:                # runs along X; ends at x0 / x1
            ends = [(x0 < EPS, d.free[0], _box(X0 - o, Y0, zf, X0, Y1, 0), _box(X0 - o, Y0, zf, X0, Y1, top)),
                    (abs(x1 - W) < EPS, d.free[1], _box(X1, Y0, zf, X1 + o, Y1, 0), _box(X1, Y0, zf, X1 + o, Y1, top))]
        for at_wall, free, stub_wall, stub_div in ends:
            if free:         # R8: a free end touches nothing (no stub, no reach)
                continue
            out.append(stub_wall if at_wall else stub_div)   # wall: below z = 0 only; divider: full height
    return out


def _strip(zf, R, axis, f, s, lo, hi):
    """Fillet strip along the floor. axis "y": runs along y beside the face x = f, reaching toward
    sign s in x; axis "x": runs along x beside the face y = f, reaching toward sign s in y.
    Box R x R (sunk EMBED into the wall and floor) minus a quarter cylinder: concave fillet."""
    a0, a1 = sorted((f - s * EMBED, f + s * R))
    z0, z1, c = zf - EMBED, zf + R, (lo + hi) / 2
    if axis == "y":
        box = _box(a0, lo, z0, a1, hi, z1)
        cyl = Pos(f + s * R, c, zf + R) * (Rot(X=90) * Cylinder(R, hi - lo + 2))
    else:
        box = _box(lo, a0, z0, hi, a1, z1)
        cyl = Pos(c, f + s * R, zf + R) * (Rot(Y=90) * Cylinder(R, hi - lo + 2))
    return box - cyl


def _scoops(P, layout):
    if layout is None:
        return []
    ox, oy = _origin(P)
    zf, R = _floor_top(P), P["scoop_r"]
    r_in = max(P["corner_r"] - P["wall"], 0.0)
    W, H, o = layout.W, layout.H, OVERLAP
    out = []
    for pk in layout.pockets:
        x0, y0, x1, y1 = pk.rect
        L_, R_, B_, T_ = x0 < EPS, abs(x1 - W) < EPS, y0 < EPS, abs(y1 - H) < EPS   # side is a housing wall
        # (axis, face, sign, run start, run end, lo end is housing corner, hi end is housing corner)
        sides = [("y", x0, +1, y0, y1, L_ and B_, L_ and T_),
                 ("y", x1, -1, y0, y1, R_ and B_, R_ and T_),
                 ("x", y0, +1, x0, x1, B_ and L_, B_ and R_),
                 ("x", y1, -1, x0, x1, T_ and L_, T_ and R_)]
        for axis, f, s, lo, hi, lo_c, hi_c in sides:
            lo2 = lo + r_in if lo_c else lo - o       # housing corner: stop short; else reach into neighbour
            hi2 = hi - r_in if hi_c else hi + o
            if axis == "y":    # R8: beside a divider whose end is free, the strip ends where the divider ends
                for d in layout.dividers:
                    if d.runs == "y" and (abs(d.rect[0] - f) < EPS or abs(d.rect[2] - f) < EPS):
                        if d.free[1] and hi2 > d.rect[3]:
                            hi2 = d.rect[3]
                        if d.free[0] and lo2 < d.rect[1]:
                            lo2 = d.rect[1]
            o_f, o_run = (ox, oy) if axis == "y" else (oy, ox)     # face offset across, run offset along
            out.append(_strip(zf, R, axis, f + o_f, s, lo2 + o_run, hi2 + o_run))
    return out


def _grip_recess(P, fillets=True, z_top=0.0):
    """S6a: cutter for the fingernail recess in the front face (y = D), z in [z_top - grip_h, z_top]. z_top = 0 without
    the lip; with the lip it is the step (-3.2), so the recess opens under the lid lip's bottom edge. Overcut 0.5
    outwards and upwards. fillets: vertical corners at the pocket floor get r = grip_r (stage 1 leaves them sharp)."""
    w, h, d, r, xc = P["grip_w"], P["grip_h"], P["grip_d"], P["grip_r"], P["grip_x"]
    D = P["D"]
    if d >= P["wall"] or r > d:
        raise ValueError("grip recess: depth must stay inside the wall and r <= depth")
    cut = _box(xc - w / 2, D - d, z_top - h, xc + w / 2, D + 0.5, z_top + 0.5)
    if fillets and r > 0:
        edges = [e for e in cut.edges() if abs(e.center().Y - (D - d)) < 1e-6
                 and abs(e.length - (h + 0.5)) < 1e-6]
        cut = fillet(edges, r)
    return cut


def _rabbet_cut(P, fillets):
    """Cutter: the outer band of the front and end walls from step_z up (overcut 0.5 above z = 0), y >= lip_y0 - c."""
    from params import latch as _latch
    k = _latch(P)
    L, D, band = P["L"], P["D"], P["lip_t"] + P["c"]
    y0 = P["lip_y0"] - P["c"]
    region = _box(-1.0, y0, k["step_z"], L + 1.0, D + 1.0, 0.5)
    # tongue keep-out: x [band, L - band], y up to D - band, front corners r = corner_r - band (runs past y0 at the spine side)
    keep = footprint_prism(L - 2 * band, D - band + 5.0, max(P["corner_r"] - band, 0.0), band, -5.0, k["step_z"] - 1.0, 2.0 - k["step_z"],
                           fillets)
    return region - keep


def _snap_bump(P, xc):
    """Snap bump on the beam's outer face (y = y_tongue), x centred on xc. Sinks 0.05 into the tongue."""
    from build123d import BuildPart, BuildSketch, Plane, Polygon, extrude
    from params import latch as _latch
    k = _latch(P)
    y, h = k["y_tongue"], P["snap_h"]
    z_up_end = -k["up_z"]
    z_crest_end = z_up_end - P["snap_crest"]
    pts = [(y - 0.05, 0.0), (y, 0.0), (y + h, z_up_end), (y + h, z_crest_end), (y, k["bump_z0"]), (y - 0.05, k["bump_z0"])]
    x0 = xc - P["snap_l"] / 2
    with BuildPart() as bp:
        with BuildSketch(Plane.YZ.offset(x0)):
            Polygon(*pts, align=None)
        extrude(amount=P["snap_l"])
    return bp.part


def _slit(P, xc):
    from params import latch as _latch
    k = _latch(P)
    yt = k["y_tongue"]
    return _box(xc - P["beam_l"] / 2, yt - k["tongue_t"] - 0.1, k["step_z"], xc + P["beam_l"] / 2, yt + 0.1,
                k["step_z"] + P["slit_h"])


def base(P, layout=None, fillets=True, grip=True, hinge=False, lip=False):
    L, D, wall, floor = P["L"], P["D"], P["wall"], P["floor"]
    sw = P["spine_wall"]
    h = _base_h(P)
    if h - floor <= 0 or L <= 2 * wall or D <= sw + wall:
        raise ValueError("base: wall/floor leave no cavity")
    r_out = P["corner_r"]
    r_in = max(r_out - wall, 0.0)

    body = footprint_prism(L, D, r_out, 0, 0, -h, h, fillets)
    if fillets:   # bed-face (bottom) perimeter chamfer, taken on the plain prism before the cut
        bottom = body.faces().sort_by(lambda f: f.center().Z)[0]
        body = chamfer(bottom.edges(), P["chamfer"])
    cavity = footprint_prism(L - 2 * wall, D - sw - wall, r_in, wall, sw, -h + floor, h - floor, fillets)
    part = body - cavity
    if lip:
        from params import latch as _latch
        k = _latch(P)
        part = part - _rabbet_cut(P, fillets)
        for xc in k["xs"]:
            part = part - _slit(P, xc)
            part = part + _snap_bump(P, xc)
    if grip:
        part = part - _grip_recess(P, fillets, z_top=(_latch(P)["step_z"] if lip else 0.0))
    for s in _dividers(P, layout) + (_scoops(P, layout) if fillets else []):
        part = part + s
    if hinge:
        import hinge as H
        part = part + H.base_knuckles(P, fillets=fillets) + H.base_gussets(P, fillets=fillets)
        part = part - H.base_pockets(P) - H.pin_cutters(P)[0]
    return part
