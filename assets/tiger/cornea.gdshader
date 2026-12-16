shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform vec2 atlas_size;
uniform vec2 iris;
uniform float radius;
uniform sampler2D habitat : source_color, filter_linear_mipmap, repeat_disable;
uniform bool forest;
uniform bool forest_gaps = true;
uniform float iris_light : hint_range(0.,1.) = 1.;
uniform float clearing : hint_range(0.,1.) = 1.;
uniform float sky_strength : hint_range(0.,1.) = 1.;

uniform sampler2D nasal_color : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D nasal_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform float nasal_gain = 1.;

void fragment() {
    vec2 chart=UV*atlas_size-vec2(768.,1360.);
    if(forest && nasal_gain>0. && abs(chart.x)<73. && abs(chart.y)<78.){
        float x=abs(chart.x);
        float y=chart.y;
        // Isolate the pink leather from the black nostril wells and hair.
        vec2 du=dFdx(UV),dv=dFdy(UV);
        vec3 color_n=textureGrad(nasal_color,UV,du,dv).rgb;
        float mask=smoothstep(.025,.115,color_n.r-color_n.g);
        mask*=1.-smoothstep(55.,65.,x);
        mask*=smoothstep(-76.,-54.,y)*(1.-smoothstep(24.,32.,y-17.*smoothstep(9.,38.,x)));
        mask*=mix(smoothstep(2.,7.,x),1.,smoothstep(-20.,5.,y));
        float spread=length(fwidth(chart));
        vec2 pores=textureGrad(nasal_normal,UV,du,dv).rg*2.-1.;
        float detail=1.-smoothstep(.74,3.8,spread);
        vec3 normal_n=normalize(NORMAL+(.72*detail)*(TANGENT*pores.x+BINORMAL*pores.y));
        vec3 reflection_n=normalize(mat3(INV_VIEW_MATRIX)*reflect(-normalize(VIEW),normal_n));
        float rim_n=pow(1.-clamp(dot(normal_n,VIEW),0.,1.),3.);
        // Use the same two canopy openings as the eyes, with broader lobes.
        float width_n=.022+.042*(1.-detail);
        float gap_n=exp((dot(reflection_n,normalize(vec3(.96,.38,-.22)))-1.)/width_n);
        float upper_n=exp((dot(reflection_n,normalize(vec3(.76,.64,.15)))-1.)/(1.55*width_n));
        float sky_n=smoothstep(-.18,.65,reflection_n.y);
        float glint_n=(.29*gap_n+.19*upper_n)*.022/width_n;
        ALBEDO=mix(vec3(.63,.76,.89),vec3(1.,.97,.89),min(1.,glint_n*4.));
        ALPHA=nasal_gain*mask*(glint_n+(.045+.13*rim_n)*sky_n);
    }else{
    vec2 q=(UV*atlas_size-iris)/radius;
    float r=length(q);
    if (r>1.15) discard;
    vec3 n=normalize(NORMAL);
    vec3 ray=normalize(mat3(INV_VIEW_MATRIX)*reflect(-normalize(VIEW),n));
    // Fold the habitat plate around the viewing hemisphere. The curved
    // surface and current eye orientation determine where the horizon falls.
    float u=.5+.47*dot(ray.xz,vec2(.68,-.7332));
    float v=.44-.42*ray.y;
    vec3 scene=textureLod(habitat,vec2(u,v),1.65).rgb;
    float sky=smoothstep(-.05,.32,ray.y);
    float grazing=pow(1.-clamp(dot(n,VIEW),0.,1.),4.);
    vec3 cool=vec3(.69,.84,1.);
    // Keep the background silhouettes in the lower portion of the reflection.
    float luminance=dot(scene,vec3(.2126,.7152,.0722));
    vec3 light=mix(scene, cool, sky*(forest?.26:.58));
    light*=mix(.42,1.18,smoothstep(.06,.61,luminance));
    float window=smoothstep(-.18,.32,ray.y)*(1.-smoothstep(.67,.97,ray.y));
    float edge=1.-smoothstep(.80,1.15,r);
    // A brighter opening in the sky reflects off the convex cornea.
    // The environment stays fixed in world space as the animal looks around.
    vec3 opening=normalize(vec3(.76,.64,.15));
    float d=max(0.,1.-dot(ray,opening));
    float width=max(fwidth(d),.0001);
    float core=exp(-d/(.006+width*.37))*.006/(.006+width*.37);
    float halo=exp(-d*13.);
    float canopy=smoothstep(.18,.68,luminance);
    float gap=forest ? .42+.58*canopy : .74+.26*canopy;
    float rim=smoothstep(.08,.48,ray.y)*(1.-smoothstep(.68,1.,ray.y));
    float sky_light=gap*((forest?.55:.24)*core+.25*halo+.09*rim*canopy);
    // Roll off at the horizon so the reflected plate fades into the pupil.
    float horizon=smoothstep(-.15,.55,ray.y+.065*ray.x-.07*ray.z);
    float falloff=mix(.35,1.,horizon)*(.78+.22*canopy);

    float opacity=edge*(.018+window*(forest?.26:.197)+.22*grazing);
    float shine=sky_strength*edge*sky_light;
    // A break between branches just above the forest horizon. Integrate
    // small highlights over the reflected pixel footprint as the camera recedes.
    vec3 tint=mix(vec3(.72,.85,1.),vec3(1.,.98,.91),core);
    if (forest) {
        vec3 axis=normalize(vec3(.96,.38,-.22));
        vec3 across=normalize(cross(axis,vec3(0.,1.,0.)));
        vec2 st=vec2(dot(ray,across),dot(ray,cross(across,axis)));
        vec2 footprint=fwidth(st);
        vec2 size=vec2(.148,.088);
        vec2 spread=sqrt(size*size+footprint*footprint/6.);
        vec2 uv=st/spread;
        float disc=exp(-dot(uv,uv))*size.x*size.y/(spread.x*spread.y);
        vec2 offset=(st-vec2(.214,.096))/(spread*.50);
        disc+=.54*exp(-dot(offset,offset))*size.x*size.y/(spread.x*spread.y);
        float glow=exp(-dot(st,st)*18.);
        float glint=sky_strength*clearing*edge*smoothstep(.72,.94,dot(ray,axis))
                    *min(.93,1.15*disc+.15*glow);
        tint=mix(tint,vec3(1.,.995,.956),glint);
        shine+=glint*(1.-shine);
    }
    // Composite in one pass so the highlight does not add another mesh draw.
    float base=opacity*mix(1.,falloff,sky_strength)*(1.-shine);
    vec3 color=light*base+tint*shine;
    float alpha=base+shine;
    if (forest) {
        // An uneven strip of skylight between the trees. Its reflection
        // crosses the pupil as the eye turns under a stationary canopy.
        float h=ray.y-.42+.055*ray.x-.04*ray.z;
        float softness=max(.065,.5*fwidth(h));
        float strip=1.-smoothstep(.035,.035+softness,abs(h));
        float clouds=smoothstep(.07,.54,luminance);
        float cover=.46+.54*clouds;
        float reflection=(strip*.22+.135*exp(-h*h*16.))*cover;
        if(forest_gaps){
            // The reflected tree line breaks up the patch of open sky.
            // Keep the direction in world space and integrate fine foliage
            // as the eye shrinks in the image. The two glints stay separate.
            float span=length(fwidth(ray));
            float level=clamp(log2(max(1.,span*310.)),1.9,6.);
            vec2 leaf_uv=vec2(.5+.46*ray.z,.46-.36*ray.y+.07*ray.x);
            vec3 leaves=textureLod(habitat,leaf_uv,level).rgb;
            float opening_mask=smoothstep(.055,.47,dot(leaves,vec3(.21,.72,.07)));
            float gap_height=ray.y-.47+.076*ray.x-.093*ray.z;
            float variance=.039+min(.16,span*span*.0833);
            float patch=exp(-gap_height*gap_height/variance)*sqrt(.039/variance);
            reflection=patch*(.055+.14*opening_mask+.077*clouds);
        }
        // Approximate light returning through the lower iris. Keep the
        // center clear so only the reflected sky reaches the dark pupil.
        float annulus=smoothstep(.39,.49,r)*(1.-smoothstep(.68,.94,r));
        float bounce=annulus*smoothstep(-.23,.58,q.y)*.36;
        float transmission=iris_light*edge*(1.-alpha);
        color+=transmission*(vec3(.91,.59,.18)*bounce+cool*reflection);
        alpha+=transmission*(bounce+reflection);
    }
    ALPHA=alpha;
    ALBEDO=color/max(alpha,.0001);
    }
}
