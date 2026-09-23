import numpy as np
import trimesh
import os

print("[1/4] Инициализация геометрии...")

rot_x = trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])

# 1. Сердечник (обсидиан)
core = trimesh.creation.cylinder(radius=0.0415, height=0.178, sections=48)
core.apply_transform(rot_x)
core.visual = trimesh.visual.ColorVisuals(
    vertex_colors=np.tile([15, 18, 22, 255], (len(core.vertices), 1))
)

# 2. Титановый экзоскелет (центр)
ti_ring = trimesh.creation.cylinder(radius=0.0425, height=0.050, sections=48)
ti_ring.apply_transform(rot_x)
ti_ring.visual = trimesh.visual.ColorVisuals(
    vertex_colors=np.tile([160, 165, 172, 255], (len(ti_ring.vertices), 1))
)

# 3. Торцевые фланцы
flange_l = trimesh.creation.cylinder(radius=0.0425, height=0.012, sections=48)
flange_l.apply_transform(rot_x)
flange_l.apply_translation([-0.084, 0, 0])
flange_l.visual = trimesh.visual.ColorVisuals(
    vertex_colors=np.tile([140, 145, 150, 255], (len(flange_l.vertices), 1))
)

flange_r = trimesh.creation.cylinder(radius=0.0425, height=0.012, sections=48)
flange_r.apply_transform(rot_x)
flange_r.apply_translation([0.084, 0, 0])
flange_r.visual = trimesh.visual.ColorVisuals(
    vertex_colors=np.tile([140, 145, 150, 255], (len(flange_r.vertices), 1))
)

parts = [core, ti_ring, flange_l, flange_r]

print("[2/4] Генерация медных контуров...")
for side in [-1, 1]:
    for i in range(5):
        x_pos = side * (0.032 + i * 0.008)
        # Точные параметры для актуального API trimesh
        bus = trimesh.creation.torus(
            major_radius=0.0420,
            minor_radius=0.0009,
            major_sections=32,
            minor_sections=16
        )
        bus.apply_transform(rot_x)
        bus.apply_translation([x_pos, 0, 0])
        bus.visual = trimesh.visual.ColorVisuals(
            vertex_colors=np.tile([216, 115, 64, 255], (len(bus.vertices), 1))
        )
        parts.append(bus)

# 4. Дисплейная панель
core_display = trimesh.creation.box(extents=[0.045, 0.003, 0.035])
core_display.apply_translation([0, -0.0422, 0])
core_display.visual = trimesh.visual.ColorVisuals(
    vertex_colors=np.tile([255, 175, 20, 255], (len(core_display.vertices), 1))
)
parts.append(core_display)

print("[3/4] Сборка сцены...")
scene = trimesh.Scene(parts)

out_file = os.path.expanduser("~/AntiVavilon/anti_babylon_core.glb")
print(f"[4/4] Экспорт в {out_file}...")
scene.export(out_file)

print(f"ГОТОВО: Файл {out_file} создан успешно.")
