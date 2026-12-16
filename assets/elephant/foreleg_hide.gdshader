shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, diffuse_burley;
uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cells : filter_linear_mipmap, repeat_enable;
uniform float strength = 1.;
uniform float hip_gain = 1.;
varying vec3 rest;

void vertex(){
    rest=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
}

void fragment(){
    if(rest.x<-.7){
        // Follow the round of the rump across the two vertical atlas cuts.
        // Side-specific offsets keep the fine creases from mirroring.
        float z=abs(rest.z);
        float h=rest.y-1.82;
        float side=sign(rest.z);
        float x=rest.x+1.68;
        float arc=.80*x+.65*(z-.635);
        float mask=smoothstep(.26,.48,z)*smoothstep(-.40,-.16,x)
                  *(1.-smoothstep(.20,.58,x))*smoothstep(1.03,1.49,rest.y)
                  *(1.-smoothstep(2.20,2.48,rest.y));
        vec2 grid=vec2(arc-.09*h,h+.12*arc)*vec2(2.86,3.26)+side*vec2(.21,.33);
        float wide=texture(cells,grid*.39).r;
        float fine=texture(cells,grid).r;
        float row=h+.056*sin(5.*arc+2.4*h)+.006*(wide-.30)+side*.034;
        vec2 uv=vec2(89.+73.*arc+8.*h+3.*sin(6.*row),204.-83.*row)/vec2(768.,512.);
        vec3 color=texture(skin,uv).rgb;
        if(mask*hip_gain<.001) discard;
        ALBEDO=color*COLOR.rgb*(1.+.23*(fine-.30)+.15*(wide-.30));
        ROUGHNESS=.86;
        SPECULAR=.21;
        ALPHA=mask*.91*hip_gain;
    }else{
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
}
