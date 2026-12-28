
var use_skin_levels := true

func capture():
    var bounce=lighting.get_child(1)
    set_process(false)
    set_process_unhandled_input(false)
    var mode=JavaScriptBridge.eval("window.mode",true)
    var count=int(JavaScriptBridge.eval("window.count",true))
    perspective=mode in ["dogridge","saddle","backcoat","catdepth","understory","show","light","lens","dust","soledust","dogsoil","elesoil","shaftskin","shinwrinkle","eargrain","backhide","hiphide","armhide","earshade"]
    if not perspective: update_view()
    cinematic=mode=="show"
    if mode=="eye":
        ui.visible=false
        idle=true
        select()
        sun.light_energy=.77
    var bone=rig.find_bone("head")
    var step_speed=1.
    for frame in count:
        if mode=="saddle":
            var half=count/2
            var j=frame%half
            var split=54
            if j==0:
                index=1
                ui.visible=false
                idle=false
                use_skin_levels=frame>=half
                select()
                var mat=surface.mesh.surface_get_material(0)
                print("Color levels ",mat.albedo_texture.get_image().get_mipmap_count()," normal ",mat.normal_texture.get_image().get_mipmap_count())
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("dorsal_filter",frame>=half)
                    shell=shell.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.39,1.038,0.)
            var a=-.41-.81*phase if not idle else 1.18+.22*sin(phase*TAU)
            camera.size=.81
            var radius=RANGE_WIDTHS*3.76
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/radius))
            camera.look_at_from_position(center+Vector3(sin(a),.048,cos(a)).normalized()*radius,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/3.76)
            backdrop.material.set_shader_parameter("rise",(center.y/3.76-.18)*1.6)
            update_ground(3.76)
        elif mode=="dogridge":
            var half=count/2
            var j=frame%half
            var split=24 if half==120 else 4
            if j==0:
                index=2
                ui.visible=false
                idle=false
                use_skin_levels=frame>=half
                select()
                var mat=surface.mesh.surface_get_material(0)
                print("Color levels ",mat.albedo_texture.get_image().get_mipmap_count()," normal ",mat.normal_texture.get_image().get_mipmap_count())
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("short_mantle",frame>=half)
                    shell=shell.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.08,.737,0.)
            var a=-.34-.83*phase if not idle else 1.12+.19*sin(phase*TAU)
            camera.size=.56
            var radius=RANGE_WIDTHS*2.89
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/radius))
            camera.look_at_from_position(center+Vector3(sin(a),.048,cos(a)).normalized()*radius,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/2.89)
            backdrop.material.set_shader_parameter("rise",(center.y/2.89-.18)*1.6)
            update_ground(2.89)
        elif mode=="backcoat":
            var half=count/2
            var j=frame%half
            var split=24 if half==120 else 4
            if j==0:
                index=2
                ui.visible=false
                idle=false
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("filter_back",frame>=half)
                    shell=shell.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.08,.737,0.)
            var a=.25+.66*phase if not idle else .98+.28*sin(phase*TAU)
            camera.size=.56
            var radius=RANGE_WIDTHS*2.89
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/radius))
            camera.look_at_from_position(center+Vector3(sin(a),.048,cos(a)).normalized()*radius,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/2.89)
            backdrop.material.set_shader_parameter("rise",(center.y/2.89-.18)*1.6)
            update_ground(2.89)
        elif mode in ["catdepth","understory"]:
            var span=count/2
            var j=frame%span
            if j==0:
                index=1
                ui.visible=false
                idle=false
                distance=0.
                select()
                if mode=="catdepth":
                    eye_pass.next_pass.set_shader_parameter("limb_gain",float(frame>=span))
                else:
                    backdrop.material.set_shader_parameter("shared_sun",frame>=span)
            if j==54: toggle_idle()
            _process(1./30.)
            var center=Vector3(-.30,.22,0.)
            var a=.32*sin(TAU*j/span)
            camera.size=2.35 if mode=="catdepth" else 2.74
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/(RANGE_WIDTHS*3.76)))
            camera.look_at_from_position(center+Vector3(sin(a),.205,cos(a)).normalized()*RANGE_WIDTHS*3.76,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/3.76)
            backdrop.material.set_shader_parameter("rise",(center.y/3.76-.18)*1.6)
            backdrop.material.set_shader_parameter("pan",-1.80*a/TAU)
            update_ground(3.76)
        elif mode in ["dogsoil","elesoil"]:
            var span=count/2
            var j=frame%span
            var dog=mode=="dogsoil"
            var width=2.89 if dog else 8.56
            if j==0:
                index=2 if dog else 0
                ui.visible=false
                idle=false
                distance=0.
                select()
                if frame<span: backdrop.material.set_shader_parameter("savanna_width",0.)
            if j==48: toggle_idle()
            _process(1./30.)
            var center=Vector3(-.12,.093,0.) if dog else Vector3(.35,.32,0.)
            var a=.55*sin(TAU*j/span)
            camera.size=(1.96 if dog else 5.86)*lerpf(1.,.40,smoothstep(40.,110.,j))
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/(RANGE_WIDTHS*width)))
            camera.look_at_from_position(center+Vector3(sin(a),.14+.11*sin(PI*j/span),cos(a)).normalized()*RANGE_WIDTHS*width,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/width)
            backdrop.material.set_shader_parameter("rise",(center.y/width-.18)*1.6)
            backdrop.material.set_shader_parameter("pan",-1.80*a/TAU)
            update_ground(width)
        elif mode=="dust":
            var span=count/2
            var j=frame%span
            if j==0:
                index=2
                ui.visible=false
                idle=false
                distance=0.
                select()
                dust.visible=frame>=span
            if j==72: toggle_idle()
            if j==132: toggle_idle()
            _process(1./30.)
            var center=Vector3(-.12,.183,0.)
            var a=.32*sin(TAU*j/span)
            camera.size=1.96
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/(RANGE_WIDTHS*2.89)))
            camera.look_at_from_position(center+Vector3(sin(a),.088,cos(a)).normalized()*RANGE_WIDTHS*2.89,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/2.89)
            backdrop.material.set_shader_parameter("rise",(center.y/2.89-.18)*1.6)
            backdrop.material.set_shader_parameter("pan",-1.80*a/TAU)
            update_ground(2.89)
            if j in [71,131,span-1]:print("Dust ",j," impacts ",dust.landings," particles ",dust.particles.size())
        elif mode=="soledust":
            var span=count/2
            var j=frame%span
            if j==0:
                index=0
                ui.visible=false
                idle=false
                distance=0.
                select()
                dust.visible=frame>=span
            if j==102: toggle_idle()
            if j==180: toggle_idle()
            _process(1./30.)
            var center=Vector3(-.18,.41,0.)
            var a=.32*sin(TAU*j/span)
            camera.size=4.65
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/(RANGE_WIDTHS*8.56)))
            camera.look_at_from_position(center+Vector3(sin(a),.088,cos(a)).normalized()*RANGE_WIDTHS*8.56,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            backdrop.material.set_shader_parameter("pan",-1.80*a/TAU)
            update_ground(8.56)
            if j in [101,179,span-1]:print("Dust ",j," impacts ",dust.landings," particles ",dust.particles.size())
        elif mode=="lens":
            var which=(0 if frame<144 else (1 if frame<294 else 2)) if count==414 else frame/(count/3)
            var j=frame-[0,144,294][which] if count==414 else frame%(count/3)
            var split=[48,54,24][which] if count==414 else count/6
            var still=96 if count==414 else count/6
            if j==0:
                index=which
                ui.visible=false
                portrait=0.
                idle=false
                select()
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j-split)/still if idle else float(j)/split
            angle=(PI*1.54+2.70*smoothstep(0.,1.,phase)) if idle else .15+1.40*smoothstep(0.,1.,phase)
            portrait=smoothstep(.32,.86,phase) if idle else 0.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            backdrop.material.set_shader_parameter("offset",ANIMALS[index][5]*player.current_animation_length*phase/ANIMALS[index][6] if not idle else 0.)
            update_view()
        elif mode=="legsky":
            var span=count/6
            var j=frame%span
            if j==0:
                index=(frame/span)%3
                idle=false
                ui.visible=false
                distance=0.
                portrait=0.
                select()
                backdrop.material.set_shader_parameter("limb_strength",0. if frame<count/2 else .36)
            if j==span/2:
                idle=true
                play_clip(0)
            var phase=float(j%(span/2))/(span/2)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            angle=.24*sin(phase*TAU) if not idle else phase*TAU
            update_view()
            update_shadows()
        elif mode=="dapple":
            var j=frame%(count/2)
            if j==0:
                index=1
                idle=false
                portrait=0.
                distance=0.
                ui.visible=false
                select()
                eye_pass.next_pass.set_shader_parameter("strength",0. if frame<count/2 else 1.)
            if j==108:
                idle=true
                play_clip(0)
            angle=.22*sin(TAU*j/108.) if j<108 else .98*smoothstep(108.,196.,j)
            portrait=.77*smoothstep(108.,198.,j)
            update_view()
            _process(1./30.)
        elif mode=="joints":
            var j=frame%72
            if j==0:
                index=(frame/72)%3
                idle=false
                ui.visible=false
                distance=0.
                select()
                if frame<216:
                    grounder=preload("res://before_root.gd").new(animal,ANIMALS[index][0])
                player.seek(grounder.period*.5-.25,true)
                angle=-.14
                update_view()
            if j==6 or j==6+roundi(grounder.duration*2.4):
                toggle_idle()
            _process(1./24.)
        elif mode=="reverse":
            var j=frame%180
            if j==0:
                index=(frame/180)%3
                idle=false
                ui.visible=false
                distance=0.
                select()
                if frame<540:
                    grounder=preload("res://legacy_step.gd").new(animal,ANIMALS[index][0])
                angle=.28
                update_view()
            if j in [36,42,82,137,143]:
                toggle_idle()
            _process(1./30.)
        elif mode=="steps":
            var j=frame%180
            var legacy=frame<540
            if j==0:
                index=(frame/180)%3
                idle=false
                ui.visible=false
                step_speed=1.
                distance=0.
                select()
                angle=.08
                update_view()
            if j==36 or j==112:
                idle=not idle
                if legacy:
                    var clip=ANIMALS[index][4 if idle else 3]
                    player.get_animation(clip).loop_mode=Animation.LOOP_LINEAR
                    player.play(clip,.36)
                    player.advance(0.)
                    grounder.resolve()
                else:
                    play_clip(.36)
            if legacy:
                player.advance(1./30.)
                grounder.resolve()
                step_speed=move_toward(step_speed,0. if idle else 1.,1./10.8)
                distance+=step_speed*ANIMALS[index][5]*48./ANIMALS[index][6]
                backdrop.material.set_shader_parameter("offset",distance/1440.)
                update_shadows()
            else:
                _process(1./30.)
        elif mode in ["glint","clearing","brow","browmask","suntest","ambertest"] and count!=300:
            var moving=count==432
            var span=72 if moving else 12
            var j=frame%span
            if j==0:
                index=0 if mode in ["ambertest","suntest"] else (frame/span)%3
                ui.visible=false
                idle=true
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.5
            eye_pass.set_shader_parameter("sky_strength",0. if frame<3*span and count!=36 else 1.)
            if mode=="suntest":
                eye_pass.set_shader_parameter("sky_strength",1.)
                eye_pass.set_shader_parameter("curved_sky",frame>=span)
            if mode=="ambertest":
                eye_pass.set_shader_parameter("sky_strength",1.)
                eye_pass.set_shader_parameter("amber_gain",1. if frame>=span else 0.)
            if mode=="browmask" and j==0:
                var mask=ShaderMaterial.new()
                mask.shader=Shader.new()
                mask.shader.code="""shader_type spatial;
render_mode unshaded;
void fragment(){
    ALBEDO=length(UV*2048.-vec2(110.,73.))<45.?vec3(1.,0.,1.):vec3(0.);
}"""
                surface.material_override=mask
            if mode=="brow":
                eye_pass.set_shader_parameter("sky_strength",1.)
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("brow_coat",frame>=3*span)
                    shell=shell.next_pass
            if mode=="clearing":
                eye_pass.set_shader_parameter("sky_strength",1.)
                eye_pass.set_shader_parameter("clearing",0. if frame<3*span else 1.)
            var side=-1. if j<6 and not moving else 1.
            var t=[2.16,2.38,2.58][index] if j%2 else .53
            if moving:t=fposmod([2.16,2.38,2.58][index]+(j-36)/30.,player.current_animation_length)
            player.seek(t,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var anchor=[Vector3(1.89,2.556,.57*side),Vector3(1.024,1.111,.084*side),Vector3(.756,.837,.0778*side)][index]
            var center=xf*anchor
            var a=[.18,.64,1.1][(j%6)/2]+(.29 if index==0 else 0.)
            if moving:a=.75+.54*sin(TAU*j/72.)+(.28 if index==0 else 0.)
            camera.size=[.273,.156,.15][index]*(1.6 if moving else 1.)
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.04,side*sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="latitude":
            var j=frame%12
            if j==0:
                index=(frame/12)%3
                ui.visible=false
                idle=false
                select()
            if j==6:
                idle=true
                play_clip(0)
            player.seek(player.current_animation_length*float(j%6)/6.,true)
            rig.force_update_all_bone_transforms()
            portrait=1. if j>=6 else 0.
            angle=[.0,.67,1.42,2.27,-.45,-1.31,.35,.85,1.12,1.52,2.1,2.68][j]
            update_view()
            var env=get_viewport().world_3d.environment
            var run=frame/36
            backdrop.visible=run!=0
            shadows.visible=false
            if run==0:
                env.background_mode=Environment.BG_COLOR
                env.background_color=Color.MAGENTA
            else:
                env.background_mode=Environment.BG_CANVAS
            if run==1:
                bounce.visible=false
                env.adjustment_enabled=false
                env.tonemap_mode=Environment.TONE_MAPPER_LINEAR
            elif run==2:
                bounce.visible=true
                env.adjustment_enabled=true
                env.tonemap_mode=Environment.TONE_MAPPER_REINHARDT
        elif mode=="soil" and count==36:
            var j=frame%12
            if j==0:
                index=frame/12
                idle=true
                ui.visible=false
                select()
                player.seek(.37,true)
                rig.force_update_all_bone_transforms()
            portrait=1. if j>=6 else 0.
            angle=[PI-.01,PI,PI+.01,-PI-.01,-PI,-PI+.01][j%6]
            update_view()
            update_shadows()
        elif mode=="soil" and count==63:
            var j=frame%21
            if j==0:
                index=frame/21
                idle=true
                ui.visible=false
                select()
                player.seek(.37,true)
                rig.force_update_all_bone_transforms()
            angle=-1.5+.15*j
            distance=0.
            backdrop.material.set_shader_parameter("offset",0.)
            update_view()
        elif mode=="soil":
            var j=frame%(count/3)
            if j==0:
                index=frame/(count/3)
                idle=false
                ui.visible=false
                select()
            if j==count/6:
                idle=true
                play_clip(0)
            var t=float(j)/(count/3)
            angle=1.49*sin(t*TAU)
            update_view()
            _process(1./30.)
        elif mode=="focus":
            var j=frame%8
            if j==0:
                index=frame/8
                idle=true
                ui.visible=false
                select()
            var t=6.+j*.54
            player.seek(t-6.,true)
            rig.force_update_all_bone_transforms()
            portrait=smoothstep(6.2,9.65,t)
            angle=.20*sin(t*.88)+(1.36 if index==0 else 1.05)*smoothstep(6.,9.8,t)
            backdrop.material.set_shader_parameter("offset",6.1*ANIMALS[index][5]/ANIMALS[index][6])
            update_view()
        elif mode=="hidefit" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                lod=9 if frame<half else 0
                select()
                lod=0
                bone=rig.find_bone("head")
                sun.light_energy=.72

            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var sign_side=1. if not idle else -1.
            var center=Vector3(.68 if not idle else -1.05,1.737,0.)
            var a=.1+.48*sin(phase*TAU)
            camera.size=3.11
            camera.look_at_from_position(center+Vector3(sin(a),.1,sign_side*cos(a))*5.,center)
            backdrop.material.set_shader_parameter("offset",phase*1.8/8.56 if not idle else 0.)
            update_ground(8.56)
        elif mode=="cheekhide" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("cheek_gain",0.)
                bone=rig.find_bone("head")
                sun.light_energy=.72

            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var side=1. if j<split else -1.
            var a=1.13+.48*sin(TAU*phase)
            var center=xf*Vector3(1.983,2.30,.40*side)
            camera.size=1.32
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.09+.12*cos(TAU*phase),side*sin(a))*4.,center,xf.basis.y)
            update_shadows()
        elif mode=="jowl" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                lod=9 if frame<half else 0
                select()
                lod=0
                bone=rig.find_bone("head")
                sun.light_energy=.72

            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var side=1. if j<split else -1.
            var a=1.15+.69*sin(TAU*phase)
            var center=xf*Vector3(1.815,2.14,.37*side)
            camera.size=1.95
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.22+.23*cos(TAU*phase),side*sin(a))*4.,center,xf.basis.y)
            update_shadows()
        elif mode=="shaftskin" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("trunk_gain",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=-1. if idle else 1.
            var a=.69+.71*sin(phase*TAU)
            var i=rig.find_bone("trunk5")
            var xf=rig.global_transform*rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse()
            var center=xf*Vector3(2.339,1.65,0.)
            camera.size=1.31
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.046,side*sin(a)).normalized()*range_m,center,xf.basis.y)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_ground(8.56)
            backdrop.material.set_shader_parameter("offset",1.792*minf(j/float(split),1.)/8.56)
        elif mode=="shinwrinkle" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("shin_gain",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=1.31+.58*sin(phase*TAU) if not idle else -1.38+1.04*sin(phase*TAU)
            var i=rig.find_bone("hind-1lower" if not idle else "hind1lower")
            var xf=rig.global_transform*rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse()
            var center=xf*Vector3(-1.29,.659,.50 if not idle else -.50)
            camera.size=1.67
            var elevation=.082
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+Vector3(cos(a)*cos(elevation),sin(elevation),sin(a)*cos(elevation)).normalized()*range_m,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_ground(8.56)
            backdrop.material.set_shader_parameter("offset",1.792*minf(j/float(split),1.)/8.56)
        elif mode=="eargrain" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("ear_grain",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=1.04+.85*sin(phase*TAU) if not idle else -1.1-1.22*sin(phase*TAU)
            var i=rig.find_bone("body")
            var xf=rig.global_transform*rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse()
            var center=xf*Vector3(1.,2.54,1.) if not idle else xf*Vector3(1.11,2.54,-1.03)
            camera.size=2.65
            var elevation=.13+.17*cos(TAU*phase)
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+Vector3(cos(a)*cos(elevation),sin(elevation),sin(a)*cos(elevation)).normalized()*range_m,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_ground(8.56)
            backdrop.material.set_shader_parameter("offset",1.792*minf(j/float(split),1.)/8.56)
        elif mode=="backhide" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("ridge_gain",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=PI+.38*sin(phase*TAU) if not idle else PI+1.12*sin(phase*TAU)
            var i=rig.find_bone("body")
            var xf=rig.global_transform*rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse()
            var center=xf*Vector3(-1.77,2.759,0.) if not idle else xf*Vector3(-.68,2.975,0.)
            camera.size=2.08 if not idle else 3.71
            var elevation=.31+.21*cos(TAU*phase) if not idle else 1.11+.31*cos(TAU*phase)
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+Vector3(cos(a)*cos(elevation),sin(elevation),sin(a)*cos(elevation)).normalized()*range_m,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_ground(8.56)
            backdrop.material.set_shader_parameter("offset",1.792*minf(j/float(split),1.)/8.56)
        elif mode=="hiphide" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("hip_gain",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=-1. if idle else 1.
            var a=1.94+.46*sin(phase*TAU)
            var i=rig.find_bone("hind1" if idle else "hind-1")
            var xf=rig.global_transform*rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse()
            var center=xf*Vector3(-1.67,1.81,.64*side)
            camera.size=2.24
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+Vector3(cos(a),.046,side*sin(a)).normalized()*range_m,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_ground(8.56)
            backdrop.material.set_shader_parameter("offset",1.792*minf(j/float(split),1.)/8.56)
        elif mode=="armhide" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    eye_pass.next_pass.next_pass.next_pass.set_shader_parameter("strength",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=-1. if idle else 1.
            var a=1.32+.52*sin(phase*TAU)
            var i=rig.find_bone("fore1" if idle else "fore-1")
            var xf=rig.global_transform*rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse()
            var center=xf*Vector3(.965,1.28,.712*side)
            camera.size=2.24
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+Vector3(cos(a),.046,side*sin(a)).normalized()*range_m,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_ground(8.56)
            backdrop.material.set_shader_parameter("offset",1.792*minf(j/float(split),1.)/8.56)
        elif mode=="earshade" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                if frame<half:
                    sun.shadow_opacity=1.
                    lighting.sky.shadow_opacity=.74
                    eye_pass.next_pass.next_pass.set_shader_parameter("blade_gain",0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=1.52+.47*sin(phase*TAU)
            var center=Vector3(.85,2.27,-.76)
            camera.size=3.36
            var range_m=RANGE_WIDTHS*8.56
            camera.fov=rad_to_deg(2.*atan(.5*camera.size/range_m))
            camera.look_at_from_position(center+Vector3(cos(a),.052,-sin(a)).normalized()*range_m,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(center.y/8.56-.18)*1.6)
            update_shadows()
        elif mode=="rimroll":
            var half=count/2
            var j=frame%half
            if j==0:
                index=0
                ui.visible=false
                idle=false
                portrait=1.
                lod=9 if frame<half else 0
                select()
                lod=0
            if j==48:
                idle=true
                play_clip(0)
            var phase=float(j)/48. if j<48 else float(j-48)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=1. if j<48 else -1.
            var a=-side*(.26+.39*sin(TAU*phase))
            var center=Vector3(1.21,3.08,.69*side)
            camera.size=1.38
            camera.look_at_from_position(center+Vector3(cos(a),.03+.08*sin(TAU*phase),sin(a))*6.,center)
            update_shadows()
        elif mode=="temples":
            var half=count/2
            var j=frame%half
            if j==0:
                index=0
                ui.visible=false
                idle=false
                portrait=1.
                use_skin_levels=frame>=half
                select()
                var mat=surface.mesh.surface_get_material(0)
                print("Skin levels ",mat.albedo_texture.get_image().get_mipmap_count()," normal ",mat.normal_texture.get_image().get_mipmap_count())
            if j==48:
                idle=true
                play_clip(0)
            var phase=float(j)/48. if j<48 else float(j-48)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=.23+.46*sin(TAU*phase)
            var center=Vector3(1.46,3.05,0.)
            camera.size=2.68
            camera.look_at_from_position(center+Vector3(cos(a),.03+.08*sin(TAU*phase),sin(a))*6.,center)
            update_shadows()
        elif mode=="eargap" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                sun.light_energy=.45
                eye_pass.next_pass.set_shader_parameter("strength",.45)
                eye_pass.next_pass.next_pass.set_shader_parameter("contact_gain",1. if frame>=half else 0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=1. if j<split else -1.
            var a=.74+.65*cos(phase*TAU) if j<split else .55+.58*sin(phase*TAU)
            var center=Vector3(1.50,2.53,side*.60)
            camera.size=2.64
            camera.look_at_from_position(center+Vector3(cos(a),.15,side*sin(a))*5.,center)
            update_shadows()
        elif mode=="earfold" and count in [16,288]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                select()
                sun.light_energy=.72
                eye_pass.next_pass.set_shader_parameter("strength",.72 if frame>=half else 0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=1. if j<split else -1.
            var a=1.69+.64*cos(phase*TAU) if j<split else .67+.46*sin(phase*TAU)
            var center=Vector3(1.12,2.53,side*.93)
            camera.size=3.12
            camera.look_at_from_position(center+Vector3(cos(a),.15,side*sin(a))*5.,center)
            update_shadows()
        elif mode=="earfold":
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
                sun.light_energy=.47
            if frame==48:
                idle=true
                play_clip(0)
            var phase=float(frame)/48. if frame<48 else float(frame-48)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=1. if frame<48 else -1.
            var angle=2.04+.46*cos(phase*TAU) if frame<48 else .67+.45*sin(phase*TAU)
            var center=Vector3(1.12,2.53,side*.93)
            camera.size=3.12
            camera.look_at_from_position(center+Vector3(cos(angle),.15,side*sin(angle))*5.,center)
        elif mode=="pinna" or mode=="fan":
            if frame==0:
                index=0
                idle=true
                ui.visible=false
                select()
                sun.light_energy=.45
            var phase=float(frame)/count if mode=="fan" else [.0,.24,.55,.78][frame%4]
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(1.38,2.61,0.)
            var a=.38*sin(phase*TAU) if mode=="fan" else [.05,.05,.05,.05,2.54,2.54,-.76,-.76][frame]
            camera.size=4.23
            camera.look_at_from_position(center+Vector3(cos(a),(.24 if frame>=4 and mode=="pinna" else .06),sin(a))*5.,center)
        elif mode=="mantle":
            var j=frame%(count/2)
            var half=count/4
            var dog=frame>=count/2
            if j%half==0:
                index=2 if dog else 1
                ui.visible=false
                idle=j>=half
                select()
            var t=float(j%half)/half
            player.seek(player.current_animation_length*t,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.06+.38*sin(t*TAU),.726,0.) if dog else Vector3(.05+.46*sin(t*TAU),1.01,0.)
            var a=(PI if idle else 0.)+.74*cos(t*TAU)
            camera.size=.77 if dog else .98
            camera.look_at_from_position(center+Vector3(sin(a),.15+.26*sin(TAU*t),cos(a))*3.,center)
            sun.light_energy=.76
            update_shadows()
        elif mode=="nape":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            if frame==4:
                idle=true
                play_clip(0)
            var phase=[.02,.28,.52,.77,.01,.19,.25,.4,.5,.58,.7,.87][frame]
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.79,1.19,0.)
            var a=[2.65,3.14,3.96,1.32,3.14,2.43,3.22,.12,4.01,2.74,3.14,1.72][frame]
            var elevation=[.84,1.9,.6,.13,.48,.53,2.85,1.8,.46,.62,1.17,.5][frame]
            camera.size=.89
            camera.look_at_from_position(center+Vector3(cos(a),elevation,sin(a)),center)
        elif mode=="earfur":
            if frame==0:
                index=2
                idle=false
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            if frame==24:
                idle=true
                play_clip(0)
            player.seek((frame if frame<24 else frame-24)/30.,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.62,.973,.16)
            var a=.63+1.18*sin(TAU*frame/count)
            camera.size=.56
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.16,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode in ["dogears","tigears"]:
            if frame==0:
                index=1 if mode=="tigears" else 2
                idle=false
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            if frame==4:
                idle=true
                play_clip(0)
            var phase=[.02,.24,.52,.76,.02,.17,.26,.4,.47,.58,.71,.87][frame]
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var side=1 if frame<8 else -1
            var center=xf*(Vector3(.864,1.214,.17*side) if mode=="tigears" else Vector3(.62,.965,.15*side))
            var a=[0.,.78,1.52,2.88,.05,.66,1.35,2.47,.0,-.6,-1.34,-2.66][frame]
            if mode=="tigears":a=[.25,.96,2.38,2.99,0.,1.58,2.63,3.12,-.15,-1.53,-2.34,-2.98][frame]
            camera.size=.40 if mode=="tigears" else .54
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.38 if mode=="tigears" else .16,sin(a)),center,xf.basis.y)
        elif mode=="luster":
            var tick=frame%144
            if count==16:tick=[0,6,12,24,48,60,72,102][frame%8]
            if tick==0:
                index=0
                idle=false
                ui.visible=false
                select()
                eye_pass.next_pass.next_pass.set_shader_parameter("luster_gain",0. if frame<count/2 else 1.)
            var split=48
            if tick==split:
                idle=true
                play_clip(0)
            var phase=float(tick)/split if tick<split else float(tick-split)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var tip=rig.find_bone("head")
            var xf=rig.global_transform*rig.get_bone_global_pose(tip)*rig.get_bone_global_rest(tip).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.29,1.885,0.)
            var a=1.56*cos(phase*TAU)
            var dir=Vector3(cos(a),-.08+.29*sin(phase*TAU),sin(a)).normalized()
            if count in [16,288]:
                center=xf*Vector3(2.135,1.802,0.)
            camera.size=1.84
            camera.look_at_from_position(center+xf.basis*dir*3.,center,xf.basis.y)
            update_shadows()
        elif mode in ["ivory","wear"]:
            var tick=frame%144
            if tick==0:
                index=0
                idle=false
                ui.visible=false
                select()
                eye_pass.next_pass.next_pass.set_shader_parameter("wear_gain" if mode=="wear" else "ivory_gain",0. if count==288 and frame<144 else 1.)
            var split=48
            if tick==split:
                idle=true
                play_clip(0)
            var phase=float(tick)/split if tick<split else float(tick-split)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var tip=rig.find_bone("head")
            var xf=rig.global_transform*rig.get_bone_global_pose(tip)*rig.get_bone_global_rest(tip).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.29,1.885,0.)
            var a=1.56*cos(phase*TAU)
            var dir=Vector3(cos(a),-.08+.29*sin(phase*TAU),sin(a)).normalized()
            if count==288:
                center=xf*Vector3(2.135,1.802,0.)
            camera.size=1.68 if count==288 else 1.94
            camera.look_at_from_position(center+xf.basis*dir*3.,center,xf.basis.y)
            update_shadows()
        elif mode=="folds":
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            if frame==48:
                idle=true
                play_clip(0)
            var phase=float(frame)/48. if frame<48 else float(frame-48)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var joint=rig.find_bone("trunk10")
            var xf=rig.global_transform*rig.get_bone_global_pose(joint)*rig.get_bone_global_rest(joint).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.30,.82,0.)
            var a=.86 if not idle else .86+1.34*sin(phase*TAU)
            camera.size=.98
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.14,sin(a))*.83,center,xf.basis.y)
            update_shadows()
        elif mode in ["chest","hind"]:
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            var split=48 if count==144 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var angle=1.23*cos(TAU*phase)
            var center=Vector3(1.05,1.43,.22*sin(angle))
            if mode=="hind":
                angle=PI+angle
                center=Vector3(-1.24,1.32,.22*sin(angle))
            camera.size=2.43
            camera.look_at_from_position(center+Vector3(cos(angle),.02,sin(angle))*4.,center)
            update_shadows()
        elif mode=="grip":
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            var split=48 if count==144 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var tip=rig.find_bone("trunk13")
            var xf=rig.global_transform*rig.get_bone_global_pose(tip)*rig.get_bone_global_rest(tip).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.401,.299,0.)
            var a=phase*TAU
            var dir=Vector3(.36*sin(a),-.56-.54*cos(a),.58-.55*cos(a)).normalized()
            camera.size=.404
            camera.look_at_from_position(center+xf.basis*dir*1.5,center,xf.basis.x)
        elif mode=="lobes":
            var j=frame%144
            if j==0:
                index=0
                ui.visible=false
                idle=false
                lod=9 if frame<144 else 0
                select()
                lod=0
            if j==48:
                idle=true
                play_clip(0)
            player.seek(float(j if j<48 else j-48)/30.,true)
            rig.force_update_all_bone_transforms()
            var tip=rig.find_bone("trunk13")
            var xf=rig.global_transform*rig.get_bone_global_pose(tip)*rig.get_bone_global_rest(tip).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.405,.292,0.)
            var a=1.45-.63*sin(PI*j/48.) if j<48 else 1.45*cos(PI*(j-48)/96.)
            var dir=Vector3(.09,-cos(a),sin(a)).normalized()
            camera.size=.45
            camera.look_at_from_position(center+xf.basis*dir*1.5,center,xf.basis.x)
            backdrop.material.set_shader_parameter("focus",1.)
            update_shadows()
        elif mode=="pendulum":
            var j=frame%96
            if j==0:
                index=0
                ui.visible=false
                idle=false
                lod=9 if frame<96 else 0
                select()
                lod=0
            var t=float(j%48)/30.
            player.seek(t,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(2.18,.97,0.)
            var a=1.55 if j<48 else -.46
            camera.size=3.77
            camera.look_at_from_position(center+Vector3(cos(a),.042,sin(a))*5.,center)
            backdrop.material.set_shader_parameter("offset",t*1.125/8.56)
            update_ground(8.56)
            update_shadows()
        elif mode in ["reach","sweep"]:
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            if frame==48:
                idle=true
                play_clip(0)
            player.seek((frame if frame<48 else frame-48)/30.,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(2.43,1.54,0.)
            camera.size=5.37
            var a=0. if mode=="sweep" else 1.48
            camera.look_at_from_position(center+Vector3(cos(a),.024,sin(a))*6.,center)
            update_shadows()
        elif mode=="trunk" and count==144:
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            if frame==48:
                idle=true
                play_clip(0)
            var t=frame/30. if frame<48 else (frame-48)/30.
            player.seek(t,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(2.36,1.10,0.)
            var a=1.47 if not idle else 1.47*cos(t*TAU/3.2)
            camera.size=4.38
            camera.look_at_from_position(center+Vector3(cos(a),.06,sin(a))*5.,center)
            update_shadows()
        elif mode=="trunk":
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            if frame==count/2:
                idle=true
                play_clip(0)
            var phase=float(frame%(count/2))/(count/2)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var tip=rig.find_bone("trunk13")
            var xf=rig.global_transform*rig.get_bone_global_pose(tip)*rig.get_bone_global_rest(tip).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.41,.33,0.)
            var a=phase*TAU
            var dir=Vector3(.65*cos(a),-.86,.65*sin(a)).normalized()
            camera.size=.54
            camera.look_at_from_position(center+xf.basis*dir*1.5,center,xf.basis.z)
        elif mode=="swat":
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            var split=48 if count==144 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-2.10,1.21,0.)
            var a=-.76+.76*cos(phase*TAU)
            camera.size=2.96
            camera.look_at_from_position(center+Vector3(sin(a),.14,cos(a))*3.,center)
        elif mode=="plume":
            if frame==0:
                index=2
                idle=false
                ui.visible=false
                select()
            var split=24 if count==120 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.83,.61,0.)
            var a=-.44+.56*cos(phase*TAU)
            camera.size=.76
            camera.look_at_from_position(center+Vector3(sin(a),.14,cos(a))*3.,center)
        elif mode=="endfur":
            if frame==0:
                index=2
                idle=false
                ui.visible=false
                select()
            var split=72 if count==168 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var pivot=rig.find_bone("tail_04")
            var xf=rig.global_transform*rig.get_bone_global_pose(pivot)*rig.get_bone_global_rest(pivot).affine_inverse()
            var center=xf*Vector3(-1.006,.59,0.)
            var a=-.38+.38*cos(phase*TAU) if not idle else -1.57+1.13*cos(phase*TAU)
            camera.size=.51
            camera.look_at_from_position(center+Vector3(sin(a),.13,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("focus",.91)
            backdrop.material.set_shader_parameter("view_scale",.51/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("rise",.055)
            update_ground(ANIMALS[index][6])
        elif mode=="hockshape":
            var j=frame%150
            if j==0:
                index=1
                idle=false
                ui.visible=false
                lod=9 if count==300 and frame<150 else 0
                select()
                lod=0
                bone=rig.find_bone("hind-1lower")
                assert(bone>=0)
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else float(j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(-.631,.278,.154)
            var a=.48*sin(phase*TAU) if idle else .05
            camera.size=.706
            camera.look_at_from_position(center+Vector3(sin(a),.087,cos(a))*2.,center)
            update_ground(3.76)
            backdrop.material.set_shader_parameter("offset",.96*minf(j/54.,1.)/3.76)
            update_shadows()
        elif mode=="catsteady":
            var j=frame%204
            if j==0:
                index=1
                idle=false
                ui.visible=false
                lod=9 if frame<204 else 0
                select()
                lod=0
            if j==108:
                idle=true
                play_clip(0)
            var phase=float(j%54)/54. if j<108 else float(j-108)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=.06 if j<54 else (PI-.14 if j<108 else .93+.4*sin(TAU*phase))
            var center=Vector3(.937,.924,0.)
            camera.size=.921
            camera.look_at_from_position(center+Vector3(sin(a),.032,cos(a))*3.,center)
            update_shadows()
        elif mode=="dogsteady":
            var j=frame%192
            if j==0:
                index=2
                idle=false
                ui.visible=false
                lod=9 if frame<192 else 0
                select()
                lod=0
            if j==96:
                idle=true
                play_clip(0)
            var phase=float(j%48)/48. if j<96 else float(j-96)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=.06 if j<48 else (PI-.14 if j<96 else .93+.4*sin(TAU*phase))
            var center=Vector3(.658,.872,0.)
            camera.size=.96
            camera.look_at_from_position(center+Vector3(sin(a),.032,cos(a))*3.,center)
            update_shadows()
        elif mode=="flaglight":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 24
            if j==0:
                index=2
                idle=false
                ui.visible=false
                lod=9 if frame<half else 0
                select()
                lod=0
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("low_brush",frame>=half)
                    shell=shell.next_pass
                bone=rig.find_bone("tail_04")
                assert(bone>=0)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(-.992,.586,0.)
            var a=0. if not idle else -.27+1.16*sin(phase*TAU)
            camera.size=.524
            camera.look_at_from_position(center+xf.basis*Vector3(sin(a),.14,cos(a))*2.,center,xf.basis.y)
            update_shadows()
        elif mode=="dogtip":
            var j=frame%120
            if j==0:
                index=2
                idle=false
                ui.visible=false
                lod=9 if count==240 and frame<120 else 0
                select()
                lod=0
                bone=rig.find_bone("tail_04")
                assert(bone>=0)
            if j==24:
                idle=true
                play_clip(0)
            var phase=float(j)/24. if j<24 else float(j-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(-.992,.586,0.)
            var a=-.46+.55*sin(phase*TAU) if not idle else -.75+.94*cos(phase*TAU)
            camera.size=.436
            camera.look_at_from_position(center+xf.basis*Vector3(sin(a),.14,cos(a))*2.,center,xf.basis.y)
            update_shadows()
        elif mode=="tailtip":
            var j=frame%150
            if j==0:
                index=1
                idle=false
                ui.visible=false
                lod=9 if count==300 and frame<150 else 0
                select()
                lod=0
                bone=rig.find_bone("tail_05")
                assert(bone>=0)
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else float(j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(-1.508,.494,0.)
            var a=.34*sin(phase*TAU)
            camera.size=.482
            camera.look_at_from_position(center+xf.basis*Vector3(sin(a),.14,cos(a))*2.,center,xf.basis.y)
            update_shadows()
        elif mode=="shinfur":
            var half=count/2
            var j=frame%half
            if j==0:
                index=1
                idle=false
                ui.visible=false
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("shin_coat",frame>=half)
                    shell=shell.next_pass
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else float(j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var fore=j>=102
            var a=.25*sin(phase*TAU) if j<54 else .74*sin(phase*TAU*2.)
            var center=Vector3(.425 if fore else -.571,.29,.149)
            camera.size=1.19 if j<54 else .83
            camera.look_at_from_position(center+Vector3(sin(a),.12,cos(a))*3.,center)
            update_ground(3.76)
            backdrop.material.set_shader_parameter("offset",.96*minf(j/54.,1.)/3.76)
            update_shadows()
        elif mode=="ringfur":
            var half=count/2
            var j=frame%half
            if j==0:
                index=1
                idle=false
                ui.visible=false
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("ring_coat",frame>=half)
                    shell=shell.next_pass
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else float(j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var a=-.26+.41*cos(phase*TAU)
            var center=Vector3(-1.12,.676,0.)
            camera.size=1.56
            camera.look_at_from_position(center+Vector3(sin(a),.12,cos(a))*3.,center)
            update_shadows()
        elif mode=="tail":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-1.1,.68,0.)
            var a=-.36+.36*cos(phase*TAU)
            camera.size=2.0
            camera.look_at_from_position(center+Vector3(sin(a),.14,cos(a))*3.,center)
        elif mode=="ruff":
            if frame==0:
                index=2
                ui.visible=false
                idle=false
                select()
            var split=24 if count==120 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.23*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.494,.588,0.)
            camera.size=.65
            camera.look_at_from_position(center+Vector3(sin(angle),-.17,cos(angle))*3.,center)
            update_shadows()
        elif mode=="axilla":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.19*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.431,.537,0.)
            camera.size=.61
            camera.look_at_from_position(center+Vector3(-.53,-sin(angle),cos(angle))*3.,center)
            update_shadows()
            sun.light_energy=.65
        elif mode=="abdomen":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.19*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.032,.645,0.)
            camera.size=.90
            camera.look_at_from_position(center+Vector3(.09,-sin(angle),cos(angle))*3.,center)
            update_shadows()
            sun.light_energy=.65
        elif mode=="legdepth":
            var j=frame%(count/2)
            var span=count/10
            if j==0:
                index=2
                ui.visible=false
                idle=false
                portrait=0.
                distance=0.
                select()
                eye_pass.next_pass.set_shader_parameter("strength",float(frame>=count/2))
            if j==span:
                idle=true
                play_clip(0)
            var phase=float(j)/span if j<span else float(j-span)/(span*4)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.037,.353,0.)
            var a=.34*sin(TAU*phase) if not idle else phase*TAU
            camera.size=1.81
            backdrop.material.set_shader_parameter("offset",1.3/2.89*(1. if idle else phase))
            backdrop.material.set_shader_parameter("pan",1.80*wrapf(a,-PI,PI)/TAU)
            backdrop.material.set_shader_parameter("view_scale",camera.size/2.89)
            backdrop.material.set_shader_parameter("rise",(center.y/2.89-.18)*1.6)
            camera.look_at_from_position(center+Vector3(-sin(a),.074,cos(a))*3.,center)
            update_ground(2.89)
            update_shadows()
        elif mode=="catneck":
            var j=frame%150
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=0.
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("neck_coat",frame>=150)
                    shell=shell.next_pass
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else (j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.694,.982,0.)
            var a=.56*sin(TAU*phase) if not idle else PI+.66*sin(TAU*phase)
            camera.size=.76
            camera.look_at_from_position(center+Vector3(-sin(a),.095,cos(a))*3.,center)
            update_ground(3.76)
            update_shadows()
        elif mode=="rearcoat":
            var j=frame%(count/2)
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=0.
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("rear_coat",frame>=count/2)
                    shell=shell.next_pass
            if count==16:j=[0,14,27,40,54,78,102,126][j]
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else (j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.673,.783,0.)
            var a=1.57+.75*sin(TAU*phase) if not idle else 1.57+1.09*sin(TAU*phase)
            camera.size=1.02
            camera.look_at_from_position(center+Vector3(-sin(a),.095,cos(a))*3.,center)
            update_ground(3.76)
            update_shadows()
        elif mode=="knuckle":
            var j=frame%204
            if j==0:
                index=1
                idle=false
                ui.visible=false
                portrait=0.
                lod=9 if frame<204 else 0
                select()
                lod=0
            if j==108:
                idle=true
                play_clip(0)
            var phase=float(j%54)/54. if j<108 else (j-108)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var foot=rig.find_bone("hind-1foot" if j>=54 and j<108 else "fore-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin+Vector3(.076,-.055,0.)
            var a=.45 if j<54 else (.82 if j<108 else .86-.8*cos(TAU*phase))
            camera.size=.49
            camera.look_at_from_position(center+Vector3(sin(a),.19,cos(a))*2.,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/3.76)
            backdrop.material.set_shader_parameter("rise",(center.y/3.76-.18)*1.6)
            update_ground(3.76)
            update_shadows()
        elif mode=="archfit":
            var j=frame%150
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=0.
                lod=9 if count==300 and frame<150 else 0
                select()
                lod=0
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else (j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.58,.572,0.)
            var a=1.57+.24*sin(TAU*phase) if not idle else 1.57+.35*sin(TAU*phase)
            camera.size=.586
            camera.look_at_from_position(center+Vector3(-sin(a),-.24,cos(a))*3.,center)
            update_ground(3.76)
            update_shadows()
        elif mode=="hipflow":
            var j=frame%150
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=0.
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("hip_wrap",frame>=150)
                    shell=shell.next_pass
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else (j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.534,.832,0.)
            var a=.24*sin(TAU*phase) if not idle else PI+.66*sin(TAU*phase)
            camera.size=.916
            camera.look_at_from_position(center+Vector3(-sin(a),.095,cos(a))*3.,center)
            update_ground(3.76)
            update_shadows()
        elif mode=="haunch":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.54*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.535,.728,0.)
            camera.size=1.10
            camera.look_at_from_position(center+Vector3(-sin(angle),.06,cos(angle))*3.,center)
            update_shadows()
        elif mode=="canine":
            if frame==0:
                index=2
                ui.visible=false
                idle=false
                select()
                bone=rig.find_bone("hind-1lower")
            var split=24 if count==120 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(-.50,.216,.094)
            var a=.21*sin(phase*TAU) if not idle else 1.29*sin(phase*TAU)
            camera.size=.586
            camera.look_at_from_position(center+Vector3(-sin(a),.04,cos(a))*3.,center)
            update_shadows()
        elif mode=="hocks" and count==312:
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            if frame==216:
                idle=true
                play_clip(0)
            var phase=frame/216. if frame<216 else (frame-216)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.548,.335,0.)
            camera.size=1.36
            var az=.15*sin(TAU*phase) if frame<216 else .85*sin(TAU*phase)
            camera.look_at_from_position(center+Vector3(sin(az),.045,cos(az))*2.,center)
            update_ground(3.76)
            backdrop.material.set_shader_parameter("offset",.96*minf(frame/216.,1.)/3.76)
            update_shadows()
        elif mode=="hocks" and count==192:
            if frame==0:
                index=2
                ui.visible=false
                idle=false
                select()
            if frame==96:
                idle=true
                play_clip(0)
            var phase=float(frame%96)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.404,.259,0.)
            camera.size=1.04
            var az=.15*sin(TAU*phase) if frame<96 else .85*sin(TAU*phase)
            camera.look_at_from_position(center+Vector3(sin(az),.045,cos(az))*2.,center)
            update_ground(2.89)
            backdrop.material.set_shader_parameter("offset",1.3*minf(frame/96.,1.)/2.89)
            update_shadows()
        elif mode=="hocks":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.54*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.56,.428,0.)
            camera.size=1.45
            camera.look_at_from_position(center+Vector3(-sin(angle),.06,cos(angle))*3.,center)
            update_shadows()
        elif mode in ["bars","cuffs"]:
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.54*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.467,.384,0.)
            camera.size=1.32
            if mode=="cuffs":
                angle=.38+.63*sin(phase*TAU) if not idle else PI-.38-.63*sin(phase*TAU)
                center=Vector3(.45,.414,0.)
                camera.size=1.15
            camera.look_at_from_position(center+Vector3(sin(angle),.06,cos(angle))*3.,center)
            update_shadows()
        elif mode=="dogfocus":
            var half=count/2
            var j=frame%half-6
            var split=24
            if j in [-6,0]:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                lod=9 if frame<half else 0
                select()
                lod=0
                bone=rig.find_bone("head")
                sun.light_energy=.66
                if j<0:
                    var mask=ShaderMaterial.new()
                    mask.shader=Shader.new()
                    mask.shader.code="""shader_type spatial;
render_mode unshaded;
void fragment(){
    float r=length(UV*2048.-vec2(110.,73.));
    ALBEDO=r<22. ? vec3(1.,0.,1.) : vec3(0.);
}"""
                    surface.material_override=mask
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split-6)
            player.seek(player.current_animation_length*maxf(0.,phase),true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.756,.834,0.)
            var a=(.45 if not idle else -.49)*sin(TAU*phase)
            if j<0:
                a=[0.,.22,-.22,.42,-.42,0.][j+6]
            camera.size=.32
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.035,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode in ["plains","dogiris","doglid","doggloss"] and count==240:
            var half=count/2
            var j=frame%half
            var split=24
            if j==0:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                if mode=="doggloss":
                    eye_pass.set_shader_parameter("cornea_rolloff",1. if frame>=half else 0.)
                elif mode=="doglid":
                    var shell=surface.mesh.surface_get_material(0).next_pass
                    while shell!=eye_pass:
                        shell.set_shader_parameter("lid_coat",frame>=half)
                        shell=shell.next_pass
                else:
                    eye_pass.set_shader_parameter("plains_iris" if mode=="dogiris" else "plains_strength",1. if frame>=half else 0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.756,.837,-.0778 if not idle else .0778)
            var a=-.72+.52*sin(TAU*phase) if not idle else .66+.48*cos(TAU*phase)
            camera.size=.20
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.04,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="lidjoin":
            var half=count/2
            var j=frame%half
            var split=48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                eye_pass.next_pass.next_pass.set_shader_parameter("rim_gain",1. if frame>=half else 0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var side=1. if not idle else -1.
            var center=xf*Vector3(1.89,2.556,.57*side)
            var a=1.04+.49*sin(TAU*phase)
            camera.size=.264
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.035,side*sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode in ["amber","skydome"]:
            var half=count/2
            var j=frame%half
            var split=48
            if j==0:
                index=0
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                if mode=="skydome":
                    eye_pass.set_shader_parameter("curved_sky",frame>=half)
                else:
                    eye_pass.set_shader_parameter("amber_gain",1. if frame>=half else 0.)
                    eye_pass.next_pass.next_pass.set_shader_parameter("socket_gain",1. if frame>=half else 0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var side=1. if not idle else -1.
            var center=xf*Vector3(1.89,2.556,.57*side)
            var a=1.04+.49*sin(TAU*phase)
            camera.size=.264
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.035,side*sin(a)),center,xf.basis.y)
            update_shadows()
        elif (mode=="forestblink" and count==12) or mode in ["foresteye","catfocus","brow","clearing","irisfilm","nosecoat","orbital","crest","forehead","tigerpad","nasal"] and count==300:
            var half=count/2
            var j=frame%half
            var split=54
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=1.
                if mode=="catfocus": lod=9 if frame<half else 0
                select()
                lod=0
                bone=rig.find_bone("head")
                sun.light_energy=.66
                if mode in ["brow","nosecoat","orbital","crest","forehead","tigerpad","nasal"]:
                    var shell=surface.mesh.surface_get_material(0).next_pass
                    while shell!=eye_pass:
                        shell.set_shader_parameter("crest_filter" if mode=="crest" else "forehead_coat" if mode=="forehead" else "nasal_rim" if mode=="nasal" else "whisker_pad_coat" if mode=="tigerpad" else "orbital_coat" if mode=="orbital" else ("bridge_coat" if mode=="nosecoat" else "brow_coat"),frame>=half)
                        shell=shell.next_pass
                elif mode=="catfocus":
                    pass
                elif mode in ["foresteye","forestblink"]:
                    eye_pass.set_shader_parameter("forest_gaps",frame>=half)
                elif mode=="irisfilm":
                    eye_pass.set_shader_parameter("iris_light",1. if frame>=half else 0.)
                else:
                    eye_pass.set_shader_parameter("clearing",1. if frame>=half else 0.)
            if mode=="forestblink":
                if j==0:
                    idle=true
                    play_clip(0)
                j+=123
                half=150
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(1.024,1.111,.084 if not idle else -.084)
            var a=.60+.44*sin(TAU*phase) if not idle else -.64+.48*cos(TAU*phase)
            camera.size=.243
            if mode=="catfocus":
                center=xf*Vector3(1.024,1.105,0.)
                a=(.53 if not idle else -.56)*sin(TAU*phase)
                camera.size=.367
            if mode=="crest":
                center=xf*Vector3(.872,1.225,0.)
                a=(.16+.73*sin(TAU*phase))*(1. if not idle else -1.)
                camera.size=.495
            if mode=="forehead":
                center=xf*Vector3(.987,1.166,0.)
                a=(.16+.73*sin(TAU*phase))*(1. if not idle else -1.)
                camera.size=.495
            if mode=="nasal":
                center=xf*Vector3(1.174,.993,0.)
                a=(.52+.61*sin(TAU*phase))*(1. if not idle else -1.)
                camera.size=.216
            if mode=="tigerpad":
                center=xf*Vector3(1.122,1.008,0.)
                a=(.59+.64*sin(TAU*phase))*(1. if not idle else -1.)
                camera.size=.355
            if mode=="nosecoat":
                center=xf*Vector3(1.075,1.065,0.)
                a=(.45+.66*sin(TAU*phase))*(1. if not idle else -1.)
                camera.size=.405
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.04,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode in ["catpin","catrim"] and count in [32,300]:
            var half=count/2
            var j=frame%half
            var split=8 if half==16 else 54
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                var coat_material=surface.mesh.surface_get_material(0).next_pass
                while coat_material!=eye_pass:
                    coat_material.set_shader_parameter("ear_rim" if mode=="catrim" else "cat_ear",frame>=half)
                    coat_material=coat_material.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.864,1.215,.17 if not idle else -.17)
            var a=1.03+1.26*sin(TAU*phase) if not idle else -1.1+1.25*cos(TAU*phase)
            camera.size=.327
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.15,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="earlight" and count in [32,300]:
            var half=count/2
            var j=frame%half
            var split=8 if half==16 else 54
            if j==0:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                eye_pass.next_pass.set_shader_parameter("ear_energy",sun.light_energy if frame>=half else 0.)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.62,.978,.16 if not idle else -.16)
            var a=1.4+1.35*sin(TAU*phase) if not idle else -1.35+1.53*cos(TAU*phase)
            camera.size=.57
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.15,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="earcoat" and count in [32,300]:
            var half=count/2
            var j=frame%half
            var split=8 if half==16 else 54
            if j==0:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                var coat_material=surface.mesh.surface_get_material(0).next_pass
                while coat_material!=eye_pass:
                    coat_material.set_shader_parameter("ear_coat",frame>=half)
                    coat_material=coat_material.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.62,.978,.16 if not idle else -.16)
            var a=1.4+1.35*sin(TAU*phase) if not idle else -1.35+1.53*cos(TAU*phase)
            camera.size=.482
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.15,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="bib" and count in [32,300]:
            var half=count/2
            var j=frame%half
            var split=8 if half==16 else 54
            if j==0:
                index=1
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                var coat_material=surface.mesh.surface_get_material(0).next_pass
                while coat_material!=eye_pass:
                    coat_material.set_shader_parameter("tiger_ruff",frame>=half)
                    coat_material=coat_material.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.903,1.038,0.)
            var a=.94+.42*sin(TAU*phase) if not idle else 1.57*cos(TAU*phase)
            camera.size=.87
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.15,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="bib":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            var split=54 if count==150 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var angle=[.3,.84,1.3,1.57,1.86,2.37,2.9,1.6][frame%8] if count==16 else 1.57-1.23*cos(phase*TAU)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.68,.772,0.)
            camera.size=.93
            camera.look_at_from_position(center+Vector3(sin(angle),-.17,cos(angle))*3.,center)
            update_shadows()
        elif mode=="seat" and count in [12,120]:
            var half=count
            var j=frame%half
            var split=24 if half==120 else 6
            if j==0:
                index=2
                ui.visible=false
                idle=false
                select()
            if j==split:
                idle=true
                play_clip(0)
            var t=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*t,true)
            rig.force_update_all_bone_transforms()
            var a=-.39-.72*sin(t*TAU) if not idle else PI+.79+1.06*sin(t*TAU)
            var center=Vector3(-.42,.536,0.)
            camera.size=.608
            camera.look_at_from_position(center+Vector3(sin(a),.15,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("offset",t*1.3/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
        elif mode=="pelt" and count in [24,240]:
            var half=count/2
            var j=frame%half
            var split=24 if half==120 else 6
            if j==0:
                index=2
                ui.visible=false
                idle=false
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("flank_coat",frame>=half)
                    shell=shell.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var t=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*t,true)
            rig.force_update_all_bone_transforms()
            var a=.46*sin(t*TAU) if not idle else PI+.55*sin(t*TAU)
            var center=Vector3(.035+.236*cos(t*TAU),.55,0.)
            camera.size=.83
            camera.look_at_from_position(center+Vector3(sin(a),.15,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("offset",t*1.3/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
        elif mode=="pelage" and count in [24,300]:
            var half=count/2
            var j=frame%half
            var split=54 if half==150 else 6
            if j==0:
                index=1
                ui.visible=false
                idle=false
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("flank_coat",frame>=half)
                    shell=shell.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var t=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*t,true)
            rig.force_update_all_bone_transforms()
            var a=.46*sin(t*TAU) if not idle else PI+.55*sin(t*TAU)
            var center=Vector3(.075+.193*cos(t*TAU),.772,0.)
            camera.size=1.19
            camera.look_at_from_position(center+Vector3(sin(a),.15,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("offset",t*.96/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
        elif mode=="stripefit":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            if frame==54:
                idle=true
                play_clip(0)
            var t=frame/54. if frame<54 else (frame-54)/96.
            player.seek(player.current_animation_length*t,true)
            rig.force_update_all_bone_transforms()
            var a=.48*sin(t*TAU) if not idle else PI+.55*sin(t*TAU)
            var center=Vector3(.302,.735,0.)
            camera.size=1.39
            camera.look_at_from_position(center+Vector3(sin(a),.15,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("offset",t*.96/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
        elif mode=="stripes":
            if frame==0:
                index=1
                ui.visible=false
                idle=false
                select()
            if frame==8:
                idle=true
                play_clip(0)
            var a=[0.,.42,-.37,.12,3.14,2.72,3.49,3.16][frame%8]
            var center=Vector3(.35,.71,0.)
            player.seek(player.current_animation_length*(frame%8+.33)/8.,true)
            rig.force_update_all_bone_transforms()
            camera.size=1.15
            camera.look_at_from_position(center+Vector3(sin(a),.11,cos(a))*3.,center)
            update_shadows()
        elif mode=="dogshoulder":
            var local=frame%120
            if local==0 or local==24:
                index=2
                idle=local>=24
                ui.visible=false
                select()
                if frame>=120:
                    var clay=StandardMaterial3D.new()
                    clay.albedo_color=Color(.61,.61,.61)
                    clay.roughness=1.
                    surface.material_override=clay
            player.seek((local if local<24 else local-24)/30.,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.31,.53,.08)
            var a=-.34 if local<24 else -.34+3.82*(local-24)/95.
            camera.size=.64
            camera.look_at_from_position(center+Vector3(sin(a),.06,cos(a))*3.,center)
            sun.light_energy=.56
            update_shadows()
        elif mode=="scapula" and count==108:
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
            player.seek(player.current_animation_length*(frame%54)/54.,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.705,.81,0.)
            var side=1. if frame<54 else -1.
            camera.size=1.18
            camera.look_at_from_position(center+Vector3(.24,.09,side)*3.,center)
            update_shadows()
        elif mode=="scapula":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
            player.seek(player.current_animation_length*float(frame%4)*.25,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.414,1.0,0.)
            var a=.24 if frame<4 else -2.38
            camera.size=1.14
            camera.look_at_from_position(center+Vector3(sin(a),.24,cos(a))*3.,center)
        elif mode in ["walkfeet","trotfeet","stalkfeet"]:
            if frame==0:
                index=["walkfeet","stalkfeet","trotfeet"].find(mode)
                idle=false
                angle=0.
                ui.visible=false
                select()
            var u=float(frame)/count
            var travel=ANIMALS[index][5]*player.current_animation_length
            player.seek(player.current_animation_length*u,true)
            rig.force_update_all_bone_transforms()
            # Fixed world camera. Both the body and its shadow travel past it.
            var center=Vector3(.0,[.91,.64,.42][index],0.)
            center.x=(.5-u)*travel
            camera.size=[6.35,3.94,3.05][index]
            camera.look_at_from_position(center+Vector3(0,.085,1.)*camera.size,center)
            for foot in grounder.soles:
                var pose=rig.global_transform*rig.get_bone_global_pose(foot)
                for point in pose*grounder.soles[foot]:
                    var pixel=camera.unproject_position(point)
                    if not Rect2(16,16,1408,868).has_point(pixel):
                        push_error("Foot crop on frame "+str(frame))
                        return
            update_shadows()
        elif mode=="nailbed":
            var j=frame%192
            if j==0 or j==96:
                index=0
                idle=j>=96
                ui.visible=false
                select()
                eye_pass.next_pass.next_pass.set_shader_parameter("nail_bed_gain",1. if frame>=192 else 0.)
            var rear=j>=48 and j<96
            var t=float(j%48)/48. if not idle else float(j-96)/96.
            var phase=fposmod(t-.25,1.) if rear else t
            player.seek(phase*player.current_animation_length,true)
            rig.force_update_all_bone_transforms()
            grounder.resolve()
            var foot=rig.find_bone("hind-1foot" if rear else "fore-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.131
            center.x+=.214
            var a=(.96 if rear else .42) if not idle else .83+.68*sin(TAU*t)
            camera.size=.816
            camera.look_at_from_position(center+Vector3(cos(a),.127,sin(a))*3.,center)
            backdrop.material.set_shader_parameter("offset",0. if idle else t*1.8/3.2)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(.131/8.56-.18)*1.6)
            update_ground(3.2)
        elif mode=="plates":
            if frame==0 or frame==96:
                index=0
                idle=frame>=96
                ui.visible=false
                select()
            var rear=frame>=48 and frame<96
            var t=float(frame%48)/48. if not idle else float(frame-96)/96.
            var phase=fposmod(t-.25,1.) if rear else t
            player.seek(phase*player.current_animation_length,true)
            rig.force_update_all_bone_transforms()
            grounder.resolve()
            var foot=rig.find_bone("hind-1foot" if rear else "fore-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.203
            center.x+=.154
            var a=(.96 if rear else .42) if not idle else .83+.68*sin(TAU*t)
            camera.size=.965
            camera.look_at_from_position(center+Vector3(cos(a),.127,sin(a))*3.,center)
            backdrop.material.set_shader_parameter("offset",0. if idle else t*1.8/8.56)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(.203/8.56-.18)*1.6)
            update_ground(8.56)
        elif mode=="load":
            if frame==0:
                index=0
                idle=false
                ui.visible=false
                select()
            var leg=frame*4/count
            var bone_id=rig.find_bone(["fore-1foot","fore1foot","hind-1foot","hind1foot"][leg])
            var u=fmod(4.*frame/count,1.)
            var phase=fposmod(u-[0.,.5,.25,.75][leg],1.)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var pos=rig.global_transform*rig.get_bone_global_pose(bone_id)
            var center=pos.origin
            center.y=.326
            var a=[.56,-1.27,1.51,-1.96][leg]
            if count==192 or count==48:
                a=[.54,-1.1,2.79,-2.46][leg]
            camera.size=1.26
            camera.look_at_from_position(center+Vector3(cos(a),.117,sin(a))*3.,center)
            grounder.resolve()
            backdrop.material.set_shader_parameter("offset",u*1.8/8.56)
            backdrop.material.set_shader_parameter("view_scale",camera.size/8.56)
            backdrop.material.set_shader_parameter("rise",(.326/8.56-.18)*1.6)
            update_ground(8.56)
        elif mode=="toes":
            if frame==0:
                index=2
                idle=false
                ui.visible=false
                select()
            var split=24 if count==120 else count/2
            if frame==split:
                idle=true
                play_clip(0)
            var phase=float(frame)/split if frame<split else float(frame-split)/(count-split)
            var rear=frame%8>=6 if count==16 else false
            var foot=rig.find_bone("hind-1foot" if rear else "fore-1foot")
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin+Vector3(.05,.019,0.)
            var a=[.22,.88,1.35,1.57,.3,.92,.18,1.29][frame%8] if count==16 else .98-.83*cos(phase*TAU)
            camera.size=.32 if count==16 else .41
            camera.look_at_from_position(center+Vector3(sin(a),.26,cos(a))*2.,center)
            update_shadows()
        elif mode=="dogsoles":
            if frame==0:
                index=2
                idle=false
                ui.visible=false
                select()
                backdrop.material.set_shader_parameter("density",.19)
                backdrop.material.set_shader_parameter("focus",.88)
                sun.light_energy=.48
            var segment=frame/24
            if frame==48:
                idle=true
                play_clip(0)
            var u=float(frame%24)/24. if frame<48 else float(frame-48)/96.
            var hind=segment==1
            var foot=rig.find_bone("hind-1foot" if hind else "fore-1foot")
            player.seek(player.current_animation_length*fposmod(u-(.5 if hind else 0.),1.),true)
            rig.force_update_all_bone_transforms()
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin+Vector3(.044,-.032,0.)
            var turn=TAU*u
            camera.size=.242
            var ray=Vector3(.07+.34*cos(turn),-1.,.21*sin(turn)+.13)
            camera.look_at_from_position(center+ray*3.,center,Vector3.RIGHT)
            shadows.visible=false
            backdrop.visible=false
            var env=get_viewport().world_3d.environment
            env.background_mode=Environment.BG_COLOR
            env.background_color=Color(.12,.164,.21)
            sun.look_at_from_position(Vector3(.85,-1.5,.68),Vector3.ZERO)
            sun.light_energy=.83
        elif mode=="soles":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
                backdrop.material.set_shader_parameter("density",.19)
                backdrop.material.set_shader_parameter("focus",.88)
                sun.light_energy=.48
            var segment=frame/54
            if frame==108:
                idle=true
                play_clip(0)
            var u=float(frame%54)/54. if frame<108 else float(frame-108)/96.
            var hind=segment==1
            var foot=rig.find_bone("hind-1foot" if hind else "fore-1foot")
            player.seek(player.current_animation_length*fposmod(u-(.25 if hind else 0.),1.),true)
            rig.force_update_all_bone_transforms()
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin+Vector3(.056,-.045,0.)
            var turn=TAU*u
            camera.size=.405
            var ray=Vector3(.07+.34*cos(turn),-1.,.21*sin(turn)+.13)
            camera.look_at_from_position(center+ray*3.,center,Vector3.RIGHT)
            shadows.visible=false
            backdrop.visible=false
            var env=get_viewport().world_3d.environment
            env.background_mode=Environment.BG_COLOR
            env.background_color=Color(.12,.164,.21)
            sun.look_at_from_position(Vector3(.85,-1.5,.68),Vector3.ZERO)
            sun.light_energy=.83
        elif mode=="footlight":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 72
            if j==0:
                index=0
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                eye_pass.next_pass.next_pass.set_shader_parameter("foot_gain",1. if frame>=half else 0.)
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var foot=rig.find_bone("fore-1foot" if not idle else "hind-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.21
            center.x+=.05
            var a=.31 if not idle else 1.34+1.26*sin(phase*TAU)
            camera.size=1.69
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",1.69/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*1.8/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            if frame>=half and (not shadows.soles.visible or shadows.soles.patches.size()!=4):
                push_error("Missing sole shadows")
                return
        elif mode=="solecast":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 48
            if j==0:
                index=0
                idle=false
                ui.visible=false
                shadows.detailed=frame>=half
                select()
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var foot=rig.find_bone("fore-1foot" if not idle else "hind-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.21
            center.x+=.05
            var a=.31 if not idle else 1.34+1.26*sin(phase*TAU)
            camera.size=1.69
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",1.69/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*1.8/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            if frame>=half and (not shadows.soles.visible or shadows.soles.patches.size()!=4):
                push_error("Missing sole shadows")
                return
        elif mode=="catpads":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 54
            if j==0:
                index=1
                idle=false
                ui.visible=false
                shadows.detailed=frame>=half
                select()
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var foot=rig.find_bone("fore-1foot" if not idle else "hind-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.075
            center.x+=.060
            var a=.31 if not idle else 1.34+1.26*sin(phase*TAU)
            camera.size=.68
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",.68/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*.96/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            if frame>=half and (not shadows.tiger.visible or shadows.tiger.frames.size()!=20):
                push_error("Missing pad shadows")
                return
        elif mode=="scapfur":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 72
            if j==0:
                index=1
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("scapular_coat",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.302,.684,0.)
            var a=0. if not idle else PI+.54*sin(phase*TAU)
            camera.size=.66
            camera.look_at_from_position(center+Vector3(sin(a),.01,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("view_scale",.66/ANIMALS[index][6])
            update_shadows()
        elif mode in ["catbib","throatflow"]:
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 72
            if j==0:
                index=1
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("throat_flow" if mode=="throatflow" else "chest_coat",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.54,.66,0.)
            var a=.33+.57*sin(phase*TAU) if not idle else 1.57+1.48*sin(phase*TAU)
            camera.size=1.46
            if mode=="throatflow":
                center=Vector3(.68,.726,0.)
                camera.size=.81
                a=1.57+1.22*sin(phase*TAU) if idle else .68+.54*sin(phase*TAU)
            camera.look_at_from_position(center+Vector3(sin(a),-.14 if mode=="throatflow" else .01,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/ANIMALS[index][6])
            update_shadows()
        elif mode=="legcoat":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 96
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("join_coat",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.41,.30,0.) if not idle else Vector3(-.53,.552,0.)
            var az=.29*sin(TAU*phase) if not idle else -.36-1.12*sin(TAU*phase)
            camera.size=1.03 if not idle else .78
            camera.look_at_from_position(center+Vector3(sin(az),.085,cos(az))*2.,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("rise",-.17 if not idle else .03)
            backdrop.material.set_shader_parameter("offset",1.3*minf(j/96.,1.)/ANIMALS[index][6])
            update_ground(ANIMALS[index][6])
        elif mode=="thighcoat":
            var half=count/2
            var j=frame%half
            var split=48
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("thigh_coat",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j%24)/24. if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.367,.422,0.)
            var a=(.46 if j<24 else 2.62)+.26*sin(TAU*phase) if not idle else PI*.5+1.22*sin(TAU*phase)
            var down=1.1 if j<24 else (3.65 if j<48 else .95)
            camera.size=.63
            camera.look_at_from_position(center+Vector3(sin(a),-down,cos(a)).normalized()*3.,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/ANIMALS[index][6])
            update_shadows()
        elif mode=="ventral":
            var half=count/2
            var j=frame%half
            var split=48
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("ventral_coat",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j%24)/24. if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.042,.436,0.)
            var a=.22*sin(TAU*phase) if not idle else PI*.5+1.22*sin(TAU*phase)
            var down=1.55 if j<24 else (4.6 if j<48 else .76)
            camera.size=.765
            camera.look_at_from_position(center+Vector3(sin(a),-down,cos(a)).normalized()*3.,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/ANIMALS[index][6])
            update_shadows()
        elif mode=="innerarm":
            var half=count/2
            var j=frame%half
            var split=48
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("inner_foreleg",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j%24)/24. if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var side=1. if j<24 or j>=48 and j<96 else -1.
            var elbow_bone=rig.find_bone("fore-1lower" if side>0. else "fore1lower")
            var center=rig.global_transform*rig.get_bone_global_pose(elbow_bone).origin
            center.y+=.033
            var a=.36 if not idle else 1.26+.34*sin(phase*TAU)
            camera.size=.55
            camera.look_at_from_position(center+Vector3(sin(a),-.29,side*cos(a))*3.,center)
            backdrop.material.set_shader_parameter("view_scale",camera.size/ANIMALS[index][6])
            update_shadows()
        elif mode=="wristflow":
            var half=count/2
            var j=frame%half
            var split=48
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("wrist_flow",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j%24)/24. if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var rear=j>=24 and j<48 or j>=96
            var foot=rig.find_bone("hind-1foot" if rear else "fore-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y+=.039
            center.x+=.013
            var a=(.37 if not rear else -1.01) if not idle else .06+1.36*sin(phase*TAU)
            camera.size=.326
            camera.look_at_from_position(center+Vector3(sin(a),.09,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",.326/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*1.30/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            if frame>=half and (not shadows.pads.visible or shadows.pads.stamps.is_empty()):
                push_error("Missing pad shadows")
                return
        elif mode=="ankles":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 96
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=true
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("ankle_coat",frame>=half)
                    shell=shell.next_pass
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var foot=rig.find_bone("fore-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.120
            center.x+=.013
            var a=.31 if not idle else 1.34+1.26*sin(phase*TAU)
            camera.size=.60
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",.60/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*1.30/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            if frame>=half and (not shadows.pads.visible or shadows.pads.stamps.is_empty()):
                push_error("Missing pad shadows")
                return
        elif mode=="pawpress":
            var j=frame%192
            if j==0:
                index=2
                idle=false
                ui.visible=false
                portrait=0.
                select()
            if j==96:
                idle=true
                play_clip(0)
            var phase=float(j%48)/48. if j<96 else float(j-96)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            if frame<192:
                for name in ["LoadDiagonal1","LoadDiagonal2"]:
                    surface.set_blend_shape_value(surface.find_blend_shape_by_name(name),0.)
            var rear=j>=48 and j<96
            var foot=rig.find_bone("hind-1foot" if rear else "fore-1foot")
            var xf=rig.global_transform*rig.get_bone_global_pose(foot)*rig.get_bone_global_rest(foot).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(-.395 if rear else .388,.041,.0944)
            var a=.62 if j<48 else (1.13 if rear else 1.04+.87*cos(TAU*phase))
            camera.size=.284
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*2.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",camera.size/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*1.30/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            update_shadows()
        elif mode=="pawshade":
            var half=count/2
            var j=frame%half
            var split=4 if half==8 else 24
            if j==0:
                index=2
                idle=false
                ui.visible=false
                shadows.detailed=frame>=half
                select()
                backdrop.material.set_shader_parameter("focus",.85)
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var foot=rig.find_bone("fore-1foot")
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin
            center.y=.056
            center.x+=.043
            var a=.31 if not idle else 1.34+1.26*sin(phase*TAU)
            camera.size=.55
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*3.,center)
            backdrop.material.set_shader_parameter("rise",-.25)
            backdrop.material.set_shader_parameter("view_scale",.55/ANIMALS[index][6])
            backdrop.material.set_shader_parameter("offset",phase*1.30/ANIMALS[index][6] if not idle else 0.)
            update_ground(ANIMALS[index][6])
            if frame>=half and (not shadows.pads.visible or shadows.pads.stamps.is_empty()):
                push_error("Missing pad shadows")
                return
        elif mode=="padload":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
                backdrop.material.set_shader_parameter("density",.19)
                backdrop.material.set_shader_parameter("focus",.88)
                sun.light_energy=.48
            var segment=frame/54
            if frame==108:
                idle=true
                play_clip(0)
            var u=float(frame%54)/54. if frame<108 else float(frame-108)/96.
            var hind=segment==1
            var foot=rig.find_bone("hind-1foot" if hind else "fore-1foot")
            player.seek(player.current_animation_length*fposmod(u-(.25 if hind else 0.),1.),true)
            rig.force_update_all_bone_transforms()
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin+Vector3(.056,-.045,0.)
            var a=1.31 if hind else .61 if frame<108 else 1.47-.72*sin(TAU*u)
            camera.size=.54
            camera.look_at_from_position(center+Vector3(sin(a),.29,cos(a))*3.,center)
            var origin=camera.unproject_position(Vector3.ZERO)/Vector2(1440,900)
            var dx=camera.unproject_position(Vector3.RIGHT*1.42)/Vector2(1440,900)-origin
            var dz=camera.unproject_position(Vector3.BACK*1.42)/Vector2(1440,900)-origin
            var plane=Transform2D(dx,dz,origin).affine_inverse()
            backdrop.material.set_shader_parameter("soil_origin",plane.origin)
            backdrop.material.set_shader_parameter("soil_u",plane.x)
            backdrop.material.set_shader_parameter("soil_v",plane.y)
            backdrop.material.set_shader_parameter("offset",u*.96/1.42 if frame<108 else 0.)
            backdrop.material.set_shader_parameter("rise",-.16)
            update_shadows()
        elif mode=="pads":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
            var phase=[.25,.5,.72,.81,.86,.94,.2,.5][frame]
            var foot=rig.find_bone("fore-1foot" if frame<6 else "hind-1foot")
            player.seek(player.current_animation_length*fposmod(phase-(.25 if frame>=6 else 0.),1.),true)
            rig.force_update_all_bone_transforms()
            var center=rig.global_transform*rig.get_bone_global_pose(foot).origin+Vector3(.045,.028,0.)
            var a=[.2,1.22,.5,.32,.9,.23,.15,1.22][frame]
            camera.size=.48
            camera.look_at_from_position(center+Vector3(sin(a),.22,cos(a))*3.,center)
            update_shadows()
        elif mode=="bridge" and count==144:
            if frame==0:
                index=0
                idle=false
                portrait=1.
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            if frame==48:
                idle=true
                play_clip(0)
            var phase=frame/48. if frame<48 else (frame-48)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.06,2.855,0.)
            var a=(.22 if frame<48 else .86)*sin(TAU*phase)
            camera.size=1.42
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.45,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="bridge":
            if frame==0:
                index=0
                idle=true
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            player.seek([.0,.4,.9,1.5,2.1,2.78][frame],true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(2.21,2.26,0.)
            var a=[.0,.51,1.12,-.91,-.38,.0][frame]
            camera.size=2.30
            camera.look_at_from_position(xf*Vector3(cos(a),.04,sin(a))+center-xf.origin,center,xf.basis.y)
        elif mode=="chin":
            if frame==0:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
            if frame==count/2:
                idle=true
                play_clip(0)
            var u=fmod(float(frame)*2./count,1.)
            player.seek(player.current_animation_length*u,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.718,.743,0.)
            var a=1.74*cos(TAU*u)*(-1 if idle else 1)
            camera.size=.55
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.17+.23*sin(TAU*u),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="ribcage":
            if frame==0 or frame==24 or frame==120:
                index=2
                ui.visible=false
                idle=frame>=24
                select()
            var phase=float(frame)/24. if frame<24 else float((frame-24)%96)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(.108,.582,0)
            var a=Vector3(.32,2.8,.55) if frame<120 else Vector3(.42,-.16,1.)
            camera.size=.94
            camera.look_at_from_position(center+a,center)
            sun.light_energy=.64
            update_shadows()
        elif mode in ["catleather","wingfit"]:
            var j=frame%150
            if j==0:
                index=1
                idle=false
                ui.visible=false
                portrait=1.
                lod=9 if mode=="wingfit" and frame<150 else 0
                select()
                lod=0
                shadows.visible=false
                sun.light_energy=.66
                bone=rig.find_bone("head")
                if mode=="catleather": eye_pass.set_shader_parameter("nasal_gain",float(frame>=150))
            if j==54:
                idle=true
                play_clip(0)
            var phase=float(j)/54. if j<54 else float(j-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(1.157,.97,0)
            var a=1.22*cos(phase*TAU) if idle else .77+.41*sin(TAU*phase)
            camera.size=.36 if not idle else .36-.11*sin(phase*PI)
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.18*sin(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="planum":
            if frame==0:
                index=1
                idle=false
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            if frame==54:
                idle=true
                play_clip(0)
            var phase=float(frame)/54. if frame<54 else float(frame-54)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(1.157,.97,0)
            var a=1.22*cos(phase*TAU) if idle else 1.22
            camera.size=.36 if not idle else .36-.11*sin(phase*PI)
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.18*sin(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="brushswing":
            var j=frame%144
            if j==0:
                index=0
                idle=false
                ui.visible=false
                lod=9 if frame<144 else 0
                select()
                lod=0
            if j==48:
                idle=true
                play_clip(0)
            var phase=float(j)/48. if j<48 else float(j-48)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-2.04,1.36,0.)
            camera.size=3.25
            var a=.08 if j<48 else .35+.92*pow(sin(PI*phase),2.)
            camera.look_at_from_position(center+Vector3(-sin(a),.04,cos(a))*6.,center,Vector3.UP)
            update_shadows()
        elif mode in ["strandtest","catstrand"]:
            var j=frame%16
            if j==0:
                index=1 if mode.begins_with("cat") else 2
                idle=false
                ui.visible=false
                select()
                lod=0
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("whisker_filter",frame>=16)
                    shell=shell.next_pass
                bone=rig.find_bone("head")
            if j==8:
                idle=true
                play_clip(0)
            var phase=float(j%8)/8.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*(Vector3(1.115,.922,0.) if index==1 else Vector3(.87,.718,0.))
            var a=.37*cos(phase*TAU)
            camera.size=(.72 if idle else 1.1) if index==1 else (.46 if idle else .68)
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.035+.12*sin(phase*TAU),sin(a)),center,xf.basis.y)
            shadows.visible=false
            backdrop.visible=false
            var env=get_viewport().world_3d.environment
            env.background_mode=Environment.BG_COLOR
            env.background_color=Color(.10,.14,.09) if index==1 else Color(.89,.82,.75)
        elif mode in ["vibrissae","catwhisk"]:
            var half=150 if mode=="catwhisk" else 120
            var j=frame%half
            if j==0:
                index=1 if mode.begins_with("cat") else 2
                idle=false
                ui.visible=false
                select()
                lod=0
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("whisker_filter",frame>=half)
                    shell=shell.next_pass
                bone=rig.find_bone("head")
            if j==half-96:
                idle=true
                play_clip(0)
            var phase=float(j)/(half-96) if j<half-96 else float(j-half+96)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*(Vector3(1.115,.922,0.) if index==1 else Vector3(.87,.718,0.))
            var a=1.08*cos(phase*TAU) if idle else .34
            camera.size=(.73 if idle else 1.05) if index==1 else (.40 if idle else .60)
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.035+.12*sin(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="dognape":
            var half=count/2
            var split=4 if half==8 else 24
            var j=frame%half
            if j==0:
                index=2
                idle=false
                ui.visible=false
                select()
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("nape_coat",frame>=half)
                    shell=shell.next_pass
                bone=rig.find_bone("head")
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(.575,.885,0.)
            var a=PI+.98*sin(phase*TAU) if idle else PI+.31*sin(phase*TAU)
            camera.size=.421
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.47+.44*cos(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="neckline":
            var j=frame%120
            if j==0:
                index=2
                idle=false
                ui.visible=false
                lod=9 if frame<120 else 0
                select()
                lod=0
                bone=rig.find_bone("head")
            if j==24:
                idle=true
                play_clip(0)
            var phase=float(j)/24. if j<24 else float(j-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(.54,.585,0.)
            var a=1.45+.75*sin(phase*TAU) if idle else 1.28
            camera.size=.421
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.035+.12*sin(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="jawtrim":
            var j=frame%120
            if j==0:
                index=2
                idle=false
                ui.visible=false
                lod=9 if frame<120 else 0
                select()
                lod=0
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("jaw_underfur",frame>=120)
                    shell=shell.next_pass
                bone=rig.find_bone("head")
            if j==24:
                idle=true
                play_clip(0)
            var phase=float(j)/24. if j<24 else float(j-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(.83,.684,0.)
            var a=1.5*cos(phase*TAU) if idle else .16
            camera.size=.205
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),-.035+.12*sin(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="dogleather":
            var j=frame%120
            if j==0:
                index=2
                idle=false
                ui.visible=false
                select()
                bone=rig.find_bone("head")
                eye_pass.set_shader_parameter("nose_sheen",1. if frame>=120 else 0.)
            if j==24:
                idle=true
                play_clip(0)
            var phase=float(j)/24. if j<24 else float(j-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
            var center=xf*Vector3(.919,.739,0.)
            var a=.92*cos(phase*TAU) if idle else .55
            camera.size=.187 if idle else .238
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.10+.13*sin(phase*TAU),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="sniff":
            if frame==0:
                index=2
                idle=false
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            if frame==24:
                idle=true
                play_clip(0)
            var phase=float(frame)/24. if frame<24 else float(frame-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.926,.742,0)
            var a=-.82*cos(phase*TAU) if frame>=24 else -.82
            camera.size=.235
            camera.look_at_from_position(xf*Vector3(cos(a),.04,sin(a))+center-xf.origin,center,xf.basis.y)
        elif mode in ["jawcoat","chincoat"]:
            var diagnostic=frame>=240
            var j=(frame-240)%24+24 if diagnostic else frame%120
            if diagnostic:j=24+((frame-240)%24)*4
            if (diagnostic and j==24) or (not diagnostic and j==0):
                index=2
                idle=false
                ui.visible=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    if frame<120 or (frame>=240 and frame<264):
                        shell.set_shader_parameter("chin_coat" if mode=="chincoat" else "cheek_fringe",false)
                    shell=shell.next_pass
            if j==24:
                idle=true
                play_clip(0)
            var phase=j/24. if j<24 else (j-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            if diagnostic:
                camera.environment=Environment.new()
                camera.environment.background_mode=Environment.BG_COLOR
                camera.environment.background_color=Color.GREEN
                camera.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
                camera.environment.ambient_light_energy=.4
            var center=xf*Vector3(.75,.764,0.)
            var a=.26*sin(TAU*phase) if not idle else .83*sin(TAU*phase)
            camera.size=.445
            var rise=-.16+.13*cos(TAU*phase)
            if mode=="chincoat":
                center=xf*Vector3(.824,.694,0.)
                camera.size=.206
                a=1.27+.28*sin(TAU*phase) if not idle else 1.51*cos(TAU*phase)
                rise=-.045
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),rise,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode in ["doggrain","muzzle"] and count==240:
            var j=frame%120
            if j==0:
                index=2
                idle=false
                ui.visible=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                var shell=surface.mesh.surface_get_material(0).next_pass
                while shell!=eye_pass:
                    shell.set_shader_parameter("guard_grain" if mode=="doggrain" else "muzzle_coat",frame>=120)
                    shell=shell.next_pass
            if j==24:
                idle=true
                play_clip(0)
            var phase=j/24. if j<24 else (j-24)/96.
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.849,.796,0.)
            var a=.73+.25*sin(TAU*phase) if not idle else 1.35*sin(TAU*phase)
            camera.size=.308
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.28+.14*cos(TAU*phase),sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="muzzle":
            if frame==0:
                index=2
                idle=true
                ui.visible=false
                select()
                bone=rig.find_bone("head")
            player.seek([.23,.23,.23,.23,1.3,2.5][frame],true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.9,.757,0)
            var a=[.0,.66,1.51,-.86,.39,-.58][frame]
            camera.size=.39
            camera.look_at_from_position(xf*Vector3(cos(a),[.0,.1,.04,-.12,.26,.07][frame],sin(a))+center-xf.origin,center,xf.basis.y)
        elif mode in ["coat","dogcoat"]:
            if frame==0:
                index=2 if mode=="dogcoat" else 1
                idle=false
                ui.visible=false
                select()
            if frame==4:
                idle=true
                play_clip(0)
            player.seek(player.current_animation_length*[.09,.32,.52,.82,.3,.3,.3,.3][frame],true)
            rig.force_update_all_bone_transforms()
            var center=Vector3(-.4,.515,0.) if mode=="dogcoat" else Vector3(-.515,.686,0.)
            var a=[0.,0.,0.,0.,.04,-.73,2.85,3.65][frame]
            camera.size=1.08 if mode=="dogcoat" else 1.58
            camera.look_at_from_position(center+Vector3(sin(a),.08,cos(a))*3.,center)
        elif mode=="light":
            var j=frame%4
            index=frame/4
            ui.visible=false
            idle=j>=2
            select()
            player.seek(player.current_animation_length*[.13,.62,.29,.61][j],true)
            rig.force_update_all_bone_transforms()
            angle=[.02,-.34,1.27,1.12][j]
            portrait=1. if j==3 else 0.
            distance=0.
            backdrop.material.set_shader_parameter("offset",0.)
            update_view()
        elif mode=="scan" or mode=="listen":
            if frame==0:
                index=1 if mode=="scan" else 2
                idle=true
                ui.visible=false
                select()
                backdrop.material.set_shader_parameter("focus",1.)
                backdrop.material.set_shader_parameter("density",0.)
                shadows.visible=false
                sun.light_energy=.48
                var center=Vector3(.972,1.066,0.) if index==1 else Vector3(.746,.842,0.)
                camera.size=1.06 if index==1 else 1.074
                camera.look_at_from_position(center+Vector3(2.8,.08,1.25),center)
            player.seek(frame/30.,true)
            rig.force_update_all_bone_transforms()
        elif mode=="temple" and count in [32,240]:
            var half=count/2
            var j=frame%half
            var split=8 if half==16 else 24
            if j==0:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.66
                var coat_material=surface.mesh.surface_get_material(0).next_pass
                while coat_material!=eye_pass:
                    coat_material.set_shader_parameter("face_coat",frame>=half)
                    coat_material=coat_material.next_pass
            if j==split:
                idle=true
                play_clip(0)
            var phase=float(j)/split if j<split else float(j-split)/(half-split)
            player.seek(player.current_animation_length*phase,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(.71,.824,0.)
            var a=.94+.42*sin(TAU*phase) if not idle else 1.34*cos(TAU*phase)
            camera.size=.51
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.15,sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="temple":
            if frame==0:
                index=2
                ui.visible=false
                idle=false
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.54
            if frame==24:
                idle=true
                play_clip(0)
            var t=frame/30. if frame<24 else (frame-24)/30.
            player.seek(t,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var side=-1 if frame<24 else 1
            var center=xf*Vector3(.722,.837,.0778*side)
            var a=.56-.47*cos(TAU*t/player.current_animation_length)
            camera.size=.187
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.065,side*sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="gaze":
            var j=frame%(count/2)
            if j==0:
                index=1+frame/(count/2)
                ui.visible=false
                idle=true
                portrait=1.
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.54
            var sample=count==24
            var phase=float(j)*2./count
            var t=([.05,.29,.57,1.01,1.50,1.98,2.15,2.30,2.38,2.47,2.63,3.04][j]+(.2 if index==2 and j in [7,8,9] else 0.)) if sample else phase*3.2
            var side=-1 if sample and j<4 else 1
            player.seek(t,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*(Vector3(1.024,1.111,.084*side) if index==1 else Vector3(.756,.837,.0778*side))
            var a=[0.,.6,1.18,.38,.0,.65,1.18,.5,.5,.5,1.35,.1][j] if sample else .56-.47*cos(TAU*phase)
            camera.size=.155 if sample else .232+.061*cos(TAU*phase)
            camera.look_at_from_position(center+xf.basis*Vector3(cos(a),.065,side*sin(a)),center,xf.basis.y)
            update_shadows()
        elif mode=="faces":
            var j=frame%4
            if j==0:
                index=1+(frame/4)%2
                lod=0
                idle=true
                ui.visible=false
                select()
                bone=rig.find_bone("head")
                sun.light_energy=.53
            player.seek(.23,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*(Vector3(1.013,1.017,0) if index==1 else Vector3(.806,.785,0))
            var a=[.0,.7,1.54,-1.12][j]
            camera.size=.805 if index==1 else .612
            camera.look_at_from_position(xf*Vector3(cos(a),.035,sin(a))+center-xf.origin,center,xf.basis.y)
        elif mode=="eye":
            var t=float(frame)/30.
            player.seek(t,true)
            rig.force_update_all_bone_transforms()
            var xf=rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*rig.global_transform.affine_inverse()
            var center=xf*Vector3(1.89,2.556,.57)
            var a=.96-.46*cos(TAU*t/3.2)
            camera.size=.65+.22*cos(TAU*t/3.2)
            camera.look_at_from_position(center+Vector3(cos(a),.05,sin(a)),center)
        else:
            _process(1./24.)
        await RenderingServer.frame_post_draw
        JavaScriptBridge.eval("window.snap("+str(frame)+")",true)
    if mode=="faces":
        var failures=0
        for k in [1,2]:
            index=k
            select()
            if k==1:
                failures+=await blink_tiger(animal)
            else:
                failures+=await blink_dog(animal)
        JavaScriptBridge.eval("window.failures="+str(failures),true)
    if mode=="light":
        portrait=0.
        var failures=0
        for species in 3:
            index=species
            select()
            for rest in [false,true]:
                idle=rest
                play_clip(0)
                var planted=0
                var misses=0
                for k in 8:
                    player.seek(player.current_animation_length*k/8.,true)
                    rig.force_update_all_bone_transforms()
                    angle=(k+.33)*TAU/8.
                    update_view()
                    await RenderingServer.frame_post_draw
                    var mat=backdrop.material
                    var axis:Vector4=mat.get_shader_parameter("body_axis")
                    var rect=Vector2(get_viewport().get_visible_rect().size)
                    var uv0:Vector2=mat.get_shader_parameter("soil_origin")
                    var du:Vector2=mat.get_shader_parameter("soil_u")
                    var dv:Vector2=mat.get_shader_parameter("soil_v")
                    if not (mat.get_shader_parameter("body_shade")>0.):failures+=1
                    for pair in ["hind","fore"]:
                        var mid=Vector3.ZERO
                        for sign_name in ["-1","1"]:
                            mid+=.5*(rig.global_transform*rig.get_bone_global_pose(rig.find_bone(pair+sign_name)).origin)
                        mid.y=0.
                        var screen=camera.unproject_position(mid)/rect
                        var divisor:Vector3=mat.get_shader_parameter("floor_divisor")
                        var ground=(uv0+du*screen.x+dv*screen.y)/divisor.dot(Vector3(1.,screen.x,screen.y))
                        var endpoint=Vector2(axis.x,axis.y) if pair=="hind" else Vector2(axis.z,axis.w)
                        if ground.distance_to(endpoint)>.0001:
                            failures+=1
                            print("Torso drift ",ground.distance_to(endpoint))
                    var legs:PackedVector4Array=mat.get_shader_parameter("legs")
                    for i in 4:
                        var foot=legs[2*i]
                        var ankle=legs[2*i+1]
                        var at=shadows.feet[i]/rect
                        var divisor:Vector3=mat.get_shader_parameter("floor_divisor")
                        var projected=(uv0+du*at.x+dv*at.y)/divisor.dot(Vector3(1.,at.x,at.y))
                        if projected.distance_to(Vector2(foot.x,foot.y))>foot.z or not (ankle.z>0. and foot.w>0. and ankle.w>0.):
                            print("Leg drift ",i," ",projected," ",foot)
                            failures+=1
                    var image=silhouette.get_texture().get_image()
                    for j in surface.get_blend_shape_count():
                        failures+=int(not is_equal_approx(surface.get_blend_shape_value(j),caster.get_blend_shape_value(j)))
                    var high=false
                    for x in range(0,image.get_width(),8):
                        for y in range(0,image.get_height(),8):
                            var pixel=image.get_pixel(x,y)
                            if pixel.a>.8 and pixel.r<.1:high=true
                    failures+=int(not high)
                    for i in 4:
                        if shadows.lift[i]>.04:continue
                        planted+=1
                        # The mask now extends beyond all four screen edges.
                        var pos=Vector2i((shadows.feet[i]-rect*.5)*.5+Vector2(image.get_size())*.5)
                        var found=false
                        for x in range(-2,3):
                            for y in range(-2,3):
                                var sample=image.get_pixel(pos.x+x,pos.y+y)
                                if sample.a>.5 and sample.r>.4:found=true
                        if not found:misses+=1
                print(ANIMALS[index][0]," rest=",rest," planted=",planted," misses=",misses)
                failures+=misses+int(planted==0)
            camera.projection=Camera3D.PROJECTION_ORTHOGONAL
            if index==0:failures+=await blink_elephant(animal)
            if index==1:failures+=await blink_tiger(animal)
            if index==2:failures+=await blink_dog(animal)
        JavaScriptBridge.eval("window.failures="+str(failures),true)
