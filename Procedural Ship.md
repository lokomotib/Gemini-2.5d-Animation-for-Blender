---
name: procedural-ship-generator
description: Generates real-scale, watertight procedural ships and maritime vessels in Blender 5.2.3 (replicating ZEG Procedural Ship Collection) with 24 presets, instanced ISO container stacks, zero-Z-fighting hull markings, and night lighting for video production and 2.5D maritime scenes.
---
# Procedural Ship Generator Skill (Blender 5.2.3)

## Overview
Use this skill whenever a video prompt requires ships, maritime fleets, harbor traffic, naval battle groups, cargo logistics, or historic sailing vessels in Blender 5.2.3—including 2.5D stylized scenes where flat 2D characters interact with real-scale 3D vessels, docks, and ocean layers. All vessels are generated procedurally in real metric scale (`1 BU = 1 m`), oriented along `+Y` forward, with the design waterline strictly at `Z = 0.0m` so they sit accurately on ocean surfaces without manual vertical adjustment.

## Supported Vessel Presets (24 Variants)
Map the user's video prompt to the closest preset key from the table below:

| Category | Preset Keys | Real-World Scale |
| :--- | :--- | :--- |
| **Container Ships** | `CONTAINER_FEEDER`, `CONTAINER_PANAMAX`, `CONTAINER_POST_PANAMAX`, `CONTAINER_NEOPANAMAX` | 145 m – 400 m |
| **Bulk Carriers** | `BULK_HANDYSIZE`, `BULK_SUPRAMAX`, `BULK_PANAMAX`, `BULK_CAPESIZE` | 178 m – 292 m |
| **Tankers & Gas** | `TANKER_PRODUCT`, `TANKER_VLCC`, `LNG_MOSS`, `LNG_MEMBRANE` | 183 m – 333 m |
| **Passenger & RoRo** | `CRUISE_MEGA`, `FERRY_ROPAX`, `CAR_CARRIER_PCTC` | 185 m – 345 m |
| **Workboats & Tugs** | `TUG_HARBOR`, `TUG_AHTS` | 32 m – 72 m |
| **Naval Combatants** | `NAVAL_CORVETTE`, `NAVAL_FRIGATE`, `NAVAL_DESTROYER`, `NAVAL_CARRIER` | 98 m – 333 m |
| **Historic & Sail** | `HISTORIC_LINER`, `TALL_SHIP_3MAST`, `HISTORIC_BRIG` | 42 m – 269 m |

## Blender 5.2.3 Execution Rules
1. **Geometry Nodes Modifier Socket Access:** In Blender 5.2.3, Geometry Nodes modifier inputs must be assigned by resolving the socket's `identifier` string from `mod.node_group.interface.items_tree` and indexing `mod[socket.identifier] = val` (via `set_gn_modifier_input(mod, "ParamName", val)`). Never use legacy `mod["Socket_X"]` hardcoded index strings or non-existent `mod.properties.inputs` attributes.
2. **Context-Independent Mesh Construction:** Always construct auxiliary ship geometry (superstructure, window bands, navigation lights, cargo instances) via `bmesh` rather than `bpy.ops.mesh.primitive_*` so generation succeeds reliably from the Text Editor, background/headless mode, or active view layers without context errors.
3. **Waterline Alignment (`Z = 0.0`):** Never move generated ships along the Z-axis unless animating heave/pitch motion. Pair the ship collection with an ocean plane or Ocean Modifier positioned at `Z = 0.0`.
4. **Lighting & Time of Day:**
   - For dusk, night, or stormy harbor scenes, invoke `generate_ship(..., lights_on=True)` to activate `3200K` cabin/bridge windows and maritime navigation lights (Port Red `-X`, Starboard Green `+X`).
   - For daytime scenes, keep `lights_on=False`.
5. **2.5D Character & Layer Integration:** When placing flat 2D characters on decks, piers, or foreground boats alongside generated ships, keep characters in a dedicated character collection with proper depth separation (`>= 0.05m` clearance from deck/bulkhead surfaces) and controlled shadow/outline settings so 2D silhouettes read clearly against the 3D hull.
6. **Performance & Export:** Keep `convert_to_mesh=False` during scene layout and camera animation to preserve GPU instancing on container stacks. Set `convert_to_mesh=True` only when baking evaluated mesh data or unsharing multi-user meshes prior to FBX/glTF export or rigid-body collision baking.

## Video Production Workflow
1. **Select Preset & Seed:** Choose the appropriate `preset_name` and vary `seed` when spawning multiple vessels in a harbor or convoy so container liveries and stack heights differ naturally.
2. **Invoke Generator:** Run the bundled Blender 5.2.3 Python generator script (`procedural-ship-generator.py`) via `generate_ship(preset_name=..., lights_on=..., seed=..., convert_to_mesh=...)`.
3. **Camera & Wake Setup:** Frame wide establishing shots with focal lengths between `35mm` and `85mm` to preserve real-world maritime scale, and animate forward motion along the `+Y` axis.