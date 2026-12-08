"""Typed keyframes -> per-frame FLOAT curves for the SYSTMS-Pose face rig and head.

Text format, one control per line, keys separated by commas:

    smile:  0s 0, 1s 1, 2.5s 1, 3s 0
    blink:  1.2s 0, 1.3s 1, 1.4s 0
    head_turn: 0 0, 2 15          # seconds when no unit is given
    gaze_x: 48f -1, 72f 1         # frames with an 'f'

A key is "<time> <value>" (also "<time>=<value>"). Before the first key a
control holds its first value, after the last key its last value. Several lines
for the same control add up. '#' starts a comment.

Pure Python + numpy: no torch, no ComfyUI imports, so it is unit-testable.
"""
from __future__ import annotations

import re
import numpy as np

# Output order = the node's outputs. (name, range, what it does) -- ranges are
# the SYSTMS-Pose widget ranges, used only to warn.
RIG = [
    ("brow_l_lift", 1.5, "subject's left eyebrow (-1 drop, +1 arch)"),
    ("brow_r_lift", 1.5, "subject's right eyebrow"),
    ("brow_furrow", 1.5, "frown between the brows"),
    ("brow_wave", 1.5, "wave across both brows"),
    ("eye_l_open", 1.5, "subject's left eye (-1 closed, +1 wide)"),
    ("eye_r_open", 1.5, "subject's right eye"),
    ("eye_squint", 1.5, "squint (0..1.5)"),
    ("gaze_x", 1.5, "look left (-1) / right (+1), viewer's side"),
    ("gaze_y", 1.5, "look up (-1) / down (+1)"),
    ("mouth_open", 1.5, "jaw drop (0 closed, 1 wide open)"),
    ("mouth_smile", 1.5, "smile (+) / frown (-)"),
    ("mouth_pucker", 1.5, "pucker"),
    ("mouth_shift_x", 1.5, "mouth to one side"),
    ("lip_sneer", 1.5, "sneer"),
    ("nose_scrunch", 1.5, "nose scrunch (0..1.5)"),
    ("ear_wiggle", 1.5, "ear wiggle"),
]
HEAD = [
    ("yaw_deg", 55.0, "head turn in degrees"),
    ("pitch_deg", 45.0, "head nod in degrees (+ chin down)"),
    ("roll_deg", 60.0, "head tilt in degrees"),
    ("bob_x", 2.0, "head sway sideways"),
    ("bob_y", 2.0, "head bob up/down"),
]
OUTPUTS = [n for n, _, _ in RIG + HEAD]
RANGE = {n: r for n, r, _ in RIG + HEAD}

# Friendly names -> list of (output, sign).
ALIASES: dict[str, list[tuple[str, float]]] = {n: [(n, 1.0)] for n in OUTPUTS}
ALIASES.update({
    "brows": [("brow_l_lift", 1), ("brow_r_lift", 1)], "brow_lift": [("brow_l_lift", 1), ("brow_r_lift", 1)],
    "brow_l": [("brow_l_lift", 1)], "brow_r": [("brow_r_lift", 1)],
    "frown": [("brow_furrow", 1)], "furrow": [("brow_furrow", 1)],
    "eyes": [("eye_l_open", 1), ("eye_r_open", 1)], "eye_open": [("eye_l_open", 1), ("eye_r_open", 1)],
    "eye_l": [("eye_l_open", 1)], "eye_r": [("eye_r_open", 1)],
    "blink": [("eye_l_open", -1), ("eye_r_open", -1)],
    "wink_l": [("eye_l_open", -1)], "wink_r": [("eye_r_open", -1)],
    "squint": [("eye_squint", 1)],
    "look_x": [("gaze_x", 1)], "look_y": [("gaze_y", 1)],
    "jaw": [("mouth_open", 1)], "mouth": [("mouth_open", 1)],
    "smile": [("mouth_smile", 1)], "pucker": [("mouth_pucker", 1)],
    "mouth_shift": [("mouth_shift_x", 1)], "sneer": [("lip_sneer", 1)],
    "nose": [("nose_scrunch", 1)], "scrunch": [("nose_scrunch", 1)], "ears": [("ear_wiggle", 1)],
    "head_turn": [("yaw_deg", 1)], "turn": [("yaw_deg", 1)], "head_yaw": [("yaw_deg", 1)],
    "nod": [("pitch_deg", 1)], "head_nod": [("pitch_deg", 1)], "head_pitch": [("pitch_deg", 1)],
    "tilt": [("roll_deg", 1)], "head_tilt": [("roll_deg", 1)], "head_roll": [("roll_deg", 1)],
    "head_x": [("bob_x", 1)], "head_y": [("bob_y", 1)],
})
EASES = ("smooth", "linear", "hold", "ease_in", "ease_out")

_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)"
_KEY = re.compile(rf"^\s*({_NUM})\s*(s|sec|f|fr)?\s*(?:=|\s)\s*({_NUM})(?:\s+([a-z_]+))?\s*$", re.I)


def parse(text: str, fps: float):
    """-> (dict control -> sorted list of (frame, value)), list of warnings. Raises ValueError."""
    tracks: dict[str, list[tuple[float, float]]] = {}
    warnings: list[str] = []
    for ln, raw in enumerate(str(text or "").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if ":" not in line:
            raise ValueError(f"line {ln}: expected 'control: time value, ...', got {raw.strip()!r}")
        name, body = line.split(":", 1)
        name = name.strip().lower().replace(" ", "_").replace("-", "_")
        if name not in ALIASES:
            raise ValueError(f"line {ln}: unknown control {name!r}. Known: {', '.join(sorted(ALIASES))}")
        keys = []
        for part in [p for p in body.split(",") if p.strip()]:
            m = _KEY.match(part)
            if not m:
                raise ValueError(f"line {ln}: cannot read the key {part.strip()!r} (write '1.5s 0.8', '36f 0.8' or '1.5s 0.8 linear')")
            t, unit, v = float(m.group(1)), (m.group(2) or "s").lower(), float(m.group(3))
            ease = (m.group(4) or "").lower() or None
            if ease and ease not in EASES:
                raise ValueError(f"line {ln}: unknown ease {ease!r} in {part.strip()!r}; valid: {', '.join(EASES)}")
            frame = t if unit.startswith("f") else t * fps
            keys.append((frame, v, ease))
        if not keys:
            raise ValueError(f"line {ln}: {name} has no keys")
        keys.sort(key=lambda k: k[0])
        tracks.setdefault(name, []).append(keys)
    return tracks, warnings


def _ease(u: float, ease: str) -> float:
    if ease == "hold":
        return 0.0
    if ease == "smooth":
        return u * u * (3 - 2 * u)
    if ease == "ease_in":
        return u * u
    if ease == "ease_out":
        return 1 - (1 - u) * (1 - u)
    return u


def _sample(keys, n: int, ease: str) -> np.ndarray:
    """A key's own ease (third item) shapes the segment that STARTS at it; else `ease`."""
    xs = np.arange(n, dtype=np.float64)
    fr = np.array([k[0] for k in keys]); vs = np.array([k[1] for k in keys])
    if len(keys) == 1:
        return np.full(n, vs[0])
    out = np.empty(n)
    for i, x in enumerate(xs):
        if x <= fr[0]:
            out[i] = vs[0]; continue
        if x >= fr[-1]:
            out[i] = vs[-1]; continue
        j = int(np.searchsorted(fr, x, side="right")) - 1
        span = fr[j + 1] - fr[j]
        u = 0.0 if span <= 0 else (x - fr[j]) / span
        u = _ease(u, (keys[j][2] if len(keys[j]) > 2 and keys[j][2] else ease))
        out[i] = vs[j] + (vs[j + 1] - vs[j]) * u
    return out


def build(text: str, total_frames: int, fps: float, ease: str = "smooth"):
    """-> (list of per-output values: list[float] for animated controls, 0.0 for unused), info str."""
    if ease not in EASES:
        raise ValueError(f"ease {ease!r} unknown; valid: {', '.join(EASES)}")
    n = max(1, int(total_frames))
    tracks, warnings = parse(text, fps)
    curves: dict[str, np.ndarray] = {}
    for name, key_lists in tracks.items():
        for keys in key_lists:
            c = _sample(keys, n, ease)
            if keys[-1][0] > n - 1:
                warnings.append(f"{name}: a key at frame {keys[-1][0]:.0f} is after the clip's last frame ({n - 1})")
            for out_name, sign in ALIASES[name]:
                curves[out_name] = curves.get(out_name, 0.0) + sign * c
    values = []
    lines = []
    for o in OUTPUTS:
        if o in curves:
            c = curves[o]
            if np.abs(c).max() > RANGE[o] + 1e-9:
                warnings.append(f"{o} reaches {np.abs(c).max():.2f}, beyond its range ±{RANGE[o]:g} (clamped by the rig)")
            values.append([float(x) for x in c])
            lines.append(f"{o}: {c.min():.2f}..{c.max():.2f}")
        else:
            values.append(0.0)
    info = f"{n} frames at {fps:g} fps, ease {ease}; animated: " + (", ".join(lines) if lines else "nothing")
    if warnings:
        info += "\nwarnings: " + "; ".join(dict.fromkeys(warnings))
    return values, info


def help_text() -> str:
    rows = [f"  {n}: {d}" for n, _, d in RIG + HEAD]
    al = sorted(k for k in ALIASES if k not in OUTPUTS)
    return "Controls:\n" + "\n".join(rows) + "\nShort names: " + ", ".join(al)
