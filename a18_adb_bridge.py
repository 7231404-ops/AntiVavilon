import subprocess
import time

class A18ControlBridge:
    def __init__(self, target="127.0.0.1:5555"):
        self.target = target

    def run_cmd(self, cmd: str):
        full_cmd = f"adb -s {self.target} shell {cmd}"
        res = subprocess.run(full_cmd, shell=True, capture_output=True, text=True)
        return res.stdout.strip()

    def get_screen_size(self):
        return self.run_cmd("wm size")

    def tap(self, x: int, y: int):
        return self.run_cmd(f"input tap {x} {y}")

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300):
        return self.run_cmd(f"input swipe {x1} {y1} {x2} {y2} {duration_ms}")

    def type_text(self, text: str):
        safe_text = text.replace(" ", "%s")
        return self.run_cmd(f"input text {safe_text}")

    def key(self, keycode: int):
        # 3 = HOME, 4 = BACK, 66 = ENTER, 26 = POWER, 24 = VOL+, 25 = VOL-
        return self.run_cmd(f"input keyevent {keycode}")

if __name__ == "__main__":
    bridge = A18ControlBridge()
    size = bridge.get_screen_size()
    print(f"🖥 Статус экрана через ADB: {size}")
    if "Physical size" in size:
        print("🟢 Физический мост активен! Система получила доступ к управлению экраном.")
    else:
        print("⚠️ Устройство не авторизовано. Выполните: adb connect 127.0.0.1:5555")
