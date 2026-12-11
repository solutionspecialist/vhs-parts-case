# Roadmap

Roughly in order. Nothing here is promised; it is what I plan to try.

## Next

1. **Firmer latch range.** `latch_adjust` stops at +0.1 mm: the bump has to sit on the 2.8 mm spring beam. Going
   firmer needs a deeper lip and tongue or a steeper closing ramp. Only worth it if +0.1 isn't enough for someone.
2. **Latch checks without dividers.** The latch geometry checks run in builds with dividers and in `check_case.py`
   (default size only); a build with no dividers skips them. Run them in every build.
3. **Print the untried layout** (`grid_2x4`) and report what needs changing. `three_lanes` (hinge-parallel dividers
   only) was printed 2026-12-11 and is fine.
4. **Measured or assumed.** Many parameters in `src/params.py` are tagged `ASSUMED`. List which are measured and which
   are guesses so readers know what to trust.

## Maybe

- An option to stop the lid at a set opening angle (today the desk stops it at about 191°, or a hinge gusset at
  about 198° off an edge).
- Other printers and materials, from reports (PETG on one printer is all that is tried).
- Cabinet presets from "doesn't fit" reports, once a few other cabinets have been measured and printed.
- A sealed-pocket variant, if anyone needs it: the latch rule currently leaves 1 mm gaps at the front of some dividers.
- An Orca Slicer project and print profile per named layout, and a photo gallery.

## Known limitations

- Layouts are guillotine trees: every cut spans its whole region. An L-shaped pocket must come from nesting.
- Pockets are not sealed at the front where the latch rule shortens a divider.
- Tested on one cabinet, one printer, one material. Case files for other sizes build and pass every check, but no
  other size has been printed yet.
- The hinge pins are pressed in and cannot be removed. A cracked knuckle means reprinting that part.
