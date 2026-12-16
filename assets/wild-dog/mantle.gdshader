shader_type spatial;
render_mode cull_back, depth_draw_never, blend_mix, diffuse_burley, specular_schlick_ggx;
uniform sampler2D coat : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float layer;
uniform float length_m;
uniform bool face_coat = false;
uniform bool ear_coat = true;
varying float pinna;
varying float coverage;
varying float facial;

float face_mask(vec2 p){
    float temple=abs(p.x-768.);
    float cheek=smoothstep(1150.,1360.,p.y)*(1.-smoothstep(1930.,2016.,p.y));
    cheek*=1.-smoothstep(610.,712.,temple);
    float socket=length((vec2(temple,p.y)-vec2(144.,1640.))/vec2(77.,98.));
    float leather=max(smoothstep(138.,250.,temple),smoothstep(1465.,1550.,p.y));
    float bridge=smoothstep(58.,145.,length(p-vec2(768.,1600.)));
    return cheek*leather*bridge*smoothstep(1.,1.64,socket);
}

void vertex(){
    vec2 atlas=UV*2048.;
    float side=abs(atlas.x-1792.);
    coverage=step(1542.,atlas.x)*smoothstep(144.,225.,side)
        *smoothstep(54.,294.,atlas.y)*(1.-smoothstep(1630.,1920.,atlas.y));
    facial=face_coat ? face_mask(atlas) : 0.;
    coverage=max(coverage,facial);

    vec3 sweep=vec3(-1.,-.23,0.);
    if(facial>0.){
        // Sweep along the unwrapped cheek, rotating with the skinned head.
        vec2 flow=normalize(vec2((atlas.x-768.)*.83,atlas.y-1600.+.01));
        sweep=(TANGENT*flow.x+BINORMAL*flow.y)*.78;
    }
    pinna=0.;
    if(face_coat && ear_coat && atlas.x>=1248. && atlas.x<=1520. && atlas.y<490.){
        // The shell uses regular rings. Separate guard hairs share its UV
        // patch but have off-grid roots and must not be extruded.
        vec3 column=(atlas.x-1384.)*vec3(32.,22.,14.)/272.;
        vec3 error=abs(column-round(column));
        if(min(error.x,min(error.y,error.z))<.00002){
            float row=atlas.y-(atlas.y>250. ? 272. : 20.);
            float lip=abs(sin((atlas.x-1384.)*.023099946));
            pinna=1.-smoothstep(110.,156.,row);
            pinna*=mix(.64,.57+.43*smoothstep(.38,.95,lip),smoothstep(1.,30.,row));
            coverage=max(coverage,pinna);
            sweep=smoothstep(1.,23.,row)*(-BINORMAL*.91+TANGENT*.25*sin((atlas.x-1384.)*.046199892));
        }
    }
    sweep-=NORMAL*dot(sweep,NORMAL);
    VERTEX+=coverage*layer*length_m*(1.-.48*pinna)*(1.-.48*facial)*(NORMAL+sweep*(.62+.44*layer));
}
float hash(vec2 p){
    vec3 h=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float noise2(vec2 p){
    vec2 i=floor(p);
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
        mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);
}
void fragment(){
    vec2 dx=dFdx(UV),dy=dFdy(UV);
    if(coverage<.04) discard;
    vec2 p=UV*2048.;
    // Phase is continuous across the two borders of the dorsal UV island.
    vec2 st=vec2(mod(p.x-1543.+249.,498.)-249.,p.y);
    st.x+=.23*sin(.26*st.y)+.53*sin(.056*st.y+.24*st.x);
    vec2 cell=st*vec2(1.35,.14);
    if(facial>0.){
        vec2 q=p-vec2(768.,1600.);
        float r=length(q);
        float angle=r>.001 ? atan(q.x,q.y) : 0.;
        float arc=angle*215.+1.45*sin(.037*r+angle*8.)+.55*sin(.089*r+angle*17.);
        st=vec2(arc,r);
        cell=st*vec2(.61,.066);
    }
    if(pinna>0.){
        float row=p.y-(p.y>250. ? 272. : 20.);
        float arc=p.x+layer*.95*sin(.33*p.x+row*.29)+.87*sin(row*.18+p.x*.23)+2.7*sin(row*.062+p.x*.044)+.39*sin(row*.47+p.x*.81);
        st=vec2(arc,row);
        cell=st*vec2(2.15,.24);
    }
    float seed=noise2(cell);
    float tuft=noise2(st*vec2(.31,.046));
    float height=.38*tuft+.62*seed;
    float blur=clamp(.15*length((abs(dx)+abs(dy))*vec2(2764.8,286.72)),.06,.36);
    if(facial>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*1536.),.05,.42);
    if(pinna>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*vec2(4403.,492.)),.075,.39);
    float cut=.11+.65*layer+.24*(1.-coverage);
    float opacity=smoothstep(cut-blur,cut+blur,height);
    vec3 pigment=textureGrad(coat,UV,dx,dy).rgb*COLOR.rgb;
    ALBEDO=pigment*(.82+.12*layer+.22*seed);
    float grazing=1.-abs(dot(NORMAL,VIEW));
    ALPHA=opacity*coverage*(.22+.62*grazing);
    if(facial>0.){
        ALBEDO=pigment*(.53+.14*layer+.66*seed+.13*tuft);
        ALPHA*=face_mask(p)*.84;
    }
    if(pinna>0.){
        ALBEDO=pigment*(.70+.30*layer+.38*seed+.12*tuft);
        ALPHA=opacity*pinna*(.36+.53*grazing);
    }
    ROUGHNESS=.86;
    SPECULAR=.15;
}
