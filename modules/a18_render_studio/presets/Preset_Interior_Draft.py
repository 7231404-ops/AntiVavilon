# Preset: Draft (30 sec render)
import bpy
if hasattr(bpy, "context"):
    bpy.context.scene.cycles.samples = 100
    bpy.context.scene.cycles.use_denoiser = True
