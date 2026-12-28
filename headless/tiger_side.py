from pathlib import Path
import shutil
for d in [Path('natural'),Path('tiger-review/assets/tiger')]:
 def source(name):
  p=d/name
  old=Path('/private/tmp')/(d.parts[0]+'-side-'+name)
  if not old.exists():shutil.copy(p,old)
  return old.read_text()
 s=source('mantle.gd').replace('dog: bool) -> void:', '''dog: bool, mesh: Mesh = null) -> void:
    # One shared texel per vertex keeps the grain continuous at UV cuts.
    var roots: ImageTexture
    if not dog and mesh:
        var vertices: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
        var rows := ceili(vertices.size()/256.)
        vertices.resize(rows*256)
        var image := Image.create_from_data(256,rows,false,Image.FORMAT_RGBF,vertices.to_byte_array())
        roots = ImageTexture.create_from_image(image)''').replace('        fur.render_priority','''        if roots:
            fur.set_shader_parameter("rest_points",roots)
            fur.set_shader_parameter("flank_coat",true)
        fur.render_priority''')
 (d/'mantle.gd').write_text(s)
 s=source('mantle.gdshader').replace('varying float coverage;', '''uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform bool flank_coat = false;
varying vec3 root;
varying float flank;
varying float coverage;''').replace('    sweep-=NORMAL','''    root=vec3(0.);
    flank=0.;
    if(tiger_ruff && flank_coat){
        root=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
        float hip=smoothstep(-.75,-.47,root.x)*(1.-smoothstep(.50,.66,root.x));
        float lower=smoothstep(.31,.58,root.y);
        flank=hip*lower*smoothstep(.10,.174,abs(root.z));
        vec3 flow=vec3(-1.41,-.44-.75*(1.-smoothstep(.45,.97,root.y)),0.);
        sweep=mix(sweep,flow,flank);
        reach=mix(reach,.77,flank);
        coverage=max(coverage,flank);
    }
    sweep-=NORMAL''').replace('    float blend=', '''    if(flank>0.){
        // Comb along a curved line running down and back across the ribs.
        float x=root.x*1000.;
        float y=(root.y-.55*abs(root.z))*1000.;
        float arc=y-(.49-.00032*y)*x-.00035*x*x;
        arc+=2.5*sin(.037*x+.029*y)+.65*sin(.137*x+.16*y)+.32*sin(.27*x+.37*y);
        arc+=layer*.83*sin(.21*x+.17*y);
        st=vec2(arc,x);
        cell=st*vec2(1.25,.093);
    }
    float blend=''').replace('    float cut=', '''    if(flank>0.) blur=clamp(.15*length(fwidth(root)*1100.),.06,.46);
    float cut=''').replace('    ROUGHNESS=', '''    if(flank>0.){
        float m=smoothstep(.0,.70,flank);
        ALBEDO=mix(ALBEDO,pigment*(.31+.25*layer+.83*seed+.21*tuft),m);
        ALPHA=mix(ALPHA,opacity*flank*(.54+.37*grazing),m);
    }
    ROUGHNESS=''')
 (d/'mantle.gdshader').write_text(s)
 name='field.gd' if d.name=='natural' else 'preview.gd'
 (d/name).write_text(source(name).replace('attach(hide,index==2)','attach(hide,index==2,surface.mesh)').replace('attach(material, false)','attach(material, false, hide.mesh)'))
for d in [Path('natural'),Path('tiger-review/assets/tiger')]:
 p=d/'mantle.gdshader'
 s=p.read_text().replace('    if(coverage<.04)', '''    float footprint=length(fwidth(root))*1000.;
    if(coverage<.04)''').replace('smoothstep(-.75,-.47','smoothstep(-.81,-.56').replace('smoothstep(.50,.66','smoothstep(.53,.69').replace('smoothstep(.10,.174','smoothstep(.086,.165')
 a=s.index('    if(flank>0.){')
 b=s.index('    float blend=',a)
 block=s[a:b].replace('        st=vec2(arc,x);','        vec2 fibres=vec2(arc,x);').replace('        cell=st*vec2(1.25,.093);','''        float mix_in=smoothstep(.0,.53,flank);
        float visible=1.-smoothstep(1.15,4.8,footprint);
        float hair=noise2(fibres*vec2(1.25,.093));
        float clump=noise2(fibres*vec2(.29,.052));
        seed=mix(seed,mix(.5,hair,visible),mix_in);
        tuft=mix(tuft,mix(.5,clump,.44+.56*visible),mix_in);''')
 s=s[:a]+s[b:]
 s=s.replace('    float height=.38',block+'    float height=.38').replace('blur=clamp(.15*length(fwidth(root)*1100.),.06,.46);','blur=mix(blur,clamp(.16*footprint,.06,.46),smoothstep(.0,.53,flank));')
 p.write_text(s)
