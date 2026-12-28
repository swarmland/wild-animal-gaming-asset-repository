"""Compare portrait detail in two full 720-frame showcase recordings."""
import subprocess
import sys
import numpy as np


def portraits(filename):
    data = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', filename,
        '-vf', r'select=eq(mod(n\,240)\,229)', '-fps_mode', 'passthrough',
        '-pix_fmt', 'gray', '-f', 'rawvideo', '-'
    ])
    return np.frombuffer(data, np.uint8).reshape(3, 900, 1440).astype(np.float32)


def detail(area):
    return np.abs(np.diff(area, axis=1)).mean() + np.abs(np.diff(area, axis=0)).mean()


if __name__ == '__main__':
    old, new = map(portraits, sys.argv[1:3])
    # Rectangles sit inside the heads or on the exposed background, clear of UI.
    for i, animal in enumerate(['elephant', 'tiger', 'wild dog']):
        x = [668, 790, 652][i]
        for name, region in [('face', np.s_[345:495, x:x+155]),
                             ('background', np.s_[180:530, 1250:1410])]:
            before, after = [detail(frame[i][region]) for frame in (old, new)]
            print(animal, name, round(float(before), 2), round(float(after), 2))
