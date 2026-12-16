shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, diffuse_burley;
uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cells : filter_linear_mipmap, repeat_enable;
uniform float strength = 1.;
varying vec3 rest;

void vertex(){
    rest=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
}

void fragment(){
    // Project across both UV islands in bind space. The horizontal axis
    // turns around the outer shoulder before the chest chart begins.
    float h=rest.y-1.22;
    float x=rest.x-.978-.065*h;
    float z=abs(rest.z);
    float along=x-.39*(z-.70);
    float mask=smoothstep(.69,.99,rest.y)*(1.-smoothstep(1.51,1.80,rest.y))
              *smoothstep(.47,.68,z)*smoothstep(-.43,-.21,x)*(1.-smoothstep(.17,.395,x));
    vec2 grain=vec2(along+.06*h,h-.15*along)*vec2(2.48,3.18);
    grain.x+=.11*sin(h*6.1+along*3.);
    grain+=sign(rest.z)*vec2(.16,.31);
    vec2 a=dFdx(grain),b=dFdy(grain);
    vec2 wide=grain*.39+vec2(.07,.26);
    float fold=textureGrad(cells,wide,a*.39,b*.39).r;
    float row=h+.021*sign(rest.z)+.063*sin(6.1*along+2.8*h)+.041*(fold-.3);
    vec2 uv=vec2(max(557.,610.+137.*along+9.*sin(7.*row)),695.-156.*row)/vec2(1536.,1024.);
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    if(mask*strength<.001) discard;
    float fine=textureGrad(cells,grain,a,b).r;
    float relief=.34*(fine-.3)+.29*(fold-.3);
    vec3 pigment=textureGrad(skin,uv,dx,dy).rgb;
    ALBEDO=pigment*COLOR.rgb*(1.+relief);
    ROUGHNESS=.86;
    SPECULAR=.21;
    ALPHA=mask*.77*strength;
}
