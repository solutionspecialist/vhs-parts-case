"""CLI: python src/build_case.py [name] ["layout expression"]   or   python src/build_case.py FILE.toml
-> the complete case: hinge (H1b) + rabbet lip (D6) + latch (N) + dividers and lid grooves for the layout.

Scaffold
  Purpose   default size: layout (a name from layouts.py, or NAME "cols(REST, REST, REST)") -> stl/case_<name>.stl
            (one print plate: base and lid in print orientation, plate.py), images/case_<name>.png.
            case file (casefile.py: size, layout, clearance): -> stl/<file>/<file>.stl, <file>.png,
            where <file> is the case file's name without .toml.
  Interface build_case.py [<name> ["<expr>"]] (default empty) | build_case.py <file>.toml. <expr> is evaluated with only
            cols, rows, grid, fr, REST.
  Flow      [case file: load, size P] -> print the size lines -> solve layout -> R8 (dividers that reach the front wall
            near a latch beam stop r8_gap short of it) -> predictions (predict_case.predict_divided, shapely only)
            -> stage 1 (fillets off, strict) and stage 2 (fillets on, volume_tol 0.03) on both parts -> functional checks
            on the sharp parts (check_divided.py, every build: latch, swing, and the dividers if any) -> only if everything PASSes: merge the
            stage-2 STLs into one plate (plate.py: lid 10 mm past the base, both on z = 0), write the preview.
  Failure   CaseFileError (bad or too-small case file) or LayoutError (overfull / underfull / bad expression): message,
            exit 1, nothing exported. Any check not PASS: exit 1.
  Print     base: floor down. lid: outer face down (flip about x), lip and knuckles up. Both on one plate.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tooling"))

from build123d import Pos, Rot
from check import check

import casefile
from base import base
from layout import LayoutError, REST, cols, fr, grid, keep_clear_front, rows, solve
from layouts import LAYOUTS
from lid import groove_list, lid
from params import P, base_h, interior, latch_spans, lid_h
from predict_case import forces, predict_divided

OUT, STL, IMG = HERE.parent / "build", HERE.parent / "stl", HERE.parent / "images"


def to_print_base(part):
    return Pos(0, 0, base_h(P)) * part


def to_print_lid(part):
    return Pos(0, P["D"], lid_h(P)) * Rot(X=180) * part


def _preview(parts, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import trimesh
    from build123d import export_stl
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(16, 6))
    for i, (title, part, color) in enumerate(parts):
        p = OUT / f"_prev_{i}.stl"
        export_stl(part, str(p), tolerance=0.05, angular_tolerance=0.3)
        m = trimesh.load(str(p), force="mesh")
        ax = fig.add_subplot(1, len(parts), i + 1, projection="3d")
        shade = np.clip(0.35 + 0.65 * np.abs(m.face_normals @ np.array([0.4, -0.5, 0.75]) / np.linalg.norm([0.4, -0.5, 0.75])), 0, 1)
        col = np.array(matplotlib.colors.to_rgb(color))[None, :] * shade[:, None]
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=col, edgecolors="none"))
        lo, hi = m.bounds
        c, r = (lo + hi) / 2, (hi - lo).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=30, azim=-55); ax.set_title(title, fontsize=10); ax.set_axis_off()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def parts(fillets, lay=None):
    gr = groove_list(P, lay)        # [] without dividers; lid() builds no ribs from grooves=None, so pass them
    return (base(P, lay, fillets=fillets, hinge=True, lip=True),
            lid(P, lay, gr, fillets=fillets, hinge=True, lip=True))


def case_layout(name, expr=None):
    """Solve a layout and apply R8. Returns the Layout (R8 already applied). Raises LayoutError."""
    if expr is not None:
        try:
            tree = eval(expr, {"__builtins__": {}}, dict(cols=cols, rows=rows, grid=grid, fr=fr, REST=REST))
        except Exception as e:
            raise LayoutError(f"cannot read layout expression {expr!r}: {e}")
    elif name in LAYOUTS:
        tree = LAYOUTS[name]
    else:
        raise LayoutError("valid layouts: " + ", ".join(LAYOUTS))
    W, H = interior(P)
    lay = solve(tree, W, H, P["div_t"], P["min_pocket"])
    short = keep_clear_front(lay, latch_spans(P), P["r8_gap"])
    if short:
        print(f"R8: dividers {short} stop {P['r8_gap']:g} mm short of the front wall (latch beams)")
    return lay


def main(argv):
    args = argv[1:]
    if args and args[0].endswith(".toml"):
        if len(args) > 1:
            print("a case file holds everything: build_case.py FILE.toml, with nothing after it")
            return 1
        try:
            cf = casefile.load(args[0])
            notes = casefile.apply(P, cf)
        except casefile.CaseFileError as e:
            print(e)
            return 1
        name, expr, label = cf["layout"], None, cf["name"]
        if name not in LAYOUTS:
            if name.isidentifier():          # a bare word that is not a named layout: most likely a typo
                import difflib
                near = difflib.get_close_matches(name, LAYOUTS, n=1)
                print(f"{args[0]}: layout {name!r} is not a named layout"
                      + (f" (did you mean {near[0]!r}?)" if near else "") + "; the names are: " + ", ".join(LAYOUTS))
                return 1
            name, expr = cf["name"], cf["layout"]
        tag = f"file_{cf['name']}"           # scratch files in build/ are per case file, not per layout name
        stl_dir = img_dir = STL / cf["name"]
        plate_file, png_file = (f"{cf['name']}.stl", f"{cf['name']}.png")
    else:
        name = args[0] if args else "empty"
        expr = args[1] if len(args) > 1 else None
        label, notes = "default", []
        stl_dir, img_dir = STL, IMG
        tag = f"case_{name}"
        plate_file, png_file = (f"case_{name}.stl", f"case_{name}.png")
    print(casefile.summary(P, label))
    for n in notes:
        print(n)
    try:
        lay = case_layout(name, expr)
    except LayoutError as e:
        print(e)
        return 1
    for w in lay.warnings:
        print("warn:", w)
    for pk in lay.pockets:
        print(f"pocket {pk.path}: {pk.size[0]:.2f} x {pk.size[1]:.2f}")
    gr = groove_list(P, lay)
    pred = predict_divided(P, lay, gr)
    print(f"predicted base {pred['base']['volume']:.2f} mm3 bbox {pred['base']['bbox']}, "
          f"lid {pred['lid']['volume']:.2f} mm3 bbox {pred['lid']['bbox']}")
    print("latch estimate:", {k: round(v, 3) for k, v in forces(P).items()})
    OUT.mkdir(exist_ok=True)
    ok, final, sharp = True, None, None
    for stage, fil, tol in (("stage1", False, None), ("stage2", True, 0.03)):
        b, l = parts(fil, lay)
        if not fil:
            sharp = (b, l)
        pp = {"base": to_print_base(b), "lid": to_print_lid(l)}
        for pn in ("base", "lid"):
            p = dict(bbox=pred[pn]["bbox"], volume=pred[pn]["volume"], bodies=1)
            if tol:
                p["volume_tol"] = tol
            rep = check(pp[pn], p, name=f"{tag}_{pn}_{stage}", out_dir=OUT, preview=False)
            ok &= rep["status"] == "PASS"
        final = pp
    if ok:
        import check_divided
        ok &= check_divided.run(lay, gr, *sharp)
    if not ok:
        print("build_case: check not PASS, nothing exported")
        return 1
    import plate
    try:
        w, d, ntri = plate.merge(OUT / f"{tag}_base_stage2.stl", OUT / f"{tag}_lid_stage2.stl", OUT / f"{tag}_plate.stl")
    except plate.PlateError as e:
        print(f"build_case: plate: {e}; nothing exported")
        return 1
    stl_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUT / f"{tag}_plate.stl", stl_dir / plate_file)
    _preview([(f"case {name} base (print)", final["base"], "#3b6ea8"),
              (f"case {name} lid (print)", final["lid"], "#c0793a")], img_dir / png_file)
    rel = stl_dir.relative_to(HERE.parent)
    print(f"plate {w:.1f} x {d:.1f} mm, {ntri} triangles (beds under {d:.0f} mm: split to objects, print one at a time)")
    print(f"exported {rel}/{plate_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
