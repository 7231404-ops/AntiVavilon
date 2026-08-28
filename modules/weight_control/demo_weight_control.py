from modules.weight_control.weight_operation import WeightOperation
from core.decision_evidence import DecisionStatus

def print_step(msg: str):
    print("\n" + "=" * 50)
    print(msg)
    print("=" * 50)

def main():
    print("A18 Weight Operation — Демонстрация доказательного контроля взвешивания")

    # 1. Создаём операцию
    op = WeightOperation(id="WO-DEMO-001", vehicle_id="A123BC", operator_id="operator1")
    print_step("Создана операция взвешивания")
    print(f"ID: {op.id}, Vehicle: {op.vehicle_id}, Status: {op.status.value}")

    # 2. Пытаемся прикрепить evidence без весов
    print_step("Попытка прикрепить Evidence без данных о весе")
    try:
        op.attach_evidence()
    except RuntimeError as e:
        print(f"❌ Отказ: {e}")

    # 3. Фиксируем только брутто
    print_step("Фиксируем брутто (вес до разгрузки)")
    op.record_gross(1000.0, "2025-01-01T08:00:00Z")
    print(f"Брутто: {op.gross_weight} кг, статус: {op.status.value}")

    # 4. Снова пытаемся прикрепить evidence без тары
    print_step("Повторная попытка прикрепить Evidence (нет тары)")
    try:
        op.attach_evidence()
    except RuntimeError as e:
        print(f"❌ Отказ: {e}")

    # 5. Фиксируем тару
    print_step("Фиксируем тару (вес после разгрузки)")
    op.record_tare(200.0, "2025-01-01T09:00:00Z")
    print(f"Тара: {op.tare_weight} кг, нетто: {op.gross_weight - op.tare_weight} кг")

    # 6. Прикрепляем Evidence
    print_step("Прикрепляем Evidence (хэш создан)")
    op.attach_evidence()
    ev = op.decision.evidence[-1]
    print(f"Статус: {op.status.value}")
    print(f"Evidence ID: {ev.id}")
    print(f"SHA-256: {ev.sha256}")

    # 7. Проходим цепочку до CONFIRMED
    print_step("Проходим доказательный цикл")
    op.decide("Принять взвешивание как корректное")
    print(f"После decide: {op.status.value}")
    op.act("Записать нетто в накладную")
    print(f"После act: {op.status.value}")
    op.record_result({"net_weight": 800.0})
    print(f"После record_result: {op.status.value}")
    op.verify({"метод": "визуальная проверка"})
    print(f"После verify: {op.status.value}")

    # Воспроизведение независимым актором
    import hashlib, json
    result_hash = hashlib.sha256(json.dumps(op.decision.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    op.reproduce({"actor": "independent_actor", "result_hash": result_hash})
    print(f"После reproduce: {op.status.value}")

    op.confirm()
    print(f"После confirm: {op.status.value}")

    # 8. Попытка изменить после CONFIRMED
    print_step("Попытка изменить данные после CONFIRMED")
    try:
        op.record_result({"net_weight": 999.0})
    except RuntimeError as e:
        print(f"❌ Отказ: {e}")

    # 9. История
    print_step("История переходов")
    for entry in op.decision.history:
        print(entry)

    print_step("Итог")
    print(f"Статус: {op.status.value}")
    print("Данные защищены. Доказательная цепочка не нарушена.")

if __name__ == "__main__":
    main()
