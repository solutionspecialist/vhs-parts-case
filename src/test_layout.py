"""Layout engine checks: expected values (derived by hand) printed next to measured ones.
Run: python test_layout.py   -> exits 1 on any MISMATCH.
Interior 186 x 100 and t = 1.2 are ESTIMATES until the cabinet slot is measured."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout import REST, LayoutError, cols, grid, grooves, rows, solve, swept_y_extent

W, H, T = 186.0, 100.0, 1.2
fails = 0


def row(name, expected, measured, ok):
    global fails
    fails += not ok
    print(f"{'OK      ' if ok else 'MISMATCH'} {name}: expected {expected} | measured {measured}")


def sizes(lay):
    return sorted((round(w, 2), round(h, 2)) for w, h in (p.size for p in lay.pockets))


def expect_error(name, fn, fragment):
    try:
        fn()
        row(name, f"error containing '{fragment}'", "no error", False)
    except LayoutError as e:
        row(name, f"error containing '{fragment}'", str(e), fragment in str(e))


# 1. grid(2, 3): cols (186 - 2*1.2)/3 = 61.2; rows (100 - 1.2)/2 = 49.4
lay = solve(grid(2, 3), W, H, T)
row("grid 2x3 pockets", [(61.2, 49.4)] * 6, sizes(lay), sizes(lay) == [(61.2, 49.4)] * 6)
par = sum(d.runs == "x" for d in lay.dividers)
perp = sum(d.runs == "y" for d in lay.dividers)
row("grid 2x3 dividers (parallel, perpendicular)", (1, 4), (par, perp), (par, perp) == (1, 4))
row("grid 2x3 warnings", 0, len(lay.warnings), not lay.warnings)

# 2. mixed: col A 42; col B 186 - 42 - 1.2 = 142.8.
#    A rows: 89 + (100 - 89 - 1.2) = 9.8.  B rows: 13 + 85.8.  13-strip cols: 77 + (142.8 - 77 - 1.2) = 64.6
mixed = cols((42, rows(89, REST)), (REST, rows((13, cols(77, REST)), REST)))
lay = solve(mixed, W, H, T)
exp = sorted([(42.0, 89.0), (42.0, 9.8), (77.0, 13.0), (64.6, 13.0), (142.8, 85.8)])
row("mixed pockets", exp, sizes(lay), sizes(lay) == exp)
row("mixed warnings (9.8, 13, 13 under 18)", 3, len(lay.warnings), len(lay.warnings) == 3)

# 3. overfull: 100 + 100 + 1.2 - 186 = 15.2
expect_error("overfull cols(100, 100)", lambda: solve(cols(100, 100), W, H, T), "over by 15.20")
# 4. underfull: 186 - 1.2 - 42 - 77 = 65.8
expect_error("underfull cols(42, 77)", lambda: solve(cols(42, 77), W, H, T), "65.80 mm unassigned")

# 5. swing widening, axis on the parting plane (0, 0), divider faces at y = 10 and 11.2, top 1.5 up.
#    Far top corner sweeps to radius sqrt(11.2^2 + 1.5^2) = 11.300 -> +0.100; near face doesn't move out.
ext = swept_y_extent(10.0, 11.2, -25.0, 1.5, 0.0, 0.0, 2.0)
exp_hi = math.hypot(11.2, 1.5)
row("swing far edge", f"{exp_hi:.3f}", f"{ext[1]:.3f}", abs(ext[1] - exp_hi) < 0.005)
row("swing near edge", "10.000", f"{ext[0]:.3f}", abs(ext[0] - 10.0) < 0.005)

# 6. grooves on grid(2,3) with that axis: parallel groove = 1.2 + widening + 2*0.2; perpendicular = 1.6
lay = solve(grid(2, 3), W, H, T)
gs = grooves(lay, 0.0, 0.0, engaged=1.5, groove_depth=2.0)
pg = next(g for g, d in zip(gs, lay.dividers) if d.runs == "x")
r_far = 49.4 + 1.2
exp_w = 1.2 + (math.hypot(r_far, 1.5) - r_far) + 0.4
got_w = pg.rect[3] - pg.rect[1]
row("parallel groove width at r=49.4", f"{exp_w:.3f}", f"{got_w:.3f}", abs(got_w - exp_w) < 0.005)
qg = next(g for g, d in zip(gs, lay.dividers) if d.runs == "y")
row("perpendicular groove width", "1.600", f"{qg.rect[2] - qg.rect[0]:.3f}", abs(qg.rect[2] - qg.rect[0] - 1.6) < 1e-9)

print(f"\n{'ALL OK' if not fails else f'{fails} MISMATCH'}")
sys.exit(1 if fails else 0)
