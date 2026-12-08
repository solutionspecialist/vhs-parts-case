"""Cabinet files: fit the case to a space other than the default slot.

Scaffold
  Purpose   cabinet file (TOML) -> slot_w, slot_h, slot_t, slot_fit and the derived L, D, T written into params.P.
            Everything else in the build is unchanged.
  Interface load(path) -> dict {name, size, slot_fit}        raises CabinetError (all problems at once)
            apply(P, cab) -> list[str] notes                  writes P in place; raises CabinetError
            summary(P, name) -> str                           the size lines printed before every build
  File      name = "my_rack"            required, [a-z0-9_-]; output goes to stl/<name>/ and images/<name>/
            size = [200, 115, 30]       required, the inside of the space in mm, any order
            slot_fit = 0.3              optional (default 0.3), clearance per side
  Sizes     longest -> slot_w -> L = slot_w - 2 fit; middle -> slot_h -> D = slot_h - hinge_allow (6.0) - fit;
            shortest -> slot_t -> T = slot_t - 2 fit. The hinge (5.5 past the spine) always comes out of the middle one.
  State     P is changed IN PLACE: every module imports params.P and binds it as a default argument, so a new dict
            would leave them reading the old one. Call apply() once, before anything is built.
  Failure   CabinetError (a ValueError) with one line per problem. Nothing is written to P unless every check passes.
"""
import difflib
import re
import tomllib
from pathlib import Path

from params import envelope, hinge, interior, minimums

KEYS = ("name", "size", "slot_fit")
FIT_DEFAULT = 0.3
FIT_MAX = 1.0       # ASSUMED: more than 1 mm per side is almost certainly a typo
FIT_TIGHT = 0.2     # below this: a warning (printed outlines run ~0.18/side under, so it still fits, tightly)


class CabinetError(ValueError):
    pass


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def load(path):
    """Read and check a cabinet file. Returns {name, size (as given), slot_fit}."""
    path = Path(path)
    if not path.is_file():
        raise CabinetError(f"{path}: no such file")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise CabinetError(f"{path}: not a valid TOML file ({e})")
    errs = []
    for k in data:
        if k not in KEYS:
            near = difflib.get_close_matches(k, KEYS, n=1)
            errs.append(f"unknown setting '{k}'" + (f" (did you mean '{near[0]}'?)" if near else "")
                        + f"; the settings are: {', '.join(KEYS)}")
    name = data.get("name")
    if name is None:
        errs.append("'name' is missing: it names the output folder, e.g. name = \"my_rack\"")
    elif not isinstance(name, str) or not re.fullmatch(r"[a-z0-9_-]+", name):
        errs.append(f"name = {name!r}: use lower-case letters, digits, '-' and '_' only")
    size = data.get("size")
    if size is None:
        errs.append("'size' is missing: the inside of the space in mm, e.g. size = [200, 115, 30]")
    elif not isinstance(size, list) or len(size) != 3 or not all(_num(v) for v in size):
        errs.append(f"size = {size!r}: needs exactly three numbers in mm, e.g. [200, 115, 30]")
    elif any(v <= 0 for v in size):
        errs.append(f"size = {size!r}: every measurement must be more than 0")
    fit = data.get("slot_fit", FIT_DEFAULT)
    if not _num(fit):
        errs.append(f"slot_fit = {fit!r}: needs a number in mm")
    elif not 0 <= fit <= FIT_MAX:
        errs.append(f"slot_fit = {fit}: must be between 0 and {FIT_MAX} mm")
    if errs:
        raise CabinetError(f"{path}:\n  " + "\n  ".join(errs))
    return {"name": name, "size": list(size), "slot_fit": float(fit)}


def apply(P, cab):
    """Write the cabinet into P (in place) after checking the case is big enough. Returns notes to print."""
    w, h, t = sorted((float(v) for v in cab["size"]), reverse=True)
    trial = dict(P, slot_w=w, slot_h=h, slot_t=t, slot_fit=cab["slot_fit"])
    L, D, T = envelope(trial)
    mL, mD, mT = minimums(trial)
    errs = []
    for label, got, low, extra in (("length", L, mL, 2 * cab["slot_fit"]),
                                   ("height", D, mD, (h - D)),
                                   ("thickness", T, mT, 2 * cab["slot_fit"])):
        if got < low - 1e-9:
            errs.append(f"case {label} would be {got:.1f} mm, under the {low:.1f} mm minimum: "
                        f"the space's {label} must be at least {low + extra:.1f} mm")
    if errs:
        raise CabinetError("size " + " x ".join(f"{v:g}" for v in cab["size"]) + " is too small:\n  " + "\n  ".join(errs))
    P.update(slot_w=w, slot_h=h, slot_t=t, slot_fit=cab["slot_fit"], L=L, D=D, T=T, grip_x=L / 2)
    notes = []
    if cab["slot_fit"] < FIT_TIGHT:
        notes.append(f"warning: slot_fit {cab['slot_fit']:g} is tight (printed parts usually run ~0.18 mm/side under)")
    return notes


def summary(P, name):
    """The size lines printed before a build."""
    z = hinge(P)["zones"]
    W, H = interior(P)
    with_hinge = P["D"] + hinge(P)["protrude"]
    return "\n".join([
        f"cabinet {name}: space {P['slot_w']:g} x {P['slot_h']:g} x {P['slot_t']:g} mm, slot_fit {P['slot_fit']:g}",
        f"  case       {P['L']:.1f} x {P['D']:.1f} x {P['T']:.1f}   ({with_hinge:.1f} tall with the hinge)",
        f"  hinge      {z[0]['lo']:.1f} to {z[0]['hi']:.1f} mm in from each end",
        f"  interior   {W:.1f} x {H:.1f}",
    ])
