shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;

uniform sampler2D cells : repeat_enable, filter_linear_mipmap;
uniform vec3 to_sun;
uniform vec3 skull;
uniform vec3 socket_a;
uniform vec3 socket_b;
uniform vec3 bend;
uniform vec3 upper;
uniform vec3 middle;
uniform vec3 lower;
uniform float ivory_gain = 1.;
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

// Approximate the solid angle of the nearby trunk. The far side of
// the ivory faces away from the trunk and receives almost no shading.
float occlusion(vec3 p,vec3 n,vec3 a,vec3 b,float ra,float rb){
    vec3 axis=b-a;
    float t=clamp(dot(p-a,axis)/max(.0001,dot(axis,axis)),0.,1.);
    vec3 ray=a+t*axis-p;
    float d=max(.001,length(ray));
    float ratio=min(1.,mix(ra,rb,t)/d);
    float facing=smoothstep(-.48,.86,dot(n,ray)/d);
    return ratio*ratio*(.08+.92*facing);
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
    if(uv.x>260. && uv.x<630. && uv.y>12. && uv.y<116.){
        vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        float blocked=occlusion(p,n,bend,upper,.213,.169);
        blocked=max(blocked,occlusion(p,n,upper,middle,.169,.141));
        blocked=max(blocked,occlusion(p,n,middle,lower,.141,.124));
        float lip=exp(-abs(uv.x-350.)*.088);
        float socket=.30*lip+.14*exp(-abs(uv.x-350.)*.024);
        shade+=ivory_gain*(1.-shade)*(socket+.49*blocked*(1.-socket));
    }else if(!ear){
        float gap=min(distance(p,socket_a),distance(p,socket_b));
        shade+=ivory_gain*(1.-shade)*.31*(1.-smoothstep(.119,.243,gap));
    }
    // Keep the relief on the head and upper shaft charts. Taper it off
    // before reaching the eyes, tusks, ear roots and the lower trunk.
    float head=smoothstep(914.,1030.,uv.x)*(1.-smoothstep(1106.,1112.5,uv.x))
              *smoothstep(603.,670.,uv.y)*(1.-smoothstep(860.,952.,uv.y));
    float shaft=smoothstep(248.,278.,uv.x)*(1.-smoothstep(489.,518.,uv.x))
               *smoothstep(670.,676.,uv.y)*(1.-smoothstep(825.,960.,uv.y));
    vec2 coord=uv*vec2(8.,5.)/256.;
    vec2 dx=dFdx(coord),dy=dFdy(coord);
    float density=max(length(dx),length(dy))*256.;
    float weight=max(head,shaft)*(1.-smoothstep(3.,9.,density));
    if(weight>.001){
        vec3 sun=mat3(VIEW_MATRIX)*to_sun;
        float light=smoothstep(-.35,.65,dot(sun,NORMAL));
        vec2 step_uv=(sun.x*dx+sun.y*dy)/max(.8,density);
        float h=textureGrad(cells,coord,dx,dy).r;
        // Sample on both sides of the crease along the projected light.
        float rise=textureGrad(cells,coord+step_uv,dx,dy).r
                  -textureGrad(cells,coord-step_uv,dx,dy).r;
        vec2 fine=coord*1.73+vec2(.38,.14);
        float grit=textureGrad(cells,fine,dx*1.73,dy*1.73).r;
        float value=.24*rise+.32*(mix(h,grit,.38)-.26);
        shade+=weight*(.55+.45*light)*max(0.,-value);
        float glint=weight*light*max(0.,value)*.27;
        if(shade+glint<.001) discard;
        ALBEDO=mix(vec3(.009,.006,.005),vec3(.91,.76,.61),glint/(shade+glint));
        ALPHA=(shade+glint)*contact_gain;
    }else{
        if(shade<.001) discard;
        ALBEDO=vec3(.009,.006,.005);
        ALPHA=shade*contact_gain;
    }
}
