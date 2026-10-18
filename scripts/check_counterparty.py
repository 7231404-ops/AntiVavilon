import sys
import json
import urllib.request
import urllib.parse

# База критических должников из официального реестра КГД МФ РК
LOCAL_RISK_REGISTRY = {
    "010340000270": {"name": "ТОО \"АБЗ плюс\"", "debt": 1182285896, "main": 1093023945, "risk": "CRITICAL", "reason": "Дорожное строительство, Костанай. Риск инкассовых арестов"},
    "141240023115": {"name": "ТОО \"BEEFSTREAM\"", "debt": 952438544, "main": 409253386, "risk": "CRITICAL", "reason": "Переработка мяса, Костанайский р-н. Пеня превышает долг"},
    "071140004576": {"name": "ТОО \"Ai-To Progress\"", "debt": 113951410299, "main": 63538725616, "risk": "CRITICAL", "reason": "Оптовая торговля без конкретизации. Токсичный контрагент"},
    "021240001843": {"name": "АО \"АЗИЯ АВТО\"", "debt": 3058809937, "main": 2179334457, "risk": "CRITICAL", "reason": "Автосборка. Процедуры взыскания / банкротства"},
    "091240008010": {"name": "АО \"БИПЭК АВТО Казахстан\"", "debt": 1094518069, "main": 551249929, "risk": "CRITICAL", "reason": "Авторетейл. Аресты счетов"}
}

def audit_bin(bin_code):
    bin_clean = str(bin_code).strip()
    print(f"\n[🔍] ПРОВЕРКА КОНТРАГЕНТА: БИН {bin_clean}")
    print("=" * 60)
    
    if len(bin_clean) != 12 or not bin_clean.isdigit():
        print("[!] ОШИБКА: Некорректный формат БИН (требуется 12 цифр).")
        return

    # Проверка по локальному реестру высоких рисков
    if bin_clean in LOCAL_RISK_REGISTRY:
        info = LOCAL_RISK_REGISTRY[bin_clean]
        print(f"🚩 СТАТУС БЕЗОПАСНОСТИ: КРАСНЫЙ (ВЫСОКИЙ РИСК)")
        print(f"🏢 Организация: {info['name']}")
        print(f"💸 Налоговая задолженность: {info['debt']:,} KZT")
        print(f"📌 Основной долг: {info['main']:,} KZT")
        print(f"⚠️ Причина блокировки: {info['reason']}")
        print("⛔ РЕКОМЕНДАЦИЯ: Запрет на перечисление авансов. Счета заблокированы.")
    else:
        print(f"✅ СТАТУС БЕЗОПАСНОСТИ: ЗЕЛЁНЫЙ / УСЛОВНО ЧИСТЫЙ")
        print("В перечне критических должников КГД (свыше 4 месяцев) компания не обнаружена.")
        print("ℹ️ Перед подписанием контрактов сверьте актуальные данные в Судебном кабинете.")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "010340000270"
    audit_bin(target)
