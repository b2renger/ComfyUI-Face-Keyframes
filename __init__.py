"""ComfyUI-Face-Keyframes: typed keyframes -> FLOAT curves for the SYSTMS-Pose
Face Feature Rig (16 sliders) and Attach Head Motion (yaw, pitch, roll, sway, bob)."""
from .keyframes import OUTPUTS, EASES, build, help_text


class FaceKeyframesText:
    CATEGORY = "animation/keyframes"
    FUNCTION = "run"
    RETURN_TYPES = tuple(["FLOAT"] * len(OUTPUTS)) + ("INT", "STRING")
    RETURN_NAMES = tuple(OUTPUTS) + ("total_frames", "info")
    DESCRIPTION = ("Write keyframes as text, one control per line: 'smile: 0s 0, 1s 1, 2s 0'. "
                   "Each output is a per-frame FLOAT curve (or 0.0 when the control is not used) "
                   "for SYSTMS-Pose Face Feature Rig / Attach Head Motion.\n\n" + help_text())

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "keyframes": ("STRING", {"multiline": True, "default": "smile: 0s 0, 1s 1, 3s 1, 4s 0\nbrows: 0.5s 0, 1s 0.6, 3s 0.6, 3.8s 0\nhead_tilt: 0s 0, 2s 8, 4s 0",
                                     "tooltip": "One control per line: name: time value, time value, ... Time in seconds ('1.5' or '1.5s') or frames ('36f')."}),
            "total_frames": ("INT", {"default": 97, "min": 1, "max": 10000, "tooltip": "Length of every curve, in frames."}),
            "fps": ("FLOAT", {"default": 24.0, "min": 1.0, "max": 240.0, "step": 0.5, "tooltip": "Frame rate used to turn seconds into frames."}),
            "ease": (list(EASES), {"default": "smooth", "tooltip": "Default ease between keys (a key can carry its own: '1s 0.8 linear'): smooth = ease in and out, linear, hold = step, ease_in, ease_out."}),
        }}

    def run(self, keyframes, total_frames, fps, ease):
        values, info = build(keyframes, total_frames, fps, ease)
        print(f"[Face Keyframes] {info}")
        return tuple(values) + (int(total_frames), info)


NODE_CLASS_MAPPINGS = {"FaceKeyframesText": FaceKeyframesText}
NODE_DISPLAY_NAME_MAPPINGS = {"FaceKeyframesText": "Face Keyframes (text)"}
