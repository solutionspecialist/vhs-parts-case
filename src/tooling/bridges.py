"""Bridge / cantilever analysis on the part in PRINT orientation (z = 0 on the bed).

For each layer: new_area = solid(z) - solid(z - layer). Any new area is printed over air. Its boundary
is either anchored (next to solid in the layer below) or free (facing air). A bridge anchored on two
sides is fine; new area whose points are far from every anchor is a cantilever and will not print.
A point of new area is SUPPORTED if it is within `limit` of an anchor (short overhang/ledge), or if a
straight line through it (0/45/90/135 deg) crosses the region from anchored edge to anchored edge
within `max_span` (a real bridge). Anything else is a CANTILEVER: reach = distance to nearest anchor.

cantilevers(part) -> list of dict(z, area, reach, unsupported_pts, centroid) for regions with any
unsupported point. Expect [] for a printable part.
Chamfers/45-degree slopes produce thin new rings each layer with reach ~ one layer step: below limit.
"""
import tempfile
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.ops import unary_union

def _mesh(part):
    if isinstance(part, trimesh.Trimesh):
        return part
    from build123d import export_stl
    p = tempfile.mktemp(suffix=".stl"); export_stl(part, p)
    return trimesh.load(p)

def _section(mesh, z):
    # A slicing plane through a mesh vertex gives a degenerate section (a floor slab can appear in the layer, which then
    # reads as a cantilever: seen 2026-12-02 on a fillet tessellation vertex at z = 1.95). Nudge off any vertex.
    vz = mesh.vertices[:, 2]
    if (np.abs(vz - z) < 1e-4).any():
        z += 0.013
    s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None:
        return Polygon()
    p2, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -z], [0, 0, 0, 1]]))
    polys = [Polygon(pg.exterior.coords, [h.coords for h in pg.interiors]) for pg in p2.polygons_full]
    return unary_union(polys) if polys else Polygon()

from shapely.geometry import LineString

def _bridged(g, anchor_edge, pt, max_span):
    minx, miny, maxx, maxy = g.bounds
    L = (maxx - minx) + (maxy - miny) + 1
    for ang in (0, 45, 90, 135):
        dx, dy = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        ln = LineString([(pt.x - dx * L, pt.y - dy * L), (pt.x + dx * L, pt.y + dy * L)])
        seg = ln.intersection(g)
        pieces = getattr(seg, "geoms", [seg])
        for pc in pieces:
            if pc.is_empty or pc.geom_type != "LineString" or pc.distance(pt) > 1e-6:
                continue
            a, b = Point(pc.coords[0]), Point(pc.coords[-1])
            if pc.length <= max_span and anchor_edge.distance(a) < 0.15 and anchor_edge.distance(b) < 0.15:
                return True
    return False

def cantilevers(part, layer=0.2, first=0.25, limit=2.0, max_span=30.0, sample=0.5):   # 30: psu-mount 30 mm bridge printed fine (PETG)
    m = _mesh(part)
    z0, zmax = m.bounds[0][2], m.bounds[1][2]
    out = []
    prev = _section(m, z0 + first / 2)
    z = z0 + first
    while z + layer / 2 < zmax:
        cur = _section(m, z + layer / 2)
        new = cur.difference(prev.buffer(0.02))
        new = new.buffer(-0.05).buffer(0.05)           # drop slivers from tessellation
        if not new.is_empty:
            anchor = prev.buffer(0.06)
            geoms = new.geoms if isinstance(new, MultiPolygon) else [new]
            for g in geoms:
                if g.area < 0.5:
                    continue
                anchored_edge = g.boundary.intersection(anchor)
                minx, miny, maxx, maxy = g.bounds
                bad, reach = 0, 0.0
                for x in np.arange(minx + sample / 2, maxx, sample):
                    for y in np.arange(miny + sample / 2, maxy, sample):
                        pt = Point(x, y)
                        if not g.contains(pt):
                            continue
                        d = anchored_edge.distance(pt) if not anchored_edge.is_empty else float("inf")
                        if d <= limit or (not anchored_edge.is_empty and _bridged(g, anchored_edge, pt, max_span)):
                            continue
                        bad += 1; reach = max(reach, d)
                if bad:
                    out.append(dict(z=round(z + layer, 2), area=round(g.area, 1), reach=round(reach, 2),
                                    unsupported_pts=bad, centroid=tuple(round(c, 1) for c in g.centroid.coords[0])))
        prev = cur
        z += layer
    return out
