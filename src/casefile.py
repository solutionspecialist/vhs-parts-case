"""Case files: one TOML file describes one case: the space it fits and its layout.

Scaffold
  Purpose   case file -> slot_w, slot_h, slot_t, slot_fit and the derived L, D, T written into params.P, plus the layout.
            Everything else in the build is unchanged.
  Interface load(path) -> dict {name, size, layout, clearance}  raises CaseFileError (all problems at once)
            apply(P, cf) -> list[str] notes                       writes P in place; raises CaseFileError
            summary(P, name) -> str                               the size lines printed before every build
  File      size = [200, 115, 30]       required, the inside of the space in mm, any order
            layout = "thirds"           required, a name from layouts.py or an expression like "cols(40, REST, 22)"
            clearance = 0.3             optional (default 0.3), gap per side to the space (P["slot_fit"])
            The file's name without .toml names the output: stl/<name>/. Letters, digits, '-' and '_' only.
  Sizes     longest -> slot_w -> L = slot_w - 2 fit; middle -> slot_h -> D = slot_h - hinge_allow (6.0) - fit;
            shortest -> slot_t -> T = slot_t - 2 fit. The hinge (5.5 past the spine) always comes out of the middle one.
  State     P is changed IN PLACE: every module imports params.P and binds it as a default argument, so a new dict
            would leave them reading the old one. Call apply() once, before anything is built.
  Failure   CaseFileError (a ValueError) with one line per problem. Nothing is written to P unless every check passes.
"""
import difflib
import re
import tomllib
from pathlib import Path

from params import envelope, hinge, interior, minimums

KEYS = ("size", "layout", "clearance")
FIT_DEFAULT = 0.3
FIT_MAX = 1.0       # ASSUMED: more than 1 mm per side is almost certainly a typo
FIT_TIGHT = 0.2     # below this: a warning (printed outlines run ~0.18/side under, so it still fits, tightly)


class CaseFileError(ValueError):
    pass


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def load(path):
    """Read and check a case file. Returns {name (from the file name), size (as given), layout, clearance}."""
    path = Path(path)
    if not path.is_file():
        raise CaseFileError(f"{path}: no such file")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise CaseFileError(f"{path}: not a valid TOML file ({e})")
    errs = []
    for k in data:
        if k not in KEYS:
            near = difflib.get_close_matches(k, KEYS, n=1)
            errs.append(f"unknown setting '{k}'" + (f" (did you mean '{near[0]}'?)" if near else "")
                        + f"; the settings are: {', '.join(KEYS)}")
    name = path.stem
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        errs.append(f"file name {path.name!r}: use letters, digits, '-' and '_' only (it names the output folder)")
    size = data.get("size")
    if size is None:
        errs.append("'size' is missing: the inside of the space in mm, e.g. size = [200, 115, 30]")
    elif not isinstance(size, list) or len(size) != 3 or not all(_num(v) for v in size):
        errs.append(f"size = {size!r}: needs exactly three numbers in mm, e.g. [200, 115, 30]")
    elif any(v <= 0 for v in size):
        errs.append(f"size = {size!r}: every measurement must be more than 0")
    layout = data.get("layout")
    if layout is None:
        errs.append("'layout' is missing: a name such as \"thirds\", or an expression such as \"cols(40, REST, 22)\"")
    elif not isinstance(layout, str) or not layout.strip():
        errs.append(f"layout = {layout!r}: needs text in quotes, e.g. layout = \"thirds\"")
    fit = data.get("clearance", FIT_DEFAULT)
    if not _num(fit):
        errs.append(f"clearance = {fit!r}: needs a number in mm")
    elif not 0 <= fit <= FIT_MAX:
        errs.append(f"clearance = {fit}: must be between 0 and {FIT_MAX} mm")
    if errs:
        raise CaseFileError(f"{path}:\n  " + "\n  ".join(errs))
    return {"name": name, "size": list(size), "layout": layout.strip(), "clearance": float(fit)}


def apply(P, cf):
    """Write the case file's size into P (in place) after checking the case is big enough. Returns notes to print."""
    w, h, t = sorted((float(v) for v in cf["size"]), reverse=True)
    trial = dict(P, slot_w=w, slot_h=h, slot_t=t, slot_fit=cf["clearance"])
    L, D, T = envelope(trial)
    mL, mD, mT = minimums(trial)
    errs = []
    for label, got, low, extra in (("length", L, mL, 2 * cf["clearance"]),
                                   ("height", D, mD, (h - D)),
                                   ("thickness", T, mT, 2 * cf["clearance"])):
        if got < low - 1e-9:
            errs.append(f"case {label} would be {got:.1f} mm, under the {low:.1f} mm minimum: "
                        f"the space's {label} must be at least {low + extra:.1f} mm")
    if errs:
        raise CaseFileError("size " + " x ".join(f"{v:g}" for v in cf["size"]) + " is too small:\n  " + "\n  ".join(errs))
    P.update(slot_w=w, slot_h=h, slot_t=t, slot_fit=cf["clearance"], L=L, D=D, T=T, grip_x=L / 2)
    notes = []
    if cf["clearance"] < FIT_TIGHT:
        notes.append(f"warning: clearance {cf['clearance']:g} is tight (printed parts usually run ~0.18 mm/side under)")
    return notes


def summary(P, name):
    """The size lines printed before a build."""
    z = hinge(P)["zones"]
    W, H = interior(P)
    with_hinge = P["D"] + hinge(P)["protrude"]
    return "\n".join([
        f"{name}: space {P['slot_w']:g} x {P['slot_h']:g} x {P['slot_t']:g} mm, clearance {P['slot_fit']:g}",
        f"  case       {P['L']:.1f} x {P['D']:.1f} x {P['T']:.1f}   ({with_hinge:.1f} tall with the hinge)",
        f"  hinge      {z[0]['lo']:.1f} to {z[0]['hi']:.1f} mm in from each end",
        f"  interior   {W:.1f} x {H:.1f}",
    ])
