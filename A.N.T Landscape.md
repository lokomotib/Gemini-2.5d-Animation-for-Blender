---
name: ant-landscape-video-generator
description: Generate procedural 3D terrains, eroded landscapes, water planes, and animated flythrough videos in Blender 5.2.3 LTS without relying on legacy add-ons. Use when creating environment shots, B-roll backgrounds, or 3D landscape animations from text descriptions.
---
# A.N.T. Landscape Procedural Video Skill (Blender 5.2.3)

## Overview
This skill translates natural-language environment prompts into structured JSON configuration files executed by `generate_ant_landscape.py` in **Blender 5.2.3 LTS**. It replicates all core A.N.T. Landscape capabilities—multi-fractal noise synthesis, spatial falloff envelopes, geological strata terracing, hydraulic/thermal erosion, vertex weight masks, procedural slope/altitude/erosion shading, physical sky lighting, and camera flythrough rendering—with zero external add-on dependencies.

## Execution Workflow
1. **Analyze the Visual Prompt:** Extract the target biome, geological features (ridges, terraces, craters, dunes), water presence, lighting mood, video duration, and target aspect ratio (`9:16` vertical or `16:9` horizontal).
2. **Select Biome Baseline:** Match the requested terrain to the closest profile in the **Biome-to-Parameter Mapping** table below, then adjust `height`, `noise_size`, `strata_type`, and `erosion_iterations` to fit the scene description.
3. **Generate JSON Config:** Write the complete parameter dictionary to a local JSON file (e.g., `landscape_config.json`), setting `resolution_x`, `resolution_y`, and `render_output_path` to the desired `.mp4` destination (or `""` to build the `.blend` scene without auto-rendering).
4. **Execute Headless Blender Render:** Run Blender 5.2.3 from the command line, passing the JSON file after the `--` separator:
   ```bash
   blender -b -P generate_ant_landscape.py -- landscape_config.json
   ```
5. **Verify Output:** Confirm the rendered MP4 exists at `render_output_path` and verify terrain framing before compositing 2D character layers, captions, or voiceover audio.

---

## Biome-to-Parameter Mapping
| Biome / Scene Type | `noise_type` | `basis` | `falloff_type` | `strata_type` | `erosion_iterations` | `water_plane` / `water_level` | Key Overrides |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Alpine Peaks** | `ridged_multifractal` | `PERLIN_ORIGINAL` | `radial_cosine` | `none` | `30` | `false` / `0.0` | `height: 2.6`, `gain: 2.2`, `noise_depth: 7` |
| **Desert Sand Dunes** | `dunes` | `PERLIN_NEW` | `none` | `none` | `5` | `false` / `0.0` | `height: 1.1`, `distortion: 0.65`, `noise_size: 3.2` |
| **Red Rock Canyon / Mesa** | `canyon` | `PERLIN_ORIGINAL` | `none` | `terrace` | `22` | `false` / `0.0` | `height: 2.4`, `strata_steps: 8.0`, `strata_strength: 0.55` |
| **Tropical Island / Archipelago** | `hybrid_multifractal` | `PERLIN_ORIGINAL` | `radial_cosine` | `smooth` | `25` | `true` / `0.28` | `height: 1.8`, `falloff_radius: 0.85`, `strata_steps: 4.0` |
| **Volcanic Caldera** | `hetero_terrain` | `VORONOI_CRACKLE` | `radial_cosine` | `none` | `20` | `true` / `0.15` | `height: 2.0`, `height_invert: true`, `falloff_radius: 0.9` |
| **Alien Cracked Flats** | `voronoi_crackle` | `VORONOI_CRACKLE` | `box` | `sharp` | `10` | `false` / `0.0` | `height: 0.75`, `noise_size: 1.8`, `strata_steps: 5.0` |
| **Rolling Highland Hills** | `fbm` | `BLENDER` | `none` | `none` | `18` | `true` / `0.10` | `height: 1.2`, `noise_size: 3.5`, `dimension: 1.1` |

---

## JSON Configuration Schema Reference
All fields below are supported in the JSON payload passed to `generate_ant_landscape.py`:
```json
{
  "name": "ANT_Terrain",
  "subdivisions_x": 256,
  "subdivisions_y": 256,
  "mesh_size_x": 10.0,
  "mesh_size_y": 10.0,
  "random_seed": 42,
  "noise_type": "ridged_multifractal",
  "basis": "PERLIN_ORIGINAL",
  "noise_size": 2.5,
  "noise_depth": 6,
  "dimension": 1.0,
  "lacunarity": 2.0,
  "offset": 1.0,
  "gain": 2.0,
  "turbulence": 2.5,
  "distortion": 0.5,
  "height": 2.2,
  "height_offset": 0.0,
  "height_invert": false,
  "falloff_type": "radial_cosine",
  "falloff_radius": 0.9,
  "strata_type": "none",
  "strata_steps": 6.0,
  "strata_strength": 0.35,
  "erosion_iterations": 25,
  "rain_amount": 0.02,
  "sediment_capacity": 0.05,
  "deposition_rate": 0.15,
  "evaporation_rate": 0.05,
  "talus_angle": 0.035,
  "thermal_rate": 0.25,
  "water_plane": true,
  "water_level": 0.18,
  "create_material": true,
  "setup_scene_lighting": true,
  "setup_flythrough_camera": true,
  "resolution_x": 1920,
  "resolution_y": 1080,
  "fps": 60,
  "duration_seconds": 6,
  "render_output_path": "/tmp/terrain_flythrough.mp4"
}
```

### Parameter Constraints & Allowed Values
* **`noise_type`**: `"fbm"`, `"multifractal"`, `"ridged_multifractal"`, `"hybrid_multifractal"`, `"hetero_terrain"`, `"voronoi_f1"`, `"voronoi_f2_f1"`, `"voronoi_crackle"`, `"marble"`, `"clouds"`, `"dunes"`, `"canyon"`.
* **`basis`**: `"BLENDER"`, `"PERLIN_ORIGINAL"`, `"PERLIN_NEW"`, `"VORONOI_F1"`, `"VORONOI_F2"`, `"VORONOI_F3"`, `"VORONOI_F4"`, `"VORONOI_F2_F1"`, `"VORONOI_CRACKLE"`, `"CELLNOISE"`.
* **`falloff_type`**: `"none"`, `"radial_cosine"`, `"radial_linear"`, `"box"`, `"x_edge"`, `"y_edge"`.
* **`strata_type`**: `"none"`, `"sharp"`, `"smooth"`, `"terrace"`.
* **Mesh Attributes Generated Automatically**:
  * Vertex Groups: `Slope`, `Elevation`, `Erosion` (usable by Geometry Nodes scatter systems or modifiers).
  * Color Attribute: `ErosionMask` (`FLOAT_COLOR` on `POINT` domain, driven by `ShaderNodeAttribute` in `ANT_Procedural_Terrain`).

---

## Video & Cinematography Rules
1. **Short-Form Vertical (9:16) vs. Widescreen (16:9):** The standalone script defaults to `resolution_x: 1920` and `resolution_y: 1080` (`16:9`). When generating vertical videos for YouTube Shorts, TikTok, or Reels, set `"resolution_x": 1080` and `"resolution_y": 1920` directly in the JSON payload and keep central focal peaks (and any 2.5D character staging zones) within the middle 60% horizontal safe zone.
2. **Camera Altitude Clearance:** Ensure `z_alt` (`max(height_offset + height * 1.15 + 1.0, terrain_z_max + 0.75)`) remains safely above the highest terrain crest so the flythrough camera never clips through ridges.
3. **Frame Rate & Duration:** Default to `fps: 60` and `duration_seconds: 6` (`360` frames) for smooth B-roll motion; shorten to `3` or `4` seconds for rapid-cut storytelling beats.

---

## Guardrails & Performance Limits
* **Subdivision Ceiling:** Keep `subdivisions_x` and `subdivisions_y` at or below `512` (recommended: `256` for fast drafts, `384` for hero renders). Higher grid counts scale erosion compute time quadratically.
* **Erosion Iteration Cap:** Keep `erosion_iterations` between `0` and `50`. Values above `50` yield diminishing visual returns while increasing CPU solve time.
* **Water Level Bounds:** Whenever `water_plane` is `true`, keep `water_level` strictly below `height_offset + height * 0.55` so terrain features emerge clearly above the waterline.
* **Blender 5.2.3 API Compliance:**
  * Never import `ant_landscape` or call `bpy.ops.mesh.landscape_add()`; rely exclusively on `generate_ant_landscape.py`.
  * For physical sky lighting on `ShaderNodeTexSky`, use Blender 5.2's `sky_type = 'MULTIPLE_SCATTERING'` (or `'SINGLE_SCATTERING'`) rather than the removed `'NISHITA'` enum identifier.
  * For FFmpeg video encoding via Python, set `scene.render.image_settings.media_type = 'VIDEO'` prior to `scene.render.image_settings.file_format = 'FFMPEG'`.