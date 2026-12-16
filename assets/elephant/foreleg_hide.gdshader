shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, diffuse_burley;
uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cells : filter_linear_mipmap, repeat_enable;
uniform float strength = 1.;
uniform float trunk_gain = 1.;
uniform float cheek_gain = 1.;
uniform float hip_gain = 1.;
varying vec3 rest;

void vertex(){
    rest=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
}

void fragment(){
    vec2 chart=UV*vec2(1536.,1024.);
    bool cheek=(chart.x>715. && chart.x<1114. && chart.y>600.)
            || (chart.x>244. && chart.x<521. && chart.y>665.);
    if(cheek && rest.x>1.43 && rest.y>2.008 && rest.y<2.71){
        // Carry the same folds from below the orbit across the head
        // and trunk charts. The lateral coordinate turns around the jaw.
        float z=abs(rest.z);
        float x=rest.x-1.883;
        float h=rest.y-2.556;
        float u=.86*x-.51*(z-.562);
        float v=h+.24*(z-.562);
        float radius=length(vec2(.93*u,v));
        float mask=smoothstep(.105,.196,radius)*smoothstep(.16,.337,z)
                  *smoothstep(-.316,-.078,x)*(1.-smoothstep(.31,.475,x))
                  *smoothstep(-.548,-.422,h)*(1.-smoothstep(-.22,.024,h));
        vec2 plane=vec2(u,v)+sign(rest.z)*vec2(.027,.052);
        float broad=texture(cells,plane*1.48).r;
        vec2 grid=plane+vec2(.008*sin(17.*v),.014*sin(12.*u+2.*v));
        float fine=texture(cells,grid*4.6).r;
        float row=v+.089*sin(5.*u+1.7*v)+.029*(broad-.30);
        vec2 lookup=vec2(620.+143.*u+8.*sin(9.*row),625.-179.*row);
        vec3 pigment=texture(skin,lookup/vec2(1536.,1024.)).rgb;
        float arc=radius+.024*sin(11.*u+4.*v)+.013*(broad-.30)+.006*(fine-.3);
        float phase=arc*127.+2.1*sin(14.*u+5.*v)+.59*sin(31.*u-22.*v);
        float detail=1.-smoothstep(.35,2.5,fwidth(phase));
        float line=pow(max(.0,.5+.5*cos(phase)),6.);
        float depth=.34*(fine-.30)+.27*(broad-.30)-.115*line*detail;
        vec3 local=textureLod(skin,UV,2.4).rgb;
        if(mask*cheek_gain<.001) discard;
        ALBEDO=mix(pigment*1.18,local,.38)*COLOR.rgb*(1.06+depth);
        ROUGHNESS=.86;
        SPECULAR=.20;
        ALPHA=mask*.80*cheek_gain;
    }else if(rest.x>2.02){
        // Both shaft charts meet at y=1.65. Sample one continuous strip
        // of folded hide on a curved surface fixed to the bind pose.
        vec2 atlas=UV*vec2(1536.,1024.);
        bool shaft=atlas.x>1370. && atlas.y>590. && atlas.y<810.;
        bool root=atlas.x>244. && atlas.x<521. && atlas.y>805.;
        if(!shaft && !root) discard;
        float h=rest.y-1.65;
        float axis=2.339-.17*max(h,0.)+.047*min(h,0.);
        float angle=atan(rest.z,rest.x-axis);
        float mask=smoothstep(-.43,-.094,h)*(1.-smoothstep(.092,.358,h))
                  *(1.-smoothstep(1.42,2.78,abs(angle)));
        float row=h+.009*sin(angle*3.1+h*9.)+.004*sin(6.*angle-15.*h);
        vec2 patch_uv=vec2(383.+40.*angle+4.*sin(11.*row+angle),907.-186.*row);
        vec2 grain=vec2(.61*angle+.12*sin(9.*row),3.65*row);
        vec3 color=texture(skin,patch_uv/vec2(1536.,1024.)).rgb;
        float relief=texture(cells,grain).r;
        if(trunk_gain*mask<.001) discard;
        ALBEDO=color*COLOR.rgb*(1.+.36*(relief-.30));
        ROUGHNESS=.85;
        SPECULAR=.19;
        ALPHA=trunk_gain*mask*.84;
    }else if(rest.x<-.7){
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
