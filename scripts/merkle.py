#!/usr/bin/env python3
"""Merkle-корень по массиву событий телеметрии (JSON array в файле).
Использование:
  python3 merkle.py telemetry.json
  python3 merkle.py --verify telemetry.json <root>
"""
import hashlib, json, sys


def h(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def merkle_root(events) -> str:
    if not events:
        return h("")
    layer = [h(canonical(e)) for e in events]
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [h(layer[i] + layer[i + 1]) for i in range(0, len(layer), 2)]
    return layer[0]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit("укажите файл с JSON-массивом событий")
    with open(args[0], "r", encoding="utf-8") as f:
        events = json.load(f)
    if not isinstance(events, list):
        sys.exit("ожидался JSON-массив событий")
    root = merkle_root(events)
    if "--verify" in sys.argv:
        if len(args) < 2:
            sys.exit("для --verify нужен ожидаемый root вторым аргументом")
        expected = args[1].strip()
        print(f"expected:   {expected}")
        print(f"calculated: {root}")
        print("OK" if expected == root else "MISMATCH")
        sys.exit(0 if expected == root else 1)
    print(root)


if __name__ == "__main__":
    main()
