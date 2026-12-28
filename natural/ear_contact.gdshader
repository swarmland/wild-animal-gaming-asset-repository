shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled;

uniform sampler2D cells : repeat_enable, filter_linear_mipmap;
uniform vec3 to_sun;
uniform vec3 skull;
uniform vec3 socket_a;
uniform vec3 socket_b;
uniform vec3 bend;
uniform vec3 upper;
uniform vec3 middle;
uniform vec3 lower;
uniform float luster_gain = 1.;
uniform float wear_gain = 1.;
uniform float ivory_gain = 1.;
uniform vec3 near_ear;
uniform vec3 far_ear;
uniform vec3 near_top;
uniform vec3 far_top;
uniform vec3 near_blade;
uniform vec3 far_blade;
uniform float blade_gain = 1.;
uniform float contact_gain = 1.;
uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform float nail_bed_gain = 1.;
uniform float foot_gain = 0.;
uniform float socket_gain = 1.;
uniform float rim_gain = 1.;
uniform mat3 head_axes;
uniform sampler2D hide_map : source_color, filter_linear_mipmap, repeat_disable;
varying vec3 rest;

void vertex(){
    rest=vec3(0.,2.,0.);
    if(foot_gain>0.){
        rest=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
    }
}

// Invert the nail loft in bind space. The nail and the adjacent skin
// occupy separate texture charts but share this curved coordinate system.
vec2 nail_arch(vec3 point){
    bool fore=point.x>0.;
    float origin=(fore ? .97 : -1.21)+.046-.105*point.y;
    float angle=atan((abs(point.z)-.5)/.95,point.x-origin);
    float theta=fore ? (abs(angle)<.615 ? .31 : .92) : (abs(angle)<.37 ? 0. : .74);
    theta*=angle<0. ? -1. : 1.;
    float outer=abs(theta);
    float lateral=(angle-theta)/(.252-.026*outer);
    float y=point.y-.080+.0035*outer;
    float b=(y-.003*lateral*sin(3.*theta))/(.049-.0035*outer);
    float a=(lateral-.045*b*theta)/max(.72,1.-.09*b);
    b=(y-.003*a*sin(3.*theta))/(.049-.0035*outer);
    return vec2(a,b);
}

// A short moving capsule approximates the part of the ear facing the cheek.
float cup(vec3 p, vec3 center, vec3 top){
    vec3 delta=p-center;
    vec3 axis=top-center;
    delta-=axis*clamp(dot(delta,axis)/max(.0001,dot(axis,axis)),0.,1.);
    return length(delta);
}

// Approximate the solid angle of the nearby trunk. The far side of
// the ivory faces away from the trunk and receives almost no shading.
float occlusion(vec3 p,vec3 n,vec3 a,vec3 b,float ra,float rb){
    vec3 axis=b-a;
    float t=clamp(dot(p-a,axis)/max(.0001,dot(axis,axis)),0.,1.);
    vec3 ray=a+t*axis-p;
    float d=max(.001,length(ray));
    float ratio=min(1.,mix(ra,rb,t)/d);
    float facing=smoothstep(-.48,.86,dot(n,ray)/d);
    return ratio*ratio*(.08+.92*facing);
}

// Project the moving shaft onto the plane normal to the sun. A segment
// behind the ivory cannot block the direct reflection on that surface.
float trunk_cover(vec3 p,vec3 a,vec3 b,float ra,float rb){
    vec3 offset=a-p;
    vec3 segment=b-a;
    vec3 axis=segment-to_sun*dot(segment,to_sun);
    float t=clamp(-dot(offset,axis)/max(.00001,dot(axis,axis)),0.,1.);
    vec3 ray=offset+t*segment;
    float depth=dot(ray,to_sun);
    float radius=mix(ra,rb,t);
    float spread=.022+.10*max(depth,0.);
    float distance_to_axis=length(ray-depth*to_sun);
    return smoothstep(.0,.11,depth)*(1.-smoothstep(radius-spread,radius+spread,distance_to_axis));
}

void fragment(){
    vec3 p=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    vec2 uv=UV*vec2(1536.,1024.);
    bool ear=((uv.x>=1007. && uv.x<=1198.) || (uv.x>=1355. && uv.x<=1535.))
        && uv.y>=127. && uv.y<=490.;
    float shade;
    if(ear){
        vec3 ray=skull-p;
        float d=length(ray);
        vec3 normal=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        float facing=smoothstep(-.52,.66,dot(normal,ray/max(.01,d)));
        shade=(.15+.24*facing)*(1.-smoothstep(.57,1.10,d));
    }else{
        float dist=min(cup(p,near_ear,near_top),cup(p,far_ear,far_top));
        shade=.32*(1.-smoothstep(.11,.55,dist));
        // Integrate a broad patch of shade between the root and the
        // moving outer blade. Suppress it on surfaces facing away.
        vec3 blade=p.z>0. ? near_blade : far_blade;
        vec3 root=p.z>0. ? near_ear : far_ear;
        vec3 span=blade-root;
        float t=clamp(dot(p-root,span)/max(.001,dot(span,span)),0.,1.);
        vec3 toward=root+t*span-p;
        float gap=length(toward);
        vec3 normal=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        float facing=smoothstep(-.25,.68,dot(normal,toward)/max(.001,gap));
        float cover=(1.-smoothstep(.13,.89,gap))*facing;
        shade+=(1.-shade)*blade_gain*.29*cover;
    }
    if(uv.x>260. && uv.x<630. && uv.y>12. && uv.y<116.){
        vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        float blocked=occlusion(p,n,bend,upper,.213,.169);
        blocked=max(blocked,occlusion(p,n,upper,middle,.169,.141));
        blocked=max(blocked,occlusion(p,n,middle,lower,.141,.124));
        float lip=exp(-abs(uv.x-350.)*.088);
        float socket=.30*lip+.14*exp(-abs(uv.x-350.)*.024);
        shade+=ivory_gain*(1.-shade)*(socket+.49*blocked*(1.-socket));
    }else if(!ear){
        float gap=min(distance(p,socket_a),distance(p,socket_b));
        shade+=ivory_gain*(1.-shade)*.31*(1.-smoothstep(.119,.243,gap));
    }
    // Keep the relief on the head and upper shaft charts. Taper it off
    // before reaching the eyes, tusks, ear roots and the lower trunk.
    float head=smoothstep(914.,1030.,uv.x)*(1.-smoothstep(1106.,1112.5,uv.x))
              *smoothstep(603.,670.,uv.y)*(1.-smoothstep(860.,952.,uv.y));
    float shaft=smoothstep(248.,278.,uv.x)*(1.-smoothstep(489.,518.,uv.x))
               *smoothstep(670.,676.,uv.y)*(1.-smoothstep(825.,960.,uv.y));
    vec2 coord=uv*vec2(8.,5.)/256.;
    vec2 dx=dFdx(coord),dy=dFdy(coord);
    float density=max(length(dx),length(dy))*256.;
    float weight=max(head,shaft)*(1.-smoothstep(3.,9.,density));
    // Two oblique projections avoid a line at the foot's UV cut.
    vec2 side=vec2(rest.x+.29*rest.z,rest.y+.14*rest.z)*3.25;
    vec2 front=vec2(rest.z-.26*rest.x,rest.y+.12*rest.x)*3.25;
    vec2 sx=dFdx(side),sy=dFdy(side),fx=dFdx(front),fy=dFdy(front);
    float foot=foot_gain*(1.-smoothstep(.49,.79,rest.y))
               *(1.-smoothstep(1.44,1.61,abs(rest.x)))*smoothstep(.09,.17,abs(rest.z));
    // A shared tangent plane runs across the outer lid and cheek.
    // Exclude the eye, lash atlas and the moving wet rim.
    vec3 eye_delta=vec3(rest.x-1.883,rest.y-2.556,abs(rest.z)-.562);
    vec2 mm=vec2(.866*eye_delta.x-.5*eye_delta.z,eye_delta.y)*1000.;
    float radial=length(mm*vec2(.92,1.06));
    float socket_weight=socket_gain*(1.-smoothstep(.126,.178,length(eye_delta)));
    bool lid=uv.x<232. && uv.y>=139. && uv.y<178.;
    if(uv.x<232. && uv.y<139.) socket_weight=0.;
    float corner=smoothstep(37.,51.,abs(mm.x-1.634));
    if(lid) socket_weight*=1.-smoothstep(151.,171.,uv.y)*(1.-rim_gain*corner);
    vec2 grain_uv=mm*.0081;
    vec2 gx=dFdx(grain_uv),gy=dFdy(grain_uv);
    float footprint=max(length(gx),length(gy))*256.;
    // Project both materials into the skull chart along the local
    // eye tangent. Do not use the moving rim as a projection surface.
    vec2 plane=mm+vec2(-1.634,0.);
    vec2 cheek_uv=vec2(1057.+.354*plane.x,791.-.213*plane.y-.112*plane.x)/vec2(1536.,1024.);
    vec2 cx=dFdx(cheek_uv),cy=dFdy(cheek_uv);
    // Both sides of the atlas cut share a meridian. Integer circumferential
    // repeats keep the fibers aligned while the head and camera turn.
    float around=(uv.y-14.)*.01;
    float along=(uv.x-350.)/268.;
    vec2 fiber=vec2(along*1.94,around*7.+.14*sin(along*7.3));
    vec2 worn=vec2(along*4.8,around*2.);
    vec2 fx1=dFdx(fiber),fy1=dFdy(fiber),wx=dFdx(worn),wy=dFdy(worn);
    vec2 stria=vec2(.62*along,13.*around+.09*sin(along*8.));
    vec2 sx1=dFdx(stria),sy1=dFdy(stria);
    if(wear_gain>0. && uv.x>260. && uv.x<630. && uv.y>12. && uv.y<116.){
        vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        float line=textureGrad(cells,fiber,fx1,fy1).r;
        float grain=textureGrad(cells,worn,wx,wy).r;
        float rough=textureGrad(cells,worn*3.,wx*3.,wy*3.).r;
        float edge=uv.x-350.+1.4*(grain-.3);
        float tooth=smoothstep(-1.4,2.4,edge);
        float base=1.-smoothstep(.0,.47,along);
        float polish=smoothstep(.63,.99,along);
        float stain=(.30+.7*base)*(1.-.65*polish);
        float light=smoothstep(-.64,.88,dot(n,to_sun));
        float sky=smoothstep(-.95,.95,n.y);
        vec3 tint=mix(vec3(.89,.816,.69),vec3(.73,.566,.39),.55*base);
        vec3 ivory=tint*(.68+.19*sky+.23*light);
        ivory*=1.+stain*(.31*(line-.30)+.175*(grain-.30));
        if(luster_gain>0.){
            float block=trunk_cover(p,bend,upper,.213,.169);
            block=max(block,trunk_cover(p,upper,middle,.169,.141));
            block=max(block,trunk_cover(p,middle,lower,.141,.124));
            vec3 eye=normalize(mat3(INV_VIEW_MATRIX)*VIEW);
            vec3 reflected=reflect(-eye,n);
            float gloss=smoothstep(.04,.83,along);
            // Fine lines run down the tusk and wrap exactly at the UV cut.
            float streak=textureGrad(cells,stria,sx1,sy1).r;
            float gleam=pow(max(.0,dot(reflected,to_sun)),mix(9.,34.,gloss));
            float sky_glow=smoothstep(.12,.92,reflected.y);
            float rim=pow(1.-clamp(dot(eye,n),0.,1.),3.);
            float sunlit=smoothstep(.0,.45,dot(n,to_sun))*(1.-block);
            float clear=(1.-shade)*smoothstep(.0,.24,along);
            float warmth=.34*(streak-.30)+.14*(rough-.30);
            vec3 patina=ivory*(.93+.10*sky+warmth*(1.-.62*gloss));
            patina*=1.-.28*block*light;
            patina+=vec3(1.,.87,.65)*gleam*sunlit*(.18+.26*gloss);
            patina+=vec3(.66,.81,1.)*sky_glow*(.12+.22*rim);
            ivory=mix(ivory,patina,clear*luster_gain);
        }
        float wrinkle=.18*(rough-.30)+.33*(grain-.30);
        vec3 hide=vec3(.395,.301,.231)*(.78+.38*light+wrinkle);
        float amount=mix(.52,.48+.22*(1.-sky),tooth)*wear_gain;
        float opacity=shade+(1.-shade)*amount;
        ALBEDO=mix(mix(hide,ivory,tooth),vec3(.009,.006,.005),shade/max(.001,opacity));
        ALPHA=opacity*contact_gain;
    }else if(socket_weight>.001){
        float grain=textureGrad(cells,grain_uv,gx,gy).r;
        float rough=textureGrad(cells,grain_uv*.38+vec2(.12,.43),gx*.38,gy*.38).r;
        float radius=radial+2.3*(rough-.28)+1.5*sin(.165*mm.x+.063*mm.y);
        float arc=radius*.78+.66*sin(.11*mm.y-.035*mm.x);
        float fold=sin(arc)+.41*sin(1.89*arc+.095*mm.x);
        float detail=1.-smoothstep(1.8,7.,footprint);
        float relief=detail*(.33*(grain-.28)+.042*fold)+.16*(rough-.28);
        float hollow=.16*(1.-smoothstep(55.,112.,radial));
        float dark=shade+socket_weight*(hollow+max(0.,-relief));
        float warm=socket_weight*(.065+max(0.,relief)*.56);
        ALBEDO=mix(vec3(.009,.005,.004),vec3(.39,.247,.165),warm/max(.001,dark+warm));
        ALPHA=min(.86,dark+warm)*contact_gain;
        float rim_distance=length(vec2(.947*plane.x,plane.y+.069*plane.x));
        float feather=smoothstep(31.,47.,rim_distance)*(1.-smoothstep(57.,79.,rim_distance));
        if(lid) feather*=1.-smoothstep(151.,166.,uv.y)*(1.-corner);
        float blend=rim_gain*socket_weight*feather;
        if(blend>.001){
            vec3 skin=textureGrad(hide_map,cheek_uv,cx,cy).rgb;
            vec3 axis=normalize(head_axes*vec3(.5,.045,sign(rest.z)*.866));
            float direct=max(0.,dot(axis,to_sun));
            float wrinkle=.94+.30*rough+.68*relief;
            vec3 shared=skin*(vec3(.51,.47,.45)+direct*vec3(.49,.38,.27))*wrinkle;
            float opacity=.72*blend*contact_gain;
            float total=ALPHA+(1.-ALPHA)*opacity;
            ALBEDO=mix(ALBEDO,shared,opacity/max(.001,total));
            ALPHA=total;
        }
    }else if(foot>.001){
        vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
        // Keep projection weights fixed even as a lifted foot rolls.
        float axis=rest.x>0. ? .94 : -1.29;
        axis+=.096*(1.-smoothstep(.08,.47,rest.y));
        float blend=smoothstep(.05,.206,abs(rest.x-axis));
        float a=textureGrad(cells,side,sx,sy).r;
        float b=textureGrad(cells,front,fx,fy).r;
        float value=mix(a,b,blend);
        bool nail=uv.x>1070. && uv.x<1270. && uv.y<95.;
        float ankle=smoothstep(.14,.39,rest.y);
        vec2 shift=vec2(.34,.19);
        float wide=mix(textureGrad(cells,side*.52+shift,sx*.52,sy*.52).r,
                       textureGrad(cells,front*.52+shift,fx*.52,fy*.52).r,blend);
        value=mix(value,wide,.39*ankle);
        float strength=nail ? .14 : 1.+1.35*ankle;
        float light=smoothstep(-.52,.71,dot(to_sun,n));
        float height=max(0.,p.y);
        float ground=exp(-height/.071);
        float dust=exp(-rest.y/.178)*(.17+.24*value);
        float dark=.46*ground+strength*max(0.,.32-value)*.44;
        float glint=strength*light*max(0.,value-.32)*.20;
        if(nail_bed_gain>0. && rest.y<.156 && rest.y>.012){
            vec2 arch=nail_arch(rest);
            float curve=pow(min(2.,abs(arch.x)),2.5)
                       +pow(min(2.,abs(arch.y)),arch.y>0. ? 2.56 : 3.51);
            float edge=sqrt(curve)+.08*(value-.4);
            float crown=smoothstep(-.85,.46,arch.y);
            float recess=nail ? smoothstep(.71,1.07,edge)
                              : 1.-smoothstep(.955,1.22,edge);
            // Preserve the worn lower edge. Soil collects around the crown.
            float bed=nail_bed_gain*recess*(.23+.77*crown);
            dark+=bed*(nail ? .157 : .185);
            dust+=bed*(.034+.075*value);
        }
        float amount=dark+dust+glint;
        ALBEDO=(vec3(.008,.004,.002)*dark+vec3(.23,.111,.046)*dust+vec3(.82,.70,.59)*glint)/max(.001,amount);
        ALPHA=min(.86,amount)*foot*contact_gain;
    }else if(weight>.001){
        vec3 sun=mat3(VIEW_MATRIX)*to_sun;
        float light=smoothstep(-.35,.65,dot(sun,NORMAL));
        vec2 step_uv=(sun.x*dx+sun.y*dy)/max(.8,density);
        float h=textureGrad(cells,coord,dx,dy).r;
        // Sample on both sides of the crease along the projected light.
        float rise=textureGrad(cells,coord+step_uv,dx,dy).r
                  -textureGrad(cells,coord-step_uv,dx,dy).r;
        vec2 fine=coord*1.73+vec2(.38,.14);
        float grit=textureGrad(cells,fine,dx*1.73,dy*1.73).r;
        float value=.24*rise+.32*(mix(h,grit,.38)-.26);
        shade+=weight*(.55+.45*light)*max(0.,-value);
        float glint=weight*light*max(0.,value)*.27;
        if(shade+glint<.001) discard;
        ALBEDO=mix(vec3(.009,.006,.005),vec3(.91,.76,.61),glint/(shade+glint));
        ALPHA=(shade+glint)*contact_gain;
    }else{
        if(shade<.001) discard;
        ALBEDO=vec3(.009,.006,.005);
        ALPHA=shade*contact_gain;
    }
}
