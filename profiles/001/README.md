# Z Scene profiles 001 — beta registry

- MASTER: editable source, V17.634. [Original release](https://github.com/glaby91/moteur3d-scene/releases/tag/scene-reflect-V17.634). Original archive SHA-256 verified against release.
- DX11 / Vulkan: separate identity geometry profiles from MASTER, preserving source box metadata.
- LT: V17.636 remesh beta, separate experimental geometry.

The four generated packages are registered by exact sizes and SHA-256 in inventory.json. The large ZIPs are currently local artifacts, not uploaded release assets. This registry does not redirect existing scene updates, alter main, or publish a new reference release.

[Compiler implementation](https://github.com/glaby91/moteur3d/tree/experiment/z-scene-compiler-001/tools/z_scene_compiler) · [Tracking issue #98](https://github.com/glaby91/moteur3d/issues/98).

Native startup and benchmark validation pending. MASTER remains editable and is not overwritten by compilation. No hardcoded scene-specific defaults added to the runtime.
