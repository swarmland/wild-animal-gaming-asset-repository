extends Node3D

const ANIMALS = [
    ["elephant","African savanna elephant","Loxodonta africana","Walk","EarFan",1.125,8.56,.28],
    ["tiger","Bengal tiger","Panthera tigris tigris","Stalk","LookAround",.96/1.8,3.76,-.18],
    ["wild-dog","African wild dog","Lycaon pictus","Trot","Listen",1.625,2.89,-.034]
]
var available := []
var index := 0
var lod := 0
var idle := false
var paused := false
var elapsed := 0.0
var distance := 0.0
var portrait := 0.0
var perspective := true
const RANGE_WIDTHS = 2.55
var angle := 0.0
var animal: Node3D
var player: AnimationPlayer
var shadows=preload("res://contact.gd").new()
var rig: Skeleton3D
var dust
var grounder
var foot_indices := []
var torso_joints := PackedInt32Array()
var lighting := preload("res://field_light.gd").new()
var sun := lighting.sun
var silhouette := SubViewport.new()
var caster: MeshInstance3D
var guard_enabled := true
var coat_hint := Label.new()
var eye_pass: ShaderMaterial
var surface: MeshInstance3D
var shadow_cam := Camera3D.new()
var projection := ShaderMaterial.new()
var camera := Camera3D.new()
var backdrop := TextureRect.new()
var cached_species := -1
var ui := CanvasLayer.new()
var title := Label.new()
var latin := Label.new()
var status := Label.new()
var mode := Label.new()
var buttons := []
var recording := OS.get_environment("FIELD_FILM")=="1"
var cinematic := false
var timer := 0.0

func _ready():
    for i in ANIMALS.size():
        if FileAccess.file_exists(asset_path(i,0)):
            available.append(i)
    if available.is_empty():
        push_error("No animal assets found")
        get_tree().quit(1)
        return
    var bg := CanvasLayer.new()
    bg.layer=-2
    add_child(bg)
    backdrop.size=Vector2(1440,900)
    backdrop.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
    backdrop.material=ShaderMaterial.new()
    backdrop.material.shader=preload("res://habitat.gdshader")
    var file="savanna"
    var dirt=Image.new()
    if dirt.load_png_from_buffer(FileAccess.get_file_as_bytes("res://"+file+".png"))!=OK:
        push_error("Savanna floor texture unavailable")
        return
    dirt.generate_mipmaps()
    backdrop.material.set_shader_parameter("dirt",ImageTexture.create_from_image(dirt))
    bg.add_child(backdrop)
    bg.add_child(shadows)
    add_child(camera)
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect=Camera3D.KEEP_WIDTH
    var env=Environment.new()
    env.background_mode=Environment.BG_CANVAS
    env.background_canvas_max_layer=0
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color("#e2eaff")
    env.ambient_light_energy=.34
    # Compress direct highlights before the compatibility renderer writes 8-bit color.
    env.tonemap_mode=Environment.TONE_MAPPER_REINHARDT
    env.tonemap_exposure=1.0
    env.tonemap_white=1.42
    env.adjustment_enabled=true
    env.adjustment_contrast=.956
    env.adjustment_saturation=1.035
    var world=WorldEnvironment.new()
    world.environment=env
    add_child(world)
    camera.cull_mask=1
    add_child(lighting)
    # Draw the same skinned surface from the field camera with every vertex
    # projected to ground level along the sun direction. Isolate it on layer 3.
    # Leave room beyond the frame for the directional blur kernel.
    silhouette.size=Vector2i(752,470)
    silhouette.transparent_bg=true
    silhouette.render_target_update_mode=SubViewport.UPDATE_ALWAYS
    add_child(silhouette)
    shadow_cam.cull_mask=4
    shadow_cam.projection=Camera3D.PROJECTION_ORTHOGONAL
    shadow_cam.keep_aspect=Camera3D.KEEP_WIDTH
    shadow_cam.environment=Environment.new()
    shadow_cam.environment.background_mode=Environment.BG_COLOR
    silhouette.add_child(shadow_cam)
    projection.shader=preload("res://ground.gdshader")
    backdrop.material.set_shader_parameter("cast_mask",silhouette.get_texture())
    add_child(ui)
    label(title,54,54,45)
    label(latin,57,114,21)
    label(status,1050,66,19)
    status.size.x=330
    status.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
    label(mode,1050,97,17)
    mode.size.x=330
    mode.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
    var bar=ColorRect.new()
    bar.position=Vector2(0,820)
    bar.size=Vector2(1440,80)
    bar.color=Color("142322ef")
    ui.add_child(bar)
    for item in [["‹",32,59,previous],["›",98,59,next],["Behavior",186,180,toggle_idle],["Pause",382,146,toggle_pause],["Side view",548,179,reset_view],["Detail",745,156,detail]]:
        var button=Button.new()
        button.position=Vector2(item[1],834)
        button.size=Vector2(item[2],52)
        button.flat=true
        button.focus_mode=Control.FOCUS_NONE
        button.text=item[0]
        button.add_theme_font_size_override("font_size",23)
        button.pressed.connect(item[3])
        button.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
        ui.add_child(button)
        buttons.append(button)
    label(coat_hint,1050,126,17)
    coat_hint.size.x=330
    coat_hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
    var hint=Label.new()
    label(hint,916,845,18)
    hint.text="Drag to orbit    /    C  Close-up    /    F  Film    /    H  Hide"
    buttons[0].visible=available.size()>1
    buttons[1].visible=available.size()>1
    cinematic=recording
    index=available[0]
    select()

func asset_path(i,level):
    var slug=ANIMALS[i][0]
    return "res://assets/%s/%s-lod%d.glb"%[slug,slug,level]

func label(node,x,y,sz):
    node.position=Vector2(x,y)
    node.add_theme_font_size_override("font_size",sz)
    node.add_theme_color_override("font_color",Color("fff6dd"))
    node.add_theme_color_override("font_shadow_color",Color("15201f83"))
    node.add_theme_constant_override("shadow_offset_y",2)
    ui.add_child(node)

func select():
    var doc=GLTFDocument.new()
    var state=GLTFState.new()
    state.handle_binary_image=GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
    var err=doc.append_from_file(asset_path(index,lod),state)
    if err!=OK:
        push_error(error_string(err))
        get_tree().quit(1)
        return
    if animal:
        animal.visible=false
        animal.queue_free()
    # Preserve constant tracks so standing clips reset the last stride.
    animal=doc.generate_scene(state,120.0,false,false)
    add_child(animal)
    rig=animal.find_children("*","Skeleton3D")[0]
    grounder=preload("res://sole_contact.gd").new(animal,ANIMALS[index][0])
    dust=null
    if index in [0,2]:
        dust=preload("res://sole_dust.gd").new() if index==0 else preload("res://footfall.gd").new()
        animal.add_child(dust)
    foot_indices.clear()
    for foot in ["fore1foot","fore-1foot","hind1foot","hind-1foot"]:
        foot_indices.append(rig.find_bone(foot))
    lighting.configure(ANIMALS[index][0],ANIMALS[index][6])
    torso_joints.clear()
    for joint in ["hind1","hind-1","fore1","fore-1"]:
        torso_joints.append(rig.find_bone(joint))
    var source=animal.find_children("*","MeshInstance3D")[0]
    shadows.soles.visible=false
    if index==0 and not shadows.soles.bind(grounder):
        push_error("Missing elephant sole ring")
    shadows.tiger.clear_pads()
    if index==1 and not shadows.tiger.bind(source,rig):
        push_error("Missing tiger pads")
    shadows.pads.anchors.clear()
    if index==2:shadows.pads.bind(source,rig)
    # Runtime GLTFDocument loads COLOR_0 but leaves the albedo flag off.
    var hide=source.mesh.surface_get_material(0)
    if source.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR:
        hide.vertex_color_use_as_albedo=true
        hide.vertex_color_is_srgb=false
    surface=source
    caster=MeshInstance3D.new()
    caster.name="GroundProjection"
    caster.mesh=source.mesh
    caster.skin=source.skin
    caster.layers=4
    caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    caster.material_override=projection
    caster.extra_cull_margin=6.0
    source.get_parent().add_child(caster)
    caster.transform=source.transform
    caster.skeleton=caster.get_path_to(rig)
    var ray=-sun.global_basis.z
    projection.set_shader_parameter("foot_height",[.31,.104,.063][index])
    projection.set_shader_parameter("ground_offset",-Vector2(ray.x,ray.z)/ray.y)
    backdrop.material.set_shader_parameter("density",.27 if index==1 else .39)
    player=animal.find_children("*","AnimationPlayer")[0]
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var a=ANIMALS[index]
    backdrop.material.set_shader_parameter("savanna_width",a[6] if index!=1 else 0.)
    title.text=a[1]
    latin.text=a[2]
    if cached_species!=index:
        cached_species=index
        var file="forest" if index==1 else "plains"
        var img=Image.new()
        img.load_png_from_buffer(FileAccess.get_file_as_bytes("res://"+file+".png"))
        img.generate_mipmaps()
        backdrop.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
        backdrop.texture=ImageTexture.create_from_image(img)
        var surface_map=backdrop.texture
        if index==1:
            file="trail"
            var trail=Image.new()
            var trail_error=trail.load_png_from_buffer(FileAccess.get_file_as_bytes("res://"+file+".png"))
            if trail_error==OK:
                trail.generate_mipmaps()
                surface_map=ImageTexture.create_from_image(trail)
            else:
                push_error("Forest floor texture unavailable")
        backdrop.material.set_shader_parameter("overhead",surface_map!=backdrop.texture)
        backdrop.material.set_shader_parameter("plate",surface_map)
        distance=0
        backdrop.material.set_shader_parameter("offset",0.)
    var sheen=ShaderMaterial.new()
    sheen.shader=preload("res://cornea.gdshader")
    sheen.set_shader_parameter("habitat",backdrop.texture)
    sheen.set_shader_parameter("atlas_size",Vector2(1536,1024) if index==0 else Vector2(2048,2048))
    sheen.set_shader_parameter("iris",Vector2(122,74) if index==0 else Vector2(110,73))
    sheen.set_shader_parameter("radius",[46.,56.,53.][index])
    sheen.set_shader_parameter("forest",index==1)
    if index==0:
        sheen.set_shader_parameter("savanna_sun",sun.global_basis.z)
        sheen.next_pass=preload("res://ear_light.gd").build(hide,sun,surface.mesh)
    if index in [1,2]:
        preload("res://ear_light.gd").filter_skin(hide)
    if index==2:
        sheen.next_pass=preload("res://leg_depth.gd").build(sun,hide.albedo_texture)
        sheen.set_shader_parameter("plains_sun",sun.global_basis.z)
    if index==1:
        sheen.set_shader_parameter("nasal_color",hide.albedo_texture)
        sheen.set_shader_parameter("nasal_normal",hide.normal_texture)
        var canopy=ShaderMaterial.new()
        canopy.shader=preload("res://canopy.gdshader")
        canopy.render_priority=6
        canopy.set_shader_parameter("ground_offset",projection.get_shader_parameter("ground_offset"))
        canopy.set_shader_parameter("pigment",hide.albedo_texture)
        sheen.next_pass=canopy
        sheen.render_priority=7
    eye_pass=sheen
    update_coat()
    camera.size=a[6]
    play_clip(0)
    update_view()

func play_clip(blend):
    var a=ANIMALS[index]
    var clip=a[4 if idle else 3]
    player.get_animation(clip).loop_mode=Animation.LOOP_LINEAR
    if blend>0:
        grounder.begin(player,clip,idle)
    else:
        grounder.tracks.clear()
        player.play(clip,0.)
        player.advance(0.)
    status.text=clip.to_upper()+"    /    LOD "+str(lod)
    mode.text="PAUSED" if paused else ("At rest" if idle else "%.2f m/s"%a[5])
    buttons[2].text="Move" if idle else "Rest"
    buttons[3].text="Resume" if paused else "Pause"
    buttons[5].text="LOD  "+str(lod)+"   ↻"

func update_view():
    var a=ANIMALS[index]
    var center=Vector3(a[7],a[6]*.18,0)
    var target=Vector3([1.54,.975,.739][index],[2.46,1.045,.799][index],0)
    center=center.lerp(target,portrait)
    # Ease exposure down on the sunlit brow as it fills the frame.
    sun.light_energy=(.76 if index==1 else .85 if index==2 else 1.04)*lerpf(1.,.34 if index==2 else .42,portrait)
    if index==0:
        eye_pass.next_pass.set_shader_parameter("strength",sun.light_energy)
    if index==2:
        eye_pass.next_pass.set_shader_parameter("ear_energy",sun.light_energy)
    lighting.sky.light_energy=lerpf(.44,.34,portrait)
    camera.size=lerpf(a[6],[4.38,1.40,1.14][index],portrait)
    # Map the ground plane back into the wide shot as the lens moves in.
    var scale_ratio=camera.size/a[6]
    backdrop.material.set_shader_parameter("view_scale",scale_ratio)
    backdrop.material.set_shader_parameter("rise",(center.y/a[6]-.18)*1.6)
    backdrop.material.set_shader_parameter("focus",portrait)
    # A positive yaw moves the far ground to screen right. Read farther
    # left on the panorama. Two complete texture periods close a full orbit.
    backdrop.material.set_shader_parameter("pan",-1.80*wrapf(angle,-PI,PI)/TAU)
    backdrop.material.set_shader_parameter("origin",[.014,.081,-.116][index])
    # Keep ground shading continuous until the soil leaves the frame.
    shadows.visible=.5+.5*scale_ratio-(center.y/a[6]-.18)*1.6>.625
    var view=Vector3(sin(angle),.088,cos(angle)).normalized()
    var distance_to_subject=camera.size
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    if perspective:
        # Keep the tripod distance during the zoom. Only the angle of view changes.
        distance_to_subject=RANGE_WIDTHS*a[6]
        camera.projection=Camera3D.PROJECTION_PERSPECTIVE
        camera.fov=rad_to_deg(2.*atan(.5*camera.size/distance_to_subject))
        for lamp in [sun,lighting.sky]:
            lamp.directional_shadow_max_distance=distance_to_subject+.94*a[6]
    camera.look_at_from_position(center+view*distance_to_subject,center)
    update_ground(a[6])

func update_ground(width):
    var mat=backdrop.material
    mat.set_shader_parameter("floor_divisor",Vector3(1.,0.,0.))
    if camera.projection==Camera3D.PROJECTION_PERSPECTIVE:
        # Intersect each view ray with y=0. Both the XZ numerator and
        # the ray's downward component are affine across the viewport.
        var eye=camera.global_position/width
        var span=2.*tan(deg_to_rad(camera.fov)*.5)
        var axes=camera.global_basis
        var du=axes.x*span
        var dv=-axes.y*span*(900./1440.)
        var ray=-axes.z-.5*(du+dv)
        mat.set_shader_parameter("floor_divisor",-Vector3(ray.y,du.y,dv.y))
        var i=0
        for v in [ray,du,dv]:
            var point=eye.y*v-eye*v.y
            mat.set_shader_parameter(["soil_origin","soil_u","soil_v"][i],Vector2(point.x,point.z))
            i+=1
        update_shadows()
        return
    # Project the ground origin and two horizontal basis vectors into UVs.
    # The inverse maps any pixel back to the same patch of soil during orbit.
    var viewport_size=Vector2(get_viewport().get_visible_rect().size)
    var origin=camera.unproject_position(Vector3.ZERO)/viewport_size
    var across=camera.unproject_position(Vector3.RIGHT*width)/viewport_size-origin
    var depth=camera.unproject_position(Vector3.BACK*width)/viewport_size-origin
    var floor_map=Transform2D(across,depth,origin).affine_inverse()
    backdrop.material.set_shader_parameter("soil_origin",floor_map.origin)
    backdrop.material.set_shader_parameter("soil_u",floor_map.x)
    backdrop.material.set_shader_parameter("soil_v",floor_map.y)
    update_shadows()

func previous():
    index=available[(available.find(index)-1+available.size())%available.size()]
    select()

func next():
    index=available[(available.find(index)+1)%available.size()]
    select()

func detail():
    var t=player.current_animation_position
    lod=(lod+1)%3
    select()
    player.seek(t,true)
    update_shadows()

func update_coat():
    var hide=surface.mesh.surface_get_material(0)
    hide.next_pass=eye_pass
    coat_hint.visible=index!=0
    coat_hint.text="G   /   Guard hairs "+("on" if guard_enabled else "off")
    if guard_enabled and index!=0:
        preload("res://mantle.gd").attach(hide,index==2,surface.mesh)

func toggle_pause():
    paused=!paused
    buttons[3].text="Resume" if paused else "Pause"
    mode.text="PAUSED" if paused else ("At rest" if idle else "%.2f m/s"%ANIMALS[index][5])

func toggle_idle():
    idle=!idle
    play_clip(.36 if not paused else 0)

func reset_view():
    cinematic=false
    portrait=0.0
    angle=0
    update_view()

func _unhandled_input(event):
    if recording:return
    if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
        cinematic=false
        angle+=event.relative.x*.007
        update_view()
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_LEFT: previous()
            KEY_RIGHT: next()
            KEY_SPACE: toggle_pause()
            KEY_B: toggle_idle()
            KEY_L: detail()
            KEY_G:
                if index!=0:
                    guard_enabled=!guard_enabled
                    update_coat()
            KEY_H: ui.visible=!ui.visible
            KEY_C:
                cinematic=false
                portrait=1.0 if portrait<.5 else 0.0
                update_view()
            KEY_F:
                cinematic=!cinematic
                portrait=0.0
                update_view()
            KEY_R: reset_view()

func _process(delta):
    if paused or not player:return
    elapsed+=delta
    if cinematic:
        timer+=delta
        if timer>10.00001:
            timer-=10
            idle=false
            next()
        if timer>=6 and not idle:toggle_idle()
        portrait=smoothstep(6.2,9.65,timer)
        angle=.20*sin(timer*.88)+(1.36 if index==0 else 1.05)*smoothstep(6.,9.8,timer)
        update_view()
        for button in buttons:button.visible=false
        for child in ui.get_children():
            if child is Control and child.position.y>800:child.visible=false
    elif not buttons[2].visible:
        for child in ui.get_children():child.visible=true
        buttons[0].visible=available.size()>1
        buttons[1].visible=available.size()>1
    player.advance(delta)
    var travel=0. if idle else delta*ANIMALS[index][5]
    if not grounder.tracks.is_empty():
        travel=grounder.advance_step(delta)
    if dust: dust.advance(grounder,delta,travel)
    distance+=travel*1440.0/ANIMALS[index][6]
    backdrop.material.set_shader_parameter("offset",distance/1440.0)
    update_shadows()

func update_shadows():
    if index==2:
        preload("res://leg_depth.gd").follow(eye_pass.next_pass,rig)
    if index==1:
        preload("res://leg_depth.gd").follow(eye_pass.next_pass,rig)
        eye_pass.next_pass.set_shader_parameter("trail_offset",backdrop.material.get_shader_parameter("offset"))
    if index==0:
        preload("res://ear_light.gd").follow(eye_pass.next_pass,rig)
    for i in surface.get_blend_shape_count():
        caster.set_blend_shape_value(i,surface.get_blend_shape_value(i))
    backdrop.material.set_shader_parameter("soft_radius",clampf([.039,.022,.015][index]*720./camera.size,2.75,7.))
    shadow_cam.global_transform=camera.global_transform
    shadow_cam.projection=camera.projection
    var margin=silhouette.size.x/720.
    if camera.projection==Camera3D.PROJECTION_PERSPECTIVE:
        shadow_cam.fov=rad_to_deg(2.*atan(margin*tan(deg_to_rad(camera.fov)*.5)))
    else:
        shadow_cam.size=camera.size*margin
    shadows.feet.clear()
    shadows.lift.clear()
    shadows.widths.clear()
    if not shadows.visible:
        backdrop.material.set_shader_parameter("body_shade",0.)
        return
    var pixels=1440./camera.size
    var pad=[.31,.104,.063][index]
    shadows.radius=pixels*pad
    # Follow the paired shoulder and hip pivots in the same ground
    # coordinates used to place the soil, independent of camera azimuth.
    var joints=PackedVector3Array()
    for joint in torso_joints:
        joints.append(rig.global_transform*rig.get_bone_global_pose(joint).origin)
    var width=ANIMALS[index][6]
    var hip=(joints[0]+joints[1])*.5
    var shoulder=(joints[2]+joints[3])*.5
    var spread=[.79,.34,.265][index]
    var height=maxf(.01,(hip.y+shoulder.y)*.5)
    backdrop.material.set_shader_parameter("body_axis",Vector4(hip.x,hip.z,shoulder.x,shoulder.z)/width)
    backdrop.material.set_shader_parameter("body_radius",spread/width)
    backdrop.material.set_shader_parameter("body_shade",clampf(spread/height*.60,.14,.34))
    var limbs=PackedVector4Array()
    for bone in foot_indices:
        # Use the actual sole, including the change in contact as the toes
        # roll off the ground. The minimum clearance controls density.
        var pose=rig.global_transform*rig.get_bone_global_pose(bone)
        var samples=pose*grounder.soles[bone]
        var low=INF
        for point in samples:
            low=minf(low,point.y)
        var p=Vector3.ZERO
        var sum=0.
        var left=INF
        var right=-INF
        for point in samples:
            var h=(point.y-low)/pad
            if h>.32:continue
            var weight=1./(1.+h*h*100.)
            p+=point*weight
            sum+=weight
            var lateral=camera.global_basis.x.dot(point)
            left=minf(left,lateral)
            right=maxf(right,lateral)
        p/=sum
        # Sample the lower limb at two heights. A higher occluder
        # blocks a smaller solid angle of sky over a broader patch.
        var proximal=rig.global_transform*rig.get_bone_global_pose(rig.get_bone_parent(bone)).origin
        for anchor in [p.lerp(pose.origin,.65),pose.origin.lerp(proximal,.54)]:
            var h=maxf(anchor.y,low)
            var radius=1.06*pad+.65*h
            limbs.append(Vector4(anchor.x/width,anchor.z/width,radius/width,pow(pad/radius,2.)))
        p.y=0.
        shadows.widths.append(pixels*clampf((right-left)*.54,pad*.48,pad*1.3))
        shadows.lift.append(maxf(0.,low)/pad)
        shadows.feet.append(camera.unproject_position(p))
    backdrop.material.set_shader_parameter("legs",limbs)
    shadows.soles.visible=index==0 and shadows.detailed and shadows.soles.frames.size()==4
    if shadows.soles.visible:shadows.soles.project(rig,camera)
    shadows.tiger.visible=shadows.detailed and shadows.tiger.frames.size()==20
    if shadows.tiger.visible:shadows.tiger.project(rig,camera)
    shadows.pads.visible=shadows.detailed and not shadows.pads.anchors.is_empty()
    if shadows.pads.visible:shadows.pads.project(rig,camera)
    shadows.queue_redraw()
