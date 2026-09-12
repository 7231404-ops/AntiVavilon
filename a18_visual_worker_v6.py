import os
import sys
import time
from a18_kandinsky_client_v4 import KandinskyClient

WORKER_ID = "A18-VISUAL-WORKER-v6"

def run_worker():
    print(f"[{WORKER_ID}] Initializing pipeline...")
    client = KandinskyClient()
    
    target_scene = (
        "Cinematic sci-fi trailer scene, A18 sovereign mesh railway network. "
        "Hyper-realistic industrial dispatch control center. In the center, high-tech "
        "terminal dashboards displaying crisp monospace UI modules: 'NODE-A18-Δ7', "
        "'RISK INDEX: 12.4%', 'TRANSIT STATUS: CLEAR', glowing cyan and cold amber graphs. "
        "Deep cinematic teal shadows, brass accents, Unreal Engine 5 render style."
    )
    
    output_target = "/sdcard/DCIM/station_director_cut_visual.png"
    print(f"[{WORKER_ID}] Target output: {output_target}")
    print(f"[{WORKER_ID}] Triggering generator...")
    
    start_time = time.time()
    success = client.generate(target_scene, width=1280, height=720, output_path=output_target)
    elapsed = time.time() - start_time
    
    if success:
        print(f"[{WORKER_ID}] Visual asset generated in {elapsed:.2f}s")
        print(f"[{WORKER_ID}] Validating file size: {os.path.getsize(output_target)} bytes")
        print(f"[{WORKER_ID}] Status: SUCCESS")
    else:
        print(f"[{WORKER_ID}] Status: FAILURE")
        sys.exit(1)
        
    print(f"[{WORKER_ID}] DONE")

if __name__ == "__main__":
    run_worker()
