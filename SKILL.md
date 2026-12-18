---
name: pixel-water-and-25d-layers
description: Add stepped pixel water, walkable ground, bridges, elevation and 2.5D depth occlusion to isometric pixel maps for Godot 4 or Canvas2D. Includes offline water and collision checks.
---

# Pixel Water and 2.5D Layers

Use the directory containing this file as `S`. Work on a project copy. The supplied tools target a 640×360 map. Use Python 3.10+ with Pillow, or substitute `uv run --with pillow python` for `python`. The original ImageMagick backend remains a fallback.

## Establish a matching base

Use the existing base artwork whenever available. When the user wants new artwork, use Codex built-in image generation for the visible scene. For example:

> Create an opaque 16:9, 2:1 isometric pixel-art riverbank. Keep broad walkable paths, uninterrupted water surfaces and clear bridge supports. Use a neutral daylight palette and distinct shore edges. Leave foam, spray, moving highlights, actors, text and interface elements out of the static artwork.

Inspect references with `view_image` before edits. Preserve the supplied perspective, crop and landmark coordinates. Save the returned art separately and verify the logical size before tracing layers. For a new wide scene, `$pixel-scene-craft` can prepare a 640×360 layout or refine it tile by tile. Avoid resizing existing physics maps independently. Image generation is unnecessary for an existing map with matching layers.

```sh
python "$S/scripts/pixel_layer_utils.py" grid base.png grid.png
```

Inspect the overlay. Map shores, stairs, bridge edges and occluder footprints in original coordinates. Sample real floor and water colors. Generate **data layers deterministically** from geometry, masks and measured scene coordinates. A generated color illustration cannot encode exact per-pixel collision or depth data.

## Build four aligned PNGs

Use [pixel_layer_utils.py](scripts/pixel_layer_utils.py) from a local project script. Add its directory to the script import path. Use 8-bit channels, lossless PNG and nearest-neighbor sampling. Keep the art and masks registered.

- **base.png** (RGB) contains the clean artwork. Where necessary remove static foam only in the affected area. Compare dry pixels with the source.
- **water.png** (RGB) uses R for zone, G for shoreline distance or fall height, B for exposed obstacle or impact distance. R values are 0 dry, 32 wet sand, 96 pool, 128 creek, 192 ocean, 224 rapid and 255 waterfall. Use `edt_2d` with the [water formulas](references/water-archetypes-cheatsheet.md). Keep exposed rocks, rails and bridges dry. Exclude submerged rocks from obstacle foam. For a quiet pond use 96 with B=255.
- **walk.png** (RGB) starts with R=255 walkable and 0 blocked. Use `encode_walk_sdf` to encode signed distance around 128. G stores elevation in quarter pixels. B identifies material (40 wood, 80 sand, 120 carpet, 160 trail, 200 stone, 240 wet sand). Keep ramps continuous. Allow passage under the canopy while blocking trunks.
- **depth.png** (RGBA) sets A=0 for floor and 255 for vertical occluders. Use `encode_depth_v2` with ground-contact depth D = foot y + elevation, exact depths and canopy/soft masks. R stores floor(D/2), B stores 255 for odd D and 0 for even D. G is 0 solid, 128 canopy, 255 low foliage. Preserve the alpha channel. Use the original orthographic geometry when available and perimeter flood extraction or measured polygons otherwise.

## Verify before integration

```sh
python "$S/scripts/pixel_layer_utils.py" qa-water base.png water.png water-frames.png
python "$S/scripts/qa_walk_depth.py" base.png walk.png depth.png - walk-overlay.png
```

Replace the dash with the scene metadata JSON to include spawn, NPC, seat and portal anchors. Inspect both images with `view_image`. Read the JSON even if the process succeeds. Check V2 depth and walk distance fields, disconnected paths, elevation jumps, blocked anchors and leg clipping. Compare dry areas across all four frames. Check wave direction and highlight cadence at native scale.

## Runtime

For Godot 4, bind [water](shaders/pixel_water_25d.gdshader) to the base and [depth occlusion](shaders/actor_depth_occlude.gdshader) to each actor. See [scene layers](templates/scene_layers.gd) and [movement](templates/player_25d.gd). Update actor depth from ground contact and elevation each frame. Keep data textures lossless with no filtering or mipmaps.

For Canvas2D, use the same channel decoding, disable smoothing and implement the stepped timing from `render_water_frame` (7 FPS ocean/creek, 9 FPS falls/rapids, 3 FPS calm pond). Confirm actual runtime rendering separately from offline checks. Deliver the layers, measured diagnostics and integration changes relevant to the project.
