extends SceneTree
func _initialize():
    for lod in 3:
        var state=GLTFState.new()
        var doc=GLTFDocument.new()
        assert(doc.append_from_file("res://assets/wild-dog/wild-dog-lod%d.glb"%lod,state)==OK)
        var animal=doc.generate_scene(state)
        var mesh=animal.find_children("*","MeshInstance3D")[0].mesh
        var ar=mesh.surface_get_arrays(0)
        var hits=0
        var count=0
        for p in ar[Mesh.ARRAY_TEX_UV]:
            p*=2048.
            if p.x<1248. or p.x>1520. or p.y>490.:continue
            count+=1
            var a=(p.x-1384.)/272.
            if min(abs(a*32.-round(a*32.)),abs(a*22.-round(a*22.)),abs(a*14.-round(a*14.)))<.00002:hits+=1
        print(lod," selected ",hits," of ",count)
        animal.free()
    quit()
