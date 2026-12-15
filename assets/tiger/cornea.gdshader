shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform vec2 atlas_size;
uniform vec2 iris;
uniform float radius;
uniform sampler2D habitat : source_color, filter_linear_mipmap, repeat_disable;
uniform bool forest;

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
    float sky=smoothstep(-.05,.32,ray.y);
    float grazing=pow(1.-clamp(dot(n,VIEW),0.,1.),4.);
    vec3 cool=vec3(.69,.84,1.);
    // Keep the background silhouettes in the lower portion of the reflection.
    float luminance=dot(scene,vec3(.2126,.7152,.0722));
    vec3 light=mix(scene, cool, sky*(forest?.26:.58));
    light*=mix(.42,1.18,smoothstep(.06,.61,luminance));
    float window=smoothstep(-.18,.32,ray.y)*(1.-smoothstep(.67,.97,ray.y));
    float edge=1.-smoothstep(.80,1.15,r);
    ALBEDO=light;
    ALPHA=edge*(.018+window*(forest?.26:.197)+.22*grazing);
}
