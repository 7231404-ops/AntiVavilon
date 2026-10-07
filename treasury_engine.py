#!/usr/bin/env python3
import json
import os
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
TREASURY_FILE = os.path.join(BASE_DIR, "treasury_state.json")

# Экономические нормативы (депо ТЧ-20 / спецтехника)
FUEL_PRICE_PER_KG = 320.0       # Тенге за кг дизельного топлива
HOUR_IDLE_COST = 8500.0         # Тенге нормативной стоимости часа простоя тепловоза
A18_SUCCESS_FEE_PCT = 0.15      # 15% вознаграждение A18 от доказанной предотвращенной потери

def calculate_treasury():
    proven_loss_kzt = 0.0
    facts_count = 0
    chain_hash = "N/A"
    
    if os.path.exists(REPORT_FILE):
        try:
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                rep = json.load(f)
                facts_count = len(rep.get("facts", []))
                chain_hash = rep.get("integrity", {}).get("latest_hash", "N/A")
                
                # Расчет потерь из зон
                for l in rep.get("loss_zones", []):
                    unit = l.get("unit", "")
                    val = float(l.get("proven_loss", 0.0))
                    if "кг" in unit:
                        proven_loss_kzt += val * FUEL_PRICE_PER_KG
                    elif "час" in unit:
                        proven_loss_kzt += val * HOUR_IDLE_COST
                    else:
                        proven_loss_kzt += val
        except Exception:
            pass

    # Славянский счет / Формула 0+0=1
    # Базис = 0 расходов, доказанность = 0 манипуляций -> Казна = 1 овеществленный результат
    a18_earned = proven_loss_kzt * A18_SUCCESS_FEE_PCT

    treasury_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "currency": "KZT",
        "proven_loss_total": round(proven_loss_kzt, 2),
        "a18_earned_value": round(a18_earned, 2),
        "success_fee_pct": int(A18_SUCCESS_FEE_PCT * 100),
        "chain_head": chain_hash[:16],
        "events_verified": facts_count,
        "algorithm": "0+0=1 (Hard Truth Monetization)"
    }

    with open(TREASURY_FILE, "w", encoding="utf-8") as f:
        json.dump(treasury_data, f, indent=2, ensure_ascii=False)
        
    return treasury_data

if __name__ == "__main__":
    res = calculate_treasury()
    print("Казна узла рассчитана:")
    print(f"• Предотвращенные потери: {res["proven_loss_total"]} KZT")
    print(f"• Начислено A18 (15%):    {res["a18_earned_value"]} KZT")
    print(f"• Цепочка доказательств:  {res["chain_head"]}...")
