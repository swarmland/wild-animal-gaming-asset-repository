extends SceneTree

const LIGHT := preload("res://assets/elephant/ear_light.gd")
func _initialize():
    sample.call_deferred()

func sample():
    var previous: Texture2D
    for lod in 3:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var path := "res://assets/elephant/elephant-lod%d.glb" % lod
        if doc.append_from_file(path, state) != OK:
            quit(1)
            return
        var animal := doc.generate_scene(state, 120.0, false, false)
        root.add_child(animal)
        var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
        var mesh: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
        var player: AnimationPlayer = animal.find_children("*", "AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var sun := DirectionalLight3D.new()
        root.add_child(sun)
        var layer := LIGHT.build(mesh.mesh.surface_get_material(0),sun)
        var cells: Texture2D = layer.next_pass.get_shader_parameter("cells")
        if cells == null or cells.get_size() != Vector2(256,256) or (previous != null and cells != previous):
            push_error("Missing or unshared elephant hide texture")
            quit(1)
            return
        previous = cells
        var arrays := mesh.mesh.surface_get_arrays(0)
        var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
        var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
        var affected := 0
        for i in uv.size():
            var t := uv[i]*Vector2(1536,1024)
            var cheek := t.x>914. and t.x<1112.5 and t.y>603. and t.y<952.
            var shaft := t.x>248. and t.x<518. and t.y>670. and t.y<960.
            if cheek or shaft:
                affected += 1
                if verts[i].x<1.5 or verts[i].y<1.69 or absf(verts[i].z)>.63:
                    push_error("Fine creases extend beyond the head and upper trunk")
                    quit(1)
                    return
        print(lod," head mask vertices ",affected)
        if affected == 0:
            quit(1)
            return
        var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
        var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
        var anchors := ["near_ear","near_top","far_ear","far_top"]
        var ids := []
        var joints := []
        for i in mesh.skin.get_bind_count():
            var bone := rig.find_bone(mesh.skin.get_bind_name(i))
            joints.append(bone if bone>=0 else mesh.skin.get_bind_bone(i))
        rig.force_update_all_bone_transforms()
        LIGHT.follow(layer,rig)
        for key in anchors:
            var ref: Vector3 = layer.next_pass.get_shader_parameter(key)
            var idx := -1
            var distance := INF
            for i in verts.size():
                var p := uv[i]*Vector2(1536,1024)
                if p.y<127 or p.y>490 or not ((p.x>=1007 and p.x<=1198) or (p.x>=1355 and p.x<=1535)):
                    continue
                var d := verts[i].distance_to(ref)
                if d<distance:
                    distance=d
                    idx=i
            if idx<0:
                quit(1)
                return
            ids.append(idx)
        for clip in ["Walk","EarFan"]:
            player.play(clip,0.)
            var peak := 0.
            var drift := 0.
            var blended := 0.
            var count := roundi(player.current_animation_length*120.)
            for frame in count:
                player.seek(frame/120.,true)
                rig.force_update_all_bone_transforms()
                LIGHT.follow(layer,rig)
                for k in anchors.size():
                    var center: Vector3 = layer.next_pass.get_shader_parameter(anchors[k])
                    var idx: int = ids[k]
                    var point := Vector3.ZERO
                    for j in 4:
                        var bind := bones[4*idx+j]
                        var xf := rig.global_transform*rig.get_bone_global_pose(joints[bind])*mesh.skin.get_bind_pose(bind)
                        point += (xf*verts[idx])*weights[4*idx+j]
                    peak=maxf(peak,center.distance_to(point))
                    var bone := rig.find_bone("ear-1" if k<2 else "ear1")
                    var local := rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
                    drift=maxf(drift,point.distance_to(local*verts[idx]))
                    var head := LIGHT.skin_pose(rig,"head")
                    var approx := (local*verts[idx]).lerp(head*verts[idx],.24 if k%2 else .28)
                    blended=maxf(blended,point.distance_to(approx))
                    if not point.is_finite() or not center.is_finite() or signf(center.z)!=signf(verts[idx].z):
                        quit(1)
                        return
            print(lod," ",clip," ",count," poses, max gap mm ",peak*1000," rigid drift mm ",drift*1000," blended mm ",blended*1000)
            if peak>.11 or blended>.025 or blended>=drift:
                quit(1)
                return
        animal.free()
        sun.free()
    quit()
