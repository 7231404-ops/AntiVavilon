import os, requests

TOKEN = os.getenv("GUMROAD_ACCESS_TOKEN")
PRODUCT_ID = os.getenv("GUMROAD_PRODUCT_ID", "edfyd")

def parse_product_payload(prod):
    name = prod.get("name", "A18 OS")
    sales_count = prod.get("sales_count", 0)
    revenue_cents = prod.get("sales_usd_cents", 0)
    revenue = revenue_cents / 100 if revenue_cents else 0.0
    short_url = prod.get("short_url", f"https://gumroad.com/l/{PRODUCT_ID}")
    price = prod.get("formatted_price", "$19")
    published = "Опубликован 🟢" if prod.get("published") else "Черновик 🟡"

    return (
        f"📊 *GUMROAD METRICS :: {name}*\n"
        f"----------------------------------------\n"
        f"📌 Статус: *{published}*\n"
        f"🏷️ Цена: *{price}*\n"
        f"🛒 Продаж: *{sales_count}*\n"
        f"💰 Выручка: *${revenue:.2f}*\n"
        f"🔗 Ссылка: {short_url}"
    )

def get_sales_stats():
    if not TOKEN:
        return "⚠️ GUMROAD_ACCESS_TOKEN не найден в окружении!"

    headers = {"Authorization": f"Bearer {TOKEN}"}
    url = f"https://api.gumroad.com/v2/products/{PRODUCT_ID}"

    try:
        res = requests.get(url, headers=headers)
        data = res.json()

        if not data.get("success"):
            list_res = requests.get("https://api.gumroad.com/v2/products", headers=headers)
            list_data = list_res.json()
            if list_data.get("success"):
                products = list_data.get("products", [])
                for p in products:
                    if p.get("short_url", "").endswith(PRODUCT_ID) or p.get("id") == PRODUCT_ID:
                        return parse_product_payload(p)

                lines = [f"📦 *Всего продуктов в аккаунте:* {len(products)}\n"]
                for p in products:
                    lines.append(f"- *{p.get("name")}: {p.get("sales_count", 0)} продаж | ID: `{p.get("id")}`")
                return "\n".join(lines)

            return f"⚠️ Ошибка Gumroad API: {data.get("message", "Неизвестный ответ")}"

        return parse_product_payload(data.get("product", {}))

    except Exception as e:
        return f"❌ Ошибка соединения: {e}"

if __name__ == "__main__":
    print(get_sales_stats())
