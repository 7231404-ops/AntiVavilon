#!/usr/bin/env python3
import os
import shutil
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
ACTS_DIR = os.path.join(BASE_DIR, "acts")

def rotate_logs(max_lines=2000):
    if not os.path.exists(LOG_DIR):
        return
    for fname in os.listdir(LOG_DIR):
        if fname.endswith(".log"):
            fpath = os.path.join(LOG_DIR, fname)
            try:
                subprocess.run(
                    f"tail -n {max_lines} '{fpath}' > '{fpath}.tmp' && mv '{fpath}.tmp' '{fpath}'",
                    shell=True,
                    check=False
                )
            except Exception:
                pass

def clean_old_acts(max_keep=50):
    if not os.path.exists(ACTS_DIR):
        return
    acts = sorted(
        [f for f in os.listdir(ACTS_DIR) if f.endswith(".html")],
        key=lambda x: os.path.getmtime(os.path.join(ACTS_DIR, x))
    )
    if len(acts) > max_keep:
        for old in acts[:-max_keep]:
            try:
                os.remove(os.path.join(ACTS_DIR, old))
            except Exception:
                pass

def check_free_space(min_free_mb=200):
    try:
        usage = shutil.disk_usage(BASE_DIR)
        free_mb = usage.free / (1024 * 1024)
        if free_mb < min_free_mb:
            rotate_logs(max_lines=500)
            clean_old_acts(max_keep=20)
            for root, dirs, files in os.walk(BASE_DIR):
                for f in files:
                    if f.endswith((".tmp", ".bak", ".old")):
                        try:
                            os.remove(os.path.join(root, f))
                        except Exception:
                            pass
    except Exception:
        pass

if __name__ == "__main__":
    rotate_logs()
    clean_old_acts()
    check_free_space()
    print("a18_disk_guard: очистка выполнена.")
