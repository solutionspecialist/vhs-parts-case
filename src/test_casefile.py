"""Case-file tests. Pure Python (no CAD), so CI runs them on every push.

Expected values were written into the design outline before the code: cases/example.toml must reproduce the default P
key for key (so its STLs are byte-identical), test_a.toml (listed out of order) must sort to 200 x 115 x 30, and
every bad file below must be refused with its own message.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import casefile
import params

fails = 0


def row(label, expected, got):
    global fails
    ok = expected == got if not isinstance(expected, float) else abs(expected - got) < 1e-9
    fails += not ok
    print(f"{'ok ' if ok else 'BAD'} {label}: expected {expected!r}, got {got!r}")


def load_text(text, name="case"):
    d = Path(tempfile.mkdtemp())
    (d / f"{name}.toml").write_text(text)
    return casefile.load(d / f"{name}.toml")


def refused(label, text, must_say):
    global fails
    try:
        cab = load_text(text)
        casefile.apply(dict(params.P), cab)
    except casefile.CaseFileError as e:
        ok = must_say in str(e)
        fails += not ok
        print(f"{'ok ' if ok else 'BAD'} refused {label}: {str(e).splitlines()[-1].strip()}")
        return
    fails += 1
    print(f"BAD {label}: accepted, expected a refusal")


# example.toml == the default, key for key (byte-identical STLs depend on it)
cab = casefile.load(HERE.parent / "cases" / "example.toml")
Q = dict(params.P)
row("example.toml layout", "thirds", cab["layout"]); row("example.toml name", "example", cab["name"])
row("example.toml notes", [], casefile.apply(Q, cab))
row("example.toml keys that differ from the default", [], [k for k in params.P if Q[k] != params.P[k]])

# test_a.toml: [30, 200, 115] sorts to 200 x 115 x 30
cab = casefile.load(HERE / "test_cases" / "test_a.toml")
Q = dict(params.P)
casefile.apply(Q, cab)
row("test_a slot_w", 200.0, Q["slot_w"]); row("test_a slot_h", 115.0, Q["slot_h"]); row("test_a slot_t", 30.0, Q["slot_t"])
row("test_a L", 199.4, Q["L"]); row("test_a D", 108.7, Q["D"]); row("test_a T", 29.4, Q["T"])
row("test_a grip_x", 99.7, Q["grip_x"])
row("test_a interior W", 194.6, params.interior(Q)[0]); row("test_a interior H", 102.5, params.interior(Q)[1])
row("test_a hinge zone 1 starts", 28.71, round(params.hinge(Q)["zones"][0]["lo"], 2))
row("defaults untouched by apply on a copy", 192.4, params.P["L"])

# clearance
Q = dict(params.P)
casefile.apply(Q, load_text('layout = "thirds"\nsize = [200, 115, 30]\nclearance = 0.5\n'))
row("clearance 0.5: L", 199.0, Q["L"]); row("clearance 0.5: D", 108.5, Q["D"])
row("clearance 0.1 warns", True, bool(casefile.apply(dict(params.P), load_text('layout = "thirds"\nsize = [200, 115, 30]\nclearance = 0.1\n'))))

# minimums: exactly at the minimum is accepted, just under is refused
mL, mD, mT = params.minimums()
row("minimums (L, D, T)", (176.8, 24.2, 12.46), (round(mL, 2), round(mD, 2), round(mT, 2)))
Q = dict(params.P)
casefile.apply(Q, load_text(f'layout = "thirds"\nsize = [{mL + 0.6}, {mD + 6.3}, {mT + 0.6}]\n'))
row("at the minimum: accepted, L", round(mL, 6), round(Q["L"], 6))

# pin, hole_adjust, latch_adjust (2026-12-11). Expected values written before the code.
base = 'layout = "thirds"\nsize = [193, 110, 28.5]\n'
Q = dict(params.P); casefile.apply(Q, load_text(base + 'pin = "filament"\nhole_adjust = 0\nlatch_adjust = 0.0\n'))
row("explicit defaults: keys that differ from the default", [], [k for k in params.P if Q[k] != params.P[k]])
Q = dict(params.P); casefile.apply(Q, load_text(base + 'hole_adjust = 0.1\n'))
row("hole +0.1 filament: base, lid", (1.95, 2.05), (Q["fp_base_hole"], Q["fp_lid_hole"]))
row("hole +0.1 filament: steel holes untouched", (2.0, 2.3), (Q["pin_press"], Q["pin_clear"]))
Q = dict(params.P); casefile.apply(Q, load_text(base + 'pin = "steel"\nhole_adjust = -0.05\n'))
row("steel -0.05: pin, base, lid", ("steel", 1.95, 2.25), (Q["pin"], Q["pin_press"], Q["pin_clear"]))
row("steel -0.05: filament holes untouched", (1.85, 1.95), (Q["fp_base_hole"], Q["fp_lid_hole"]))
Q = dict(params.P); casefile.apply(Q, load_text(base + 'latch_adjust = 0.1\n'))
row("latch +0.1: snap_h, win_snap_h, r8_gap", (0.9, 0.8, 1.1), (Q["snap_h"], Q["win_snap_h"], Q["r8_gap"]))
k = params.latch(Q)
row("latch +0.1: bump stays on the beam", True, k["bump_z0"] >= -k["beam_hz"])
Q = dict(params.P); casefile.apply(Q, load_text(base + 'latch_adjust = -0.2\n'))
row("latch -0.2: snap_h, win_snap_h, r8_gap", (0.6, 0.5, 0.8), (Q["snap_h"], Q["win_snap_h"], Q["r8_gap"]))
row("latch -0.2: R8 rule still holds", True, Q["r8_gap"] >= Q["snap_h"] - Q["c"] + 0.4 - 1e-9)
row("defaults untouched after adjusted copies", (0.8, 1.85, "filament"), (params.P["snap_h"], params.P["fp_base_hole"], params.P["pin"]))

# refusals, each with its own message
refused("too short", 'layout = "thirds"\nsize = [170, 110, 28.5]\n', "length")
refused("too thin", 'layout = "thirds"\nsize = [193, 110, 12]\n', "thickness")
refused("too low", 'layout = "thirds"\nsize = [193, 30, 28.5]\n', "height")
refused("two numbers", 'layout = "thirds"\nsize = [193, 110]\n', "exactly three numbers")
refused("negative", 'layout = "thirds"\nsize = [193, -110, 28.5]\n', "more than 0")
refused("text in size", 'layout = "thirds"\nsize = [193, "110", 28.5]\n', "exactly three numbers")
refused("typo key", 'layout = "thirds"\nsise = [193, 110, 28.5]\n', "did you mean 'size'")
refused("old key slot_fit", 'layout = "thirds"\nsize = [193, 110, 28.5]\nslot_fit = 0.3\n', "unknown setting 'slot_fit'")
refused("no size", 'layout = "thirds"\n', "'size' is missing")
refused("no layout", 'size = [193, 110, 28.5]\n', "'layout' is missing")
refused("layout not text", 'size = [193, 110, 28.5]\nlayout = 3\n', "needs text in quotes")
refused("pin brass", base + 'pin = "brass"\n', "must be \"filament\" or \"steel\"")
refused("hole_adjust 0.3", base + 'hole_adjust = 0.3\n', "between -0.2 and +0.2")
refused("latch_adjust -0.4", base + 'latch_adjust = -0.4\n', "between -0.3 and +0.1")
refused("latch_adjust +0.3 (bump would leave the beam)", base + 'latch_adjust = 0.3\n', "between -0.3 and +0.1")
refused("latch_adjust text", base + 'latch_adjust = "firm"\n', "needs a number")
refused("typo latch_ajust", base + 'latch_ajust = 0.1\n', "did you mean 'latch_adjust'")
refused("clearance 2", 'layout = "thirds"\nsize = [193, 110, 28.5]\nclearance = 2\n', "between 0 and")
try:
    load_text('layout = "thirds"\nsize = [193, 110, 28.5]\n', name="my rack")
    fails += 1; print("BAD file name with a space accepted")
except casefile.CaseFileError as e:
    print("ok  refused file name with a space:", str(e).splitlines()[-1].strip())
refused("not TOML", 'layout = thirds\n', "not a valid TOML")
try:
    casefile.load("/nonexistent/cab.toml")
    fails += 1; print("BAD missing file accepted")
except casefile.CaseFileError as e:
    print("ok  refused missing file:", e)

print("TEST_CASEFILE OK" if not fails else f"TEST_CASEFILE FAILED ({fails})")
sys.exit(1 if fails else 0)
