import os
import json
import requests
from datetime import datetime, timedelta

GUMROAD_ACCESS_TOKEN = os.getenv("GUMROAD_ACCESS_TOKEN", "ваш_токен")
GUMROAD_PRODUCT_ID = os.getenv("GUMROAD_PRODUCT_ID", "ваш_id")

def get_sales_stats():
    """Возвращает статистику продаж за последние 7 дней"""
    try:
        url = f"https://api.gumroad.com/v2/products/{GUMROAD_PRODUCT_ID}"
        headers = {"Authorization": f"Bearer {GUMROAD_ACCESS_TOKEN}"}
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            product = data.get("product", {})
            # Суммарные продажи
            sales_count = product.get("sales_count", 0)
            total_revenue = product.get("total_revenue", 0)
            # Оценка за последнюю неделю (если есть)
            today = datetime.now()
            week_ago = today - timedelta(days=7)
            # Примечание: Gumroad не даёт детальной статистики по датам, но можно получить общую.
            return {
                "total_sales": sales_count,
                "total_revenue": total_revenue / 100,  # в долларах
                "last_updated": today.isoformat()
            }
        else:
            return {"error": f"Ошибка API: {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}

def format_stats(stats):
    if "error" in stats:
        return f"⚠️ {stats['error']}"
    return (
        f"📊 *Продажи A18 OS*\n"
        f"├ Всего продаж: {stats['total_sales']}\n"
        f"└ Выручка: ${stats['total_revenue']:.2f}\n\n"
        f"Последнее обновление: {stats['last_updated']}"
    )
