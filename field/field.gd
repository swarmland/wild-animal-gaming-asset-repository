extends Node3D

const ANIMALS = [
    ["elephant","African savanna elephant","Loxodonta africana","Walk","EarFan",1.125,8.56,.46],
    ["tiger","Bengal tiger","Panthera tigris tigris","Stalk","LookAround",.96/1.8,3.96,-.19],
    ["wild-dog","African wild dog","Lycaon pictus","Trot","Listen",1.625,2.89,-.034]
]
var available := []
var index := 0
var lod := 0
var idle := false
var paused := false
var elapsed := 0.0
var distance := 0.0
var angle := 0.0
var speed := 1.0
var animal: Node3D
var player: AnimationPlayer
var shadows=preload("res://contact.gd").new()
var rig: Skeleton3D
var foot_indices := []
var camera := Camera3D.new()
var layers := []
var cached_species := -1
var ui := CanvasLayer.new()
var title := Label.new()
var latin := Label.new()
var status := Label.new()
var mode := Label.new()
var buttons := []
var cinematic := false
var timer := 0.0
var transitioning := false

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
    for layer_id in 5:
        var land=preload("res://land.gd").new()
        land.layer_id=layer_id
        layers.append(land)
        if layer_id==4:
            bg.add_child(land)
            continue
        var cache=SubViewport.new()
        cache.size=Vector2i(1580,900)
        cache.disable_3d=true
        cache.transparent_bg=true
        cache.render_target_update_mode=SubViewport.UPDATE_ONCE
        add_child(cache)
        cache.add_child(land)
        var strip=Node2D.new()
        bg.add_child(strip)
        land.set_meta("strip",strip)
        for tile in (1 if layer_id==0 else 2):
            var sprite=Sprite2D.new()
            sprite.centered=false
            sprite.texture=cache.get_texture()
            sprite.position.x=tile*1580
            strip.add_child(sprite)
    bg.add_child(shadows)
    add_child(camera)
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect=Camera3D.KEEP_WIDTH
    var env=Environment.new()
    env.background_mode=Environment.BG_CANVAS
    env.background_canvas_max_layer=0
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color("#e2eaff")
    env.ambient_light_energy=.63
    var world=WorldEnvironment.new()
    world.environment=env
    add_child(world)
    for a in [[-32,48,1.45,"ffe7bd"],[-21,131,2.45,"ffca78"],[-28,-62,.47,"d2edff"]]:
        var light=DirectionalLight3D.new()
        light.rotation_degrees=Vector3(a[0],a[1],0)
        light.light_energy=a[2]
        light.light_color=Color(a[3])
        add_child(light)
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
    var hint=Label.new()
    label(hint,1000,845,19)
    hint.text="Drag to orbit     /     F   Film     /     H   Hide"
    buttons[0].visible=available.size()>1
    buttons[1].visible=available.size()>1
    cinematic=OS.get_environment("FIELD_FILM")=="1"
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
    animal=doc.generate_scene(state)
    add_child(animal)
    rig=animal.find_children("*","Skeleton3D")[0]
    foot_indices.clear()
    for foot in ["fore1foot","fore-1foot","hind1foot","hind-1foot"]:
        foot_indices.append(rig.find_bone(foot))
    shadows.radius=[62,34,31][index]
    player=animal.find_children("*","AnimationPlayer")[0]
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var a=ANIMALS[index]
    title.text=a[1]
    latin.text=a[2]
    if cached_species!=index:
        cached_species=index
        for layer in layers:
            layer.species=index
            layer.queue_redraw()
            if layer.layer_id!=4:
                layer.get_parent().render_target_update_mode=SubViewport.UPDATE_ONCE
    camera.size=a[6]
    play_clip(0)
    update_view()

func play_clip(blend):
    var a=ANIMALS[index]
    var clip=a[4 if idle else 3]
    player.get_animation(clip).loop_mode=Animation.LOOP_LINEAR
    player.play(clip,blend)
    player.advance(0)
    transitioning=blend>0
    status.text=clip.to_upper()+"    /    LOD "+str(lod)
    mode.text="PAUSED" if paused else ("At rest" if idle else "%.2f m/s"%a[5])
    buttons[2].text="Move" if idle else "Rest"
    buttons[3].text="Resume" if paused else "Pause"
    buttons[5].text="LOD  "+str(lod)+"   ↻"

func update_view():
    var a=ANIMALS[index]
    var center=Vector3(a[7],a[6]*.18,0)
    camera.look_at_from_position(center+Vector3(sin(angle),.035,cos(angle))*camera.size,center)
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

func toggle_pause():
    paused=!paused
    buttons[3].text="Resume" if paused else "Pause"
    mode.text="PAUSED" if paused else ("At rest" if idle else "%.2f m/s"%ANIMALS[index][5])

func toggle_idle():
    idle=!idle
    play_clip(.36 if not paused else 0)

func reset_view():
    cinematic=false
    angle=0
    update_view()

func _unhandled_input(event):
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
            KEY_H: ui.visible=!ui.visible
            KEY_F: cinematic=!cinematic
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
        angle=.20*sin(timer*.88)+1.05*smoothstep(6.,9.8,timer)
        update_view()
        for button in buttons:button.visible=false
        for child in ui.get_children():
            if child is Control and child.position.y>800:child.visible=false
    elif not buttons[2].visible:
        for child in ui.get_children():child.visible=true
        buttons[0].visible=available.size()>1
        buttons[1].visible=available.size()>1
    player.advance(delta)
    speed=move_toward(speed,0.0 if idle else 1.0,delta/.36) if transitioning else (0.0 if idle else 1.0)
    distance+=delta*speed*ANIMALS[index][5]*1440.0/camera.size*cos(angle)
    for layer_id in [1,2,3]:
        layers[layer_id].get_meta("strip").position.x=-fposmod(distance*[0,1,.64,1.28][layer_id],1580)
    var birds=layers[4]
    birds.clock=elapsed
    birds.queue_redraw()
    update_shadows()

func update_shadows():
    shadows.feet.clear()
    for bone in foot_indices:
        var pose=rig.get_bone_pose(bone)
        var parent=rig.get_bone_parent(bone)
        while parent>=0:
            pose=rig.get_bone_pose(parent)*pose
            parent=rig.get_bone_parent(parent)
        var p=rig.to_global(pose.origin)
        p.y=0
        shadows.feet.append(camera.unproject_position(p))
    shadows.queue_redraw()
