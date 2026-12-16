"""Compare local ear contrast and mean brightness in the paired Godot film."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name("ear-grain.mp4")
# The camera crosses from the near ear to the far ear after frame 47.
# Track a patch within each ear, away from the moving rim and cheek.
for clip, start, stop, x in [('Walk', 0, 48, 410), ('EarFan', 48, 144, 580)]:
    filters = [f'[0:v]trim=start_frame={start}:end_frame={stop},setpts=PTS-STARTPTS,split=6[a][b][c][d][e][f]']
    for i, label in enumerate('abcdef'):
        left = x - 60 + 900 * (i % 3)
        top = 270 + 780 * (i // 3)
        filters.append(f'[{label}]crop=120:120:{left}:{top}[p{i}]')
    filters.append('[p0][p1][p2][p3][p4][p5]vstack=inputs=6')
    data = subprocess.check_output(['ffmpeg', '-v', 'error', '-xerror', '-i', str(film),
        '-filter_complex', ';'.join(filters), '-pix_fmt', 'gray', '-f', 'rawvideo', '-'])
    gray = np.frombuffer(data, 'u1').reshape(stop-start, 2, 3, 120, 120).astype(float)
    dx = gray[..., 2:-2, 4:] - gray[..., 2:-2, :-4]
    dy = gray[..., 4:, 2:-2] - gray[..., :-4, 2:-2]
    contrast = np.median(np.hypot(dx, dy).mean(axis=(-1, -2)), axis=0)
    drift = np.median(np.abs(np.diff(gray.mean(axis=(-1, -2)), axis=1)), axis=0)[0]
    for i in range(3):
        print(clip, i, 'contrast before/after', contrast[:, i].round(2), 'brightness shift', round(drift[i], 2))
