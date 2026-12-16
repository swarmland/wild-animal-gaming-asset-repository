"""Measure directional contrast under the jaw in bib-flow.mp4."""
import subprocess
import sys
import numpy as np

name = sys.argv[1]
for level in range(3):
    video = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', name, '-vf', f'crop=160:600:{400+960*level}:124',
        '-pix_fmt', 'gray', '-f', 'rawvideo', '-'])
    frames = np.frombuffer(video, np.uint8).reshape(144, 600, 160).astype(float)
    print('LOD', level)
    for label, start in [('original', 0), ('revised', 540)]:
        # Camera passes straight ahead at phases zero and one half.
        frontal = frames[[72, 108], start:start + 60]
        dx = np.mean(np.abs(frontal[:, :, 3:] - frontal[:, :, :-3]))
        dy = np.mean(np.abs(frontal[:, 3:, :] - frontal[:, :-3, :]))
        print(label, 'across / along', round(dx, 2), round(dy, 2), 'ratio', round(dx / dy, 2))
