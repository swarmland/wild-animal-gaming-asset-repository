extends SceneTree

const COAT = preload("res://assets/tiger/mantle.gd")

func _initialize():
    run.call_deferred()

func run():
    for lod in 3:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        if doc.append_from_file("res://assets/tiger/tiger-lod%d.glb" % lod,state)!=OK:
            quit(1)
            return
        var animal := doc.generate_scene(state,120.,false,false)
        root.add_child(animal)
        var source: MeshInstance3D = animal.find_children("*","MeshInstance3D")[0]
        var mesh := source.mesh
        var hide := mesh.surface_get_material(0) as BaseMaterial3D
        COAT.attach(hide,false,mesh)
        var shell := hide.next_pass as ShaderMaterial
        var roots: ImageTexture = shell.get_shader_parameter("rest_points")
        for step in range(1,6):
            if not shell or not shell.get_shader_parameter("flank_coat") or shell.get_shader_parameter("rest_points")!=roots or shell.render_priority!=step:
                quit(1)
                return
            for key in ["shin_coat","scapular_coat","ear_rim"]:
                if shell.shader.get_shader_uniform_list().filter(func(u): return u.name==key).size()!=1:
                    quit(1)
                    return
            shell.set_shader_parameter("chest_coat",false)
            if shell.get_shader_parameter("chest_coat")!=false:
                quit(1)
                return
            shell.set_shader_parameter("chest_coat",true)
            shell = shell.next_pass as ShaderMaterial
        var arrays := mesh.surface_get_arrays(0)
        var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
        var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
        var image := roots.get_image()
        if image==null or image.get_width()!=256 or image.get_height()!=ceili(v.size()/256.):
            quit(1)
            return
        var first := {}
        var seams := 0
        var count := 0
        var throat := 0
        var shoulders := Vector2i.ZERO
        var chest_seams := 0
        var chest_uv := {}
        var shin_uv := {}
        var shin_seams := 0
        var legs := Vector4i.ZERO
        var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
        for i in v.size():
            var c := image.get_pixel(i%256,i>>8)
            var p := Vector3(c.r,c.g,c.b)
            if p!=v[i]:
                push_error("Rest position mismatch at vertex %d" % i)
                quit(1)
                return
            var top := .493 if p.x<0. else .405
            if p.y>.086 and p.y<top and absf(p.x)>.205 and absf(p.x)<.80:
                var joint := String(source.skin.get_bind_name(bones[i*4]))
                if joint.is_empty():
                    var rig := source.get_node(source.skeleton) as Skeleton3D
                    joint=String(rig.get_bone_name(source.skin.get_bind_bone(bones[i*4])))
                var limb := ("hind" if p.x<0. else "fore") + ("1" if p.z<0. else "-1")
                if not joint.begins_with(limb):
                    push_error("Unexpected leg mask at %s on %s, expected %s" % [p,joint,limb])
                    quit(1)
                    return
                legs[(0 if p.x<0. else 2)+(0 if p.z>0. else 1)]+=1
                if shin_uv.has(p) and uv[i]!=shin_uv[p]:
                    shin_seams+=1
                shin_uv[p]=uv[i]
            var neck := smoothstep(.38,.53,p.x)*(1.-smoothstep(.716,.83,p.x))*(1.-smoothstep(.10,.196,absf(p.z)))
            var arm := smoothstep(.215,.325,p.x)*(1.-smoothstep(.54,.65,p.x))*smoothstep(.125,.185,absf(p.z))
            var weight := maxf(arm,neck)*smoothstep(.26,.38,p.y)*(1.-smoothstep(.733,.817,p.y))
            var blade := smoothstep(.155,.266,p.x)*(1.-smoothstep(.362,.453,p.x))
            blade*=smoothstep(.125,.185,absf(p.z))*smoothstep(.47,.56,p.y)
            weight=maxf(weight,blade*(1.-smoothstep(.772,.858,p.y)))
            if weight>.5:
                if neck>arm:
                    throat+=1
                elif p.z>0:
                    shoulders.x+=1
                else:
                    shoulders.y+=1
                if chest_uv.has(p) and chest_uv[p]!=uv[i]:
                    chest_seams+=1
                chest_uv[p]=uv[i]
            if p.x<=-.81 or p.x>=.69 or p.y<=.31 or abs(p.z)<=.086:
                continue
            count+=1
            if first.has(p) and uv[i]!=first[p]:
                seams+=1
            first[p]=uv[i]
        print("Shin LOD ",lod," rear then front ",legs," UV duplicates ",shin_seams)
        if legs.x!=legs.y or legs.z!=legs.w or mini(legs.x,legs.z)<30 or shin_seams==0:
            quit(1)
            return
        print("LOD ",lod," roots ",v.size()," flank vertices ",count," shared across UV cuts ",seams)
        print("chest LOD ",lod," neck ",throat," shoulders ",shoulders," UV duplicates ",chest_seams)
        if throat<10 or mini(shoulders.x,shoulders.y)<10:
            quit(1)
            return
        if count<250 or seams==0 or shell!=null:
            quit(1)
            return
        animal.free()
    quit()
