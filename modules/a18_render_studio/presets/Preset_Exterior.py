# Preset: Exterior Architecture
import bpy
if hasattr(bpy, "context"):
    bpy.context.scene.cycles.samples = 250
    bpy.context.scene.cycles.use_denoiser = True
