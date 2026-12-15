# African savanna elephant

*Loxodonta africana* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/elephant)

The Walk cycle covers 1.8 m in 1.6 s at 1.1250 m/s along +X. EarFan runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/elephant/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

The field camera now moves in during EarFan so you can inspect the ear roots, trunk and tusks in motion. The elephant mesh and animation are unchanged in this revision.

[Watch the moving-ground field recording](field.mp4). Four additional tail joints carry the swing into a strand tuft. The ear roots now flex, and the trunk tip and toenails have modeled relief. The torso shifts during the stride and breathes at rest. The leg chains compensate for the torso offset to preserve the foot trajectories.

## Checks and limits

LOD0 / LOD1 / LOD2 contain 33,080 / 15,418 / 6,288 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square and all UV triangles had nonzero area. Separate closed parts overlap at joints. Each GLB embeds base color, metallic-roughness and normal maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 121 samples per clip per LOD. For each foot, 101 samples over the 68% stance interval measured at most 1.83 mm longitudinal drift after adding travel and 0.43 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Check the ear fold and trunk attachment in frontal close-ups. The five-minute uneven-terrain test, complete gait coverage and separate GPU and skinning measurements remain open.

## Sources

Original meshes, skeleton, weights, animations and procedural surface maps by myxoh with Codex. The embedded color sheet and the layered habitat backdrop in the field recording were generated with OpenAI image generation for this project. The linked species page is an anatomy reference. All submitted assets are offered under the repository MIT license.

## Ten-instance playback

Godot 4.7.2 Mobile on Metal, Apple M5 Pro, 1920 × 1080. Ten independently animated instances shared the mesh and textures. Each lighting pass used 30 warm-up frames and 60 measured frames with VSync disabled. The final draw count was 10 in each pass. Animation time covers CPU calls to advance all ten players. The GPU counter returned zero and is unavailable. These are frame intervals under ambient and directional light. HDRI and isolated skinning measurements remain open.

| LOD | Lighting | Median frame ms | P95 frame ms | Median animation ms |
| --- | --- | ---: | ---: | ---: |
| 0 | Soft | 8.255 | 9.123 | 0.059 |
| 0 | Harsh | 8.179 | 9.046 | 0.192 |
| 1 | Soft | 8.089 | 9.241 | 0.203 |
| 1 | Harsh | 8.336 | 9.116 | 0.177 |
| 2 | Soft | 8.055 | 9.129 | 0.188 |
| 2 | Harsh | 8.14 | 9.095 | 0.186 |
