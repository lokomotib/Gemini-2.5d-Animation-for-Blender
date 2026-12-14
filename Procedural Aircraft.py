import bpy
import math

# ==============================================================================
# BLENDER 5.2.3 LTS PROCEDURAL AIRCRAFT GENERATOR
# Replicates parametric Geometry Nodes aircraft synthesis with RNA property
# exposure, multi-material assignment, and animation-ready mechanical controls.
# ==============================================================================


def clear_scene():
    """Reset the Blender session to an empty startup state (CLI/batch use only)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def find_enabled_socket(sockets, name, fallback_names=None):
    """Blender 5.2 safe socket lookup by name among enabled sockets."""
    candidates = [name] + (list(fallback_names) if fallback_names else [])
    for candidate in candidates:
        for sock in sockets:
            if sock.name == candidate and getattr(sock, "enabled", True):
                return sock
    for candidate in candidates:
        for sock in sockets:
            if sock.name == candidate:
                return sock
    raise KeyError(
        f"Socket '{name}' (fallbacks: {fallback_names}) not found in "
        f"{[(s.name, getattr(s, 'enabled', True)) for s in sockets]}"
    )


def ensure_material_node_tree(mat):
    """Ensure a material has an active node tree without triggering 5.x deprecation warnings."""
    if mat.node_tree is None and hasattr(mat, "use_nodes"):
        mat.use_nodes = True
    if mat.node_tree is None:
        raise RuntimeError(f"Material '{mat.name}' did not initialize a valid node_tree.")
    return mat.node_tree


def create_procedural_materials():
    """Create PBR materials for hull, canopy glass, bare metal, and strobes."""
    mats = {}

    # 1. Airframe Hull (Painted metal with procedural panel seams)
    mat_hull = bpy.data.materials.new(name="MAT_Airframe_Hull")
    nt = ensure_material_node_tree(mat_hull)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    find_enabled_socket(bsdf.inputs, "Base Color").default_value = (0.76, 0.79, 0.82, 1.0)
    find_enabled_socket(bsdf.inputs, "Metallic").default_value = 0.35
    find_enabled_socket(bsdf.inputs, "Coat Weight").default_value = 0.25

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    find_enabled_socket(brick.inputs, "Scale").default_value = 6.0
    find_enabled_socket(brick.inputs, "Mortar Size").default_value = 0.012
    find_enabled_socket(brick.inputs, "Mortar Smooth").default_value = 0.1
    find_enabled_socket(brick.inputs, "Color1").default_value = (0.78, 0.81, 0.84, 1.0)
    find_enabled_socket(brick.inputs, "Color2").default_value = (0.70, 0.73, 0.77, 1.0)
    find_enabled_socket(brick.inputs, "Mortar").default_value = (0.22, 0.24, 0.27, 1.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    find_enabled_socket(noise.inputs, "Scale").default_value = 18.0
    find_enabled_socket(noise.inputs, "Detail").default_value = 6.0

    map_rough = nt.nodes.new("ShaderNodeMapRange")
    find_enabled_socket(map_rough.inputs, "To Min").default_value = 0.26
    find_enabled_socket(map_rough.inputs, "To Max").default_value = 0.44

    bump = nt.nodes.new("ShaderNodeBump")
    find_enabled_socket(bump.inputs, "Strength").default_value = 0.08
    find_enabled_socket(bump.inputs, "Distance").default_value = 0.01

    nt.links.new(
        find_enabled_socket(tex_coord.outputs, "Object"),
        find_enabled_socket(brick.inputs, "Vector"),
    )
    nt.links.new(
        find_enabled_socket(tex_coord.outputs, "Object"),
        find_enabled_socket(noise.inputs, "Vector"),
    )
    nt.links.new(
        find_enabled_socket(brick.outputs, "Color"),
        find_enabled_socket(bsdf.inputs, "Base Color"),
    )
    nt.links.new(
        find_enabled_socket(brick.outputs, "Fac", fallback_names=["Factor"]),
        find_enabled_socket(bump.inputs, "Height"),
    )
    nt.links.new(
        find_enabled_socket(noise.outputs, "Fac", fallback_names=["Factor"]),
        find_enabled_socket(map_rough.inputs, "Value"),
    )
    nt.links.new(
        find_enabled_socket(map_rough.outputs, "Result"),
        find_enabled_socket(bsdf.inputs, "Roughness"),
    )
    nt.links.new(
        find_enabled_socket(bump.outputs, "Normal"),
        find_enabled_socket(bsdf.inputs, "Normal"),
    )
    nt.links.new(
        find_enabled_socket(bsdf.outputs, "BSDF"),
        find_enabled_socket(out.inputs, "Surface"),
    )
    mats["hull"] = mat_hull

    # 2. Canopy Glass (Tinted reflective aviation polycarbonate)
    mat_glass = bpy.data.materials.new(name="MAT_Canopy_Glass")
    nt = ensure_material_node_tree(mat_glass)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    find_enabled_socket(bsdf.inputs, "Base Color").default_value = (0.04, 0.09, 0.14, 1.0)
    find_enabled_socket(bsdf.inputs, "Metallic").default_value = 0.15
    find_enabled_socket(bsdf.inputs, "Roughness").default_value = 0.04
    find_enabled_socket(bsdf.inputs, "IOR").default_value = 1.49
    find_enabled_socket(bsdf.inputs, "Transmission Weight").default_value = 0.85
    find_enabled_socket(bsdf.inputs, "Coat Weight").default_value = 0.6
    nt.links.new(
        find_enabled_socket(bsdf.outputs, "BSDF"),
        find_enabled_socket(out.inputs, "Surface"),
    )
    mats["glass"] = mat_glass

    # 3. Engine & Strut Metal (Brushed titanium / steel)
    mat_metal = bpy.data.materials.new(name="MAT_Engine_Metal")
    nt = ensure_material_node_tree(mat_metal)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    find_enabled_socket(bsdf.inputs, "Base Color").default_value = (0.28, 0.30, 0.33, 1.0)
    find_enabled_socket(bsdf.inputs, "Metallic").default_value = 0.92
    find_enabled_socket(bsdf.inputs, "Roughness").default_value = 0.24
    nt.links.new(
        find_enabled_socket(bsdf.outputs, "BSDF"),
        find_enabled_socket(out.inputs, "Surface"),
    )
    mats["metal"] = mat_metal

    # 4. Navigation / Afterburner Emissive
    mat_emit = bpy.data.materials.new(name="MAT_Nav_Emissive")
    nt = ensure_material_node_tree(mat_emit)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    find_enabled_socket(bsdf.inputs, "Base Color").default_value = (1.0, 0.35, 0.05, 1.0)
    find_enabled_socket(bsdf.inputs, "Emission Color").default_value = (1.0, 0.35, 0.05, 1.0)
    find_enabled_socket(bsdf.inputs, "Emission Strength").default_value = 12.0
    nt.links.new(
        find_enabled_socket(bsdf.outputs, "BSDF"),
        find_enabled_socket(out.inputs, "Surface"),
    )
    mats["emit"] = mat_emit

    return mats


def add_group_input(ng, name, socket_type, default=None, min_val=None, max_val=None, subtype="NONE"):
    """Create a typed Group Input socket in Blender 5.2 node_group.interface."""
    item = ng.interface.new_socket(name=name, in_out="INPUT", socket_type=socket_type)
    if subtype != "NONE" and hasattr(item, "subtype"):
        item.subtype = subtype
    if default is not None and hasattr(item, "default_value"):
        item.default_value = default
    if min_val is not None and hasattr(item, "min_value"):
        item.min_value = min_val
    if max_val is not None and hasattr(item, "max_value"):
        item.max_value = max_val
    return item


def build_aircraft_node_group(mats):
    """Construct the complete parametric Aircraft_Generator GeometryNodeTree."""
    ng = bpy.data.node_groups.new(name="Aircraft_Generator", type="GeometryNodeTree")
    ng.is_modifier = True

    # Interface Outputs & Inputs
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    add_group_input(ng, "Fuselage Length", "NodeSocketFloat", default=18.0, min_val=4.0, max_val=80.0, subtype="DISTANCE")
    add_group_input(ng, "Fuselage Radius", "NodeSocketFloat", default=1.35, min_val=0.3, max_val=6.0, subtype="DISTANCE")
    add_group_input(ng, "Fuselage Ovality Z", "NodeSocketFloat", default=1.08, min_val=0.5, max_val=2.0)
    add_group_input(ng, "Canopy Offset Y", "NodeSocketFloat", default=3.2, min_val=-10.0, max_val=30.0, subtype="DISTANCE")
    add_group_input(ng, "Canopy Length", "NodeSocketFloat", default=3.6, min_val=0.8, max_val=15.0, subtype="DISTANCE")
    add_group_input(ng, "Canopy Height", "NodeSocketFloat", default=0.65, min_val=0.1, max_val=3.0, subtype="DISTANCE")
    add_group_input(ng, "Wing Span", "NodeSocketFloat", default=16.0, min_val=3.0, max_val=80.0, subtype="DISTANCE")
    add_group_input(ng, "Wing Root Chord", "NodeSocketFloat", default=3.4, min_val=0.5, max_val=15.0, subtype="DISTANCE")
    add_group_input(ng, "Wing Tip Chord", "NodeSocketFloat", default=1.1, min_val=0.1, max_val=8.0, subtype="DISTANCE")
    add_group_input(ng, "Wing Sweep Y", "NodeSocketFloat", default=-2.8, min_val=-15.0, max_val=10.0, subtype="DISTANCE")
    add_group_input(ng, "Wing Dihedral Z", "NodeSocketFloat", default=0.65, min_val=-4.0, max_val=6.0, subtype="DISTANCE")
    add_group_input(ng, "Wing Position Y", "NodeSocketFloat", default=-0.5, min_val=-20.0, max_val=20.0, subtype="DISTANCE")
    add_group_input(ng, "Tail Height", "NodeSocketFloat", default=3.4, min_val=0.5, max_val=15.0, subtype="DISTANCE")
    add_group_input(ng, "H-Tail Span", "NodeSocketFloat", default=6.2, min_val=1.0, max_val=25.0, subtype="DISTANCE")
    add_group_input(ng, "Engine Radius", "NodeSocketFloat", default=0.62, min_val=0.15, max_val=3.0, subtype="DISTANCE")
    add_group_input(ng, "Engine Span Offset", "NodeSocketFloat", default=3.4, min_val=0.8, max_val=20.0, subtype="DISTANCE")
    add_group_input(ng, "Rotor Spin Angle", "NodeSocketFloat", default=0.0, subtype="ANGLE")
    add_group_input(ng, "Gear Deploy", "NodeSocketFloat", default=1.0, min_val=0.0, max_val=1.0, subtype="FACTOR")

    nodes = ng.nodes
    links = ng.links

    g_in = nodes.new("NodeGroupInput")
    g_in.location = (-1400, 0)
    g_out = nodes.new("NodeGroupOutput")
    g_out.location = (1600, 0)

    # --------------------------------------------------------------------------
    # BRANCH A: FUSELAGE (Tapered spine curve swept with elliptical profile)
    # --------------------------------------------------------------------------
    half_len = nodes.new("ShaderNodeMath")
    half_len.operation = "MULTIPLY"
    half_len.inputs[1].default_value = 0.5
    links.new(g_in.outputs["Fuselage Length"], half_len.inputs[0])

    neg_half_len = nodes.new("ShaderNodeMath")
    neg_half_len.operation = "MULTIPLY"
    neg_half_len.inputs[1].default_value = -0.5
    links.new(g_in.outputs["Fuselage Length"], neg_half_len.inputs[0])

    comb_start = nodes.new("ShaderNodeCombineXYZ")
    links.new(find_enabled_socket(neg_half_len.outputs, "Value"), find_enabled_socket(comb_start.inputs, "Y"))

    comb_end = nodes.new("ShaderNodeCombineXYZ")
    links.new(find_enabled_socket(half_len.outputs, "Value"), find_enabled_socket(comb_end.inputs, "Y"))

    fuse_line = nodes.new("GeometryNodeCurvePrimitiveLine")
    links.new(find_enabled_socket(comb_start.outputs, "Vector"), find_enabled_socket(fuse_line.inputs, "Start"))
    links.new(find_enabled_socket(comb_end.outputs, "Vector"), find_enabled_socket(fuse_line.inputs, "End"))

    resample_fuse = nodes.new("GeometryNodeResampleCurve")
    find_enabled_socket(resample_fuse.inputs, "Mode").default_value = "Count"
    find_enabled_socket(resample_fuse.inputs, "Count").default_value = 48
    links.new(find_enabled_socket(fuse_line.outputs, "Curve"), find_enabled_socket(resample_fuse.inputs, "Curve"))

    spline_param = nodes.new("GeometryNodeSplineParameter")
    float_curve = nodes.new("ShaderNodeFloatCurve")
    curve_map = float_curve.mapping.curves[0]
    curve_map.points[0].location = (0.0, 0.04)   # Tail cone tip
    curve_map.points[1].location = (1.0, 0.02)   # Nose cone tip
    curve_map.points.new(0.28, 0.92)
    curve_map.points.new(0.68, 1.00)
    curve_map.points.new(0.88, 0.65)
    float_curve.mapping.update()
    links.new(
        find_enabled_socket(spline_param.outputs, "Factor"),
        find_enabled_socket(float_curve.inputs, "Value"),
    )

    set_radius = nodes.new("GeometryNodeSetCurveRadius")
    links.new(find_enabled_socket(resample_fuse.outputs, "Curve"), find_enabled_socket(set_radius.inputs, "Curve"))
    links.new(find_enabled_socket(float_curve.outputs, "Value"), find_enabled_socket(set_radius.inputs, "Radius"))

    fuse_profile = nodes.new("GeometryNodeCurvePrimitiveCircle")
    find_enabled_socket(fuse_profile.inputs, "Resolution").default_value = 32
    links.new(g_in.outputs["Fuselage Radius"], find_enabled_socket(fuse_profile.inputs, "Radius"))

    # Ovality transform on profile (Curve Circle lies in XY; Y maps to world Z after sweep along +Y)
    profile_scale = nodes.new("ShaderNodeCombineXYZ")
    find_enabled_socket(profile_scale.inputs, "X").default_value = 1.0
    find_enabled_socket(profile_scale.inputs, "Z").default_value = 1.0
    links.new(g_in.outputs["Fuselage Ovality Z"], find_enabled_socket(profile_scale.inputs, "Y"))

    xf_profile = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(fuse_profile.outputs, "Curve"), find_enabled_socket(xf_profile.inputs, "Geometry"))
    links.new(find_enabled_socket(profile_scale.outputs, "Vector"), find_enabled_socket(xf_profile.inputs, "Scale"))

    fuse_mesh = nodes.new("GeometryNodeCurveToMesh")
    find_enabled_socket(fuse_mesh.inputs, "Fill Caps").default_value = True
    links.new(find_enabled_socket(set_radius.outputs, "Curve"), find_enabled_socket(fuse_mesh.inputs, "Curve"))
    links.new(find_enabled_socket(xf_profile.outputs, "Geometry"), find_enabled_socket(fuse_mesh.inputs, "Profile Curve"))

    set_smooth_fuse = nodes.new("GeometryNodeSetShadeSmooth")
    links.new(find_enabled_socket(fuse_mesh.outputs, "Mesh"), find_enabled_socket(set_smooth_fuse.inputs, "Geometry"))

    mat_fuse_node = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_fuse_node.inputs, "Material").default_value = mats["hull"]
    links.new(find_enabled_socket(set_smooth_fuse.outputs, "Geometry"), find_enabled_socket(mat_fuse_node.inputs, "Geometry"))

    # --------------------------------------------------------------------------
    # BRANCH B: COCKPIT CANOPY (UV Sphere sculpted and positioned above nose)
    # --------------------------------------------------------------------------
    canopy_sphere = nodes.new("GeometryNodeMeshUVSphere")
    find_enabled_socket(canopy_sphere.inputs, "Segments").default_value = 24
    find_enabled_socket(canopy_sphere.inputs, "Rings").default_value = 16
    find_enabled_socket(canopy_sphere.inputs, "Radius").default_value = 0.5

    canopy_scale = nodes.new("ShaderNodeCombineXYZ")
    links.new(g_in.outputs["Fuselage Radius"], find_enabled_socket(canopy_scale.inputs, "X"))
    links.new(g_in.outputs["Canopy Length"], find_enabled_socket(canopy_scale.inputs, "Y"))
    links.new(g_in.outputs["Canopy Height"], find_enabled_socket(canopy_scale.inputs, "Z"))

    canopy_z_pos = nodes.new("ShaderNodeMath")
    canopy_z_pos.operation = "MULTIPLY"
    canopy_z_pos.inputs[1].default_value = 0.72
    links.new(g_in.outputs["Fuselage Radius"], canopy_z_pos.inputs[0])

    canopy_trans = nodes.new("ShaderNodeCombineXYZ")
    links.new(g_in.outputs["Canopy Offset Y"], find_enabled_socket(canopy_trans.inputs, "Y"))
    links.new(find_enabled_socket(canopy_z_pos.outputs, "Value"), find_enabled_socket(canopy_trans.inputs, "Z"))

    xf_canopy = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(canopy_sphere.outputs, "Mesh"), find_enabled_socket(xf_canopy.inputs, "Geometry"))
    links.new(find_enabled_socket(canopy_trans.outputs, "Vector"), find_enabled_socket(xf_canopy.inputs, "Translation"))
    links.new(find_enabled_socket(canopy_scale.outputs, "Vector"), find_enabled_socket(xf_canopy.inputs, "Scale"))

    smooth_canopy = nodes.new("GeometryNodeSetShadeSmooth")
    links.new(find_enabled_socket(xf_canopy.outputs, "Geometry"), find_enabled_socket(smooth_canopy.inputs, "Geometry"))

    mat_canopy_node = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_canopy_node.inputs, "Material").default_value = mats["glass"]
    links.new(find_enabled_socket(smooth_canopy.outputs, "Geometry"), find_enabled_socket(mat_canopy_node.inputs, "Geometry"))

    # --------------------------------------------------------------------------
    # BRANCH C: SYMMETRIC SWEPT MAIN WINGS
    # --------------------------------------------------------------------------
    half_span = nodes.new("ShaderNodeMath")
    half_span.operation = "MULTIPLY"
    half_span.inputs[1].default_value = 0.5
    links.new(g_in.outputs["Wing Span"], half_span.inputs[0])

    wing_tip_vec = nodes.new("ShaderNodeCombineXYZ")
    links.new(find_enabled_socket(half_span.outputs, "Value"), find_enabled_socket(wing_tip_vec.inputs, "X"))
    links.new(g_in.outputs["Wing Sweep Y"], find_enabled_socket(wing_tip_vec.inputs, "Y"))
    links.new(g_in.outputs["Wing Dihedral Z"], find_enabled_socket(wing_tip_vec.inputs, "Z"))

    wing_line = nodes.new("GeometryNodeCurvePrimitiveLine")
    links.new(find_enabled_socket(wing_tip_vec.outputs, "Vector"), find_enabled_socket(wing_line.inputs, "End"))

    resample_wing = nodes.new("GeometryNodeResampleCurve")
    find_enabled_socket(resample_wing.inputs, "Mode").default_value = "Count"
    find_enabled_socket(resample_wing.inputs, "Count").default_value = 16
    links.new(find_enabled_socket(wing_line.outputs, "Curve"), find_enabled_socket(resample_wing.inputs, "Curve"))

    wing_param = nodes.new("GeometryNodeSplineParameter")
    chord_lerp = nodes.new("ShaderNodeMapRange")
    links.new(find_enabled_socket(wing_param.outputs, "Factor"), find_enabled_socket(chord_lerp.inputs, "Value"))
    links.new(g_in.outputs["Wing Root Chord"], find_enabled_socket(chord_lerp.inputs, "To Min"))
    links.new(g_in.outputs["Wing Tip Chord"], find_enabled_socket(chord_lerp.inputs, "To Max"))

    set_wing_rad = nodes.new("GeometryNodeSetCurveRadius")
    links.new(find_enabled_socket(resample_wing.outputs, "Curve"), find_enabled_socket(set_wing_rad.inputs, "Curve"))
    links.new(find_enabled_socket(chord_lerp.outputs, "Result"), find_enabled_socket(set_wing_rad.inputs, "Radius"))

    # Flattened Airfoil Profile
    airfoil_circ = nodes.new("GeometryNodeCurvePrimitiveCircle")
    find_enabled_socket(airfoil_circ.inputs, "Resolution").default_value = 20
    find_enabled_socket(airfoil_circ.inputs, "Radius").default_value = 0.5

    xf_airfoil = nodes.new("GeometryNodeTransform")
    find_enabled_socket(xf_airfoil.inputs, "Scale").default_value = (1.0, 0.14, 1.0)
    links.new(find_enabled_socket(airfoil_circ.outputs, "Curve"), find_enabled_socket(xf_airfoil.inputs, "Geometry"))

    wing_mesh = nodes.new("GeometryNodeCurveToMesh")
    find_enabled_socket(wing_mesh.inputs, "Fill Caps").default_value = True
    links.new(find_enabled_socket(set_wing_rad.outputs, "Curve"), find_enabled_socket(wing_mesh.inputs, "Curve"))
    links.new(find_enabled_socket(xf_airfoil.outputs, "Geometry"), find_enabled_socket(wing_mesh.inputs, "Profile Curve"))

    # Position Right Wing & Mirror Left Wing via negative X scale + Flip Faces
    wing_pos_vec = nodes.new("ShaderNodeCombineXYZ")
    links.new(g_in.outputs["Wing Position Y"], find_enabled_socket(wing_pos_vec.inputs, "Y"))

    xf_wing_r = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(wing_mesh.outputs, "Mesh"), find_enabled_socket(xf_wing_r.inputs, "Geometry"))
    links.new(find_enabled_socket(wing_pos_vec.outputs, "Vector"), find_enabled_socket(xf_wing_r.inputs, "Translation"))

    xf_wing_l = nodes.new("GeometryNodeTransform")
    find_enabled_socket(xf_wing_l.inputs, "Scale").default_value = (-1.0, 1.0, 1.0)
    links.new(find_enabled_socket(xf_wing_r.outputs, "Geometry"), find_enabled_socket(xf_wing_l.inputs, "Geometry"))

    flip_wing_l = nodes.new("GeometryNodeFlipFaces")
    links.new(find_enabled_socket(xf_wing_l.outputs, "Geometry"), find_enabled_socket(flip_wing_l.inputs, "Mesh"))

    join_wings = nodes.new("GeometryNodeJoinGeometry")
    links.new(find_enabled_socket(xf_wing_r.outputs, "Geometry"), find_enabled_socket(join_wings.inputs, "Geometry"))
    links.new(find_enabled_socket(flip_wing_l.outputs, "Mesh"), find_enabled_socket(join_wings.inputs, "Geometry"))

    mat_wing_node = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_wing_node.inputs, "Material").default_value = mats["hull"]
    links.new(find_enabled_socket(join_wings.outputs, "Geometry"), find_enabled_socket(mat_wing_node.inputs, "Geometry"))

    # --------------------------------------------------------------------------
    # BRANCH D: EMPENNAGE (Vertical & Horizontal Stabilizers)
    # --------------------------------------------------------------------------
    aft_y = nodes.new("ShaderNodeMath")
    aft_y.operation = "MULTIPLY"
    aft_y.inputs[1].default_value = -0.42
    links.new(g_in.outputs["Fuselage Length"], aft_y.inputs[0])

    vtail_end = nodes.new("ShaderNodeCombineXYZ")
    find_enabled_socket(vtail_end.inputs, "Y").default_value = -1.4
    links.new(g_in.outputs["Tail Height"], find_enabled_socket(vtail_end.inputs, "Z"))

    vtail_line = nodes.new("GeometryNodeCurvePrimitiveLine")
    links.new(find_enabled_socket(vtail_end.outputs, "Vector"), find_enabled_socket(vtail_line.inputs, "End"))

    vtail_rad = nodes.new("GeometryNodeSetCurveRadius")
    find_enabled_socket(vtail_rad.inputs, "Radius").default_value = 1.6
    links.new(find_enabled_socket(vtail_line.outputs, "Curve"), find_enabled_socket(vtail_rad.inputs, "Curve"))

    vtail_mesh = nodes.new("GeometryNodeCurveToMesh")
    find_enabled_socket(vtail_mesh.inputs, "Fill Caps").default_value = True
    links.new(find_enabled_socket(vtail_rad.outputs, "Curve"), find_enabled_socket(vtail_mesh.inputs, "Curve"))
    links.new(find_enabled_socket(xf_airfoil.outputs, "Geometry"), find_enabled_socket(vtail_mesh.inputs, "Profile Curve"))

    vtail_loc = nodes.new("ShaderNodeCombineXYZ")
    links.new(find_enabled_socket(aft_y.outputs, "Value"), find_enabled_socket(vtail_loc.inputs, "Y"))

    xf_vtail = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(vtail_mesh.outputs, "Mesh"), find_enabled_socket(xf_vtail.inputs, "Geometry"))
    links.new(find_enabled_socket(vtail_loc.outputs, "Vector"), find_enabled_socket(xf_vtail.inputs, "Translation"))

    # Horizontal Stabilizer
    htail_half = nodes.new("ShaderNodeMath")
    htail_half.operation = "MULTIPLY"
    htail_half.inputs[1].default_value = 0.5
    links.new(g_in.outputs["H-Tail Span"], htail_half.inputs[0])

    htail_end = nodes.new("ShaderNodeCombineXYZ")
    find_enabled_socket(htail_end.inputs, "Y").default_value = -1.1
    links.new(find_enabled_socket(htail_half.outputs, "Value"), find_enabled_socket(htail_end.inputs, "X"))

    htail_line = nodes.new("GeometryNodeCurvePrimitiveLine")
    links.new(find_enabled_socket(htail_end.outputs, "Vector"), find_enabled_socket(htail_line.inputs, "End"))

    htail_rad = nodes.new("GeometryNodeSetCurveRadius")
    find_enabled_socket(htail_rad.inputs, "Radius").default_value = 1.35
    links.new(find_enabled_socket(htail_line.outputs, "Curve"), find_enabled_socket(htail_rad.inputs, "Curve"))

    htail_mesh = nodes.new("GeometryNodeCurveToMesh")
    find_enabled_socket(htail_mesh.inputs, "Fill Caps").default_value = True
    links.new(find_enabled_socket(htail_rad.outputs, "Curve"), find_enabled_socket(htail_mesh.inputs, "Curve"))
    links.new(find_enabled_socket(xf_airfoil.outputs, "Geometry"), find_enabled_socket(htail_mesh.inputs, "Profile Curve"))

    xf_htail_r = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(htail_mesh.outputs, "Mesh"), find_enabled_socket(xf_htail_r.inputs, "Geometry"))
    links.new(find_enabled_socket(vtail_loc.outputs, "Vector"), find_enabled_socket(xf_htail_r.inputs, "Translation"))

    xf_htail_l = nodes.new("GeometryNodeTransform")
    find_enabled_socket(xf_htail_l.inputs, "Scale").default_value = (-1.0, 1.0, 1.0)
    links.new(find_enabled_socket(xf_htail_r.outputs, "Geometry"), find_enabled_socket(xf_htail_l.inputs, "Geometry"))

    flip_htail_l = nodes.new("GeometryNodeFlipFaces")
    links.new(find_enabled_socket(xf_htail_l.outputs, "Geometry"), find_enabled_socket(flip_htail_l.inputs, "Mesh"))

    join_tail = nodes.new("GeometryNodeJoinGeometry")
    links.new(find_enabled_socket(xf_vtail.outputs, "Geometry"), find_enabled_socket(join_tail.inputs, "Geometry"))
    links.new(find_enabled_socket(xf_htail_r.outputs, "Geometry"), find_enabled_socket(join_tail.inputs, "Geometry"))
    links.new(find_enabled_socket(flip_htail_l.outputs, "Mesh"), find_enabled_socket(join_tail.inputs, "Geometry"))

    mat_tail_node = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_tail_node.inputs, "Material").default_value = mats["hull"]
    links.new(find_enabled_socket(join_tail.outputs, "Geometry"), find_enabled_socket(mat_tail_node.inputs, "Geometry"))

    # --------------------------------------------------------------------------
    # BRANCH E: UNDER-WING TURBOFAN ENGINES + ROTATING SPINNER & BLADES
    # --------------------------------------------------------------------------
    nacelle_cyl = nodes.new("GeometryNodeMeshCylinder")
    find_enabled_socket(nacelle_cyl.inputs, "Vertices").default_value = 28
    find_enabled_socket(nacelle_cyl.inputs, "Depth").default_value = 2.6
    links.new(g_in.outputs["Engine Radius"], find_enabled_socket(nacelle_cyl.inputs, "Radius"))

    xf_nacelle_orient = nodes.new("GeometryNodeTransform")
    find_enabled_socket(xf_nacelle_orient.inputs, "Rotation").default_value = (math.radians(90.0), 0.0, 0.0)
    links.new(find_enabled_socket(nacelle_cyl.outputs, "Mesh"), find_enabled_socket(xf_nacelle_orient.inputs, "Geometry"))

    mat_nacelle = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_nacelle.inputs, "Material").default_value = mats["metal"]
    links.new(find_enabled_socket(xf_nacelle_orient.outputs, "Geometry"), find_enabled_socket(mat_nacelle.inputs, "Geometry"))

    # Nose cone spinner inside forward intake (+Y) driven by Rotor Spin Angle
    spinner_radius = nodes.new("ShaderNodeMath")
    spinner_radius.operation = "MULTIPLY"
    spinner_radius.inputs[1].default_value = 0.42
    links.new(g_in.outputs["Engine Radius"], spinner_radius.inputs[0])

    spinner_cone = nodes.new("GeometryNodeMeshCone")
    find_enabled_socket(spinner_cone.inputs, "Vertices").default_value = 20
    find_enabled_socket(spinner_cone.inputs, "Radius Top").default_value = 0.0
    find_enabled_socket(spinner_cone.inputs, "Depth").default_value = 0.75
    links.new(find_enabled_socket(spinner_radius.outputs, "Value"), find_enabled_socket(spinner_cone.inputs, "Radius Bottom"))

    spinner_rot_vec = nodes.new("ShaderNodeCombineXYZ")
    find_enabled_socket(spinner_rot_vec.inputs, "X").default_value = math.radians(-90.0)
    links.new(g_in.outputs["Rotor Spin Angle"], find_enabled_socket(spinner_rot_vec.inputs, "Y"))

    xf_spinner = nodes.new("GeometryNodeTransform")
    find_enabled_socket(xf_spinner.inputs, "Translation").default_value = (0.0, 1.35, 0.0)
    links.new(find_enabled_socket(spinner_cone.outputs, "Mesh"), find_enabled_socket(xf_spinner.inputs, "Geometry"))
    links.new(find_enabled_socket(spinner_rot_vec.outputs, "Vector"), find_enabled_socket(xf_spinner.inputs, "Rotation"))

    mat_spinner = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_spinner.inputs, "Material").default_value = mats["emit"]
    links.new(find_enabled_socket(xf_spinner.outputs, "Geometry"), find_enabled_socket(mat_spinner.inputs, "Geometry"))

    join_single_eng = nodes.new("GeometryNodeJoinGeometry")
    links.new(find_enabled_socket(mat_nacelle.outputs, "Geometry"), find_enabled_socket(join_single_eng.inputs, "Geometry"))
    links.new(find_enabled_socket(mat_spinner.outputs, "Geometry"), find_enabled_socket(join_single_eng.inputs, "Geometry"))

    eng_z_drop = nodes.new("ShaderNodeMath")
    eng_z_drop.operation = "MULTIPLY"
    eng_z_drop.inputs[1].default_value = -0.85
    links.new(g_in.outputs["Engine Radius"], eng_z_drop.inputs[0])

    eng_pos_r = nodes.new("ShaderNodeCombineXYZ")
    links.new(g_in.outputs["Engine Span Offset"], find_enabled_socket(eng_pos_r.inputs, "X"))
    links.new(g_in.outputs["Wing Position Y"], find_enabled_socket(eng_pos_r.inputs, "Y"))
    links.new(find_enabled_socket(eng_z_drop.outputs, "Value"), find_enabled_socket(eng_pos_r.inputs, "Z"))

    xf_eng_r = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(join_single_eng.outputs, "Geometry"), find_enabled_socket(xf_eng_r.inputs, "Geometry"))
    links.new(find_enabled_socket(eng_pos_r.outputs, "Vector"), find_enabled_socket(xf_eng_r.inputs, "Translation"))

    xf_eng_l = nodes.new("GeometryNodeTransform")
    find_enabled_socket(xf_eng_l.inputs, "Scale").default_value = (-1.0, 1.0, 1.0)
    links.new(find_enabled_socket(xf_eng_r.outputs, "Geometry"), find_enabled_socket(xf_eng_l.inputs, "Geometry"))

    flip_eng_l = nodes.new("GeometryNodeFlipFaces")
    links.new(find_enabled_socket(xf_eng_l.outputs, "Geometry"), find_enabled_socket(flip_eng_l.inputs, "Mesh"))

    join_engines = nodes.new("GeometryNodeJoinGeometry")
    links.new(find_enabled_socket(xf_eng_r.outputs, "Geometry"), find_enabled_socket(join_engines.inputs, "Geometry"))
    links.new(find_enabled_socket(flip_eng_l.outputs, "Mesh"), find_enabled_socket(join_engines.inputs, "Geometry"))

    # --------------------------------------------------------------------------
    # BRANCH F: RETRACTABLE LANDING GEAR (Driven by Gear Deploy 0..1)
    # --------------------------------------------------------------------------
    gear_strut = nodes.new("GeometryNodeMeshCylinder")
    find_enabled_socket(gear_strut.inputs, "Vertices").default_value = 12
    find_enabled_socket(gear_strut.inputs, "Radius").default_value = 0.09
    find_enabled_socket(gear_strut.inputs, "Depth").default_value = 1.4

    gear_rot_x = nodes.new("ShaderNodeMapRange")
    find_enabled_socket(gear_rot_x.inputs, "From Min").default_value = 0.0
    find_enabled_socket(gear_rot_x.inputs, "From Max").default_value = 1.0
    find_enabled_socket(gear_rot_x.inputs, "To Min").default_value = math.radians(90.0)
    find_enabled_socket(gear_rot_x.inputs, "To Max").default_value = 0.0
    links.new(g_in.outputs["Gear Deploy"], find_enabled_socket(gear_rot_x.inputs, "Value"))

    gear_rot_vec = nodes.new("ShaderNodeCombineXYZ")
    links.new(find_enabled_socket(gear_rot_x.outputs, "Result"), find_enabled_socket(gear_rot_vec.inputs, "X"))

    gear_scale_vec = nodes.new("ShaderNodeCombineXYZ")
    links.new(g_in.outputs["Gear Deploy"], find_enabled_socket(gear_scale_vec.inputs, "X"))
    links.new(g_in.outputs["Gear Deploy"], find_enabled_socket(gear_scale_vec.inputs, "Y"))
    links.new(g_in.outputs["Gear Deploy"], find_enabled_socket(gear_scale_vec.inputs, "Z"))

    gear_z_offset = nodes.new("ShaderNodeMath")
    gear_z_offset.operation = "MULTIPLY"
    gear_z_offset.inputs[1].default_value = -0.95
    links.new(g_in.outputs["Fuselage Radius"], gear_z_offset.inputs[0])

    nose_gear_y = nodes.new("ShaderNodeMath")
    nose_gear_y.operation = "MULTIPLY"
    nose_gear_y.inputs[1].default_value = 0.34
    links.new(g_in.outputs["Fuselage Length"], nose_gear_y.inputs[0])

    gear_pos = nodes.new("ShaderNodeCombineXYZ")
    links.new(find_enabled_socket(nose_gear_y.outputs, "Value"), find_enabled_socket(gear_pos.inputs, "Y"))
    links.new(find_enabled_socket(gear_z_offset.outputs, "Value"), find_enabled_socket(gear_pos.inputs, "Z"))

    xf_gear = nodes.new("GeometryNodeTransform")
    links.new(find_enabled_socket(gear_strut.outputs, "Mesh"), find_enabled_socket(xf_gear.inputs, "Geometry"))
    links.new(find_enabled_socket(gear_pos.outputs, "Vector"), find_enabled_socket(xf_gear.inputs, "Translation"))
    links.new(find_enabled_socket(gear_rot_vec.outputs, "Vector"), find_enabled_socket(xf_gear.inputs, "Rotation"))
    links.new(find_enabled_socket(gear_scale_vec.outputs, "Vector"), find_enabled_socket(xf_gear.inputs, "Scale"))

    mat_gear_node = nodes.new("GeometryNodeSetMaterial")
    find_enabled_socket(mat_gear_node.inputs, "Material").default_value = mats["metal"]
    links.new(find_enabled_socket(xf_gear.outputs, "Geometry"), find_enabled_socket(mat_gear_node.inputs, "Geometry"))

    # --------------------------------------------------------------------------
    # MASTER ASSEMBLY JOIN
    # --------------------------------------------------------------------------
    master_join = nodes.new("GeometryNodeJoinGeometry")
    master_join.location = (1200, 0)
    links.new(find_enabled_socket(mat_fuse_node.outputs, "Geometry"), find_enabled_socket(master_join.inputs, "Geometry"))
    links.new(find_enabled_socket(mat_canopy_node.outputs, "Geometry"), find_enabled_socket(master_join.inputs, "Geometry"))
    links.new(find_enabled_socket(mat_wing_node.outputs, "Geometry"), find_enabled_socket(master_join.inputs, "Geometry"))
    links.new(find_enabled_socket(mat_tail_node.outputs, "Geometry"), find_enabled_socket(master_join.inputs, "Geometry"))
    links.new(find_enabled_socket(join_engines.outputs, "Geometry"), find_enabled_socket(master_join.inputs, "Geometry"))
    links.new(find_enabled_socket(mat_gear_node.outputs, "Geometry"), find_enabled_socket(master_join.inputs, "Geometry"))

    links.new(find_enabled_socket(master_join.outputs, "Geometry"), g_out.inputs["Geometry"])
    return ng


def get_gn_input_map(mod):
    """Map human-readable Group Input names to Blender 5.2 socket identifiers."""
    if mod.node_group is None:
        raise ValueError(f"Modifier '{mod.name}' has no assigned node_group.")
    name_to_id = {}
    for item in mod.node_group.interface.items_tree:
        if item.item_type == "SOCKET" and item.in_out == "INPUT":
            name_to_id[item.name] = item.identifier
    return name_to_id


def set_gn_modifier_inputs(mod, params_dict):
    """Blender 5.2 compliant RNA property assignment for Geometry Nodes inputs."""
    if not (hasattr(mod, "properties") and hasattr(mod.properties, "inputs")):
        raise RuntimeError(
            f"Blender 5.2 RNA 'modifier.properties.inputs' is unavailable on '{mod.name}'. "
            f"Current runtime: {bpy.app.version_string}"
        )

    name_to_id = get_gn_input_map(mod)
    for name, val in params_dict.items():
        if name not in name_to_id:
            raise KeyError(f"Group Input '{name}' not found in '{mod.node_group.name}'.")
        ident = name_to_id[name]
        mod.properties.inputs[ident].value = val


def keyframe_gn_modifier_input(mod, input_name, value, frame):
    """Set and keyframe a Geometry Nodes modifier input via Blender 5.2 RNA paths."""
    name_to_id = get_gn_input_map(mod)
    if input_name not in name_to_id:
        raise KeyError(f"Group Input '{input_name}' not found in '{mod.node_group.name}'.")
    ident = name_to_id[input_name]
    rna_input = mod.properties.inputs[ident]
    rna_input.value = value
    rna_input.keyframe_insert(data_path="value", frame=frame)


def create_aircraft_object(name="Procedural_Aircraft", archetype="JETLINER"):
    """Build or reuse procedural materials and node group, then instantiate the aircraft object."""
    mats = create_procedural_materials()
    ng = build_aircraft_node_group(mats)

    mesh_data = bpy.data.meshes.new(name=f"{name}_Mesh")
    obj = bpy.data.objects.new(name=name, object_data=mesh_data)

    target_collection = bpy.context.collection or bpy.context.scene.collection
    target_collection.objects.link(obj)
    if bpy.context.view_layer is not None:
        bpy.context.view_layer.objects.active = obj

    mod = obj.modifiers.new(name="Aircraft_Generator", type="NODES")
    mod.node_group = ng

    presets = {
        "JETLINER": {
            "Fuselage Length": 24.0,
            "Fuselage Radius": 1.65,
            "Fuselage Ovality Z": 1.12,
            "Canopy Offset Y": 9.8,
            "Canopy Length": 2.4,
            "Canopy Height": 0.55,
            "Wing Span": 22.0,
            "Wing Root Chord": 4.2,
            "Wing Tip Chord": 1.2,
            "Wing Sweep Y": -3.8,
            "Wing Dihedral Z": 0.9,
            "Wing Position Y": -0.6,
            "Tail Height": 4.2,
            "H-Tail Span": 7.8,
            "Engine Radius": 0.78,
            "Engine Span Offset": 4.4,
            "Gear Deploy": 1.0,
        },
        "FIGHTER": {
            "Fuselage Length": 15.5,
            "Fuselage Radius": 0.95,
            "Fuselage Ovality Z": 0.85,
            "Canopy Offset Y": 3.4,
            "Canopy Length": 3.8,
            "Canopy Height": 0.62,
            "Wing Span": 10.8,
            "Wing Root Chord": 4.8,
            "Wing Tip Chord": 0.85,
            "Wing Sweep Y": -3.6,
            "Wing Dihedral Z": -0.15,
            "Wing Position Y": -1.4,
            "Tail Height": 2.8,
            "H-Tail Span": 5.4,
            "Engine Radius": 0.52,
            "Engine Span Offset": 0.65,
            "Gear Deploy": 0.0,
        },
    }

    if archetype in presets:
        set_gn_modifier_inputs(mod, presets[archetype])

    return obj, mod


if __name__ == "__main__":
    if bpy.app.background:
        clear_scene()
    aircraft_obj, aircraft_mod = create_aircraft_object("Hero_Aircraft", archetype="JETLINER")
    print(f"Created '{aircraft_obj.name}' with modifier '{aircraft_mod.name}' in Blender {bpy.app.version_string}")