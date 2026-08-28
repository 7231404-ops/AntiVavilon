import urllib.parse

def generate_kaspi_link(amount: float, order_id: str, service_name: str = "A18_Automation"):
    """
    Генерирует прямую ссылку/DeepLink для оплаты через Kaspi.kz
    """
    base_url = "https://kaspi.kz/pay/"
    params = {
        "service": service_name,
        "amount": int(amount),
        "order_id": order_id
    }
    encoded_params = urllib.parse.urlencode(params)
    return f"{base_url}?{encoded_params}"

if __name__ == '__main__':
    link = generate_kaspi_link(1200000, "INV-20260826-084811")
    print(f"💰 Ссылка для оплаты Мелькомбината (1 200 000 ₸):\n{link}")
