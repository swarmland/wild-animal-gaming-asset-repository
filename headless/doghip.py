from pathlib import Path
p=Path('wild-dog-review/assets/wild-dog/check_throat.py')
s=p.read_text().split("    print(len(lines)")[0].replace('from mathutils.bvhtree import BVHTree','').replace('Path(__file__)','p').replace('(v[:,0]>.24)&(v[:,0]<.55)&(v[:,1]<.61)','(v[:,0]<-.16)')
exec(s+"""
    print(len(lines),len(pair),np.round(np.percentile(errors,[0,50,95,100]),1),errors.mean())
    for i in np.argsort(errors.max(1))[-4:]:
        print('worst',v[lines[i][0]].round(3), pix[list(lines[i])].round(1),pix[leg_lines[i]].round(1), errors[i].max().round(2))
""")
