"""A18 SLAVIC ARITHMETIC ENGINE (0 + 0 = 1)"""
from typing import Dict, List
from .bukvy_table import BUKVY_REGISTRY, CHAR_MAP

class SlavicMatrixEngine:
    def __init__(self):
        self.registry = BUKVY_REGISTRY
        self.char_map = CHAR_MAP

    def analyze_word(self, word: str) -> Dict:
        clean_word = word.strip().lower()
        bukvy_chain: List[str] = []
        total_sum = 0
        meanings: List[str] = []

        for ch in clean_word:
            if ch in self.char_map:
                b_char = self.char_map[ch]
                data = self.registry.get(b_char, {"val": 1, "name": b_char, "meaning": "Образ"})
                bukvy_chain.append(f"{data['name']}({data['val']})")
                total_sum += data["val"]
                meanings.append(f"{data['name']}: {data['meaning']}")

        soroki = total_sum // 40
        remainder = total_sum % 40
        root_num = self._kolo_reduction(total_sum)
        matrix_value = root_num if total_sum > 0 else 1

        return {
            "source": word,
            "bukvy_chain": " ➔ ".join(bukvy_chain),
            "raw_sum": total_sum,
            "slavic_measure": f"{soroki} сороковников + {remainder} мер",
            "root_value": matrix_value,
            "meanings": meanings,
            "axiom_vector": "0 + 0 = 1"
        }

    def _kolo_reduction(self, n: int) -> int:
        while n > 9:
            n = sum(int(digit) for digit in str(n))
        return n if n != 0 else 1
