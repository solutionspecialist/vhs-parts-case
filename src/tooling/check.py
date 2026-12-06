"""Generic print-readiness check for one part.

Input:  a build123d Part/Solid/Compound or a trimesh.Trimesh, already in PRINT orientation,
        plus the values predicted BEFORE building.
Output: printed summary (<= ~15 lines), a report dict, <name>.stl in out_dir,
        <name>.step when final=True (B-rep only; into step_dir if given, e.g. <project>/step),
        and <name>_preview.png (4 views).

Status meanings:
  PASS     - solid, watertight, matches prediction, fits the bed. Warnings may still apply.
  MISMATCH - geometry differs from the prediction: the model or the prediction is wrong. Stop and
             find out which before changing anything.
  FAIL     - invalid solid, not watertight, no prediction, or too big. Nothing exported for the
             first two.

Use from a project's build.py:
    import sys; sys.path.insert(0, str(REPO / "_tooling")); from check import check
    check(part, predicted=dict(bbox=(40, 30, 10), volume=11842, bodies=1), name="lid", out_dir=STL)

Filleted parts: check in two stages instead of hand-accounting fillet volume.
    1. build(fillets=False), strict (default tolerance) against the hand prediction; this is the
       stage that catches a wrong hole size or a missing subtract.
    2. the filleted part against the SAME prediction with predicted["volume_tol"] = 0.03
       (fillets typically move volume < 1 %; a bigger change means a fillet went somewhere wrong).

CLI (mesh projects or an existing STL):
    python check.py part.stl --bbox 40 30 10 --volume 11842 --bodies 1 [--out DIR]
"""
from __future__ import annotations
import argparse, sys, tempfile
from pathlib import Path
import numpy as np
import trimesh

# Printer: Sovol SV06 Plus, 0.4 nozzle, Orca "0.20 Accurate" profile. See references/printer.md.
BED = (300.0, 300.0, 340.0)
BED_MARGIN = 5.0          # room for skirt/brim and bed-edge effects
MIN_WALL = 0.8            # 2 perimeters x 0.4; below this the slicer may drop or gap-fill the wall
OVERHANG_DEG = 45.0       # from vertical
BBOX_TOL = 0.1            # mm, absolute, per axis
VOLUME_TOL = 0.005        # relative. B-rep volume is exact, so error is only in the hand prediction.
                          # A wrong 3 mm hole is ~2% of a 40x30x10 block: 2% tolerance only barely caught it.
                          # Don't loosen this globally; loosen per call (volume_tol) for stage 2 only.
WALL_SAMPLES = 4000


def _is_brep(part) -> bool:
    return not isinstance(part, trimesh.Trimesh) and hasattr(part, "wrapped")


def _to_mesh(part):
    """Return (mesh, exact_volume_or_None, error_or_None)."""
    if isinstance(part, trimesh.Trimesh):
        return part, None, None
    if not _is_brep(part):
        return None, None, f"unsupported part type {type(part).__name__}"
    from build123d import export_stl
    valid = part.is_valid() if callable(getattr(part, "is_valid", None)) else part.is_valid
    if not valid:
        return None, None, "invalid B-rep solid (build123d is_valid is False)"
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "t.stl"
        export_stl(part, str(p), tolerance=0.01, angular_tolerance=0.1)
        mesh = trimesh.load(str(p), force="mesh")
    return mesh, float(part.volume), None


def _overhangs(mesh: trimesh.Trimesh, z0: float):
    """Down-facing faces steeper than OVERHANG_DEG from vertical, excluding the bed face."""
    nz = mesh.face_normals[:, 2]
    cz = mesh.triangles_center[:, 2]
    bad = np.where((nz < -np.cos(np.radians(OVERHANG_DEG)) - 1e-3) & (cz > z0 + 0.01))[0]  # exactly 45° is fine
    if len(bad) == 0:
        return []
    adj = mesh.face_adjacency
    keep = np.isin(adj, bad).all(axis=1)
    groups = trimesh.graph.connected_components(adj[keep], nodes=bad)
    out = []
    for g in groups:
        g = np.asarray(g)
        area = float(mesh.area_faces[g].sum())
        if area < 0.5:  # ignore tessellation slivers
            continue
        out.append(dict(area=round(area, 1), z=(round(float(cz[g].min()), 2), round(float(cz[g].max()), 2))))
    return sorted(out, key=lambda o: -o["area"])


def _thin_walls(mesh: trimesh.Trimesh, ignore_z=None):
    """Sampled wall thickness: ray from each sample point inward along -normal to the far side.
    Approximate: can miss a narrow rib between samples. Returns (min_thickness, location, n_below).
    ignore_z=(lo, hi) skips samples in that z band (e.g. engraved lettering, whose inter-glyph slivers
    are cosmetic)."""
    pts, fi = trimesh.sample.sample_surface(mesh, WALL_SAMPLES, seed=1)
    if ignore_z is not None:
        keep = ~((pts[:, 2] >= ignore_z[0]) & (pts[:, 2] <= ignore_z[1]))
        pts, fi = pts[keep], fi[keep]
    nrm = mesh.face_normals[fi]
    origins = pts - nrm * 1e-3
    locs, ray_idx, _ = mesh.ray.intersects_location(origins, -nrm, multiple_hits=False)
    if len(ray_idx) == 0:
        return None, None, 0
    d = np.linalg.norm(locs - origins[ray_idx], axis=1)
    ok = d > 0.02
    d, ray_idx = d[ok], ray_idx[ok]
    if len(d) == 0:
        return None, None, 0
    i = int(np.argmin(d))
    return float(d[i]), np.round(pts[ray_idx[i]], 1).tolist(), int((d < MIN_WALL).sum())


def _preview(mesh: trimesh.Trimesh, path: Path, title: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    m = mesh
    if len(m.faces) > 60000:
        m = m.simplify_quadric_decimation(face_count=60000)
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(m.face_normals @ light, 0, 1)
    colors = np.c_[0.25 * shade, 0.55 * shade, 0.85 * shade, np.ones_like(shade)]
    views = [("iso", 25, -55), ("front (-Y)", 0, -90), ("right (+X)", 0, 0), ("top", 90, -90)]
    fig = plt.figure(figsize=(10, 8))
    lo, hi = m.bounds
    for k, (lab, el, az) in enumerate(views):
        ax = fig.add_subplot(2, 2, k + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=colors, edgecolors="none"))
        for setter, a, b in ((ax.set_xlim, lo[0], hi[0]), (ax.set_ylim, lo[1], hi[1]), (ax.set_zlim, lo[2], hi[2])):
            setter(a, b if b > a else a + 1)
        ax.set_box_aspect(np.maximum(hi - lo, 1e-3))
        ax.view_init(elev=el, azim=az)
        ax.set_title(lab, fontsize=9)
        ax.tick_params(labelsize=6)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)


def check(part, predicted: dict | None, name: str = "part", out_dir="out",
          final: bool = False, preview: bool = True, thin_ignore_z=None, step_dir=None) -> dict:
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    rep = dict(name=name, status="PASS", fails=[], mismatches=[], warnings=[], measured={}, files=[])

    def finish():
        if rep["fails"]:
            rep["status"] = "FAIL"
        elif rep["mismatches"]:
            rep["status"] = "MISMATCH"
        _print(rep)
        return rep

    # 1. normalize
    mesh, exact_vol, err = _to_mesh(part)
    if err:
        rep["fails"].append(err); return finish()
    # 2. integrity
    if not (mesh.is_watertight and mesh.is_winding_consistent):
        rep["fails"].append("mesh not watertight / inconsistent winding: not printable as-is")
        return finish()
    # 3. measure
    lo, hi = mesh.bounds
    size = hi - lo
    vol = exact_vol if exact_vol is not None else float(mesh.volume)
    bodies = int(mesh.body_count)
    rep["measured"] = dict(bbox=[round(float(s), 3) for s in size], volume=round(vol, 1), bodies=bodies,
                           z_min=round(float(lo[2]), 3))
    if abs(lo[2]) > 0.01:
        rep["warnings"].append(f"not on the bed: z_min = {lo[2]:.3f} (print orientation should sit at z=0)")
    # 4. prediction
    need = ("bbox", "volume", "bodies")
    if not predicted or any(k not in predicted for k in need):
        missing = [k for k in need if not predicted or k not in predicted]
        rep["fails"].append(f"no prediction for {missing}: state expected values before building")
    else:
        pb = np.asarray(predicted["bbox"], float)
        if np.any(np.abs(np.sort(pb) - np.sort(size)) > BBOX_TOL) and np.any(np.abs(pb - size) > BBOX_TOL):
            rep["mismatches"].append(f"bbox predicted {pb.tolist()} measured {np.round(size, 2).tolist()}")
        elif np.any(np.abs(pb - size) > BBOX_TOL):
            rep["mismatches"].append(f"bbox axes swapped: predicted {pb.tolist()} measured "
                                     f"{np.round(size, 2).tolist()} - check print orientation")
        tol = predicted.get("volume_tol", VOLUME_TOL)
        pv = float(predicted["volume"])
        if abs(vol - pv) > tol * pv:
            rep["mismatches"].append(f"volume predicted {pv:.0f} measured {vol:.0f} "
                                     f"({(vol - pv) / pv * 100:+.1f}%, tol {tol * 100:.1f}%)")
        if int(predicted["bodies"]) != bodies:
            rep["mismatches"].append(f"bodies predicted {predicted['bodies']} measured {bodies}")
    # 5. build volume (largest footprint dims vs bed, either XY rotation)
    lim = np.array(BED) - BED_MARGIN
    xy_ok = (size[0] <= lim[0] and size[1] <= lim[1]) or (size[1] <= lim[0] and size[0] <= lim[1])
    if not xy_ok or size[2] > lim[2]:
        rep["fails"].append(f"exceeds bed {BED} minus {BED_MARGIN} mm margin: {np.round(size, 1).tolist()}")
    # 6. printability (warn only)
    oh = _overhangs(mesh, lo[2])
    if oh:
        tot = sum(o["area"] for o in oh)
        rep["warnings"].append(f"overhang >{OVERHANG_DEG:.0f}deg: {len(oh)} region(s), {tot:.0f} mm2; largest "
                               f"{oh[0]['area']} mm2 at z {oh[0]['z'][0]}-{oh[0]['z'][1]} "
                               f"(bridges and chamfers also land here - judge, don't auto-fix)")
    rep["overhangs"] = oh
    # 6b. cantilevers: new area over air that is neither near an anchor nor bridged edge-to-edge (FAIL)
    from bridges import cantilevers
    cl = cantilevers(mesh)
    if cl:
        worst = max(cl, key=lambda r: r["reach"])
        rep["fails"].append(f"cantilever (will not print): {len(cl)} layer region(s); worst reach {worst['reach']} mm "
                            f"at z {worst['z']} near {worst['centroid']} ({worst['area']} mm2). Anchor it: "
                            f"membrane (features.py), 45-deg support, or reorient.")
    rep["cantilevers"] = cl
    tmin, where, nbad = _thin_walls(mesh, thin_ignore_z)
    if thin_ignore_z is not None:
        rep["warnings"].append(f"thin-wall check skipped z {thin_ignore_z[0]}-{thin_ignore_z[1]} (caller request)")
    rep["measured"]["min_wall_sampled"] = None if tmin is None else round(tmin, 2)
    if tmin is not None and tmin < MIN_WALL:
        rep["warnings"].append(f"thin wall: {tmin:.2f} mm near {where} ({nbad} samples < {MIN_WALL} mm)")
    # 7. export (not for invalid/non-watertight - those returned above)
    stl = out_dir / f"{name}.stl"
    mesh.export(stl); rep["files"].append(str(stl))
    if final:
        if _is_brep(part):
            from build123d import export_step
            sd = Path(step_dir) if step_dir is not None else out_dir
            sd.mkdir(parents=True, exist_ok=True)
            stp = sd / f"{name}.step"; export_step(part, str(stp)); rep["files"].append(str(stp))
        else:
            rep["warnings"].append("final=True but part is a mesh: no STEP possible (note it in the README)")
    # 8. preview
    if preview:
        png = out_dir / f"{name}_preview.png"
        try:
            _preview(mesh, png, f"{name}  {np.round(size, 1).tolist()} mm")
            rep["files"].append(str(png))
        except Exception as e:  # preview never fails the check
            rep["warnings"].append(f"preview failed: {e}")
    return finish()


def _print(rep):
    m = rep["measured"]
    print(f"[{rep['status']}] {rep['name']}" + (f"  bbox {m.get('bbox')}  vol {m.get('volume')}  bodies "
          f"{m.get('bodies')}  min wall~{m.get('min_wall_sampled')}" if m else ""))
    for k, tag in (("fails", "FAIL"), ("mismatches", "MISMATCH"), ("warnings", "warn")):
        for s in rep[k]:
            print(f"  {tag}: {s}")
    if rep["files"]:
        print("  wrote: " + ", ".join(Path(f).name for f in rep["files"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stl")
    ap.add_argument("--bbox", nargs=3, type=float)
    ap.add_argument("--volume", type=float)
    ap.add_argument("--bodies", type=int)
    ap.add_argument("--out", default="out")
    ap.add_argument("--no-preview", action="store_true")
    a = ap.parse_args()
    pred = {k: v for k, v in (("bbox", a.bbox), ("volume", a.volume), ("bodies", a.bodies)) if v is not None}
    r = check(trimesh.load(a.stl, force="mesh"), pred or None, name=Path(a.stl).stem, out_dir=a.out,
              preview=not a.no_preview)
    sys.exit(0 if r["status"] == "PASS" else 1)
