shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, diffuse_burley;
uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cells : filter_linear_mipmap, repeat_enable;
uniform float strength = 1.;
uniform float trunk_gain = 1.;
uniform float cheek_gain = 1.;
uniform float ear_grain = 1.;
uniform float ridge_gain = 1.;
uniform float shin_gain = 1.;
uniform float hip_gain = 1.;
varying vec3 rest;

void vertex(){
    rest=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
}

vec4 shin_hide(vec3 pos, vec3 normal, vec2 uv, vec3 tint, out vec3 slope){
    // Blend the front and side projections around each hind leg.
    // Both use the bind pose so a planted foot keeps the same creases.
    float h=rest.y;
    float x=rest.x+1.30-.12*smoothstep(.72,1.21,h)-.093*(1.-smoothstep(.19,.62,h));
    float z=abs(rest.z)-.50;
    float side=sign(rest.z);
    float face=smoothstep(.23,.93,abs(x)/max(.06,length(vec2(x,z))));
    float mask=smoothstep(.21,.425,h)*(1.-smoothstep(.958,1.316,h))
          *smoothstep(.075,.20,abs(rest.z));
    vec2 a=vec2(x+.023*sin(9.*h),h+.056*sin(7.*x+3.*h))+side*vec2(.14,.22);
    vec2 b=vec2(z+.045*sin(6.*h),h+.039*sin(8.*z+2.*h))+side*vec2(.25,.17);
    float wide=mix(texture(cells,a*1.31).r,texture(cells,b*1.31).r,face);
    float fine=mix(texture(cells,a*vec2(3.1,3.9)).r,texture(cells,b*vec2(3.1,3.9)).r,face);
    vec2 detail=vec2(607.+92.*mix(x,z,face)+5.*sin(11.*h),768.-112.*h+7.*sin(7.*x+5.*z));
    vec3 hide=texture(skin,detail/vec2(1536.,1024.)).rgb;
    vec3 local=textureLod(skin,uv,2.7).rgb;
    float wave=h+.038*sin(6.*x+3.*z+1.7*h)+.018*sin(12.*z+4.*x)+.024*(wide-.30);
    float phase=wave*116.+1.8*sin(14.*wave+4.*x);
    float fold=pow(.5+.5*cos(phase),5.)*(1.-smoothstep(.4,2.2,fwidth(phase)));
    fold*=.34+.66*smoothstep(.22,.51,wide);
    float height=-.0024*fold+.0019*(fine-.30)+.0026*(wide-.30);
    vec3 dx=dFdx(pos),dy=dFdy(pos);
    vec3 bx=cross(dy,normal),by=cross(normal,dx);
    float det=dot(dx,bx);
    slope=(bx*dFdx(height)+by*dFdy(height))*sign(det)/max(.00000001,abs(det));
    float alpha=mask*shin_gain*(.73+.21*face);
    vec3 dye=mix(local,hide*1.14,.58)*tint*(1.04+.39*(fine-.30)+.31*(wide-.30)-.136*fold);
    return vec4(dye,alpha);
}

// A curved trunk with tapering side branches, measured in metres
// on the unfolded ear. Filter the ridges as they become subpixel.
float tributary(vec2 q,float angle,float bend,float reach,float seed){
    float x=q.x;
    float y=q.y-angle*x-bend*x*x-.012*sin(13.*x+seed)-.004*sin(42.*x+seed);
    float w=clamp(1.-x/reach,0.,1.);
    float width=.003+.009*w;
    float fork=x-.24-.08*sin(seed);
    float branch=y-fork*(.31+.27*fork)-.006*sin(26.*fork);
    float twig=y+.43*(fork-.26)+.009*sin(17.*(fork-.26));
    float blur=max(.001,fwidth(y)*.52);
    float arch=1.-smoothstep(0.,width+blur,abs(y));
    float limbs=max((1.-smoothstep(0.,width*.66+blur,abs(branch)))*smoothstep(.0,.08,fork),
                     (1.-smoothstep(0.,width*.51+blur,abs(twig)))*smoothstep(.26,.31,fork));
    return max(arch,.68*limbs)*smoothstep(.0,.26,w)*width/(width+blur);
}

void fragment(){
    vec2 chart=UV*vec2(1536.,1024.);
    bool cheek=(chart.x>715. && chart.x<1114. && chart.y>600.)
            || (chart.x>244. && chart.x<521. && chart.y>665.);
    bool ear=((chart.x>=1007. && chart.x<=1198.) || (chart.x>=1355. && chart.x<=1535.))
          && chart.y>=127. && chart.y<=490.;
    if(ear){
        float side=sign(rest.z);
        float outward=.79*(1.56-rest.x)+.61*(abs(rest.z)-.465);
        vec2 q=vec2(outward,rest.y-2.58);
        vec2 warp=q+side*vec2(.081,.047);
        float broad=texture(cells,warp*1.37).r;
        vec2 crack=warp+vec2(.012*sin(12.*q.y),.013*sin(9.*q.x+3.*q.y));
        crack+=vec2(.007,-.009)*(broad-.30);
        float fine=texture(cells,crack*4.31).r;
        float grit=texture(cells,crack*8.05+vec2(.17,.73)).r;
        q.y+=.014*(broad-.3)+side*.026*sin(6.*q.x);
        float branch=max(tributary(q-vec2(.0,.032),.35,-.095,1.36,side),
                         tributary(q+vec2(.0,.055),-.24,.12,1.45,side+2.));
        branch=max(branch,tributary(q+vec2(.0,.116),-.72,.29,1.07,side-1.));
        float height=.0014*(fine-.30)+.0022*(broad-.30)+.00051*(grit-.3)+.00235*branch;
        vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);
        vec3 bx=cross(dy,NORMAL),by=cross(NORMAL,dx);
        float det=dot(dx,bx);
        vec3 slope=(bx*dFdx(height)+by*dFdy(height))*sign(det)/max(.00000001,abs(det));
        vec3 pigment=texture(skin,UV).rgb*COLOR.rgb;
        float mask=smoothstep(.035,.27,outward)*ear_grain;
        if(mask<.001) discard;
        NORMAL=normalize(NORMAL-.86*slope/max(1.,length(slope)*1.4));
        ALBEDO=pigment*(1.+.32*(fine-.30)+.21*(broad-.30)+.19*(grit-.3))
               *mix(vec3(1.),vec3(.79,.69,.66),branch);
        SPECULAR=.18;
        ROUGHNESS=.88;
        ALPHA=.68*mask;
    }else if(cheek && rest.x>1.43 && rest.y>2.008 && rest.y<2.71){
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
    }else if(rest.x<-.7 || (rest.y>2.28 && rest.x<1.03 && abs(rest.z)<.52)){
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
        float alpha=mask*.91*hip_gain;
        vec3 result=color*COLOR.rgb*(1.+.23*(fine-.30)+.15*(wide-.30));
        if(rest.y<1.316 && rest.x>-1.78 && z>.075){
            vec3 slope;
            vec4 shin=shin_hide(VERTEX,NORMAL,UV,COLOR.rgb,slope);
            float total=shin.a+(1.-shin.a)*alpha;
            if(total<.001) discard;
            float blend=shin.a/total;
            NORMAL=normalize(NORMAL-.57*blend*slope);
            ALBEDO=mix(result,shin.rgb,blend);
            ROUGHNESS=.87;
            SPECULAR=.18;
            ALPHA=total;
        }else if(rest.y<=2.28 || z>=.52){
            if(alpha<.001) discard;
            ALBEDO=result;
            ROUGHNESS=.86;
            SPECULAR=.21;
            ALPHA=alpha;
        }else{
            // Follow the back over the haunch. The two sides meet on the
            // spine, so keep the transverse coordinate signed throughout.
            float a=rest.x;
            float lateral=rest.z;
            float rear=1.-smoothstep(-1.84,-1.03,a);
            float s=a+rear*.79*(rest.y-3.05);
            vec2 q=vec2(s+.042*sin(6.*lateral+1.5*s),lateral+.045*sin(4.*s+2.*lateral));
            float ridge=smoothstep(2.28,2.535,rest.y)*(1.-smoothstep(.78,1.03,a))
                      *(1.-smoothstep(.18,.52,abs(z)));
            vec2 projected=q*vec2(2.7,3.11);
            float rough=texture(cells,projected*.43).r;
            float grain=texture(cells,projected).r;
            vec2 lookup=vec2(179.+46.*q.x+8.*q.y,176.+83.*q.y+6.*sin(3.*q.x));
            vec3 hide=texture(skin,lookup/vec2(768.,512.)).rgb;
            // A finer patch breaks up long parallel flank folds.
            vec2 detail=vec2(602.+68.*q.y+4.*sin(5.*q.x),656.-42.*q.x);
            vec3 secondary=texture(skin,detail/vec2(1536.,1024.)).rgb;
            hide=mix(hide,secondary,.53+.22*(rough-.30));
            float height=.0017*(grain-.30)+.0024*(rough-.30);
            vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);
            vec3 bx=cross(dy,NORMAL),by=cross(NORMAL,dx);
            float det=dot(dx,bx);
            vec3 slope=(bx*dFdx(height)+by*dFdy(height))*sign(det)/max(.00000001,abs(det));
            float coat=.93*ridge*ridge_gain;
            float total=coat+(1.-coat)*alpha;
            if(total<.001) discard;
            float weight=coat/total;
            NORMAL=normalize(NORMAL-slope*.52*weight);
            vec3 pigment=hide*COLOR.rgb*(1.31+.35*(grain-.30)+.28*(rough-.30));
            ALBEDO=mix(result,pigment,weight);
            ROUGHNESS=mix(.86,.88,weight);
            SPECULAR=mix(.21,.18,weight);
            ALPHA=total;
        }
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
