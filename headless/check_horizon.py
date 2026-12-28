"""Measure horizontal landmark travel from the encoded 30 fps orbit movie."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def measure(frames, speed, width):
    # Track the upper landscape on both sides, outside the animal's silhouette.
    # High-pass horizontally to remove the stationary vignette and sky gradient.
    f = frames[:, ::6, :].astype(np.float32)
    high = f[:, :, 12:] - f[:, :, :-12]
    xs = np.r_[92:264:3, 1160:1332:3]
    shifts = np.arange(-68, 69)
    angles = 1.49 * np.sin(np.arange(180) * np.pi / 90)
    for start in (0, 90):
        errors, directions, quality = [], [], []
        for i in range(start, start + 87, 3):
            change = angles[i+2] - angles[i]
            if abs(change) < .024:
                continue
            ref = high[i][:, xs]
            trials = high[i+2][:, xs[None, :] + shifts[:, None]]
            norm = np.sqrt(np.sum(ref**2) * np.sum(trials**2, axis=(0,2)))
            corr = (trials * ref[:, None, :]).sum(axis=(0,2)) / np.maximum(norm, 1.)
            best = shifts[corr.argmax()]
            scroll = .035 * speed / width * 2/30 if start == 0 else 0.
            predicted = (1.8 * change / (2*np.pi) - scroll) * 1440/.78
            errors.append(abs(best-predicted))
            directions.append(best*change > 0)
            quality.append(corr.max())
        print('travel' if start == 0 else 'rest', sum(directions), '/', len(directions),
              'same direction, median/p95 pixel error', np.round(np.percentile(errors,[50,95]),2),
              'median correlation', round(float(np.median(quality)),3))
        yield all(directions) and np.percentile(errors,95) < 2 and np.median(quality) > .8


if __name__ == '__main__':
    folder = Path(__file__).parent
    specs = {'elephant':(1.125,8.56), 'tiger':(.96/1.8,3.76), 'wild-dog':(1.625,2.89)}
    film = sys.argv[1] if len(sys.argv)>1 else folder/'orbit.mp4'
    raw = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(film),
        '-vf','crop=1440:180:0:140','-pix_fmt','gray','-f','rawvideo','-'])
    data = np.frombuffer(raw, np.uint8).reshape(-1,180,180,1440)
    names = list(specs) if len(data)==3 else [folder.name]
    assert len(names)==len(data)
    results = []
    for name, frames in zip(names, data):
        print(name)
        results.extend(measure(frames, *specs[name]))
    if not all(results):
        sys.exit(1)
