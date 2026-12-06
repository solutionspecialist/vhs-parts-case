"""Divider layout engine for the VHS parts case.

A case interior is described as a split tree (guillotine cuts):
    cols(*children)   split the region along X (left end -> right end)
    rows(*children)   split the region along Y (spine/hinge -> front)
    grid(r, c)        r equal rows, each split into c equal columns
Each child is a size (-> a pocket) or a (size, subtree) pair.
Sizes: plain number = clear mm between divider faces; fr(n) = ratio share of what is left;
REST = fr(1). The first child sits at x = 0 (left end) or y = 0 (spine wall).

solve()   -> pocket and divider rectangles, plus warnings. Errors instead of guessing:
             overfull and underfull-without-REST both raise LayoutError.
grooves() -> lid groove rectangle per divider. Dividers parallel to the hinge are widened by
             sweeping the divider section through the lid's closing arc (lid frame).

Pure standard library: no CAD imports, so tests run instantly.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

EPS = 0.01  # mm; float slack when checking that sizes add up


class LayoutError(ValueError):
    pass


# ---------- tree ----------

@dataclass(frozen=True)
class Fr:
    weight: float


REST = Fr(1.0)


def fr(n: float) -> Fr:
    return Fr(float(n))


@dataclass(frozen=True)
class Split:
    axis: str                 # "x" (cols) or "y" (rows)
    children: tuple           # ((size, subtree_or_None), ...)


def _child(c):
    if isinstance(c, tuple):
        if len(c) != 2 or not isinstance(c[1], Split):
            raise LayoutError(f"child {c!r}: expected (size, cols/rows(...))")
        return (c[0], c[1])
    return (c, None)


def cols(*children) -> Split:
    return Split("x", tuple(_child(c) for c in children))


def rows(*children) -> Split:
    return Split("y", tuple(_child(c) for c in children))


def grid(r: int, c: int) -> Split:
    if r < 1 or c < 1:
        raise LayoutError(f"grid({r}, {c}): need at least 1x1")
    row = cols(*([REST] * c)) if c > 1 else None
    if r == 1:
        return row if row else cols(REST)
    return rows(*([(REST, row) if row else REST] * r))


# ---------- results ----------

Rect = tuple  # (x0, y0, x1, y1)


@dataclass
class Pocket:
    path: tuple
    rect: Rect

    @property
    def size(self):
        x0, y0, x1, y1 = self.rect
        return (x1 - x0, y1 - y0)


@dataclass
class Divider:
    path: tuple
    rect: Rect
    runs: str      # "x" = runs along X, parallel to the hinge; "y" = perpendicular
    free: tuple = (False, False)   # (low end, high end) deliberately stops short of what it would meet (R8)


@dataclass
class Groove:
    path: tuple
    rect: Rect
    widened: float  # extra width from the closing swing (0 for perpendicular dividers)


@dataclass
class Layout:
    W: float
    H: float
    t: float
    pockets: list = field(default_factory=list)
    dividers: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


# ---------- solve ----------

def _check_size(s, path):
    if isinstance(s, Fr):
        if not (s.weight > 0 and math.isfinite(s.weight)):
            raise LayoutError(f"{_p(path)}: fr weight must be > 0, got {s.weight}")
        return
    if isinstance(s, bool) or not isinstance(s, (int, float)):
        raise LayoutError(f"{_p(path)}: size must be mm, fr(n) or REST, got {s!r}")
    if not (s > 0 and math.isfinite(s)):
        raise LayoutError(f"{_p(path)}: size must be > 0 mm, got {s}")


def _p(path):
    return "root" if not path else ".".join(str(i) for i in path)


def solve(tree, W: float, H: float, t: float = 1.2, min_warn: float = 18.0) -> Layout:
    """tree: Split, or None/REST for a single pocket. W x H: clear interior (X along spine, Y spine->front)."""
    out = Layout(W, H, t)
    node = None if tree is REST else tree
    if node is not None and not isinstance(node, Split):
        raise LayoutError(f"root must be cols/rows/grid, got {tree!r}")
    _solve(node, (0.0, 0.0, float(W), float(H)), (), t, min_warn, out)
    return out


def _solve(node, region, path, t, min_warn, out):
    x0, y0, x1, y1 = region
    if node is None:                                   # 1. pocket
        w, h = x1 - x0, y1 - y0
        if w <= EPS or h <= EPS:
            raise LayoutError(f"pocket {_p(path)} has no space ({w:.2f} x {h:.2f})")
        if min(w, h) < min_warn:
            out.warnings.append(f"pocket {_p(path)} is {w:.1f} x {h:.1f}: under {min_warn:g} mm, too narrow for fingers")
        out.pockets.append(Pocket(path, region))
        return

    A = node.axis                                      # 2. split
    n = len(node.children)
    if n < 1:
        raise LayoutError(f"{_p(path)}: empty split")
    start, end = (x0, x1) if A == "x" else (y0, y1)
    avail = (end - start) - (n - 1) * t               # 2.1
    for i, (s, _) in enumerate(node.children):
        _check_size(s, path + (i,))
    M = sum(s for s, _ in node.children if not isinstance(s, Fr))   # 2.2
    F = sum(s.weight for s, _ in node.children if isinstance(s, Fr))
    if M > avail + EPS:                                # 2.3
        raise LayoutError(f"{_p(path)}: over by {M - avail:.2f} mm "
                          f"({M:.2f} asked, {avail:.2f} available after {n - 1} dividers)")
    if F == 0 and avail - M > EPS:                     # 2.4
        raise LayoutError(f"{_p(path)}: {avail - M:.2f} mm unassigned; add REST")
    share = (avail - M) / F if F > 0 else 0.0          # 2.5

    cursor = start                                     # 2.6
    for i, (s, sub) in enumerate(node.children):       # 2.7
        size = s.weight * share if isinstance(s, Fr) else float(s)
        a0, a1 = cursor, cursor + size
        child_region = (a0, y0, a1, y1) if A == "x" else (x0, a0, x1, a1)
        _solve(sub, child_region, path + (i,), t, min_warn, out)
        if i < n - 1:
            d0, d1 = a1, a1 + t
            if A == "x":   # cols: divider is a wall at constant x, running along Y
                out.dividers.append(Divider(path + (i,), (d0, y0, d1, y1), "y"))
            else:          # rows: divider at constant y, running along X (parallel to hinge)
                out.dividers.append(Divider(path + (i,), (x0, d0, x1, d1), "x"))
        cursor = a1 + t


# ---------- R8: keep dividers off the latch beams ----------

def keep_clear_front(layout: Layout, spans, gap: float) -> list:
    """R8. Every divider that runs along Y and reaches the front wall (y1 == H) and whose x-range overlaps any
    span in `spans` (interior-frame (x0, x1) pairs: a latch beam plus margin) is shortened by `gap` at its front end
    and marked free there. Pockets are not changed. Returns the paths of the dividers it shortened."""
    out = []
    for d in layout.dividers:
        x0, y0, x1, y1 = d.rect
        if d.runs != "y" or abs(y1 - layout.H) > EPS:
            continue
        if any(x0 < s1 and x1 > s0 for s0, s1 in spans):
            if y1 - gap - y0 <= EPS:
                raise LayoutError(f"divider {_p(d.path)}: shorter than the R8 gap {gap:g} mm")
            d.rect = (x0, y0, x1, y1 - gap)
            d.free = (d.free[0], True)
            out.append(d.path)
    return out


# ---------- grooves ----------

def _clip(poly, keep):
    """Sutherland-Hodgman against one half-plane; keep(p) -> signed value, >= 0 is inside."""
    res = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        fp, fq = keep(p), keep(q)
        if fp >= 0:
            res.append(p)
        if (fp >= 0) != (fq >= 0):
            s = fp / (fp - fq)
            res.append((p[0] + s * (q[0] - p[0]), p[1] + s * (q[1] - p[1])))
    return res


def swept_y_extent(y0, y1, z_bot, z_top, hinge_y, hinge_z, band_top, step_deg=0.1, max_deg=90.0):
    """Y extent, in the lid frame, of a divider section [y0,y1] x [z_bot,z_top] as the lid opens
    0..max_deg about an axis along X at (hinge_y, hinge_z). Only the part inside the groove band
    (0 <= z <= band_top, z = 0 at the parting plane) counts. Returns (ymin, ymax) or None."""
    ymin, ymax = math.inf, -math.inf
    n = int(round(max_deg / step_deg))
    corners = [(y0, z_bot), (y1, z_bot), (y1, z_top), (y0, z_top)]
    for k in range(n + 1):
        th = math.radians(k * step_deg)
        c, s = math.cos(th), math.sin(th)
        # lid opens by +th (front rises); the base seen from the lid frame turns by -th
        poly = [(hinge_y + (y - hinge_y) * c + (z - hinge_z) * s,
                 hinge_z - (y - hinge_y) * s + (z - hinge_z) * c) for y, z in corners]
        poly = _clip(poly, lambda p: p[1])                 # z >= 0
        if poly:
            poly = _clip(poly, lambda p: band_top - p[1])  # z <= band_top
        for y, _ in poly:
            ymin, ymax = min(ymin, y), max(ymax, y)
    return None if ymin is math.inf else (ymin, ymax)


def grooves(layout: Layout, hinge_y: float, hinge_z: float, engaged: float, groove_depth: float,
            c: float = 0.20, divider_depth: float = 25.0) -> list:
    """engaged: how far the divider top rises above the parting plane (z = 0).
    groove_depth: groove depth in the lid; must exceed engaged. c: clearance per side."""
    if not groove_depth > engaged:
        raise LayoutError(f"groove depth {groove_depth} must exceed divider engagement {engaged}")
    out = []
    for d in layout.dividers:
        x0, y0, x1, y1 = d.rect
        if d.runs == "x":
            ext = swept_y_extent(y0, y1, -divider_depth, engaged, hinge_y, hinge_z, groove_depth)
            lo, hi = ext if ext else (y0, y1)
            lo, hi = min(lo, y0), max(hi, y1)
            widened = (hi - lo) - (y1 - y0)
            out.append(Groove(d.path, (x0, lo - c, x1, hi + c), widened))
        else:
            out.append(Groove(d.path, (x0 - c, y0, x1 + c, y1), 0.0))
    return out
