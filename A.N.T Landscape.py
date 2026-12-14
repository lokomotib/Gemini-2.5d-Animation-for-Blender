import bpy
import bmesh
import math
import random
import json
import sys
import os
from mathutils import Vector, noise

# ==============================================================================
# BLENDER 5.2.3 LTS STANDALONE A.N.T. LANDSCAPE REPLICATOR
# ==============================================================================
# Usage (GUI): Open in Blender Text Editor and click Run Script.
# Usage (CLI): blender -b -P generate_ant_landscape.py -- config.json
# ==============================================================================

DEFAULT_CONFIG = {
    "name": "ANT_Terrain",
    "subdivisions_x": 256,
    "subdivisions_y": 256,
    "mesh_size_x": 10.0,
    "mesh_size_y": 10.0,
    "random_seed": 42,
    "noise_type": "ridged_multifractal",  # fbm, multifractal, ridged_multifractal, hybrid_multifractal, hetero_terrain, voronoi_f1, voronoi_f2_f1, voronoi_crackle, marble, clouds, dunes, canyon
    "basis": "PERLIN_ORIGINAL",           # BLENDER, PERLIN_ORIGINAL, PERLIN_NEW, VORONOI_F1, VORONOI_F2, VORONOI_F3, VORONOI_F4, VORONOI_F2_F1, VORONOI_CRACKLE, CELLNOISE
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
    "height_invert": False,
    "falloff_type": "radial_cosine",      # none, radial_cosine, radial_linear, box, x_edge, y_edge
    "falloff_radius": 0.9,
    "strata_type": "none",                # none, sharp, smooth, terrace
    "strata_steps": 6.0,
    "strata_strength": 0.35,
    "erosion_iterations": 25,
    "rain_amount": 0.02,
    "sediment_capacity": 0.05,
    "deposition_rate": 0.15,
    "evaporation_rate": 0.05,
    "talus_angle": 0.035,
    "thermal_rate": 0.25,
    "water_plane": True,
    "water_level": 0.18,
    "create_material": True,
    "setup_scene_lighting": True,
    "setup_flythrough_camera": True,
    "resolution_x": 1920,
    "resolution_y": 1080,
    "fps": 60,
    "duration_seconds": 6,
    "render_output_path": ""              # Leave empty to skip auto-render
}

VALID_NOISE_TYPES = {
    "fbm", "multifractal", "ridged_multifractal", "hybrid_multifractal",
    "hetero_terrain", "voronoi_f1", "voronoi_f2_f1", "voronoi_crackle",
    "marble", "clouds", "dunes", "canyon"
}

VALID_BASIS_TYPES = {
    "BLENDER", "PERLIN_ORIGINAL", "PERLIN_NEW",
    "VORONOI_F1", "VORONOI_F2", "VORONOI_F3", "VORONOI_F4",
    "VORONOI_F2_F1", "VORONOI_CRACKLE", "CELLNOISE"
}

VALID_FALLOFF_TYPES = {
    "none", "radial_cosine", "radial_linear", "box", "x_edge", "y_edge"
}

VALID_STRATA_TYPES = {"none", "sharp", "smooth", "terrace"}


# ------------------------------------------------------------------------------
# 0. CONFIGURATION VALIDATION
# ------------------------------------------------------------------------------
def validate_config(cfg: dict) -> dict:
    """Validates configuration parameters against Blender 5.2.3 constraints."""
    if cfg["noise_type"] not in VALID_NOISE_TYPES:
        raise ValueError(
            f"Unsupported noise_type '{cfg['noise_type']}'. "
            f"Expected one of: {sorted(VALID_NOISE_TYPES)}"
        )
    if cfg["basis"] not in VALID_BASIS_TYPES:
        raise ValueError(
            f"Unsupported basis '{cfg['basis']}'. "
            f"Expected one of: {sorted(VALID_BASIS_TYPES)}"
        )
    if cfg["falloff_type"] not in VALID_FALLOFF_TYPES:
        raise ValueError(
            f"Unsupported falloff_type '{cfg['falloff_type']}'. "
            f"Expected one of: {sorted(VALID_FALLOFF_TYPES)}"
        )
    if cfg["strata_type"] not in VALID_STRATA_TYPES:
        raise ValueError(
            f"Unsupported strata_type '{cfg['strata_type']}'. "
            f"Expected one of: {sorted(VALID_STRATA_TYPES)}"
        )
    if int(cfg["subdivisions_x"]) < 4 or int(cfg["subdivisions_y"]) < 4:
        raise ValueError("subdivisions_x and subdivisions_y must be >= 4.")
    if float(cfg["mesh_size_x"]) <= 0.0 or float(cfg["mesh_size_y"]) <= 0.0:
        raise ValueError("mesh_size_x and mesh_size_y must be > 0.0.")
    if int(cfg["fps"]) < 1 or float(cfg["duration_seconds"]) <= 0.0:
        raise ValueError("fps must be >= 1 and duration_seconds must be > 0.0.")
    if int(cfg["resolution_x"]) < 16 or int(cfg["resolution_y"]) < 16:
        raise ValueError("resolution_x and resolution_y must be >= 16.")
    return cfg


# ------------------------------------------------------------------------------
# 1. NOISE & HEIGHT EVALUATION ENGINE
# ------------------------------------------------------------------------------
def evaluate_noise(pos: Vector, cfg: dict) -> float:
    ntype = cfg["noise_type"]
    basis = cfg["basis"]
    depth = max(1, int(cfg["noise_depth"]))
    dim = float(cfg["dimension"])
    lac = float(cfg["lacunarity"])
    off = float(cfg["offset"])
    gain = float(cfg["gain"])

    if ntype == "fbm":
        return noise.fractal(pos, dim, lac, depth, noise_basis=basis)
    elif ntype == "multifractal":
        return noise.multi_fractal(pos, dim, lac, depth, noise_basis=basis)
    elif ntype == "ridged_multifractal":
        return noise.ridged_multi_fractal(pos, dim, lac, depth, off, gain, noise_basis=basis)
    elif ntype == "hybrid_multifractal":
        return noise.hybrid_multi_fractal(pos, dim, lac, depth, off, gain, noise_basis=basis)
    elif ntype == "hetero_terrain":
        return noise.hetero_terrain(pos, dim, lac, depth, off, noise_basis=basis)
    elif ntype == "voronoi_f1":
        dists, _ = noise.voronoi(pos, distance_metric='DISTANCE')
        return dists[0]
    elif ntype == "voronoi_f2_f1":
        dists, _ = noise.voronoi(pos, distance_metric='DISTANCE')
        return dists[1] - dists[0]
    elif ntype == "voronoi_crackle":
        dists, _ = noise.voronoi(pos, distance_metric='DISTANCE')
        return min(1.0, (dists[1] - dists[0]) * 4.0)
    elif ntype == "marble":
        turb = noise.turbulence(pos, depth, False, noise_basis=basis)
        return math.sin(pos.x * 2.0 + turb * float(cfg["turbulence"])) * 0.5 + 0.5
    elif ntype == "clouds":
        return noise.turbulence(pos, depth, False, noise_basis=basis)
    elif ntype == "dunes":
        warp = Vector((
            noise.noise(pos * 0.5, noise_basis=basis),
            noise.noise(pos * 0.5 + Vector((5.2, 1.3, 0.0)), noise_basis=basis),
            0.0
        )) * float(cfg["distortion"])
        p = pos + warp
        wave = abs(math.sin(p.x * 2.5 + math.cos(p.y * 1.2) * 0.6))
        detail = noise.fractal(p * 2.0, dim, lac, 3, noise_basis=basis) * 0.15
        return (1.0 - wave) ** 1.6 + detail
    elif ntype == "canyon":
        base = noise.ridged_multi_fractal(pos * 0.6, dim, lac, depth, off, gain, noise_basis=basis)
        carve = abs(noise.fractal(pos * 0.4, dim, lac, 4, noise_basis=basis))
        mesa = 1.0 - math.exp(-carve * 5.0)
        return base * 0.35 + mesa * 0.85
    else:
        return noise.fractal(pos, dim, lac, depth, noise_basis=basis)


# ------------------------------------------------------------------------------
# 2. FALLOFF ENVELOPE FUNCTIONS
# ------------------------------------------------------------------------------
def evaluate_falloff(nx: float, ny: float, cfg: dict) -> float:
    """nx, ny are normalized coordinates in [-1.0, 1.0]."""
    ftype = cfg["falloff_type"]
    rad = max(0.001, float(cfg["falloff_radius"]))

    if ftype == "none":
        return 1.0
    elif ftype == "radial_cosine":
        r = math.sqrt(nx * nx + ny * ny) / rad
        if r >= 1.0:
            return 0.0
        return 0.5 * (1.0 + math.cos(math.pi * r))
    elif ftype == "radial_linear":
        r = math.sqrt(nx * nx + ny * ny) / rad
        return max(0.0, 1.0 - r)
    elif ftype == "box":
        d = max(abs(nx), abs(ny)) / rad
        if d >= 1.0:
            return 0.0
        return 0.5 * (1.0 + math.cos(math.pi * d))
    elif ftype == "x_edge":
        d = abs(nx) / rad
        return 0.0 if d >= 1.0 else 0.5 * (1.0 + math.cos(math.pi * d))
    elif ftype == "y_edge":
        d = abs(ny) / rad
        return 0.0 if d >= 1.0 else 0.5 * (1.0 + math.cos(math.pi * d))
    return 1.0


# ------------------------------------------------------------------------------
# 3. STRATA / TERRACING MODULATION
# ------------------------------------------------------------------------------
def apply_strata(z: float, cfg: dict) -> float:
    stype = cfg["strata_type"]
    if stype == "none":
        return z

    steps = max(1.0, float(cfg["strata_steps"]))
    strength = max(0.0, min(1.0, float(cfg["strata_strength"])))
    scaled = z * steps
    base_step = math.floor(scaled)
    frac = scaled - base_step

    if stype == "sharp":
        tiered = base_step / steps
    elif stype == "smooth":
        smooth_frac = frac * frac * (3.0 - 2.0 * frac)
        tiered = (base_step + smooth_frac) / steps
    elif stype == "terrace":
        steep = math.pow(frac, 3.0)
        tiered = (base_step + steep) / steps
    else:
        tiered = z

    return z * (1.0 - strength) + tiered * strength


# ------------------------------------------------------------------------------
# 4. GRID-BASED HYDRAULIC & THERMAL EROSION SOLVER
# ------------------------------------------------------------------------------
def run_erosion(height_grid: list, nx: int, ny: int, cfg: dict) -> list:
    """
    Simulates hydraulic rainfall/sediment transport and thermal talus collapse
    across a 2D height grid. Returns a signed net erosion/deposition map.
    """
    iterations = int(cfg["erosion_iterations"])
    erosion_map = [[0.0] * nx for _ in range(ny)]
    if iterations <= 0:
        return erosion_map

    water = [[0.0] * nx for _ in range(ny)]
    sediment = [[0.0] * nx for _ in range(ny)]

    rain = float(cfg["rain_amount"])
    capacity_factor = float(cfg["sediment_capacity"])
    deposition = float(cfg["deposition_rate"])
    evaporation = float(cfg["evaporation_rate"])
    talus = float(cfg["talus_angle"])
    thermal_rate = float(cfg["thermal_rate"])

    neighbors = ((-1, 0), (1, 0), (0, -1), (0, 1))

    for _ in range(iterations):
        # Step A: Add Rainfall
        for y in range(ny):
            w_row = water[y]
            for x in range(nx):
                w_row[x] += rain

        # Step B: Hydraulic Flow & Sediment Transport
        for y in range(1, ny - 1):
            h_row = height_grid[y]
            w_row = water[y]
            s_row = sediment[y]
            e_row = erosion_map[y]
            for x in range(1, nx - 1):
                h_curr = h_row[x] + w_row[x]
                lowest_diff = 0.0
                target_x = -1
                target_y = -1

                for dx, dy in neighbors:
                    nx_i = x + dx
                    ny_i = y + dy
                    diff = h_curr - (height_grid[ny_i][nx_i] + water[ny_i][nx_i])
                    if diff > lowest_diff:
                        lowest_diff = diff
                        target_x = nx_i
                        target_y = ny_i

                if target_x != -1 and w_row[x] > 0.0:
                    flow = min(w_row[x], lowest_diff * 0.5)
                    w_row[x] -= flow
                    water[target_y][target_x] += flow

                    capacity = flow * lowest_diff * capacity_factor
                    sed = s_row[x]
                    if sed > capacity:
                        deposit = (sed - capacity) * deposition
                        h_row[x] += deposit
                        sed -= deposit
                        e_row[x] -= deposit
                    else:
                        erode = min((capacity - sed) * deposition, lowest_diff * 0.25)
                        h_row[x] -= erode
                        sed += erode
                        e_row[x] += erode

                    transferred = sed * 0.5
                    sediment[target_y][target_x] += transferred
                    s_row[x] = sed - transferred

        # Step C: Thermal Weathering (Talus Angle Relaxation)
        for y in range(1, ny - 1):
            h_row = height_grid[y]
            e_row = erosion_map[y]
            for x in range(1, nx - 1):
                h_c = h_row[x]
                for dx, dy in neighbors:
                    nx_i = x + dx
                    ny_i = y + dy
                    diff = h_c - height_grid[ny_i][nx_i]
                    if diff > talus:
                        move = (diff - talus) * thermal_rate * 0.25
                        h_row[x] -= move
                        height_grid[ny_i][nx_i] += move
                        e_row[x] += move * 0.5
                        h_c = h_row[x]

        # Step D: Evaporation
        evap_keep = 1.0 - evaporation
        for y in range(ny):
            w_row = water[y]
            for x in range(nx):
                w_row[x] *= evap_keep

    return erosion_map


# ------------------------------------------------------------------------------
# 5. MESH CONSTRUCTION, VERTEX GROUPS & WATER PLANE
# ------------------------------------------------------------------------------
def build_landscape_mesh(cfg: dict):
    nx = max(4, int(cfg["subdivisions_x"]))
    ny = max(4, int(cfg["subdivisions_y"]))
    sx = float(cfg["mesh_size_x"])
    sy = float(cfg["mesh_size_y"])

    rng = random.Random(int(cfg["random_seed"]))
    seed_offset = Vector((
        rng.uniform(-1000.0, 1000.0),
        rng.uniform(-1000.0, 1000.0),
        rng.uniform(-1000.0, 1000.0)
    ))

    # Generate Height Grid
    height_grid = [[0.0] * nx for _ in range(ny)]
    nsize = max(0.001, float(cfg["noise_size"]))
    inv_nsize = 1.0 / nsize
    height_scale = float(cfg["height"])
    height_off = float(cfg["height_offset"])
    invert_h = bool(cfg["height_invert"])

    for y in range(ny):
        v_norm = (y / (ny - 1)) * 2.0 - 1.0
        py_scaled = (v_norm * (sy * 0.5)) * inv_nsize + seed_offset.y
        row = height_grid[y]
        for x in range(nx):
            u_norm = (x / (nx - 1)) * 2.0 - 1.0
            px_scaled = (u_norm * (sx * 0.5)) * inv_nsize + seed_offset.x

            sample_pos = Vector((px_scaled, py_scaled, seed_offset.z))
            val = evaluate_noise(sample_pos, cfg)
            if invert_h:
                val = 1.0 - val

            falloff = evaluate_falloff(u_norm, v_norm, cfg)
            z = (val * falloff) * height_scale + height_off
            row[x] = apply_strata(z, cfg)

    # Apply Hydraulic & Thermal Erosion
    erosion_map = run_erosion(height_grid, nx, ny, cfg)

    # Create BMesh
    bm = bmesh.new()
    vert_grid = [[None] * nx for _ in range(ny)]

    for y in range(ny):
        py = ((y / (ny - 1)) - 0.5) * sy
        row_z = height_grid[y]
        v_row = vert_grid[y]
        for x in range(nx):
            px = ((x / (nx - 1)) - 0.5) * sx
            v_row[x] = bm.verts.new((px, py, row_z[x]))

    bm.verts.ensure_lookup_table()
    bm.verts.index_update()

    for y in range(ny - 1):
        v_curr = vert_grid[y]
        v_next = vert_grid[y + 1]
        for x in range(nx - 1):
            face = bm.faces.new((v_curr[x], v_curr[x + 1], v_next[x + 1], v_next[x]))
            face.smooth = True

    bm.normal_update()

    mesh_data = bpy.data.meshes.new(cfg["name"] + "_Mesh")
    bm.to_mesh(mesh_data)

    # Link Terrain Object to Active Scene Collection
    terrain_obj = bpy.data.objects.new(cfg["name"], mesh_data)
    bpy.context.scene.collection.objects.link(terrain_obj)

    # Populate Vertex Groups (Slope, Elevation, Erosion)
    vg_slope = terrain_obj.vertex_groups.new(name="Slope")
    vg_height = terrain_obj.vertex_groups.new(name="Elevation")
    vg_erosion = terrain_obj.vertex_groups.new(name="Erosion")

    z_vals = [v.co.z for v in bm.verts]
    z_min, z_max = min(z_vals), max(z_vals)
    z_span = max(0.0001, z_max - z_min)

    e_max = max(
        0.0001,
        max(abs(erosion_map[y][x]) for y in range(ny) for x in range(nx))
    )

    # Store Erosion Mask as Color Attribute for Blender 5.2 ShaderNodeAttribute
    color_attr = mesh_data.color_attributes.new(
        name="ErosionMask", type='FLOAT_COLOR', domain='POINT'
    )

    for y in range(ny):
        v_row = vert_grid[y]
        e_row = erosion_map[y]
        base_idx = y * nx
        for x in range(nx):
            v = v_row[x]
            idx = v.index
            slope_w = 1.0 - max(0.0, min(1.0, v.normal.z))
            elev_w = (v.co.z - z_min) / z_span
            eros_w = max(0.0, min(1.0, (e_row[x] / e_max) * 0.5 + 0.5))

            vg_slope.add([idx], slope_w, 'REPLACE')
            vg_height.add([idx], elev_w, 'REPLACE')
            vg_erosion.add([idx], eros_w, 'REPLACE')
            color_attr.data[base_idx + x].color = (eros_w, eros_w, eros_w, 1.0)

    bm.free()

    # Optional Water Plane (Matches terrain X/Y footprint)
    if cfg["water_plane"]:
        water_mesh = bpy.data.meshes.new(cfg["name"] + "_WaterMesh")
        w_bm = bmesh.new()
        half_x = sx * 0.5
        half_y = sy * 0.5
        wv1 = w_bm.verts.new((-half_x, -half_y, 0.0))
        wv2 = w_bm.verts.new((half_x, -half_y, 0.0))
        wv3 = w_bm.verts.new((half_x, half_y, 0.0))
        wv4 = w_bm.verts.new((-half_x, half_y, 0.0))
        w_face = w_bm.faces.new((wv1, wv2, wv3, wv4))
        w_face.smooth = True
        w_bm.normal_update()
        w_bm.to_mesh(water_mesh)
        w_bm.free()

        water_obj = bpy.data.objects.new(cfg["name"] + "_Water", water_mesh)
        water_obj.location.z = float(cfg["water_level"])
        bpy.context.scene.collection.objects.link(water_obj)

        if cfg["create_material"]:
            water_obj.data.materials.append(create_water_material())

    return terrain_obj, z_max


# ------------------------------------------------------------------------------
# 6. PROCEDURAL BLENDER 5.2.3 SHADERS (SLOPE, ALTITUDE & EROSION)
# ------------------------------------------------------------------------------
def create_terrain_material(cfg: dict):
    mat = bpy.data.materials.new(name="ANT_Procedural_Terrain")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (950, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (650, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Geometry Normal Z for Slope Mask
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-650, 220)

    sep_xyz = nodes.new("ShaderNodeSeparateXYZ")
    sep_xyz.location = (-430, 220)
    links.new(geom.outputs["Normal"], sep_xyz.inputs["Vector"])

    # Slope Ramp (Grass/Soil on flat, Rock on steep)
    slope_ramp = nodes.new("ShaderNodeValToRGB")
    slope_ramp.location = (-180, 270)
    slope_ramp.color_ramp.elements[0].position = 0.62
    slope_ramp.color_ramp.elements[0].color = (0.14, 0.13, 0.12, 1.0)  # Cliff Rock
    slope_ramp.color_ramp.elements[1].position = 0.82
    slope_ramp.color_ramp.elements[1].color = (0.09, 0.18, 0.06, 1.0)  # Alpine Grass
    links.new(sep_xyz.outputs["Z"], slope_ramp.inputs["Fac"])

    # ErosionMask Color Attribute Blending (Erosion Channels vs. Deposition)
    erosion_attr = nodes.new("ShaderNodeAttribute")
    erosion_attr.location = (-430, 480)
    erosion_attr.attribute_name = "ErosionMask"

    erosion_ramp = nodes.new("ShaderNodeValToRGB")
    erosion_ramp.location = (-180, 480)
    erosion_ramp.color_ramp.elements[0].position = 0.35
    erosion_ramp.color_ramp.elements[0].color = (0.19, 0.16, 0.12, 1.0)  # Alluvial Silt
    erosion_ramp.color_ramp.elements[1].position = 0.68
    erosion_ramp.color_ramp.elements[1].color = (0.11, 0.10, 0.09, 1.0)  # Scoured Gully
    links.new(erosion_attr.outputs["Fac"], erosion_ramp.inputs["Fac"])

    # Blend Slope Base with Erosion Detail (ShaderNodeMix RGBA: 0=Factor, 6=A, 7=B, Out 2=Result)
    mix_erosion = nodes.new("ShaderNodeMix")
    mix_erosion.data_type = 'RGBA'
    mix_erosion.location = (100, 280)
    mix_erosion.inputs[0].default_value = 0.35
    links.new(slope_ramp.outputs["Color"], mix_erosion.inputs[6])
    links.new(erosion_ramp.outputs["Color"], mix_erosion.inputs[7])

    # Elevation Z for Snow Peaks
    sep_pos = nodes.new("ShaderNodeSeparateXYZ")
    sep_pos.location = (-430, -40)
    links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])

    h_val = float(cfg["height"])
    h_off = float(cfg["height_offset"])
    snow_ramp = nodes.new("ShaderNodeValToRGB")
    snow_ramp.location = (-180, -40)
    snow_ramp.color_ramp.elements[0].position = h_off + h_val * 0.55
    snow_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    snow_ramp.color_ramp.elements[1].position = h_off + h_val * 0.78
    snow_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(sep_pos.outputs["Z"], snow_ramp.inputs["Fac"])

    # Mix Eroded Terrain + Snow Peaks
    mix_snow = nodes.new("ShaderNodeMix")
    mix_snow.data_type = 'RGBA'
    mix_snow.location = (350, 120)
    mix_snow.inputs[7].default_value = (0.88, 0.91, 0.95, 1.0)  # Snow Color (B)
    links.new(snow_ramp.outputs["Color"], mix_snow.inputs[0])
    links.new(mix_erosion.outputs[2], mix_snow.inputs[6])
    links.new(mix_snow.outputs[2], bsdf.inputs["Base Color"])

    # Micro Bump Detail
    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-650, -300)

    noise_tex = nodes.new("ShaderNodeTexNoise")
    noise_tex.location = (-380, -300)
    noise_tex.inputs["Scale"].default_value = 35.0
    noise_tex.inputs["Detail"].default_value = 8.0
    links.new(tex_coord.outputs["Object"], noise_tex.inputs["Vector"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (350, -240)
    bump.inputs["Strength"].default_value = 0.25
    links.new(noise_tex.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_water_material():
    mat = bpy.data.materials.new(name="ANT_Procedural_Water")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (500, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (200, 0)
    bsdf.inputs["Base Color"].default_value = (0.02, 0.08, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    bsdf.inputs["IOR"].default_value = 1.333
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.85
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-500, -150)

    noise_tex = nodes.new("ShaderNodeTexNoise")
    noise_tex.location = (-250, -150)
    noise_tex.inputs["Scale"].default_value = 40.0
    noise_tex.inputs["Detail"].default_value = 4.0
    links.new(tex_coord.outputs["Object"], noise_tex.inputs["Vector"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (-20, -150)
    bump.inputs["Strength"].default_value = 0.04
    links.new(noise_tex.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


# ------------------------------------------------------------------------------
# 7. SCENE LIGHTING & CAMERA FLYTHROUGH (VIDEO PIPELINE)
# ------------------------------------------------------------------------------
def setup_scene_and_camera(cfg: dict, terrain_z_max: float):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = int(cfg["resolution_x"])
    scene.render.resolution_y = int(cfg["resolution_y"])
    scene.render.resolution_percentage = 100
    scene.render.fps = int(cfg["fps"])

    # Physical Sky Lighting (Blender 5.x ShaderNodeTexSky compatibility)
    if cfg["setup_scene_lighting"]:
        world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
        scene.world = world
        world.use_nodes = True
        wnodes = world.node_tree.nodes
        wlinks = world.node_tree.links
        wnodes.clear()

        w_out = wnodes.new("ShaderNodeOutputWorld")
        w_out.location = (300, 0)
        bg = wnodes.new("ShaderNodeBackground")
        bg.location = (80, 0)
        bg.inputs["Strength"].default_value = 0.6
        sky = wnodes.new("ShaderNodeTexSky")
        sky.location = (-180, 0)

        # Blender 5.0+ renamed 'NISHITA' to 'MULTIPLE_SCATTERING' / 'SINGLE_SCATTERING'
        sky_items = {item.identifier for item in sky.bl_rna.properties["sky_type"].enum_items}
        if "MULTIPLE_SCATTERING" in sky_items:
            sky.sky_type = 'MULTIPLE_SCATTERING'
        elif "SINGLE_SCATTERING" in sky_items:
            sky.sky_type = 'SINGLE_SCATTERING'
        elif "NISHITA" in sky_items:
            sky.sky_type = 'NISHITA'

        sky.sun_elevation = math.radians(18.0)
        sky.sun_rotation = math.radians(45.0)
        wlinks.new(sky.outputs["Color"], bg.inputs["Color"])
        wlinks.new(bg.outputs["Background"], w_out.inputs["Surface"])

    # Animated Camera Flythrough
    if cfg["setup_flythrough_camera"]:
        cam_data = bpy.data.cameras.new("ANT_Flythrough_Cam")
        cam_data.lens = 32.0
        cam_obj = bpy.data.objects.new("ANT_Flythrough_Cam", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj

        target = bpy.data.objects.new("ANT_Cam_Target", None)
        target.location = (0.0, 0.0, float(cfg["height_offset"]) + float(cfg["height"]) * 0.35)
        scene.collection.objects.link(target)

        track = cam_obj.constraints.new(type='TRACK_TO')
        track.target = target
        track.track_axis = 'TRACK_NEGATIVE_Z'
        track.up_axis = 'UP_Y'

        end_frame = max(2, int(round(cfg["fps"] * cfg["duration_seconds"])))
        scene.frame_start = 1
        scene.frame_end = end_frame

        sx = float(cfg["mesh_size_x"])
        sy = float(cfg["mesh_size_y"])
        # Guarantee clearance above actual terrain crest (terrain_z_max)
        formula_alt = float(cfg["height_offset"]) + float(cfg["height"]) * 1.15 + 1.0
        z_alt = max(formula_alt, terrain_z_max + 0.75)

        cam_obj.location = (-sx * 0.42, -sy * 0.42, z_alt)
        cam_obj.keyframe_insert(data_path="location", frame=1)

        cam_obj.location = (sx * 0.38, -sy * 0.25, max(z_alt * 0.85, terrain_z_max + 0.6))
        cam_obj.keyframe_insert(data_path="location", frame=end_frame)


# ------------------------------------------------------------------------------
# 8. MAIN EXECUTION ENTRYPOINT
# ------------------------------------------------------------------------------
def main():
    cfg = DEFAULT_CONFIG.copy()

    # Load JSON config if passed via CLI after '--'
    if "--" in sys.argv:
        idx = sys.argv.index("--")
        if len(sys.argv) > idx + 1:
            config_path = sys.argv[idx + 1]
            if not os.path.exists(config_path):
                raise FileNotFoundError(f"Configuration JSON not found: {config_path}")
            with open(config_path, "r", encoding="utf-8") as f:
                user_cfg = json.load(f)
                if not isinstance(user_cfg, dict):
                    raise ValueError("Configuration JSON root must be a JSON object.")
                cfg.update(user_cfg)

    validate_config(cfg)

    # Clear default scene objects cleanly without resetting user preferences
    bpy.ops.wm.read_factory_settings(use_empty=True)

    terrain, terrain_z_max = build_landscape_mesh(cfg)
    if cfg["create_material"]:
        terrain.data.materials.append(create_terrain_material(cfg))

    setup_scene_and_camera(cfg, terrain_z_max)

    if cfg["render_output_path"]:
        render = bpy.context.scene.render
        out_path = os.path.abspath(cfg["render_output_path"])
        out_dir = os.path.dirname(out_path)
        if out_dir and not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)

        render.filepath = out_path
        # Blender 5.0+ requires media_type = 'VIDEO' before setting file_format = 'FFMPEG'
        if hasattr(render.image_settings, "media_type"):
            render.image_settings.media_type = 'VIDEO'
        render.image_settings.file_format = 'FFMPEG'
        render.ffmpeg.format = 'MPEG4'
        render.ffmpeg.codec = 'H264'
        render.ffmpeg.constant_rate_factor = 'MEDIUM'
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()