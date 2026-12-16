"""Check paired lossily encoded Godot renders. Requires ffmpeg and numpy."""
from pathlib import Path
import subprocess
import numpy as np


def compare(path):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-vf', 'scale=960:300',
           '-pix_fmt', 'gray', '-f', 'rawvideo', '-']
    frames = np.frombuffer(subprocess.check_output(cmd), np.uint8).reshape(120, 300, 960)
    change = frames[:, :, :480].astype(float) - frames[:, :, 480:]
    for name, span in [('Trot', slice(0, 24)), ('Listen', slice(24, 120))]:
        # The bottom region includes the dirt and all four moving legs.
        # Measure the affected area, allowing small encoding differences.
        low = change[span, 140:249]
        high = change[span, :48]
        dark = (low > 10).mean(axis=(1, 2))
        bright = (low < -10).mean(axis=(1, 2))
        print(path.name, name, 'median % darkened, brightened, top changed',
              np.round([np.median(dark)*100, np.median(bright)*100,
                        (np.abs(high)>10).mean()*100], 3))
        assert dark.min() > .001 and np.median(dark) > 4*np.median(bright)
        assert (np.abs(high)>10).mean() < .002


if __name__ == '__main__':
    compare(Path(__file__).with_name('leg-depth.mp4'))
