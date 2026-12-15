extends SceneTree

# Measure cumulative ankle travel in the ground frame during low contact.
func _initialize():
    test.call_deferred()

func test():
    var species = "wild-dog"
    for level in 3:
        var doc = GLTFDocument.new()
        var state = GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var path = "res://assets/wild-dog/wild-dog-lod%d.glb" % level
        if doc.append_from_file(path, state) != OK:
            quit(1)
            return
        var animal = doc.generate_scene(state, 120., false, false)
        root.add_child(animal)
        var player = animal.find_children("*", "AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var contact = preload("res://assets/wild-dog/sole_contact.gd").new(animal, species)
        var clips = ["Listen", "Trot"]
        for clip in clips:
            player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
        for fps in [24, 60]:
            var dt = 1. / fps
            var duration = contact.period * (0.55 if contact.period < 1. else 0.78)
            for direction in 2:
                var peaks = []
                for method in 2:
                    var peak = 0.
                    var floor_min = INF
                    var samples = 0
                    for phase in 16:
                        var rest = direction == 0
                        player.play(clips[1-direction], 0.)
                        player.seek(phase * player.current_animation_length / 16., true)
                        contact.rig.force_update_all_bone_transforms()
                        var travel = 0.
                        var speed = 1. if rest else 0.
                        var previous = {}
                        var slide = {}
                        for k in range(ceili(duration * fps) + 1):
                            if k == 1:
                                if method:
                                    contact.begin(player, clips[direction], rest)
                                else:
                                    player.play(clips[direction], .36)
                                    player.advance(0.)
                            if k > 0:
                                player.advance(dt)
                                if method:
                                    travel += contact.advance_step(dt)
                                else:
                                    speed = move_toward(speed, 0. if rest else 1., dt/.36)
                                    travel += speed * dt * contact.gait_speed
                                    contact.resolve()
                            contact.rig.force_update_all_bone_transforms()
                            for foot in contact.soles:
                                var x = contact.joint(foot).origin.x + travel
                                var h = contact.minimum(foot)
                                floor_min = minf(floor_min, h)
                                if k == 0:
                                    slide[foot] = 0.
                                elif h < .003 and previous[foot].y < .003:
                                    slide[foot] += absf(x - previous[foot].x)
                                    peak = maxf(peak, slide[foot])
                                    samples += 1
                                previous[foot] = Vector2(x,h)
                    if samples == 0 or floor_min < -0.00001:
                        push_error("Missing contact samples or a sole penetrated the floor")
                        quit(1)
                        return
                    peaks.append(peak * 1000.)
                print(level, " ", fps, " fps to ", clips[direction], " worst ankle travel mm ", peaks)
                if peaks[1] >= peaks[0] * .2 or peaks[1] > 15.:
                    quit(1)
                    return
        animal.free()
    quit()
