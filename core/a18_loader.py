import importlib
import json
import os
from core.a18_context import A18Context

async def load_modules(context: A18Context):
    loaded = {}
    base_dir = "modules"

    if not os.path.exists(base_dir):
        return loaded

    for name in sorted(os.listdir(base_dir)):
        module_path = os.path.join(base_dir, name)
        module_file = os.path.join(module_path, "module.py")
        manifest_file = os.path.join(module_path, "manifest.json")

        if os.path.isdir(module_path) and os.path.exists(module_file):
            if os.path.exists(manifest_file):
                try:
                    with open(manifest_file, "r", encoding="utf-8") as f:
                        manifest = json.load(f)
                        if not manifest.get("enabled", True):
                            continue
                except Exception:
                    pass

            try:
                mod = importlib.import_module(f"modules.{name}.module")
                loaded[name] = mod.Module(context)
            except Exception as e:
                print(f"[Loader Error] {name}: {e}")

    return loaded
