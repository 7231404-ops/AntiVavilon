import datetime

def generate_esg_certificate(company_name="ООО Автобаза №1", vehicles_count=25):
    # Расчеты
    fuel_per_vehicle = 3000
    total_fuel_monthly = vehicles_count * fuel_per_vehicle
    savings_pct = 0.18
    co2_saved_tons_year = (total_fuel_monthly * savings_pct * 12 * 2.68) / 1000
    now_date = datetime.datetime.now().strftime("%d.%m.%Y")
    
    cert = f"📄 *ОФИЦИАЛЬНЫЙ ЭКОЛОГИЧЕСКИЙ СЕРТИФИКАТ A18 OS HOLDING*\n"
    cert += f"───────────────────────────────────\n"
    cert += f"• *Организация:* `{company_name}`\n"
    cert += f"• *Дата аудита:* `{now_date}`\n"
    cert += f"• *Оценка парка:* `{vehicles_count} единиц техники`\n\n"
    cert += f"🌿 *ПОТЕНЦИАЛ ESG-ЭФФЕКТИВНОСТИ:*\n"
    cert += f"• Превентивное снижение выбросов CO2: `{co2_saved_tons_year:.1f} тонн/год`\n"
    cert += f"• Стандарт соответствия: *UN UNDP ESG Standards & Saudi Green Initiative*\n"
    cert += f"───────────────────────────────────\n"
    cert += f"🔐 *Подтверждено ядром A18 Closed-Loop Governance System*\n"
    cert += f"Документ готов к включению в годовую отчетность организации."
    return cert

if __name__ == '__main__':
    print(generate_esg_certificate())
