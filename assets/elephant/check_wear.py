"""Measure the lower shadow boundary inside the tusk on two profile views."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name('wear.mp4')
# Each pair is a column and a row near the internal light transition.
for frame, points in [(23, [(310,495),(340,485),(370,475),(400,462)]),
                      (108, [(470,410),(510,400),(550,387),(590,365)])]:
    args = ['ffmpeg','-v','error','-i',str(film),'-vf',f'select=eq(n\\,{frame})',
            '-frames:v','1','-pix_fmt','gray','-f','rawvideo','-']
    image = np.frombuffer(subprocess.check_output(args),np.uint8).reshape(600,1920)
    edges = []
    for offset in [0,960]:
        peaks = []
        for x,y in points:
            strip = image[y-14:y+13,offset+x:offset+x+6].mean(1)
            peaks.append(np.max(strip[:-5]-strip[5:]))
        edges.append(np.mean(peaks))
    print(frame, 'mean peak drop over five pixels', np.round(edges,2))
    assert 0 < edges[1] < .8*edges[0]
