shader_type spatial;
render_mode cull_back, depth_draw_never, blend_mix, diffuse_burley, specular_schlick_ggx;
uniform sampler2D coat : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float layer;
uniform bool whisker_filter = true;
varying float filament;
uniform float length_m;
uniform bool ring_coat = true;
uniform bool rear_coat = true;
varying float haunch;
varying float ring_fur;
uniform bool tiger_ruff = false;
uniform bool face_coat = false;
uniform bool brow_coat = true;
uniform bool orbital_coat = true;
uniform bool forehead_coat = true;
float forehead_mask(vec2 px){
    float x=abs(px.x-768.);
    return smoothstep(1736.,1798.,px.y)*(1.-smoothstep(1920.,2001.,px.y))
        *(1.-smoothstep(191.,306.,x));
}
uniform bool whisker_pad_coat = true;

// The short hairs on each whisker pad turn down toward the mouth.
// Preserve the central groove, the lip and the triangular nose leather.
float pad_mask(vec2 p){
    float x=abs(p.x-768.);
    float y=p.y-1190.;
    float lip=8.+.12*x;
    float nose=smoothstep(64.,112.,x);
    float top=mix(64.+1.94*x,329.,nose);
    return smoothstep(5.,17.,x)*(1.-smoothstep(155.,254.,x))
        *smoothstep(lip,lip+28.,y)*(1.-smoothstep(top-21.,top,y));
}
varying float brow;
uniform bool bridge_coat = true;
uniform bool nasal_rim = true;
varying float bridge_fur;

// Stop above the nose leather. Narrow the strip between the eyelids.
float bridge_mask(vec2 p){
    float x=abs(p.x-768.);
    float w=1.-smoothstep(61.,147.,x);
    float socket=length(vec2((x-92.)/44.,(p.y-1687.-.31*(x-92.))/52.));
    float start=smoothstep(1434.,1492.,p.y);
    if(nasal_rim){
        // Follow the shallow central dip, then turn up over each nostril.
        // Reevaluate in the fragment stage between widely spaced LOD2 rings.
        float rim=1386.+19.*smoothstep(9.,36.,x)+10.*smoothstep(48.,69.,x);
        float rise=smoothstep(rim-1.,rim+7.,p.y);
        start=mix(start,rise,1.-smoothstep(61.,102.,x));
    }
    return w*smoothstep(.93,1.61,socket)*start
            *(1.-smoothstep(1816.,1952.,p.y));
}
uniform bool cat_ear = true;
varying float lining;
uniform bool ear_rim = true;
varying float velvet;
uniform sampler2D rest_points : filter_nearest, repeat_disable;
uniform bool flank_coat = false;
varying vec3 root;
varying float flank;
uniform bool scapular_coat = true;
uniform bool throat_flow = true;
varying float bib_flow;
uniform bool chest_coat = true;
uniform bool dorsal_filter = true;
uniform bool crest_filter = true;
varying float crest;
uniform bool neck_coat = true;
varying float collar;
uniform bool hip_wrap = true;
varying float chest;
uniform bool shin_coat = true;
varying float shin;
varying float paw;
varying float coverage;
varying float facial;

float face_mask(vec2 p){
    float temple=abs(p.x-768.);
    if(tiger_ruff){
        float socket=length((vec2(temple,p.y)-vec2(93.,1690.))/vec2(61.,91.));
        float shield=smoothstep(97.,211.,temple)*smoothstep(1.,1.52,socket);
        return shield*(1.-smoothstep(575.,694.,temple))*
            smoothstep(1085.,1260.,p.y)*(1.-smoothstep(1810.,1975.,p.y));
    }
    float cheek=smoothstep(1150.,1360.,p.y)*(1.-smoothstep(1930.,2016.,p.y));
    cheek*=1.-smoothstep(610.,712.,temple);
    float socket=length((vec2(temple,p.y)-vec2(144.,1640.))/vec2(77.,98.));
    float leather=max(smoothstep(138.,250.,temple),smoothstep(1465.,1550.,p.y));
    float bridge=smoothstep(58.,145.,length(p-vec2(768.,1600.)));
    return cheek*leather*bridge*smoothstep(1.,1.64,socket);
}

// Short guard hairs on the cheek around the lid. Keep the eye opening clear.
float brow_mask(vec2 p){
    vec2 q=vec2(abs(p.x-768.)-92.,p.y-1687.);
    q.y-=.31*q.x;
    float r=length(q/vec2(30.,33.));
    return smoothstep(.72,1.16,r)*(1.-smoothstep(1.95,3.6,r))*smoothstep(12.,44.,q.x+92.);
}

void vertex(){
    vec2 atlas=UV*2048.;
    float side=abs(atlas.x-1792.);
    coverage=step(1542.,atlas.x)*smoothstep(144.,225.,side)
        *smoothstep(54.,294.,atlas.y)*(1.-smoothstep(1630.,1920.,atlas.y));
    facial=(face_coat || tiger_ruff) ? face_mask(atlas) : 0.;
    coverage=max(coverage,facial);

    vec3 sweep=vec3(-1.,-.23,0.);
    float reach=1.-.48*facial;
    if(tiger_ruff && facial>0.){
        float ruff=smoothstep(190.,375.,abs(atlas.x-768.))*(1.-smoothstep(1550.,1790.,atlas.y));
        reach=mix(.48,1.38,ruff);
        float drop=mix(-.88,.15,smoothstep(1330.,1790.,atlas.y));
        sweep=(TANGENT*sign(atlas.x-768.)+BINORMAL*drop)*1.13;
    }else if(facial>0.){
        // Sweep along the unwrapped cheek, rotating with the skinned head.
        vec2 flow=normalize(vec2((atlas.x-768.)*.83,atlas.y-1600.+.01));
        sweep=(TANGENT*flow.x+BINORMAL*flow.y)*.78;
    }
    // Only the concave front of each pinna. Leave the rear spot untouched.
    lining=0.;
    if(tiger_ruff && cat_ear && abs(atlas.x-1384.)<69. && atlas.y<490.){
        float row=atlas.y-(atlas.y>250. ? 272. : 20.);
        float u=atlas.x-1384.;
        lining=(1.-smoothstep(48.,69.,abs(u)))*smoothstep(0.,24.,row)*(1.-smoothstep(123.,177.,row));
        sweep=mix(sweep,-TANGENT*1.15-BINORMAL*(.42-.005*row+.18*sin(.073*row)),lining);
        reach=mix(reach,.42,lining);
        coverage=max(coverage,lining);
    }
    velvet=0.;
    if(tiger_ruff && cat_ear && ear_rim && abs(atlas.x-1384.)<137. && atlas.y<490.){
        float row=atlas.y-(atlas.y>250. ? 272. : 20.);
        float u=abs(atlas.x-1384.);
        // Continue the short dark coat around the rolled edge. Keep
        // the white spot on the back clear of the inner ear lining.
        float edge=smoothstep(35.,65.,u)*(1.-smoothstep(78.,110.,u));
        // LOD2 jumps from row 22 to 77. Stop before the longer
        // triangles can carry cap hairs into the rear spot.
        float cap_end=textureSize(rest_points,0).y==15 ? 21. : 33.;
        velvet=max(edge,1.-smoothstep(7.,cap_end,row))*(1.-smoothstep(138.,203.,row));
        sweep=mix(sweep,-BINORMAL*.65+.16*TANGENT*sin(.083*row),velvet);
        reach=mix(reach,.17,velvet);
        coverage=max(coverage,velvet);
    }
    brow=0.;
    if(tiger_ruff && brow_coat){
        brow=brow_mask(atlas);
        float lift=smoothstep(1650.,1730.,atlas.y);
        vec3 direction=TANGENT*sign(atlas.x-768.)*(.53+.24*lift)+BINORMAL*mix(-.40,.32,lift);
        sweep=mix(sweep,direction,brow);
        reach=mix(reach,.19+.089*smoothstep(55.,120.,abs(atlas.x-768.)),brow);
        coverage=max(coverage,brow);
    }
    bridge_fur=0.;
    if(tiger_ruff && bridge_coat){
        bridge_fur=bridge_mask(atlas);
        if(nasal_rim){
            // Extend the support mesh below the visible edge. The fragment
            // mask clips it back to the curve even on the coarse muzzle.
            float support=1.-smoothstep(61.,102.,abs(atlas.x-768.));
            support*=smoothstep(1350.,1387.,atlas.y)*(1.-smoothstep(1430.,1492.,atlas.y));
            bridge_fur=max(bridge_fur,support);
        }
        float spread=(atlas.x-768.)*.009;
        vec3 flow=BINORMAL*.86+TANGENT*spread;
        sweep=mix(sweep,flow,bridge_fur);
        reach=mix(reach,mix(.086,.25,smoothstep(1440.,1790.,atlas.y)),bridge_fur);
        coverage=max(coverage,bridge_fur);
    }
    root=vec3(0.);
    flank=0.;
    shin=0.;
    paw=0.;
    collar=0.;
    chest=0.;
    bib_flow=0.;
    if(tiger_ruff && flank_coat){
        root=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0).xyz;
        float hip=smoothstep(-.81,-.56,root.x)*(1.-smoothstep(.53,.69,root.x));
        float lower=smoothstep(.31,.58,root.y);
        flank=hip*lower*smoothstep(.086,.165,abs(root.z));
        vec3 flow=vec3(-1.41,-.44-.75*(1.-smoothstep(.45,.97,root.y)),0.);
        sweep=mix(sweep,flow,flank);
        reach=mix(reach,.77,flank);
        coverage=max(coverage,flank);
        // Sweep forward over the toes and down along the lower leg.
        // All weights use bind coordinates. Leave the underside bare.
        paw=smoothstep(.007,.021,root.y)*(1.-smoothstep(.072,.235,root.y));
        float wrist=smoothstep(.05,.125,root.y);
        vec3 comb=mix(vec3(1.32,-.71,0.),vec3(.17,-1.26,0.),wrist);
        sweep=mix(sweep,comb,paw);
        reach=mix(reach,.33,paw);
        coverage=max(coverage,paw);
        if(shin_coat){
            // Bind-space mask excludes the tail, belly and toe pads.
            float rear=1.-step(0.,root.x);
            float top=mix(.405,.493,rear);
            shin=smoothstep(.086,.176,root.y)*(1.-smoothstep(top-.124,top,root.y))
                *smoothstep(.205,.308,abs(root.x))*(1.-smoothstep(.724,.80,abs(root.x)));
            float bend=rear*(.52-1.13*smoothstep(.213,.357,root.y));
            sweep=mix(sweep,vec3(bend,-1.17,.09*sign(root.z)),shin);
            reach=mix(reach,.38+.14*smoothstep(.184,.39,root.y),shin);
            coverage=max(coverage,shin);
        }
        if(neck_coat && atlas.x>1542.){
            float arc=abs(atlas.x-1792.);
            collar=smoothstep(1550.,1660.,atlas.y)*(1.-smoothstep(1860.,1940.,atlas.y))
                  *smoothstep(49.,99.,arc)*(1.-smoothstep(158.,216.,arc));
            sweep=mix(sweep,vec3(-1.12,-1.15,.08*sign(root.z)),collar);
            reach=mix(reach,1.04,collar);
            coverage=max(coverage,collar);
        }
        if(throat_flow){
            bib_flow=smoothstep(.465,.575,root.x)*(1.-smoothstep(.779,.879,root.x))
                    *smoothstep(.493,.657,root.y)*(1.-smoothstep(.804,.935,root.y))
                    *(1.-smoothstep(.085,.173,abs(root.z)));
            coverage=max(coverage,bib_flow);
        }
        if(chest_coat){
            float neck=smoothstep(.38,.53,root.x)*(1.-smoothstep(.716,.83,root.x))
                      *(1.-smoothstep(.10,.196,abs(root.z)));
            float arm=smoothstep(.215,.325,root.x)*(1.-smoothstep(.54,.65,root.x))
                     *smoothstep(.125,.185,abs(root.z));
            chest=max(arm,neck)*smoothstep(.26,.38,root.y)*(1.-smoothstep(.733,.817,root.y));
            if(scapular_coat){
                float blade=smoothstep(.155,.266,root.x)*(1.-smoothstep(.362,.453,root.x));
                blade*=smoothstep(.125,.185,abs(root.z))*smoothstep(.47,.56,root.y);
                chest=max(chest,blade*(1.-smoothstep(.772,.858,root.y)));
            }
            sweep=mix(sweep,vec3(-.56,-1.36,.14*root.z),chest);
            reach=mix(reach,.64+.48*neck,chest);
            coverage=max(coverage,chest);
        }
    }
    if(tiger_ruff && whisker_pad_coat){
        float pad=pad_mask(atlas);
        float slope=clamp((atlas.y-1350.)*.0024,-.43,.19);
        sweep=mix(sweep,TANGENT*sign(atlas.x-768.)*1.27+BINORMAL*slope,pad);
        reach=mix(reach,.15+.16*smoothstep(65.,215.,abs(atlas.x-768.)),pad);
        coverage=max(coverage,pad);
    }
    haunch=0.;
    // The tail is a separate overlapping surface on its own atlas strip.
    if(tiger_ruff && rear_coat && flank_coat && root.x<-.53 &&
       !(atlas.x>=499. && atlas.x<=613. && atlas.y<485.)){
        haunch=(1.-smoothstep(-.751,-.543,root.x))*(1.-smoothstep(.121,.205,abs(root.z)));
        haunch*=smoothstep(.435,.594,root.y)*(1.-smoothstep(.941,1.105,root.y));
        sweep=mix(sweep,vec3(-.42,-1.32,.40*root.z/.16),haunch);
        reach=mix(reach,.76,haunch);
        coverage=max(coverage,haunch);
    }
    ring_fur=0.;
    if(tiger_ruff && ring_coat && root.x<-.62 && atlas.x>=499. && atlas.x<=613. && atlas.y<485.){
        // V runs from the rump to the tip. Shorten the outer shells at
        // the cap, where adjacent tangent frames turn toward each other.
        ring_fur=smoothstep(31.,87.,atlas.y);
        float tip=smoothstep(453.,483.,atlas.y);
        sweep=BINORMAL*(1.31-.94*tip);
        reach=.59-.31*tip;
        coverage=max(coverage,ring_fur);
    }
    // The tiger GLBs have four-sided whiskers on a separate UV strip.
    // The innermost coat layer carries a faint edge when a shaft is
    // narrower than one pixel. Use the animated normal and camera depth.
    filament=0.;
    if(whisker_filter && tiger_ruff && layer<.25 && root.x>.90 &&
       abs(atlas.x-236.)<4.1 && abs(atlas.y-69.)<23.1){
        float t=clamp((atlas.y-49.)/40.,0.,1.);
        float depth=(PROJECTION_MATRIX*MODELVIEW_MATRIX*vec4(VERTEX,1.)).w;
        float pixel=2.*depth/(VIEWPORT_SIZE.x*PROJECTION_MATRIX[0][0]);
        float radius=.00053*(1.-.94*t);
        float width=radius/max(pixel,.000001);
        float grow=max(.0,.92-width);
        VERTEX+=NORMAL*min(.0018,pixel*grow);
        float fade=1.-smoothstep(.0015,.0038,pixel);
        filament=smoothstep(.0,.48,grow)*(.52-.34*t)*fade;
        coverage=max(coverage,step(.001,filament));
    }
    if(tiger_ruff && forehead_coat && root.y>1.10 && root.x>.82){
        float cap=forehead_mask(atlas);
        float rake=clamp((atlas.x-768.)*.006,-1.,1.);
        sweep=mix(sweep,1.16*(BINORMAL+TANGENT*rake),cap);
        reach=mix(reach,.31,cap);
        coverage=max(coverage,cap);
    }
    crest=0.;
    if(crest_filter && tiger_ruff && atlas.x>1542.){
        // Short reclining hairs over the spine and between the ears.
        crest=smoothstep(.22,.49,root.x)*smoothstep(.96,1.09,root.y)
              *(1.-smoothstep(.076,.15,abs(root.z)));
        reach=mix(reach,.32,crest);
        sweep=mix(sweep,vec3(-1.48,-.12,.95*root.z),crest);
    }
    if(dorsal_filter && tiger_ruff && atlas.x>=1542.){
        // Lay the guard hairs back over the spine, feathering into the
        // longer flank fur and the separate short coat at the nape.
        float ridge=smoothstep(144.,225.,side)*(1.-crest);
        reach*=1.-.41*ridge;
        sweep*=1.+.42*ridge;
    }
    sweep=mix(sweep,vec3(-.94,-1.37,.72*root.z),bib_flow);
    reach=mix(reach,1.13,bib_flow);
    sweep-=NORMAL*dot(sweep,NORMAL);
    if(filament==0.) VERTEX+=coverage*layer*length_m*reach*(NORMAL+sweep*(.62+.44*layer));
}
float hash(vec2 p){
    vec3 h=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float noise2(vec2 p){
    vec2 i=floor(p);
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
        mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);
}
void fragment(){
    vec2 dx=dFdx(UV),dy=dFdy(UV);
    float footprint=length(fwidth(root))*1000.;
    if(coverage<.04) discard;
    vec2 p=UV*2048.;
    // Phase is continuous across the two borders of the dorsal UV island.
    vec2 st=vec2(mod(p.x-1543.+249.,498.)-249.,p.y);
    st.x+=.23*sin(.26*st.y)+.53*sin(.056*st.y+.24*st.x);
    vec2 cell=st*vec2(1.35,.14);
    if(tiger_ruff && facial>0.){
        float x=abs(p.x-768.);
        float y=p.y-1520.;
        float arc=y+(.42-.00072*y)*x+1.82*sin(.042*x+.018*y)+.47*sin(.107*x+.027*y);
        st=vec2(arc,x);
        cell=st*vec2(.82,.049);
    }else if(facial>0.){
        vec2 q=p-vec2(768.,1600.);
        float r=length(q);
        float angle=r>.001 ? atan(q.x,q.y) : 0.;
        float arc=angle*215.+1.45*sin(.037*r+angle*8.)+.55*sin(.089*r+angle*17.);
        st=vec2(arc,r);
        cell=st*vec2(.61,.066);
    }
    if(lining>0.){
        float u=p.x-1384.;
        float arc=p.y-u*(.19-.0032*(p.y-(p.y>250. ? 350. : 98.)))+.002*u*u;
        arc+=1.91*sin(.084*u+.112*p.y)+.44*sin(.38*u+.28*p.y)+.24*sin(.81*u+.66*p.y)+layer*1.36*sin(.12*p.y+.074*u);
        st=vec2(arc,u);
        cell=st*vec2(1.68,.16);
    }
    float blend=smoothstep(.0,.62,brow)*brow/max(.001,brow+facial);
    float strand=0.;
    if(brow>0.){
        float x=abs(p.x-768.)-92.;
        float y=p.y-1687.;
        float arc=y-mix(-.49,.33,smoothstep(-43.,43.,y))*x;
        arc+=.71*sin(.29*x+.11*y)+.34*sin(.86*x+.67*y);
        strand=noise2(vec2(arc,x)*vec2(1.58,.32));
    }
    float seed=mix(noise2(cell),strand,blend);
    float tuft=noise2(st*vec2(.31,.046));
    // The fur runs along the spine. Filter each scale separately when
    // short foreshortened strands project to less than one pixel.
    float saddle=0.;
    if(tiger_ruff && dorsal_filter && p.x>=1542.){
        saddle=smoothstep(144.,225.,abs(p.x-1792.))*(1.-crest);
        vec2 span=(abs(dx)+abs(dy))*2048.;
        seed=mix(seed,.5,saddle*smoothstep(.5,2.1,length(span*vec2(1.35,.14))));
        tuft=mix(tuft,.5,saddle*smoothstep(.6,2.4,length(span*vec2(.31,.046))));
    }
    if(flank>0.){
        // Comb along a curved line running down and back across the ribs.
        float x=root.x*1000.;
        float y=(root.y-.55*abs(root.z))*1000.;
        float arc=y-(.49-.00032*y)*x-.00035*x*x;
        arc+=2.5*sin(.037*x+.029*y)+.65*sin(.137*x+.16*y)+.32*sin(.27*x+.37*y);
        arc+=layer*.83*sin(.21*x+.17*y);
        vec2 fibres=vec2(arc,x);
        float mix_in=smoothstep(.0,.53,flank);
        float visible=1.-smoothstep(1.15,4.8,footprint);
        float hair=noise2(fibres*vec2(1.25,.093));
        float clump=noise2(fibres*vec2(.29,.052));
        seed=mix(seed,mix(.5,hair,visible),mix_in);
        tuft=mix(tuft,mix(.5,clump,.44+.56*visible),mix_in);
    }
    if(paw>0.){
        vec3 q=root*1000.;
        float across=q.z+.32*q.y+.25*q.x;
        float along=q.x-q.y;
        across+=.62*sin(.22*along+.16*q.z)+.34*sin(.47*q.z+.31*along);
        across+=layer*.74*sin(.17*q.z+.21*along);
        vec2 fibres=vec2(across,along);
        float fade=1.-smoothstep(.85,3.5,footprint);
        seed=mix(.5,noise2(fibres*vec2(1.7,.18)),fade);
        tuft=mix(.5,noise2(fibres*vec2(.41,.092)),.4+.6*fade);
    }
    if(chest>0.){
        vec3 q=root*1000.;
        float along=q.y+.28*q.x;
        float arc=q.z+.24*q.x-.11*q.y;
        float side=q.x-.39*q.y+.30*abs(q.z);
        float a=smoothstep(95.,182.,abs(q.z));
        float wave=1.6*sin(.057*along+.048*q.z)+.53*sin(.21*along+.18*q.x);
        wave+=layer*1.1*sin(.24*q.z+.19*q.x);
        vec2 st1=vec2(arc+wave,along);
        vec2 st2=vec2(side+wave,along);
        float grain=mix(noise2(st1*vec2(1.35,.076)),noise2(st2*vec2(1.35,.076)),a);
        float clump=mix(noise2(st1*vec2(.33,.044)),noise2(st2*vec2(.33,.044)),a);
        float fade=1.-smoothstep(.92,4.4,footprint);
        seed=mix(seed,mix(.5,grain,fade),chest);
        tuft=mix(tuft,mix(.5,clump,.44+.56*fade),chest);
    }
    float bridge_mix=0.;
    if(bridge_fur>0.){
        float y=p.y-1550.;
        float x=(p.x-768.)*exp(-.0019*y);
        float arc=x+.89*sin(.047*y+.082*x)+.37*sin(.17*y+.21*x);
        arc+=layer*.53*sin(.28*x+.052*y);
        float fade=1.-smoothstep(.43,1.74,footprint);
        float strand_value=noise2(vec2(arc*2.12,y*.106));
        float clump=noise2(vec2(arc*.53,y*.059));
        bridge_mix=smoothstep(0.,.64,bridge_fur);
        seed=mix(seed,mix(.5,strand_value,fade),bridge_mix);
        tuft=mix(tuft,mix(.5,clump,.3+.7*fade),bridge_mix);
    }
    // Curve the white guard hairs around the socket. Only use existing
    // fur geometry, keeping the moving rim and cornea free of new layers.
    float orbit=0.;
    if(tiger_ruff && orbital_coat && p.y>1490. && p.y<1970.){
        float x=abs(p.x-768.)-92.;
        float y=p.y-1687.;
        float r=length(vec2(x*1.31,y-.31*x));
        orbit=smoothstep(32.,47.,r)*(1.-smoothstep(113.,168.,r));
        orbit*=smoothstep(24.,56.,x+92.)*smoothstep(.04,.52,coverage);
        float under=1.-smoothstep(-24.,26.,y);
        float angle=mix(.39,1.03,under);
        float arc=y-angle*x+.0032*x*x+1.17*sin(.13*x+.028*y)+.62*sin(.28*x+.041*y);
        arc+=.32*sin(.43*x+.34*y)+.24*layer*sin(.34*x+.13*y);
        vec2 uv_hair=vec2(arc,x+.36*y);
        float fade=1.-smoothstep(.34,1.4,length((abs(dx)+abs(dy))*2048.));
        float strand_luma=noise2(uv_hair*vec2(2.38,.23));
        float clump_luma=noise2(uv_hair*vec2(.58,.087));
        seed=mix(seed,mix(.5,strand_luma,fade),orbit);
        tuft=mix(tuft,mix(.5,clump_luma,.39+.61*fade),orbit);
    }
    float pad=0.;
    if(tiger_ruff && whisker_pad_coat && p.y>1190. && p.y<1520.){
        pad=pad_mask(p)*smoothstep(.04,.48,coverage);
        float x=abs(p.x-768.);
        float y=p.y-1330.;
        float row=y*(1.-.0016*x)+.00125*x*x;
        row+=.87*sin(.069*x+.095*y)+.48*sin(.169*x+.053*y);
        row+=.26*sin(.17*x+.28*y)+.32*layer*sin(.13*x-.075*y);
        vec2 fiber=vec2(row,x+.19*y);
        float detail=1.-smoothstep(.29,1.64,length((abs(dx)+abs(dy))*2048.));
        float fine=noise2(fiber*vec2(2.45,.165));
        float lock=noise2(fiber*vec2(.57,.068));
        seed=mix(seed,mix(.5,fine,detail),pad);
        tuft=mix(tuft,mix(.5,lock,.46+.54*detail),pad);
    }
    if(shin>0.){
        // Track the curving hock centerline in millimetres. Blend two
        // projections so the grain wraps without a cut behind the leg.
        vec3 q=root*1000.;
        float h=q.y-274.;
        float axis=q.x<0. ? -636.+.62*(sqrt(h*h+1369.)-37.) : 424.-.07*h;
        float x=q.x-axis;
        float z=abs(q.z)-154.;
        float wrap=smoothstep(-23.,23.,abs(x)-abs(z));
        float y=q.y+sign(q.z)*41.;
        float wave=1.21*sin(.048*y+.046*x+.037*z)+.38*sin(.19*y-.21*x+.26*z);
        wave+=layer*.67*sin(.14*y+.22*x-.19*z);
        vec2 sidegrain=vec2(x+.28*z+wave,y);
        vec2 endgrain=vec2(z-.21*x+wave,y);
        float hair=mix(noise2(sidegrain*vec2(1.66,.145)),noise2(endgrain*vec2(1.66,.145)),wrap);
        float lock=mix(noise2(sidegrain*vec2(.34,.061)),noise2(endgrain*vec2(.34,.061)),wrap);
        float fade=1.-smoothstep(.65,3.1,footprint);
        seed=mix(seed,mix(.5,hair,fade),shin);
        tuft=mix(tuft,mix(.5,lock,.51+.49*fade),shin);
    }
    float forehead=0.;
    float silk=.5;
    if(tiger_ruff && forehead_coat && root.y>1.10 && root.x>.82){
        forehead=forehead_mask(p);
    }
    if(forehead>0.){
        // Trace locks upward from the brow. Use a continuous transverse
        // coordinate so that hairs part gradually along the midline.
        float x=p.x-768.;
        float y=p.y-1790.;
        float arc=x*exp(-.0044*y);
        arc+=1.46*sin(.084*x+.053*y)+.56*sin(.26*x+.091*y);
        arc+=.31*sin(.46*x+.22*y)+.18*layer*sin(.66*x+.23*y);
        float fine=noise2(vec2(arc*2.15,y*.136));
        float group=noise2(vec2(arc*.46,y*.054));
        float resolve=1.-smoothstep(.36,1.45,footprint);
        // Uncorrelated color variation keeps the lightest fibers from
        // all clipping to white when only high strands survive the cut.
        silk=mix(.5,noise2(vec2(arc*1.18+23.7,y*.117)),resolve);
        seed=mix(seed,mix(.5,fine,resolve),forehead);
        tuft=mix(tuft,mix(.5,group,.44+.56*resolve),forehead);
    }
    if(velvet>0.){
        // Sample in millimeters so the fibers do not bunch at the cap.
        vec3 q=root*1000.;
        float u=abs(q.z)-194.;
        float h=q.y-1260.;
        float arc=u+.53*(q.x-853.)-.18*h+.014*u*h;
        arc+=.77*sin(.28*u+.19*h)+.28*sin(.49*h+.53*u+layer);
        float fade=1.-smoothstep(.27,1.28,footprint);
        float fine=noise2(vec2(arc*2.55,h*.31));
        float group=noise2(vec2(arc*.66,h*.124));
        seed=mix(seed,mix(.5,fine,fade),velvet);
        tuft=mix(tuft,mix(.5,group,.31+.69*fade),velvet);
    }
    float height=.38*tuft+.62*seed;
    float blur=clamp(.15*length((abs(dx)+abs(dy))*vec2(2764.8,286.72)),.06,.36);
    if(facial>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*1536.),.05,.42);
    if(lining>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*vec2(400.,2847.)),.06,.4);
    if(flank>0.) blur=mix(blur,clamp(.16*footprint,.06,.46),smoothstep(.0,.53,flank));
    if(shin>0.) blur=mix(blur,clamp(.17*footprint,.06,.41),shin);
    if(paw>0.) blur=clamp(.18*footprint,.055,.43);
    if(bridge_fur>0.) blur=mix(blur,clamp(.23*footprint,.09,.43),bridge_mix);
    if(velvet>0.) blur=mix(blur,clamp(.22*footprint,.09,.43),velvet);
    float cut=.11+.65*layer+.24*(1.-coverage);
    float opacity=smoothstep(cut-blur,cut+blur,height);
    vec3 pigment=textureGrad(coat,UV,dx,dy).rgb*COLOR.rgb;
    ALBEDO=pigment*(.82+.12*layer+.22*seed);
    float grazing=1.-abs(dot(NORMAL,VIEW));
    ALPHA=opacity*coverage*(.22+.62*grazing);
    // Keep the five raised layers from reading as horizontal bands.
    ALPHA*=1.-saddle*smoothstep(.48,.97,grazing)*(.24+.74*layer);
    if(facial>0.){
        ALBEDO=pigment*(.53+.14*layer+.66*seed+.13*tuft);
        ALPHA*=face_mask(p)*.84;
    }
    if(brow>0.){
        ALBEDO=mix(ALBEDO,pigment*(.52+.18*layer+.68*seed+.12*tuft),blend);
        ALPHA=max(ALPHA*step(.001,facial),opacity*brow*brow_mask(p)*(.42+.50*grazing));
    }
    if(lining>0.){
        float row=p.y-(p.y>250. ? 272. : 20.);
        float lip=smoothstep(-47.,55.,p.x-1384.+14.*(tuft-.5));
        float depth=1.-smoothstep(78.,158.,row);
        vec3 hair=vec3(.57,.49,.405)*(.19+.81*depth)*(.26+.74*lip);
        ALBEDO=mix(pigment,hair,.79)*(.18+.36*layer+.88*seed+.38*tuft);
        ALPHA=opacity*lining*(.62+.19*grazing);
    }
    if(velvet>0.){
        vec3 hair=(pigment+vec3(.014,.010,.007))*(.23+.12*layer+.83*seed+.28*tuft);
        ALBEDO=mix(ALBEDO,hair,velvet);
        ALPHA=max(ALPHA,opacity*velvet*(.58+.16*grazing)*(1.-.67*layer*grazing));
    }
    if(flank>0.){
        float m=smoothstep(.0,.70,flank);
        vec3 flank_color=pigment;
        float hip_mask=0.;
        if(hip_wrap){
            // Fit one continuous surface across the split torso and thigh
            // charts. Follow the original curve of the back in bind space.
            float x=root.x+.52;
            float ridge=.918+.105*x-.30*x*x;
            // The coarsest mesh has a single long strip from the join
            // to the back. Its left and right end points straddle the
            // positions of the finer rings by about two centimeters.
            bool coarse=textureSize(rest_points,0).y==15;
            if(coarse) ridge=.875+.049*x;
            float h=root.y-ridge;
            float zone=smoothstep(-.237,-.156,x)*(1.-smoothstep(.087,.165,x));
            zone*=smoothstep(.13,.176,abs(root.z));
            zone*=smoothstep(-.18,-.049,h)*(1.-smoothstep(.050,.112,h));
            float u=coarse ? 155.6+193.*h : 152.17+235.*h+330.*h*h;
            // Carry a shallow curve out of the flank before the stripes
            // fan toward the knee. Break up the edge at individual hairs.
            float curve=clamp(h,-.153,.125);
            float v=349.9+1108.*x-184.*x*x;
            v+=24.*curve-195.*curve*curve+.72*(seed-.5)+.91*(tuft-.5);
            if(coarse){
                float drift=root.z>0. ? 23.-103.*x : -24.+56.*x;
                v+=drift*(1.-smoothstep(-.035,.145,h));
            }
            hip_mask=zone;
            vec2 flow=vec2(1792.+sign(root.z)*u,v)/2048.;
            vec3 stripe=textureGrad(coat,flow,dFdx(flow),dFdy(flow)).rgb*COLOR.rgb;
            float dark=1.-smoothstep(.025,.25,stripe.r);
            stripe*=1.-.14*dark;
            flank_color=mix(pigment,stripe,zone);
        }
        float sheen=.31+.25*layer+.83*seed+.21*tuft;
        sheen=mix(sheen,.99+.34*(seed-.5)+.14*(tuft-.5),hip_mask*(1.-.36*layer));
        ALBEDO=mix(ALBEDO,flank_color*sheen,m);
        ALPHA=mix(ALPHA,opacity*flank*(.54+.37*grazing),m);
        // The innermost hairs cover the painted kink underneath.
        ALPHA=max(ALPHA,hip_mask*(1.-smoothstep(.19,.49,layer))*.89);
    }
    if(paw>0.){
        ALBEDO=pigment*(.34+.17*layer+.67*seed+.16*tuft);
        ALPHA=opacity*paw*(.48+.31*grazing);
    }
    if(shin>0.){
        float sheen=.29+.24*layer+.83*seed+.21*tuft;
        ALBEDO=mix(ALBEDO,pigment*sheen,shin);
        ALPHA=max(ALPHA,opacity*shin*(.58+.31*grazing));
    }
    if(bridge_fur>0.){
        vec3 hair=pigment*(.54+.12*layer+.55*seed+.16*tuft);
        float strength=opacity*bridge_mask(p)*(.40+.24*grazing);
        if(nasal_rim && p.y<1520.){
            float rim=(1.-smoothstep(1428.,1520.,p.y))*(1.-smoothstep(58.,107.,abs(p.x-768.)));
            // Carry ochre from the roots down into the pale tips.
            vec2 along=vec2(.004*(p.x-768.),1.)*(13.+11.*tuft+6.*seed);
            vec3 warm=textureGrad(coat,UV+along/2048.,dx,dy).rgb*COLOR.rgb;
            hair=mix(hair,mix(pigment,warm,.57)*(.245+.12*layer+.83*seed+.25*tuft),rim);
            strength*=1.+.51*rim;
        }
        ALBEDO=mix(ALBEDO,hair,bridge_mix);
        ALPHA=mix(ALPHA*step(.001,max(brow,facial)),strength,bridge_mix);
    }
    if(chest>0.){
        vec3 q=root*1000.;
        float width=54.+.22*(q.y-480.)+6.*sin(.036*q.y);
        float edge=abs(q.z)+19.*(tuft-.5)+9.*(seed-.5);
        float bib=(1.-smoothstep(width-25.,width+30.,edge))*smoothstep(405.,548.,q.x);
        vec3 base_coat=pigment;
        float scapula=0.;
        if(scapular_coat){
            float sx=q.x-.09*(q.y-665.);
            scapula=smoothstep(148.,228.,sx)*(1.-smoothstep(346.,430.,sx))
                    *smoothstep(487.,570.,q.y)*(1.-smoothstep(783.,862.,q.y))
                    *smoothstep(132.,179.,abs(q.z));
            // The upper arm stretches the painted hairs across the fold.
            // Retain broad pigment here and let the short coat supply the grain.
            vec3 soft=textureLod(coat,UV,3.45).rgb*COLOR.rgb;
            base_coat=mix(pigment,soft,.91*scapula);
        }
        vec3 fur=mix(base_coat,vec3(.81,.736,.60),.82*bib);
        // The two sides have different forks. Keep their ragged edges
        // fixed to the skin through both the reach and weight transfer.
        float sign_z=sign(q.z);
        float x=q.x-392.;
        float y=q.y+sign_z*11.+4.*sin(.066*x+sign_z)+13.*(tuft-.5)+8.*(seed-.5);
        float bend=y+.43*x-.0028*x*x;
        float band=1.-smoothstep(5.,17.,abs(bend-425.));
        float fork=1.-smoothstep(2.,11.,abs(y+.89*x-462.+3.*sin(.13*x)));
        float upper=1.-smoothstep(4.,20.,abs(y+.85*x-.003*x*x-551.+4.*sin(.091*x)));
        float stripe=max(max(band,fork*smoothstep(-8.,36.,x)),upper*(1.-smoothstep(28.,97.,x)));
        stripe*=smoothstep(140.,184.,abs(q.z))*(1.-smoothstep(62.,132.,x))*smoothstep(-144.,-94.,x);
        fur=mix(fur,vec3(.012,.009,.008),.98*stripe);
        ALBEDO=mix(ALBEDO,fur*(.26+.27*layer+.89*seed+.23*tuft),smoothstep(.0,.58,chest));
        ALPHA=mix(ALPHA,opacity*chest*(.63+.29*grazing),smoothstep(.0,.58,chest));
        ALPHA=max(ALPHA,.93*scapula*chest*(1.-smoothstep(.16,.52,layer)));
    }
    if(orbit>0.){
        float pale=smoothstep(.22,.54,min(pigment.g,pigment.b));
        float coat_weight=orbit*mix(.32,1.,pale);
        // Pick up pigment from the root of each tilted lock to break up
        // hard edges where the pale cheek meets the dark tear stripe.
        float depth=2.+3.6*layer+4.*(tuft-.5)+2.*(seed-.5);
        vec2 rake=vec2(sign(p.x-768.),mix(1.03,.39,smoothstep(1663.,1713.,p.y)));
        vec3 base=textureGrad(coat,UV-depth*rake/2048.,dx,dy).rgb*COLOR.rgb;
        float edge=abs(base.g-pigment.g);
        coat_weight=max(coat_weight,orbit*smoothstep(.06,.24,edge));
        vec3 fibre=mix(pigment,base,.26+.56*smoothstep(.06,.25,edge));
        vec3 hair=fibre*vec3(1.,.976,.934)*(.09+.14*layer+1.04*seed+.29*tuft);
        ALBEDO=mix(ALBEDO,hair,coat_weight);
        ALPHA=max(ALPHA,opacity*coat_weight*(.66+.24*grazing));
    }
    if(forehead>0.){
        // Draw pigment outward from each stripe along the same sweep.
        float rake=clamp((p.x-768.)*.0044,-1.,1.);
        float extent=1.8+4.6*layer+3.8*(tuft-.5)+2.2*(seed-.5);
        vec2 start=UV-extent*vec2(rake,1.)/2048.;
        vec3 base=textureGrad(coat,start,dx,dy).rgb*COLOR.rgb;
        vec3 hair=mix(pigment,base,.66)*(.08+.15*layer+1.06*seed+.34*tuft);
        float pale=smoothstep(.38,.73,min(base.b,base.g));
        hair=mix(hair,mix(pigment,base,.74)*vec3(1.,.981,.948)*
            (.32+.82*silk+.24*tuft+.12*layer),pale);
        ALBEDO=mix(ALBEDO,hair,forehead);
        ALPHA=max(ALPHA,opacity*forehead*(.64+.23*grazing));
    }
    if(pad>0.){
        // Dark follicles stay visible between the pale locks.
        float offset=2.4*layer+3.8*(tuft-.5)+2.*(seed-.5);
        vec2 dir=vec2(sign(p.x-768.),.0018*(p.y-1330.)-.002*abs(p.x-768.));
        vec3 tip=textureGrad(coat,UV-offset*dir/2048.,dx,dy).rgb*COLOR.rgb;
        vec3 hair=mix(pigment,tip,.62)*(.11+.13*layer+1.05*seed+.32*tuft);
        ALBEDO=mix(ALBEDO,hair,pad);
        ALPHA=max(ALPHA,opacity*pad*(.64+.26*grazing));
    }
    if(collar>.001){
        // Follow the neck wrap from the shoulder to the back of the jaw.
        float side=sign(p.x-1792.);
        float u=abs(p.x-1792.);
        float v=p.y-1670.;
        float wave=2.4*sin(.056*v+.073*u)+.83*sin(.23*v+.31*u);
        float arc=u-.48*v+.00053*v*v+wave+.68*layer*sin(.39*v+.15*u);
        float fade=1.-smoothstep(1.1,4.2,footprint);
        float fibre=mix(.5,noise2(vec2(1.81*arc,.067*v)),fade);
        float lock=noise2(vec2(.38*arc,.041*v+side*18.));
        float shift=10.*(lock-.5)+4.*(fibre-.5);
        float along=1545.+.33*(v+125.)+shift;
        vec2 sample_uv=vec2(1792.+side*(u+.28*shift),along)/2048.;
        vec3 base=textureGrad(coat,sample_uv,dx,dy).rgb*COLOR.rgb;
        float pale=(1.-smoothstep(63.,144.,u+shift))*smoothstep(-75.,95.,v);
        base=mix(base,vec3(.68,.62,.53),pale);
        float band=v-68.+.23*(u-129.)+.002*(u-129.)*(u-129.)+shift+side*4.;
        float stripe=1.-smoothstep(5.,22.,abs(band));
        stripe*=smoothstep(73.,124.,u+shift);
        base=mix(base,vec3(.024,.016,.012),.84*stripe);
        float neck_fibre=smoothstep(.12+.61*layer,.36+.61*layer,.74*fibre+.26*lock);
        float m=smoothstep(.0,.78,collar);
        ALBEDO=mix(ALBEDO,base*(.45+.14*layer+.69*fibre+.20*lock),m);
        ALPHA=mix(ALPHA,collar*max(.94*(1.-smoothstep(.2,.45,layer)),neck_fibre*(.74+.22*grazing)),m);
    }
    if(bib_flow>.001){
        // Carry the pale hairs from the lower jaw onto the chest,
        // fanning out from the midline as the neck broadens.
        vec3 q=root*1000.;
        float t=.72*q.y+.69*q.x;
        float across=q.z*(1.+.00045*(t-980.));
        float side=q.x-.69*q.y+.25*abs(q.z);
        float wave=1.6*sin(.05*t+.034*q.z)+.45*sin(.19*t+.14*q.x);
        float u=mix(across,sign(q.z)*(106.+.49*(side-174.)),smoothstep(80.,160.,abs(q.z)));
        float clump=noise2(vec2(.245*(u+wave),.033*t));
        float strand=noise2(vec2(1.29*(u+wave+.89*layer*(clump-.5)),.071*t));
        strand=mix(strand,.5,smoothstep(.91,3.9,footprint));
        float edge=abs(q.z)+19.*(clump-.5)+9.*(strand-.5);
        float cream=1.-smoothstep(80.,146.,edge);
        vec3 hair=mix(pigment,vec3(.81,.753,.654),.89*cream);
        float tip=smoothstep(.12+.58*layer,.39+.58*layer,.64*strand+.36*clump);
        ALBEDO=mix(ALBEDO,hair*(.27+.18*layer+.81*strand+.46*clump),bib_flow);
        ALPHA=max(ALPHA,bib_flow*max(.91*(1.-smoothstep(.16,.48,layer)),tip*(.71+.19*grazing)));
    }
    if(haunch>0.){
        // Brush out and down from the tail base. Keep the grain anchored
        // in bind coordinates across the thigh, torso and rear cap.
        float z=root.z*1000.;
        float y=(root.y-.832)*1000.;
        float x=(root.x+.806)*1000.;
        float q=z*(1.+.0011*y)+.23*x+.95*sin(.089*y+.047*z);
        q+=layer*.86*sin(.18*z+.14*y)+.49*sin(.26*y-.14*z);
        float fade=1.-smoothstep(.84,3.8,footprint);
        float hair=mix(.5,noise2(vec2(q*1.36,y*.105)),fade);
        float bunch=noise2(vec2(q*.29,y*.052));
        float fibre=.70*hair+.30*bunch;
        float jitter=4.8*(bunch-.5)+3.7*(hair-.5);
        // Draw from the existing flanks at different heights. Let the
        // bars end independently instead of continuing around the cap.
        float u=abs(z)+jitter;
        float v=274.+.76*y-.46*u+.29*x+11.*sin(.022*z+.013*y)+jitter;
        float lateral=113.+.36*u+.08*y+3.8*sin(.046*y)+jitter;
        vec2 uv=vec2(1792.+sign(z)*lateral,clamp(v,64.,426.))/2048.;
        vec3 side=textureGrad(coat,uv,dFdx(uv),dFdy(uv)).rgb;
        float end_shift=.11*y+12.*sin(.032*y+.73*sign(z))+9.*sin(.049*y+.051*z);
        float middle=1.-smoothstep(11.,76.,u+end_shift*smoothstep(3.,47.,u));
        vec3 warm=vec3(.46,.239,.123);
        vec3 pale=vec3(.78,.697,.56);
        vec3 core=mix(warm,pale,1.-smoothstep(-190.,-42.,y+jitter));
        vec3 base=mix(side,core,middle);
        float shade=1.-.36*exp(-.00016*(z*z+1.4*y*y));
        float edge=smoothstep(.0,.84,haunch);
        ALBEDO=mix(ALBEDO,base*COLOR.rgb*shade*(.34+.19*layer+.93*hair+.21*bunch),edge);
        float blur_tip=clamp(.16*footprint,.071,.36);
        float alpha=smoothstep(.13+.62*layer-blur_tip,.13+.62*layer+blur_tip,fibre);
        ALPHA=mix(ALPHA,max(.93*(1.-smoothstep(.20,.42,layer)),alpha*(.64+.27*grazing)),edge);
    }
    if(ring_fur>0.){
        // Sample the same circular phase at both edges of the tail atlas.
        float v=p.y;
        float angle=(p.x-500.)*(6.28318530718/112.);
        angle+=.014*sin(v*.28+angle*5.)+.028*sin(.077*v+angle*2.);
        angle+=layer*.014*cos(v*.17+angle*3.);
        vec2 axis=vec2(cos(angle),sin(angle));
        vec2 flow=vec2(v*.069,v*.047);
        float fade=1.-smoothstep(.85,3.7,footprint);
        float strand=mix(.5,noise2(axis*63.+flow),fade);
        float fleck=noise2(axis*35.+v*.47+layer*2.);
        strand=mix(strand,fleck,.18);
        float bundle=noise2(axis*14.+flow*.41);
        float fibre=.72*strand+.28*bundle;
        float softness=clamp(.15*footprint,.065,.32);
        float threshold=.22+.57*layer;
        float cover=smoothstep(threshold-softness,threshold+softness,fibre);
        float shift=layer*(1.8+2.6*bundle);
        vec2 sample_uv=vec2(p.x,max(29.,v-shift))/2048.;
        vec3 base=textureGrad(coat,sample_uv,dx,dy).rgb*COLOR.rgb;
        ALBEDO=mix(pigment,base,.68)*(.26+.15*layer+.98*strand+.27*bundle);
        // Thin the silhouette so grazing light cannot form a solid rim.
        float rim=smoothstep(.49,.97,grazing);
        ALBEDO*=1.-.36*rim;
        ALPHA=ring_fur*cover*(.62-.32*rim);
    }
    if(crest>.001){
        // Break up horizontal shell edges in bind space, across the UV seam.
        float along=1000.*root.x;
        float across=1000.*root.z+.48*sin(.142*along+root.z*88.);
        float clump=noise2(vec2(.076*along,.56*across));
        float hair=noise2(vec2(.24*along,2.18*across+.64*layer));
        float density=mix(.5,.68*hair+.32*clump,1.-smoothstep(.69,2.7,footprint));
        float gate=smoothstep(.04+.64*layer,.39+.64*layer,density);
        ALPHA=mix(ALPHA,coverage*gate*(.48+.24*grazing),crest);
        ALBEDO*=1.+crest*(density-.5)*.58;
    }
    if(filament>0.){
        ALBEDO=vec3(.76,.68,.54);
        ALPHA=filament;
    }
    ROUGHNESS=.86;
    SPECULAR=.15;
}
