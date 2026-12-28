shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled;
uniform sampler2D section_map : filter_linear, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 to_sun;
uniform float strength = 1.;

void fragment(){
    vec2 p=UV*vec2(1536.,1024.);
    vec2 dx=dFdx(UV),dy=dFdy(UV);
    bool left=p.x>=1007. && p.x<=1198.;
    bool right=p.x>=1355. && p.x<=1535.;
    if((!left && !right) || p.y<127. || p.y>490.) discard;
    vec3 row=textureLod(section_map,vec2(.5,(p.y-145.5)/332.),0.).rgb;
    float u=left ? 1185.-p.x : p.x-1366.;
    float span=clamp((u-row.r*160.)/max(1.,(row.g-row.r)*160.),0.,1.);
    // The two sides meet at the rim. Keep the thick attachment opaque.
    float depth=row.b*.12*sqrt(max(0.,4.*span*(1.-span)))*(1.35-.89*span);
    float thin=exp(-33.*depth)*smoothstep(.22,.74,span);
    vec3 normal=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
    float back=smoothstep(-.06,.86,-dot(normal,to_sun));
    vec3 pigment=textureGrad(skin,UV,dx,dy).rgb;
    float grain=dot(pigment,vec3(.299,.587,.114));
    float energy=clamp(strength*thin*back*(.40+1.3*grain),0.,.84);
    ALBEDO=vec3(.36,.115,.054)*energy;
    ALPHA=1.;
}
