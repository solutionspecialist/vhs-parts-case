"""Named layouts for build.py. Trees use layout.py's cols / rows / grid / REST."""
from layout import cols, rows, grid, REST

LAYOUTS = {
    "empty": REST,                       # one pocket, no dividers, no grooves (D2 flex-test print)
    "thirds": cols(REST, REST, REST),   # 3 equal pockets, dividers run hinge -> latch (user 2026-12-01)
    "three_lanes": rows(REST, REST, REST),   # 3 full-length lanes, dividers parallel to the hinge (was long_items)
    "grid_2x4": grid(2, 4),                 # 8 pockets 46.0 x 48.1 (was hardware)
    "big_plus_three": cols(120, (REST, rows(REST, REST, REST))),   # 120 x 97.5 pocket + 3 x (66.4 x 31.7)
    "small_parts": cols((REST, rows(30, (REST, cols(REST, REST)), (REST, cols(REST, REST, REST, REST, REST)))), 20),   # trough + rows of 2 and 5 + 20 mm side column; sized for a Dupont crimp kit (was custom_dupont, user 2026-12-02)
    "big_plus_six": cols(80, (REST, rows(REST, REST)), (REST, rows(REST, REST)), (REST, rows(REST, REST))),   # 80 x 97.5 + 6 x (34.7 x 48.1); sized for 10-24 screws by length (was screws_10_24, user 2026-12-09)
    "six_plus_eight": rows((REST, cols(*[REST] * 6)), (REST, cols(*[REST] * 8))),   # 14 pockets: hinge-side row 6 x (30.3 x 48.1), latch-side row 8 x (22.4 x 48.1)
    "grid_2x3": grid(2, 3),
    "mixed_demo": cols((42, rows(89, REST)), (REST, rows((13, cols(77, REST)), REST))),
}
