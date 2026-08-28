import os, json

def generate_grant_summary():
    summary = {
        "project_name": "A18 OS — Digital AntiFraud & Resource Management",
        "jurisdiction": "Kazakhstan / Central Asia",
        "target_programs": ["Astana Hub Seed Fund", "Damu Tech", "UNDP ESG Grant 2026"],
        "metrics": {
            "fuel_loss_prevention_pct": "15-22%",
            "co2_reduction_tons_per_year": 142.5,
            "roi_period_months": 3.5,
            "jobs_created": 12
        },
        "grant_request_amount_kzt": "25000000",
        "status": "READY_FOR_SUBMISSION"
    }
    os.makedirs("data/grants", exist_ok=True)
    with open("data/grants/grant_application_2026.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    return "📄 *ГРАНТОВЫЙ ПАКЕТ 2026 (Astana Hub / ООН / Даму):*\n\n• Проект: *A18 OS AntiFraud Engine*\n• Эко-эффект: `-142.5 тонн CO2 / год`\n• Сумма гранта: `25 000 000 ₸`\n• Файл заявки: `data/grants/grant_application_2026.json` ✅"

if __name__ == "__main__":
    print(generate_grant_summary())
