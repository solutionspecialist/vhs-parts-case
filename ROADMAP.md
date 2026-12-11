# Roadmap

Roughly in order. Nothing here is promised; it is what I plan to try.

## Next

1. **Filament hinge pin.** A pin cut from 1.75 mm PLA filament, so the whole case is printable. Tested on branch
   `wip/filament-pin` with filament that measured 1.60 to 1.70 mm:
   - Test block (`src/build_pin_coupon.py`): 1.85 mm is the first hole the pin goes all the way into (turns with drag);
     1.95 mm spins freely.
   - Hinge coupon (`src/build_pin_hinge_coupon.py`): 1.85 mm through both base knuckles, 1.95 mm in the lid knuckle,
     3.6 mm countersinks at both outer faces. A flush-cut pin holds by friction alone; about 100 open-and-close cycles
     with no pin movement. Melted heads in the countersinks are an optional fallback, so the countersinks stay.
   - Not tested: a pin cut from a 1.60 mm thin spot, long-term creep, heat.
   - Done: the pin type is a setting, `P["pin"]` in `src/params.py` (`"filament"` default, `"steel"` for the
     2 x 30 dowel; the hole sets are not interchangeable). Every layout in `stl/` is rebuilt with filament holes;
     `src/check_case.py` checks the pin path. Cut the pin 31.6 mm (face to face) before melting the heads.
   - Full case printed 2026-12-10 (`case_empty`): hinge good, pin holds, closes and latches. Not yet confirmed: slot fit.
   - Remaining: update the README and `docs/DESIGN.md`.
2. **More case-file fields:** `pin` (filament or steel), `hole_adjust` and `latch_adjust` (mm added to the 0.8 mm bump,
   -0.3 to +0.3; lid windows and the R8 gap follow it). The latch default was firmed up on 2026-12-11 (see
   `docs/DESIGN.md`); `latch_adjust` is for printers and loads that need more or less.
3. **Print the untried layouts** (`hardware`, `long_items`) and report what needs changing.
   `long_items` comes first because it is the only one built entirely from hinge-parallel dividers.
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
