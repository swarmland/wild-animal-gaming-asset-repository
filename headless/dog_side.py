from pathlib import Path
import shutil
base=Path('natural')
draft=Path('wild-dog-review/assets/wild-dog')
def source(d,name):
 p=d/name
 old=Path('/private/tmp')/(d.parts[0]+'-dogflank-'+name)
 if not old.exists():shutil.copy(p,old)
 return old.read_text()
s=source(base,'mantle.gdshader')
def piece(start,end):
 a=s.index(start)
 return s[a:s.index(end,a)]
def ins(src,before,add):
 assert src.count(before)==1
 return src.replace(before,add+before)
v='''    if(face_coat && flank_coat){
        root=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
        float length_mask=smoothstep(-.56,-.43,root.x)*(1.-smoothstep(.39,.51,root.x));
        float limb=smoothstep(.27,.475,root.y);
        flank=length_mask*limb*smoothstep(.054,.109,abs(root.z));
        float leg=smoothstep(.13,.35,abs(root.x))*(1.-smoothstep(.40,.72,root.y));
        vec3 flow=mix(vec3(-1.34,-.58,0.),vec3(-.46,-1.29,0.),leg);
        sweep=mix(sweep,flow,flank);
        reach=mix(reach,.72-.21*leg,flank);
        coverage=max(coverage,flank);
    }
'''
f='''    if(face_coat && flank>0.){
        // Turn the grain down the upper limbs and vary the clumps on each side.
        float x=root.x*1000.;
        float y=(root.y-.42*abs(root.z))*1000.;
        float limb=smoothstep(126.,342.,abs(x))*(1.-smoothstep(357.,680.,y));
        float side=sign(root.z)*37.;
        float arc=y-.44*x+1.66*sin(.057*x+.04*y+side)+.39*sin(.26*x+.31*y);
        float fall=x-.34*y+1.23*sin(.05*y+.071*x+side)+.41*sin(.36*y-.28*x);
        vec2 across=vec2(arc+layer*.94*sin(.24*x+.14*y),x+side);
        vec2 down=vec2(fall+layer*.76*cos(.18*y-.11*x),y+side);
        float hair=mix(noise2(across*vec2(1.53,.137)),noise2(down*vec2(1.68,.175)),limb);
        float clump=mix(noise2(across*vec2(.26,.065)),noise2(down*vec2(.31,.071)),limb);
        float visible=1.-smoothstep(.86,3.35,footprint);
        float m=smoothstep(.0,.51,flank);
        seed=mix(seed,mix(.5,hair,visible),m);
        tuft=mix(tuft,mix(.5,clump,.35+.65*visible),m);
    }
'''
color=piece('    if(flank>0.){\n        float m=', '    ROUGHNESS=').replace('if(flank>0.)','if(face_coat && flank>0.)').replace('.31+.25*layer+.83*seed+.21*tuft','.24+.26*layer+.98*seed+.25*tuft').replace('.54+.37*grazing','.53+.38*grazing')
dog=source(draft,'mantle.gdshader')
dog=ins(dog,'varying float coverage;',piece('uniform sampler2D rest_points','varying float coverage;'))
dog=ins(dog,'    sweep-=NORMAL','    float reach=1.-.48*facial;\n    root=vec3(0.);\n    flank=0.;\n'+v)
dog=dog.replace('*(1.-.48*facial)*','*reach*').replace('    if(coverage<.04)','    float footprint=length(fwidth(root))*1000.;\n    if(coverage<.04)')
dog=ins(dog,'    float height=',f)
dog=ins(dog,'    float cut=',piece('    if(flank>0.) blur=', '    float cut='))
dog=ins(dog,'    ROUGHNESS=',color)
(draft/'mantle.gdshader').write_text(dog)
s=s.replace('if(flank>0.){','if(tiger_ruff && flank>0.){')
s=ins(s,'    sweep-=NORMAL',v)
s=ins(s,'    float height=',f)
s=ins(s,'    ROUGHNESS=',color)
(base/'mantle.gdshader').write_text(s)
m=source(base,'mantle.gd').replace('if not dog and mesh:', 'if mesh:')
(base/'mantle.gd').write_text(m)
(draft/'mantle.gd').write_text(m.replace('        fur.set_shader_parameter("tiger_ruff", not dog)\n',''))
(draft/'preview.gd').write_text(source(draft,'preview.gd').replace('attach(material, true)','attach(material, true, hide.mesh)'))
check=Path('tiger-review/assets/tiger/check_flank_coat.gd').read_text().replace('tiger','wild-dog').replace('hide,false','hide,true').replace('-.81','-.56').replace('>=.69','>=.51').replace('<=.31','<=.27').replace('<=.086','<=.054')
(draft/'check_flank_coat.gd').write_text(check)
