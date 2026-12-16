"""Compare local texture contrast in matching crops of the outer hip."""
from pathlib import Path
import subprocess
import numpy as np


def contrast(p):
    dx = p[:, :, :, 4:] - p[:, :, :, :-4]
    dy = p[:, :, 4:, :] - p[:, :, :-4, :]
    return np.sqrt((dx**2).mean((2, 3)) + (dy**2).mean((2, 3)))


film = Path(__file__).with_name("hip-hide.mp4")
filters = "split[a][b];[a]crop=320:260:290:320[x];[b]crop=320:260:1190:320[y];[x][y]hstack"
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", str(film),
    "-filter_complex", filters, "-pix_fmt", "gray", "-f", "rawvideo", "-"])
images = np.frombuffer(raw, "u1").reshape(144, 260, 2, 320).transpose(2, 0, 1, 3).astype(float)
a = contrast(images[:, :, :, :104])
b = contrast(images[:, :, :, -104:])
for label, section in [("Walk", slice(48)), ("EarFan", slice(48, None))]:
    mismatch = (abs(a-b)/(a+b))[:, section].mean(1)
    detail = ((a+b)*.5)[:, section].mean(1)
    print(label, "normalized difference", mismatch, "mean contrast", detail)
    # The cut runs nearly vertically through the center. Measure the
    # strongest persistent column of abrupt horizontal changes.
    dx = np.abs(np.diff(images[:,section],axis=3))
    score = dx.mean(2).max(2).mean(1)
    print("strongest column",score)
    assert score[1] < score[0] and detail[1] > .9*detail[0]
