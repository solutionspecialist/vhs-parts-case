"""One print plate per case: the checked base and lid STLs merged into a single binary STL.

  in   base.stl, lid.stl (binary, print orientation, from the stage-2 checks), gap (mm, lid beyond the base along +y)
  out  plate.stl: base unchanged, lid translated by (dx, dy, dz) so the x minimums match, the lid starts `gap` past the
       base's y maximum and both sit on z = 0. Triangles are copied byte for byte apart from the lid's coordinates,
       so the same inputs always give the same file. Returns the plate's footprint (x, y) and the triangle count.
  fail PlateError: a part not on z = 0 (> 0.01 mm), the parts' y ranges overlapping, or a triangle count that is not
       base + lid. The caller exports nothing.
"""
import struct

import numpy as np

GAP = 10.0   # USER 2026-12-12: lid 10 mm past the base; footprint 192.4 x 228.4 at the default size


class PlateError(Exception):
    pass


def _read(path):
    data = open(path, "rb").read()
    n = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + 50 * n:
        raise PlateError(f"{path}: not a binary STL ({len(data)} bytes for {n} triangles)")
    rec = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84, count=n)
    return rec.copy()


def merge(base_path, lid_path, out_path, gap=GAP):
    b, l = _read(base_path), _read(lid_path)
    bmin, bmax = b["v"].reshape(-1, 3).min(0), b["v"].reshape(-1, 3).max(0)
    lmin, lmax = l["v"].reshape(-1, 3).min(0), l["v"].reshape(-1, 3).max(0)
    for name, zmin in (("base", bmin[2]), ("lid", lmin[2])):
        if abs(zmin) > 0.01:
            raise PlateError(f"{name} is not on z = 0 (z min {zmin:.3f})")
    shift = np.array([bmin[0] - lmin[0], bmax[1] + gap - lmin[1], -lmin[2]], dtype=np.float32)
    l["v"] += shift
    lmin2, lmax2 = l["v"].reshape(-1, 3).min(0), l["v"].reshape(-1, 3).max(0)
    if lmin2[1] < bmax[1] + gap - 0.01:
        raise PlateError("lid overlaps the base on the plate")
    plate = np.concatenate([b, l])
    if len(plate) != len(b) + len(l):
        raise PlateError("triangle count changed")
    header = b"vhs-parts-case plate: base + lid".ljust(80, b" ")
    with open(out_path, "wb") as f:
        f.write(header + struct.pack("<I", len(plate)) + plate.tobytes())
    lo = np.minimum(bmin, lmin2)
    hi = np.maximum(bmax, lmax2)
    return float(hi[0] - lo[0]), float(hi[1] - lo[1]), len(plate)
