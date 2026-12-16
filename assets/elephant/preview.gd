extends SceneTree

const SPECIES = "elephant"
const CLIPS = ["Walk", "EarFan"]
const WIDTH = 7.1
const CENTER = Vector3(0.5, 1.62, 0)
var camera: Camera3D
var player: AnimationPlayer
var contact
var checking := false
var elapsed := 0.0
var ear_layer: ShaderMaterial
var dust
var sole_shade

func _initialize():
    setup.call_deferred()

func setup():
    var state := GLTFState.new()
    state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
    var doc := GLTFDocument.new()
    var lod := clampi(int(OS.get_environment("FAUNA_LOD")), 0, 2)
    var path := "res://assets/%s/%s-lod%d.glb" % [SPECIES, SPECIES, lod]
    if doc.append_from_file(path, state) != OK:
        quit(1)
        return
    # Preserve constant foot tracks when transitioning to the standing pose.
    var animal := doc.generate_scene(state, 120.0, false, false)
    root.add_child(animal)
    # Runtime imports need explicit vertex color modulation for the baked shading.
    var hide: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var material := hide.mesh.surface_get_material(0) as BaseMaterial3D
    if not material or not (hide.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR):
        push_error("Missing vertex colors or surface material")
        quit(1)
        return
    material.vertex_color_use_as_albedo = true
    material.vertex_color_is_srgb = false
    player = animal.find_children("*", "AnimationPlayer")[0]
    player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    contact = preload("res://assets/elephant/sole_contact.gd").new(animal, SPECIES)
    for clip in CLIPS:
        player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
    if "--check-stance" in OS.get_cmdline_user_args():
        check_stance(animal)
        return
    camera = Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.size = WIDTH
    root.add_child(camera)
    var world := Environment.new()
    world.background_mode = Environment.BG_COLOR
    world.background_color = Color("#243644")
    world.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    world.ambient_light_color = Color("#e2edff")
    world.ambient_light_energy = 0.55
    # Preserve detail on the sunlit side as the camera circles the model.
    world.tonemap_mode = Environment.TONE_MAPPER_REINHARDT
    world.tonemap_exposure = 1.0
    world.tonemap_white = 1.42
    world.adjustment_enabled = true
    world.adjustment_contrast = 0.956
    world.adjustment_saturation = 1.035
    camera.environment = world
    if "--field-light" in OS.get_cmdline_user_args():
        var daylight := preload("res://assets/elephant/field_light.gd").new()
        daylight.configure(SPECIES, WIDTH)
        if "--perspective" in OS.get_cmdline_user_args():
            for lamp in [daylight.sun, daylight.sky]:
                lamp.directional_shadow_max_distance = WIDTH * 3.5
        world.ambient_light_energy = .34
        world.ambient_light_color = Color("e2eaff")
        root.add_child(daylight)
        ear_layer = preload("res://assets/elephant/ear_light.gd").build(material, daylight.sun, hide.mesh)
        var sheen := ShaderMaterial.new()
        sheen.shader = preload("res://assets/elephant/cornea.gdshader")
        sheen.set_shader_parameter("atlas_size",Vector2(1536,1024))
        sheen.set_shader_parameter("iris",Vector2(122,74))
        sheen.set_shader_parameter("radius",46.)
        sheen.set_shader_parameter("savanna_sun",daylight.sun.global_basis.z)
        sheen.set_shader_parameter("neutral_sky",true)
        sheen.next_pass = ear_layer
        material.next_pass = sheen
    else:
        var bounce := DirectionalLight3D.new()
        bounce.rotation_degrees = Vector3(65, 38, 0)
        bounce.light_energy = 0.095
        bounce.light_color = Color("ffd2af")
        bounce.light_specular = 0.0
        root.add_child(bounce)
        for angle in [35, -130]:
            var light := DirectionalLight3D.new()
            light.rotation_degrees = Vector3(-37, angle, 0)
            light.light_energy = 1.36 if angle == 35 else 0.64
            root.add_child(light)
    if "--check-blink" in OS.get_cmdline_user_args():
        checking = true
        await check_blink(animal)
        return
    if "--sole-shade" in OS.get_cmdline_user_args():
        var floor_layer := CanvasLayer.new()
        floor_layer.layer = -1
        root.add_child(floor_layer)
        # Composite the floor before drawing the animal, so a distant
        # foot's contact shadow cannot paint over a nearer leg.
        world.background_mode = Environment.BG_CANVAS
        world.background_canvas_max_layer = 0
        var stage := WorldEnvironment.new()
        stage.environment = world
        root.add_child(stage)
        var backdrop := ColorRect.new()
        backdrop.color = world.background_color
        backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
        floor_layer.add_child(backdrop)
        backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
        sole_shade = preload("res://assets/elephant/sole_shade.gd").new()
        floor_layer.add_child(sole_shade)
        if not sole_shade.bind(contact):
            push_error("Missing sole ring")
            quit(1)
            return
    if "--dust" in OS.get_cmdline_user_args():
        dust = preload("res://assets/elephant/sole_dust.gd").new()
        root.add_child(dust)
    if "--check-floor" in OS.get_cmdline_user_args():
        checking = true
        if not sole_shade or DisplayServer.get_name()=="headless":
            push_error("Enable contact shading and a rendering display for --check-floor")
            quit(1)
            return
        var failures := await check_floor(sole_shade)
        quit(1 if failures else 0)
        return
    show_pose(0.0)

func check_floor(shade: Node2D) -> int:
    var bg := shade.get_parent().get_child(0) as ColorRect
    # Cover the shadow pass without rebuilding the polygon buffers.
    var cover := ColorRect.new()
    shade.get_parent().add_child(cover)
    cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    cover.color = bg.color
    cover.hide()
    var failures := 0
    for frame in 192:
        show_pose((frame+1)/24.,1./24.)
        if frame%12!=8:
            continue
        cover.hide()
        await RenderingServer.frame_post_draw
        var shaded := root.get_texture().get_image()
        cover.show()
        await RenderingServer.frame_post_draw
        var plain := root.get_texture().get_image()
        cover.color = Color.GREEN
        await RenderingServer.frame_post_draw
        var key := root.get_texture().get_image()
        cover.color = bg.color
        cover.hide()
        var solid := 0
        var painted := 0
        var floor_hits := 0
        for y in range(0,plain.get_height(),4):
            for x in range(0,plain.get_width(),4):
                var a := plain.get_pixel(x,y)
                var b := shaded.get_pixel(x,y)
                if a==key.get_pixel(x,y):
                    solid+=1
                    if absf(a.g-b.g)>.012:
                        painted+=1
                elif a.g-b.g>.025:
                    floor_hits+=1
        print("Floor ",frame," opaque ",solid," changed ",painted," ground ",floor_hits)
        if solid<100 or painted>0 or floor_hits<10:
            failures+=1
    cover.queue_free()
    print("Floor failures ",failures)
    return failures

func show_pose(seconds: float, delta := 0.0):
    var clip: String = CLIPS[int(seconds / 4.0) % 2]
    if player.current_animation != clip:
        if player.current_animation.is_empty():
            player.play(clip, 0.0)
        else:
            contact.begin(player, clip, clip == CLIPS[1])
    player.advance(delta)
    var travel := delta*1.125 if clip==CLIPS[0] else 0.
    if not contact.tracks.is_empty():
        travel = contact.advance_step(delta)
    else:
        contact.resolve()
    if dust: dust.advance(contact,delta,travel)
    if ear_layer:
        preload("res://assets/elephant/ear_light.gd").follow(ear_layer,contact.rig)
    var angle := TAU * seconds / 8.0
    var view := Vector3(sin(angle), 0.16, cos(angle)).normalized()
    var distance_to_subject := WIDTH
    if "--perspective" in OS.get_cmdline_user_args():
        camera.projection = Camera3D.PROJECTION_PERSPECTIVE
        distance_to_subject = WIDTH * 2.55
        camera.fov = rad_to_deg(2.0 * atan(0.5 / 2.55))
    camera.position = CENTER + view * distance_to_subject
    camera.look_at_from_position(camera.position, CENTER)
    if sole_shade:
        sole_shade.project(contact.rig,camera)

func _process(delta):
    if player and camera and not checking:
        elapsed += delta
        show_pose(elapsed, delta)
    return false

# Compare against the rig rest pose. Removing constant glTF tracks can
# leave a foot in its previous stride pose after switching to the idle clip.
# Compare the same sole vertices through stance in a traveling frame.
func check_planted_feet(rig: Skeleton3D) -> bool:
    var phases := {"fore-1foot": 0.0, "fore1foot": 0.5, "hind-1foot": 0.25, "hind1foot": 0.75}
    var slide := 0.0
    var low := INF
    var high := -INF
    player.play(CLIPS[0], 0.0)
    for foot in phases:
        var bone := rig.find_bone(foot)
        var points: PackedVector3Array = contact.soles[bone]
        var sampled := false
        var initial := PackedVector3Array()
        for step in 273:
            var phase := step / 400.0
            player.seek(player.current_animation_length * fposmod(phase - phases[foot], 1.0), true)
            rig.force_update_all_bone_transforms()
            var current := (rig.global_transform * rig.get_bone_global_pose(bone)) * points
            if step == 0:
                initial = current
            var bottom := INF
            for k in current.size():
                bottom = minf(bottom, current[k].y)
                if initial[k].y < 0.005:
                    sampled = true
                    slide = maxf(slide, absf(current[k].x + 1.8 * phase - initial[k].x))
            low = minf(low, bottom)
            high = maxf(high, bottom)
        if not sampled:
            return false
    print("Walk sole slide, min and max clearance (mm) ", Vector3(slide, low, high) * 1000.0)
    return low >= 0.0 and high < 0.002 and slide < 0.00025

func check_stance(animal: Node3D) -> void:
    var skeleton: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    var feet := []
    for foot in ["fore1foot", "fore-1foot", "hind1foot", "hind-1foot"]:
        var bone := skeleton.find_bone(foot)
        if bone < 0:
            push_error("Missing foot bone " + foot)
            quit(1)
            return
        feet.append(bone)
    var worst := 0.0
    var stride := player.get_animation(CLIPS[0]).length
    var idle := player.get_animation(CLIPS[1]).length
    for phase in 16:
        player.play(CLIPS[0])
        player.seek(stride * phase / 16.0, true)
        for blend in [0.0, 0.36]:
            player.play(CLIPS[1], blend)
            player.advance(blend + 0.02)
            for sample in 9:
                player.seek(idle * sample / 8.0, true)
                for bone in feet:
                    var pose := skeleton.get_bone_global_pose(bone)
                    var rest := skeleton.get_bone_global_rest(bone)
                    if not pose.is_finite():
                        push_error("Non-finite foot pose")
                        quit(1)
                        return
                    worst = maxf(worst, pose.origin.distance_to(rest.origin))
            player.play(CLIPS[0])
            player.seek(stride * phase / 16.0, true)
    print(SPECIES, " worst standing foot displacement (mm) ", worst * 1000.0)
    var low := INF
    for bone in feet:
        if contact.soles[bone].is_empty():
            push_error("No sole samples")
            quit(1)
            return
    for phase in 16:
        for direction in 2:
            player.play(CLIPS[direction], 0.0)
            player.seek(player.current_animation_length * phase / 16.0, true)
            player.play(CLIPS[1-direction], 0.36)
            for sample in 25:
                player.advance(0.015)
                contact.resolve()
                for bone in feet:
                    low = minf(low, contact.minimum(bone))
    print(SPECIES, " lowest sole during transitions (mm) ", low * 1000.0)
    if not check_planted_feet(skeleton):
        push_error("Walk sole contact regression")
        quit(1)
        return
    if not check_loading(animal):
        push_error("Trunk probing or pad loading regression")
        quit(1)
        return
    if not check_ears(animal):
        push_error("Ear rig regression")
        quit(1)
        return
    quit(0 if worst < 0.001 and is_finite(low) and low >= 0.0 else 1)

# Sample imported values so a lost or reordered morph track fails here.
func check_loading(animal: Node3D) -> bool:
    var surface: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var probe := surface.find_blend_shape_by_name("Probe")
    if probe < 0:
        return false
    for clip in CLIPS:
        player.play(clip, 0.0)
        var start := 0.0
        var peak := 0.0
        for step in 201:
            player.seek(player.current_animation_length * step / 200.0, true)
            var weight := surface.get_blend_shape_value(probe)
            if not is_finite(weight) or weight < 0.0 or weight > 1.00001:
                return false
            peak = maxf(peak, weight)
            if step == 0:
                start = weight
            elif step == 200 and absf(weight-start) > 0.00001:
                return false
        print(clip, " probe peak ", peak)
        if clip == CLIPS[0] and (peak < 0.18 or peak > 0.19):
            return false
        if clip == CLIPS[1] and peak < 0.99:
            return false
    var offsets := [0.0, 0.5, 0.25, 0.75]
    for leg in 4:
        var label: String = ["ForeNear", "ForeFar", "HindNear", "HindFar"][leg]
        var outer := surface.find_blend_shape_by_name(label + "Outer")
        var inner := surface.find_blend_shape_by_name(label + "Inner")
        if mini(outer, inner) < 0:
            return false
        player.play(CLIPS[0], 0.0)
        for k in 201:
            var u := k / 200.0
            player.seek(player.current_animation_length * fposmod(u - offsets[leg], 1.0), true)
            var a := surface.get_blend_shape_value(outer)
            var b := surface.get_blend_shape_value(inner)
            if not is_finite(a+b) or minf(a,b) < -0.001 or a+b > 1.001:
                return false
            if u >= 0.69 and a+b > 0.001:
                return false
            if u >= 0.13 and u <= 0.51 and a+b < 0.99:
                return false
            if (k == 30 and a-b < 0.6) or (k == 100 and b-a < 0.6):
                return false
        player.play(CLIPS[1], 0.0)
        for k in 33:
            player.seek(player.current_animation_length * k / 32.0, true)
            for index in [outer,inner]:
                if not is_equal_approx(surface.get_blend_shape_value(index), 0.36):
                    return false
    print("Checked outer and inner loading on four feet during Walk and EarFan")
    return true

# Check that both flexible margins are weighted and follow their own tracks.
func check_ears(animal: Node3D) -> bool:
    var source: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var data := source.mesh.surface_get_arrays(0)
    var skeleton: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    for side in ["-1", "1"]:
        var joint := skeleton.find_bone("pinna" + side)
        if joint < 0 or skeleton.get_bone_parent(joint) != skeleton.find_bone("ear" + side):
            return false
        var count := 0
        for bind in source.skin.get_bind_count():
            if source.skin.get_bind_name(bind) != "pinna" + side and source.skin.get_bind_bone(bind) != joint:
                continue
            for i in data[Mesh.ARRAY_BONES].size():
                if data[Mesh.ARRAY_BONES][i] == bind and data[Mesh.ARRAY_WEIGHTS][i] > 0.5:
                    count += 1
        if count == 0:
            return false
        for clip in CLIPS:
            player.play(clip, 0.0)
            var start := Quaternion.IDENTITY
            var travel := 0.0
            for frame in 121:
                player.seek(player.current_animation_length * frame / 120.0, true)
                var q := skeleton.get_bone_pose_rotation(joint)
                if not q.is_finite():
                    return false
                if frame == 0:
                    start = q
                if frame == 120 and start.angle_to(q) > 0.001:
                    return false
                travel = maxf(travel, start.angle_to(q))
            print(clip, " pinna", side, " weighted vertices ", count, " excursion deg ", rad_to_deg(travel))
            if travel < 0.05:
                return false
    return true

# Render a mask of the central iris region using the actual skinned mesh.
# A visible iris before and after closure prevents an empty render passing.
func check_blink(animal: Node3D) -> void:
    if DisplayServer.get_name() == "headless":
        push_error("Use a rendering display for --check-blink")
        quit(1)
        return
    var source: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    var head := rig.find_bone("head")
    var mask := ShaderMaterial.new()
    mask.shader = Shader.new()
    mask.shader.code = """shader_type spatial;
render_mode unshaded;
void fragment() {
    float radius = length(UV * vec2(1536., 1024.) - vec2(122., 74.));
    ALBEDO = radius < 36.0 ? vec3(1., 0., 1.) : vec3(0.);
}"""
    source.material_override = mask
    camera.size = 0.31
    player.play(CLIPS[1])
    var failures := 0
    for side in [-1.0, 1.0]:
        var eye := Vector3(1.89, 2.556, 0.57 * side)
        for angle in [0.42, 1.05, 1.57]:
            var counts := []
            for phase in [-0.15, 0.0, 0.26]:
                player.seek(2.16 + phase, true)
                var transform := rig.global_transform * rig.get_bone_global_pose(head)
                var center := transform * rig.get_bone_global_rest(head).affine_inverse() * rig.to_local(eye)
                camera.look_at_from_position(center + Vector3(cos(angle), 0.02, sin(angle)*side), center)
                await RenderingServer.frame_post_draw
                var frame := root.get_texture().get_image()
                # Count at native resolution so a thin exposed sliver cannot
                # disappear between downsampled pixels.
                var width := frame.get_width()
                var height := frame.get_height()
                var hits := 0
                for x in range(int(width*.22), int(width*.78)):
                    for y in range(int(height*.17), int(height*.83)):
                        var pixel := frame.get_pixel(x, y)
                        if pixel.r > 0.8 and pixel.b > 0.8 and pixel.g < 0.2:
                            if phase == 0.0 and hits < 3:
                                print("Exposed iris pixel ",x,",",y)
                            hits += 1
                counts.append(hits)
            print(SPECIES, " side ", side, " angle ", angle, " iris samples ", counts)
            if counts[0] < 20 or counts[1] != 0 or counts[2] < 20:
                failures += 1
    print("Blink failures ", failures)
    quit(0 if failures == 0 else 1)
