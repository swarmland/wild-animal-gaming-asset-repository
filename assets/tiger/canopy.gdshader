shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;

uniform vec2 ground_offset;
uniform float trail_offset;
uniform float strength = 1.;
uniform sampler2D pigment : source_color, filter_linear_mipmap, repeat_disable;

vec2 soil_seed(vec2 cell){
    vec3 p=fract(cell.xyx*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.xx+p.yz)*p.zy);
}
float canopy(vec2 p){
    vec2 id=floor(p);
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(soil_seed(id).x,soil_seed(id+vec2(1.,0.)).x,f.x),
               mix(soil_seed(id+vec2(0.,1.)).x,soil_seed(id+1.).x,f.x),f.y);
}

uniform vec3 joints[12];
uniform float limb_gain = 1.;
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
    vec3 world=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    // Intersect a ray from each patch of fur with the moving ground.
    // The field camera spans 3.76 m in the wide view.
    vec2 point=(world.xz+ground_offset*world.y)/3.76+vec2(trail_offset,0.);
    vec2 p=point*4.6+vec2(14.,7.);
    float light=.49*canopy(p)+.28*canopy(p*2.7)+.16*canopy(p*7.1)+.07*canopy(p*14.);
    float gaps=canopy(p*21.)*.64+canopy(p*37.)*.36;
    float beam=smoothstep(.43,.68,light+.23*(gaps-.5));
    // Preserve dark stripes and reduce direct light beneath the torso.
    vec3 sun=normalize(vec3(-ground_offset.x,1.,-ground_offset.y));
    vec3 normal=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
    float facing=smoothstep(-.6,.7,dot(normal,sun));
    float shadow=(1.-beam)*(.16+.24*facing)*(.97+.28*(.5-gaps));
    float warm=beam*(.035+.18*facing)*(.61+.68*gaps);
    // The pale inner legs receive less sky when the paws pass each other.
    float blocked=0.;
    if(world.y<.90){
        vec3 chest=(joints[2]+joints[5])*.5-vec3(0.,.14,0.);
        vec3 hips=(joints[8]+joints[11])*.5-vec3(0.,.11,0.);
        float belly=cover(world,normal,chest,hips,.272,.235);
        float limbs=0.;
        for(int i=0;i<12;i+=3){
            float opposite=1.-smoothstep(-.066,.066,world.z*sign(joints[i+2].z));
            float lower=cover(world,normal,joints[i],joints[i+1],.071,.087);
            float upper=cover(world,normal,joints[i+1],joints[i+2],.089,.184);
            limbs+=opposite*max(lower,upper);
        }
        blocked=limb_gain*min(.52,.48*belly+.80*limbs)*(1.-smoothstep(.53,.90,world.y));
    }
    // Composite the occlusion over the sun and shade in a single pass.
    warm*=1.-blocked;
    shadow=mix(shadow,1.,blocked);
    vec3 coat=texture(pigment,UV).rgb*COLOR.rgb;
    vec3 shade=vec3(.006,.009,.014);
    vec3 glint=coat*vec3(1.58,1.32,1.06);
    ALBEDO=mix(shade,glint,warm/max(.001,shadow+warm));
    ALPHA=strength*(shadow+warm);
}
