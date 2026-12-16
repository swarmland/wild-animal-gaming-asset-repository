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
    vec3 coat=texture(pigment,UV).rgb*COLOR.rgb;
    vec3 shade=vec3(.006,.009,.014);
    vec3 glint=coat*vec3(1.58,1.32,1.06);
    ALBEDO=mix(shade,glint,warm/max(.001,shadow+warm));
    ALPHA=strength*(shadow+warm);
}
