"""Reusable printable features for build123d projects. Import from a project's build.py:
    sys.path.insert(0, str(REPO / "_tooling")); from features import membrane_hole, membrane_thickness

membrane_hole: a vertical (Z-axis) hole that runs up to a bridge ceiling but stops MEMBRANE short of it,
so the first layer over the void prints as an unbroken bridge; the user pokes it through afterwards
(design-rules.md, user's rule 2026-11-15). Works in any modelling orientation: give the hole's start
z and the z of the bridge face; the membrane is left on the bridge side.
membrane_thickness: measures the solid left between the hole and the bridge face, for check.py rows.
membrane_slot / slot_membrane_thickness: the same for a rectangular opening (a channel meeting a bridge).
teardrop_hole / teardrop_area: horizontal hole (axis X or Y) with a 45-degree point toward +Z, so the
roof prints without droop. Exact cross-section area for volume predictions: r^2 (1 + 3 pi / 4).
"""
import math
from build123d import (Cylinder, Box, Pos, Align, BuildPart, BuildSketch, Locations, Circle, Polygon,
                       Plane, extrude)

MEMBRANE = 0.25   # one 0.2 layer stays solid whatever the layer-grid phase of the ceiling height
_A = (Align.CENTER, Align.CENTER, Align.MIN)


def membrane_hole(x, y, d, z_from, z_bridge, membrane=MEMBRANE, overcut=0.1):
    """Cutter for a hole of diameter d at (x, y) from z_from toward z_bridge, ending `membrane` short.
    Subtract the result. overcut extends the open end past z_from so the boolean doesn't leave a skin."""
    if z_bridge > z_from:
        lo, hi = z_from - overcut, z_bridge - membrane
    else:
        lo, hi = z_bridge + membrane, z_from + overcut
    if hi <= lo:
        raise ValueError(f"membrane_hole: no length left (z_from={z_from}, z_bridge={z_bridge}, membrane={membrane})")
    return Pos(x, y, lo) * Cylinder(d / 2, hi - lo, align=_A)


def membrane_thickness(part, x, y, d, z_from, z_bridge, probe_len=1.0):
    """Solid thickness between the hole and the bridge face, from a probe cylinder on the hole axis
    over the last probe_len before the bridge. Expect MEMBRANE; 0 means the hole breaks the bridge."""
    r = d / 2 - 0.05
    lo = z_bridge - probe_len if z_bridge > z_from else z_bridge
    probe = Pos(x, y, lo) * Cylinder(r, probe_len, align=_A)
    inter = part & probe
    vol = inter.volume if inter is not None else 0.0
    return vol / (3.141592653589793 * r * r)


def membrane_slot(cx, cy, w, l, z_from, z_bridge, membrane=MEMBRANE, overcut=0.1):
    """Rectangular version of membrane_hole: a w (x) by l (y) opening centred at (cx, cy). Use when a
    channel or slot would otherwise open into a bridge ceiling and leave the bridge with a free edge."""
    if z_bridge > z_from:
        lo, hi = z_from - overcut, z_bridge - membrane
    else:
        lo, hi = z_bridge + membrane, z_from + overcut
    if hi <= lo:
        raise ValueError(f"membrane_slot: no length left (z_from={z_from}, z_bridge={z_bridge})")
    return Pos(cx, cy, lo) * Box(w, l, hi - lo, align=_A)


def slot_membrane_thickness(part, cx, cy, w, l, z_from, z_bridge, probe_len=1.0, inset=0.05):
    """Solid thickness between a membrane_slot and its bridge face (mean over the slot footprint)."""
    lo = z_bridge - probe_len if z_bridge > z_from else z_bridge
    probe = Pos(cx, cy, lo) * Box(w - 2 * inset, l - 2 * inset, probe_len, align=_A)
    inter = part & probe
    vol = inter.volume if inter is not None else 0.0
    return vol / ((w - 2 * inset) * (l - 2 * inset))


def teardrop_area(d):
    """Cross-section area of teardrop_hole(d): circle + 45-degree tip = r^2 (1 + 3 pi / 4)."""
    r = d / 2
    return r * r * (1 + 3 * math.pi / 4)


def teardrop_hole(axis, u, z, d, start, end):
    """Cutter for a horizontal hole of diameter d, tip toward +Z (tip height r * sqrt 2 above centre).
    axis "X": hole at (y=u, z) running x = start..end.  axis "Y": hole at (x=u, z) running y = start..end.
    Subtract the result; extend start/end ~1 mm past the faces it opens through."""
    r, L = d / 2, abs(end - start)
    k = r / math.sqrt(2)
    if axis == "X":
        plane = Plane.YZ                                                # local (Y, Z), normal +X
    elif axis == "Y":
        plane = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))  # local (X, Z), normal -Y
    else:
        raise ValueError(f"teardrop_hole: axis must be 'X' or 'Y', got {axis!r}")
    with BuildPart() as bp:
        with BuildSketch(plane.offset(-L / 2)):
            with Locations((u, z)):
                Circle(r)
                Polygon((-k, k), (k, k), (0, r * math.sqrt(2)), align=None)
        extrude(amount=L)
    mid = (start + end) / 2
    return Pos(mid, 0, 0) * bp.part if axis == "X" else Pos(0, mid, 0) * bp.part
