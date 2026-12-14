import bpy
import bmesh
import math
from mathutils import Vector, Euler, Matrix


# ==============================================================================
# BUILDIFY PROCEDURAL BUILDING SYSTEM — BLENDER 5.2.3 IMPLEMENTATION
# ==============================================================================
# Features:
# 1. Clean Blender 5.2.3 Scene Setup & Modular Kit Collection Generation
# 2. Procedural 2.5D/3D Architectural Kit (Ground, Middle, Top, Corner, Roof)
# 3. Geometry Nodes Multi-Story Building Generator using Repeat Zones
# 4. Edge-Centered Bay Resampling, Corner Pilasters, Roof Slab & Prop Scatter
# 5. Dynamic Socket-Identifier RNA Modifier Assignment (`mod.properties.inputs`)
# ==============================================================================


def validate_blender_version():
    """Validates that the host Blender runtime matches the target 5.2.3 release."""
    ver = getattr(bpy.app, "version", (0, 0, 0))
    if ver[:2] != (5, 2):
        print(
            f"[Buildify Warning] Target version is Blender 5.2.3, "
            f"but running on Blender {ver[0]}.{ver[1]}.{ver[2]}. "
            f"API behavior may differ."
        )


def reset_scene():
    """Resets the scene cleanly and creates organized collections."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    # Master collections
    kit_col = bpy.data.collections.new("Buildify_Modular_Kit")
    buildings_col = bpy.data.collections.new("Buildify_Buildings")
    env_col = bpy.data.collections.new("Scene_Environment")
    scene.collection.children.link(kit_col)
    scene.collection.children.link(buildings_col)
    scene.collection.children.link(env_col)

    # Sub-collections for modular kit slots (Buildify convention)
    sub_names = ["Ground_Walls", "Middle_Walls", "Top_Walls", "Corner_Modules", "Roof_Props"]
    sub_cols = {}
    for name in sub_names:
        c = bpy.data.collections.new(name)
        kit_col.children.link(c)
        sub_cols[name] = c

    # Hide kit collection from render and viewport while keeping it active for Geometry Nodes
    kit_col.hide_render = True
    kit_col.hide_viewport = True

    return scene, sub_cols, buildings_col, env_col


def create_material(name, base_color, roughness=0.65, metallic=0.0):
    """Creates a Blender 5.2.3 Principled BSDF material without deprecated calls."""
    mat = bpy.data.materials.new(name=name)
    # Blender 5.0+ initializes node_tree automatically; guard for safety
    if getattr(mat, "node_tree", None) is None:
        mat.use_nodes = True

    if mat.node_tree is None:
        raise RuntimeError(f"Failed to initialize shader node tree for material '{name}'.")

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError(f"Principled BSDF node not found in material '{name}'.")

    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def build_modular_kit(sub_cols, module_width=3.0, floor_height=3.2):
    """
    Constructs standardized architectural modules:
    - Origin at bottom-center (0.0, 0.0, 0.0)
    - Width along X: [-module_width / 2, +module_width / 2]
    - Front facade oriented toward -Y with depth extending into +Y
    """
    mat_plaster = create_material("Wall_Plaster", (0.78, 0.74, 0.68), roughness=0.8)
    mat_stone = create_material("Base_Stone", (0.36, 0.35, 0.34), roughness=0.85)
    mat_trim = create_material("Trim_Concrete", (0.86, 0.84, 0.80), roughness=0.6)
    mat_glass = create_material("Window_Glass", (0.12, 0.22, 0.30), roughness=0.1, metallic=0.2)
    mat_frame = create_material("Window_Frame", (0.18, 0.16, 0.15), roughness=0.45)
    mat_roof = create_material("Roof_Slate", (0.22, 0.24, 0.28), roughness=0.75)
    mat_metal = create_material("HVAC_Metal", (0.52, 0.55, 0.58), roughness=0.38, metallic=0.75)

    def create_mesh_obj(name, collection, materials):
        mesh = bpy.data.meshes.new(name)
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        for m in materials:
            obj.data.materials.append(m)
        return obj, mesh

    def add_box(bm, center, size, mat_idx=0):
        """Creates an axis-aligned box in BMesh and assigns material index."""
        mat_loc = Matrix.Translation(Vector(center))
        mat_scl = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
        ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat_loc @ mat_scl)
        vert_set = set(ret["verts"])
        for f in bm.faces:
            if all(v in vert_set for v in f.verts):
                f.material_index = mat_idx

    # 1. GROUND WALL MODULE (Storefront / Entrance Doorway)
    _, mesh_g = create_mesh_obj(
        "Mod_Ground_Door_01",
        sub_cols["Ground_Walls"],
        [mat_stone, mat_trim, mat_frame, mat_glass],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.175, floor_height / 2), (module_width, 0.35, floor_height), mat_idx=0)
    add_box(bm, (0.0, 0.16, 0.2), (module_width + 0.04, 0.42, 0.4), mat_idx=1)
    add_box(bm, (0.0, -0.02, 1.25), (1.3, 0.12, 2.5), mat_idx=2)
    add_box(bm, (0.0, 0.02, 1.25), (1.05, 0.06, 2.3), mat_idx=3)
    add_box(bm, (0.0, 0.15, floor_height - 0.12), (module_width + 0.06, 0.44, 0.24), mat_idx=1)
    bm.to_mesh(mesh_g)
    bm.free()
    mesh_g.update()

    # 2. MIDDLE WALL MODULE A (Single Centered Window)
    _, mesh_m1 = create_mesh_obj(
        "Mod_Middle_Win_01",
        sub_cols["Middle_Walls"],
        [mat_plaster, mat_trim, mat_frame, mat_glass],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.175, floor_height / 2), (module_width, 0.35, floor_height), mat_idx=0)
    add_box(bm, (0.0, -0.06, 0.85), (1.45, 0.20, 0.12), mat_idx=1)
    add_box(bm, (0.0, -0.01, 1.75), (1.3, 0.10, 1.7), mat_idx=2)
    add_box(bm, (0.0, 0.02, 1.75), (1.1, 0.05, 1.5), mat_idx=3)
    add_box(bm, (0.0, -0.02, 1.75), (0.08, 0.12, 1.5), mat_idx=2)
    add_box(bm, (0.0, -0.04, 2.68), (1.5, 0.16, 0.18), mat_idx=1)
    bm.to_mesh(mesh_m1)
    bm.free()
    mesh_m1.update()

    # 3. MIDDLE WALL MODULE B (Twin Narrow Windows for Variation)
    _, mesh_m2 = create_mesh_obj(
        "Mod_Middle_Win_02",
        sub_cols["Middle_Walls"],
        [mat_plaster, mat_trim, mat_frame, mat_glass],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.175, floor_height / 2), (module_width, 0.35, floor_height), mat_idx=0)
    for x_off in (-0.72, 0.72):
        add_box(bm, (x_off, -0.06, 0.85), (0.95, 0.20, 0.12), mat_idx=1)
        add_box(bm, (x_off, -0.01, 1.75), (0.85, 0.10, 1.7), mat_idx=2)
        add_box(bm, (x_off, 0.02, 1.75), (0.70, 0.05, 1.5), mat_idx=3)
        add_box(bm, (x_off, -0.04, 2.68), (1.0, 0.16, 0.18), mat_idx=1)
    bm.to_mesh(mesh_m2)
    bm.free()
    mesh_m2.update()

    # 4. TOP WALL MODULE (Attic / Crown Cornice Wall)
    _, mesh_t = create_mesh_obj(
        "Mod_Top_Crown_01",
        sub_cols["Top_Walls"],
        [mat_plaster, mat_trim, mat_frame, mat_glass],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.175, floor_height / 2), (module_width, 0.35, floor_height), mat_idx=0)
    add_box(bm, (0.0, -0.01, 1.55), (1.1, 0.10, 1.2), mat_idx=2)
    add_box(bm, (0.0, 0.02, 1.55), (0.9, 0.05, 1.0), mat_idx=3)
    add_box(bm, (0.0, 0.05, floor_height - 0.18), (module_width + 0.05, 0.65, 0.36), mat_idx=1)
    bm.to_mesh(mesh_t)
    bm.free()
    mesh_t.update()

    # 5. CORNER MODULE (Architectural Quoin / Pilaster)
    _, mesh_c = create_mesh_obj(
        "Mod_Corner_Pilaster_01",
        sub_cols["Corner_Modules"],
        [mat_trim, mat_stone],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, floor_height / 2), (0.48, 0.48, floor_height), mat_idx=0)
    num_quoins = 6
    q_h = floor_height / num_quoins
    for i in range(num_quoins):
        if i % 2 == 0:
            add_box(bm, (0.0, 0.0, (i + 0.5) * q_h), (0.56, 0.56, q_h * 0.88), mat_idx=1)
    bm.to_mesh(mesh_c)
    bm.free()
    mesh_c.update()

    # 6. ROOF PROPS (Chimney & HVAC Rooftop Unit)
    _, mesh_r1 = create_mesh_obj(
        "Mod_Roof_Chimney_01",
        sub_cols["Roof_Props"],
        [mat_stone, mat_trim],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.7), (0.85, 0.85, 1.4), mat_idx=0)
    add_box(bm, (0.0, 0.0, 1.48), (1.02, 1.02, 0.16), mat_idx=1)
    bm.to_mesh(mesh_r1)
    bm.free()
    mesh_r1.update()

    _, mesh_r2 = create_mesh_obj(
        "Mod_Roof_HVAC_01",
        sub_cols["Roof_Props"],
        [mat_metal, mat_frame],
    )
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.45), (1.35, 0.95, 0.90), mat_idx=0)
    add_box(bm, (0.0, 0.0, 0.94), (1.15, 0.75, 0.08), mat_idx=1)
    bm.to_mesh(mesh_r2)
    bm.free()
    mesh_r2.update()

    for slot_name, col in sub_cols.items():
        if len(col.objects) == 0:
            raise RuntimeError(f"Modular kit sub-collection '{slot_name}' is empty.")

    return mat_roof


def set_node_menu_or_prop(node, socket_name, prop_name, socket_val, prop_val):
    """
    Safely configures Blender 5.2.3 nodes where legacy enum properties were
    migrated to menu input sockets (e.g., Resample Curve 'Mode').
    """
    if socket_name in node.inputs:
        node.inputs[socket_name].default_value = socket_val
    elif hasattr(node, prop_name):
        setattr(node, prop_name, prop_val)
    else:
        raise RuntimeError(
            f"Node '{node.bl_idname}' supports neither input '{socket_name}' nor property '{prop_name}'."
        )


def create_buildify_node_group(sub_cols, mat_roof):
    """
    Constructs the Buildify Geometry Nodes setup in Blender 5.2.3:
    - Uses `node_group.interface.new_socket()` (Blender 4.0+ / 5.x API)
    - Uses `GeometryNodeRepeatInput` & `GeometryNodeRepeatOutput` (`pair_with_output`)
    - Resamples footprint perimeter by `Module Width` via Blender 5.2.3 menu socket
    - Converts resampled segments to edge midpoints so wall bays align flush
      between corner pilasters without corner overlap or 45-degree rotation
    - Scales each wall bay along X (`bay_length / Module Width`) for zero gaps
    - Instances corner modules at original polygon vertices
    - Extrudes a parapet roof cap at `Floors * Floor Height` and scatters `Roof_Props`
    """
    ng = bpy.data.node_groups.new("Buildify_Generator_5_2", "GeometryNodeTree")
    if hasattr(ng, "is_modifier"):
        ng.is_modifier = True

    # 1. Define Group Interface Sockets (Blender 5.2.3 API)
    ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')

    sock_floors = ng.interface.new_socket(name="Floors", in_out='INPUT', socket_type='NodeSocketInt')
    sock_floors.default_value = 4
    sock_floors.min_value = 1
    sock_floors.max_value = 40

    sock_height = ng.interface.new_socket(name="Floor Height", in_out='INPUT', socket_type='NodeSocketFloat')
    sock_height.default_value = 3.2
    sock_height.min_value = 1.5

    sock_width = ng.interface.new_socket(name="Module Width", in_out='INPUT', socket_type='NodeSocketFloat')
    sock_width.default_value = 3.0
    sock_width.min_value = 1.0

    sock_seed = ng.interface.new_socket(name="Seed", in_out='INPUT', socket_type='NodeSocketInt')
    sock_seed.default_value = 42

    sock_roof_h = ng.interface.new_socket(name="Roof Parapet Height", in_out='INPUT', socket_type='NodeSocketFloat')
    sock_roof_h.default_value = 0.65
    sock_roof_h.min_value = 0.0

    sock_roof_dens = ng.interface.new_socket(name="Roof Prop Density", in_out='INPUT', socket_type='NodeSocketFloat')
    sock_roof_dens.default_value = 0.08
    sock_roof_dens.min_value = 0.0
    sock_roof_dens.max_value = 2.0

    nodes = ng.nodes
    links = ng.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1450, 0)

    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (1650, 0)

    # 2. Convert Footprint Mesh to Curve & Resample by Module Width (Blender 5.2.3 Menu Socket)
    n_mesh_to_curve = nodes.new("GeometryNodeMeshToCurve")
    n_mesh_to_curve.location = (-1200, 220)
    links.new(n_in.outputs["Geometry"], n_mesh_to_curve.inputs["Mesh"])

    n_resample = nodes.new("GeometryNodeResampleCurve")
    n_resample.location = (-1000, 220)
    set_node_menu_or_prop(n_resample, "Mode", "mode", 'Length', 'LENGTH')
    links.new(n_mesh_to_curve.outputs["Curve"], n_resample.inputs["Curve"])
    links.new(n_in.outputs["Module Width"], n_resample.inputs["Length"])

    # Convert resampled spline back to poly edges so each bay is a discrete edge
    n_curve_to_mesh = nodes.new("GeometryNodeCurveToMesh")
    n_curve_to_mesh.location = (-800, 220)
    links.new(n_resample.outputs["Curve"], n_curve_to_mesh.inputs["Curve"])

    # Read edge start/end positions to compute exact edge direction & bay length
    n_edge_verts = nodes.new("GeometryNodeInputEdgeVertices")
    n_edge_verts.location = (-800, -40)

    n_edge_vec = nodes.new("ShaderNodeVectorMath")
    n_edge_vec.location = (-600, -40)
    n_edge_vec.operation = 'SUBTRACT'
    links.new(n_edge_verts.outputs["Position 2"], n_edge_vec.inputs[0])
    links.new(n_edge_verts.outputs["Position 1"], n_edge_vec.inputs[1])

    n_align_rot = nodes.new("FunctionNodeAlignRotationToVector")
    n_align_rot.location = (-380, 40)
    n_align_rot.axis = 'X'
    n_align_rot.pivot_axis = 'Z'
    links.new(n_edge_vec.outputs["Vector"], n_align_rot.inputs["Vector"])

    # Compute exact bay X-scale = actual_edge_length / Module Width
    n_edge_len = nodes.new("ShaderNodeVectorMath")
    n_edge_len.location = (-600, -220)
    n_edge_len.operation = 'LENGTH'
    links.new(n_edge_vec.outputs["Vector"], n_edge_len.inputs[0])

    n_scale_x = nodes.new("ShaderNodeMath")
    n_scale_x.location = (-400, -220)
    n_scale_x.operation = 'DIVIDE'
    links.new(n_edge_len.outputs["Value"], n_scale_x.inputs[0])
    links.new(n_in.outputs["Module Width"], n_scale_x.inputs[1])

    n_bay_scale = nodes.new("ShaderNodeCombineXYZ")
    n_bay_scale.location = (-200, -220)
    n_bay_scale.inputs["Y"].default_value = 1.0
    n_bay_scale.inputs["Z"].default_value = 1.0
    links.new(n_scale_x.outputs["Value"], n_bay_scale.inputs["X"])

    # Convert subdivided perimeter EDGES to midpoint points (avoids corner placement!)
    n_edges_to_pts = nodes.new("GeometryNodeMeshToPoints")
    n_edges_to_pts.location = (-560, 220)
    n_edges_to_pts.mode = 'EDGES'
    links.new(n_curve_to_mesh.outputs["Mesh"], n_edges_to_pts.inputs["Mesh"])

    # Original corner vertices for pilasters
    n_orig_pts = nodes.new("GeometryNodeMeshToPoints")
    n_orig_pts.location = (-800, -400)
    n_orig_pts.mode = 'VERTICES'
    links.new(n_in.outputs["Geometry"], n_orig_pts.inputs["Mesh"])

    # 3. Collection Info Nodes (Separate Children + Reset Children)
    def make_col_node(col, loc):
        c_node = nodes.new("GeometryNodeCollectionInfo")
        c_node.location = loc
        c_node.inputs["Collection"].default_value = col
        c_node.inputs["Separate Children"].default_value = True
        c_node.inputs["Reset Children"].default_value = True
        return c_node

    c_ground = make_col_node(sub_cols["Ground_Walls"], (-250, 560))
    c_middle = make_col_node(sub_cols["Middle_Walls"], (-250, 380))
    c_top = make_col_node(sub_cols["Top_Walls"], (-250, 200))
    c_corner = make_col_node(sub_cols["Corner_Modules"], (-250, -400))
    c_roof_props = make_col_node(sub_cols["Roof_Props"], (700, -760))

    # 4. Blender 5.2.3 Repeat Zone for Multi-Story Instancing
    rep_in = nodes.new("GeometryNodeRepeatInput")
    rep_in.location = (60, 120)

    rep_out = nodes.new("GeometryNodeRepeatOutput")
    rep_out.location = (1020, 120)
    rep_in.pair_with_output(rep_out)

    # Add Floor Index counter item to Repeat Zone
    rep_out.repeat_items.new('INT', "Floor Index")
    rep_in.inputs["Floor Index"].default_value = 0
    links.new(n_in.outputs["Floors"], rep_in.inputs["Iterations"])

    # A) Current Floor Z Offset = Floor Index * Floor Height
    n_z_mul = nodes.new("ShaderNodeMath")
    n_z_mul.location = (260, 360)
    n_z_mul.operation = 'MULTIPLY'
    links.new(rep_in.outputs["Floor Index"], n_z_mul.inputs[0])
    links.new(n_in.outputs["Floor Height"], n_z_mul.inputs[1])

    n_z_vec = nodes.new("ShaderNodeCombineXYZ")
    n_z_vec.location = (440, 360)
    links.new(n_z_mul.outputs["Value"], n_z_vec.inputs["Z"])

    # B) Select Collection based on Floor Index (0 -> Ground, Last -> Top, else -> Middle)
    n_is_ground = nodes.new("FunctionNodeCompare")
    n_is_ground.location = (260, 580)
    n_is_ground.data_type = 'INT'
    n_is_ground.operation = 'EQUAL'
    links.new(rep_in.outputs["Floor Index"], n_is_ground.inputs[2])
    n_is_ground.inputs[3].default_value = 0

    n_last_idx = nodes.new("FunctionNodeIntegerMath")
    n_last_idx.location = (260, 740)
    n_last_idx.operation = 'SUBTRACT'
    links.new(n_in.outputs["Floors"], n_last_idx.inputs[0])
    n_last_idx.inputs[1].default_value = 1

    n_is_top = nodes.new("FunctionNodeCompare")
    n_is_top.location = (440, 740)
    n_is_top.data_type = 'INT'
    n_is_top.operation = 'EQUAL'
    links.new(rep_in.outputs["Floor Index"], n_is_top.inputs[2])
    links.new(n_last_idx.outputs["Value"], n_is_top.inputs[3])

    n_sw_top = nodes.new("GeometryNodeSwitch")
    n_sw_top.location = (440, 540)
    n_sw_top.input_type = 'GEOMETRY'
    links.new(n_is_top.outputs["Result"], n_sw_top.inputs["Switch"])
    links.new(c_middle.outputs["Instances"], n_sw_top.inputs["False"])
    links.new(c_top.outputs["Instances"], n_sw_top.inputs["True"])

    n_sw_ground = nodes.new("GeometryNodeSwitch")
    n_sw_ground.location = (620, 540)
    n_sw_ground.input_type = 'GEOMETRY'
    links.new(n_is_ground.outputs["Result"], n_sw_ground.inputs["Switch"])
    links.new(n_sw_top.outputs["Output"], n_sw_ground.inputs["False"])
    links.new(c_ground.outputs["Instances"], n_sw_ground.inputs["True"])

    # Pure Integer Seed per Floor = Seed + Floor Index * 17
    n_seed_mul = nodes.new("FunctionNodeIntegerMath")
    n_seed_mul.location = (260, 120)
    n_seed_mul.operation = 'MULTIPLY'
    links.new(rep_in.outputs["Floor Index"], n_seed_mul.inputs[0])
    n_seed_mul.inputs[1].default_value = 17

    n_seed_add = nodes.new("FunctionNodeIntegerMath")
    n_seed_add.location = (440, 120)
    n_seed_add.operation = 'ADD'
    links.new(n_in.outputs["Seed"], n_seed_add.inputs[0])
    links.new(n_seed_mul.outputs["Value"], n_seed_add.inputs[1])

    # Instance Wall Modules on Edge Midpoints
    n_inst_walls = nodes.new("GeometryNodeInstanceOnPoints")
    n_inst_walls.location = (620, 220)
    n_inst_walls.inputs["Pick Instance"].default_value = True
    links.new(n_edges_to_pts.outputs["Points"], n_inst_walls.inputs["Points"])
    links.new(n_sw_ground.outputs["Output"], n_inst_walls.inputs["Instance"])
    links.new(n_align_rot.outputs["Rotation"], n_inst_walls.inputs["Rotation"])
    links.new(n_bay_scale.outputs["Vector"], n_inst_walls.inputs["Scale"])
    links.new(n_seed_add.outputs["Value"], n_inst_walls.inputs["Seed"])

    # Instance Corner Modules on Original Footprint Vertices
    n_inst_corners = nodes.new("GeometryNodeInstanceOnPoints")
    n_inst_corners.location = (620, -80)
    n_inst_corners.inputs["Pick Instance"].default_value = True
    links.new(n_orig_pts.outputs["Points"], n_inst_corners.inputs["Points"])
    links.new(c_corner.outputs["Instances"], n_inst_corners.inputs["Instance"])

    # Join Floor Walls + Floor Corners and Translate to Floor Z
    n_join_floor = nodes.new("GeometryNodeJoinGeometry")
    n_join_floor.location = (820, 140)
    links.new(n_inst_walls.outputs["Instances"], n_join_floor.inputs["Geometry"])
    links.new(n_inst_corners.outputs["Instances"], n_join_floor.inputs["Geometry"])

    n_trans_floor = nodes.new("GeometryNodeTransform")
    n_trans_floor.location = (820, 320)
    links.new(n_join_floor.outputs["Geometry"], n_trans_floor.inputs["Geometry"])
    links.new(n_z_vec.outputs["Vector"], n_trans_floor.inputs["Translation"])

    # Accumulate Geometry across Repeat Iterations
    n_join_accum = nodes.new("GeometryNodeJoinGeometry")
    n_join_accum.location = (820, -60)
    links.new(rep_in.outputs["Geometry"], n_join_accum.inputs["Geometry"])
    links.new(n_trans_floor.outputs["Geometry"], n_join_accum.inputs["Geometry"])
    links.new(n_join_accum.outputs["Geometry"], rep_out.inputs["Geometry"])

    # Increment Floor Index
    n_inc = nodes.new("FunctionNodeIntegerMath")
    n_inc.location = (620, -260)
    n_inc.operation = 'ADD'
    links.new(rep_in.outputs["Floor Index"], n_inc.inputs[0])
    n_inc.inputs[1].default_value = 1
    links.new(n_inc.outputs["Value"], rep_out.inputs["Floor Index"])

    # 5. Procedural Roof Cap & Rooftop Prop Scatter at Total Building Height
    n_total_h = nodes.new("ShaderNodeMath")
    n_total_h.location = (450, -520)
    n_total_h.operation = 'MULTIPLY'
    links.new(n_in.outputs["Floors"], n_total_h.inputs[0])
    links.new(n_in.outputs["Floor Height"], n_total_h.inputs[1])

    n_roof_pos = nodes.new("ShaderNodeCombineXYZ")
    n_roof_pos.location = (650, -520)
    links.new(n_total_h.outputs["Value"], n_roof_pos.inputs["Z"])

    n_roof_move = nodes.new("GeometryNodeTransform")
    n_roof_move.location = (820, -480)
    links.new(n_in.outputs["Geometry"], n_roof_move.inputs["Geometry"])
    links.new(n_roof_pos.outputs["Vector"], n_roof_move.inputs["Translation"])

    n_roof_extrude = nodes.new("GeometryNodeExtrudeMesh")
    n_roof_extrude.location = (1000, -480)
    n_roof_extrude.mode = 'FACES'
    links.new(n_roof_move.outputs["Geometry"], n_roof_extrude.inputs["Mesh"])
    links.new(n_in.outputs["Roof Parapet Height"], n_roof_extrude.inputs["Offset Scale"])

    n_roof_mat = nodes.new("GeometryNodeSetMaterial")
    n_roof_mat.location = (1200, -480)
    n_roof_mat.inputs["Material"].default_value = mat_roof
    links.new(n_roof_extrude.outputs["Mesh"], n_roof_mat.inputs["Geometry"])

    # Scatter Roof_Props across extruded top roof face
    n_roof_dist = nodes.new("GeometryNodeDistributePointsOnFaces")
    n_roof_dist.location = (1000, -740)
    n_roof_dist.distribute_method = 'POISSON'
    n_roof_dist.inputs["Distance Min"].default_value = 1.8
    links.new(n_roof_extrude.outputs["Mesh"], n_roof_dist.inputs["Mesh"])
    links.new(n_roof_extrude.outputs["Top"], n_roof_dist.inputs["Selection"])
    links.new(n_in.outputs["Roof Prop Density"], n_roof_dist.inputs["Density Max"])
    links.new(n_in.outputs["Seed"], n_roof_dist.inputs["Seed"])

    n_inst_roof = nodes.new("GeometryNodeInstanceOnPoints")
    n_inst_roof.location = (1220, -740)
    n_inst_roof.inputs["Pick Instance"].default_value = True
    links.new(n_roof_dist.outputs["Points"], n_inst_roof.inputs["Points"])
    links.new(c_roof_props.outputs["Instances"], n_inst_roof.inputs["Instance"])
    links.new(n_in.outputs["Seed"], n_inst_roof.inputs["Seed"])

    # Final Join: All Floors + Roof Slab + Rooftop Props
    n_final_join = nodes.new("GeometryNodeJoinGeometry")
    n_final_join.location = (1440, 40)
    links.new(rep_out.outputs["Geometry"], n_final_join.inputs["Geometry"])
    links.new(n_roof_mat.outputs["Geometry"], n_final_join.inputs["Geometry"])
    links.new(n_inst_roof.outputs["Instances"], n_final_join.inputs["Geometry"])
    links.new(n_final_join.outputs["Geometry"], n_out.inputs["Geometry"])

    return ng


def set_gn_modifier_input(mod, socket_name, value):
    """
    Assigns a Geometry Nodes modifier input value in Blender 5.2.3 by resolving
    the display `name` to its RNA `identifier` inside `mod.properties.inputs`.
    """
    if mod.node_group is None:
        raise RuntimeError(f"Modifier '{mod.name}' has no assigned node_group.")

    target_id = None
    for item in mod.node_group.interface.items_tree:
        if item.item_type == 'SOCKET' and item.in_out == 'INPUT' and item.name == socket_name:
            target_id = item.identifier
            break

    if target_id is None:
        available = [
            item.name
            for item in mod.node_group.interface.items_tree
            if item.item_type == 'SOCKET' and item.in_out == 'INPUT'
        ]
        raise KeyError(
            f"Input socket '{socket_name}' not found in '{mod.node_group.name}'. "
            f"Available inputs: {available}"
        )

    rna_sock = getattr(mod.properties.inputs, target_id, None)
    if rna_sock is None:
        raise AttributeError(
            f"RNA property '{target_id}' (for socket '{socket_name}') not found on "
            f"mod.properties.inputs for modifier '{mod.name}'."
        )

    rna_sock.value = value


def spawn_building_from_footprint(
    name,
    location,
    width_modules,
    depth_modules,
    floors,
    seed,
    ng,
    buildings_col,
    module_width=3.0,
):
    """
    Creates a clean closed planar footprint mesh snapped to multiples of `module_width`,
    attaches the Buildify Geometry Nodes modifier, and configures inputs via Blender 5.2.3 RNA.
    """
    w = width_modules * module_width
    d = depth_modules * module_width

    mesh = bpy.data.meshes.new(f"{name}_Footprint")
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    buildings_col.objects.link(obj)

    bm = bmesh.new()
    # Counter-clockwise vertex order ensures outward-facing (-Y) facade normals
    v1 = bm.verts.new((-w / 2, -d / 2, 0.0))
    v2 = bm.verts.new((w / 2, -d / 2, 0.0))
    v3 = bm.verts.new((w / 2, d / 2, 0.0))
    v4 = bm.verts.new((-w / 2, d / 2, 0.0))
    bm.faces.new((v1, v2, v3, v4))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    # Attach Geometry Nodes Modifier & Configure via Blender 5.2.3 RNA API
    mod = obj.modifiers.new(name="Buildify", type='NODES')
    mod.node_group = ng

    set_gn_modifier_input(mod, "Floors", floors)
    set_gn_modifier_input(mod, "Floor Height", 3.2)
    set_gn_modifier_input(mod, "Module Width", module_width)
    set_gn_modifier_input(mod, "Seed", seed)
    set_gn_modifier_input(mod, "Roof Parapet Height", 0.65)
    set_gn_modifier_input(mod, "Roof Prop Density", 0.08)

    return obj


def setup_scene_lighting_and_camera(scene, env_col):
    """Sets up a 3D street ground plane, sun lighting, and vertical 9:16 camera."""
    # Ground plane at Z=0.0 for grounded shadows and 2.5D character placement
    ground_mesh = bpy.data.meshes.new("Street_Ground_Mesh")
    ground_obj = bpy.data.objects.new("Street_Ground", ground_mesh)
    env_col.objects.link(ground_obj)

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60.0)
    bm.to_mesh(ground_mesh)
    bm.free()
    ground_mesh.update()

    mat_asphalt = create_material("Street_Asphalt", (0.14, 0.15, 0.17), roughness=0.88)
    ground_obj.data.materials.append(mat_asphalt)

    # Sun light
    sun_data = bpy.data.lights.new(name="Sun_Key", type='SUN')
    sun_data.energy = 3.5
    sun_obj = bpy.data.objects.new(name="Sun_Key", object_data=sun_data)
    sun_obj.rotation_euler = Euler((math.radians(52), math.radians(15), math.radians(35)), 'XYZ')
    scene.collection.objects.link(sun_obj)

    # Camera (9:16 vertical short-form framing)
    cam_data = bpy.data.cameras.new(name="Hero_Camera")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new(name="Hero_Camera", object_data=cam_data)
    cam_obj.location = Vector((16.0, -24.0, 14.0))
    direction = Vector((0.0, 0.0, 8.0)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Configure EEVEE & 9:16 60fps MP4 output settings (does NOT execute render)
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 60
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = 'VIDEO'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'


def main():
    validate_blender_version()
    scene, sub_cols, buildings_col, env_col = reset_scene()
    mat_roof = build_modular_kit(sub_cols, module_width=3.0, floor_height=3.2)
    buildify_ng = create_buildify_node_group(sub_cols, mat_roof)

    # Spawn a small city block of 3 procedural buildings
    spawn_building_from_footprint(
        "Hero_Tower_01",
        (0.0, 0.0, 0.0),
        width_modules=4,
        depth_modules=3,
        floors=6,
        seed=101,
        ng=buildify_ng,
        buildings_col=buildings_col,
    )
    spawn_building_from_footprint(
        "Side_Block_Left",
        (-13.5, 1.5, 0.0),
        width_modules=3,
        depth_modules=3,
        floors=4,
        seed=202,
        ng=buildify_ng,
        buildings_col=buildings_col,
    )
    spawn_building_from_footprint(
        "Side_Block_Right",
        (13.5, 1.5, 0.0),
        width_modules=3,
        depth_modules=3,
        floors=5,
        seed=303,
        ng=buildify_ng,
        buildings_col=buildings_col,
    )

    setup_scene_lighting_and_camera(scene, env_col)
    print("Buildify Blender 5.2.3 procedural city block generated successfully.")


if __name__ == "__main__":
    main()
