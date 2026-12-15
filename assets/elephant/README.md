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

LOD0 / LOD1 / LOD2 contain 21,736 / 10,658 / 4,220 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. Separate closed parts overlap at joints. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 68% stance interval measured at most 1.83 mm longitudinal drift after adding travel and 0.43 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the ear fold and trunk attachment in frontal close-ups. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

## Ten-instance playback

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.514 | 13.769 | 0.054 |
| 0 | Harsh | 8.302 | 9.144 | 0.112 |
| 1 | Soft | 4.35 | 8.843 | 0.11 |
| 1 | Harsh | 4.251 | 9.442 | 0.137 |
| 2 | Soft | 2.916 | 6.379 | 0.031 |
| 2 | Harsh | 2.941 | 7.151 | 0.087 |
