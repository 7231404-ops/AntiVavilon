# -*- coding: utf-8 -*-
import math
import time
from a18_bukvica_weight import BUKVICA_NUMS

class LaserStringInstrument:
    def __init__(self):
        # Базовая частота ЛАД (Нота Ля = 440 Гц)
        self.base_freq = 440.0
        self.strings = ["Азъ", "Веди", "Глаголь", "Добро", "Есть", "Зело", "Земля"]

    def calculate_string_freq(self, string_name):
        clean = string_name.lower()
        weight = sum(BUKVICA_NUMS.get(ch, 1) for ch in clean)
        root = weight
        while root > 9:
            root = sum(int(d) for d in str(root))
        root = root if root > 0 else 1
        
        # Гармоническая частота по формуле Лада: F = F0 * (2 ^ (root / 12))
        freq = self.base_freq * math.pow(2, (root / 12.0))
        return weight, root, round(freq, 2)

    def trigger_laser_beam(self, string_index):
        if 0 <= string_index < len(self.strings):
            s_name = self.strings[string_index]
            weight, root, freq = self.calculate_string_freq(s_name)
            
            print(f"\n⚡ [ЛАЗЕРНЫЙ ЛУЧ #{string_index + 1} ПЕРЕКРЫТ!]")
            print(f"🔴 Проекция струны: «{s_name}»")
            print(f"🧬 Матричный вес: {weight} | Коренной Лад: {root}")
            print(f"🔊 Генерация DSP Частоты: {freq} Hz")
            print(f"🎶 Звуковая волна (0+0=>1): [====================] 100% Harmonics")
        else:
            print("⚠️ Ошибка: Струна вне диапазона оптической сетки.")

if __name__ == "__main__":
    print("==================================================")
    print("🎸 СИНТЕЗАТОР A18 // ЛАЗЕРНО-ОПТИЧЕСКАЯ СЕТКА")
    print("==================================================")
    
    synth = LaserStringInstrument()
    for i in range(len(synth.strings)):
        synth.trigger_laser_beam(i)
        time.sleep(0.3)
