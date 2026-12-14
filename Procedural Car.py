import bpy
import math
import sys
import argparse


# ==============================================================================
# 1. PROCEDURAL PBR MATERIAL LIBRARY (BLENDER 5.2.3)
# ==============================================================================
def get_or_create_material(name, builder_fn):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name], do_unlink=True)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    builder_fn(mat)
    return mat


def build_materials(paint_color=(0.06, 0.14, 0.38, 1.0)):
    mats = {}

    # 1. Metallic Clearcoat Car Paint
    def make_paint(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = paint_color
        bsdf.inputs["Metallic"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.18
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 1.0
            bsdf.inputs["Coat Roughness"].default_value = 0.03

        # Micro-flake metallic sparkle bump
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 900.0
        noise.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.025
        bump.inputs["Distance"].default_value = 0.001

        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 2. Tinted Automotive Glass
    def make_glass(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.02, 0.03, 0.04, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.02
        bsdf.inputs["IOR"].default_value = 1.52
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.88
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 3. Matte Trim & Grille Plastic
    def make_trim(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.025, 0.025, 0.03, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.05
        bsdf.inputs["Roughness"].default_value = 0.52
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 4. Vulcanized Tire Rubber (with radial wave tread bump)
    def make_rubber(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.015, 0.015, 0.018, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.72

        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "RINGS"
        wave.rings_direction = "Y"
        wave.inputs["Scale"].default_value = 28.0
        wave.inputs["Distortion"].default_value = 1.5
        wave.inputs["Detail"].default_value = 2.0

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.08
        bump.inputs["Distance"].default_value = 0.003

        nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 5. Brushed Alloy Rim & Chrome
    def make_alloy(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.78, 0.80, 0.83, 1.0)
        bsdf.inputs["Metallic"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.14
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 6. Headlight LED Emitter
    def make_headlight(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.88, 0.94, 1.0, 1.0)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (0.85, 0.94, 1.0, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 14.0
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 7. Taillight LED Emitter
    def make_taillight(mat):
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.8, 0.01, 0.01, 1.0)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.02, 0.02, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 12.0
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    mats["paint"] = get_or_create_material("PCG_Car_Paint", make_paint)
    mats["glass"] = get_or_create_material("PCG_Tinted_Glass", make_glass)
    mats["trim"] = get_or_create_material("PCG_Matte_Trim", make_trim)
    mats["rubber"] = get_or_create_material("PCG_Tire_Rubber", make_rubber)
    mats["alloy"] = get_or_create_material("PCG_Alloy_Rim", make_alloy)
    mats["headlight"] = get_or_create_material("PCG_Headlight_LED", make_headlight)
    mats["taillight"] = get_or_create_material("PCG_Taillight_LED", make_taillight)
    return mats


# ==============================================================================
# 2. GEOMETRY NODES TREE BUILDER (BLENDER 5.2.3 INTERFACE API)
# ==============================================================================
def add_interface_socket(ng, name, socket_type, default=None, min_val=None, max_val=None):
    sock = ng.interface.new_socket(name=name, in_out="INPUT", socket_type=socket_type)
    if default is not None and hasattr(sock, "default_value"):
        sock.default_value = default
    if min_val is not None and hasattr(sock, "min_value"):
        sock.min_value = min_val
    if max_val is not None and hasattr(sock, "max_value"):
        sock.max_value = max_val
    return sock


def build_wheel_node_group(mats):
    name = "PCG_Wheel_Assembly"
    if name in bpy.data.node_groups:
        bpy.data.node_groups.remove(bpy.data.node_groups[name], do_unlink=True)

    ng = bpy.data.node_groups.new(name=name, type="GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    add_interface_socket(ng, "Radius", "NodeSocketFloat", default=0.34, min_val=0.20, max_val=0.65)
    add_interface_socket(ng, "Width", "NodeSocketFloat", default=0.24, min_val=0.12, max_val=0.45)
    add_interface_socket(ng, "Spokes", "NodeSocketInt", default=5, min_val=3, max_val=16)

    gin = ng.nodes.new("NodeGroupInput")
    gout = ng.nodes.new("NodeGroupOutput")

    # Tire Cylinder (rotated so axle aligns along Y-axis)
    tire_cyl = ng.nodes.new("GeometryNodeMeshCylinder")
    tire_cyl.inputs["Vertices"].default_value = 48
    ng.links.new(gin.outputs["Radius"], tire_cyl.inputs["Radius"])
    ng.links.new(gin.outputs["Width"], tire_cyl.inputs["Depth"])

    tire_xf = ng.nodes.new("GeometryNodeTransform")
    tire_xf.inputs["Rotation"].default_value = (math.pi / 2.0, 0.0, 0.0)
    ng.links.new(tire_cyl.outputs["Mesh"], tire_xf.inputs["Geometry"])

    tire_mat = ng.nodes.new("GeometryNodeSetMaterial")
    tire_mat.inputs["Material"].default_value = mats["rubber"]
    ng.links.new(tire_xf.outputs["Geometry"], tire_mat.inputs["Geometry"])

    # Alloy Rim Barrel (68% of tire radius, slightly wider to protrude cleanly)
    rim_rad = ng.nodes.new("ShaderNodeMath")
    rim_rad.operation = "MULTIPLY"
    rim_rad.inputs[1].default_value = 0.68
    ng.links.new(gin.outputs["Radius"], rim_rad.inputs[0])

    rim_depth = ng.nodes.new("ShaderNodeMath")
    rim_depth.operation = "ADD"
    rim_depth.inputs[1].default_value = 0.012
    ng.links.new(gin.outputs["Width"], rim_depth.inputs[0])

    rim_cyl = ng.nodes.new("GeometryNodeMeshCylinder")
    rim_cyl.inputs["Vertices"].default_value = 36
    ng.links.new(rim_rad.outputs["Value"], rim_cyl.inputs["Radius"])
    ng.links.new(rim_depth.outputs["Value"], rim_cyl.inputs["Depth"])

    rim_xf = ng.nodes.new("GeometryNodeTransform")
    rim_xf.inputs["Rotation"].default_value = (math.pi / 2.0, 0.0, 0.0)
    ng.links.new(rim_cyl.outputs["Mesh"], rim_xf.inputs["Geometry"])

    # Radial Spokes via Mesh Circle + Instance on Points
    spoke_circle = ng.nodes.new("GeometryNodeMeshCircle")
    ng.links.new(gin.outputs["Spokes"], spoke_circle.inputs["Vertices"])
    spoke_circle.inputs["Radius"].default_value = 0.01

    spoke_cube = ng.nodes.new("GeometryNodeMeshCube")
    spoke_cube.inputs["Size"].default_value = (0.022, 0.03, 1.0)

    spoke_scale_xyz = ng.nodes.new("ShaderNodeCombineXYZ")
    spoke_scale_xyz.inputs["X"].default_value = 1.0
    spoke_scale_xyz.inputs["Y"].default_value = 1.0
    ng.links.new(rim_rad.outputs["Value"], spoke_scale_xyz.inputs["Z"])

    spoke_xf_base = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(spoke_cube.outputs["Mesh"], spoke_xf_base.inputs["Geometry"])
    ng.links.new(spoke_scale_xyz.outputs["Vector"], spoke_xf_base.inputs["Scale"])

    align_rot = ng.nodes.new("FunctionNodeAlignEulerToVector")
    align_rot.axis = "Z"
    pos_node = ng.nodes.new("GeometryNodeInputPosition")
    ng.links.new(pos_node.outputs["Position"], align_rot.inputs["Vector"])

    inst_spokes = ng.nodes.new("GeometryNodeInstanceOnPoints")
    ng.links.new(spoke_circle.outputs["Mesh"], inst_spokes.inputs["Points"])
    ng.links.new(spoke_xf_base.outputs["Geometry"], inst_spokes.inputs["Instance"])
    ng.links.new(align_rot.outputs["Rotation"], inst_spokes.inputs["Rotation"])

    realize_spokes = ng.nodes.new("GeometryNodeRealizeInstances")
    ng.links.new(inst_spokes.outputs["Instances"], realize_spokes.inputs["Geometry"])

    spokes_rot_y = ng.nodes.new("GeometryNodeTransform")
    spokes_rot_y.inputs["Rotation"].default_value = (math.pi / 2.0, 0.0, 0.0)
    ng.links.new(realize_spokes.outputs["Geometry"], spokes_rot_y.inputs["Geometry"])

    join_rim = ng.nodes.new("GeometryNodeJoinGeometry")
    ng.links.new(rim_xf.outputs["Geometry"], join_rim.inputs["Geometry"])
    ng.links.new(spokes_rot_y.outputs["Geometry"], join_rim.inputs["Geometry"])

    rim_mat = ng.nodes.new("GeometryNodeSetMaterial")
    rim_mat.inputs["Material"].default_value = mats["alloy"]
    ng.links.new(join_rim.outputs["Geometry"], rim_mat.inputs["Geometry"])

    # Combine Tire + Rim
    join_wheel = ng.nodes.new("GeometryNodeJoinGeometry")
    ng.links.new(tire_mat.outputs["Geometry"], join_wheel.inputs["Geometry"])
    ng.links.new(rim_mat.outputs["Geometry"], join_wheel.inputs["Geometry"])

    shade_smooth = ng.nodes.new("GeometryNodeSetShadeSmooth")
    shade_smooth.inputs["Shade Smooth"].default_value = True
    ng.links.new(join_wheel.outputs["Geometry"], shade_smooth.inputs["Geometry"])
    ng.links.new(shade_smooth.outputs["Geometry"], gout.inputs["Geometry"])

    return ng


def build_procedural_car_node_group(mats):
    name = "ProceduralCarGenerator"
    if name in bpy.data.node_groups:
        bpy.data.node_groups.remove(bpy.data.node_groups[name], do_unlink=True)

    wheel_ng = build_wheel_node_group(mats)

    ng = bpy.data.node_groups.new(name=name, type="GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    # Exposed Procedural Parameters (Aligned with Architecture Guide & Archetype Matrix)
    add_interface_socket(ng, "Seed", "NodeSocketInt", default=42, min_val=0, max_val=999999)
    add_interface_socket(ng, "Vehicle Length", "NodeSocketFloat", default=4.55, min_val=3.2, max_val=6.2)
    add_interface_socket(ng, "Vehicle Width", "NodeSocketFloat", default=1.86, min_val=1.5, max_val=2.3)
    add_interface_socket(ng, "Body Height", "NodeSocketFloat", default=1.42, min_val=1.05, max_val=2.2)
    add_interface_socket(ng, "Wheelbase", "NodeSocketFloat", default=2.72, min_val=2.0, max_val=3.8)
    add_interface_socket(ng, "Cabin Ratio", "NodeSocketFloat", default=0.54, min_val=0.35, max_val=0.78)
    add_interface_socket(ng, "Roof Taper", "NodeSocketFloat", default=0.22, min_val=0.0, max_val=0.50)
    add_interface_socket(ng, "Ground Clearance", "NodeSocketFloat", default=0.16, min_val=0.07, max_val=0.40)
    add_interface_socket(ng, "Wheel Radius", "NodeSocketFloat", default=0.34, min_val=0.22, max_val=0.55)
    add_interface_socket(ng, "Wheel Width", "NodeSocketFloat", default=0.24, min_val=0.14, max_val=0.40)
    add_interface_socket(ng, "Rim Spokes", "NodeSocketInt", default=5, min_val=3, max_val=14)
    add_interface_socket(ng, "Spoiler Height", "NodeSocketFloat", default=0.00, min_val=0.0, max_val=0.35)
    add_interface_socket(ng, "Wheel Spin", "NodeSocketFloat", default=0.00)
    add_interface_socket(ng, "Steering Angle", "NodeSocketFloat", default=0.00, min_val=-0.61, max_val=0.61)

    gin = ng.nodes.new("NodeGroupInput")
    gout = ng.nodes.new("NodeGroupOutput")

    # --------------------------------------------------------------------------
    # A. LOWER CHASSIS BODY (Scaled & Beveled via Subdivide)
    # --------------------------------------------------------------------------
    lower_h = ng.nodes.new("ShaderNodeMath")
    lower_h.operation = "MULTIPLY"
    lower_h.inputs[1].default_value = 0.52
    ng.links.new(gin.outputs["Body Height"], lower_h.inputs[0])

    lower_size = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(gin.outputs["Vehicle Length"], lower_size.inputs["X"])
    ng.links.new(gin.outputs["Vehicle Width"], lower_size.inputs["Y"])
    ng.links.new(lower_h.outputs["Value"], lower_size.inputs["Z"])

    lower_cube = ng.nodes.new("GeometryNodeMeshCube")
    lower_cube.inputs["Vertices X"].default_value = 12
    lower_cube.inputs["Vertices Y"].default_value = 8
    lower_cube.inputs["Vertices Z"].default_value = 4
    ng.links.new(lower_size.outputs["Vector"], lower_cube.inputs["Size"])

    # Elevate lower chassis above ground clearance
    half_lower_h = ng.nodes.new("ShaderNodeMath")
    half_lower_h.operation = "MULTIPLY"
    half_lower_h.inputs[1].default_value = 0.5
    ng.links.new(lower_h.outputs["Value"], half_lower_h.inputs[0])

    lower_z = ng.nodes.new("ShaderNodeMath")
    lower_z.operation = "ADD"
    ng.links.new(gin.outputs["Ground Clearance"], lower_z.inputs[0])
    ng.links.new(half_lower_h.outputs["Value"], lower_z.inputs[1])

    lower_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(lower_z.outputs["Value"], lower_pos.inputs["Z"])

    lower_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(lower_cube.outputs["Mesh"], lower_xf.inputs["Geometry"])
    ng.links.new(lower_pos.outputs["Vector"], lower_xf.inputs["Translation"])

    # --------------------------------------------------------------------------
    # B. CABIN GREENHOUSE (Glass + Painted Roof Cap with Roof Taper)
    # --------------------------------------------------------------------------
    cabin_len = ng.nodes.new("ShaderNodeMath")
    cabin_len.operation = "MULTIPLY"
    ng.links.new(gin.outputs["Vehicle Length"], cabin_len.inputs[0])
    ng.links.new(gin.outputs["Cabin Ratio"], cabin_len.inputs[1])

    # cabin_w = Vehicle Width * (1.0 - 0.65 * Roof Taper)
    taper_scaled = ng.nodes.new("ShaderNodeMath")
    taper_scaled.operation = "MULTIPLY"
    taper_scaled.inputs[1].default_value = 0.65
    ng.links.new(gin.outputs["Roof Taper"], taper_scaled.inputs[0])

    cabin_w_factor = ng.nodes.new("ShaderNodeMath")
    cabin_w_factor.operation = "SUBTRACT"
    cabin_w_factor.inputs[0].default_value = 1.0
    ng.links.new(taper_scaled.outputs["Value"], cabin_w_factor.inputs[1])

    cabin_w = ng.nodes.new("ShaderNodeMath")
    cabin_w.operation = "MULTIPLY"
    ng.links.new(gin.outputs["Vehicle Width"], cabin_w.inputs[0])
    ng.links.new(cabin_w_factor.outputs["Value"], cabin_w.inputs[1])

    cabin_h = ng.nodes.new("ShaderNodeMath")
    cabin_h.operation = "MULTIPLY"
    cabin_h.inputs[1].default_value = 0.44
    ng.links.new(gin.outputs["Body Height"], cabin_h.inputs[0])

    cabin_size = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(cabin_len.outputs["Value"], cabin_size.inputs["X"])
    ng.links.new(cabin_w.outputs["Value"], cabin_size.inputs["Y"])
    ng.links.new(cabin_h.outputs["Value"], cabin_size.inputs["Z"])

    cabin_cube = ng.nodes.new("GeometryNodeMeshCube")
    cabin_cube.inputs["Vertices X"].default_value = 6
    cabin_cube.inputs["Vertices Y"].default_value = 4
    cabin_cube.inputs["Vertices Z"].default_value = 3
    ng.links.new(cabin_size.outputs["Vector"], cabin_cube.inputs["Size"])

    # Position cabin slightly rearward (-0.08 * Vehicle Length) and atop lower chassis
    cabin_x_off = ng.nodes.new("ShaderNodeMath")
    cabin_x_off.operation = "MULTIPLY"
    cabin_x_off.inputs[1].default_value = -0.08
    ng.links.new(gin.outputs["Vehicle Length"], cabin_x_off.inputs[0])

    half_cabin_h = ng.nodes.new("ShaderNodeMath")
    half_cabin_h.operation = "MULTIPLY"
    half_cabin_h.inputs[1].default_value = 0.5
    ng.links.new(cabin_h.outputs["Value"], half_cabin_h.inputs[0])

    cabin_z = ng.nodes.new("ShaderNodeMath")
    cabin_z.operation = "ADD"
    ng.links.new(lower_z.outputs["Value"], cabin_z.inputs[0])
    ng.links.new(half_lower_h.outputs["Value"], cabin_z.inputs[1])

    cabin_z_center = ng.nodes.new("ShaderNodeMath")
    cabin_z_center.operation = "ADD"
    ng.links.new(cabin_z.outputs["Value"], cabin_z_center.inputs[0])
    ng.links.new(half_cabin_h.outputs["Value"], cabin_z_center.inputs[1])

    cabin_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(cabin_x_off.outputs["Value"], cabin_pos.inputs["X"])
    ng.links.new(cabin_z_center.outputs["Value"], cabin_pos.inputs["Z"])

    cabin_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(cabin_cube.outputs["Mesh"], cabin_xf.inputs["Geometry"])
    ng.links.new(cabin_pos.outputs["Vector"], cabin_xf.inputs["Translation"])

    cabin_glass_mat = ng.nodes.new("GeometryNodeSetMaterial")
    cabin_glass_mat.inputs["Material"].default_value = mats["glass"]
    ng.links.new(cabin_xf.outputs["Geometry"], cabin_glass_mat.inputs["Geometry"])

    # Painted Roof Panel atop Cabin
    roof_size = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(cabin_len.outputs["Value"], roof_size.inputs["X"])
    ng.links.new(cabin_w.outputs["Value"], roof_size.inputs["Y"])
    roof_size.inputs["Z"].default_value = 0.045

    roof_cube = ng.nodes.new("GeometryNodeMeshCube")
    ng.links.new(roof_size.outputs["Vector"], roof_cube.inputs["Size"])

    roof_z = ng.nodes.new("ShaderNodeMath")
    roof_z.operation = "ADD"
    ng.links.new(cabin_z_center.outputs["Value"], roof_z.inputs[0])
    ng.links.new(half_cabin_h.outputs["Value"], roof_z.inputs[1])

    roof_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(cabin_x_off.outputs["Value"], roof_pos.inputs["X"])
    ng.links.new(roof_z.outputs["Value"], roof_pos.inputs["Z"])

    roof_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(roof_cube.outputs["Mesh"], roof_xf.inputs["Geometry"])
    ng.links.new(roof_pos.outputs["Vector"], roof_xf.inputs["Translation"])

    # --------------------------------------------------------------------------
    # C. BOOLEAN WHEEL-WELL CUTOUTS & REAR SPOILER
    # --------------------------------------------------------------------------
    half_wb = ng.nodes.new("ShaderNodeMath")
    half_wb.operation = "MULTIPLY"
    half_wb.inputs[1].default_value = 0.5
    ng.links.new(gin.outputs["Wheelbase"], half_wb.inputs[0])

    neg_half_wb = ng.nodes.new("ShaderNodeMath")
    neg_half_wb.operation = "MULTIPLY"
    neg_half_wb.inputs[1].default_value = -0.5
    ng.links.new(gin.outputs["Wheelbase"], neg_half_wb.inputs[0])

    arch_rad = ng.nodes.new("ShaderNodeMath")
    arch_rad.operation = "ADD"
    arch_rad.inputs[1].default_value = 0.055
    ng.links.new(gin.outputs["Wheel Radius"], arch_rad.inputs[0])

    arch_depth = ng.nodes.new("ShaderNodeMath")
    arch_depth.operation = "ADD"
    arch_depth.inputs[1].default_value = 0.40
    ng.links.new(gin.outputs["Vehicle Width"], arch_depth.inputs[0])

    arch_cyl = ng.nodes.new("GeometryNodeMeshCylinder")
    arch_cyl.inputs["Vertices"].default_value = 32
    ng.links.new(arch_rad.outputs["Value"], arch_cyl.inputs["Radius"])
    ng.links.new(arch_depth.outputs["Value"], arch_cyl.inputs["Depth"])

    front_arch_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(half_wb.outputs["Value"], front_arch_pos.inputs["X"])
    ng.links.new(gin.outputs["Wheel Radius"], front_arch_pos.inputs["Z"])

    front_arch_xf = ng.nodes.new("GeometryNodeTransform")
    front_arch_xf.inputs["Rotation"].default_value = (math.pi / 2.0, 0.0, 0.0)
    ng.links.new(arch_cyl.outputs["Mesh"], front_arch_xf.inputs["Geometry"])
    ng.links.new(front_arch_pos.outputs["Vector"], front_arch_xf.inputs["Translation"])

    rear_arch_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(neg_half_wb.outputs["Value"], rear_arch_pos.inputs["X"])
    ng.links.new(gin.outputs["Wheel Radius"], rear_arch_pos.inputs["Z"])

    rear_arch_xf = ng.nodes.new("GeometryNodeTransform")
    rear_arch_xf.inputs["Rotation"].default_value = (math.pi / 2.0, 0.0, 0.0)
    ng.links.new(arch_cyl.outputs["Mesh"], rear_arch_xf.inputs["Geometry"])
    ng.links.new(rear_arch_pos.outputs["Vector"], rear_arch_xf.inputs["Translation"])

    join_cutters = ng.nodes.new("GeometryNodeJoinGeometry")
    ng.links.new(front_arch_xf.outputs["Geometry"], join_cutters.inputs["Geometry"])
    ng.links.new(rear_arch_xf.outputs["Geometry"], join_cutters.inputs["Geometry"])

    bool_arches = ng.nodes.new("GeometryNodeMeshBoolean")
    bool_arches.operation = "DIFFERENCE"
    ng.links.new(lower_xf.outputs["Geometry"], bool_arches.inputs["Mesh 1"])
    ng.links.new(join_cutters.outputs["Geometry"], bool_arches.inputs["Mesh 2"])

    join_body = ng.nodes.new("GeometryNodeJoinGeometry")
    ng.links.new(bool_arches.outputs["Mesh"], join_body.inputs["Geometry"])
    ng.links.new(roof_xf.outputs["Geometry"], join_body.inputs["Geometry"])

    body_smooth = ng.nodes.new("GeometryNodeSubdivideMesh")
    body_smooth.inputs["Level"].default_value = 1
    ng.links.new(join_body.outputs["Geometry"], body_smooth.inputs["Mesh"])

    body_paint_mat = ng.nodes.new("GeometryNodeSetMaterial")
    body_paint_mat.inputs["Material"].default_value = mats["paint"]
    ng.links.new(body_smooth.outputs["Geometry"], body_paint_mat.inputs["Geometry"])

    # Optional Rear Spoiler (enabled when Spoiler Height > 0.005)
    spoiler_enabled = ng.nodes.new("FunctionNodeCompare")
    spoiler_enabled.data_type = "FLOAT"
    spoiler_enabled.operation = "GREATER_THAN"
    spoiler_enabled.inputs["B"].default_value = 0.005
    ng.links.new(gin.outputs["Spoiler Height"], spoiler_enabled.inputs["A"])

    spoiler_w = ng.nodes.new("ShaderNodeMath")
    spoiler_w.operation = "MULTIPLY"
    spoiler_w.inputs[1].default_value = 0.88
    ng.links.new(gin.outputs["Vehicle Width"], spoiler_w.inputs[0])

    wing_size = ng.nodes.new("ShaderNodeCombineXYZ")
    wing_size.inputs["X"].default_value = 0.22
    ng.links.new(spoiler_w.outputs["Value"], wing_size.inputs["Y"])
    wing_size.inputs["Z"].default_value = 0.03

    wing_cube = ng.nodes.new("GeometryNodeMeshCube")
    ng.links.new(wing_size.outputs["Vector"], wing_cube.inputs["Size"])

    rear_deck_x = ng.nodes.new("ShaderNodeMath")
    rear_deck_x.operation = "MULTIPLY"
    rear_deck_x.inputs[1].default_value = -0.46
    ng.links.new(gin.outputs["Vehicle Length"], rear_deck_x.inputs[0])

    wing_z = ng.nodes.new("ShaderNodeMath")
    wing_z.operation = "ADD"
    ng.links.new(cabin_z.outputs["Value"], wing_z.inputs[0])
    ng.links.new(gin.outputs["Spoiler Height"], wing_z.inputs[1])

    wing_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(rear_deck_x.outputs["Value"], wing_pos.inputs["X"])
    ng.links.new(wing_z.outputs["Value"], wing_pos.inputs["Z"])

    wing_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(wing_cube.outputs["Mesh"], wing_xf.inputs["Geometry"])
    ng.links.new(wing_pos.outputs["Vector"], wing_xf.inputs["Translation"])

    strut_size = ng.nodes.new("ShaderNodeCombineXYZ")
    strut_size.inputs["X"].default_value = 0.14
    strut_size.inputs["Y"].default_value = 0.03
    ng.links.new(gin.outputs["Spoiler Height"], strut_size.inputs["Z"])

    strut_cube = ng.nodes.new("GeometryNodeMeshCube")
    ng.links.new(strut_size.outputs["Vector"], strut_cube.inputs["Size"])

    half_spoiler_h = ng.nodes.new("ShaderNodeMath")
    half_spoiler_h.operation = "MULTIPLY"
    half_spoiler_h.inputs[1].default_value = 0.5
    ng.links.new(gin.outputs["Spoiler Height"], half_spoiler_h.inputs[0])

    strut_z = ng.nodes.new("ShaderNodeMath")
    strut_z.operation = "ADD"
    ng.links.new(cabin_z.outputs["Value"], strut_z.inputs[0])
    ng.links.new(half_spoiler_h.outputs["Value"], strut_z.inputs[1])

    strut_y = ng.nodes.new("ShaderNodeMath")
    strut_y.operation = "MULTIPLY"
    strut_y.inputs[1].default_value = 0.30
    ng.links.new(gin.outputs["Vehicle Width"], strut_y.inputs[0])

    neg_strut_y = ng.nodes.new("ShaderNodeMath")
    neg_strut_y.operation = "MULTIPLY"
    neg_strut_y.inputs[1].default_value = -0.30
    ng.links.new(gin.outputs["Vehicle Width"], neg_strut_y.inputs[0])

    strut_l_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(rear_deck_x.outputs["Value"], strut_l_pos.inputs["X"])
    ng.links.new(strut_y.outputs["Value"], strut_l_pos.inputs["Y"])
    ng.links.new(strut_z.outputs["Value"], strut_l_pos.inputs["Z"])

    strut_l_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(strut_cube.outputs["Mesh"], strut_l_xf.inputs["Geometry"])
    ng.links.new(strut_l_pos.outputs["Vector"], strut_l_xf.inputs["Translation"])

    strut_r_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(rear_deck_x.outputs["Value"], strut_r_pos.inputs["X"])
    ng.links.new(neg_strut_y.outputs["Value"], strut_r_pos.inputs["Y"])
    ng.links.new(strut_z.outputs["Value"], strut_r_pos.inputs["Z"])

    strut_r_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(strut_cube.outputs["Mesh"], strut_r_xf.inputs["Geometry"])
    ng.links.new(strut_r_pos.outputs["Vector"], strut_r_xf.inputs["Translation"])

    join_spoiler = ng.nodes.new("GeometryNodeJoinGeometry")
    ng.links.new(wing_xf.outputs["Geometry"], join_spoiler.inputs["Geometry"])
    ng.links.new(strut_l_xf.outputs["Geometry"], join_spoiler.inputs["Geometry"])
    ng.links.new(strut_r_xf.outputs["Geometry"], join_spoiler.inputs["Geometry"])

    spoiler_mat = ng.nodes.new("GeometryNodeSetMaterial")
    spoiler_mat.inputs["Material"].default_value = mats["trim"]
    ng.links.new(join_spoiler.outputs["Geometry"], spoiler_mat.inputs["Geometry"])

    spoiler_switch = ng.nodes.new("GeometryNodeSwitch")
    spoiler_switch.input_type = "GEOMETRY"
    ng.links.new(spoiler_enabled.outputs["Result"], spoiler_switch.inputs["Switch"])
    ng.links.new(spoiler_mat.outputs["Geometry"], spoiler_switch.inputs["True"])

    # --------------------------------------------------------------------------
    # D. FRONT HEADLIGHTS, REAR TAILLIGHTS & LOWER TRIM
    # --------------------------------------------------------------------------
    half_len = ng.nodes.new("ShaderNodeMath")
    half_len.operation = "MULTIPLY"
    half_len.inputs[1].default_value = 0.502
    ng.links.new(gin.outputs["Vehicle Length"], half_len.inputs[0])

    neg_half_len = ng.nodes.new("ShaderNodeMath")
    neg_half_len.operation = "MULTIPLY"
    neg_half_len.inputs[1].default_value = -0.502
    ng.links.new(gin.outputs["Vehicle Length"], neg_half_len.inputs[0])

    light_bar_w = ng.nodes.new("ShaderNodeMath")
    light_bar_w.operation = "MULTIPLY"
    light_bar_w.inputs[1].default_value = 0.86
    ng.links.new(gin.outputs["Vehicle Width"], light_bar_w.inputs[0])

    light_size = ng.nodes.new("ShaderNodeCombineXYZ")
    light_size.inputs["X"].default_value = 0.04
    ng.links.new(light_bar_w.outputs["Value"], light_size.inputs["Y"])
    light_size.inputs["Z"].default_value = 0.065

    light_cube = ng.nodes.new("GeometryNodeMeshCube")
    ng.links.new(light_size.outputs["Vector"], light_cube.inputs["Size"])

    headlight_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(half_len.outputs["Value"], headlight_pos.inputs["X"])
    ng.links.new(lower_z.outputs["Value"], headlight_pos.inputs["Z"])

    headlight_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(light_cube.outputs["Mesh"], headlight_xf.inputs["Geometry"])
    ng.links.new(headlight_pos.outputs["Vector"], headlight_xf.inputs["Translation"])

    headlight_mat = ng.nodes.new("GeometryNodeSetMaterial")
    headlight_mat.inputs["Material"].default_value = mats["headlight"]
    ng.links.new(headlight_xf.outputs["Geometry"], headlight_mat.inputs["Geometry"])

    taillight_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(neg_half_len.outputs["Value"], taillight_pos.inputs["X"])
    ng.links.new(lower_z.outputs["Value"], taillight_pos.inputs["Z"])

    taillight_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(light_cube.outputs["Mesh"], taillight_xf.inputs["Geometry"])
    ng.links.new(taillight_pos.outputs["Vector"], taillight_xf.inputs["Translation"])

    taillight_mat = ng.nodes.new("GeometryNodeSetMaterial")
    taillight_mat.inputs["Material"].default_value = mats["taillight"]
    ng.links.new(taillight_xf.outputs["Geometry"], taillight_mat.inputs["Geometry"])

    # Lower Front Grille / Splitter Trim Bar
    grille_w = ng.nodes.new("ShaderNodeMath")
    grille_w.operation = "MULTIPLY"
    grille_w.inputs[1].default_value = 0.78
    ng.links.new(gin.outputs["Vehicle Width"], grille_w.inputs[0])

    grille_size = ng.nodes.new("ShaderNodeCombineXYZ")
    grille_size.inputs["X"].default_value = 0.05
    ng.links.new(grille_w.outputs["Value"], grille_size.inputs["Y"])
    grille_size.inputs["Z"].default_value = 0.11

    grille_cube = ng.nodes.new("GeometryNodeMeshCube")
    ng.links.new(grille_size.outputs["Vector"], grille_cube.inputs["Size"])

    grille_z = ng.nodes.new("ShaderNodeMath")
    grille_z.operation = "ADD"
    ng.links.new(gin.outputs["Ground Clearance"], grille_z.inputs[0])
    grille_z.inputs[1].default_value = 0.09

    grille_pos = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(half_len.outputs["Value"], grille_pos.inputs["X"])
    ng.links.new(grille_z.outputs["Value"], grille_pos.inputs["Z"])

    grille_xf = ng.nodes.new("GeometryNodeTransform")
    ng.links.new(grille_cube.outputs["Mesh"], grille_xf.inputs["Geometry"])
    ng.links.new(grille_pos.outputs["Vector"], grille_xf.inputs["Translation"])

    grille_mat = ng.nodes.new("GeometryNodeSetMaterial")
    grille_mat.inputs["Material"].default_value = mats["trim"]
    ng.links.new(grille_xf.outputs["Geometry"], grille_mat.inputs["Geometry"])

    # --------------------------------------------------------------------------
    # E. FOUR KINEMATIC WHEEL ASSEMBLIES (FL, FR, RL, RR)
    # --------------------------------------------------------------------------
    wheel_grp = ng.nodes.new("GeometryNodeGroup")
    wheel_grp.node_tree = wheel_ng
    ng.links.new(gin.outputs["Wheel Radius"], wheel_grp.inputs["Radius"])
    ng.links.new(gin.outputs["Wheel Width"], wheel_grp.inputs["Width"])
    ng.links.new(gin.outputs["Rim Spokes"], wheel_grp.inputs["Spokes"])

    half_track = ng.nodes.new("ShaderNodeMath")
    half_track.operation = "MULTIPLY"
    half_track.inputs[1].default_value = 0.46
    ng.links.new(gin.outputs["Vehicle Width"], half_track.inputs[0])

    neg_half_track = ng.nodes.new("ShaderNodeMath")
    neg_half_track.operation = "MULTIPLY"
    neg_half_track.inputs[1].default_value = -0.46
    ng.links.new(gin.outputs["Vehicle Width"], neg_half_track.inputs[0])

    front_rot = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(gin.outputs["Wheel Spin"], front_rot.inputs["Y"])
    ng.links.new(gin.outputs["Steering Angle"], front_rot.inputs["Z"])

    rear_rot = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(gin.outputs["Wheel Spin"], rear_rot.inputs["Y"])

    wheels_join = ng.nodes.new("GeometryNodeJoinGeometry")
    wheel_specs = [
        (half_wb, half_track, front_rot),       # Front Left
        (half_wb, neg_half_track, front_rot),   # Front Right
        (neg_half_wb, half_track, rear_rot),    # Rear Left
        (neg_half_wb, neg_half_track, rear_rot) # Rear Right
    ]
    for x_sock, y_sock, rot_node in wheel_specs:
        w_pos = ng.nodes.new("ShaderNodeCombineXYZ")
        ng.links.new(x_sock.outputs["Value"], w_pos.inputs["X"])
        ng.links.new(y_sock.outputs["Value"], w_pos.inputs["Y"])
        ng.links.new(gin.outputs["Wheel Radius"], w_pos.inputs["Z"])

        w_xf = ng.nodes.new("GeometryNodeTransform")
        ng.links.new(wheel_grp.outputs["Geometry"], w_xf.inputs["Geometry"])
        ng.links.new(w_pos.outputs["Vector"], w_xf.inputs["Translation"])
        ng.links.new(rot_node.outputs["Vector"], w_xf.inputs["Rotation"])
        ng.links.new(w_xf.outputs["Geometry"], wheels_join.inputs["Geometry"])

    # --------------------------------------------------------------------------
    # F. FINAL MASTER JOIN
    # --------------------------------------------------------------------------
    master_join = ng.nodes.new("GeometryNodeJoinGeometry")
    ng.links.new(body_paint_mat.outputs["Geometry"], master_join.inputs["Geometry"])
    ng.links.new(cabin_glass_mat.outputs["Geometry"], master_join.inputs["Geometry"])
    ng.links.new(spoiler_switch.outputs["Output"], master_join.inputs["Geometry"])
    ng.links.new(grille_mat.outputs["Geometry"], master_join.inputs["Geometry"])
    ng.links.new(headlight_mat.outputs["Geometry"], master_join.inputs["Geometry"])
    ng.links.new(taillight_mat.outputs["Geometry"], master_join.inputs["Geometry"])
    ng.links.new(wheels_join.outputs["Geometry"], master_join.inputs["Geometry"])

    ng.links.new(master_join.outputs["Geometry"], gout.inputs["Geometry"])
    return ng


# ==============================================================================
# 3. SOCKET HELPER, PRESETS & KINEMATIC ANIMATION RIG
# ==============================================================================
PRESETS = {
    "sedan": {
        "Vehicle Length": 4.82, "Vehicle Width": 1.88, "Body Height": 1.44,
        "Wheelbase": 2.88, "Cabin Ratio": 0.56, "Roof Taper": 0.22,
        "Ground Clearance": 0.15, "Wheel Radius": 0.34, "Wheel Width": 0.24,
        "Rim Spokes": 7, "Spoiler Height": 0.0
    },
    "sports": {
        "Vehicle Length": 4.48, "Vehicle Width": 1.94, "Body Height": 1.26,
        "Wheelbase": 2.68, "Cabin Ratio": 0.46, "Roof Taper": 0.26,
        "Ground Clearance": 0.11, "Wheel Radius": 0.35, "Wheel Width": 0.28,
        "Rim Spokes": 10, "Spoiler Height": 0.14
    },
    "suv": {
        "Vehicle Length": 4.75, "Vehicle Width": 1.96, "Body Height": 1.72,
        "Wheelbase": 2.82, "Cabin Ratio": 0.68, "Roof Taper": 0.16,
        "Ground Clearance": 0.24, "Wheel Radius": 0.39, "Wheel Width": 0.27,
        "Rim Spokes": 6, "Spoiler Height": 0.0
    },
    "compact": {
        "Vehicle Length": 4.05, "Vehicle Width": 1.78, "Body Height": 1.46,
        "Wheelbase": 2.54, "Cabin Ratio": 0.65, "Roof Taper": 0.18,
        "Ground Clearance": 0.14, "Wheel Radius": 0.31, "Wheel Width": 0.21,
        "Rim Spokes": 5, "Spoiler Height": 0.0
    },
    "supercar": {
        "Vehicle Length": 4.56, "Vehicle Width": 2.02, "Body Height": 1.16,
        "Wheelbase": 2.70, "Cabin Ratio": 0.44, "Roof Taper": 0.30,
        "Ground Clearance": 0.09, "Wheel Radius": 0.36, "Wheel Width": 0.30,
        "Rim Spokes": 12, "Spoiler Height": 0.20
    }
}


def set_gn_input(mod, socket_name, value):
    if mod is None or mod.node_group is None:
        raise ValueError("Modifier or Geometry Node group is missing.")
    for item in mod.node_group.interface.items_tree:
        if item.item_type == "SOCKET" and item.in_out == "INPUT" and item.name == socket_name:
            mod[item.identifier] = value
            return item.identifier
    raise KeyError(f"Socket '{socket_name}' not found on {mod.node_group.name}")


def get_gn_socket_id(mod, socket_name):
    if mod is None or mod.node_group is None:
        raise ValueError("Modifier or Geometry Node group is missing.")
    for item in mod.node_group.interface.items_tree:
        if item.item_type == "SOCKET" and item.in_out == "INPUT" and item.name == socket_name:
            return item.identifier
    raise KeyError(f"Socket '{socket_name}' not found on {mod.node_group.name}")


def create_procedural_car(
    name="Procedural_Car",
    archetype="sedan",
    paint_color=(0.06, 0.14, 0.38, 1.0),
    animate_drive=False,
    drive_distance=30.0,
    frame_start=1,
    frame_end=120
):
    if frame_end <= frame_start:
        raise ValueError(f"frame_end ({frame_end}) must be greater than frame_start ({frame_start}).")

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = build_materials(paint_color=paint_color)
    ng = build_procedural_car_node_group(mats)

    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    mesh_name = f"{name}_Mesh"
    if mesh_name in bpy.data.meshes:
        bpy.data.meshes.remove(bpy.data.meshes[mesh_name], do_unlink=True)

    mesh = bpy.data.meshes.new(mesh_name)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)

    mod = obj.modifiers.new(name="ProceduralCar", type="NODES")
    mod.node_group = ng

    key = archetype.lower()
    if key not in PRESETS:
        raise ValueError(f"Unknown archetype '{archetype}'. Valid choices: {list(PRESETS.keys())}")
    params = PRESETS[key]
    for k, v in params.items():
        set_gn_input(mod, k, v)

    # Kinematic Wheel Spin Driver & Forward Motion Keyframes
    if animate_drive:
        scene.frame_start = frame_start
        scene.frame_end = frame_end

        obj.location = (0.0, 0.0, 0.0)
        obj.keyframe_insert(data_path="location", index=0, frame=frame_start)
        obj.location.x = drive_distance
        obj.keyframe_insert(data_path="location", index=0, frame=frame_end)

        spin_id = get_gn_socket_id(mod, "Wheel Spin")
        rad_id = get_gn_socket_id(mod, "Wheel Radius")
        fcurve = mod.driver_add(f'["{spin_id}"]')
        drv = fcurve.driver
        drv.type = "SCRIPTED"

        var_x = drv.variables.new()
        var_x.name = "dist"
        var_x.type = "TRANSFORMS"
        var_x.targets[0].id = obj
        var_x.targets[0].transform_type = "LOC_X"
        var_x.targets[0].transform_space = "WORLD_SPACE"

        var_r = drv.variables.new()
        var_r.name = "rad"
        var_r.type = "SINGLE_PROP"
        var_r.targets[0].id = obj
        var_r.targets[0].data_path = f'modifiers["ProceduralCar"]["{rad_id}"]'

        drv.expression = "dist / max(rad, 0.05)"

    obj.update_tag()
    bpy.context.view_layer.update()
    return obj


def clear_scene_data_blocks():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh, do_unlink=True)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat, do_unlink=True)
    for ng in list(bpy.data.node_groups):
        if ng.users == 0:
            bpy.data.node_groups.remove(ng, do_unlink=True)


# ==============================================================================
# 4. CLI / STANDALONE ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Generate Procedural Car in Blender 5.2.3")
    parser.add_argument("--archetype", default="sports", choices=list(PRESETS.keys()))
    parser.add_argument("--color", default="0.72,0.04,0.06", help="RGB floats 0..1")
    parser.add_argument("--animate", action="store_true", help="Animate forward drive + wheel spin")
    parser.add_argument("--distance", type=float, default=35.0)
    parser.add_argument("--frames", type=int, default=120)
    args = parser.parse_args(argv)

    # Headless-safe scene reset via bpy.data (avoids UI context dependency in bpy.ops)
    clear_scene_data_blocks()

    rgb_parts = [c.strip() for c in args.color.split(",") if c.strip()]
    if len(rgb_parts) != 3:
        raise ValueError(f"--color must contain exactly 3 comma-separated floats, got: '{args.color}'")
    rgb = [max(0.0, min(1.0, float(c))) for c in rgb_parts]
    rgba = (rgb[0], rgb[1], rgb[2], 1.0)

    car = create_procedural_car(
        name="Hero_Procedural_Car",
        archetype=args.archetype,
        paint_color=rgba,
        animate_drive=args.animate,
        drive_distance=args.distance,
        frame_start=1,
        frame_end=args.frames
    )
    print(f"Successfully generated {car.name} ({args.archetype}) in Blender {bpy.app.version_string}")