"""Measure the passing legs and a patch of bare soil in the paired Godot clip."""
import sys
import subprocess
import numpy as np

for path in sys.argv[1:] or ["limb-light.mp4"]:
    stream = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-pix_fmt","gray","-f","rawvideo","-"], stdout=subprocess.PIPE)
    soil = []
    bias = []
    for i in range(108):
        pixels = stream.stdout.read(1800*1440)
        before, after = np.frombuffer(pixels, dtype=np.uint8).reshape(2,900,1440).astype(float)
        change = before-after
        soil.append(np.abs(change[780:860,200:1200]).mean())
        bias.append(abs(change[780:860,200:1200].mean()))
        if i == 8:
            # The far shin is exposed as the near paw takes weight.
            for name, roi in [("hind", np.s_[380:411,637:676]),
                              ("fore", np.s_[432:464,997:1022]),
                              ("near", np.s_[445:488,470:504])]:
                print(name, round(before[roi].mean(),2), round(after[roi].mean(),2))
                if name != "near":
                    assert change[roi].mean() > 8
                else:
                    assert abs(change[roi].mean()) < 6
    print(path, "peak mean soil difference", round(max(soil),3))
    # Allow high-frequency compression noise but reject a systematic light shift.
    print("peak soil bias", round(max(bias),3))
    assert max(bias)<1 and max(soil)<3
    assert stream.stdout.read() == b'' and stream.wait() == 0
