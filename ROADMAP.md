# Roadmap

Roughly in order. Nothing here is promised; it is what I plan to try.

## Next

1. **Filament hinge pin.** A pin profile for 1.75 mm filament so the whole case is printable. Needs a coupon with
   holes around 1.6 to 1.95 mm, a retention method (melted head, glue or a countersink so a melted head sits flush),
   and a cycle test of several hundred open-and-close cycles. Steel stays the default until the filament pin passes.
2. **Configurable cabinet dimensions.** The slot size and floor bumps are measured on one cabinet and hard-coded in
   `src/params.py`. Move them to a config file or command-line flags, and write a short "how to measure your slot"
   guide, so the case can be fitted to other cabinets.
3. **Print the three untried layouts** (`hardware`, `long_items`, `big_plus_three`) and report what needs changing.
   `long_items` comes first because it is the only one built entirely from hinge-parallel dividers.
4. **Continuous integration.** Run `src/test_layout.py` on every push. Run the full builds of every named layout on
   releases and on pull requests that touch geometry (a build takes minutes, so not on every push).
5. **Measured or assumed.** Many parameters in `src/params.py` are tagged `ASSUMED`. List which are measured and which
   are guesses so readers know what to trust.

## Maybe

- An option to stop the lid at a set opening angle (today the desk stops it at about 191°, or a hinge gusset at
  about 198° off an edge).
- Other printers and materials, from reports (PETG on one printer is all that is tried).
- An issue template for "doesn't fit my cabinet" that asks for the slot measurements.
- A sealed-pocket variant, if anyone needs it: the latch rule currently leaves 1 mm gaps at the front of some dividers.
- An Orca Slicer project and print profile per named layout, and a photo gallery.
- Confirm and credit the author of the GPL-2.0 Printables box that informed the hinge approach (three candidate
  models are listed in `docs/dev-notes/TASKS.md`).

## Known limitations

- Layouts are guillotine trees: every cut spans its whole region. An L-shaped pocket must come from nesting.
- Pockets are not sealed at the front where the latch rule shortens a divider.
- Tested on one cabinet, one printer, one material.
- The hinge pins are pressed in and cannot be removed. A cracked knuckle means reprinting that part.
