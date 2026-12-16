"""Count single-pixel islands on a plain background in paired Godot PNGs."""
from pathlib import Path
import subprocess
import sys
import numpy as np

def isolated(im, background):
    bright=im.astype(int)>int(background)+12
    neighbors=sum(np.roll(bright,(y,x),(0,1)).astype('u1')
                  for x in (-1,0,1) for y in (-1,0,1))
    # Exclude dense fur and the muzzle interior. A seven-pixel square
    # around a thin line is mostly background even at a shallow slope.
    sums=np.pad((im!=background).astype('i4'),((4,3),(4,3))).cumsum(0).cumsum(1)
    occupied=sums[7:,7:]-sums[:-7,7:]-sums[7:,:-7]+sums[:-7,:-7]
    return np.count_nonzero((bright & (neighbors==1) & (occupied<19))[190:680,40:1400])

def measure(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path/'%04d.png'),
                                 '-frames:v','32','-pix_fmt','gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,'u1').reshape(2,16,900,1440)
    bg=np.bincount(frames[0,0].ravel()).argmax()
    assert bg<100 and all((frame==bg).sum()>80000 for frame in frames.reshape(-1,900,1440))
    dots=np.array([[isolated(im,bg) for im in pair] for pair in frames])
    counts=dots.reshape(2,2,8).sum(2)
    if np.array_equal(frames[0],frames[1]):
        assert np.array_equal(counts[0],counts[1])
    else:
        assert np.all(counts[1]<counts[0])
    print(path,'Stalk, LookAround. Rows off, on',counts,
          'changed grayscale pixels',np.count_nonzero(frames[0]!=frames[1]))

    return not np.array_equal(frames[0],frames[1])


if __name__ == '__main__':
    if len(sys.argv)!=4:
        sys.exit("Pass three PNG directories in LOD order")
    assert [measure(Path(folder)) for folder in sys.argv[1:]]==[True,True,False]
