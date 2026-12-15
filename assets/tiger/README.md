# Bengal tiger

*Panthera tigris tigris* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/tiger)

The Stalk cycle covers 0.96 m in 1.8 s at 0.5333 m/s along +X. LookAround runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/tiger/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

A continuous facial texture blends the cheek stripes into the profile. Raised eyelids and muzzle contours now catch light during LookAround. The field video closes in on the head.

[Watch the moving-ground field recording](field.mp4). Five additional tail joints delay the tip through each swing. Broader forelegs support the chest, and each paw now has four modeled toes. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

## Checks and limits

The upper and lower eyelids use a Blink morph target in LookAround at all three detail levels. In Godot the sampled weight peaked above 0.99 at each level, returned to zero at both endpoints and stayed at zero during locomotion. Inspect the lid edges around 8.25 seconds in the field recording. Timing is an animation choice.

LOD0 / LOD1 / LOD2 contain 40,060 / 16,998 / 5,070 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. Separate closed parts overlap at joints. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 72% stance interval measured at most 3.31 mm longitudinal drift after adding travel and 0.76 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the cheek ruff, neck texture changes and lower jaw from oblique angles. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

## Ten-instance playback

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.338 | 8.737 | 0.163 |
| 0 | Harsh | 8.402 | 8.83 | 0.18 |
| 1 | Soft | 8.358 | 9.029 | 0.168 |
| 1 | Harsh | 8.435 | 9.377 | 0.162 |
| 2 | Soft | 8.333 | 8.704 | 0.154 |
| 2 | Harsh | 8.31 | 8.587 | 0.149 |
