# python -I test_keyframes.py   (from this folder; numpy only)
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("keyframes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.py"))
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)

n = 0
def ok(what, cond):
    global n
    assert cond, what
    n += 1; print("  ok ", what)

vals, info = K.build("smile: 0s 0, 1s 1", 49, 24, "linear")
s = vals[K.OUTPUTS.index("mouth_smile")]
ok("linear: starts at 0", s[0] == 0)
ok("linear: half way at 12 frames", abs(s[12] - 0.5) < 1e-9)
ok("linear: holds the last value after the last key", s[24] == 1 and s[48] == 1)
ok("unused controls are 0.0", vals[K.OUTPUTS.index("gaze_x")] == 0.0)

vals, _ = K.build("blink: 10f 0, 12f 1, 14f 0", 30, 24, "linear")
ok("blink closes both eyes (negative eye_open)", vals[K.OUTPUTS.index("eye_l_open")][12] == -1 and vals[K.OUTPUTS.index("eye_r_open")][12] == -1)
vals, _ = K.build("wink_l: 0 1\neye_l: 0 0.5", 5, 24, "smooth")
ok("lines for one control add up", abs(vals[K.OUTPUTS.index("eye_l_open")][0] - (-0.5)) < 1e-9)
vals, _ = K.build("head_turn: 0 0, 1 20   # comment", 25, 24, "smooth")
y = vals[K.OUTPUTS.index("yaw_deg")]
ok("smooth: eases (slower than linear near the start)", y[3] < 20 * 3 / 24)
ok("head turn reaches 20 degrees", abs(y[24] - 20) < 1e-9)
vals, _ = K.build("nod: 0=0, 0.5=5, 1=0", 25, 24, "hold")
ok("hold: steps", vals[K.OUTPUTS.index("pitch_deg")][11] == 0 and vals[K.OUTPUTS.index("pitch_deg")][12] == 5)
_, info = K.build("smile: 0 3", 10, 24)
ok("out-of-range value warns", "beyond its range" in info)
_, info = K.build("smile: 10s 1", 10, 24)
ok("key after the clip warns", "after the clip" in info)
for bad, msg in [("grin: 0 1", "unknown control"), ("smile 0 1", "expected"), ("smile: soon 1", "cannot read"), ("smile:", "no keys")]:
    try:
        K.build(bad, 10, 24); ok(f"{bad!r} refused", False)
    except ValueError as e:
        ok(f"{bad!r} refused ({msg})", msg in str(e))

vals, _ = K.build("smile: 0 0 hold, 1 1 linear, 2 0", 49, 24, "smooth")
s = vals[K.OUTPUTS.index("mouth_smile")]
ok("per-key hold: flat until the next key", s[23] == 0 and s[24] == 1)
ok("per-key linear: straight from that key", abs(s[36] - 0.5) < 1e-9)
vals, _ = K.build("smile: 0 0 ease_in, 1 1", 25, 24, "linear")
ok("ease_in starts slow", abs(vals[K.OUTPUTS.index("mouth_smile")][12] - 0.25) < 1e-9)
vals, _ = K.build("smile: 0 0 ease_out, 1 1", 25, 24, "linear")
ok("ease_out starts fast", abs(vals[K.OUTPUTS.index("mouth_smile")][12] - 0.75) < 1e-9)
try:
    K.build("smile: 0 0 bounce", 10, 24); ok("unknown ease refused", False)
except ValueError as e:
    ok("unknown ease refused", "unknown ease" in str(e))
vals, info = K.build("", 10, 24)
ok("empty text animates nothing", all(v == 0.0 for v in vals) and "nothing" in info)
print(f"all {n} checks passed")
