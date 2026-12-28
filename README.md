# VHS Parts Case

**Be kind, rewind: parametric clamshell parts cases for VHS cabinets.**

3D-printed storage cases about the size of a VHS tape in its cardboard sleeve (192.4 × 103.7 × 27.9 mm) that slide
into the slots of a thrift-store VHS cabinet. Measure a different drawer, rack or cabinet and the build sizes the case
to fit it (see [Fit](#fit)). Each case has a printed hinge, a snap latch built into its lid, and
dividers you describe in one line of text. Ask for a layout, get one STL with the base and lid laid out side by side, already checked.

![Four labelled cases standing in a VHS cabinet drawer](images/photos/00_cover_cases_in_drawer.jpg)

## What you get

- **Hinge:** two knuckle zones on the spine, each held by a pin cut from ordinary 1.75 mm PLA filament, so the whole
  case is printed. 2 × 30 mm steel dowel pins are an option.
- **Latch:** four slit-cut spring beams with snap bumps in the base, clicking into windows in the lid's lip. Lift at the
  grip to open, like a VHS clamshell. No extra parts.
- **Dividers:** a layout is a split tree such as `cols(REST, REST, REST)`. Dividers are printed with the base, and the
  lid gets matching grooves. Pockets, groove widths and the lid's closing swing are computed and checked in code.
- **Checked builds:** every build compares predicted against measured volumes, checks clearances and the latch, and
  sweeps the lid through its full swing. It refuses to export if anything fails.

## Photos

All printed in black PETG.

| | |
|---|---|
| ![Three closed cases stacked, with labels on the front faces](images/photos/01_stack_labelled.jpg) | ![small_parts case closed, with a VHS-style label on the lid](images/photos/02_small_parts_lid_label.jpg) |
| Labels go on the front face, which faces up in the cabinet. | `small_parts` closed, with a printed lid label. |
| ![small_parts case open, filled with Dupont connectors and crimp strips](images/photos/03_small_parts_open.jpg) | ![big_plus_three case open, holding screws and washers](images/photos/04_big_plus_three_open.jpg) |
| `small_parts`: a crimp-kit layout. Lid grooves mirror the dividers. | `big_plus_three`: one large pocket and three small ones. |
| ![thirds case open, holding three dev boards in anti-static bags](images/photos/06_thirds_open.jpg) | ![empty case open, no dividers](images/photos/07_empty_open.jpg) |
| `thirds`: three equal pockets. | `empty`: no dividers. |
| ![Case with the lid opened flat, showing both hinge zones](images/photos/05_big_plus_three_lid_flat_hinge.jpg) | ![Closed case next to a 30 cm ruler](images/photos/10_scale_ruler.jpg) |
| The lid opens to about 190° on two hinge zones with steel pins. | Scale: 192.4 mm long. |
| ![Front edge of a closed case, showing a snap bump seated in its lid window](images/photos/08_latch_closed.jpg) | ![Base front edge with the lid lifted, showing the slit under the spring beam](images/photos/09_latch_slit_under_beam.jpg) |
| Latch closed: the snap bump sits in a window in the lid's lip. | A 0.4 mm slit under each spring beam lets the bump flex (photo: the earlier 28 mm beam; now 22 mm). |

## Fit

The prebuilt STLs fit the slots of the cabinet below (193 × 110 × 28.5 mm). For anything else, measure the space and
build your own.

![The two-drawer VHS cabinet the case was sized for, with an Add'n Stac logo](images/photos/11_cabinet_add_n_stac.jpg)

The cabinet it was sized for: a two-drawer Add'n Stac VHS cabinet.

**Measuring.** Measure the inside of the space the case will go in: length, height and depth, in mm, at the narrowest
point. Don't worry about which is which. The build takes the longest as the case's length and the shortest as its
thickness. The hinge sticks out 5.5 mm along one long edge. That comes out of the middle measurement, so the finished
case fits the space with the hinge on any side.

If the space has a gap at least 6 mm deep along one long edge, you can measure to the bottom of the gap and put the
hinge into it. The cabinet above has one between the 6 mm bumps at each end of its slot floor, which is why its height
is 110 and not 104. The case comes out 6 mm taller that way. The build prints where the hinge sections are, and whatever
the case rests on has to stay clear of them.

**Case file.** Copy `cases/example.toml`, give it a name of your own (letters, digits, `-` and `_`), and put in your
measurements and a layout:

```toml
size = [200, 115, 30]
layout = "thirds"
```

`layout` is a name from the table under [Layout syntax](#layout-syntax), or your own, such as
`"cols(40, REST, 22)"`. To change the gap between the case and the space, add `clearance` (default 0.3 mm per side).
Printed parts usually come out a little under size, so 0.3 ends up nearer 0.5 in practice.

Three optional settings tune the case for your printer and what you put in it:

```toml
pin = "filament"     # or "steel" for 2 x 30 mm dowel pins
hole_adjust = 0.0    # mm added to every hinge hole, -0.2 to +0.2 (see Printing: hinge pins)
latch_adjust = 0.0   # mm added to the latch bump, -0.3 to +0.1; + is firmer, - is softer
```

`latch_adjust` changes how hard the lid holds and how hard it is to open, together. +0.1 is roughly 15 % firmer and
−0.1 roughly 15 % softer (estimates, not measurements). Steps under about 0.05 mm probably won't print any
differently. +0.1 is the most the latch's spring beams can carry.

**Building.**

```
python src/build_case.py cases/my_rack.toml
```

Before it builds, it prints the case size so you can check it against your space:

```
my_rack: space 200 x 115 x 30 mm, clearance 0.3
  case       199.4 x 108.7 x 29.4   (114.2 tall with the hinge)
  hinge      28.7 to 60.3 mm in from each end
  interior   194.6 x 102.5
  hinge pin  filament, holes 1.85 base / 1.95 lid
  latch      bump 0.80 mm (overlap 0.60)
```

The STL (base and lid on one plate) and a preview go to `stl/my_rack/`, named after the file. To work the size out by hand at the default
clearance: longest − 0.6, middle − 6.3, shortest − 0.6. For a second layout in the same space, copy the file and
change the `layout` line.

**Limits.** The space has to be at least 177.4 mm long, because the latch springs are a fixed size, and at least
30.5 mm high and 13.1 mm thick. Layouts with fixed pocket sizes, like `big_plus_three`, can be too big for a smaller
space; the error says by how much. So far it has only been tried in one cabinet. If yours doesn't fit,
[open an issue](../../issues/new?template=doesnt-fit.yml) with your case file.

## Quick start

Python 3.13 and the pinned requirements (CAD kernel included):

```
pip install -r requirements.txt
python src/build_case.py thirds
```

That writes `stl/case_thirds.stl` (base and lid side by side, already in print orientation) and a preview in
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
- A child is a size or a `(size, subtree)` pair, for example `cols((42, rows(REST, REST)), REST)`: a 42 mm column split into two equal pockets, and one big pocket beside it.
- A plain number is the clear width in millimetres between divider faces, `fr(n)` is a ratio share of what is
  left, and `REST` is `fr(1)`.
- Overfull and underfull layouts are errors that say by how much. A pocket under 18 mm triggers a warning.

At the prebuilt size the interior is 187.6 × 97.5 mm (the table below); a build from a case file prints its own.
Dividers are 1.2 mm thick.

| Name | Layout | Pockets | For |
|---|---|---|---|
| `thirds` | `cols(REST, REST, REST)` | 3 × 61.7 × 97.5 | general |
| `grid_2x4` | `grid(2, 4)` | 8 × 46.0 × 48.1 | sorted small parts: screws, nuts, fuses |
| `three_lanes` | `rows(REST, REST, REST)` | 3 × 187.6 × 31.7 | long things: markers, bits, pin headers |
| `big_plus_three` | `cols(120, (REST, rows(REST, REST, REST)))` | 120 × 97.5 + 3 × 66.4 × 31.7 | one bulky item and small parts |
| `small_parts` | see `src/layouts.py` | 166.4 × 30, 2 × 82.6 × 32.5, 5 × 32.3 × 32.5, 20 × 97.5 | a mixed kit: one long trough, 7 small pockets, a narrow side column (sized for a Dupont crimp kit) |
| `big_plus_six` | see `src/layouts.py` | 80 × 97.5 + 6 × 34.7 × 48.1 | one bulk item plus six sorted ones (sized for screws by length: 10-24 up to 1½") |
| `six_plus_eight` | see `src/layouts.py` | 6 × 30.3 × 48.1 (hinge side) + 8 × 22.4 × 48.1 (front) | 14 small sorted items, with the wider pockets along the hinge |
| `empty` | `REST` | 1 × 187.6 × 97.5 | no dividers |

**Latch rule (R8):** a hinge-to-latch divider that would meet the front wall within a latch beam's span (plus
3 mm) stops 1.0 mm short of it (more with a firmer `latch_adjust`), so it can't brace the beam. The latch behaves the same in every layout. The pockets
are open at those 1 mm gaps, so very small parts can pass between neighbours at the front.

## Printing

- Material: PETG. Designed for a 0.4 mm nozzle and 0.2 mm layers with a 0.25 mm first layer (floors and lid plate are
  1.65 mm). Printed on a Sovol SV06 Plus.
- **Solid floors:** set the bottom shell layers to 8 (`bottom_shell_layers` in OrcaSlicer). The 1.65 mm floor and lid
  plate are 8 layers (0.25 + 7 × 0.2), so they print solid instead of with sparse infill in the middle. On
  `six_plus_eight` this added about 8 g compared with 3 bottom layers.
- **One file per case.** Each STL holds the base and the lid side by side, 10 mm apart: 192.4 × 228.4 mm for the
  prebuilt cases. On a smaller bed, use your slicer's "split to objects" (PrusaSlicer, OrcaSlicer, Bambu Studio; Cura
  needs the free Mesh Tools plugin), delete one part and print them one at a time.
- The STLs are already in print orientation. The design avoids supports (45° hinge gussets, bridges of 30 mm or less),
  but check your slicer's preview.
- **Hinge pins (default: filament).** Close the case, push 1.75 mm PLA filament straight off the spool through each
  hinge zone until it comes out the far side, then cut it flush at both ends (the pin ends up 31.6 mm). The pin holds by friction in the 1.85 mm base holes and turns in
  the 1.95 mm lid hole. Tested with filament measuring 1.60 to 1.70 mm: about 100 open-and-close cycles with no pin
  movement. If a pin ever walks out, melt a small head into the countersink at each end. To take the lid off, push the
  pin out with a spare piece of filament.
- **Tuning the holes.** Printers make holes a little differently. `src/build_pin_coupon.py` builds a test block with
  holes from 1.65 to 2.05 mm. Find the first hole your filament goes all the way into with a little drag, and set
  `hole_adjust` in your case file to that size minus 1.85 (for example, 1.90 gives `hole_adjust = 0.05`).
- **Steel pins (option).** Set `pin = "steel"` for two 2 × 30 mm stainless dowel pins: 2.0 mm press fit in the base,
  2.3 mm free turning in the lid. `src/build_coupon.py` builds a test block and hinge coupon for those. The two hole
  sets are not interchangeable, so the STLs in `stl/` are for filament pins only.

## Status

Printed and tested: `empty` (fits every slot of the cabinet it was designed for, with filament pins), `thirds`,
`big_plus_three`, `small_parts`, `big_plus_six`, `three_lanes` and `grid_2x4`. `six_plus_eight` has been printed, but its
hinge, latch and pockets have not been tested yet. The current
latch (22 mm beams, 0.8 mm bump) was tested on `three_lanes` holding about 390 g upside down and on `grid_2x4`; the
older printed cases have the earlier, softer latch. Only PETG has been tried.

## Repository layout

- `src/`: the generator. `build_case.py` is the command-line entry point, `params.py` holds every dimension and tags
  each as measured, decided, assumed or derived. `tooling/` holds the shared check code.
- `cases/`: `example.toml`, a case file to copy (see [Fit](#fit)).
- `stl/`, `images/`: prebuilt files and CAD previews for the named layouts above. Builds from a case file go in a
  subfolder named after the file.
- `images/photos/`: photos of printed cases.
- `docs/DESIGN.md`: why it is built this way, including what was tried and rejected.
- `ROADMAP.md`: what is planned.

## Licence and credit

The code is MIT ([LICENSE](LICENSE)). The designs, STL files and images are CC BY 4.0
([LICENSE-DESIGNS.md](LICENSE-DESIGNS.md)). Credit "solutionspecialist" on GitHub and "foundunderground" on Printables.

The CAD code and docs were written with help from Claude (Anthropic); every case was printed and tested by hand.

The hinge was informed by a GPL-2.0 storage box from Printables, used as a reference for the general approach only.
No files or geometry from it are included. See `docs/DESIGN.md`.
