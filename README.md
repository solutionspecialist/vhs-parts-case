# VHS Parts Case

**Be kind, rewind: parametric clamshell parts cases for VHS cabinets.**

3D-printed storage cases about the size of a VHS tape in its cardboard sleeve (192.4 × 103.7 × 27.9 mm) that slide
into the slots of a thrift-store VHS cabinet. Plastic clamshell boxes are larger (about 200 × 120 × 30 mm), so in
storage sized for those the case fits loosely. Each case has a printed hinge, a snap latch built into its lid, and
dividers you describe in one line of text. Ask for a layout, get a base and a lid as STL files, already checked.

![thirds](images/case_thirds.png)

## What you get

- **Hinge:** two knuckle zones on the spine and two 2 × 30 mm stainless dowel pins, the only non-printed parts. A
  filament-pin version is on the [roadmap](ROADMAP.md).
- **Latch:** four slit-cut spring beams with snap bumps in the base, clicking into windows in the lid's lip. Lift at the
  grip to open, like a VHS clamshell. No extra parts.
- **Dividers:** a layout is a split tree such as `cols(REST, REST, REST)`. Dividers are printed with the base, and the
  lid gets matching grooves. Pockets, groove widths and the lid's closing swing are computed and checked in code.
- **Checked builds:** every build compares predicted against measured volumes, checks clearances and the latch, and
  sweeps the lid through its full swing. It refuses to export if anything fails.

## Fit

The case is sized to one cabinet: slots 193 × 110 × 28.5 mm with a 15 mm long, 6 mm tall bump at each end of the
floor. The case stands spine-down on the two bumps, and the hinge sits in the gap between them. The outer size is
192.4 × 103.7 × 27.9 mm.

**Your cabinet will differ.** Measure your slot and edit `slot_w`, `slot_h`, `slot_t`, `bump_l` and `bump_h` at the top
of `src/params.py`, then rebuild and read the check output. I have not tried other slot sizes, so treat that as
experimental. Making this a config file instead of an edit is on the roadmap.

## Quick start

Python 3.13 and the pinned requirements (CAD kernel included):

```
pip install -r requirements.txt
python src/build_case.py thirds
```

That writes `stl/case_thirds_base.stl` and `stl/case_thirds_lid.stl` (already in print orientation) and a preview in
`images/`. A build takes a few minutes.

Layouts live in `src/layouts.py`. You can also pass one on the command line:

```
python src/build_case.py my_case "cols(40, REST, 22)"
```

The expression is evaluated with only `cols`, `rows`, `grid`, `fr` and `REST` available.

## Layout syntax

- `cols(...)` splits left to right along the hinge, seen from above with the hinge toward you. Its dividers run from
  hinge to latch.
- `rows(...)` splits from the spine to the front. Its dividers run parallel to the hinge.
- `grid(r, c)` is `r` equal rows, each split into `c` equal columns.
- A child is a size or a `(size, subtree)` pair, for example `cols((42, rows(89, REST)), REST)`.
- A plain number is the clear width in millimetres between divider faces, `fr(n)` is a ratio share of what is
  left, and `REST` is `fr(1)`.
- Overfull and underfull layouts are errors that say by how much. A pocket under 18 mm triggers a warning.

The interior is 187.6 × 97.5 mm and dividers are 1.2 mm thick.

| Name | Layout | Pockets | For |
|---|---|---|---|
| `thirds` | `cols(REST, REST, REST)` | 3 × 61.7 × 97.5 | general |
| `hardware` | `grid(2, 4)` | 8 × 46.0 × 48.1 | screws, nuts, standoffs |
| `long_items` | `rows(REST, REST, REST)` | 3 × 187.6 × 31.7 | bits, wires, headers |
| `big_plus_three` | `cols(120, (REST, rows(REST, REST, REST)))` | 120 × 97.5 + 3 × 66.4 × 31.7 | one bulky item and small parts |
| `custom_dupont` | see `src/layouts.py` | 166.4 × 30, 2 × 82.6 × 32.5, 5 × 32.3 × 32.5, 20 × 97.5 | crimp-kit sorting: connectors, crimp strips |
| `empty` | `REST` | 1 × 187.6 × 97.5 | no dividers |

**Latch rule (R8):** a hinge-to-latch divider that would meet the front wall within a latch beam's span (plus
3 mm) stops 1.0 mm short of it, so it can't brace the beam. The latch behaves the same in every layout. The pockets
are open at those 1 mm gaps, so very small parts can pass between neighbours at the front.

## Printing

- Material: PETG. Designed for a 0.4 mm nozzle and 0.2 mm layers with a 0.25 mm first layer (floors and lid plate are
  1.65 mm). Printed on a Sovol SV06 Plus.
- The STLs are already in print orientation. The design avoids supports (45° hinge gussets, bridges of 30 mm or less),
  but check your slicer's preview.
- Hardware per case: two 2 × 30 mm stainless dowel pins. Measure yours: the holes are 2.0 mm (press fit in the base)
  and 2.3 mm (free turning in the lid), tuned on one print. `src/build_coupon.py` builds a pin-hole test block and a
  hinge coupon so you can tune them for your printer.

## Status

Printed and tested: the empty case (fits every slot of the cabinet it was designed for, the latch force was raised
by 0.1 mm of bump height and is firm), `thirds`, `big_plus_three` and `custom_dupont` (an example of a custom layout for a specific kit). `hardware` and `long_items` are built and pass
every check in CAD but are not printed yet. Only PETG has been tried.

## Repository layout

- `src/`: the generator. `build_case.py` is the command-line entry point, `params.py` holds every dimension and tags
  each as measured, decided, assumed or derived. `tooling/` holds the shared check code.
- `stl/`, `images/`: prebuilt files for the named layouts above.
- `docs/DESIGN.md`: why it is built this way, including what was tried and rejected.
- `ROADMAP.md`: what is planned.

## Licence and credit

The code is MIT ([LICENSE](LICENSE)). The designs, STL files and images are CC BY 4.0
([LICENSE-DESIGNS.md](LICENSE-DESIGNS.md)). Credit "solutionspecialist" on GitHub and "foundunderground" on Printables.

The hinge was informed by a GPL-2.0 storage box from Printables, used as a reference for the general approach only.
No files or geometry from it are included. See `docs/DESIGN.md`.
