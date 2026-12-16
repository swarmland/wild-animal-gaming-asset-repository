shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform vec3 joints[12];
uniform float strength = 1.;

// Fraction of the diffuse hemisphere obscured by a tapering limb.
// Allow a broad penumbra for light scattered through the short coat.
float cover(vec3 p,vec3 n,vec3 a,vec3 b,float r0,float r1){
    vec3 axis=b-a;
    float t=clamp(dot(p-a,axis)/max(.00001,dot(axis,axis)),0.,1.);
    vec3 delta=a+t*axis-p;
    float d=max(.001,length(delta));
    float r=mix(r0,r1,t);
    float facing=smoothstep(-.54,.84,dot(n,delta)/d);
    // A long blocker covers more sky than a sphere of the same radius.
    float ratio=min(1.,r/d);
    float extent=length(cross(axis,delta/d));
    float strip=ratio*min(1.,extent/(1.8*d));
    return facing*max(ratio*ratio,strip);
}

void fragment(){
    vec3 p=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    if(p.y>.68) discard;
    vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
    vec3 chest=(joints[2]+joints[5])*.5-vec3(0.,.095,0.);
    vec3 rump=(joints[8]+joints[11])*.5-vec3(0.,.075,0.);
    float trunk=cover(p,n,chest,rump,.182,.147);
    // Query the opposite limbs only. A smooth handover at the midline
    // avoids a seam along the underside of the abdomen.
    float legs=0.;
    for(int i=0;i<12;i+=3){
        float side=sign(joints[i+2].z);
        float opposite=1.-smoothstep(-.05,.05,p.z*side);
        float low=cover(p,n,joints[i],joints[i+1],.039,.055);
        float high=cover(p,n,joints[i+1],joints[i+2],.06,.116);
        legs+=opposite*max(low,high);
    }
    float shade=(.39*trunk+.62*legs)*(1.-smoothstep(.42,.68,p.y));
    ALBEDO=vec3(.055,.038,.028);
    ALPHA=strength*min(.48,shade);
}
