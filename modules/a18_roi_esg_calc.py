import json

def calculate_roi_and_esg(vehicles_count=20):
    # Средний расход на 1 единицу техники: ~3000 л/мес
    fuel_per_vehicle = 3000
    total_fuel_monthly = vehicles_count * fuel_per_vehicle
    fuel_price_kzt = 295  # ДТ
    
    monthly_budget = total_fuel_monthly * fuel_price_kzt
    savings_pct = 0.18  # 18% средняя экономия с AntiFraud
    
    monthly_savings_kzt = monthly_budget * savings_pct
    annual_savings_kzt = monthly_savings_kzt * 12
    
    # 1 литр сэкономленного ДТ = ~2.68 кг CO2
    co2_saved_tons_year = (total_fuel_monthly * savings_pct * 12 * 2.68) / 1000
    
    report = "📊 *ИНТЕРАКТИВНЫЙ РАСЧЕТ ROI & ESG (A18 OS):*\n\n"
    report += f"• Парк техники: `{vehicles_count} единиц`\n"
    report += f"• Месячный бюджет ГСМ: `{monthly_budget:,.0f} ₸`\n"
    report += f"• *Экономия с AntiFraud (18%):* `{monthly_savings_kzt:,.0f} ₸/мес`\n"
    report += f"• *Годовой экономический эффект:* `{annual_savings_kzt:,.0f} ₸/год`\n"
    report += f"• *Превентивное сокращение CO2:* `{co2_saved_tons_year:.1f} тонн/год`\n\n"
    report += "🌱 *Готово для включения в отчетность ПРООН / ЕБРР!*"
    return report

if __name__ == '__main__':
    print(calculate_roi_and_esg(25))
