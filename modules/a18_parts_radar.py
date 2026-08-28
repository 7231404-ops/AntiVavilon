import json, random

SANCTION_RISK_TNVED = ["8542", "8537", "8708", "9031", "8413"]

def analyze_part_trade(oem_code="1K0615301AA", tnved_code="8708309100", cost_dubai_usd=45):
    usd_kzt = 475
    cost_kzt = cost_dubai_usd * usd_kzt
    
    margin_kzt = cost_kzt * 0.35
    est_price_rf_kzt = cost_kzt + margin_kzt
    
    tnved_prefix = tnved_code[:4]
    is_high_risk = tnved_prefix in SANCTION_RISK_TNVED
    
    risk_status = "⚠️ ВЫСОКИЙ (Требуется доп. проверка банка РК)" if is_high_risk else "🟢 НИЗКИЙ (Проходит чистый транзит)"
    
    report = "📦 *A18 OS — PARTS & LOGISTICS COMPLIANCE REPORT*\n"
    report += "───────────────────────────────────\n"
    report += f"• *OEM-Артикул:* `{oem_code}`\n"
    report += f"• *Код ТН ВЭД:* `{tnved_code}`\n"
    report += f"• *Себестоимость (ОАЭ/Китай):* `${cost_dubai_usd}` (`{cost_kzt:,.0f} ₸`)\n"
    report += f"• *Оценка реализации в РФ/СНГ:* `{est_price_rf_kzt:,.0f} ₸`\n"
    report += f"• *Прогнозируемая маржа:* `{margin_kzt:,.0f} ₸`\n"
    report += f"• *Комплаенс-риск (Pokrov Shield):* {risk_status}\n"
    report += "───────────────────────────────────\n"
    report += "💡 *Рекомендация A18:* Проводить сделку через ТОО с прямым СНТ-оформлением."
    return report

if __name__ == '__main__':
    print(analyze_part_trade())
