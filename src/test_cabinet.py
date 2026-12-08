"""Cabinet-file tests. Pure Python (no CAD), so CI runs them on every push.

Expected values were written into the design outline before the code: example.toml must reproduce the default P
key for key (so its STLs are byte-identical), test_a.toml (listed out of order) must sort to 200 x 115 x 30, and
every bad file below must be refused with its own message.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cabinet
import params

fails = 0


def row(label, expected, got):
    global fails
    ok = expected == got if not isinstance(expected, float) else abs(expected - got) < 1e-9
    fails += not ok
    print(f"{'ok ' if ok else 'BAD'} {label}: expected {expected!r}, got {got!r}")


def load_text(text):
    with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as f:
        f.write(text)
    return cabinet.load(f.name)


def refused(label, text, must_say):
    global fails
    try:
        cab = load_text(text)
        cabinet.apply(dict(params.P), cab)
    except cabinet.CabinetError as e:
        ok = must_say in str(e)
        fails += not ok
        print(f"{'ok ' if ok else 'BAD'} refused {label}: {str(e).splitlines()[-1].strip()}")
        return
    fails += 1
    print(f"BAD {label}: accepted, expected a refusal")


# example.toml == the default, key for key (byte-identical STLs depend on it)
cab = cabinet.load(HERE.parent / "cabinets" / "example.toml")
Q = dict(params.P)
row("example.toml notes", [], cabinet.apply(Q, cab))
row("example.toml keys that differ from the default", [], [k for k in params.P if Q[k] != params.P[k]])

# test_a.toml: [30, 200, 115] sorts to 200 x 115 x 30
cab = cabinet.load(HERE / "test_cabinets" / "test_a.toml")
Q = dict(params.P)
cabinet.apply(Q, cab)
row("test_a slot_w", 200.0, Q["slot_w"]); row("test_a slot_h", 115.0, Q["slot_h"]); row("test_a slot_t", 30.0, Q["slot_t"])
row("test_a L", 199.4, Q["L"]); row("test_a D", 108.7, Q["D"]); row("test_a T", 29.4, Q["T"])
row("test_a grip_x", 99.7, Q["grip_x"])
row("test_a interior W", 194.6, params.interior(Q)[0]); row("test_a interior H", 102.5, params.interior(Q)[1])
row("test_a hinge zone 1 starts", 28.71, round(params.hinge(Q)["zones"][0]["lo"], 2))
row("defaults untouched by apply on a copy", 192.4, params.P["L"])

# slot_fit
Q = dict(params.P)
cabinet.apply(Q, load_text('name = "f"\nsize = [200, 115, 30]\nslot_fit = 0.5\n'))
row("slot_fit 0.5: L", 199.0, Q["L"]); row("slot_fit 0.5: D", 108.5, Q["D"])
row("slot_fit 0.1 warns", True, bool(cabinet.apply(dict(params.P), load_text('name = "f"\nsize = [200, 115, 30]\nslot_fit = 0.1\n'))))

# minimums: exactly at the minimum is accepted, just under is refused
mL, mD, mT = params.minimums()
row("minimums (L, D, T)", (182.8, 24.2, 12.46), (round(mL, 2), round(mD, 2), round(mT, 2)))
Q = dict(params.P)
cabinet.apply(Q, load_text(f'name = "m"\nsize = [{mL + 0.6}, {mD + 6.3}, {mT + 0.6}]\n'))
row("at the minimum: accepted, L", round(mL, 6), round(Q["L"], 6))

# refusals, each with its own message
refused("too short", 'name = "x"\nsize = [170, 110, 28.5]\n', "length")
refused("too thin", 'name = "x"\nsize = [193, 110, 12]\n', "thickness")
refused("too low", 'name = "x"\nsize = [193, 30, 28.5]\n', "height")
refused("two numbers", 'name = "x"\nsize = [193, 110]\n', "exactly three numbers")
refused("negative", 'name = "x"\nsize = [193, -110, 28.5]\n', "more than 0")
refused("text in size", 'name = "x"\nsize = [193, "110", 28.5]\n', "exactly three numbers")
refused("typo key", 'name = "x"\nsise = [193, 110, 28.5]\n', "did you mean 'size'")
refused("no size", 'name = "x"\n', "'size' is missing")
refused("no name", 'size = [193, 110, 28.5]\n', "'name' is missing")
refused("bad name", 'name = "My Rack"\nsize = [193, 110, 28.5]\n', "lower-case")
refused("slot_fit 2", 'name = "x"\nsize = [193, 110, 28.5]\nslot_fit = 2\n', "between 0 and")
refused("not TOML", 'name = x\n', "not a valid TOML")
try:
    cabinet.load("/nonexistent/cab.toml")
    fails += 1; print("BAD missing file accepted")
except cabinet.CabinetError as e:
    print("ok  refused missing file:", e)

print("TEST_CABINET OK" if not fails else f"TEST_CABINET FAILED ({fails})")
sys.exit(1 if fails else 0)
