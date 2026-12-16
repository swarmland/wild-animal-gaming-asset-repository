shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
varying vec4 dust;
varying float altitude;
void vertex(){
    dust=INSTANCE_CUSTOM;
    vec3 center=MODEL_MATRIX[3].xyz;
    vec3 delta=mat3(INV_VIEW_MATRIX)*vec3(VERTEX.xy*dust.x,0.);
    altitude=center.y+delta.y;
    VERTEX=delta;
}
float hash(vec2 p){
    vec3 h=fract(p.xyx*vec3(.1031,.103,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float noise2(vec2 p){
    vec2 i=floor(p), f=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
               mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
void fragment(){
    vec2 q=UV-.5;
    float radius=length(q);
    if(altitude<0. || radius>.5) discard;
    float grain=noise2(6.*q+dust.z*41.)+.42*noise2(17.*q+dust.z*21.);
    float cloud=(1.-smoothstep(.04,.50,radius))*grain*smoothstep(0.,.009,altitude);
    ALPHA=dust.y*mix(cloud,1.-smoothstep(.18,.49,radius),dust.w);
    ALBEDO=mix(vec3(.85,.652,.445),vec3(.28,.153,.081),dust.w);
}
