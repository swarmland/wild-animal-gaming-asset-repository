from pathlib import Path
import sys,subprocess
sys.path.insert(0,'tiger-review/assets/tiger')
from groom_cheeks import groom
for lod in range(3):
    f=Path('assets/tiger')/f'tiger-lod{lod}.glb'
    data=bytearray(subprocess.check_output(['git','-C','tiger-review','show','366d478:'+str(f)]))
    groom(data,lod)
    Path('/private/tmp/jaw'+str(lod)+'.bin').write_bytes(data)
    if '--install' in sys.argv:
        for base in ['natural','tiger-review']:
            (Path(base)/f).write_bytes(data)
