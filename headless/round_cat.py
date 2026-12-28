import subprocess,sys
from pathlib import Path
sys.path.insert(0,'tiger-review/assets/tiger')
from taper_lids import taper
for lod in range(3):
    f=Path('assets/tiger')/f'tiger-lod{lod}.glb'
    data=bytearray(subprocess.check_output(['git','-C','tiger-review','show','2ed7850:'+str(f)]))
    taper(data,lod)
    (Path('tiger-review')/f).write_bytes(data)
