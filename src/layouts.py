"""Named layouts for build.py. Trees use layout.py's cols / rows / grid / REST."""
from layout import cols, rows, grid, REST

LAYOUTS = {
    "empty": REST,                       # one pocket, no dividers, no grooves (D2 flex-test print)
    "thirds": cols(REST, REST, REST),   # 3 equal pockets, dividers run hinge -> latch (user 2026-12-01)
    "long_items": rows(REST, REST, REST),   # 3 full-length slots, dividers parallel to the hinge: bits, wires, headers
    "hardware": grid(2, 4),                 # 8 pockets 46.0 x 48.1: screws, nuts, standoffs, fuses
    "big_plus_three": cols(120, (REST, rows(REST, REST, REST))),   # 120 x 97.5 pocket + 3 x (66.4 x 31.7)
    "custom_dupont": cols((REST, rows(30, (REST, cols(REST, REST)), (REST, cols(REST, REST, REST, REST, REST)))), 20),   # Dupont crimp kit: crimp-end trough, 7-pin + 6-pin, 1-5 pin snug smalls, 90 mm crimp column (user 2026-12-02)
    "screws_10_24": cols(80, (REST, rows(REST, REST)), (REST, rows(REST, REST)), (REST, rows(REST, REST))),   # 10-24 pan heads by length: 80 x 97.5 for 1-1/2" (~69, ~390 g) + 6 x (34.7 x 48.1) for 1-1/4 .. 3/8 (user 2026-12-09)
    "grid_2x3": grid(2, 3),
    "mixed_demo": cols((42, rows(89, REST)), (REST, rows((13, cols(77, REST)), REST))),
}
