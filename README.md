# Pixel Water and 2.5D Layers for Codex

Adapted from [cayden970207/pixel-water-and-25d-layers](https://github.com/cayden970207/pixel-water-and-25d-layers), part of [Pixel Barista](https://github.com/cayden970207/pixel-barista). The upstream [license](LICENSE) and history are preserved.

Start with a 640×360 isometric scene. Use Codex built-in image generation when you need new base artwork. Construct the water, walk and depth layers locally to preserve numeric channel values.

![Upstream coastal shader example](samples/demo_water_ocean.gif)

This fork adds local Pillow support for PNG layers, dimensions and depth alpha checks, alongside the original ImageMagick option. The [shaders](shaders) and [Godot templates](templates) come from upstream. Use Python 3.10+ with Pillow or uv. Run `python -m unittest discover -s tests` with Pillow for the offline checks.

## Install in Codex

Ask Codex to run the following request.

> Use $skill-installer to install the repository root of https://github.com/juliarainbowx/pixel-water-and-25d-layers as `pixel-water-and-25d-layers` (path `.`, explicit name `pixel-water-and-25d-layers`).

## Try it

> Use $pixel-water-and-25d-layers to add stepped river water and bridge walkability to this 640×360 map. Show the four-frame water preview and flag any unreachable paths.

See [SKILL.md](SKILL.md) for the workflow and commands. The image tool runs inside Codex. The local scripts need no image provider keys.

## Related Codex skills

[pixel-character-craft](https://github.com/juliarainbowx/pixel-character-craft) · [pixel-scene-craft](https://github.com/juliarainbowx/pixel-scene-craft)
