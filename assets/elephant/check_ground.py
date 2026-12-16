"""Track high-frequency dirt detail at the same ground points 1/6 second apart."""
import subprocess,sys
import numpy as np

def sample(frame,x,y):
    i=x.astype(int).clip(0,frame.shape[1]-2)
    j=y.astype(int).clip(0,frame.shape[0]-2)
    dx=x-i
    dy=y-j
    return (frame[j,i]*(1-dx)+frame[j,i+1]*dx)*(1-dy)+(frame[j+1,i]*(1-dx)+frame[j+1,i+1]*dx)*dy

def compare(frames,speed,width,offset):
    y,x=np.mgrid[766:824:2,180:1260:3]
    zscale=.088/np.hypot(1,.088)
    c=1/np.hypot(1,.088)
    distance=2.55
    vertical=(y+.5-450)/1440/distance
    ray=(.18+distance*zscale)/(zscale+c*vertical)
    depth=distance*c-ray*(c-vertical*zscale)
    lateral=(x+.5-720)/1440*ray/distance
    scores=[]
    for i in range(10,131,4):
        a,b=.20*np.sin(.88*(np.array([i,i+4])+1)/24)
        u=lateral*np.cos(a-b)+depth*np.sin(a-b)-speed/width/6*np.cos(b)
        v=depth*np.cos(a-b)-lateral*np.sin(a-b)-speed/width/6*np.sin(b)
        scale=distance+.18*zscale-v*c
        px=offset+719.5+1440*distance*u/scale
        py=449.5+1440*distance*(.18*c+v*zscale)/scale
        valid=(px>5)&(px<1434)&(py>753)&(py<895)
        def detail(frame,x,y):
            return (sample(frame,x,y)-.5*(sample(frame,x-4,y)+sample(frame,x+4,y)))[valid]
        scores.append(np.corrcoef(detail(frames[i],x,y),detail(frames[i+4],px,py))[0,1])
    return np.median(scores)

for filename in sys.argv[1:]:
    print(filename)
    with subprocess.Popen(['ffmpeg','-v','error','-i',filename,'-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE) as proc:
        frames=np.frombuffer(proc.stdout.read(1440*900*240),np.uint8).reshape(240,900,1440)
        assert proc.wait()==0
        for offset in (0,-2,2):
            score=compare(frames,1.125,8.56,offset)
            print('horizontal offset',offset,'median correlation',round(score,3))
