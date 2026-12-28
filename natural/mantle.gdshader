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
uniform bool short_mantle = true;
uniform bool nape_coat = true;
varying float nape_fur;
uniform bool filter_back = true;
uniform bool face_coat = false;
uniform bool ear_coat = true;
uniform bool lid_coat = true;
varying float socket_fur;

// Map the folding lid and adjacent cheek onto the same resting surface.
vec2 socket_mm(vec3 point){
    float lateral=abs(point.z)*1000.-77.8;
    return vec2(lateral,point.y*1000.-837.-.135*lateral);
}
varying float pinna;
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
varying float rump;
uniform bool tail_coat = false;
uniform bool low_brush = true;
varying float brush;
uniform bool shin_coat = true;
varying float shin;
varying float paw;
varying float coverage;
varying float facial;
uniform bool guard_grain = true;
uniform bool muzzle_coat = true;
varying float muzzle;
uniform bool thigh_coat = true;
varying float thigh;
uniform bool ventral_coat = true;
varying float underside;
uniform bool inner_foreleg = true;
varying float elbow;
uniform bool wrist_flow = true;
uniform bool ankle_coat = true;
uniform bool join_coat = true;
varying float ankle;
uniform bool cheek_fringe = false;
varying float fringe;
uniform bool chin_coat = false;
uniform bool jaw_underfur = true;
varying float chin;

// The short coat starts behind the moving nostril rim, wrapping down
// the sides before it joins the longer cheek hairs.
float muzzle_mask(vec2 p){
    float u=abs(p.x-768.);
    float start=1415.+17.*smoothstep(22.,60.,u)-89.*smoothstep(104.,153.,u);
    float w=smoothstep(start,start+31.,p.y)*(1.-smoothstep(1640.,1750.,p.y));
    float socket=length(vec2((u-144.)/83.,(p.y-1640.)/102.));
    return w*(1.-smoothstep(137.,209.,u))*smoothstep(1.,1.47,socket);
}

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
    pinna=0.;
    if(face_coat && ear_coat && atlas.x>=1248. && atlas.x<=1520. && atlas.y<490.){
        // The shell uses regular rings. Separate guard hairs share its UV
        // patch but have off-grid roots and must not be extruded.
        vec3 column=(atlas.x-1384.)*vec3(32.,22.,14.)/272.;
        vec3 error=abs(column-round(column));
        if(min(error.x,min(error.y,error.z))<.00002){
            float row=atlas.y-(atlas.y>250. ? 272. : 20.);
            float lip=abs(sin((atlas.x-1384.)*.023099946));
            pinna=1.-smoothstep(110.,156.,row);
            pinna*=mix(.64,.57+.43*smoothstep(.38,.95,lip),smoothstep(1.,30.,row));
            coverage=max(coverage,pinna);
            sweep=smoothstep(1.,23.,row)*(-BINORMAL*.91+TANGENT*.25*sin((atlas.x-1384.)*.046199892));
        }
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
    elbow=0.;
    underside=0.;
    thigh=0.;
    rump=0.;
    brush=0.;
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
    if(face_coat && flank_coat){
        vec4 point=texelFetch(rest_points,ivec2(VERTEX_ID%256,VERTEX_ID/256),0);
        root=point.xyz;
        float body=point.a;
        rump=body*(1.-smoothstep(-.514,-.445,root.x))*smoothstep(.411,.477,root.y)
             *(1.-smoothstep(.572,.644,root.y))*(1.-smoothstep(.058,.116,abs(root.z)));
        float length_mask=smoothstep(-.56,-.43,root.x)*(1.-smoothstep(.39,.51,root.x));
        float limb=smoothstep(.27,.475,root.y);
        flank=length_mask*limb*smoothstep(.054,.109,abs(root.z));
        if(inner_foreleg && body>.5){
            elbow=smoothstep(.16,.24,root.x)*(1.-smoothstep(.386,.463,root.x))
                  *smoothstep(.267,.336,root.y)*(1.-smoothstep(.445,.54,root.y))
                  *(1.-smoothstep(.061,.097,abs(root.z)))*smoothstep(.003,.038,abs(root.z));
            flank=max(flank,elbow);
        }
        // Carry the downward comb through the hock and wrist before
        // the short lower coat fades. Keep the belly and pads clear.
        if(join_coat && ankle_coat){
            float joint=body*smoothstep(.133,.206,root.y)*(1.-smoothstep(.385,.538,root.y));
            joint*=smoothstep(.126,.212,abs(root.x))*smoothstep(.016,.053,abs(root.z));
            flank=max(flank,joint);
        }
        float leg=smoothstep(.13,.35,abs(root.x))*(1.-smoothstep(.40,.72,root.y));
        vec3 flow=mix(vec3(-1.34,-.58,0.),vec3(-.46,-1.29,0.),leg);
        sweep=mix(sweep,flow,flank);
        reach=mix(reach,.72-.21*leg,flank);
        sweep=mix(sweep,vec3(-.51,-1.08,.56*root.z/.13),rump);
        reach=mix(reach,.54,rump);
        coverage=max(coverage,rump);
        if(join_coat && body<.5){
            // A short comb over the bare section before the modeled tufts.
            brush=smoothstep(-.732,-.608,root.x)*(1.-smoothstep(-.542,-.466,root.x));
            // Fine underfur across the end cap. Fade before the tips of
            // the longer guard hairs that already define the outline.
            float cap=(1.-smoothstep(-1.048,-.955,root.x))*smoothstep(-1.118,-1.087,root.x);
            brush=max(brush,cap);
            reach=mix(reach,.69-.17*cap,brush);
            sweep=mix(sweep,vec3(-1.29,-.76,0.),brush);
            coverage=max(coverage,brush);
        }
        if(tail_coat && body<.5){
            brush=max(brush,1.-smoothstep(-.887,-.595,root.x));
            // Comb toward the tip and taper the radius at the terminal cap.
            float tip=1.-smoothstep(-1.09,-.99,root.x);
            // Close the gaps between layers over the white tip on the
            // coarse mesh, which has no individual guard hair geometry.
            float lay=low_brush ? 1.-smoothstep(-.967,-.838,root.x) : 0.;
            reach=mix(reach,(1.19-.45*tip)*(1.-.45*lay),brush);
            sweep=mix(sweep,vec3(-1.45,-.54*tip,0.),brush);
            coverage=max(coverage,brush);
        }
        if(ventral_coat && body>.5){
            // Fade through both sides of the chest seam in bind space.
            float front=smoothstep(.12,.29,root.x);
            float base=.403-.32*min(root.x,.0)-.041*front;
            float lateral=abs(root.z);
            underside=smoothstep(-.34,-.21,root.x)*(1.-smoothstep(.324,.431,root.x))
                    *(1.-smoothstep(.048-.029*front,.126-.069*front,lateral))
                    *smoothstep(base-.073,base-.027,root.y)*(1.-smoothstep(base+.064,base+.149,root.y));
            if(thigh_coat){
                // The rear leg and belly charts share the same positions
                // along the fold. Continue the coat across that cut.
                float fold=smoothstep(-.553,-.463,root.x)*(1.-smoothstep(-.272,-.165,root.x))
                          *smoothstep(.243,.345,root.y)*(1.-smoothstep(.497,.567,root.y))
                          *(1.-smoothstep(.058,.108,lateral));
                underside=max(underside,fold);
                thigh=fold*smoothstep(.012,.059,lateral)*(1.-smoothstep(.348,.504,root.y));
            }
            sweep=mix(sweep,vec3(-1.09,-.44,.7*root.z),underside);
            sweep=mix(sweep,vec3(-.36,-1.12,.18*root.z),thigh);
            reach=mix(reach,.43,underside);
            coverage=max(coverage,underside);
        }
        coverage=max(coverage,flank);
    }
    muzzle=0.;
    if(face_coat && flank_coat && muzzle_coat){
        muzzle=muzzle_mask(atlas);
        float spread=(atlas.x-768.)*.008;
        vec3 flow=BINORMAL*.79+TANGENT*spread;
        sweep=mix(sweep,flow,muzzle);
        reach=mix(reach,mix(.115,.35,smoothstep(1415.,1640.,atlas.y)),muzzle);
        coverage=max(coverage,muzzle);
    }
    fringe=0.;
    if(face_coat && cheek_fringe && flank_coat){
        float side_uv=abs(atlas.x-768.);
        // The 32-column head shares its chart with separate tuft geometry.
        // Only lift the head itself, never the off-grid tuft vertices.
        float col=side_uv/46.3125;
        float skin=1.-step(.004,abs(col-round(col)));
        fringe=skin*smoothstep(177.,297.,side_uv)*(1.-smoothstep(461.,584.,side_uv))
              *smoothstep(1056.,1150.,atlas.y)*(1.-smoothstep(1490.,1660.,atlas.y));
        // Fan back from the jaw and down toward the chin.
        vec3 flow=TANGENT*sign(atlas.x-768.)*.84-BINORMAL*.67;
        sweep=mix(sweep,flow,fringe);
        reach=mix(reach,1.63,fringe);
        coverage=max(coverage,fringe);
    }
    chin=0.;
    if(face_coat && (chin_coat || (jaw_underfur && !tail_coat)) && flank_coat){
        // Taper below the mouth, stopping before the cheek locks.
        float col=abs(atlas.x-768.)/46.3125;
        float skin=1.-step(.004,abs(col-round(col)));
        // Only lift the regular head grid. The finer meshes use 104
        // and 64 columns and have separate, off-grid tapered tufts.
        if(!chin_coat){
            vec2 grids=col*vec2(3.25,2.);
            vec2 error=abs(grids-round(grids));
            skin=1.-step(.00005,min(error.x,error.y));
        }
        chin=skin*smoothstep(1056.,1072.,atlas.y)*(1.-smoothstep(1142.,1167.,atlas.y))
            *(1.-smoothstep(4.2,8.2,col));
        vec3 flow=-BINORMAL*.97+TANGENT*clamp((atlas.x-768.)*.005,-.94,.94);
        sweep=mix(sweep,flow,chin);
        reach=mix(reach,chin_coat ? .35 : .26,chin);
        coverage=max(coverage,chin);
    }
    ankle=0.;
    if(face_coat && flank_coat && ankle_coat && root.y<.315){
        bool claw=atlas.x>1135. && atlas.x<1210. && atlas.y>330. && atlas.y<410. && root.y<.06;
        if(!claw){
            ankle=smoothstep(.006,.016,root.y)*(1.-smoothstep(.176,.315,root.y));
            float wrist=smoothstep(.04,.095,root.y);
            vec3 flow=mix(vec3(1.06,-.55,0.),vec3(.12,-1.13,0.),wrist);
            sweep=mix(sweep,flow,ankle);
            reach=mix(reach,.18+.23*wrist,ankle);
            coverage=max(coverage,ankle);
        }
    }
    if(tiger_ruff && whisker_pad_coat){
        float pad=pad_mask(atlas);
        float slope=clamp((atlas.y-1350.)*.0024,-.43,.19);
        sweep=mix(sweep,TANGENT*sign(atlas.x-768.)*1.27+BINORMAL*slope,pad);
        reach=mix(reach,.15+.16*smoothstep(65.,215.,abs(atlas.x-768.)),pad);
        coverage=max(coverage,pad);
    }
    socket_fur=0.;
    if(face_coat && flank_coat && lid_coat && root.x>.68){
        vec2 mm=socket_mm(root);
        float extent=length(mm*vec2(.87,1.));
        float zone=smoothstep(8.,14.,extent)*(1.-smoothstep(23.,39.,extent));
        // Only front rows of the fold. Corner details and guard hairs
        // also use this atlas patch but have different row coordinates.
        vec3 rows=abs(vec3(atlas.y)-vec3(139.,146.29,154.39));
        bool fold=atlas.x>24. && atlas.x<196. && min(min(rows.x,rows.y),rows.z)<.0002;
        // LOD1 has four nearby neck vertices on a separate UV island.
        bool cheek=atlas.y>1400. && atlas.y<1800. && abs(atlas.x-768.)<255.;
        if(fold || cheek){
            socket_fur=zone;
            if(fold) socket_fur*=1.-smoothstep(151.,161.,atlas.y);
            reach=mix(reach,.15,socket_fur);
            sweep=mix(sweep,vec3(0.),socket_fur);
            coverage=max(coverage,socket_fur);
        }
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
    // The two carnivore atlases have four-sided whiskers on a separate UV strip.
    // The innermost coat layer carries a faint edge when a shaft is
    // narrower than one pixel. Use the animated normal and camera depth.
    filament=0.;
    if(whisker_filter && (face_coat || tiger_ruff) && layer<.25 && root.x>(tiger_ruff ? .90 : .72) &&
       abs(atlas.x-236.)<4.1 && abs(atlas.y-69.)<23.1){
        float t=clamp((atlas.y-49.)/40.,0.,1.);
        float depth=(PROJECTION_MATRIX*MODELVIEW_MATRIX*vec4(VERTEX,1.)).w;
        float pixel=2.*depth/(VIEWPORT_SIZE.x*PROJECTION_MATRIX[0][0]);
        float radius=tiger_ruff ? .00053*(1.-.94*t) : .00036*pow(1.-.92*t,1.16);
        float width=radius/max(pixel,.000001);
        float grow=max(.0,.92-width);
        VERTEX+=NORMAL*min(tiger_ruff ? .0018 : .0012,pixel*grow);
        float fade=tiger_ruff ? 1.-smoothstep(.0015,.0038,pixel) : 1.-smoothstep(.001,.0026,pixel);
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
    nape_fur=0.;
    if(face_coat && flank_coat && nape_coat && atlas.y>1100.){
        // Only the head grid and upper neck. The off-grid cheek locks
        // have their own geometry and the ear cups use a separate chart.
        vec2 col=abs(atlas.x-768.)*vec2(104.,64.)/1482.;
        vec2 error=abs(col-round(col));
        float skin=atlas.x>=1542. ? 1. : 1.-step(.00005,min(error.x,error.y));
        nape_fur=skin*smoothstep(.42,.511,root.x)*(1.-smoothstep(.59,.667,root.x))
                 *smoothstep(.743,.802,root.y)*(1.-smoothstep(.063,.113,abs(root.z)));
        // Vertices closing the crown have separate UVs for each fan
        // triangle. Include the whole cap to avoid radial streaks.
        float crown=smoothstep(.51,.56,root.x)*smoothstep(.920,.947,root.y)*(1.-smoothstep(.655,.690,root.x))
                    *(1.-smoothstep(.048,.091,abs(root.z)));
        nape_fur=max(nape_fur,crown);
        vec3 flow=vec3(-.98,-1.12,root.z*3.2);
        sweep=mix(sweep,flow,nape_fur);
        reach=mix(reach,.276,nape_fur);
        coverage=max(coverage,nape_fur);
    }
    if(face_coat && short_mantle && atlas.x>=1542.){
        // Reduce the gap between layers at the spine. Keep the lateral
        // markings and the longer hair over the tail at their full length.
        float spine=smoothstep(155.,221.,side)*smoothstep(-.55,-.35,root.x)
                    *(1.-smoothstep(.35,.56,root.x));
        reach*=1.-.39*spine;
        sweep*=1.+.32*spine;
    }
    sweep=mix(sweep,vec3(-.94,-1.37,.72*root.z),bib_flow);
    reach=mix(reach,1.13,bib_flow);
    sweep-=NORMAL*dot(sweep,NORMAL);
    if(face_coat && tail_coat && guard_grain){
        // Coarse cheek triangles can carry a long fringe across the far eye.
        float stop=smoothstep(.646,.722,root.x)*smoothstep(.702,.748,root.y);
        reach*=1.-.94*stop;
    }
    if(filament==0.) VERTEX+=coverage*layer*length_m*(1.-.48*pinna)*reach*(NORMAL+sweep*(.62+.44*layer));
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
// Interpolate adjacent noise slices to keep both sides of the rounded
// limb in focus, including places where a planar projection goes edge-on.
float fiber_volume(vec3 p){
    float slice=floor(p.z);
    vec2 offset=vec2(17.,43.);
    return .5+1.19*(mix(noise2(p.xy+offset*slice),noise2(p.xy+offset*(slice+1.)),
                    smoothstep(0.,1.,fract(p.z)))-.5);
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
    if(pinna>0.){
        float row=p.y-(p.y>250. ? 272. : 20.);
        float arc=p.x+layer*.95*sin(.33*p.x+row*.29)+.87*sin(row*.18+p.x*.23)+2.7*sin(row*.062+p.x*.044)+.39*sin(row*.47+p.x*.81);
        st=vec2(arc,row);
        cell=st*vec2(2.15,.24);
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
    // A view along the spine can project dozens of dorsal hairs into
    // one pixel. Filter across the strands separately from their length.
    if(face_coat && filter_back && p.x>=1542.){
        vec2 span=(abs(dx)+abs(dy))*2048.;
        float fine=length(span*vec2(1.35,.14));
        float broad=length(span*vec2(.31,.046));
        float ridge=smoothstep(144.,225.,abs(p.x-1792.));
        seed=mix(seed,.5,ridge*smoothstep(.55,2.1,fine));
        tuft=mix(tuft,.5,ridge*smoothstep(.65,2.45,broad));
    }
    if(tiger_ruff && flank>0.){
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
    if(face_coat && flank>0.){
        // Turn the grain down the upper limbs and vary the clumps on each side.
        float x=root.x*1000.;
        float y=(root.y-.42*abs(root.z))*1000.;
        float limb=smoothstep(126.,342.,abs(x))*(1.-smoothstep(357.,680.,y));
        float side=sign(root.z)*37.;
        float arc=y-.44*x+1.66*sin(.057*x+.04*y+side)+.39*sin(.26*x+.31*y);
        float fall=x-.34*y+1.23*sin(.05*y+.071*x+side)+.41*sin(.36*y-.28*x);
        vec2 across=vec2(arc+layer*.94*sin(.24*x+.14*y),x+side);
        vec2 down=vec2(fall+layer*.76*cos(.18*y-.11*x),y+side);
        float hair=mix(noise2(across*vec2(1.53,.137)),noise2(down*vec2(1.68,.175)),limb);
        float clump=mix(noise2(across*vec2(.26,.065)),noise2(down*vec2(.31,.071)),limb);
        float visible=1.-smoothstep(.86,3.35,footprint);
        float m=smoothstep(.0,.51,flank);
        seed=mix(seed,mix(.5,hair,visible),m);
        tuft=mix(tuft,mix(.5,clump,.35+.65*visible),m);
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
    if(rump>0.){
        // Follow the hindquarters down and out around the tail base.
        vec3 q=root*1000.;
        float arc=q.z*(1.+.0031*(q.y-525.))-.34*q.x;
        float along=q.y+.38*q.x;
        arc+=1.4*sin(.061*arc+.073*along)+.55*sin(.31*arc+.16*along);
        arc+=layer*.87*sin(.18*arc+.16*along);
        vec2 fibres=vec2(arc,along);
        float visible=1.-smoothstep(.91,3.9,footprint);
        float w=smoothstep(0.,.72,rump);
        seed=mix(seed,mix(.5,noise2(fibres*vec2(1.49,.108)),visible),w);
        tuft=mix(tuft,noise2(fibres*vec2(.29,.056)),w*(.54+.46*visible));
    }
    if(brush>0.){
        // Blend two projections of the rest-space shaft without an angle seam.
        vec3 q=root*1000.;
        float center=604.+.21*min(0.,q.x+946.)+.14*max(0.,q.x+790.);
        float y=q.y-center;
        float arc=y+.28*q.z+1.67*sin(.059*q.x+.091*q.z)+.43*cos(.28*q.x+.13*y);
        float side=q.z+.19*y+1.33*sin(.069*q.x+.123*y)+.45*sin(.23*q.x+.17*q.z);
        float top=smoothstep(0.,32.,abs(y)-abs(q.z)+14.);
        float bend=noise2(vec2(q.x*.07,(y+q.z)*.23))-.5;
        arc+=bend*1.8+layer*1.64*sin(.31*y+.18*q.x);
        side+=bend*1.8+layer*1.67*cos(.26*q.z+.12*q.x);
        float grain=mix(noise2(vec2(arc*1.82,q.x*.129)),noise2(vec2(side*1.84,q.x*.133)),top);
        float clump=mix(noise2(vec2(arc*.38,q.x*.048)),noise2(vec2(side*.38,q.x*.048)),top);
        if(join_coat){
            float end_weight=1.-smoothstep(-1082.,-1024.,q.x);
            float curl=.62*sin(.093*q.z+.07*y)+.41*sin(.19*q.z-.11*y);
            vec2 end_uv=vec2(q.z+.22*y+curl+.32*layer,y-.26*q.x);
            grain=mix(grain,noise2(end_uv*vec2(1.3,.34)),end_weight);
            clump=mix(clump,noise2(end_uv*vec2(.34,.09)),end_weight);
        }
        seed=mix(grain,.5,smoothstep(1.35,5.,footprint));
        tuft=mix(clump,.5,smoothstep(4.,9.,footprint));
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
    float muzzle_mix=0.;
    float short_grain=0.;
    if(muzzle>0.){
        // Sample in rest millimeters so steep changes in UV scale near
        // the nose do not stretch the fibers or make them slide.
        float along=(root.y-root.x)*707.1;
        float across=root.z*1000.+clamp(root.z*44.,-1.,1.)*max(0.,.784-root.y)*690.;
        across*=1.-.0031*along;
        across+=.41*sin(.22*across+.114*along)+.19*sin(.51*across+.23*along);
        across+=.32*layer*sin(.26*across-.077*along);
        vec2 grain=vec2(across,along);
        if(guard_grain){
            // Fan outward from the midline as the nasal bridge widens.
            // The wider locks remain visible after individual hairs fade.
            vec3 mm=root*1000.;
            float s=(mm.y-mm.x)*.7071;
            float a=mm.z*(1.-.0051*s);
            a+=.78*sin(.094*s+.16*a)+.29*sin(.28*s-.32*a+layer);
            float fine=noise2(vec2(1.85*a,.39*s));
            float locks=noise2(vec2(.62*a,.145*s));
            float weight=1.-smoothstep(.29,.96,footprint);
            short_grain=mix(locks,fine,.74*weight)-.5;
            short_grain*=smoothstep(1415.,1436.,p.y)*(1.-smoothstep(1550.,1640.,p.y))
                *(1.-smoothstep(65.,143.,abs(p.x-768.)))*(1.-smoothstep(.84,2.1,footprint));
        }
        float fade=1.-smoothstep(.38,1.64,footprint);
        muzzle_mix=smoothstep(0.,.71,muzzle);
        seed=mix(seed,mix(.5,noise2(grain*vec2(2.8,.34)),fade),muzzle_mix);
        tuft=mix(tuft,mix(.5,noise2(grain*vec2(.91,.16)),.32+.68*fade),muzzle_mix);
    }
    if(fringe>0.){
        float along=abs(p.x-768.);
        float row=p.y+.62*along;
        row+=2.2*sin(.058*along+.041*p.y)+.68*sin(.16*along+.21*p.y);
        row+=.89*sin(.29*along+.164*p.y)+layer*2.61*sin(.094*p.y+.11*along);
        float fade=1.-smoothstep(.55,2.9,footprint);
        vec2 grain=vec2(row,along);
        seed=mix(seed,mix(.5,noise2(grain*vec2(1.12,.084)),fade),fringe);
        tuft=mix(tuft,noise2(grain*vec2(.23,.035)),fringe);
    }
    if(ankle>0.){
        vec3 mm=root*1000.;
        float wrist=smoothstep(40.,95.,mm.y);
        float along=mm.x-mm.y;
        float across=mm.z+.49*mm.x+.34*mm.y;
        across+=.35*sin(.24*along+.09*mm.z)+.16*sin(.42*along+.32*mm.z);
        across+=.32*layer*sin(.2*mm.x+.26*mm.z);
        float fade=1.-smoothstep(.4,1.9,footprint);
        float hair=noise2(vec2(across*2.12,along*mix(.32,.135,wrist)));
        float clump_value=noise2(vec2(across*.57,along*.077));
        if(wrist_flow){
            // Crossfade two fields with constant strand lengths. Scaling
            // the whole coordinate by height compresses the rear wrist.
            float z=abs(mm.z)-94.;
            float x=mm.x-(mm.x>0. ? 388. : -395.);
            float t=x-.54*mm.y;
            float arc=z+.071*mm.y+.25*sin(.18*t+.21*z)+.19*layer*sin(.24*t);
            float shaft=x+.09*mm.y+.39*sin(.13*mm.y+.11*z);
            float transverse=z+.31*sin(.21*mm.y+.12*x+layer);
            vec3 toes=vec3(arc,t,.54*x+mm.y);
            vec3 shin_coord=vec3(transverse,mm.y,shaft);
            float foot_hair=fiber_volume(toes*vec3(2.13,.31,1.64));
            float shin_hair=fiber_volume(shin_coord*vec3(1.88,.203,1.89));
            float foot_lock=fiber_volume(toes*vec3(.65,.109,.52));
            float shin_lock=fiber_volume(shin_coord*vec3(.51,.071,.53));
            float blend=smoothstep(34.,86.,mm.y+4.*(foot_lock-.5));
            float retain=inversesqrt(blend*blend+(1.-blend)*(1.-blend));
            hair=.5+retain*(mix(foot_hair,shin_hair,blend)-.5);
            clump_value=mix(foot_lock,shin_lock,blend);
        }
        seed=mix(seed,mix(.5,hair,fade),ankle);
        tuft=mix(tuft,mix(.5,clump_value,.4+.6*fade),ankle);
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
    if(nape_fur>0.){
        // Fan out from the midline and continue down the nape across
        // both head UV borders. Use millimeters in the resting pose.
        vec3 q=root*1000.;
        float t=q.y+.7*q.x-1240.;
        float arc=q.z*(1.+.0018*t)+1.24*sin(.074*t+.086*q.z);
        arc+=.51*sin(.21*t-.17*q.z)+.26*sin(.36*t+.35*q.z+layer);
        float fine=noise2(vec2(arc*1.63,t*.18));
        float clump=noise2(vec2(arc*.39,t*.061));
        float fade=1.-smoothstep(.46,1.83,footprint);
        seed=mix(seed,mix(.5,fine,fade),nape_fur);
        tuft=mix(tuft,mix(.5,clump,.42+.58*fade),nape_fur);
    }
    float height=.38*tuft+.62*seed;
    float blur=clamp(.15*length((abs(dx)+abs(dy))*vec2(2764.8,286.72)),.06,.36);
    if(facial>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*1536.),.05,.42);
    if(pinna>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*vec2(4403.,492.)),.075,.39);
    if(lining>0.) blur=clamp(.13*length((abs(dx)+abs(dy))*vec2(400.,2847.)),.06,.4);
    if(flank>0.) blur=mix(blur,clamp(.16*footprint,.06,.46),smoothstep(.0,.53,flank));
    if(shin>0.) blur=mix(blur,clamp(.17*footprint,.06,.41),shin);
    if(paw>0.) blur=clamp(.18*footprint,.055,.43);
    if(rump>0.) blur=mix(blur,clamp(.16*footprint,.06,.46),rump);
    if(brush>0.) blur=clamp(.12*footprint,.06,.34);
    if(bridge_fur>0.) blur=mix(blur,clamp(.23*footprint,.09,.43),bridge_mix);
    if(muzzle>0.) blur=mix(blur,clamp(.23*footprint,.083,.42),muzzle_mix);
    if(ankle>0.) blur=mix(blur,clamp(.21*footprint,.075,.43),ankle);
    if(velvet>0.) blur=mix(blur,clamp(.22*footprint,.09,.43),velvet);
    if(nape_fur>0.) blur=mix(blur,clamp(.18*footprint,.07,.45),nape_fur);
    float cut=.11+.65*layer+.24*(1.-coverage);
    float opacity=smoothstep(cut-blur,cut+blur,height);
    vec3 pigment=textureGrad(coat,UV,dx,dy).rgb*COLOR.rgb;
    ALBEDO=pigment*(.82+.12*layer+.22*seed);
    float grazing=1.-abs(dot(NORMAL,VIEW));
    ALPHA=opacity*coverage*(.22+.62*grazing);
    // Keep the five raised layers from reading as horizontal bands.
    ALPHA*=1.-saddle*smoothstep(.48,.97,grazing)*(.24+.74*layer);
    if(face_coat && filter_back && p.x>=1542.){
        // Fade the outer shells at the horizon to avoid parallel outlines.
        float edge=smoothstep(.63,.98,grazing)*smoothstep(144.,225.,abs(p.x-1792.));
        ALPHA*=1.-edge*(.18+.72*layer);
        if(short_mantle){
            // The inside layers are visible in the shallow dip between
            // hip and shoulder. Thin them before they cross the horizon.
            float hollow=smoothstep(-.47,-.24,root.x)*(1.-smoothstep(.19,.41,root.x));
            ALPHA*=1.-.79*hollow*smoothstep(.56,.96,grazing)*smoothstep(144.,225.,abs(p.x-1792.));
        }
    }
    if(facial>0.){
        ALBEDO=pigment*(.53+.14*layer+.66*seed+.13*tuft);
        ALPHA*=face_mask(p)*.84;
    }
    if(pinna>0.){
        ALBEDO=pigment*(.70+.30*layer+.38*seed+.12*tuft);
        ALPHA=opacity*pinna*(.36+.53*grazing);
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
    if(tiger_ruff && flank>0.){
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
    if(face_coat && flank>0.){
        float m=smoothstep(.0,.70,flank);
        ALBEDO=mix(ALBEDO,pigment*(.24+.26*layer+.98*seed+.25*tuft),m);
        ALPHA=mix(ALPHA,opacity*flank*(.53+.38*grazing),m);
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
    if(underside>.001){
        // Carry markings across the midline without mirroring the atlas.
        vec3 q=root*1000.;
        float axis=q.x-.28*(q.y-411.);
        float lateral=q.z+.77*sin(.075*axis+.069*q.z)+.48*layer*sin(.21*q.z);
        float depth=q.y+.25*min(q.x,0.)+.76*sin(.081*q.z+.033*q.x);
        vec3 comb=vec3(lateral,depth,axis);
        float lock=fiber_volume(comb*vec3(.38,.32,.055));
        float hair=fiber_volume(comb*vec3(1.57,1.43,.149));
        if(thigh>.001){
            // Use a second volume instead of rotating the coordinates
            // through the fold, which would pinch the grain at the bend.
            float crosswise=q.x-.18*(q.y-366.)+.92*sin(.079*q.y+.053*q.z);
            vec3 drop=vec3(crosswise,q.z+.7*sin(.047*q.y+.023*q.x),q.y+.18*q.x);
            float down_lock=fiber_volume(drop*vec3(.36,.34,.062));
            float down_hair=fiber_volume(drop*vec3(1.52,1.41,.172));
            hair=mix(hair,down_hair,thigh);
            lock=mix(lock,down_lock,thigh);
        }

        float fade=1.-smoothstep(.6,3.3,footprint);
        float grain=.68*mix(.5,hair,fade)+.32*lock;
        float spot=fiber_volume((q+vec3(.27*q.z,.0,-.19*q.x))*vec3(.016,.018,.022));
        float edge=spot+.16*(lock-.5)+.08*(hair-.5);
        vec3 marking=mix(vec3(.072,.047,.034),vec3(.414,.355,.292),smoothstep(.28,.76,edge));
        float rear_mix=thigh_coat ? smoothstep(171.,302.,-q.x) : 0.;
        // Let pale patches show through at the inside of each thigh.
        float pale=rear_mix*smoothstep(18.,55.,abs(q.z))*(1.-smoothstep(368.,488.,q.y));
        marking=mix(marking,vec3(.78,.707,.624),pale*smoothstep(.29,.68,edge)*.68);
        vec3 dye=mix(textureLod(coat,UV,3.45).rgb,marking,.38+.41*rear_mix-.21*pale)*COLOR.rgb;
        float tips=smoothstep(.085+.61*layer,.35+.61*layer,grain);
        ALBEDO=mix(ALBEDO,dye*(.42+.20*layer+.94*grain),underside);
        ALPHA=max(ALPHA,underside*max(.94*(1.-smoothstep(.18,.48,layer)),tips*(.63+.22*grazing)));
    }
    if(elbow>.001){
        // Keep the short hairs in skin coordinates across the compressed
        // atlas on the inner foreleg. Bend the clumps around the elbow.
        vec3 mm=root*1000.;
        float side=sign(mm.z);
        float x=mm.x-316.;
        float y=mm.y-378.;
        float z=abs(mm.z)-63.;
        float arc=x-.16*y+.0012*y*y+.92*sin(.11*y+.048*x+side);
        float around=z+.84*sin(.072*y+.083*x)+.27*layer*sin(.31*x);
        vec3 shaft=vec3(arc,around,y+.22*x+side*29.);
        float fibre=fiber_volume(shaft*vec3(1.64,1.72,.129));
        float lock=fiber_volume(shaft*vec3(.32,.39,.052));
        float fade=1.-smoothstep(.64,3.1,footprint);
        float hair=mix(.5,fibre,fade);
        float strand=.68*hair+.32*lock;
        vec3 field=vec3(x+.36*y,z,y-.27*x)+side*vec3(37.,13.,29.);
        float patch_value=fiber_volume(field*vec3(.036,.033,.027));
        float pattern=patch_value+.14*(lock-.5)+.07*(hair-.5)+.15*smoothstep(10.,91.,y);
        vec3 sable=mix(vec3(.037,.024,.021),vec3(.71,.644,.551),smoothstep(.36,.61,pattern));
        vec3 local=textureLod(coat,UV,3.3).rgb;
        vec3 fur=mix(local,sable,.41)*COLOR.rgb;
        float tip=smoothstep(.11+.61*layer,.39+.61*layer,strand);
        ALBEDO=mix(ALBEDO,fur*(.36+.22*layer+1.03*strand),elbow);
        ALPHA=max(ALPHA,elbow*max(.92*(1.-smoothstep(.16,.46,layer)),tip*(.67+.21*grazing)));
    }
    if(rump>0.){
        // A feathered ivory blaze surrounded by warm sable hairs. Rest
        // coordinates keep it continuous across the rear and leg UV cuts.
        vec3 q=root*1000.;
        float rim=q.y-526.+.0022*q.z*q.z+6.*sin(.083*q.z+.033*q.x);
        float band=1.-smoothstep(17.,43.,abs(rim+13.*(tuft-.5)+7.*(seed-.5)));
        vec3 sable=mix(vec3(.094,.061,.046),vec3(.59,.399,.239),smoothstep(512.,580.,q.y));
        vec3 marking=mix(sable,vec3(.88,.824,.746),band)*COLOR.rgb;
        vec3 fur=mix(pigment,marking,.40*rump);
        ALBEDO=mix(ALBEDO,fur*(.23+.21*layer+.88*seed+.32*tuft),rump);
        ALPHA=max(ALPHA,rump*opacity*(.57+.22*grazing));
    }
    if(brush>0.){
        ALBEDO=pigment*(.48+.10*layer+.43*seed+.20*tuft);
        if(join_coat){
            float end_weight=1.-smoothstep(-1.074,-.988,root.x);
            ALBEDO=mix(ALBEDO,pigment*(.34+.23*layer+.68*seed+.16*tuft),end_weight);
        }
        float cover=smoothstep(.19+.46*layer-blur,.19+.46*layer+blur,height);
        float strand=noise2(vec2(root.x*246.,(root.y+.63*root.z)*1312.));
        ALPHA=cover*brush*(.52+.26*grazing)*mix(1.,strand,smoothstep(.2,.78,grazing));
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
    if(muzzle>0.){
        vec3 hair=pigment*(.49+.16*layer+.65*seed+.17*tuft);
        hair*=1.+(tail_coat ? .27 : .67)*short_grain;
        ALBEDO=mix(ALBEDO,hair,muzzle_mix);
        ALPHA=mix(ALPHA*step(.001,facial),opacity*muzzle_mask(p)*(.52+.29*grazing),muzzle_mix);
    }
    if(fringe>0.){
        float tips=smoothstep(.17,.78,.63*seed+.37*tuft-.16*layer);
        float alpha=tips*(.095+.88*grazing*grazing);
        ALPHA=mix(ALPHA,alpha,fringe);
        ALBEDO=mix(ALBEDO,pigment*(.39+.25*layer+.75*seed+.21*tuft),fringe);
    }
    if(chin>0.){
        // Curve the grain down the sides of the chin in rest space.
        vec3 mm=root*1000.;
        float along=mm.x+.53*mm.y;
        float crosswise=mm.z+.13*sin(.27*along+.15*mm.z)+.12*sin(.71*mm.z);
        float grain=noise2(vec2(1.55*crosswise,1.73*along+.57*crosswise));
        float locks=noise2(vec2(.28*crosswise,.73*along));
        float fade=1.-smoothstep(.34,1.45,footprint);
        float growth=.78*grain+.22*locks;
        float alpha=mix(.22*(1.-layer),smoothstep(.43+.19*layer,.74+.19*layer,growth),fade);
        ALPHA=mix(ALPHA,alpha*(.18+.64*grazing),chin);
        ALBEDO=mix(ALBEDO,pigment*(.32+.19*layer+.84*growth),chin);
    }
    if(ankle>0.){
        // Use the posed height for the warm ground bounce and contact shade.
        float h=max(0.,(INV_VIEW_MATRIX*vec4(VERTEX,1.)).y);
        float contact=exp(-h/.036);
        float bounce=exp(-h/.114);
        vec3 falloff=(1.-.54*contact)*mix(vec3(1.),vec3(1.04,.84,.66),bounce);
        vec3 hair=pigment*falloff*(.29+.16*layer+.77*seed+.19*tuft);
        ALBEDO=mix(ALBEDO,hair,ankle);
        float lower=opacity*(.55+.29*grazing)*ankle;
        if(join_coat && flank>0.){
            ALPHA=max(ALPHA,lower);
        }else{
            ALPHA=mix(ALPHA,lower,smoothstep(.0,.5,ankle));
        }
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
    if(socket_fur>.001){
        vec2 mm=socket_mm(root);
        float x=mm.x,y=mm.y;
        float arc=y-.27*x+.007*x*x+.21*sin(.38*x+.15*y)+.11*sin(.88*x+.61*y);
        arc+=.33*(noise2(mm*.38)-.5)+.16*(noise2(mm*.83)-.5);
        arc+=.115*layer*sin(.61*x+.38*y);
        float fade=1.-smoothstep(.12,.72,footprint);
        float guard=mix(.5,noise2(vec2(4.84*arc,1.14*x+.28*y)),fade);
        float clump=noise2(vec2(1.61*arc,.54*x+.29*y));
        float fiber=.68*guard+.32*clump;
        // Quadratic fit to the head UVs within 32 mm of the socket.
        float u=129.78+1.925*x-.123*y+.00537*x*x-.00122*x*y+.0101*y*y;
        vec2 uv_skin=vec2(768.+sign(root.z)*u,1637.32+.451*x+3.342*y)/2048.;
        vec3 skin=textureGrad(coat,uv_skin,dFdx(uv_skin),dFdy(uv_skin)).rgb;
        float amount=socket_fur;
        if(p.y<168.){
            float taper=1.-smoothstep(151.,160.,p.y);
            amount*=taper;
            ALPHA*=taper;
        }
        vec3 hair=skin*(.47+.115*layer+.67*guard+.19*clump);
        float visible=smoothstep(.04+.69*layer,.22+.69*layer,fiber);
        ALBEDO=mix(ALBEDO,hair,amount);
        ALPHA=max(ALPHA,visible*amount*(.68+.23*grazing));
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
    if(nape_fur>0.){
        float shade=smoothstep(.023,.077,abs(root.z))*smoothstep(.805,.893,root.y);
        float apex=smoothstep(.925,.949,root.y)*(1.-smoothstep(.048,.084,abs(root.z)));
        vec3 color=mix(pigment,vec3(.708,.585,.408)*COLOR.rgb,apex);
        vec3 fur=color*(.631+.094*layer+.315*seed+.194*tuft)*(1.-.25*shade);
        ALBEDO=mix(ALBEDO,fur,nape_fur);
        ALPHA=max(ALPHA,opacity*nape_fur*(.59+.16*grazing)*(1.-.64*layer*grazing));
        ALPHA=max(ALPHA,apex*nape_fur*(1.-smoothstep(.19,.52,layer))*.91);
    }
    if(filament>0.){
        ALBEDO=tiger_ruff ? vec3(.76,.68,.54) : vec3(.039,.028,.022);
        ALPHA=filament;
    }
    ROUGHNESS=.86;
    SPECULAR=.15;
}
