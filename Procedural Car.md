---
name: blender-procedural-car-generator
description: Generates customizable, animation-ready 3D vehicles in Blender 5.2.3 using a self-contained Geometry Nodes procedural car architecture for automated video production, product reveals, driving sequences, and 2.5D scenes with 2D characters.
---
# Procedural Car Generator Skill (Blender 5.2.3)

## Overview
Use this skill whenever a video generation prompt requires 3D vehicles, automotive commercial shots, street traffic, car chase/driving sequences, or 3D environmental vehicles integrated into a 2.5D scene alongside flat 2D characters in Blender 5.2.3. Instead of importing static external `.fbx`/`.obj` assets, invoke `generate_procedural_car.py` to build a parametric, non-destructive Geometry Nodes vehicle complete with metallic clearcoat paint, tinted glass, matte trim, emissive LED lights, Boolean wheel arches, and physically locked wheel-spin drivers.

## Execution Workflow

1. **Map Prompt Intent to Archetype & Parameters:**
   - **Sports Coupe (`sports`):** Low stance (`Vehicle Length: 4.48m`, `Body Height: 1.26m`, `Ground Clearance: 0.11m`, `Cabin Ratio: 0.46`), 10-spoke alloy rims, rear aerodynamic spoiler (`0.14m`).
   - **Executive Sedan (`sedan`):** Balanced proportions (`Vehicle Length: 4.82m`, `Body Height: 1.44m`, `Wheelbase: 2.88m`, `Cabin Ratio: 0.56`), 7-spoke rims, clean trunk deck (`Spoiler Height: 0.00m`).
   - **Urban SUV (`suv`):** High roofline (`Vehicle Length: 4.75m`, `Body Height: 1.72m`), elevated ground clearance (`0.24m`), large tires (`Wheel Radius: 0.39m`), 6-spoke rims.
   - **Compact Hatchback (`compact`):** Short wheelbase (`Vehicle Length: 4.05m`, `Wheelbase: 2.54m`), high cabin ratio (`0.65`), 5-spoke rims.
   - **Track Supercar (`supercar`):** Ultra-low wide stance (`Vehicle Length: 4.56m`, `Vehicle Width: 2.02m`, `Body Height: 1.16m`, `Ground Clearance: 0.09m`), 12-spoke rims, tall rear wing (`Spoiler Height: 0.20m`).

2. **Invoke Headless Blender 5.2.3 Build:**
   Run the generator script via Blender CLI (passing `--enable-autoexec` when `--animate` is used so scripted wheel-spin drivers evaluate automatically) before configuring cameras, 2D character layers, and lighting:
   ```bash
   blender -b --enable-autoexec -P generate_procedural_car.py -- \
     --archetype sports \
     --color 0.72,0.04,0.06 \
     --animate \
     --distance 35.0 \
     --frames 120
   ```

3. **Programmatic Customization & 2.5D Scene Integration (Optional):**
   - To customize additional exposed sockets (`Seed`, `Roof Taper`, `Steering Angle`, `Wheelbase`, `Spoiler Height`, etc.) from a wrapper script, import `create_procedural_car` and `set_gn_input` from `generate_procedural_car.py` and resolve sockets via `mod.node_group.interface.items_tree`.
   - Maintain metric scene scale (`1.0` Blender unit = `1.0` meter) and position flat 2D character planes at clear Z/Y depth offsets from the vehicle's bounding width (`Vehicle Width`) to prevent Z-fighting or unintended intersection during driving shots.

## Validation Checkpoints
- **Geometry & Materials:** Verify `Hero_Procedural_Car` exists in `bpy.data.objects` with active modifier `ProceduralCar` referencing `ProceduralCarGenerator`, and confirm all seven procedural materials (`PCG_Car_Paint`, `PCG_Tinted_Glass`, `PCG_Matte_Trim`, `PCG_Tire_Rubber`, `PCG_Alloy_Rim`, `PCG_Headlight_LED`, `PCG_Taillight_LED`) are bound.
- **Kinematic Driver Check:** When `--animate` is enabled, verify `Hero_Procedural_Car.location.x` is keyframed across `1..frames` and the `Wheel Spin` driver evaluates to `dist / max(rad, 0.05)` without console errors.