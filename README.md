# ComfyUI-Face-Keyframes

One node, **Face Keyframes (text)**: write keyframes as plain text and get one
per-frame FLOAT curve per control, ready for the
[SYSTMS-Pose](https://github.com/systms-ai/ComfyUI-SYSTMS-Pose) **Face Feature Rig**
(16 face sliders) and **Attach Head Motion** (yaw, pitch, roll, sway, bob).

```
smile:     0s 0, 1s 1, 3s 1, 4s 0
brows:     0.5s 0, 1s 0.6 linear, 3s 0.6, 3.8s 0
head_turn: 0 0, 2 15           # seconds when no unit is given
gaze_x:    48f -1, 72f 1       # frames with an 'f'
```

## Install

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/b2renger/ComfyUI-Face-Keyframes
```

Restart ComfyUI. The node is under `animation/keyframes`. It needs only numpy; to use its
curves you also need [ComfyUI-SYSTMS-Pose](https://github.com/systms-ai/ComfyUI-SYSTMS-Pose)
and [ComfyUI-Sapiens2](https://github.com/kijai/ComfyUI-Sapiens2).

## Wiring

```
Load Image (portrait) -> Face Expression Bank (target_image) -> target_pose
target_pose            -> Face Feature Rig (base_pose)
Face Keyframes (text)  -> its 16 face outputs -> the Face Feature Rig sliders of the same names
Face Feature Rig       -> Attach Head Motion (face_pose)
Face Keyframes (text)  -> yaw_deg, pitch_deg, roll_deg, bob_x, bob_y -> Attach Head Motion
Attach Head Motion     -> Draw Sapiens2 Pose -> a pose video for a pose-conditioned video model
```

Connect `total_frames` from the same number that sets your video's length, and `fps` to
its frame rate.

## Format

- A key is `<time> <value>` (or `<time>=<value>`). Before the first key a control
  holds its first value, after the last key its last value.
- Several lines for the same control add up. `#` starts a comment.
- `ease`: the default between keys: `smooth` (ease in and out), `linear`, `hold` (steps),
  `ease_in`, `ease_out`. A key can carry its own, which shapes the move to the next key:
  `smile: 0s 0 hold, 1s 1 linear, 2s 0`.
- Outputs: one FLOAT per control (a list of `total_frames` values, or `0.0` when the
  control is not used), `total_frames`, and an `info` string with each curve's range
  and any warnings (a value beyond the rig's range, a key after the clip's end).
- A wrong line fails the run with the line number and what it expected.

Controls (about -1 to 1 looks natural, ±1.5 is the rig's limit; head angles in degrees):

```
brow_l_lift: subject's left eyebrow (-1 drop, +1 arch)
brow_r_lift: subject's right eyebrow
brow_furrow: frown between the brows
brow_wave: wave across both brows
eye_l_open: subject's left eye (-1 closed, +1 wide)
eye_r_open: subject's right eye
eye_squint: squint (0..1.5)
gaze_x: look left (-1) / right (+1), viewer's side
gaze_y: look up (-1) / down (+1)
mouth_open: jaw drop (0 closed, 1 wide open)
mouth_smile: smile (+) / frown (-)
mouth_pucker: pucker
mouth_shift_x: mouth to one side
lip_sneer: sneer
nose_scrunch: nose scrunch (0..1.5)
ear_wiggle: ear wiggle
yaw_deg: head turn in degrees (±55)
pitch_deg: head nod in degrees (±45, + chin down)
roll_deg: head tilt in degrees (±60)
bob_x: head sway sideways (±2)
bob_y: head bob up/down (±2)
```

Short names: blink and wink_l / wink_r (1 = closed), brows / brow_lift (both brows),
brow_l, brow_r, eyes / eye_open (both eyes), eye_l, eye_r, frown, furrow, squint,
look_x, look_y, jaw, mouth, smile, pucker, mouth_shift, sneer, nose, scrunch, ears,
head_turn / turn / head_yaw, nod / head_nod / head_pitch, head_tilt / tilt / head_roll,
head_x, head_y.

## What a video model follows

Tested with LTX 2.5 + the union-control IC-LoRA (the SYSTMS face dots as its guide): the
mouth, the smile, the brows and the head follow their keys well. The eyelids do not: a
blink or a wink keyed alone barely shows, even held for 0.4 s, and a prompt that mentions
the eyes wins over the keys. Give every change at least about 0.3 s (8 frames at 24 fps):
the model does not see anything faster.

## For editors

`python export_spec.py <out.json | out.js>` writes the control list, the short names and
curves sampled by this node, so an editor that re-implements the format can be tested
against it (ComfyQ's keyframe studio is).

Tests: `python test_keyframes.py` (numpy only).

Licence: MIT.
