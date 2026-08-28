# Preset: Final Realism with AI-Denoiser
import bpy
if hasattr(bpy, "context"):
    bpy.context.scene.cycles.samples = 300
    bpy.context.scene.cycles.use_denoiser = True
    bpy.context.scene.cycles.denoiser = "OPTIX"
