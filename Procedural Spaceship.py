import bpy
import bmesh
import math
import random
import json
import os
import sys
import argparse
from mathutils import Vector, Matrix, Euler

bl_info = {
    "name": "Procedural Spaceship Generator (5.2.3 Edition)",
    "author": "Gemini Skill Replication Architecture",
    "version": (1, 0, 1),
    "blender": (5, 2, 3),
    "location": "View3D > Sidebar (N) > Procedural > Spaceship Generator",
    "description": "Procedural spaceship modeling, 4-stop procedural shaders, presets, and animation for Blender 5.2.3",
    "category": "Add Mesh",
}

# ==============================================================================
# BUILT-IN PRESETS (6 ARCHETYPES)
# ==============================================================================

PRESETS = {
    "Sleek Fighter": {
        "seed": 14, "length": 18.0, "width": 4.6, "height_ratio": 0.45,
        "sections": 10, "ring_segments": 12, "chunkiness": 0.14, "blunt_nose": False,
        "wing_span": 8.2, "wing_sweep": 0.36, "wing_tip_pods": True,
        "engines": 2, "engine_radius": 0.75, "engine_length": 2.8, "wing_engines": False,
        "cockpit": True, "hull_details": 10, "hull_stripes": True,
        "tail_fins": 2, "fin_size": 1.1, "turrets": 0, "antennas": 2, "window_lights": 0,
        "colors": [(0.0, (0.14, 0.17, 0.22, 1.0)), (0.35, (0.36, 0.42, 0.50, 1.0)),
                   (0.75, (0.68, 0.73, 0.80, 1.0)), (1.0, (0.88, 0.91, 0.95, 1.0))],
        "accent_color": (0.05, 0.45, 0.85, 1.0),
        "glow_color": (0.10, 0.75, 1.00, 1.0), "glow_strength": 14.0,
        "tex_type": "BRICK", "tex_scale": 6.0, "metallic": 0.88, "roughness": 0.28,
        "clearcoat": 0.45, "hard_bands": False, "layer_effect": "NONE",
        "obj_anim": "FLOAT", "mat_anim": "GLOW_PULSE"
    },
    "Heavy Cargo Hauler": {
        "seed": 88, "length": 34.0, "width": 11.5, "height_ratio": 0.85,
        "sections": 12, "ring_segments": 8, "chunkiness": 0.34, "blunt_nose": True,
        "wing_span": 5.5, "wing_sweep": 0.08, "wing_tip_pods": False,
        "engines": 4, "engine_radius": 1.35, "engine_length": 3.6, "wing_engines": True,
        "cockpit": True, "hull_details": 26, "hull_stripes": True,
        "tail_fins": 1, "fin_size": 0.8, "turrets": 1, "antennas": 4, "window_lights": 14,
        "colors": [(0.0, (0.22, 0.16, 0.11, 1.0)), (0.4, (0.55, 0.36, 0.14, 1.0)),
                   (0.75, (0.76, 0.52, 0.18, 1.0)), (1.0, (0.42, 0.40, 0.38, 1.0))],
        "accent_color": (0.82, 0.22, 0.08, 1.0),
        "glow_color": (1.00, 0.45, 0.08, 1.0), "glow_strength": 10.0,
        "tex_type": "BRICK", "tex_scale": 4.5, "metallic": 0.65, "roughness": 0.58,
        "clearcoat": 0.0, "hard_bands": False, "layer_effect": "DUST",
        "obj_anim": "FLOAT", "mat_anim": "NONE"
    },
    "Battle Cruiser": {
        "seed": 307, "length": 46.0, "width": 12.0, "height_ratio": 0.62,
        "sections": 14, "ring_segments": 10, "chunkiness": 0.26, "blunt_nose": False,
        "wing_span": 9.5, "wing_sweep": 0.24, "wing_tip_pods": True,
        "engines": 6, "engine_radius": 1.15, "engine_length": 4.2, "wing_engines": True,
        "cockpit": True, "hull_details": 32, "hull_stripes": True,
        "tail_fins": 2, "fin_size": 1.35, "turrets": 4, "antennas": 5, "window_lights": 22,
        "colors": [(0.0, (0.08, 0.09, 0.11, 1.0)), (0.35, (0.18, 0.20, 0.24, 1.0)),
                   (0.70, (0.34, 0.37, 0.42, 1.0)), (1.0, (0.52, 0.55, 0.60, 1.0))],
        "accent_color": (0.65, 0.06, 0.08, 1.0),
        "glow_color": (0.20, 0.60, 1.00, 1.0), "glow_strength": 16.0,
        "tex_type": "VORONOI", "tex_scale": 7.5, "metallic": 0.90, "roughness": 0.34,
        "clearcoat": 0.15, "hard_bands": False, "layer_effect": "NONE",
        "obj_anim": "ORBIT", "mat_anim": "GLOW_PULSE"
    },
    "Stealth Interceptor": {
        "seed": 502, "length": 21.0, "width": 8.4, "height_ratio": 0.30,
        "sections": 8, "ring_segments": 6, "chunkiness": 0.10, "blunt_nose": False,
        "wing_span": 10.5, "wing_sweep": 0.52, "wing_tip_pods": False,
        "engines": 2, "engine_radius": 0.65, "engine_length": 2.2, "wing_engines": False,
        "cockpit": True, "hull_details": 6, "hull_stripes": False,
        "tail_fins": 2, "fin_size": 0.95, "turrets": 0, "antennas": 0, "window_lights": 0,
        "colors": [(0.0, (0.02, 0.02, 0.03, 1.0)), (0.4, (0.05, 0.05, 0.07, 1.0)),
                   (0.8, (0.09, 0.10, 0.13, 1.0)), (1.0, (0.15, 0.16, 0.20, 1.0))],
        "accent_color": (0.25, 0.05, 0.45, 1.0),
        "glow_color": (0.55, 0.12, 1.00, 1.0), "glow_strength": 8.0,
        "tex_type": "VORONOI", "tex_scale": 9.0, "metallic": 0.45, "roughness": 0.68,
        "clearcoat": 0.0, "hard_bands": False, "layer_effect": "NONE",
        "obj_anim": "SPIN", "mat_anim": "NONE"
    },
    "Retro Rocket": {
        "seed": 1957, "length": 24.0, "width": 5.2, "height_ratio": 1.0,
        "sections": 12, "ring_segments": 24, "chunkiness": 0.08, "blunt_nose": False,
        "wing_span": 6.4, "wing_sweep": 0.30, "wing_tip_pods": True,
        "engines": 1, "engine_radius": 1.45, "engine_length": 3.2, "wing_engines": False,
        "cockpit": False, "hull_details": 8, "hull_stripes": True,
        "tail_fins": 3, "fin_size": 1.4, "turrets": 0, "antennas": 1, "window_lights": 6,
        "colors": [(0.0, (0.78, 0.08, 0.08, 1.0)), (0.33, (0.88, 0.89, 0.92, 1.0)),
                   (0.66, (0.78, 0.08, 0.08, 1.0)), (1.0, (0.92, 0.93, 0.95, 1.0))],
        "accent_color": (0.85, 0.10, 0.10, 1.0),
        "glow_color": (1.00, 0.55, 0.10, 1.0), "glow_strength": 18.0,
        "tex_type": "WAVE", "tex_scale": 3.0, "metallic": 0.95, "roughness": 0.16,
        "clearcoat": 0.80, "hard_bands": True, "layer_effect": "NONE",
        "obj_anim": "PULSE", "mat_anim": "GLOW_PULSE"
    },
    "Alien Bio-Ship": {
        "seed": 909, "length": 26.0, "width": 8.8, "height_ratio": 0.72,
        "sections": 14, "ring_segments": 16, "chunkiness": 0.28, "blunt_nose": False,
        "wing_span": 11.0, "wing_sweep": -0.22, "wing_tip_pods": True,
        "engines": 3, "engine_radius": 0.85, "engine_length": 2.4, "wing_engines": True,
        "cockpit": True, "hull_details": 14, "hull_stripes": True,
        "tail_fins": 1, "fin_size": 1.25, "turrets": 0, "antennas": 3, "window_lights": 10,
        "colors": [(0.0, (0.04, 0.16, 0.18, 1.0)), (0.35, (0.08, 0.42, 0.36, 1.0)),
                   (0.70, (0.28, 0.14, 0.46, 1.0)), (1.0, (0.18, 0.72, 0.55, 1.0))],
        "accent_color": (0.45, 0.12, 0.75, 1.0),
        "glow_color": (0.15, 1.00, 0.55, 1.0), "glow_strength": 15.0,
        "tex_type": "WAVE", "tex_scale": 5.5, "metallic": 0.35, "roughness": 0.24,
        "clearcoat": 0.90, "hard_bands": False, "layer_effect": "MOSS",
        "obj_anim": "FLOAT", "mat_anim": "COLOR_CYCLE"
    }
}

# ==============================================================================
# HELPER UTILITIES (BLENDER 5.2.3 SAFE)
# ==============================================================================

def _ensure_node_tree(datablock):
    """Safely ensures a material or world has an active node tree in Blender 5.2.3."""
    if hasattr(datablock, "use_nodes") and not datablock.use_nodes:
        datablock.use_nodes = True
    return datablock.node_tree


def _reset_principled_material(mat):
    """Guarantees a clean Principled BSDF -> Material Output node tree."""
    nt = _ensure_node_tree(mat)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return bsdf


def _get_mix_rgba_sockets(mix_node):
    """Resolves typed RGBA sockets on ShaderNodeMix without fragile index assumptions."""
    fac_in = next(s for s in mix_node.inputs if s.type == 'VALUE' and s.name == 'Factor')
    rgba_ins = [s for s in mix_node.inputs if s.type == 'RGBA']
    rgba_out = next(s for s in mix_node.outputs if s.type == 'RGBA')
    return fac_in, rgba_ins[0], rgba_ins[1], rgba_out


def _resolve_eevee_or_cycles(scene):
    """Selects BLENDER_EEVEE (Blender 5.2.3 default), falling back to BLENDER_EEVEE_NEXT or CYCLES."""
    available = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items}
    for candidate in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES'):
        if candidate in available:
            scene.render.engine = candidate
            return candidate
    return scene.render.engine


# ==============================================================================
# PROCEDURAL SHADER BUILDER (BLENDER 5.2.3 COMPLIANT)
# ==============================================================================

def ensure_spaceship_materials(obj, cfg):
    """Creates or updates the 4 procedural materials on the spaceship object."""
    if obj is None or obj.type != 'MESH':
        raise ValueError(f"Expected a MESH object for material assignment, got: {getattr(obj, 'type', None)}")

    mat_names = [
        f"{obj.name}_Hull_Mat",
        f"{obj.name}_Stripe_Mat",
        f"{obj.name}_Glass_Mat",
        f"{obj.name}_Glow_Mat",
    ]
    mats = []
    for name in mat_names:
        mat = bpy.data.materials.get(name)
        if mat is None:
            mat = bpy.data.materials.new(name=name)
        _ensure_node_tree(mat)
        mats.append(mat)

    obj.data.materials.clear()
    for m in mats:
        obj.data.materials.append(m)

    # --- SLOT 0: PRIMARY HULL SHADER ---
    hull_mat = mats[0]
    nt = _ensure_node_tree(hull_mat)
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (900, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (550, 0)
    bsdf.inputs["Metallic"].default_value = float(cfg.get("metallic", 0.82))
    bsdf.inputs["Roughness"].default_value = float(cfg.get("roughness", 0.32))
    bsdf.inputs["Coat Weight"].default_value = float(cfg.get("clearcoat", 0.25))
    bsdf.inputs["IOR"].default_value = float(cfg.get("ior", 1.45))
    bsdf.inputs["Alpha"].default_value = float(cfg.get("opacity", 1.0))
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1100, 0)
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.location = (-1100, -260)

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-880, 0)
    mapping.inputs["Scale"].default_value = tuple(cfg.get("tex_stretch", (1.0, 1.0, 1.0)))
    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    # Procedural Texture Node
    tex_type = cfg.get("tex_type", "BRICK")
    if tex_type == "VORONOI":
        tex = nt.nodes.new("ShaderNodeTexVoronoi")
        tex.voronoi_dimensions = '4D'
        tex.inputs["Scale"].default_value = float(cfg.get("tex_scale", 6.0))
        tex.inputs["W"].default_value = float(cfg.get("seed", 1)) * 0.13
        tex_fac_out = tex.outputs["Distance"]
    elif tex_type == "WAVE":
        tex = nt.nodes.new("ShaderNodeTexWave")
        tex.inputs["Scale"].default_value = float(cfg.get("tex_scale", 5.0))
        tex.inputs["Distortion"].default_value = float(cfg.get("tex_distortion", 4.0))
        tex.inputs["Detail"].default_value = float(cfg.get("tex_detail", 4.0))
        tex_fac_out = tex.outputs["Fac"]
    elif tex_type == "NOISE":
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.noise_dimensions = '4D'
        tex.inputs["Scale"].default_value = float(cfg.get("tex_scale", 6.0))
        tex.inputs["Detail"].default_value = float(cfg.get("tex_detail", 6.0))
        tex.inputs["Distortion"].default_value = float(cfg.get("tex_distortion", 0.5))
        tex.inputs["W"].default_value = float(cfg.get("seed", 1)) * 0.17
        tex_fac_out = tex.outputs["Fac"]
    else:  # BRICK (Default Panel Plating)
        tex = nt.nodes.new("ShaderNodeTexBrick")
        tex.inputs["Scale"].default_value = float(cfg.get("tex_scale", 5.5))
        tex.inputs["Mortar Size"].default_value = 0.015
        tex.inputs["Mortar Smooth"].default_value = 0.1
        tex.inputs["Color1"].default_value = (0.25, 0.25, 0.25, 1.0)
        tex.inputs["Color2"].default_value = (0.85, 0.85, 0.85, 1.0)
        tex_fac_out = tex.outputs["Fac"]

    tex.location = (-640, 60)
    nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])

    # Gradient Driver Selection (TEXTURE, HEIGHT, SLOPE)
    grad_driver = cfg.get("grad_driver", "TEXTURE")
    if grad_driver == "HEIGHT":
        sep_xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep_xyz.location = (-640, -220)
        nt.links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])
        ramp_input = sep_xyz.outputs["Z"]
    elif grad_driver == "SLOPE":
        sep_norm = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep_norm.location = (-640, -220)
        nt.links.new(geom.outputs["Normal"], sep_norm.inputs["Vector"])
        ramp_input = sep_norm.outputs["Z"]
    else:
        ramp_input = tex_fac_out

    # 4-Stop ColorRamp
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-360, 140)
    ramp.color_ramp.interpolation = 'CONSTANT' if cfg.get("hard_bands", False) else 'LINEAR'
    stops = cfg.get("colors", PRESETS["Sleek Fighter"]["colors"])
    while len(ramp.color_ramp.elements) > 2:
        ramp.color_ramp.elements.remove(ramp.color_ramp.elements[-1])
    for idx, (pos, col) in enumerate(stops):
        if idx < 2:
            el = ramp.color_ramp.elements[idx]
            el.position = float(pos)
        else:
            el = ramp.color_ramp.elements.new(float(pos))
        el.color = tuple(col)
    nt.links.new(ramp_input, ramp.inputs["Fac"])

    # Weathering Layer Effect (SNOW, MOSS, DUST) with high-frequency breakup
    layer_effect = cfg.get("layer_effect", "NONE")
    if layer_effect != "NONE":
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep_n.location = (-360, -140)
        nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

        map_r = nt.nodes.new("ShaderNodeMapRange")
        map_r.location = (-140, -140)
        map_r.inputs["From Min"].default_value = float(cfg.get("layer_threshold", 0.45))
        map_r.inputs["From Max"].default_value = 0.95
        nt.links.new(sep_n.outputs["Z"], map_r.inputs["Value"])

        mix_layer = nt.nodes.new("ShaderNodeMix")
        mix_layer.data_type = 'RGBA'
        mix_layer.location = (80, 140)
        layer_cols = {
            "SNOW": (0.92, 0.95, 0.98, 1.0),
            "MOSS": (0.14, 0.34, 0.12, 1.0),
            "DUST": (0.56, 0.46, 0.34, 1.0),
        }
        fac_in, col_a, col_b, col_out = _get_mix_rgba_sockets(mix_layer)
        col_b.default_value = layer_cols.get(layer_effect, (0.5, 0.5, 0.5, 1.0))
        nt.links.new(map_r.outputs["Result"], fac_in)
        nt.links.new(ramp.outputs["Color"], col_a)
        color_source = col_out
    else:
        color_source = ramp.outputs["Color"]

    # HSV Color Adjustment
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.location = (310, 140)
    hsv.inputs["Hue"].default_value = float(cfg.get("hue", 0.5))
    hsv.inputs["Saturation"].default_value = float(cfg.get("saturation", 1.0))
    hsv.inputs["Value"].default_value = float(cfg.get("brightness", 1.0))
    nt.links.new(color_source, hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])

    # Procedural Bump
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (310, -160)
    bump.inputs["Strength"].default_value = float(cfg.get("bump_strength", 0.25))
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(tex_fac_out, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # --- SLOT 1: ACCENT STRIPE SHADER ---
    s_bsdf = _reset_principled_material(mats[1])
    s_bsdf.inputs["Base Color"].default_value = tuple(cfg.get("accent_color", (0.1, 0.45, 0.85, 1.0)))
    s_bsdf.inputs["Metallic"].default_value = 0.75
    s_bsdf.inputs["Roughness"].default_value = 0.22

    # --- SLOT 2: COCKPIT GLASS SHADER ---
    g_bsdf = _reset_principled_material(mats[2])
    g_bsdf.inputs["Base Color"].default_value = (0.04, 0.12, 0.18, 1.0)
    g_bsdf.inputs["Metallic"].default_value = 0.10
    g_bsdf.inputs["Roughness"].default_value = 0.05
    g_bsdf.inputs["Coat Weight"].default_value = 1.0
    g_bsdf.inputs["Transmission Weight"].default_value = float(cfg.get("glass_transmission", 0.65))
    g_bsdf.inputs["IOR"].default_value = 1.52

    # --- SLOT 3: EMISSIVE THRUSTERS & WINDOWS ---
    e_bsdf = _reset_principled_material(mats[3])
    g_col = tuple(cfg.get("glow_color", (0.1, 0.75, 1.0, 1.0)))
    e_bsdf.inputs["Base Color"].default_value = g_col
    e_bsdf.inputs["Emission Color"].default_value = g_col
    e_bsdf.inputs["Emission Strength"].default_value = float(cfg.get("glow_strength", 14.0))


# ==============================================================================
# PROCEDURAL GEOMETRY BUILDER (23 CONTROLS)
# ==============================================================================

def add_box(bm, center, size, mat_idx=0):
    """Adds an axis-aligned box to bmesh with assigned material slot."""
    mat = Matrix.Translation(center) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = set(ret["verts"])
    for f in bm.faces:
        if all(v in verts for v in f.verts):
            f.material_index = mat_idx
    return ret["verts"]


def add_cylinder_y(bm, center, r_front, r_back, length, segs=16, mat_hull=0, mat_cap_back=0):
    """Creates a Y-aligned frustum/cylinder with distinct back-cap material."""
    half_l = length * 0.5
    ring_f = []
    ring_b = []
    for i in range(segs):
        ang = (2.0 * math.pi * i) / segs
        cx, cz = math.cos(ang), math.sin(ang)
        ring_f.append(bm.verts.new((center[0] + cx * r_front, center[1] + half_l, center[2] + cz * r_front)))
        ring_b.append(bm.verts.new((center[0] + cx * r_back, center[1] - half_l, center[2] + cz * r_back)))

    for i in range(segs):
        ni = (i + 1) % segs
        f = bm.faces.new((ring_f[i], ring_b[i], ring_b[ni], ring_f[ni]))
        f.material_index = mat_hull

    f_front = bm.faces.new(ring_f)
    f_front.material_index = mat_hull
    f_back = bm.faces.new(list(reversed(ring_b)))
    f_back.material_index = mat_cap_back


def build_spaceship_mesh(obj, cfg):
    """Rebuilds the entire spaceship mesh inside `obj` deterministically from `cfg`."""
    if obj is None or obj.type != 'MESH':
        raise ValueError(f"Target object must be a MESH, got: {getattr(obj, 'type', None)}")

    rng = random.Random(int(cfg.get("seed", 1)))
    bm = bmesh.new()

    length = max(2.0, float(cfg.get("length", 20.0)))
    width = max(0.5, float(cfg.get("width", 6.0)))
    h_ratio = max(0.15, float(cfg.get("height_ratio", 0.6)))
    sections = max(4, int(cfg.get("sections", 10)))
    ring_segs = max(4, int(cfg.get("ring_segments", 12)))
    if ring_segs % 2 != 0:
        ring_segs += 1
    chunkiness = float(cfg.get("chunkiness", 0.18))
    blunt_nose = bool(cfg.get("blunt_nose", False))

    half_len = length * 0.5
    rings = []

    # 1. MAIN LOFTED FUSELAGE
    for s in range(sections + 1):
        t = s / sections  # 0.0 = stern (-Y), 1.0 = nose (+Y)
        y = -half_len + t * length

        # Longitudinal envelope profile
        if t < 0.15:
            env = 0.72 + (t / 0.15) * 0.28
        elif t < 0.65:
            env = 1.0 - ((t - 0.15) / 0.50) * 0.18
        else:
            rem = (t - 0.65) / 0.35
            env = (0.82 * (1.0 - rem * 0.62)) if blunt_nose else (0.82 * (1.0 - rem * 0.94))

        step_mod = 1.0 + rng.uniform(-chunkiness, chunkiness)
        rx = (width * 0.5) * env * step_mod
        rz = (width * 0.5) * h_ratio * env * step_mod

        ring_verts = []
        for i in range(ring_segs):
            ang = (2.0 * math.pi * i) / ring_segs
            vx = math.cos(ang) * rx
            vz = math.sin(ang) * rz
            # Flatten belly slightly for grounded silhouette
            if vz < 0:
                vz *= 0.78
            ring_verts.append(bm.verts.new((vx, y, vz)))
        rings.append(ring_verts)

    stripe_band = int(sections * 0.55)
    for s in range(sections):
        use_stripe = bool(cfg.get("hull_stripes", True)) and (s == stripe_band)
        for i in range(ring_segs):
            ni = (i + 1) % ring_segs
            f = bm.faces.new((rings[s][i], rings[s + 1][i], rings[s + 1][ni], rings[s][ni]))
            f.material_index = 1 if use_stripe else 0

    # Cap stern & nose
    bm.faces.new(list(reversed(rings[0]))).material_index = 0
    bm.faces.new(rings[-1]).material_index = 0

    # 2. SWEPT WINGS & WINGTIP PODS (SYMMETRICAL)
    wing_span = float(cfg.get("wing_span", 7.0))
    wing_sweep = float(cfg.get("wing_sweep", 0.18))
    if wing_span > 0.1:
        root_y = -length * 0.08
        root_chord = length * 0.34
        tip_chord = root_chord * 0.38
        sweep_y = -wing_span * wing_sweep
        thickness_root = max(0.18, width * h_ratio * 0.16)
        thickness_tip = thickness_root * 0.42

        for side in (-1.0, 1.0):
            x_in = side * (width * 0.38)
            x_out = side * (width * 0.38 + wing_span)
            v_in_fl = bm.verts.new((x_in, root_y + root_chord * 0.5, thickness_root * 0.5))
            v_in_bl = bm.verts.new((x_in, root_y - root_chord * 0.5, thickness_root * 0.5))
            v_in_fu = bm.verts.new((x_in, root_y + root_chord * 0.5, -thickness_root * 0.5))
            v_in_bu = bm.verts.new((x_in, root_y - root_chord * 0.5, -thickness_root * 0.5))

            v_out_fl = bm.verts.new((x_out, root_y + sweep_y + tip_chord * 0.5, thickness_tip * 0.5))
            v_out_bl = bm.verts.new((x_out, root_y + sweep_y - tip_chord * 0.5, thickness_tip * 0.5))
            v_out_fu = bm.verts.new((x_out, root_y + sweep_y + tip_chord * 0.5, -thickness_tip * 0.5))
            v_out_bu = bm.verts.new((x_out, root_y + sweep_y - tip_chord * 0.5, -thickness_tip * 0.5))

            quads = [
                (v_in_fl, v_out_fl, v_out_bl, v_in_bl),
                (v_in_bu, v_out_bu, v_out_fu, v_in_fu),
                (v_in_fl, v_in_fu, v_out_fu, v_out_fl),
                (v_in_bl, v_out_bl, v_out_bu, v_in_bu),
                (v_out_fl, v_out_fu, v_out_bu, v_out_bl),
            ]
            for idx, q in enumerate(quads):
                f = bm.faces.new(q if side > 0 else tuple(reversed(q)))
                f.material_index = 1 if (idx == 0 and cfg.get("hull_stripes", True)) else 0

            # Wing Tip Pods
            if cfg.get("wing_tip_pods", True):
                pod_len = tip_chord * 1.65
                pod_r = thickness_tip * 1.35
                add_cylinder_y(
                    bm, (x_out, root_y + sweep_y, 0.0),
                    pod_r * 0.65, pod_r, pod_len, segs=12, mat_hull=1, mat_cap_back=3
                )

            # Wing Engines
            if cfg.get("wing_engines", False):
                we_x = side * (width * 0.38 + wing_span * 0.45)
                we_y = root_y + sweep_y * 0.45 - root_chord * 0.15
                we_r = float(cfg.get("engine_radius", 0.9)) * 0.72
                we_l = float(cfg.get("engine_length", 3.0)) * 0.85
                add_cylinder_y(bm, (we_x, we_y, -thickness_root * 0.6), we_r * 0.85, we_r, we_l, 16, 0, 3)

    # 3. PRIMARY STERN ENGINES
    num_engines = max(0, int(cfg.get("engines", 2)))
    eng_r = float(cfg.get("engine_radius", 0.9))
    eng_l = float(cfg.get("engine_length", 3.0))
    if num_engines > 0:
        span_e = width * 0.56
        for e in range(num_engines):
            frac = 0.0 if num_engines == 1 else (-0.5 + e / (num_engines - 1))
            ex = frac * span_e
            ez = rng.uniform(-0.08, 0.08) * width * h_ratio
            ey = -half_len - eng_l * 0.35
            add_cylinder_y(bm, (ex, ey, ez), eng_r * 0.92, eng_r, eng_l, segs=18, mat_hull=0, mat_cap_back=3)

    # 4. COCKPIT CANOPY
    if cfg.get("cockpit", True):
        ck_y = length * 0.18
        ck_z = width * h_ratio * 0.44
        ck_w = width * 0.34
        ck_l = length * 0.18
        ck_h = width * h_ratio * 0.24
        add_box(bm, (0.0, ck_y, ck_z), (ck_w, ck_l, ck_h), mat_idx=2)
        add_box(bm, (0.0, ck_y - ck_l * 0.35, ck_z - ck_h * 0.1), (ck_w * 1.12, ck_l * 0.55, ck_h * 0.9), mat_idx=0)

    # 5. TAIL FINS
    tail_fins = max(0, int(cfg.get("tail_fins", 1)))
    fin_size = float(cfg.get("fin_size", 1.0))
    if tail_fins > 0:
        fin_h = width * h_ratio * 0.85 * fin_size
        fin_l = length * 0.16 * fin_size
        fin_t = max(0.10, width * 0.03)
        offsets = (
            [0.0] if tail_fins == 1
            else ([-width * 0.24, width * 0.24] if tail_fins == 2 else [-width * 0.26, 0.0, width * 0.26])
        )
        for fx in offsets:
            fz = width * h_ratio * 0.40 + fin_h * 0.45
            fy = -half_len + fin_l * 0.65
            add_box(bm, (fx, fy, fz), (fin_t, fin_l, fin_h), mat_idx=1)

    # 6. HULL DETAILS (GREEBLES)
    hull_details = max(0, int(cfg.get("hull_details", 12)))
    for _ in range(hull_details // 2):
        gy = rng.uniform(-half_len * 0.75, half_len * 0.65)
        gx = rng.uniform(width * 0.08, width * 0.32)
        gz = width * h_ratio * 0.42
        gs = (rng.uniform(0.25, 0.75), rng.uniform(0.5, 1.8), rng.uniform(0.12, 0.35))
        for side in (-1.0, 1.0):
            add_box(bm, (side * gx, gy, gz), gs, mat_idx=0)

    # 7. TURRETS, ANTENNAS & WINDOW LIGHTS
    turrets = max(0, int(cfg.get("turrets", 0)))
    for t_idx in range(turrets):
        ty = -half_len * 0.35 + (t_idx / max(1, turrets)) * (length * 0.55)
        tz = width * h_ratio * 0.46
        add_box(bm, (0.0, ty, tz), (width * 0.14, width * 0.14, width * 0.08), mat_idx=1)
        add_cylinder_y(bm, (0.0, ty + width * 0.10, tz + 0.04), 0.04, 0.05, width * 0.22, 8, 0, 0)

    antennas = max(0, int(cfg.get("antennas", 2)))
    for a_idx in range(antennas):
        side = -1.0 if a_idx % 2 == 0 else 1.0
        ax = side * width * 0.14
        ay = half_len * 0.55 - a_idx * 0.6
        az = width * h_ratio * 0.32
        add_cylinder_y(bm, (ax, ay + 0.9, az), 0.015, 0.04, 1.8, 6, 1, 1)

    win_lights = max(0, int(cfg.get("window_lights", 6)))
    for w_idx in range(win_lights):
        wy = -half_len * 0.4 + (w_idx / max(1, win_lights)) * (length * 0.7)
        for side in (-1.0, 1.0):
            wx = side * width * 0.43
            add_box(bm, (wx, wy, 0.05), (0.12, 0.35, 0.16), mat_idx=3)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


# ==============================================================================
# ANIMATION & SCENE LIGHTING ENGINE
# ==============================================================================

def stop_all_animations(obj):
    if obj.animation_data:
        obj.animation_data_clear()
    for mat in obj.data.materials:
        if mat and mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()


def apply_animations(obj, cfg, scene):
    stop_all_animations(obj)
    f_start = scene.frame_start
    f_end = scene.frame_end
    mid = (f_start + f_end) // 2
    obj_anim = cfg.get("obj_anim", "NONE")
    mat_anim = cfg.get("mat_anim", "NONE")
    amt = float(cfg.get("anim_amount", 1.0))

    base_loc = obj.location.copy()
    base_rot = obj.rotation_euler.copy()

    if obj_anim == "FLOAT":
        for f, dz, rx in [(f_start, 0.0, 0.0), (mid, 0.65 * amt, 0.04 * amt), (f_end, 0.0, 0.0)]:
            scene.frame_set(f)
            obj.location.z = base_loc.z + dz
            obj.rotation_euler.y = base_rot.y + rx
            obj.keyframe_insert(data_path="location", index=2)
            obj.keyframe_insert(data_path="rotation_euler", index=1)
    elif obj_anim == "SPIN":
        scene.frame_set(f_start)
        obj.rotation_euler.y = base_rot.y
        obj.keyframe_insert(data_path="rotation_euler", index=1)
        scene.frame_set(f_end)
        obj.rotation_euler.y = base_rot.y + math.tau * amt
        obj.keyframe_insert(data_path="rotation_euler", index=1)
    elif obj_anim == "PULSE":
        for f, dy in [(f_start, 0.0), (mid, 2.2 * amt), (f_end, 0.0)]:
            scene.frame_set(f)
            obj.location.y = base_loc.y + dy
            obj.keyframe_insert(data_path="location", index=1)
    elif obj_anim == "ORBIT":
        radius = 18.0 * amt
        for step in range(5):
            frac = step / 4.0
            f = int(f_start + frac * (f_end - f_start))
            ang = frac * math.tau
            scene.frame_set(f)
            obj.location.x = base_loc.x + math.cos(ang) * radius
            obj.location.y = base_loc.y + math.sin(ang) * radius
            obj.rotation_euler.z = ang
            obj.keyframe_insert(data_path="location")
            obj.keyframe_insert(data_path="rotation_euler", index=2)

    # Material Animations
    if mat_anim == "FLOWING_TEXTURE" and len(obj.data.materials) > 0:
        nt = obj.data.materials[0].node_tree
        mapping = next((n for n in nt.nodes if n.type == 'MAPPING'), None)
        if mapping:
            scene.frame_set(f_start)
            mapping.inputs["Location"].default_value = (0.0, 0.0, 0.0)
            mapping.inputs["Location"].keyframe_insert(data_path="default_value", index=1)
            scene.frame_set(f_end)
            mapping.inputs["Location"].default_value = (0.0, 4.0 * amt, 0.0)
            mapping.inputs["Location"].keyframe_insert(data_path="default_value", index=1)
    elif mat_anim == "COLOR_CYCLE" and len(obj.data.materials) > 0:
        nt = obj.data.materials[0].node_tree
        hsv = next((n for n in nt.nodes if n.type == 'HUE_SAT'), None)
        if hsv:
            scene.frame_set(f_start)
            hsv.inputs["Hue"].default_value = 0.0
            hsv.inputs["Hue"].keyframe_insert(data_path="default_value")
            scene.frame_set(f_end)
            hsv.inputs["Hue"].default_value = 1.0
            hsv.inputs["Hue"].keyframe_insert(data_path="default_value")
    elif mat_anim == "GLOW_PULSE" and len(obj.data.materials) > 3:
        nt = obj.data.materials[3].node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            base_g = float(cfg.get("glow_strength", 14.0))
            for f, mult in [(f_start, 0.7), (mid, 1.5), (f_end, 0.7)]:
                scene.frame_set(f)
                bsdf.inputs["Emission Strength"].default_value = base_g * mult
                bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value")

    scene.frame_set(f_start)


def add_lighting_and_ground(scene):
    """Adds ground plane, key Sun light, and dark space sky world shader using direct bpy.data APIs."""
    target_col = scene.collection

    if "Spaceship_Ground" not in bpy.data.objects:
        g_mesh = bpy.data.meshes.new("Spaceship_Ground_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=80.0)
        bm.to_mesh(g_mesh)
        bm.free()
        gnd = bpy.data.objects.new("Spaceship_Ground", g_mesh)
        gnd.location = (0.0, 0.0, -6.0)
        target_col.objects.link(gnd)

        g_mat = bpy.data.materials.new("Ground_Mat")
        g_bsdf = _reset_principled_material(g_mat)
        g_bsdf.inputs["Base Color"].default_value = (0.04, 0.045, 0.055, 1.0)
        g_bsdf.inputs["Roughness"].default_value = 0.75
        gnd.data.materials.append(g_mat)

    if "Spaceship_KeySun" not in bpy.data.objects:
        sun_data = bpy.data.lights.new(name="Spaceship_KeySun_Data", type='SUN')
        sun_data.energy = 4.5
        sun = bpy.data.objects.new("Spaceship_KeySun", sun_data)
        sun.location = (25.0, -20.0, 35.0)
        sun.rotation_euler = Euler((math.radians(48), math.radians(15), math.radians(35)), 'XYZ')
        target_col.objects.link(sun)

    if scene.world is None:
        scene.world = bpy.data.worlds.new("Spaceship_World")
    w_nt = _ensure_node_tree(scene.world)
    bg = next((n for n in w_nt.nodes if n.type == 'BACKGROUND'), None)
    if bg:
        bg.inputs["Color"].default_value = (0.012, 0.016, 0.028, 1.0)
        bg.inputs["Strength"].default_value = 1.0


def generate_spaceship(
    name="Procedural_Spaceship",
    preset_name="Sleek Fighter",
    overrides=None,
    location=None,
    setup_scene=True,
):
    """Master API entry point for both GUI and headless Gemini skill invocation."""
    cfg = dict(PRESETS.get(preset_name, PRESETS["Sleek Fighter"]))
    if overrides:
        cfg.update(overrides)

    obj = bpy.data.objects.get(name)
    if obj is not None and obj.type != 'MESH':
        raise TypeError(f"Existing object '{name}' has type '{obj.type}', expected 'MESH'.")

    if obj is None:
        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)

    if location is not None:
        obj.location = Vector(location)

    bpy.context.view_layer.objects.active = obj
    build_spaceship_mesh(obj, cfg)
    ensure_spaceship_materials(obj, cfg)
    apply_animations(obj, cfg, bpy.context.scene)

    if setup_scene:
        add_lighting_and_ground(bpy.context.scene)

    return obj


# ==============================================================================
# HEADLESS CLI ENTRY POINT (FOR GEMINI VIDEO CREATION SKILL)
# ==============================================================================

def run_cli():
    if "--" not in sys.argv:
        return
    argv = sys.argv[sys.argv.index("--") + 1:]
    parser = argparse.ArgumentParser(description="Headless Procedural Spaceship Generator for Blender 5.2.3")
    parser.add_argument("--name", default="Procedural_Spaceship", help="Target object name")
    parser.add_argument("--preset", default="Sleek Fighter", choices=list(PRESETS.keys()))
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--location", nargs=3, type=float, default=None, metavar=("X", "Y", "Z"), help="World XYZ placement")
    parser.add_argument("--anim", default=None, choices=["NONE", "FLOAT", "SPIN", "PULSE", "ORBIT"])
    parser.add_argument("--mat-anim", default=None, choices=["NONE", "FLOWING_TEXTURE", "COLOR_CYCLE", "GLOW_PULSE"])
    parser.add_argument("--frames", type=int, default=120)
    parser.add_argument("--json", default=None, help="JSON string of custom parameter overrides")
    parser.add_argument("--save", default=None, help="Output .blend path")
    parser.add_argument("--render", default=None, help="Output video/frame path")
    args = parser.parse_args(argv)

    overrides = {}
    if args.json:
        overrides.update(json.loads(args.json))
    if args.seed is not None:
        overrides["seed"] = args.seed
    if args.anim is not None:
        overrides["obj_anim"] = args.anim
    if args.mat_anim is not None:
        overrides["mat_anim"] = args.mat_anim

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = args.frames

    ship = generate_spaceship(
        name=args.name,
        preset_name=args.preset,
        overrides=overrides,
        location=args.location,
        setup_scene=True,
    )

    # Ensure active camera exists for rendering using direct bpy.data API
    if scene.camera is None:
        cam_data = bpy.data.cameras.new(name="Spaceship_Cam_Data")
        cam = bpy.data.objects.new("Spaceship_Cam", cam_data)
        cam.location = (24.0, 26.0, 11.0)
        scene.collection.objects.link(cam)
        track = cam.constraints.new(type='TRACK_TO')
        track.target = ship
        track.track_axis = 'TRACK_NEGATIVE_Z'
        track.up_axis = 'UP_Y'
        scene.camera = cam

    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save))

    if args.render:
        _resolve_eevee_or_cycles(scene)
        scene.render.filepath = os.path.abspath(args.render)
        if args.render.lower().endswith((".mp4", ".mkv", ".mov")):
            scene.render.image_settings.file_format = 'FFMPEG'
            scene.render.ffmpeg.format = 'MPEG4'
            scene.render.ffmpeg.codec = 'H264'
            bpy.ops.render.render(animation=True)
        else:
            bpy.ops.render.render(write_still=True)


def register():
    pass


def unregister():
    pass


if __name__ == "__main__":
    run_cli()