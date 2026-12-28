"""Measure directional contrast under the jaw in the three paired 30 fps renders."""
import subprocess
import sys
import numpy as np

for name in sys.argv[1:]:
    video = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', name, '-vf', 'crop=160:60:640:270',
        '-pix_fmt', 'gray', '-f', 'rawvideo', '-'])
    frames = np.frombuffer(video, np.uint8).reshape(288, 60, 160).astype(float)
    print(name)
    for label, start in [('original', 0), ('revised', 144)]:
        # Camera passes straight ahead at phases zero and one half.
        frontal = frames[[start + 72, start + 108]]
        dx = np.mean(np.abs(frontal[:, :, 3:] - frontal[:, :, :-3]))
        dy = np.mean(np.abs(frontal[:, 3:, :] - frontal[:, :-3, :]))
        print(label, 'across / along', round(dx, 2), round(dy, 2), 'ratio', round(dx / dy, 2))
