"""Compare edge contrast at the outer eyelid in matched Godot frames."""
from pathlib import Path
import numpy as np
import subprocess

film = Path(__file__).with_name('lidjoin.mp4')
cmd = ['ffmpeg','-v','error','-xerror','-i',str(film),'-f','rawvideo','-pix_fmt','gray','-']
with subprocess.Popen(cmd, stdout=subprocess.PIPE) as video:
    for clip, count in [('Walk',48), ('EarFan',96)]:
        measurements = []
        for i in range(count):
            pair = np.frombuffer(video.stdout.read(1920*600), 'u1').reshape(600,1920)
            a,b = np.split(pair.astype(float),2,axis=1)
            # Near the center column the top and bottom edges are almost
            # horizontal. Sample vertical changes across a two-pixel span.
            result = []
            for im in (a,b):
                grad = abs(im[2:,400:560]-im[:-2,400:560])
                for rows in (slice(82,155),slice(443,518)):
                    result.append(np.median(grad[rows].max(axis=0)))
            result.append(abs(a[268:332,448:512]-b[268:332,448:512]).mean())
            measurements.append(result)
        x = np.array(measurements)
        print(clip, 'average upper/lower peak before and after',x[:,:4].mean(0),
              'peak center MAE',x[:,4].max())
        assert (x[:,2:4].mean(0) < x[:,:2].mean(0)).all()
        assert x[:,4].max() < 2
    assert not video.stdout.read(1) and video.wait()==0
