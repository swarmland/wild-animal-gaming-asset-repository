# African savanna elephant

*Loxodonta africana* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/elephant)

The Walk cycle covers 1.8 m in 1.6 s at 1.1250 m/s along +X. EarFan runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/elephant/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

[Watch the moving-ground field recording](field.mp4). The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

## Checks and limits

LOD0 / LOD1 / LOD2 contain 23,448 / 12,356 / 7,932 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square. Separate closed parts overlap at joints. Each file embeds base color and metallic-roughness maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 68% stance interval measured at most 1.83 mm longitudinal drift after adding travel and 0.43 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Ear shape, skin folds and trunk attachment need further sculpting. Uneven terrain, full behavior coverage and full GPU and skinning profiling remain open.

Original procedural meshes, rigs, animation and textures by myxoh with Codex, under the repository MIT license.


## Ten-instance playback

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.12 | 9.1 | 0.041 |
| 0 | Harsh | 8.182 | 9.251 | 0.129 |
| 1 | Soft | 8.115 | 9.462 | 0.128 |
| 1 | Harsh | 8.131 | 9.398 | 0.129 |
| 2 | Soft | 8.18 | 9.31 | 0.131 |
| 2 | Harsh | 8.152 | 9.405 | 0.123 |
