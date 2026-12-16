"""Compare internal stripe fragmentation in paired Godot close-ups."""
from pathlib import Path
import subprocess
import numpy as np


def turns(crop):
    # Average over nine pixels to count broken markings rather than fine hairs.
    s = np.cumsum(crop.astype(float),axis=1)
    smooth = (s[:,9:]-s[:,:-9])/9
    # Count local dark valleys with at least 12 levels of contrast on each
    # side. Keep only the strongest response within a 13-pixel neighborhood.
    center = smooth[:,15:-15]
    depth = np.minimum(smooth[:,:-30],smooth[:,30:])-center
    peak = np.lib.stride_tricks.sliding_window_view(depth,13,axis=1).max(axis=-1)
    return np.mean(np.sum((peak>12)&(peak==depth[:,6:-6]),axis=1))


if __name__ == '__main__':
    movie = Path(__file__).with_name('neck.mp4')
    cmd = ['ffmpeg','-v','error','-i',str(movie),'-pix_fmt','gray','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as film:
        measurements = []
        for frame in range(150):
            img = np.frombuffer(film.stdout.read(1920*600),np.uint8).reshape(600,1920)
            a,b = np.split(img,2,axis=1)
            # Center the sampling strip on the changed region for this pose.
            y,x = np.nonzero(np.abs(a[320:465].astype(float)-b[320:465])>22)
            assert len(x)>100
            mid = int(np.median(x))
            assert 105<mid<855
            measurements.append([turns(i[320:465,mid-105:mid+105]) for i in (a,b)])
        assert film.wait()==0
    for name,rows in [('Stalk',measurements[:54]),('LookAround',measurements[54:])]:
        old,new = np.mean(rows,axis=0)
        print(name,'dark valleys per row',round(old,3),round(new,3))
        assert new<old
