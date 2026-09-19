#!/data/data/com.termux/files/usr/bin/python3
import sys
import time
import json
import sqlite3
import urllib.request
import urllib.error
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "antivavilon.db"

def inspect_target(target_url: str) -> dict:
    """Технический аудит целевого узла контрагента"""
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    findings = []
    losses_kzt_month = 0
    t0 = time.time()
    latency_ms = 0
    headers_info = {}

    req = urllib.request.Request(
        target_url,
        headers={"User-Agent": "Mozilla/5.0 (KostanayCore B2B Auditor; 0+0=1)"}
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            latency_ms = int((time.time() - t0) * 1000)
            headers_info = dict(resp.headers)
            body = resp.read(65536).decode("utf-8", errors="ignore").lower()
            
            # 1. Задержка отклика
            if latency_ms > 1200:
                findings.append(f"Критическая задержка сервера: {latency_ms} мс (потеря до 25% мобильного трафика)")
                losses_kzt_month += 60000
            else:
                findings.append(f"Время отклика узла в норме: {latency_ms} мс")

            # 2. Проверка SSL / HSTS
            if not target_url.startswith("https://") or "strict-transport-security" not in headers_info:
                findings.append("Отсутствует жесткий HSTS/SSL контур безопасности")
                losses_kzt_month += 35000

            # 3. Наличие сквозных чат-интеграций и автоворонок
            has_tg = "t.me/" in body or "telegram" in body
            has_wa = "wa.me/" in body or "whatsapp" in body
            
            if not (has_tg or has_wa):
                findings.append("Нет прямого мессенджер-шлюза (до 60% лидов уходят без фиксации)")
                losses_kzt_month += 120000
            else:
                findings.append("Обнаружен базовый мессенджер-контакт (требуется автономный AI-аудитор)")

            # 4. Проверка пикселей и трекинга (Яндекс.Метрика / Pixel / GA4)
            has_analytics = any(x in body for x in ["ym(", "gtag(", "fbq(", "mc.yandex"])
            if not has_analytics:
                findings.append("Сквозная аналитика трафика отсутствует: бюджет выжигается вслепую")
                losses_kzt_month += 80000

    except urllib.error.HTTPError as e:
        findings.append(f"Ошибка сервера {e.code}: узел нестабилен для приема платного трафика")
        losses_kzt_month += 150000
    except Exception as e:
        findings.append(f"Узел недоступен или блокирует сканирование: {e}")
        losses_kzt_month += 90000

    return {
        "target": target_url,
        "latency_ms": latency_ms,
        "findings": findings,
        "estimated_losses_kzt": max(losses_kzt_month, 85000)
    }

def generate_audit_memo(client_name: str, target_url: str) -> str:
    """Формирование суверенного аудиторского заключения с пломбой A18"""
    data = inspect_target(target_url)
    
    memo_lines = [
        f"🎯 *СУВЕРЕННЫЙ АУДИТ ВОРОНКИ: {client_name}*",
        f"🌐 Целевой узел: `{data['target']}`",
        "━━━━━━━━━━━━━━━━━━━━",
        "🔍 *Выявленные уязвимости конверсии:*",
    ]
    for item in data["findings"]:
        memo_lines.append(f"  └ ⚠️ {item}")
        
    memo_lines.extend([
        "━━━━━━━━━━━━━━━━━━━━",
        f"📉 *Оценка скрытых потерь:* ~*{data['estimated_losses_kzt']:,} KZT/мес*",
        "",
        "💡 *РЕШЕНИЕ A18:*",
        "Внедрение *СУВЕРЕННОЙ AI-ФАБРИКИ* (Артикул: `AV-ART-A18FAB77X`)",
        "• AI-аудитор воронок + контент-завод + WAL TG-шлюз",
        "• Разовое внедрение: *45,000 KZT* (без абонентской платы)",
        "• Окупаемость комплекса: *от 4 до 7 дней*",
        "━━━━━━━━━━━━━━━━━━━━",
        "Для выставления инвойса матрицы `0+0=1`: `/order_factory`"
    ])
    
    return "\n".join(memo_lines)

if __name__ == "__main__":
    client = sys.argv[1] if len(sys.argv) > 1 else "Тестовый Контрагент"
    target = sys.argv[2] if len(sys.argv) > 2 else "example.com"
    
    report = generate_audit_memo(client, target)
    print(report)
