shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform vec2 atlas_size;
uniform vec2 iris;
uniform float radius;
uniform sampler2D habitat : source_color, filter_linear_mipmap, repeat_disable;
uniform bool forest;
uniform bool curved_sky = true;
uniform vec3 savanna_sun = vec3(0.);
uniform float amber_gain : hint_range(0.,1.) = 1.;
uniform bool neutral_sky = false;
uniform float sky_strength : hint_range(0.,1.) = 1.;

void fragment() {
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
    if(neutral_sky){
        // A two-color horizon for the standalone preview without a plate.
        scene=mix(vec3(.16,.09,.036),vec3(.56,.64,.79),smoothstep(.32,.56,1.-v));
    }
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
    // Composite in one pass so the highlight does not add another mesh draw.
    float base=opacity*mix(1.,falloff,sky_strength)*(1.-shine);
    vec3 color=light*base+mix(vec3(.72,.85,1.),vec3(1.,.98,.91),core)*shine;
    float alpha=base+shine;
    if(dot(savanna_sun,savanna_sun)>.5){
        // The iris atlas has an elliptical pupil. Constrain the light
        // returned through the iris to its lower, pigmented annulus.
        float pupil=length(q*vec2(.91,1.14));
        float ring=smoothstep(.49,.59,pupil)*(1.-smoothstep(.72,.96,r));
        float a=atan(q.y,q.x+.00001);
        float detail=1.-smoothstep(.009,.047,length(fwidth(q)));
        float fibres=.76+detail*(.14*sin(71.*a+2.*r)+.10*sin(134.*a-6.*r));
        float bounce=.21*ring*smoothstep(-.41,.61,q.y)*fibres;
        float h=ray.y-.26-.113*ray.x+.076*ray.z+.041*(canopy-.5);
        float width2=.009+fwidth(h)*fwidth(h)/12.;
        float strip=.102*exp(-h*h/width2)*sqrt(.009/width2)*(.58+.42*canopy);
        float gain=amber_gain*sky_strength*edge;
        if(curved_sky){
            // Integrate a broader sky over the convex surface. Keep the
            // small sun reflection separate from the diffuse horizon.
            float pixel=length(fwidth(ray));
            float spread=.067+min(.24,pixel*pixel/12.);
            float altitude=ray.y-.42+.079*ray.x-.085*ray.z;
            float patch_light=exp(-altitude*altitude/spread)*sqrt(.067/spread);
            float fres=.026+.974*pow(1.-clamp(dot(n,VIEW),0.,1.),5.);
            float upper=smoothstep(-.26,.72,ray.y);
            float sky_weight=edge*min(.35,fres*(.42+1.74*upper));
            float spark=sky_strength*edge*gap*(.51*core+.078*halo);
            float film=sky_weight*(1.-spark);
            vec3 reflection=mix(scene,cool,.64*upper);
            color=film*reflection+spark*mix(vec3(.74,.85,1.),vec3(1.,.967,.864),core);
            alpha=film+spark;
            // Feather the upper lid's shadow into the iris. Keep the
            // dark pupil clear and the radial detail on the lower rim.
            float hood=ring*(1.-smoothstep(-.53,.34,q.y+.19*q.x*q.x));
            float shade=(1.-alpha)*.41*gain*hood;
            color+=shade*vec3(.032,.015,.008);
            alpha+=shade;
            strip=.074*patch_light*(.62+.38*canopy);
        }
        float amount=gain*(1.-alpha);
        color+=amount*(vec3(.64,.263,.071)*bounce+vec3(.82,.91,1.)*strip);
        alpha+=amount*(bounce+strip);
        // Average the sun disc over the reflected pixel footprint.
        vec3 delta=ray-normalize(savanna_sun);
        vec3 dx=dFdx(ray),dy=dFdy(ray);
        float size=.0016+(dot(dx,dx)+dot(dy,dy))/12.;
        float distance2=dot(delta,delta);
        float glint=gain*min(1.,.0019/size*exp(-distance2/size)+.12*exp(-distance2*29.));
        color=mix(color,vec3(1.,.972,.88),glint);
        alpha=mix(alpha,1.,glint);
    }
    ALPHA=alpha;
    ALBEDO=color/max(alpha,.0001);
}
