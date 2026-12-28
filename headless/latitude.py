import subprocess, numpy as np, sys
root='/private/tmp/cap-latitude'
frames=108
p=subprocess.Popen(['ffmpeg','-v','error','-c:v','png','-i',root+'/%04d.png','-frames:v',str(frames),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
masks=[]
stats=[]
for n in range(frames):
    img=np.frombuffer(p.stdout.read(1440*900*3),np.uint8).reshape(900,1440,3)
    if n<36:
        mask=np.minimum(img[:,:,0],img[:,:,2]).astype(int)-img[:,:,1]<45
        for dim in [0,1]:
            mask &= np.roll(mask,2,axis=dim)&np.roll(mask,-2,axis=dim)
        assert .025<mask.mean()<.85,(n,mask.mean(),img[2,2])
        masks.append(mask)
        continue
    a=img[masks[n%36]]
    y=a@np.array([.2126,.7152,.0722])
    stats.append([(a.max(1)==255).sum(),(y<8).sum(),len(a),*np.percentile(y,[5,50,99.9])])
assert p.wait()==0
for i,group in enumerate(np.array(stats).reshape(-1,3,12,6)):
    for species,x in zip(['elephant','tiger','wild dog'],group):
        print(i,species,'clipped, below 8, sampled',x[:,:3].sum(0).astype(int),'mean p5/50/99.9',x[:,3:].mean(0).round(2))
before,after=np.array(stats).reshape(2,3,12,6)
assert (after[:,:,0].sum(1)<.1*before[:,:,0].sum(1)).all()
assert (after[:,:,1].sum(1)/after[:,:,2].sum(1)<.01).all()
assert (abs(before[:,:,4].mean(1)-after[:,:,4].mean(1))<8).all()
