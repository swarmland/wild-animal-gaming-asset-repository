# Play the wild animal starter collection

Unzip the starter package, open its project.godot in Godot 4.7.2 and press F6 on sample/gallery.tscn, or press F5 to start the project. From a terminal in the extracted folder use:

```sh
godot --headless --editor --import
godot --path .
```

Use **Species** to switch between the blue mussel and the seven-spotted lady beetle. **Detail** cycles through three mesh resolutions. **Play / pause** controls the current behavior. Drag to orbit and scroll to zoom. The camera fits each animal to the view while preserving its real-world dimensions in the scene.

Each assets subfolder includes three standalone GLBs, an attribution and species reference sheet, and a turntable. You can import a single GLB into your own game without using the gallery. For an unpackaged checkout, install the animal folders under assets/ before running the scene.
