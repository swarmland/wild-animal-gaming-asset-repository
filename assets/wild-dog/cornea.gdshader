shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform vec2 atlas_size;
uniform vec2 iris;
uniform float radius;
uniform sampler2D habitat : source_color, filter_linear_mipmap, repeat_disable;
uniform bool forest;
uniform float cornea_rolloff : hint_range(0.,1.) = 1.;
uniform float plains_iris : hint_range(0.,1.) = 1.;
uniform vec3 plains_sun = vec3(0.);
uniform float plains_strength : hint_range(0.,1.) = 1.;
uniform float iris_light : hint_range(0.,1.) = 1.;
uniform float clearing : hint_range(0.,1.) = 1.;
uniform float sky_strength : hint_range(0.,1.) = 1.;

uniform float nose_sheen = 1.;

// Cell centers in the nose atlas stay attached through each sniff.
vec2 pore_center(vec2 cell){
    vec3 h=fract(cell.xyx*vec3(.1031,.103,.0973));
    h+=dot(h,h.yzx+33.33);
    return .16+.68*fract((h.xx+h.yz)*h.zy);
}
vec3 pebble(vec2 uv){
    vec2 tile=floor(uv);
    vec2 f=fract(uv);
    vec2 offset=vec2(0.);
    float nearest=4.;
    float second=4.;
    for(int j=-1;j<=1;j++){
        for(int i=-1;i<=1;i++){
            vec2 grid=vec2(float(i),float(j));
            vec2 v=f-grid-pore_center(tile+grid);
            float d=dot(v,v);
            if(d<nearest){
                second=nearest;
                nearest=d;
                offset=v;
            }else{
                second=min(second,d);
            }
        }
    }
    return vec3(offset,smoothstep(.014,.17,second-nearest));
}

void fragment() {
    vec2 nose=UV*atlas_size-vec2(768.,1296.);
    if(nose_sheen>0. && dot(plains_sun,plains_sun)>.5 && abs(nose.x)<110. && abs(nose.y)<106.){
        float x=abs(nose.x);
        float y=nose.y;
        float outer=length(vec2(x/93.,(y-6.)/99.));
        float mask=1.-smoothstep(.83,1.,outer);
        // Keep the nostril wells, lateral creases and lower groove dark.
        float wing=smoothstep(52.,99.,x);
        float hole=length(vec2((x-54.)/34.,(y+1.-6.*wing)/26.));
        mask*=smoothstep(.97,1.21,hole);
        mask*=1.-wing*(1.-smoothstep(4.,11.,abs(y-5.)));
        mask*=mix(smoothstep(2.,9.,x),1.,smoothstep(-21.,9.,y));
        mask*=smoothstep(-77.,-51.,y+.38*x);
        vec2 grid=nose*vec2(.245,.224);
        float pixel=length(fwidth(grid));
        float detail=1.-smoothstep(.23,1.08,pixel);
        vec3 bump=pebble(grid);
        vec3 n=normalize(NORMAL+detail*.39*(TANGENT*bump.x+BINORMAL*bump.y));
        vec3 ray=normalize(mat3(INV_VIEW_MATRIX)*reflect(-normalize(VIEW),n));
        float sky=smoothstep(-.11,.63,ray.y);
        float grazing=pow(1.-clamp(dot(n,VIEW),0.,1.),3.);
        float spot=1.-max(0.,dot(ray,normalize(plains_sun)));
        float spread=.014+.035*(1.-detail);
        float glint=exp(-spot/spread)*.014/spread;
        float grain=mix(.71,bump.z,detail);
        // A broad opening in the same sky that the eyes reflect.
        vec3 patch_ray=ray-normalize(vec3(.84,.45,.32));
        float patch_width=.041+.055*(1.-detail);
        float sky_patch=.041/patch_width*exp(-dot(patch_ray,patch_ray)/patch_width);
        float gloss=(.067+.13*grazing)*sky+.43*glint+.27*sky_patch;
        float shadow=.14*(1.-grain)*detail;
        float wet=gloss*(.15+.85*grain);
        ALBEDO=mix(vec3(.005,.003,.003),mix(vec3(.61,.77,.99),vec3(1.,.92,.78),glint),wet/max(.0001,wet+shadow));
        ALPHA=nose_sheen*mask*(wet+shadow);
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
    float roll=dot(plains_sun,plains_sun)>.5 ? cornea_rolloff : 0.;
    if(roll>0.){
        // Integrate the horizon across the reflected pixel footprint.
        // Keep the direct sun separate so it stays compact.
        float softness=.034+min(.065,.16*length(fwidth(ray)));
        vec2 uv=vec2(u,v);
        vec2 step_uv=vec2(0.,softness);
        vec3 surround=.25*(textureLod(habitat,uv-step_uv,3.).rgb+
                           textureLod(habitat,uv+step_uv,3.).rgb+
                           textureLod(habitat,uv-step_uv*2.,3.).rgb+
                           textureLod(habitat,uv+step_uv*2.,3.).rgb);
        scene=mix(scene,surround,.73*roll);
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
    // Reduce the broad veil at normal incidence. The exposed upper
    // arc catches sky light while the lower cornea reflects darker soil.
    float exposed=smoothstep(-.15,.67,ray.y);
    float fresnel=.024+.976*pow(1.-clamp(dot(n,VIEW),0.,1.),5.);
    float reflected=edge*(.47+1.7*exposed)*fresnel;
    opacity=mix(opacity,min(.38,reflected),roll);
    sky_light=mix(sky_light,gap*(.48*core+.12*halo+.037*rim*canopy),roll);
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
        // Approximate light returning through the lower iris. Keep the
        // center clear so only the reflected sky reaches the dark pupil.
        float annulus=smoothstep(.39,.49,r)*(1.-smoothstep(.68,.94,r));
        float bounce=annulus*smoothstep(-.23,.58,q.y)*.36;
        float transmission=iris_light*edge*(1.-alpha);
        color+=transmission*(vec3(.91,.59,.18)*bounce+cool*reflection);
        alpha+=transmission*(bounce+reflection);
    }
    if (dot(plains_sun,plains_sun)>.5) {
        // The iris pattern follows the atlas during eye motion. The pupil
        // extends to radius .51. Taper the fine spokes as they get small.
        float theta=atan(q.y,q.x+.00001);
        float detail=1.-smoothstep(.008,.057,length(fwidth(q)));
        float fiber_angle=theta+.019*sin(theta*8.+4.*r)+.007*sin(17.*theta-6.*r);
        float fleck=.5+.23*sin(31.*fiber_angle+5.*r)+.17*sin(67.*fiber_angle-4.*r)
                    +.10*sin(113.*fiber_angle+7.*r);
        // Stagger the light and dark portions at different radii. Keep
        // the fine grain of the original iris visible.
        float breakup=sin(21.*theta+42.*r+sin(33.*theta-11.*r));
        float speck=sin(163.*fiber_angle+17.*r+1.3*breakup);
        float grain=mix(.5,fleck,.47+.26*breakup)+.082*speck;
        float fiber=mix(.5,grain,detail);
        float ring=smoothstep(.48,.57,r)*(1.-smoothstep(.77,.97,r));
        float collar=.62+.11*(fiber-.5)+.017*sin(theta*11.);
        float rust=exp(-pow(abs(r-collar)/.065,2.));
        float low=smoothstep(-.34,.55,q.y);
        vec3 iris_color=mix(vec3(.055,.024,.012),vec3(.45,.226,.088),fiber*fiber);
        iris_color*=.64+.74*low+.32*rust;
        float gain=plains_iris*plains_strength*sky_strength*edge;
        float veil=gain*(1.-alpha)*(.39*ring+.27*smoothstep(.76,.94,r));
        // Occlude the upper iris under the lid. Shade the pigment
        // behind the wet surface without dimming the sky reflection.
        float lid_shadow=roll*gain*(1.-alpha)*.49*ring*(1.-smoothstep(-.58,.17,q.y-.22*q.x*q.x));
        alpha+=lid_shadow;
        veil*=1.-lid_shadow;
        color+=veil*iris_color*ring;
        alpha+=veil;
        // Break up the long horizon reflection with a brighter sky patch.
        // The patch stays in world space while the eye swivels underneath.
        vec3 opening_dir=normalize(vec3(.84,.45,.32));
        vec3 patch_delta=ray-opening_dir;
        vec3 sx=dFdx(ray),sy=dFdy(ray);
        float patch_area=.006+(dot(sx,sx)+dot(sy,sy))/12.;
        float spark=.006/patch_area*exp(-dot(patch_delta,patch_delta)/patch_area);
        float glimmer=gain*.77*spark;
        color=mix(color,vec3(.91,.963,1.),glimmer);
        alpha=mix(alpha,1.,glimmer);
        // Reflected sun direction and a warm strip just above the horizon.
        // Widen a subpixel sun disc while conserving its integrated light.
        vec3 delta=ray-normalize(plains_sun);
        float variance=.0011;
        vec3 dx=dFdx(ray), dy=dFdy(ray);
        float area=variance+(dot(dx,dx)+dot(dy,dy))/12.;
        float distance2=dot(delta,delta);
        float sun_disc=exp(-distance2/area)*variance/area;
        float flare=exp(-distance2*19.);
        float band=exp(-pow(abs(ray.y-.17)/.105,2.));
        float gold=.13*band*(.45+.55*canopy);
        gold=mix(gold,.023*exp(-3.4*distance2)*smoothstep(-.19,.4,ray.y),roll);
        float sun=min(1.,1.35*sun_disc+.105*flare);
        float amount=edge*plains_strength*sky_strength;
        float haze=amount*(1.-alpha)*gold;
        color+=haze*vec3(1.,.72,.44);
        alpha+=haze;
        // Let the small direct highlight cover the broader sky reflection.
        color=mix(color,vec3(1.,.987,.93),amount*sun);
        alpha=mix(alpha,1.,amount*sun);
    }
    ALPHA=alpha;
    ALBEDO=color/max(alpha,.0001);
    }
}
