import bpy
import math
import os

# 1. Очистка сцены
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

for block in bpy.data.meshes:
    bpy.data.meshes.remove(block)
for block in bpy.data.materials:
    bpy.data.materials.remove(block)

# 2. Материалы
mat_ti = bpy.data.materials.new(name="Titanium_VT6")
mat_ti.use_nodes = True
b_ti = mat_ti.node_tree.nodes.get('Principled BSDF')
b_ti.inputs['Base Color'].default_value = (0.604, 0.627, 0.651, 1.0)
b_ti.inputs['Metallic'].default_value = 1.0
b_ti.inputs['Roughness'].default_value = 0.32

mat_obs = bpy.data.materials.new(name="Obsidian")
mat_obs.use_nodes = True
b_obs = mat_obs.node_tree.nodes.get('Principled BSDF')
b_obs.inputs['Base Color'].default_value = (0.02, 0.02, 0.025, 1.0)
b_obs.inputs['Roughness'].default_value = 0.05

mat_cu = bpy.data.materials.new(name="Copper_M1")
mat_cu.use_nodes = True
b_cu = mat_cu.node_tree.nodes.get('Principled BSDF')
b_cu.inputs['Base Color'].default_value = (0.85, 0.45, 0.25, 1.0)
b_cu.inputs['Metallic'].default_value = 1.0
b_cu.inputs['Roughness'].default_value = 0.22

mat_emit = bpy.data.materials.new(name="Amber_Core")
mat_emit.use_nodes = True
e_nodes = mat_emit.node_tree.nodes
e_links = mat_emit.node_tree.links
e_nodes.clear()
out_node = e_nodes.new('ShaderNodeOutputMaterial')
emit_node = e_nodes.new('ShaderNodeEmission')
emit_node.inputs['Color'].default_value = (1.0, 0.65, 0.08, 1.0)
emit_node.inputs['Strength'].default_value = 45.0
e_links.new(emit_node.outputs['Emission'], out_node.inputs['Surface'])

# 3. Геометрия
bpy.ops.mesh.primitive_cylinder_add(radius=0.0415, depth=0.178, rotation=(0, math.pi/2, 0))
core = bpy.context.object
core.data.materials.append(mat_obs)

bpy.ops.mesh.primitive_cylinder_add(radius=0.0425, depth=0.050, rotation=(0, math.pi/2, 0))
ti_ring = bpy.context.object
ti_ring.data.materials.append(mat_ti)

for side in [-1, 1]:
    for i in range(5):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.042, minor_radius=0.0009,
            location=(side * (0.032 + i * 0.008), 0, 0), rotation=(0, math.pi/2, 0)
        )
        bpy.context.object.data.materials.append(mat_cu)

bpy.ops.object.text_add(location=(0, -0.0423, 0), rotation=(math.pi/2, 0, 0))
txt = bpy.context.object
txt.data.body = "0+0=1"
txt.data.align_x = 'CENTER'
txt.data.align_y = 'CENTER'
txt.data.size = 0.015
txt.data.extrude = 0.0005
txt.data.materials.append(mat_emit)

# 4. Анимация эмиссии
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 600
emit_input = emit_node.inputs['Strength']

for f in range(1, 601):
    scene.frame_set(f)
    if f <= 360:
        val = 45.0 + 10.0 * math.sin(f * 0.08)
    elif f <= 480:
        t = (f - 360.0) / 120.0
        val = 55.0 + 55.0 * math.sin(t * math.pi / 2) + 5.0 * math.sin(f * 0.3)
    else:
        t = (f - 480.0) / 120.0
        val = 110.0 - 65.0 * t
    emit_input.default_value = val
    emit_input.keyframe_insert(data_path="default_value", index=-1)

# 5. Экспорт в GLTF/GLB
output_path = os.path.expanduser("~/AntiVavilon/anti_babylon_core.glb")
bpy.ops.export_scene.gltf(filepath=output_path, export_format='GLB', export_materials='EXPORT')
print(f"SUCCESS: GLB exported to {output_path}")
