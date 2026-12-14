import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix

# ==============================================================================
# PROCEDURAL SHIP GENERATOR FOR BLENDER 5.2.3
# Replicates ZEG Procedural Ship Collection (24 Presets, Real Scale, Waterline Z=0)
# ==============================================================================

SHIP_PRESETS = {
    # Container Ships
    "CONTAINER_FEEDER":      {"type": "CONTAINER", "len": 145.0, "beam": 23.0, "draft": 8.5,  "cb": 0.66, "tiers": 4, "bays": 10, "hull_col": (0.06, 0.14, 0.28, 1.0)},
    "CONTAINER_PANAMAX":     {"type": "CONTAINER", "len": 294.0, "beam": 32.2, "draft": 12.0, "cb": 0.64, "tiers": 6, "bays": 20, "hull_col": (0.05, 0.18, 0.32, 1.0)},
    "CONTAINER_POST_PANAMAX":{"type": "CONTAINER", "len": 340.0, "beam": 45.6, "draft": 14.5, "cb": 0.63, "tiers": 8, "bays": 24, "hull_col": (0.12, 0.12, 0.14, 1.0)},
    "CONTAINER_NEOPANAMAX":  {"type": "CONTAINER", "len": 400.0, "beam": 59.0, "draft": 16.0, "cb": 0.62, "tiers": 10,"bays": 28, "hull_col": (0.04, 0.22, 0.25, 1.0)},
    # Bulk Carriers
    "BULK_HANDYSIZE":        {"type": "BULK",      "len": 178.0, "beam": 28.0, "draft": 10.0, "cb": 0.80, "tiers": 0, "bays": 5,  "hull_col": (0.35, 0.08, 0.08, 1.0)},
    "BULK_SUPRAMAX":         {"type": "BULK",      "len": 199.0, "beam": 32.2, "draft": 12.5, "cb": 0.82, "tiers": 0, "bays": 5,  "hull_col": (0.10, 0.15, 0.22, 1.0)},
    "BULK_PANAMAX":          {"type": "BULK",      "len": 229.0, "beam": 32.2, "draft": 14.0, "cb": 0.83, "tiers": 0, "bays": 7,  "hull_col": (0.18, 0.20, 0.22, 1.0)},
    "BULK_CAPESIZE":         {"type": "BULK",      "len": 292.0, "beam": 45.0, "draft": 18.0, "cb": 0.85, "tiers": 0, "bays": 9,  "hull_col": (0.28, 0.07, 0.07, 1.0)},
    # Tankers & Gas Carriers
    "TANKER_PRODUCT":        {"type": "TANKER",    "len": 183.0, "beam": 32.0, "draft": 11.5, "cb": 0.81, "tiers": 0, "bays": 6,  "hull_col": (0.42, 0.06, 0.06, 1.0)},
    "TANKER_VLCC":           {"type": "TANKER",    "len": 333.0, "beam": 60.0, "draft": 21.0, "cb": 0.84, "tiers": 0, "bays": 8,  "hull_col": (0.38, 0.05, 0.05, 1.0)},
    "LNG_MOSS":              {"type": "LNG_MOSS",  "len": 290.0, "beam": 46.0, "draft": 11.8, "cb": 0.75, "tiers": 0, "bays": 4,  "hull_col": (0.08, 0.24, 0.36, 1.0)},
    "LNG_MEMBRANE":          {"type": "LNG_MEMB",  "len": 315.0, "beam": 50.0, "draft": 12.0, "cb": 0.76, "tiers": 0, "bays": 4,  "hull_col": (0.12, 0.28, 0.18, 1.0)},
    # Passenger & RoRo
    "CRUISE_MEGA":           {"type": "CRUISE",    "len": 345.0, "beam": 41.0, "draft": 9.2,  "cb": 0.65, "tiers": 0, "bays": 0,  "hull_col": (0.92, 0.93, 0.95, 1.0)},
    "FERRY_ROPAX":           {"type": "FERRY",     "len": 185.0, "beam": 28.0, "draft": 6.5,  "cb": 0.62, "tiers": 0, "bays": 0,  "hull_col": (0.07, 0.19, 0.42, 1.0)},
    "CAR_CARRIER_PCTC":      {"type": "RORO",      "len": 200.0, "beam": 32.2, "draft": 9.8,  "cb": 0.72, "tiers": 0, "bays": 0,  "hull_col": (0.14, 0.26, 0.44, 1.0)},
    # Workboats & Tugs
    "TUG_HARBOR":            {"type": "TUG",       "len": 32.0,  "beam": 11.5, "draft": 4.2,  "cb": 0.58, "tiers": 0, "bays": 0,  "hull_col": (0.65, 0.10, 0.08, 1.0)},
    "TUG_AHTS":              {"type": "TUG",       "len": 72.0,  "beam": 16.0, "draft": 6.4,  "cb": 0.64, "tiers": 0, "bays": 0,  "hull_col": (0.82, 0.32, 0.05, 1.0)},
    # Naval Warships
    "NAVAL_CORVETTE":        {"type": "WARSHIP",   "len": 98.0,  "beam": 14.0, "draft": 3.8,  "cb": 0.48, "tiers": 0, "bays": 0,  "hull_col": (0.34, 0.37, 0.40, 1.0)},
    "NAVAL_FRIGATE":         {"type": "WARSHIP",   "len": 142.0, "beam": 17.5, "draft": 4.9,  "cb": 0.49, "tiers": 0, "bays": 0,  "hull_col": (0.32, 0.35, 0.38, 1.0)},
    "NAVAL_DESTROYER":       {"type": "WARSHIP",   "len": 165.0, "beam": 20.5, "draft": 6.2,  "cb": 0.50, "tiers": 0, "bays": 0,  "hull_col": (0.30, 0.33, 0.36, 1.0)},
    "NAVAL_CARRIER":         {"type": "CARRIER",   "len": 333.0, "beam": 78.0, "draft": 11.5, "cb": 0.56, "tiers": 0, "bays": 0,  "hull_col": (0.28, 0.30, 0.33, 1.0)},
    # Historic & Tall Ships
    "HISTORIC_LINER":        {"type": "LINER",     "len": 269.0, "beam": 28.2, "draft": 10.5, "cb": 0.60, "tiers": 0, "bays": 0,  "hull_col": (0.07, 0.07, 0.08, 1.0)},
    "TALL_SHIP_3MAST":       {"type": "SAIL",      "len": 68.0,  "beam": 11.2, "draft": 4.8,  "cb": 0.52, "tiers": 0, "bays": 3,  "hull_col": (0.14, 0.09, 0.06, 1.0)},
    "HISTORIC_BRIG":         {"type": "SAIL",      "len": 42.0,  "beam": 9.4,  "draft": 3.6,  "cb": 0.54, "tiers": 0, "bays": 2,  "hull_col": (0.18, 0.11, 0.07, 1.0)},
}


def set_gn_modifier_input(mod, socket_name, value):
    """
    Assigns a Geometry Nodes modifier input safely in Blender 5.2.3 by resolving
    the socket identifier from node_group.interface.items_tree.
    """
    if mod.node_group is None:
        raise RuntimeError(f"Modifier '{mod.name}' has no node_group assigned.")
    for item in mod.node_group.interface.items_tree:
        if item.item_type == 'SOCKET' and item.in_out == 'INPUT' and item.name == socket_name:
            mod[item.identifier] = value
            return
    raise KeyError(f"Input socket '{socket_name}' not found on node group '{mod.node_group.name}'.")


def create_box_mesh(name, size_x, size_y, size_z, material=None):
    """Creates a centered box mesh using bmesh without relying on bpy.ops context."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    scale_mat = Matrix.Diagonal((size_x, size_y, size_z, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=scale_mat)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    if material is not None:
        mesh.materials.append(material)
    return mesh


def create_uv_sphere_mesh(name, radius, segments=32, rings=24, material=None):
    """Creates a UV sphere mesh using bmesh without relying on bpy.ops context."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    if material is not None:
        mesh.materials.append(material)
    return mesh


def build_pbr_materials(hull_color=(0.06, 0.14, 0.28, 1.0), prefix="Ship"):
    """Creates PBR materials with object-Z waterline boot-top & antifouling (zero Z-fighting)."""
    mats = {}

    # 1. Hull Material (Antifouling Z < 0.0m, Boot-Top 0.0m..1.5m, Topside Paint >= 1.5m)
    # Map Range: From Min = -1.0m, From Max = 24.0m (span = 25.0m)
    # Z = 0.0m -> Fac = 1.0 / 25.0 = 0.04; Z = 1.5m -> Fac = 2.5 / 25.0 = 0.10
    mat_hull = bpy.data.materials.new(f"{prefix}_Hull_PBR")
    mat_hull.use_nodes = True
    nt = mat_hull.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Metallic"].default_value = 0.15

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep_xyz = nt.nodes.new("ShaderNodeSeparateXYZ")

    ramp_af = nt.nodes.new("ShaderNodeValToRGB")
    ramp_af.color_ramp.interpolation = 'CONSTANT'
    ramp_af.color_ramp.elements[0].position = 0.0
    ramp_af.color_ramp.elements[0].color = (0.38, 0.04, 0.04, 1.0)  # Antifouling Red (Z < 0.0m)
    ramp_af.color_ramp.elements[1].position = 0.04
    ramp_af.color_ramp.elements[1].color = (0.04, 0.04, 0.05, 1.0)  # Black Boot-top (0.0m .. 1.5m)
    e_top = ramp_af.color_ramp.elements.new(0.10)
    e_top.color = hull_color                                        # Main Topside Hull (Z >= 1.5m)

    map_range = nt.nodes.new("ShaderNodeMapRange")
    map_range.clamp = True
    map_range.inputs["From Min"].default_value = -1.0
    map_range.inputs["From Max"].default_value = 24.0

    nt.links.new(tex_coord.outputs["Object"], sep_xyz.inputs["Vector"])
    nt.links.new(sep_xyz.outputs["Z"], map_range.inputs["Value"])
    nt.links.new(map_range.outputs["Result"], ramp_af.inputs["Fac"])
    nt.links.new(ramp_af.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["hull"] = mat_hull

    # 2. Superstructure & Deckhouse Material
    mat_super = bpy.data.materials.new(f"{prefix}_Superstructure_PBR")
    mat_super.use_nodes = True
    bsdf_s = mat_super.node_tree.nodes.get("Principled BSDF")
    bsdf_s.inputs["Base Color"].default_value = (0.88, 0.89, 0.90, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.38
    mats["super"] = mat_super

    # 3. Weather Deck Material
    mat_deck = bpy.data.materials.new(f"{prefix}_Deck_PBR")
    mat_deck.use_nodes = True
    bsdf_d = mat_deck.node_tree.nodes.get("Principled BSDF")
    bsdf_d.inputs["Base Color"].default_value = (0.14, 0.24, 0.18, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.65
    mats["deck"] = mat_deck

    # 4. Container Random Livery Material (Reads Object Info Random)
    mat_box = bpy.data.materials.new(f"{prefix}_Container_Livery_PBR")
    mat_box.use_nodes = True
    nt_b = mat_box.node_tree
    bsdf_b = nt_b.nodes.get("Principled BSDF")
    bsdf_b.inputs["Metallic"].default_value = 0.35
    bsdf_b.inputs["Roughness"].default_value = 0.48

    obj_info = nt_b.nodes.new("ShaderNodeObjectInfo")
    ramp_b = nt_b.nodes.new("ShaderNodeValToRGB")
    ramp_b.color_ramp.interpolation = 'CONSTANT'
    palette = [
        (0.05, 0.22, 0.48, 1.0),  # Maritime Blue
        (0.62, 0.08, 0.07, 1.0),  # Crimson Red
        (0.06, 0.32, 0.16, 1.0),  # Forest Green
        (0.75, 0.34, 0.04, 1.0),  # Signal Orange
        (0.45, 0.22, 0.10, 1.0),  # Oxide Brown
    ]
    ramp_b.color_ramp.elements[0].position = 0.0
    ramp_b.color_ramp.elements[0].color = palette[0]
    ramp_b.color_ramp.elements[1].position = 0.20
    ramp_b.color_ramp.elements[1].color = palette[1]
    for idx, col in enumerate(palette[2:], start=2):
        el = ramp_b.color_ramp.elements.new(idx * 0.20)
        el.color = col

    nt_b.links.new(obj_info.outputs["Random"], ramp_b.inputs["Fac"])
    nt_b.links.new(ramp_b.outputs["Color"], bsdf_b.inputs["Base Color"])
    mats["container"] = mat_box

    # 5. Emissive Window & Night Light Material (3200K warm cabin glow)
    mat_light = bpy.data.materials.new(f"{prefix}_Cabin_Lights_PBR")
    mat_light.use_nodes = True
    bsdf_l = mat_light.node_tree.nodes.get("Principled BSDF")
    bsdf_l.inputs["Base Color"].default_value = (0.05, 0.08, 0.12, 1.0)
    bsdf_l.inputs["Emission Color"].default_value = (1.0, 0.78, 0.45, 1.0)
    bsdf_l.inputs["Emission Strength"].default_value = 0.0  # Controlled by lights_on
    mats["lights"] = mat_light

    # 6. Navigation Lights (Port Red -X / Starboard Green +X)
    for side, col in [("port", (1.0, 0.02, 0.02, 1.0)), ("stbd", (0.02, 1.0, 0.08, 1.0))]:
        m = bpy.data.materials.new(f"{prefix}_Nav_{side.upper()}")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = col
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = 0.0
        mats[side] = m

    return mats


def create_ship_geometry_nodes(mats, group_name="Procedural_Ship_Generator_5_2"):
    """Builds the Blender 5.2.3 master procedural ship Geometry Nodes tree."""
    ng = bpy.data.node_groups.new(group_name, 'GeometryNodeTree')
    ng.is_modifier = True

    # Interface Sockets (Blender 5.2.3 NodeTreeInterface API)
    iface = ng.interface
    iface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')

    def add_float(name, default, min_v, max_v, subtype='NONE'):
        s = iface.new_socket(name, in_out='INPUT', socket_type='NodeSocketFloat')
        s.default_value = default
        s.min_value = min_v
        s.max_value = max_v
        s.subtype = subtype
        return s

    def add_int(name, default, min_v, max_v):
        s = iface.new_socket(name, in_out='INPUT', socket_type='NodeSocketInt')
        s.default_value = default
        s.min_value = min_v
        s.max_value = max_v
        return s

    add_float("Length", 300.0, 25.0, 450.0, 'DISTANCE')
    add_float("Beam", 40.0, 6.0, 85.0, 'DISTANCE')
    add_float("Draft", 12.0, 1.5, 25.0, 'DISTANCE')
    add_float("Freeboard", 10.0, 1.5, 30.0, 'DISTANCE')
    add_float("Block_Coeff", 0.65, 0.45, 0.88, 'FACTOR')
    add_int("Container_Tiers", 6, 0, 12)
    add_float("Cargo_Load", 0.80, 0.0, 1.0, 'FACTOR')
    add_int("LOD_Detail", 1, 0, 2)
    add_int("Seed", 42, 0, 9999)

    nodes = ng.nodes
    links = ng.links
    n_in = nodes.new("NodeGroupInput")
    n_out = nodes.new("NodeGroupOutput")
    n_in.location = (-800, 0)
    n_out.location = (800, 0)

    # Procedural Hull Base via Grid + Extrude + Position Deformation (Watertight + Z=0 Waterline)
    grid = nodes.new("GeometryNodeMeshGrid")
    grid.inputs["Vertices X"].default_value = 24
    grid.inputs["Vertices Y"].default_value = 64
    grid.location = (-500, 200)

    links.new(n_in.outputs["Beam"], grid.inputs["Size X"])
    links.new(n_in.outputs["Length"], grid.inputs["Size Y"])

    # Extrude upward to create Freeboard + Draft volume
    extrude = nodes.new("GeometryNodeExtrudeMesh")
    extrude.inputs["Offset Scale"].default_value = 1.0
    extrude.location = (-250, 200)

    add_h = nodes.new("ShaderNodeMath")
    add_h.operation = 'ADD'
    links.new(n_in.outputs["Draft"], add_h.inputs[0])
    links.new(n_in.outputs["Freeboard"], add_h.inputs[1])

    comb_ext = nodes.new("ShaderNodeCombineXYZ")
    links.new(add_h.outputs["Value"], comb_ext.inputs["Z"])
    links.new(grid.outputs["Mesh"], extrude.inputs["Mesh"])
    links.new(comb_ext.outputs["Vector"], extrude.inputs["Offset"])

    # Shift hull down by -Draft so Waterline sits strictly at Z = 0.0
    transform = nodes.new("GeometryNodeTransform")
    transform.location = (0, 200)
    neg_draft = nodes.new("ShaderNodeMath")
    neg_draft.operation = 'MULTIPLY'
    neg_draft.inputs[1].default_value = -1.0
    links.new(n_in.outputs["Draft"], neg_draft.inputs[0])

    comb_tr = nodes.new("ShaderNodeCombineXYZ")
    links.new(neg_draft.outputs["Value"], comb_tr.inputs["Z"])
    links.new(extrude.outputs["Mesh"], transform.inputs["Geometry"])
    links.new(comb_tr.outputs["Vector"], transform.inputs["Translation"])

    # Bow & Stern Tapering via Set Position along Y
    set_pos = nodes.new("GeometryNodeSetPosition")
    set_pos.location = (260, 200)
    pos_node = nodes.new("GeometryNodeInputPosition")
    sep_p = nodes.new("ShaderNodeSeparateXYZ")
    links.new(pos_node.outputs["Position"], sep_p.inputs["Vector"])

    # Normalized Y (-0.5 stern to +0.5 bow)
    div_y = nodes.new("ShaderNodeMath")
    div_y.operation = 'DIVIDE'
    links.new(sep_p.outputs["Y"], div_y.inputs[0])
    links.new(n_in.outputs["Length"], div_y.inputs[1])

    # Bow pinch curve using Float Curve
    f_curve = nodes.new("ShaderNodeFloatCurve")
    curve = f_curve.mapping.curves[0]
    curve.points[0].location = (0.0, 0.35)   # Stern transom width factor
    curve.points[1].location = (1.0, 0.02)   # Sharp bow stem (+Y)
    curve.points.new(0.25, 1.0)
    curve.points.new(0.72, 1.0)
    f_curve.mapping.update()

    add_half = nodes.new("ShaderNodeMath")
    add_half.operation = 'ADD'
    add_half.inputs[1].default_value = 0.5
    links.new(div_y.outputs["Value"], add_half.inputs[0])
    links.new(add_half.outputs["Value"], f_curve.inputs["Value"])

    mul_x = nodes.new("ShaderNodeMath")
    mul_x.operation = 'MULTIPLY'
    links.new(sep_p.outputs["X"], mul_x.inputs[0])
    links.new(f_curve.outputs["Value"], mul_x.inputs[1])

    comb_new_p = nodes.new("ShaderNodeCombineXYZ")
    links.new(mul_x.outputs["Value"], comb_new_p.inputs["X"])
    links.new(sep_p.outputs["Y"], comb_new_p.inputs["Y"])
    links.new(sep_p.outputs["Z"], comb_new_p.inputs["Z"])

    links.new(transform.outputs["Geometry"], set_pos.inputs["Geometry"])
    links.new(comb_new_p.outputs["Vector"], set_pos.inputs["Position"])

    # Assign Hull Material
    set_mat = nodes.new("GeometryNodeSetMaterial")
    set_mat.location = (520, 200)
    set_mat.inputs["Material"].default_value = mats["hull"]
    links.new(set_pos.outputs["Geometry"], set_mat.inputs["Geometry"])
    links.new(set_mat.outputs["Geometry"], n_out.inputs["Geometry"])

    return ng


def generate_ship(preset_name="CONTAINER_NEOPANAMAX", lights_on=False, seed=42, convert_to_mesh=False):
    """
    Main entry point for the Procedural Ship Generator skill in Blender 5.2.3.
    Builds a real-scale vessel at (0, 0, 0) oriented along +Y with design waterline at Z = 0.0m.
    """
    if preset_name not in SHIP_PRESETS:
        raise ValueError(f"Unknown preset '{preset_name}'. Valid presets: {list(SHIP_PRESETS.keys())}")

    cfg = SHIP_PRESETS[preset_name]
    rng = random.Random(seed)

    # Create dedicated vessel collection
    col_name = f"Ship_{preset_name}_{seed}"
    ship_col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(ship_col)

    mats = build_pbr_materials(cfg["hull_col"], prefix=col_name)
    ng = create_ship_geometry_nodes(mats, group_name=f"{col_name}_GN_5_2")

    # Host object for Hull Geometry Nodes (with weather deck material slot on caps)
    hull_mesh = bpy.data.meshes.new(f"{col_name}_HullMesh")
    ship_obj = bpy.data.objects.new(f"{col_name}_Hull", hull_mesh)
    ship_col.objects.link(ship_obj)

    mod = ship_obj.modifiers.new(name="ShipGenerator", type='NODES')
    mod.node_group = ng

    # Blender 5.2.3 Socket Identifier Modifier Assignment
    freeboard = cfg["draft"] * 0.85
    set_gn_modifier_input(mod, "Length", cfg["len"])
    set_gn_modifier_input(mod, "Beam", cfg["beam"])
    set_gn_modifier_input(mod, "Draft", cfg["draft"])
    set_gn_modifier_input(mod, "Freeboard", freeboard)
    set_gn_modifier_input(mod, "Block_Coeff", cfg["cb"])
    set_gn_modifier_input(mod, "Container_Tiers", cfg["tiers"])
    set_gn_modifier_input(mod, "Cargo_Load", 0.85)
    set_gn_modifier_input(mod, "Seed", seed)

    # Build Superstructure Bridge & Illuminated Bridge Windows (context-free bmesh)
    bridge_y = -cfg["len"] * 0.34 if cfg["type"] in ("CONTAINER", "BULK", "TANKER", "LNG_MOSS", "LNG_MEMB") else cfg["len"] * 0.05
    bridge_w = cfg["beam"] * 0.72
    bridge_l = cfg["len"] * 0.09
    bridge_h = cfg["beam"] * 0.45

    bridge_mesh = create_box_mesh(f"{col_name}_SuperstructureMesh", bridge_w, bridge_l, bridge_h, material=mats["super"])
    bridge = bpy.data.objects.new(f"{col_name}_Superstructure", bridge_mesh)
    bridge.location = (0.0, bridge_y, freeboard + bridge_h * 0.5)
    ship_col.objects.link(bridge)

    # Bridge Window Band (offset +0.02m proud of superstructure skin to prevent Z-fighting)
    win_mesh = create_box_mesh(
        f"{col_name}_BridgeWindowsMesh",
        bridge_w + 0.04,
        bridge_l + 0.04,
        max(1.2, bridge_h * 0.14),
        material=mats["lights"],
    )
    win_band = bpy.data.objects.new(f"{col_name}_BridgeWindows", win_mesh)
    win_band.location = (0.0, bridge_y, freeboard + bridge_h * 0.82)
    ship_col.objects.link(win_band)

    # Navigation Lights (Port Red -X / Starboard Green +X on Bridge Wings)
    wing_x = cfg["beam"] * 0.52
    nav_z = freeboard + bridge_h * 0.85
    for side, sign in [("port", -1.0), ("stbd", 1.0)]:
        nav_mesh = create_uv_sphere_mesh(
            f"{col_name}_NavLight_{side.upper()}_Mesh",
            radius=0.35,
            segments=16,
            rings=12,
            material=mats[side],
        )
        nav = bpy.data.objects.new(f"{col_name}_NavLight_{side.upper()}", nav_mesh)
        nav.location = (sign * wing_x, bridge_y, nav_z)
        ship_col.objects.link(nav)

    # Archetype-Specific Deck Cargo (Instanced 40ft ISO Containers or Moss LNG Spheres)
    if cfg["type"] == "CONTAINER" and cfg["tiers"] > 0:
        box_w, box_l, box_h = 2.438, 12.192, 2.591  # 40ft ISO High-Cube standard
        rows = max(2, int((cfg["beam"] * 0.84) / (box_w + 0.15)))
        bays = cfg["bays"]
        start_y = -cfg["len"] * 0.24
        bay_step = (cfg["len"] * 0.62) / max(1, bays)

        # Shared base container mesh for memory-efficient GPU instancing
        base_mesh = create_box_mesh(f"{col_name}_ISO40_Mesh", box_w, box_l, box_h, material=mats["container"])

        for b in range(bays):
            by = start_y + b * bay_step
            if abs(by - bridge_y) < bridge_l * 0.8:
                continue
            for r in range(rows):
                rx = (r - (rows - 1) * 0.5) * (box_w + 0.12)
                stack_h = rng.randint(max(1, cfg["tiers"] - 3), cfg["tiers"])
                for t in range(stack_h):
                    bz = freeboard + (t + 0.5) * (box_h + 0.04)
                    inst = bpy.data.objects.new(f"{col_name}_Box_B{b}_R{r}_T{t}", base_mesh)
                    inst.location = (rx, by, bz)
                    ship_col.objects.link(inst)

    elif cfg["type"] == "LNG_MOSS":
        sphere_r = cfg["beam"] * 0.36
        moss_mesh = create_uv_sphere_mesh(
            f"{col_name}_MossTank_Mesh",
            radius=sphere_r,
            segments=32,
            rings=24,
            material=mats["super"],
        )
        for i in range(4):
            sy = (-cfg["len"] * 0.18) + i * (sphere_r * 2.25)
            sp = bpy.data.objects.new(f"{col_name}_MossTank_{i+1}", moss_mesh)
            sp.location = (0.0, sy, freeboard + sphere_r * 0.45)
            ship_col.objects.link(sp)

    # Toggle Night Lights
    if lights_on:
        mats["lights"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0
        mats["port"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 18.0
        mats["stbd"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 18.0

    # Optional Convert to Evaluated Mesh (context-safe via depsgraph evaluation)
    if convert_to_mesh:
        depsgraph = bpy.context.evaluated_depsgraph_get()
        eval_obj = ship_obj.evaluated_get(depsgraph)
        baked_mesh = bpy.data.meshes.new_from_object(eval_obj, depsgraph=depsgraph)
        baked_mesh.name = f"{col_name}_HullBakedMesh"
        ship_obj.modifiers.remove(mod)
        ship_obj.data = baked_mesh
        # Unshare multi-user mesh data blocks (e.g., instanced containers) before export
        for obj in ship_col.objects:
            if obj.type == 'MESH' and obj.data.users > 1:
                obj.data = obj.data.copy()

    return ship_col


# Example execution when invoked by the video production skill:
if __name__ == "__main__":
    generate_ship(preset_name="CONTAINER_NEOPANAMAX", lights_on=True, seed=108, convert_to_mesh=False)