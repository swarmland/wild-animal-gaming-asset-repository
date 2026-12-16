"""Check the paired Godot recording using FFmpeg and NumPy."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name('footlight.mp4')
pixels = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-i', str(film), '-vf', 'scale=1040:324',
    '-pix_fmt', 'gray', '-f', 'rawvideo', '-'
])
left, right = np.split(np.frombuffer(pixels, 'u1').reshape(144, 324, 1040), 2, axis=2)
delta = left.astype(float) - right
# The camera tracks the front foot horizontally. During swing the heel
# moves up about 40 pixels at this resolution. Sample below the ankle.
planted = np.median(delta[[0, 12, 30, 42], 209:224, 205:259], axis=(1, 2))
raised = np.median(delta[60, 169:184, 205:259])
print('Median luma drop at stance', planted, 'and lift', raised)
assert 0 < raised < planted.min() - 4
# Both clips should show the effect throughout. Check for a mismatched cut
# using a small patch of bare ground under the camera.
assert ((abs(delta) > 8).sum(axis=(1, 2)) > 4000).all()
print('Ground difference', abs(delta[:, 294:, 220:300]).mean())
assert abs(delta[:, 294:, 220:300]).mean() < 3
