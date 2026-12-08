# ComfyUI-Face-Keyframes

One node, **Face Keyframes (text)**: write keyframes as plain text and get one
per-frame FLOAT curve per control, ready for the
[SYSTMS-Pose](https://github.com/systms-ai/ComfyUI-SYSTMS-Pose) **Face Feature Rig**
(16 face sliders) and **Attach Head Motion** (yaw, pitch, roll, sway, bob).

```
smile:     0s 0, 1s 1, 3s 1, 4s 0
blink:     1.5s 0, 1.6s 1, 1.7s 0
head_turn: 0 0, 2 15           # seconds when no unit is given
gaze_x:    48f -1, 72f 1       # frames with an 'f'
```

- A key is `<time> <value>` (or `<time>=<value>`). Before the first key a control
  holds its first value, after the last key its last value.
- Several lines for the same control add up. `#` starts a comment.
- `ease`: the default between keys: `smooth` (ease in and out), `linear`, `hold` (steps),
  `ease_in`, `ease_out`. A key can carry its own, which shapes the move to the next key:
  `smile: 0s 0 hold, 1s 1 linear, 2s 0`.
- `export_spec.py <out.json | out.js>` writes the control list and curves sampled by this
  node, so an editor that re-implements the format can be tested against it.
- Outputs: one FLOAT per control (a list of `total_frames` values, or `0.0` when the
  control is not used), `total_frames`, and an `info` string with each curve's range
  and any warnings (a value beyond the rig's range, a key after the clip's end).
- A wrong line fails the run with the line number and what it expected.

Controls:
  brow_l_lift: subject's left eyebrow (-1 drop, +1 arch)
  brow_r_lift: subject's right eyebrow
  brow_furrow: frown between the brows
  brow_wave: wave across both brows
  eye_l_open: subject's left eye (-1 closed, +1 wide)
  eye_r_open: subject's right eye
  eye_squint: squint (0..1.5)
  gaze_x: look left (-1) / right (+1), viewer's side
  gaze_y: look up / down
  mouth_open: jaw drop (0 closed, 1 wide open)
  mouth_smile: smile (+) / frown (-)
  mouth_pucker: pucker
  mouth_shift_x: mouth to one side
  lip_sneer: sneer
  nose_scrunch: nose scrunch (0..1.5)
  ear_wiggle: ear wiggle
  yaw_deg: head turn in degrees
  pitch_deg: head nod in degrees (+ chin down)
  roll_deg: head tilt in degrees
  bob_x: head sway sideways
  bob_y: head bob up/down
Short names: blink, brow_l, brow_lift, brow_r, brows, ears, eye_l, eye_open, eye_r, eyes, frown, furrow, head_nod, head_pitch, head_roll, head_tilt, head_turn, head_x, head_y, head_yaw, jaw, look_x, look_y, mouth, mouth_shift, nod, nose, pucker, scrunch, smile, sneer, squint, tilt, turn, wink_l, wink_r

No dependency beyond numpy. Tests: `python test_keyframes.py`.

Licence: MIT.
