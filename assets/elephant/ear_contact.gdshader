shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;

uniform vec3 skull;
uniform vec3 near_ear;
uniform vec3 far_ear;
uniform vec3 near_top;
uniform vec3 far_top;
uniform float contact_gain = 1.;

// A short moving capsule approximates the part of the ear facing the cheek.
float cup(vec3 p, vec3 center, vec3 top){
    vec3 delta=p-center;
    vec3 axis=top-center;
    delta-=axis*clamp(dot(delta,axis)/max(.0001,dot(axis,axis)),0.,1.);
    return length(delta);
}

void fragment(){
    vec3 p=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    vec2 uv=UV*vec2(1536.,1024.);
    bool ear=((uv.x>=1007. && uv.x<=1198.) || (uv.x>=1355. && uv.x<=1535.))
        && uv.y>=127. && uv.y<=490.;
    float shade;
    if(ear){
        vec3 ray=skull-p;
        float d=length(ray);
        vec3 normal=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        float facing=smoothstep(-.52,.66,dot(normal,ray/max(.01,d)));
        shade=(.15+.24*facing)*(1.-smoothstep(.57,1.10,d));
    }else{
        float dist=min(cup(p,near_ear,near_top),cup(p,far_ear,far_top));
        shade=.32*(1.-smoothstep(.11,.55,dist));
    }
    if(shade<.001) discard;
    ALBEDO=vec3(.009,.006,.005);
    ALPHA=shade*contact_gain;
}
