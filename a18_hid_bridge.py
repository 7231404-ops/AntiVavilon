import os
import time
import subprocess

class A18HIDBridge:
    """Мост управления физическим/экранным интерфейсом"""
    
    @staticmethod
    def tap(x: int, y: int):
        """Эмуляция клика/тапа по точным координатам"""
        cmd = f"input tap {x} {y}"
        subprocess.run(cmd, shell=True)

    @staticmethod
    def swipe(x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300):
        """Эмуляция свайпа / перетаскивания"""
        cmd = f"input swipe {x1} {y1} {x2} {y2} {duration_ms}"
        subprocess.run(cmd, shell=True)

    @staticmethod
    def type_text(text: str):
        """Печать текста в активное поле ввода"""
        # Экранирование пробелов и спецсимволов для input text
        safe_text = text.replace(" ", "%s").replace("&", "\&")
        cmd = f"input text '{safe_text}'"
        subprocess.run(cmd, shell=True)

    @staticmethod
    def press_key(key_code: int):
        """Нажатие системной клавиши (66=ENTER, 4=BACK, 3=HOME, 67=DEL, 61=TAB)"""
        cmd = f"input keyevent {key_code}"
        subprocess.run(cmd, shell=True)

    @staticmethod
    def get_screen_size():
        """Определение разрешения активного экрана"""
        try:
            res = subprocess.check_output("wm size", shell=True).decode()
            return res.strip()
        except Exception:
            return "Не удалось определить"

if __name__ == "__main__":
    bridge = A18HIDBridge()
    print("⚡️ [A18 HID BRIDGE] Инициализация моста ввода...")
    print(f"🖥 Текущее разрешение дисплея: {bridge.get_screen_size()}")
    print("✅ Мост готов к приему команд управления.")
