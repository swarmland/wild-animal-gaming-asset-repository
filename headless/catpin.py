from pathlib import Path
import subprocess
for path in [Path("natural/mantle.gdshader"),Path("tiger-review/assets/tiger/mantle.gdshader")]:
 s=path.read_text()
 if 'cat_ear' in s:s=Path('/private/tmp/'+path.parts[0]+'-prepin').read_text()
 else:Path('/private/tmp/'+path.parts[0]+'-prepin').write_text(s)
 s=s.replace('varying float brow;', '''varying float brow;
uniform bool cat_ear = true;
varying float lining;''').replace('    brow=0.;','''    // Only the concave front of each pinna. Leave the rear spot untouched.
    lining=0.;
    if(tiger_ruff && cat_ear && abs(atlas.x-1384.)<69. && atlas.y<490.){
        float row=atlas.y-(atlas.y>250. ? 272. : 20.);
        float u=atlas.x-1384.;
        lining=(1.-smoothstep(48.,69.,abs(u)))*smoothstep(0.,24.,row)*(1.-smoothstep(123.,177.,row));
        sweep=mix(sweep,-TANGENT*1.15-BINORMAL*(.42-.005*row+.18*sin(.073*row)),lining);
        reach=mix(reach,.42,lining);
        coverage=max(coverage,lining);
    }
    brow=0.;''').replace('    float blend=', '''    if(lining>0.){
        float u=p.x-1384.;
        float arc=p.y-u*(.19-.0032*(p.y-(p.y>250. ? 350. : 98.)))+.002*u*u;
        arc+=1.91*sin(.084*u+.112*p.y)+.44*sin(.38*u+.28*p.y)+.24*sin(.81*u+.66*p.y)+layer*1.36*sin(.12*p.y+.074*u);
        st=vec2(arc,u);
        cell=st*vec2(1.68,.16);
    }
    float blend=''').replace('    float cut=', '''    if(lining>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*vec2(400.,2847.)),.06,.4);
    float cut=''').replace('    ROUGHNESS=', '''    if(lining>0.){
        float row=p.y-(p.y>250. ? 272. : 20.);
        float lip=smoothstep(-47.,55.,p.x-1384.+14.*(tuft-.5));
        float depth=1.-smoothstep(78.,158.,row);
        vec3 hair=vec3(.57,.49,.405)*(.19+.81*depth)*(.26+.74*lip);
        ALBEDO=mix(pigment,hair,.79)*(.18+.36*layer+.88*seed+.38*tuft);
        ALPHA=opacity*lining*(.62+.19*grazing);
    }
    ROUGHNESS=''')
 path.write_text(s)
