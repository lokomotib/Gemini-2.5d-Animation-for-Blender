---
name: blender-aircraft-generator
description: Procedurally generates, customizes, rigs, and animates 3D aircraft in Blender 5.2.3 LTS using Geometry Nodes for video production pipelines.
---

# Blender 5.2.3 Procedural Aircraft Generator Skill

## Purpose
This skill enables Gemini to synthesize fully parametric 3D aircraft models—ranging from commercial airliners and cargo transports to supersonic fighter jets—using a non-destructive Geometry Nodes modifier in **Blender 5.2.3 LTS**, complete with PBR materials, retractable landing gear, and flight-path keyframe animation.

## Target Runtime & Blender 5.2.3 LTS Constraints
When generating or executing Python scripts for Blender 5.2.3, strictly enforce the following API rules:
1. **RNA Modifier Property Access:** Geometry Nodes modifier inputs in Blender 5.2 are RNA properties, not IDProperties. Never assign values via `mod["Socket_2"] = value` (which raises `TypeError`). Always resolve the socket `identifier` from `mod.node_group.interface.items_tree` and assign via `mod.properties.inputs[identifier].value = value`.
2. **Menu Input Sockets:** Node modes (such as `Resample Curve` Mode `"Count"` / `"Length"`, `Transform` Mode, or `Set Curve Normal` Mode) are exposed as menu input sockets in Blender 5.x. Look up the enabled socket by name and assign its `default_value`.
3. **Name-Based Socket Lookup:** Socket identifiers for `Compare`, `Random Value`, and zone items changed in Blender 5.2. Always locate sockets by matching `socket.name` among sockets where `socket.enabled` is `True`.
4. **Empty Mesh Holder:** Attach the `Aircraft_Generator` modifier to a mesh object backed by an empty `bpy.data.meshes.new()` data-block so Cycles/EEVEE instancing, Alembic/glTF export, and `evaluated_get(depsgraph).to_mesh()` evaluation operate reliably.
5. **Material Node Trees (No Deprecated `use_nodes`):** In Blender 5.x, newly created materials via `bpy.data.materials.new()` initialize `mat.node_tree` automatically, and `Material.use_nodes` is deprecated. Access `mat.node_tree` directly (gating `mat.use_nodes = True` only if `mat.node_tree is None`).
6. **Non-Destructive Session Handling:** Only invoke `bpy.ops.wm.read_factory_settings(use_empty=True)` in headless CLI batch runs (`bpy.app.background`), never inside an active user GUI session.

## Execution Workflow for Video Generation

### Step 1: Build the Procedural Aircraft Asset
Run the `blender_5_2_3_procedural_aircraft_generator_builder.py` builder script in headless or interactive mode:
```bash
blender -b --factory-startup --python blender_5_2_3_procedural_aircraft_generator_builder.py
```
Select the archetype preset (`JETLINER` or `FIGHTER`) or override individual modifier parameters via `set_gn_modifier_inputs(mod, {...})`:
- **Airframe Dimensions:** `Fuselage Length`, `Fuselage Radius`, `Fuselage Ovality Z`
- **Cockpit Canopy:** `Canopy Offset Y`, `Canopy Length`, `Canopy Height`
- **Wings & Tail:** `Wing Span`, `Wing Root Chord`, `Wing Tip Chord`, `Wing Sweep Y`, `Wing Dihedral Z`, `Wing Position Y`, `Tail Height`, `H-Tail Span`
- **Propulsion & Gear:** `Engine Radius`, `Engine Span Offset`, `Rotor Spin Angle`, `Gear Deploy` (`0.0` retracted to `1.0` deployed)

### Step 2: Animate Mechanical Subsystems
Keyframe the modifier inputs directly using RNA `keyframe_insert` on `mod.properties.inputs[identifier]` (or via `keyframe_gn_modifier_input(mod, input_name, value, frame)`):
```python
rna_in = mod.properties.inputs[identifier]
rna_in.value = value
rna_in.keyframe_insert(data_path="value", frame=frame)
```
- **Landing Gear Sequence:** Keyframe `Gear Deploy` from `1.0` at frame `1` to `0.0` at frame `72` for takeoff sequences (or reverse for approach/landing).
- **Turbine / Propeller Spin:** Keyframe `Rotor Spin Angle` linearly from `0.0` at frame `1` to `math.radians(360 * 24)` at frame `240` with linear interpolation.

### Step 3: Flight Path & Camera Rigging
1. Create a 3D Bezier curve representing the flight trajectory.
2. Add a `Follow Path` constraint to `Hero_Aircraft` with `use_curve_follow = True`, `forward_axis = 'FORWARD_Y'`, and `up_axis = 'UP_Z'`.
3. Add a subtle F-Curve Noise modifier (`strength = 0.03`, `scale = 18.0`) to `rotation_euler[1]` (roll axis) for realistic aerodynamic micro-banking (accessing the action's channelbag/F-Curves in Blender 5.2).
4. Add a `Damped Track` constraint on the chase camera (`lens = 50.0`) targeting `Hero_Aircraft` (`track_axis = 'TRACK_NEGATIVE_Z'`, `up_axis = 'UP_Y'`), configure Cycles or `BLENDER_EEVEE` (do not use removed `BLENDER_EEVEE_NEXT`), and execute rendering only when requested by the production shot task.