shader_type canvas_item;
uniform float offset;
uniform sampler2D cast_mask : filter_linear, repeat_disable;
uniform float density;
uniform float soft_radius;
float cast_shadow(vec2 p){
    vec2 texel=1./vec2(textureSize(cast_mask,0));
    p=.5+(p-.5)*vec2(720.,450.)*texel;
    vec4 center=texture(cast_mask,p);
    float close=center.r*2.;
    float far_mask=center.a-center.r;
    // Two area filters on the same projection. Red is the low, sharper
    // part of the silhouette. The remainder is softened over a wider disk.
    for(int i=0;i<16;i++){
        float a=float(i)*2.399963;
        vec2 v=vec2(cos(a),sin(a))*texel;
        float radius=soft_radius*sqrt((float(i)+.5)/16.);
        vec4 tap=texture(cast_mask,p+v*radius*vec2(1.55,.74));
        far_mask+=max(tap.a-tap.r,0.);
        if(i<6){close+=texture(cast_mask,p+v*.94).r;}
    }
    return clamp(1.18*close/8.+far_mask/17.,0.,1.08);
}
uniform float view_scale = 1.;
uniform float rise;
uniform float focus;
uniform float pan;
uniform float origin;
uniform vec4 body_axis;
uniform float body_radius = .09;
uniform float body_shade;
uniform vec4 legs[8];
uniform float limb_strength = .36;
uniform vec3 floor_divisor = vec3(1.,0.,0.);
uniform vec2 soil_origin;
uniform vec2 soil_u;
uniform vec2 soil_v;
uniform bool shared_sun = true;
uniform bool overhead = false;
uniform sampler2D dirt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float savanna_width = 0.;
uniform sampler2D plate : source_color, filter_linear_mipmap, repeat_disable;
// Each ground cell samples an overlapping patch of the same habitat.
// The source rectangle depends only on position, never on camera direction.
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
vec3 patch_color(vec2 id,vec2 local,vec2 dy){
    vec2 seed=soil_seed(id+vec2(23.,61.));
    vec2 center=vec2(.285,.779)+seed*vec2(.43,.027);
    vec2 mirror=vec2(seed.x<.5 ? -1.:1.,1.);
    // Use only interior texels. Adjacent cells overlap and reflect
    // independently so neither border clamping nor repeated seams show.
    if(overhead){
        center=vec2(.5)+(seed-.5)*.12;
        mirror.y=seed.y<.5 ? -1.:1.;
    }
    // Integrate the long axis of each footprint without losing its narrow detail.
    vec2 at=center+local*mirror;
    vec2 delta=dy*mirror;
    float mip=max(0.,log2(length(dy*vec2(textureSize(plate,0)))/6.));
    vec3 total=vec3(0.);
    for(int i=0;i<6;i++){
        total+=textureLod(plate,at+delta*((float(i)-2.5)/6.),mip).rgb;
    }
    vec3 rgb=total/6.;
    if(overhead){
        float lum=dot(rgb,vec3(.299,.587,.114));
        rgb=mix(rgb,vec3(lum),.18)*vec3(.97,.99,1.);
    }
    return rgb;
}
vec3 soil(vec2 point, vec2 pixel, vec2 vertical, float occlusion){
    if(!overhead && savanna_width>0.){
        // The animal and its ground cover the same number of metres per unit.
        // Keep the lighting direction fixed. A slower layer varies the ochre
        // around the stones and breaks up repeats over longer strides.
        vec2 ground_m=point*savanna_width;
        vec2 uv=ground_m/2.56;
        vec2 across=dFdx(uv);
        vec2 along=vertical*pixel.y*savanna_width/2.56;
        vec3 sand=textureGrad(dirt,uv,across,along).rgb;
        float wash=canopy(ground_m*1.7+vec2(6.,3.));
        float broad=canopy(ground_m*.61+vec2(22.,14.));
        return sand*(.86+.16*wash+.12*broad);
    }
    vec2 scale=vec2(1.06,.164);
    vec2 pitch=vec2(.38,.110);
    if(overhead){
        // Normalized plane coordinates span 3.76 m per unit for the tiger.
        scale=vec2(3.76/1.75);
        pitch=vec2(.58);
    }
    vec2 grid=(point*scale)/pitch;
    vec2 id=floor(grid);
    vec2 f=fract(grid);
    vec2 w=smoothstep(vec2(.30),vec2(.70),f);
    vec2 dy=vertical*scale*pixel.y;
    vec3 sum=vec3(0.);
    if(w.x<1. && w.y<1.)sum+=(1.-w.x)*(1.-w.y)*patch_color(id,f*pitch,dy);
    if(w.x>0. && w.y<1.)sum+=w.x*(1.-w.y)*patch_color(id+vec2(1.,0.),(f-vec2(1.,0.))*pitch,dy);
    if(w.x<1. && w.y>0.)sum+=(1.-w.x)*w.y*patch_color(id+vec2(0.,1.),(f-vec2(0.,1.))*pitch,dy);
    if(w.x>0. && w.y>0.)sum+=w.x*w.y*patch_color(id+1.,(f-1.)*pitch,dy);
    if(overhead){
        // Broad gaps in the canopy and finer flecks share the ground's motion.
        vec2 p=point*4.6+vec2(14.,7.);
        float light=.49*canopy(p)+.28*canopy(p*2.7)+.16*canopy(p*7.1)+.07*canopy(p*14.);
        // Leaf clusters break up the edges of the larger pools of light.
        float gaps=canopy(p*21.)*.64+canopy(p*37.)*.36;
        float beam=smoothstep(.43,.68,light+.23*(gaps-.5));
        sum*=.81+.38*gaps;
        // The canopy and the animal block the same direct light.
        // Keep diffuse skylight separate from the warm sun contribution.
        beam*=1.-occlusion;
        sum*=mix(vec3(.76,.81,.87),vec3(1.34,1.26,1.12),beam);
    }
    return sum;
}
void fragment(){
    vec2 p=UV;
    vec2 ground=(p-.5)*view_scale+.5-vec2(0.,rise);
    float t=smoothstep(.625,.687,ground.y);
    vec3 color=vec3(0.);
    if(t<1.){
        // Keep distant landmarks behind the focal plane as the camera turns.
        vec2 far_uv=(p-.5)*mix(vec2(.78,.95),vec2(.50,.56),focus)+vec2(.39+origin,.5);
        // Both projections share the same vertical origin. A narrow blend
        // between different origins folded the tree line during zoom.
        far_uv.y=mix(far_uv.y-rise,ground.y,smoothstep(.25,.625,ground.y));
        far_uv.x+=offset*.035+pan;

        float blur=mix(1.25,15.,focus);
        float level=max(0.,log2(blur*.54));
        vec2 disk=blur/vec2(1440.,900.);
        vec3 sum=vec3(0.);
        for(int i=0;i<12;i++){
            float a=float(i)*2.399963;
            vec2 d=vec2(cos(a),sin(a))*disk*sqrt((float(i)+.5)/12.);
            // Wrap each filter sample before blending the plate edges.
            // This keeps the portrait blur continuous at the seam.
            float u=mod(far_uv.x+d.x,.90);
            vec2 uv=vec2(u,far_uv.y+d.y);
            vec3 tap=textureLod(TEXTURE,uv,level).rgb;
            if(u<.10){
                vec3 end_tex=textureLod(TEXTURE,uv+vec2(.90,0.),level).rgb;
                tap=mix(end_tex,tap,smoothstep(.014,.086,u));
            }
            sum+=tap*tap;
        }
        color=sqrt(sum/12.);
    }
    float mask=cast_shadow(p);
    bool forest=overhead && shared_sun;
    if(t>0.){
        float divisor=max(.0001,dot(floor_divisor,vec3(1.,p)));
        vec2 world=(soil_origin+soil_u*p.x+soil_v*p.y)/divisor;
        vec2 vertical=(soil_v-world*floor_divisor.z)/divisor;
        // An elongated penumbra under the animal, separate from the
        // directional silhouette. Evaluate before scrolling the ground.
        vec2 axis=body_axis.zw-body_axis.xy;
        float along=clamp(dot(world-body_axis.xy,axis)/max(dot(axis,axis),.00001),0.,1.);
        vec2 local=(world-body_axis.xy-along*axis)/body_radius;
        float shade_body=body_shade*exp(-.68*dot(local,local))*(.82+.18*sin(along*3.14159));
        float blocked=0.;
        if(body_shade>0.) for(int i=0;i<8;i++){
            vec2 r=(world-legs[i].xy)/max(.0001,legs[i].z);
            blocked+=legs[i].w*exp(-.72*dot(r,r));
        }
        shade_body=1.-(1.-shade_body)*exp(-limb_strength*blocked);
        world.x+=offset;
        vec3 floor_tex=soil(world,SCREEN_PIXEL_SIZE,vertical,forest ? min(mask,1.) : 0.);
        floor_tex*=1.-shade_body*vec3(1.,.94,.84);
        color=mix(color,floor_tex,t);
    }
    vec2 d=p-vec2(.49,.5);
    float shade=1.-.51*dot(d,d)-.21*(1.-smoothstep(.0,.20,p.y));
    float sun=mask*density*(forest ? .22 : 1.);
    COLOR=vec4(color*shade*(1.-sun*vec3(1.,.90,.74)),1.);
}
