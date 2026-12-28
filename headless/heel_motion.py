"""Compare terrain continuity at the animation wrap in each heel tracking shot."""
import sys, subprocess
import numpy as np

for path in sys.argv[1:]:
    # Regions outside the foot and away from the ground shadow.
    data = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-vf','crop=1440:80:0:820',
                                     '-pix_fmt','gray','-f','rawvideo','-'])
    frames = np.frombuffer(data,np.uint8).reshape(192,80,1440)
    print(path)
    for i in [72,108,178,179,180,181,182]:
        a,b = frames[i-1:i+1,:,::2].astype(float)
        # Compare the same image coordinates. During stance the camera
        # follows the planted foot, so nearby ground should stay in place.
        print(i,round(np.mean(np.abs(a-b)),3),round(np.corrcoef(a.ravel(),b.ravel())[0,1],4))
        if i >= 178:
            # The last heel is already swinging. Match the ground under
            # the moving camera using a 2D search to include lateral sway.
            tile=a[32:-32,150:-150]
            target=tile-tile.mean()
            dims=(130,1248)
            def score(img):
                return np.fft.irfft2(np.fft.rfft2(b,dims,axes=(0,1))*np.conj(np.fft.rfft2(img,dims,axes=(0,1))),dims,axes=(0,1))[:65,:301]
            def sums(data):
                integral=np.pad(data.cumsum(0).cumsum(1),((1,0),(1,0)))
                h,w=tile.shape
                return integral[h:,w:]-integral[:-h,w:]-integral[h:,:-w]+integral[:-h,:-w]
            variance=sums(b*b)-sums(b)**2/tile.size
            corr=score(target)/np.sqrt(variance*(target*target).sum())
            y,x=np.unravel_index(corr.argmax(),corr.shape)
            print("translated correlation and offsets",round(corr[y,x],4),x-150,y-32)
