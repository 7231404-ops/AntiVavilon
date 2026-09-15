# -*- coding: utf-8 -*-
import sys

class TriadAxis:
    """Ось троичного баланса (-1, 0, 1)"""
    def __init__(self, val):
        if val < 0:
            self.state = -1
            self.name = "Навь (Минус)"
        elif val == 0:
            self.state = 0
            self.name = "Правь (Баланс)"
        else:
            self.state = 1
            self.name = "Явь (Плюс)"

class TriadVector3D:
    """Троичный 3D-Вектор для альтернативного графического движка"""
    def __init__(self, u, v, w):
        self.u = TriadAxis(u)
        self.v = TriadAxis(v)
        self.w = TriadAxis(w)
        
    def calculate_monetization_matrix(self):
        """Алгоритм 0+0=1: проверка вектора на скрытый потенциал развития"""
        sum_states = self.u.state + self.v.state + self.w.state
        if sum_states == 0:
            return 1  # Из полного нуля/равновесия рождается точка действия (1)
        return sum_states

    def get_coordinates(self):
        return f"U[{self.u.name}]:{self.u.state} | V[{self.v.name}]:{self.v.state} | W[{self.w.name}]:{self.w.state}"

if __name__ == "__main__":
    print("==================================================")
    print("   АНТИ-ВАВИЛОН | ТРОИЧНОЕ ГЕОМЕТРИЧЕСКОЕ ЯДРО    ")
    print("==================================================")
    
    # Моделируем 3 базовые опорные точки для аналога 3D Max
    points = [
        ("Точка Старта (Ноль)", 0, 0, 0),
        ("Вектор Сдвига Восток", 5, -2, 0),
        ("Вектор Сдвига Запад", -10, 0, 3)
    ]
    
    for name, u, v, w in points:
        vec = TriadVector3D(u, v, w)
        matrix_val = vec.calculate_monetization_matrix()
        
        print(f"📍 {name}:")
        print(f"   Матрица: {vec.get_coordinates()}")
        print(f"   Индекс баланса (0+0=1): {matrix_val}")
        print("--------------------------------------------------")
