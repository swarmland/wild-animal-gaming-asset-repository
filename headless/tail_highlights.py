"""Measure near-white highlights in matched 1440x900 Godot captures."""
import subprocess,sys
import numpy as np
for name in sys.argv[1:]:
    ear='ear' in name.lower()
    region='crop=304:156:904:256' if ear else 'crop=1440:900:0:0'
    width,height=(304,156) if ear else (1440,900)
    with subprocess.Popen(['ffmpeg','-v','error','-i',name,'-vf',region,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE) as proc:
        stats=[]
        while raw:=proc.stdout.read(width*height*3):
            im=np.frombuffer(raw,'u1').reshape(-1,3)
            # H.264 and browser JPEG rounding make exact 255 unreliable.
            low=im.min(1)
            stats.append([(low>=250).sum(),(low>=160).sum(),np.percentile(low,99.8)])
        assert proc.wait()==0
    a=np.array(stats)
    assert len(a)==120
    print(name)
    for part in ([a[67:68]] if ear else [a[:24],a[24:]]):
        print("mean near white, bright, P99.8",part.mean(0).round(2),"worst near white",int(part[:,0].max()))
