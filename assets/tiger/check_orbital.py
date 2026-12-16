"""Compare the two synchronized views of the tiger's eye in orbital.mp4."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name('orbital.mp4')
cmd = ['ffmpeg', '-v', 'error', '-xerror', '-i', str(film),
       '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
y, x = np.ogrid[-255:255, -408:408]
center = x*x+y*y < 35**2
# Examine pale highlights on the lower cheek and above the brow.
lower = (y > 50) & (y < 165) & (abs(x) < 165)
upper = (y < -65) & (y > -205) & (abs(x) < 175)


def contrast(frame, area):
    # Local contrast across the fine hairs. Sample the same pixels on
    # both halves, using the earlier image to identify pale regions.
    dx = np.abs(frame - np.roll(frame, 2, axis=1))
    dy = np.abs(frame - np.roll(frame, 2, axis=0))
    return (dx+dy)[area].mean()*.5


with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
    for clip, count in [('Stalk', 54), ('LookAround', 96)]:
        metrics = []
        for _ in range(count):
            pair = np.frombuffer(proc.stdout.read(1632*510), np.uint8).reshape(510, 1632)
            a, b = np.split(pair.astype(np.float32), 2, axis=1)
            diff = b-a
            row = [abs(diff[center]).mean(), diff.mean()]
            for area in (lower, upper):
                pale = area & (a > 145)
                assert pale.sum() > 100
                row.extend([contrast(frame, pale) for frame in (a,b)])
            metrics.append(row)
        core, mean, lo, ln, uo, un = np.array(metrics).T
        print(clip, 'peak eye center MAE', core.max(), 'peak mean step', abs(np.diff(mean)).max())
        print('lower and upper mean contrast', lo.mean(), ln.mean(), uo.mean(), un.mean())
        assert core.max() < 3 and abs(np.diff(mean)).max() < 1.
        assert ln.mean() > lo.mean() and un.mean() > uo.mean()
    assert not proc.stdout.read(1) and proc.wait() == 0
